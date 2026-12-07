# DevAgent

基于 RAG + LangGraph 的代码仓库智能体（个人学习项目）。

DevAgent 会扫描本地代码仓库、切块并写入 Chroma 向量库，再通过 LLM + Function Calling 回答与仓库相关的问题。项目从「手写工具调用循环」一路演进到「LangGraph 单/多 Agent 编排 + MCP 工具服务器 + 会话/长期记忆 + FastAPI/SSE 服务 + Docker 部署」，用于完整练习一个 Agent 应用从检索、工具调用到生产化的过程。

## 功能特性

**检索（RAG）**
- 仓库扫描与切块：按扩展名收集代码/文档，默认 500 字符一块、100 字符重叠，自动跳过 `.git`、`.venv`、`data` 等目录
- 向量检索：`BAAI/bge-small-zh-v1.5` + Chroma 持久化（collection `code_knowledge`）
- 检索重排（Rerank）：先多召回（`max(top_k*5, 20)`），再用 `BAAI/bge-reranker-base` 精排取 top_k，重排失败自动回退向量排序

**工具**
- 5 个工具：`read_file`、`file_list`、`search_codebase`、`git_log`、`run_tests`
- 统一注册表：`TOOLS_DEFINITION`（给模型的 schema）+ `TOOL_FUNCTIONS`（实际函数映射）
- MCP 工具服务器：把同一套工具以标准 MCP 协议暴露（`devagent.mcp_server`，stdio）

**Agent**
- `ToolAgent`：手写 Function Calling 循环（教学用最小实现）
- `GraphAgent`：LangGraph 单 Agent 状态图（model ⇄ tools）
- `MultiAgent`：planner → tools → reviewer →（不通过回退）→ writer 的多角色协作图
- 结构化输出与出处校验：解析 `### 回答` / `### 信息来源`，并校验引用路径是否来自本次检索
- 全链路 Trace：节点/工具/最终答案写入 `data/trace.jsonl`

**记忆与服务**
- 多轮会话：按 `session_id` 持久化到 `data/sessions`
- 长期向量记忆：独立 collection `memory_knowledge`，跨会话提炼与语义召回
- Web 服务：FastAPI 提供同步问答与 SSE 流式接口，附静态聊天页
- 命令行：安装后可直接 `devagent "你的问题"`
- Docker：提供 `Dockerfile` 与 `docker-compose.yml`

## 项目结构

```text
DevAgent/
├── src/devagent/
│   ├── agent/              # tool_agent / graph_agent / multi_agent_graph / parser / session / memory / tracer
│   ├── rag/                # scanner / splitter / vector_store / reranker / memory_store
│   ├── tools/              # file_tools / rag_tools / git_tools / exec_tools / tool_registry
│   ├── mcp_server/         # server.py / client.py（MCP 工具服务）
│   ├── server/             # main.py / static/index.html
│   ├── eval/               # benchmark.py / dataset.json（历史位置，现多为 eval/）
│   ├── cli.py              # 命令行入口
│   ├── config.py           # pydantic-settings 配置
│   ├── llm_client.py       # LLM 请求、重试、流式
│   └── exceptions.py
├── eval/                   # benchmark.py / dataset.json（LLM-as-Judge 评测）
├── test/                   # 脚本式测试 + test_smoke.py
├── async_lab/              # 异步编程练习 step1-step7
├── data/                   # 运行时生成：vector_db / sessions / trace.jsonl
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── pyproject.toml
└── DevAgent（代码仓库智能体）开发文档.md
```

## 环境要求

- Python 3.12+
- 可访问 OpenAI 兼容接口的 LLM API
- 已缓存嵌入模型 `BAAI/bge-small-zh-v1.5` 与重排模型 `BAAI/bge-reranker-base`（项目默认离线加载）
- 可选：Docker（部署）

## 快速开始

### 1. 安装

```bash
git clone https://github.com/ypf319/DevAgent.git
cd DevAgent

python3.12 -m venv .venv
source .venv/bin/activate

pip install -e .
```

### 2. 配置

在项目根目录创建 `.env`：

```dotenv
SF_LLM_BASE_URL=https://api.siliconflow.cn/v1
SF_LLM_API_KEY=your_siliconflow_key
SF_LLM_MODEL=Qwen/Qwen2.5-7B-Instruct

CLOSE_LLM_BASE_URL=https://api.openai-proxy.org/v1
CLOSE_LLM_API_KEY=your_closeai_key
CLOSE_LLM_MODEL=qwen3.8-flash
```

当前代码在导入时会同时初始化 SiliconFlow 与 CloseAI 两套配置，因此两组变量都需要填写；实际对话使用 `CLOSE_*`。任意 OpenAI 兼容接口都可替换，只要 `*_LLM_BASE_URL` 指向 `/v1/chat/completions` 所在地址。

### 3. 构建向量索引

```bash
python - <<'PY'
from devagent.rag.scanner import scan_repo
from devagent.rag.splitter import split_files
from devagent.rag.vector_store import vector_store

files = scan_repo("src")
chunks = split_files(files, chunk_size=500, chunk_overlap=100)
vector_store.add_document(chunks)
print(f"索引完成：{len(files)} 个文件，{len(chunks)} 个文本块")
PY
```

`scan_repo()` 可传任意仓库路径；上面索引本项目源码。索引写入 `data/vector_db`，重复执行会覆盖同一批文本块。

若本机还没有模型缓存，可先下载（该命令不触发项目离线设置）：

```bash
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-small-zh-v1.5')"
python -c "from sentence_transformers import CrossEncoder; CrossEncoder('BAAI/bge-reranker-base')"
```

### 4. 命令行使用

```bash
devagent "这个项目的配置是怎么管理的？"
```

### 5. 启动 Web 服务

```bash
uvicorn devagent.server.main:app --reload --port 8000
```

浏览器打开：http://127.0.0.1:8000/static/index.html

可用接口：

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/chat` | 同步问答，请求体 `{"query": "...", "session_id": "..."}`，返回 `{"code":200,"data":{"answer":"..."}}` |
| GET | `/api/chat/stream?query=...&session_id=...` | SSE 流式问答（当前为伪流式：先生成完整答案再逐字符推送） |

### 6. Docker 运行

```bash
docker compose up -d --build
docker compose logs -f
```

- 容器内默认用 CPU 版 torch（构建时通过 pytorch CPU 源安装，避免 CUDA 体积）
- 代码强制离线加载模型，compose 里需把宿主的 HuggingFace 缓存挂到 `/root/.cache/huggingface`（按你的实际路径调整）
- 国内网络构建时建议给 pip 配镜像（Dockerfile 已默认清华源），拉基础镜像可用镜像加速

## 评测

`eval/benchmark.py` 用 LLM-as-Judge 评估回答的相关性、出处命中与编造情况：

```bash
python eval/benchmark.py
```

数据集在 `eval/dataset.json`，每条包含 `id`、`question`、`expected_files`、`expected_points`。请在项目根目录执行（脚本使用相对路径）。

## MCP 工具服务

```bash
# 以 stdio 启动 MCP server
python -m devagent.mcp_server.server
```

客户端示例见 `test/test_mcp_client.py`（发现工具并调用 `read_file`）。

## 配置与数据

| 变量 / 目录 | 说明 |
| --- | --- |
| `SF_LLM_*` | SiliconFlow 配置（当前代码中初始化但未实际调用） |
| `CLOSE_LLM_*` | CloseAI / OpenAI 代理配置（当前实际调用） |
| `data/vector_db/` | Chroma 向量库（代码 + 记忆 collection） |
| `data/sessions/` | 多轮会话记录，按 `session_id` 保存 |
| `data/trace.jsonl` | 全链路 Trace 日志 |

`.env`、`data/`、`.venv/`、`chroma_db/` 已加入 `.gitignore`，不会提交到仓库。

## 学习模块：async_lab

`async_lab/` 是配套异步编程练习，覆盖同步阻塞、`asyncio.gather`、超时取消、异步生成器、队列流水线、线程/进程/协程对比，以及并发调用 LLM。每个脚本可独立运行：

```bash
python async_lab/step1_sync_vs_async.py
```

更多说明见 [`async_lab/README.md`](async_lab/README.md)。

## 已知限制

- 向量索引需手动构建，暂未提供 `devagent index` 子命令
- `/api/chat/stream` 是伪流式（先算完再逐字符推），非真正的 token 级端到端流式
- MCP 客户端每次调用会新起服务进程，重复加载模型，单次检索较慢
- 出处校验的允许路径收集不完整：仅识别检索结果里的「文件路径：」，`read_file`/`file_list` 读过的文件可能被判为无来源
- reviewer 对非代码问题（如打招呼）也会要求出处，可能触发无意义的回退重答
- 长期记忆缺少内容去重（同一事实可能重复入库）
- Docker 依赖宿主 HF 模型缓存离线加载；跨境网络下需镜像源

## 开发文档

详细的项目拆解与学习笔记见根目录 `DevAgent（代码仓库智能体）开发文档.md`。

## 说明

本项目为个人学习项目，暂未指定开源许可证，仅供学习交流使用。
