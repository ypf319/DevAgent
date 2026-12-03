# DevAgent 项目差距分析

> 对照依据：`DevAgent（代码仓库智能体）开发文档.md`（1187 行，止于「小结六」）与当前代码（commit `ba5fece`）。
> 分析日期：2026-11-15。
> 结论一句话：**代码已经推进到 Phase 2/3/4 的部分内容，文档却只写到 Phase 1 的小结六；功能上距离文档的最终架构，主要缺 rerank、多 Agent、MCP、评估/trace、Docker 和流式前端。**

## 一、总体进度对照

文档计划分 4 个阶段、16 个小结。实际写作只到「小结六」，但代码已经做到 Phase 4 的一部分。

| 阶段 | 文档目标 | 文档状态 | 代码状态 | 结论 |
| --- | --- | --- | --- | --- |
| Phase 0 搭骨架 | 目录、环境、配置、异常、LLM 客户端 | 小结一~四，已写完 | 完成 | 基本一致 |
| Phase 1 CLI 问答版 | 工具标准化、Function Calling、出处、CLI | 小结五~六，停在「代码闭环待修复」 | 闭环已修通，CLI 已可用 | 代码领先文档 |
| Phase 2 知识库+记忆 | 代码向量化、rerank、会话记忆落盘 | 只有路线图，没写小结 | RAG 完成；rerank 缺；会话有 bug | 部分完成 |
| Phase 3 Agent 化 | LangGraph、ReAct、三 Agent 协作、MCP | 只有路线图 | LangGraph 单 Agent 完成；多 Agent、MCP、工具扩展缺 | 部分完成 |
| Phase 4 流式+服务化 | 流式、FastAPI、网页、评估、trace、Docker | 只有路线图 | FastAPI + 静态页 + SSE 后端 + async_lab；前端流式、评估、Docker 缺 | 部分完成 |

当前实际已具备的能力：

- CLI：`devagent "问题"`
- RAG：扫描 → 切块 → BGE 向量化 → Chroma 检索
- 工具：`read_file`、`search_codebase`
- Agent：ToolAgent（手写循环）、GraphAgent（LangGraph 状态图）
- 多轮会话：按 `session_id` 落盘（存在 system 丢失问题）
- Web：FastAPI 同步问答 + 静态聊天页
- 异步学习：`async_lab/` step1~step7

## 二、文档规划了、代码还没做的功能

| 优先级 | 缺口 | 文档依据 | 当前状态 | 补齐建议 |
| --- | --- | --- | --- | --- |
| P1 | **检索重排 rerank** | 第 24、41 行 | 完全没有 | 先向量召回 top 20，再用 BGE reranker 重排取 top 3~5；在 `vector_store.search` 外新增 `rerank` 层 |
| P1 | **多 Agent 协作** | 第 11~12、42 行 | 只有单 Agent 图 | 拆成「理解 / 检索 / 审查 / 总结」子图或节点，用 LangGraph 串起来 |
| P1 | **MCP 工具服务器** | 第 18、42 行 | 完全没有 | 用 MCP SDK 把 `read_file`、`search_codebase`、`git_log` 暴露成 MCP Server，Agent 侧接 MCP Client |
| P1 | **工具扩展** | 第 17~18 行 | 只有 2 个工具 | 增加 `run_tests`、`git_log`、`list_files`、`ask_knowledge_base`；执行类和 git 类工具必须加超时、沙箱和输出截断 |
| P2 | **结构化输出与出处校验** | 第 40、926 行 | 只在 system prompt 里要求「### 信息来源」，没有程序化校验 | 加输出解析器，检查是否含来源文件路径；不满足时重试或降级；前端单独渲染来源 |
| P2 | **向量记忆** | 第 23、41 行 | 只有 JSON 会话，没有长期向量记忆 | 把重要结论/用户偏好写入独立 collection，按 session 或用户检索 |
| P2 | **流式输出（端到端）** | 第 43 行 | 后端有 SSE，前端仍走同步 `fetch`；后端逐字符 yield | 前端改 `EventSource`；后端按块发送、JSON 包装保留换行、统一 `start/message/end` 事件 |
| P2 | **LLM-as-judge 评估** | 第 43 行 | 完全没有 | 建小评测集（问题 + 期望命中文件），用 judge prompt 打分，输出准确率/引用命中率 |
| P2 | **trace 调用链** | 第 43 行 | 只有 `print` 日志 | 记录每轮 `tool_calls`、工具耗时、token 用量、最终答案，先落 JSONL，后续可接 LangSmith/OpenTelemetry |
| P3 | **Docker 部署** | 第 43 行 | 没有 Dockerfile | 加 Dockerfile + compose；注意 BGE 模型缓存挂载、离线模式、Chroma 数据卷 |
| P3 | **pandas/openpyxl 导出** | 第 35 行 | 没有 | 这是早期技能清单里的能力，不是 Agent 核心；要做就加一个「回答导出 Excel/CSV」工具，不做可从清单删掉 |

## 三、文档欠账：代码已做、文档没写

按现有「小结」体例，至少还缺以下章节：

| 建议章节 | 对应代码 | 应讲内容 |
| --- | --- | --- |
| 小结七：代码扫描与切块 | `rag/scanner.py`、`rag/splitter.py` | 扩展名白名单、忽略目录、500/100 切块参数、为什么按字符切 |
| 小结八：Chroma 向量库与语义检索 | `rag/vector_store.py` | PersistentClient、BGE embedding、upsert、query、distance 含义、离线模式 |
| 小结九：RAG 工具接入 Agent | `rag/rag_tools.py`、`tool_registry.py` | `search_codebase` 的 schema、检索结果如何拼进 tool message、相关度换算 |
| 小结十：会话持久化 | `agent/session.py` | session 文件结构、tool_calls/tool_call_id 必须保留、system prompt 如何恢复 |
| 小结十一：LangGraph GraphAgent | `agent/graph_agent.py` | StateGraph、TypedDict、条件边、循环、`max_turns`、与手写 ToolAgent 的对比 |
| 小结十二：FastAPI 与聊天页 | `server/main.py`、`static/index.html` | 路由、CORS、静态文件、同步接口、SSE 接口、前端 fetch/EventSource |
| 小结十三：异步编程与流式输出 | `async_lab/`、SSE 接口 | 事件循环、gather、超时取消、异步生成器、线程池、按块流式 |
| 小结十四：CLI 与项目打包 | `cli.py`、`pyproject.toml`、`README.md` | 入口脚本、editable 安装、依赖、打包常见问题 |

另外文档还缺：

- Phase 2/3/4 的阶段目标、验收清单、踩坑记录
- 更新后的目录结构（现在多了 `agent/`、`rag/`、`server/`、`async_lab/`）
- 更新后的 `.env` 变量说明（现在是 `SF_*` + `CLOSE_*` 两套）
- 更新后的依赖清单（langgraph、chromadb、sentence-transformers、fastapi、sse-starlette 等）
- 当前已知问题清单（见第五节）

## 四、文档中已经过期的内容

| 文档位置 | 原文/状态 | 当前实际 | 建议 |
| --- | --- | --- | --- |
| 第 56 行 | 「第一阶段四个小结全部完成（4/16）」 | 代码已到 Phase 4，文档只写到 6 个 | 重写进度说明 |
| 第 191~197 行 | `.env` 使用 `LLM_API_KEY/BASE_URL/MODEL` | 现在是 `SF_*` 和 `CLOSE_*` 两套 | 更新配置章节 |
| 第 232 行 | `class Settings(BaseSettings)` 单配置 | 现在是 `SiliconFlowSettings` + `CloseAISettings` | 更新配置章节 |
| 第 337 行 | 「本项目约定不改 config.py」 | 已改（双配置、前缀） | 删掉或改成「已调整」 |
| 第 526~528 行 | 重试实际不会触发（已知问题） | 已改为 `retry_if_exception_type(LLMRequestError)`，会重试 | 更新踩坑记录；补充「现在 4xx 也会重试，应只重试 5xx/超时」 |
| 第 935 行 | 「待完善 llm_client 对 tools 的支持」 | 已完成，`chat(message, tools)` 会带 `tools` 字段 | 更新阶段状态 |
| 第 1166~1174 行 | 小结六验收清单多项未勾选 | `tools`、`TOOL_FUNCTIONS`、参数名、异常兜底都已完成 | 勾选并补验收记录 |
| 第 1187 行 | 「理论走通，代码闭环待修复」 | 闭环已跑通 | 更新为「已完成，进入 RAG 阶段」 |
| 第 340、539 行 | 测试脚本仍用 `from src.devagent...` | 仍然如此，直接 `python test/xxx.py` 会报 `No module named 'src'` | 统一改为 `from devagent...`，或在文档里写明 `PYTHONPATH=.` |
| 第 894~895 行 | 未完成项：Function Calling、RAG | 两项都已完成 | 更新清单 |
| 第 170~183 行 | 依赖只有 pydantic-settings/requests/tenacity | 已增加 chromadb、sentence-transformers、langgraph、fastapi、uvicorn、sse-starlette | 更新依赖章节 |

## 五、代码层面的收尾缺口

这些不一定是文档明确规划的内容，但会直接影响「最后变成可部署的网页服务」这个最终愿景。

### P0：功能正确性

1. **多轮会话丢失 system prompt**
   `save_session` 保存时跳过 `system`，`load_session` 读取时没有补回。第二轮开始 Agent 就失去人设和输出格式约束。
   位置：`agent/session.py` 的 `save_session` / `load_session`。

2. **空/损坏会话文件直接崩溃**
   `load_session` 没有空文件、坏 JSON 的兜底。之前的 0 字节 `主对话.json` 就会触发 `JSONDecodeError`。
   位置：`agent/session.py`。

3. **流式输出只完成了一半**
   前端 `index.html` 仍用 `fetch POST /api/chat`；后端 SSE 逐字符 `yield char`，换行会被 SSE 编码吞掉，`end` 事件 `data` 为 `None`，且用了 `asyncio.get_event_loop()`。
   位置：`server/main.py`、`server/static/index.html`。

4. **没有索引命令**
   新用户装完后只能手动跑 heredoc 或测试脚本建库，没有 `devagent index`。
   位置：`cli.py`、`rag/vector_store.py`。

5. **工具没有边界**
   `read_file` 可以读任意路径、任意大小文件；`search_codebase` 没有 `top_k` 上限校验。接入 Web 后风险更高。
   位置：`tools/file_tools.py`、`tools/rag_tools.py`。

6. **出处只是提示词约束**
   system prompt 要求输出「### 信息来源」，但没有任何解析或校验，模型不遵守时无法发现。
   位置：`agent/tool_agent.py`、`agent/graph_agent.py`。

### P1：工程与交付

7. **配置导入即双重实例化**
   `config.py` 在 import 时同时创建 SiliconFlow 和 CloseAI 两套配置，只配一套 key 的机器会直接 `ValidationError`。
   位置：`config.py`。

8. **模型强制离线**
   `vector_store.py` 顶部无条件设置 `HF_HUB_OFFLINE=1`，新机器没有 BGE 缓存时无法首次下载。
   位置：`rag/vector_store.py`。

9. **所有路径绑当前工作目录**
   `.env`、`./data`、`StaticFiles("src/devagent/server/static")` 都按 cwd 解析，安装后换个目录运行就会失败。
   位置：`config.py`、`agent/session.py`、`rag/vector_store.py`、`server/main.py`。

10. **打包不完整**
    wheel 没有包含 `server/static/index.html`；`pyproject.toml` 没有 `requires-python`（代码实际需要 3.12+）；没有 LICENSE；`test/test2.py` 是带语法错误的草稿。

11. **测试不可自动跑**
    测试是脚本式，导入仍是 `from src.devagent...`，没有 pytest 配置，也没有 CI。

12. **服务端缺少基本防护**
    没有根路由、健康检查、统一异常处理；CORS 是 `*` + `credentials=True`（浏览器规范下无效组合）；前端 API 地址硬编码 `127.0.0.1:8000`。

13. **可观测性不足**
    没有统一 logging，没有 trace，没有 token/耗时统计，排查问题只能看 print。

14. **CLI 能力单一**
    目前只调用 `ToolAgent.run()`，不支持 GraphAgent、多轮 session、流式输出，也没有 `index` 子命令。位置：`cli.py`。

## 六、建议补齐顺序

### 第一优先级：修正确性 + 回填文档（1~2 天）

1. 修 `session.py`：恢复 system prompt、空文件兜底、保留 `tool_calls/tool_call_id`
2. 前端接 SSE，后端改按块发送并处理换行
3. 加 `devagent index` 子命令
4. 给 `read_file` 加仓库根目录限制和大小上限
5. 文档回填：小结七~十（扫描/切块、向量库、RAG 工具、会话）

### 第二优先级：完成 Phase 2（2~3 天）

6. 加 rerank 重排
7. 补文档：小结十一（LangGraph）
8. 加最小评测集，统计检索命中率

### 第三优先级：完成 Phase 3（3~5 天）

9. 多 Agent 协作（理解/检索/审查/总结）
10. MCP 工具服务器
11. 扩展工具：`run_tests`、`git_log`、`list_files`
12. 补文档：小结十二~十三（Agent 化、MCP）

### 第四优先级：完成 Phase 4（3~5 天）

13. 前端流式 + Markdown 渲染 + 会话切换
14. LLM-as-judge + trace
15. Dockerfile + compose
16. 补文档：小结十四（服务化、评估、部署）

### 第五优先级：发布收尾

17. 打包修复：静态文件、`requires-python`、配置懒加载、路径抽象
18. 测试统一为 pytest，补 CI
19. 加 LICENSE
20. 更新 README 的「已知限制」和路线图

## 七、验收清单

### Phase 2

- [ ] rerank 重排接入检索链路
- [ ] 多轮会话保留 system prompt
- [ ] 空/坏会话文件不崩溃
- [ ] 向量记忆（长期记忆）落地
- [ ] 文档补写小结七~十一

### Phase 3

- [ ] 多 Agent 协作图跑通
- [ ] MCP Server 可被 Agent 调用
- [ ] `run_tests` / `git_log` / `list_files` 工具可用
- [ ] ReAct 中间态（思考/行动/观察）可记录
- [ ] 文档补写小结十二~十三

### Phase 4

- [ ] 前端 EventSource 流式输出
- [ ] 后端按块 yield，换行不丢失
- [ ] 页面支持 Markdown 与代码高亮
- [ ] LLM-as-judge 评测脚本
- [ ] trace 落盘
- [ ] Docker 镜像可构建、可运行
- [ ] 文档补写小结十四

### 打包与发布

- [x] README
- [x] `.gitignore`（排除 `.env`、`.venv`、`data/`）
- [ ] LICENSE
- [ ] wheel 包含静态页面
- [ ] `requires-python = ">=3.12"`
- [ ] `devagent index` 命令
- [ ] 配置懒加载、路径不再依赖 cwd
- [ ] pytest + CI
- [ ] 清理 `test/test2.py` 等草稿文件

## 八、一句话总结

项目不是「缺代码」，而是「代码跑得比文档快，同时高级能力和工程收尾没跟上」。先修 4 个 P0 正确性问题，再把文档补到与代码同步，然后按 Phase 2 → 3 → 4 补 rerank、多 Agent、MCP、评估与部署，最后做打包发布。
