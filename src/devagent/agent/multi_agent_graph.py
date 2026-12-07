import json
from typing import TypedDict, Any
from ..llm_client import llm_client
from ..tools.tool_registry import TOOLS_DEFINITION,TOOL_FUNCTIONS
from ..exceptions import *
from ..agent.session import session_manager
from langgraph.graph import StateGraph, END
from ..mcp_server.client import call_tool
from .parser import validate_sources,parse_answer,collect_allowed_paths
from .tracer import tracer
from .memory import recall_memory,extract_memory

USE_MCP = False

CODE_TOOLS = {"search_codebase", "read_file"}

def _has_code_retrieval(message: list[dict]) -> bool:
    for m in reversed(message):
        if m.get("role") == "user":
            break
        if m.get("role") == "assistant":
            for tc in (m.get("tool_calls") or []):
                if tc.get("function", {}).get("name") in CODE_TOOLS:
                    return True
    return False

class MultiAgentState(TypedDict):
    messages: list[dict[str, Any]]
    current_turn: int
    max_turns: int
    review_round: int
    answer: str
    _review_ok: bool

SYSTEM_PROMPT = """
你是一个专业的代码仓库助手，可以调用工具查找和读取代码，基于真实内容回答问题。

【可用工具】
1. file_list：列出目录结构，了解项目布局时用
2. search_codebase：全局语义检索，不知道文件名时优先用
3. read_file：读取指定文件完整内容
4. git_log：查看最近提交记录
5. run_tests：运行 pytest，仅在必须验证功能时调用

【核心规则】
1. 不编造代码和文件内容，所有结论必须来自工具返回结果
2. 最终回答必须包含「### 回答」和「### 信息来源」两段，来源里写真实文件路径
"""

def planner(state: MultiAgentState) -> dict:
    messages = state["messages"]
    responses = llm_client.chat(messages,TOOLS_DEFINITION)
    usage = responses.get("usage", {})
    tracer.record(
        "llm_call",
        prompt_tokens=usage.get("prompt_tokens"),
        completion_tokens=usage.get("completion_tokens"),
    )
    assistant_msg = responses["choices"][0]["message"]
    messages.append(assistant_msg)
    return {
        "messages": messages,
        "current_turn": state["current_turn"]+1,
    }

def tools(state: MultiAgentState) -> dict:
    messages = list(state["messages"])
    assistant_msg = messages[-1]
    tool_calls = assistant_msg["tool_calls"] or []

    for tool_call in tool_calls:
        tool_name = tool_call["function"]["name"]
        tool_arg_str = tool_call["function"]["arguments"]
        tool_id = tool_call["id"]

        try:
            tool_args = json.loads(tool_arg_str)
        except Exception as e:
            raise ToolCallError(f"工具参数解析失败：{e}") from e

        if tool_name not in TOOL_FUNCTIONS:
            raise ToolCallError(f"未知工具：{tool_name}")

        print(f"[tools] 调用 {tool_name}，参数 {tool_args}")

        try:
            with tracer.timed("tool_call", tool_name=tool_name, args=tool_args):
                if USE_MCP:
                    result = call_tool(tool_name, tool_args)
                else:
                    result = TOOL_FUNCTIONS[tool_name](**tool_args)
        except Exception as e:
            tracer.record("error", tool_name=tool_name, error=str(e))
            result = f"工具执行出错：{str(e)}"

        messages.append({
            "role": "tool",
            "tool_call_id": tool_id,
            "content": str(result),
        })

    return {"messages": messages}



def reviewer(state: MultiAgentState) -> dict:
    messages = state["messages"]
    if not _has_code_retrieval(messages):

        return {
            "review_round": state["review_round"] + 1,
            "messages": messages + [{
                "role": "system",
                "content": "[reviewer] review_ok=True（本轮无代码检索，跳过出处校验）",
            }],
            "_review_ok": True,
        }

    last_content = messages[-1].get("content", "")
    parse = parse_answer(last_content)
    allowed = collect_allowed_paths(messages)
    check = validate_sources(parse, allowed)

    review_ok = check["ok"]
    feedback = "" if review_ok else "；".join(check["problems"])
    return {
        "review_round":state["review_round"]+1,
        "messages": messages+[{
            "role":"system",
            "content":f"[reviewer] review_ok={review_ok}{feedback}",
        }],
        "_review_ok" : review_ok,
    }




def writer(state: MultiAgentState) -> dict:
    answer = state["messages"][-2].get("content","")
    parsed = parse_answer(answer)
    tracer.record("final_answer", answer=answer,source=parsed["sources"])
    if not state["_review_ok"]:
        answer += "/n⚠️ 回答未经出处校验，请人工核对"

    return {"answer": answer}



def _after_planer(state: MultiAgentState)->str:
    if state["max_turns"] <= state["current_turn"]:
        return END
    if state["messages"][-1].get("tool_calls"):
        return "tools"

    return "reviewer"

def _after_reviewer(state: MultiAgentState)->str:
    _review_ok = state.get("_review_ok", False)
    if _review_ok or state["review_round"] >= 2:
        return "writer"

    return "planner"



def build_multi_agent_graph()->str:
    workflow = StateGraph(MultiAgentState)

    workflow.add_node("planner", planner)
    workflow.add_node("tools", tools)
    workflow.add_node("reviewer", reviewer)
    workflow.add_node("writer", writer)

    workflow.set_entry_point("planner")

    workflow.add_conditional_edges(
        "planner",
        _after_planer,
        {
            "tools":"tools",
            "reviewer":"reviewer",
            END:END
        }

    )

    workflow.add_edge("tools", "planner")

    workflow.add_conditional_edges(
        "reviewer",
        _after_reviewer,
        {
            "writer":"writer",
            "planner":"planner",
        }
    )

    workflow.add_edge("writer", END)

    return workflow.compile()

multi_agent_app = build_multi_agent_graph()


class MultiAgent:
    def __init__(self):
        self.max_turns = 20

    def run(self, query:str)->str:
        initial_state: MultiAgentState = {
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": query},
            ],
            "current_turn": 0,
            "max_turns": self.max_turns,
            "review_round": 0,
            "answer": "",
            "_review_ok": False,
        }

        result = multi_agent_app.invoke(initial_state)

        return result["answer"]

    def run_with_session(self, query:str, session_id:str)->str:
        tracer.set_session(session_id)

        messages = session_manager.load_session(session_id,SYSTEM_PROMPT)
        mem_block = recall_memory(query)
        if mem_block:
            messages.append({"role": "system", "content": mem_block})
        messages.append({"role": "user", "content": query})

        initial_state: MultiAgentState = {
            "messages": messages,
            "current_turn": 0,
            "max_turns": self.max_turns,
            "review_round": 0,
            "answer": "",
            "_review_ok": False,
        }

        result = multi_agent_app.invoke(initial_state)
        session_manager.save_session(session_id,result["messages"])

        extract_memory(query, result["answer"])
        return result["answer"]

multi_agent = MultiAgent()














