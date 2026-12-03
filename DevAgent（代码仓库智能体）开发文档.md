# 1.项目结构与设计

🚀 项目：DevAgent —— 你的"代码仓库智能体"
一句话愿景：往任意代码仓库里跑一条命令，它就能读懂项目、回答问题、生成总结、跑测试，并通过 Agent 协作 + 知识库给出带出处的答案，最后变成可部署的网页服务。
最终架构（我们要逐步建成的样子）
用户输入 ──▶ CLI / Web 界面
                │
                ▼
        ┌───────────────────────┐
        │   LANGRAPH 编排层       │  多步骤工作流、条件分支、循环
        │  理解Agent → 检索Agent │
        │  审查Agent → 总结Agent │  多智能体协作
        └───────┬───────────────┘
                │  ReAct循环（思考→行动→观察）
                ▼
        ┌───────────────────────┐
        │   工具层(函数/函数工具) │  search_code / read_file / run_tests
        │   + MCP服务器          │  git_log / ask_knowledge_base ...
        └───────┬───────────────┘
                ▼
     ┌─────────────────────┬───────────────┐
     │  RAG 知识库           │  Memory 记忆   │
     │  代码嵌入+语义检索     │  会话/向量记忆  │
     │  重排 rerank          │               │
     └─────────────────────┴───────────────┘
                ▼
         LLM（DeepSeek / SiliconFlow）+ BGE 向量/重排模型
技术栈全覆盖清单
阶段    复用你已学的
基础    装饰器/JSON/os/异常/.env
调用    requests + retry、多轮上下文、调参
工具    Function Calling 手写循环
检索    Chroma 基础 RAG
编排    —
交付    pandas/openpyxl 导出
质量    —
分阶段路线图（每阶段有交付物，边做边学）

- Phase 0 · 搭骨架：新建项目、重建 api_retry + LLMClient（重学 d01/04/13/18）、环境变量、目录结构
- Phase 1 · CLI 问答版：devagent "这个项目干嘛的？" —— 工具搜索代码、Function Calling、结构化输出、带出处回答（重学 module 1–6, 9）
- Phase 2 · 知识库+记忆版：代码向量化检索、rerank 重排、会话记忆落盘（重学 module 10 + 进阶 RAG）
- Phase 3 · Agent 化版：LangGraph 编排 + ReAct 循环 + 三 Agent 协作 + MCP 工具服务器（补最大的缺口）
- Phase 4 · 流式+服务化版：asyncio 流式输出、FastAPI + 网页聊天框、LLM-as-judge 评估 + trace、Docker 部署

# 第一阶段：基础篇——最小可运行原型

第一阶段共 4 个小结，目标是把「项目骨架 → 配置 → 能调用大模型」这条最小链路先跑通：

| 小结 | 名称 | 核心产出 | 对应知识点 |
| --- | --- | --- | --- |
| 小结一 | 项目初始化与环境搭建 | 标准项目目录 + 虚拟环境 | Python 项目规范、虚拟环境 |
| 小结二 | 配置与异常封装 | `.env` + `config.py` + `exceptions.py` | 环境变量、自定义异常 |
| 小结三 | LLM 客户端封装 | `llm_client.py`（带重试） | API 调用、失败重试 |
| 小结四 | 第一个工具与最简问答链路 | `read_file` 工具 + `simple_qa` 脚本 | 工具本质、核心问答链路 |

当前进度：✅ 第一阶段四个小结全部完成（4/16），下一阶段为「第二阶段：规范篇——自动工具调用 Agent」。

---

## 小结一：项目初始化与环境搭建

### 1. 本小结目标

从零搭出标准的 Python 项目目录，创建独立虚拟环境。完成后拥有一个干净、隔离的项目 workspace，后续所有代码和依赖都只在这个环境里运行。

### 2. 为什么先做这一步

这是所有工业级 Python 项目的标准起点。虚拟环境可以把本项目的依赖和你电脑上其他项目完全隔离，避免出现「版本冲突」「换个地方就跑不起来」的问题。

### 3. 创建项目根目录

本项目的实际位置：

```text
/Users/mac/Documents/DevAgent
```

以后所有命令默认都在这个目录下执行。

### 4. 创建虚拟环境

```bash
python3 -m venv .venv
```

> `venv` 是 Python 自带的模块，`.venv` 是项目专属的「独立工具箱」，后面装的所有库都只放在这里。

### 5. 激活虚拟环境

macOS / Linux：

```bash
source .venv/bin/activate
```

Windows：

```bash
.venv\Scripts\activate
```

激活成功的标志：终端每一行的开头出现 `(.venv)`。

### 6. 升级 pip

```bash
pip install --upgrade pip
```

> pip 是 Python 的包管理工具，升级到最新版最稳定。

### 7. 预期结果

- 有一个 `DevAgent` 文件夹；
- 里面有 `.venv` 文件夹；
- 终端开头显示 `(.venv)`；
- `python --version` 输出 `Python 3.12.14`（本项目实测）；
- `pip --version` 能正常显示版本号，没有报错。

### 8. 本项目实际踩过的坑：`python` 被别名劫持

`~/.zshrc` 里原本有：

```bash
alias python='/opt/homebrew/bin/python3'
```

这会让 `python` 永远指向 Homebrew 的解释器。即使激活了虚拟环境，`python` 也不会使用 `.venv` 里的版本，`pip install` 也会装到错误的位置。

已改为：

```bash
alias python='python3'
```

改完后执行 `source ~/.zshrc`，或者新开一个终端。验证方式：

```bash
source .venv/bin/activate
python --version   # 应输出 Python 3.12.14
which python       # 应指向 .../DevAgent/.venv/bin/python
```

> 注意：系统自带的 `python3` 是 3.14.6，而项目 `.venv` 建在 3.12.14 上。**必须先激活虚拟环境，再执行 `python`**，否则用的仍是系统解释器。

### 9. 小结

小结一只做了一件事：把「地盘」和「独立工具箱」准备好。后面所有代码都必须在 `.venv` 激活的前提下运行。

---

## 小结二：配置与异常封装

### 1. 本小结目标

完成项目的基础配置体系和异常体系，产出 3 个核心文件：`.env`、`config.py`、`exceptions.py`，同时搭好标准的源码目录结构。

完成后，密钥、接口地址、模型名等配置统一管理，报错有统一的类型，后面所有功能都基于这套基础设施开发。

### 2. 为什么做这一步

1. **安全**：API 密钥这类敏感信息不能直接写死在代码里，万一上传到 Git 就泄露了，放在 `.env` 里单独管理更安全。
2. **方便**：所有配置集中在一个文件，以后改地址、换模型，只改 `.env` 就行，不用动代码。
3. **好维护**：自定义异常可以让人一眼看出是哪个模块出了问题，而不是只看到一堆系统自带的报错。

### 3. 新建依赖配置文件 `pyproject.toml`

这是 Python 项目的标准配置文件，告诉 Python 项目叫什么、需要安装哪些第三方库。在项目根目录新建 `pyproject.toml`：

```toml
[project]
name = "devagent"
version = "0.1.0"
dependencies = [
    "pydantic-settings>=2.0",# 用来读取 .env 配置文件
    "requests>=2.31.0",
    "tenacity>=8.0",
]

[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"
```

> 小结二只需要 `pydantic-settings`；`requests` 和 `tenacity` 是小结三才用到的，这里提前一起写上，后面不用再改。

### 4. 新建 `.env` 环境变量文件

这个文件专门存敏感配置。在项目根目录新建，文件名**必须是 `.env`**（前面有一个点，Windows 不要存成 `.env.txt`）。

本项目使用的是 SiliconFlow，实际内容如下（密钥已打码）：

```env
LLM_API_KEY=sk-替换成你自己的key
LLM_BASE_URL=https://api.siliconflow.cn/v1/chat/completions
LLM_MODEL=deepseek-ai/DeepSeek-V4-Flash
```

> 这里 `LLM_BASE_URL` 直接写的是**完整的接口地址**（包含 `/chat/completions`），所以后面的代码不需要再拼接路径。如果换成 DeepSeek 等其他平台，只改这三行即可，代码不用动。

### 5. 搭建源码目录结构

所有功能代码都放在 `src/devagent/` 下，这是 Python 项目的标准 `src` 布局：

```text
DevAgent/
├── .env
├── pyproject.toml
├── src/
│   └── devagent/
│       ├── __init__.py
│       ├── config.py
│       ├── exceptions.py
│       └── llm_client.py
└── test/
    ├── test_config.py
    └── llm_client_test.py
```

`__init__.py` 是一个标识文件，告诉 Python 这个文件夹是一个可以导入的代码包。空文件即可。

> 本项目把测试脚本放在了 `test/` 子目录，而不是教程里的项目根目录。执行时要注意路径和运行目录，见下文「本项目实际踩过的坑」。

### 6. 编写 `config.py` —— 配置读取器

这个文件负责把 `.env` 里的配置读成 Python 里可以直接用的变量。后面所有文件要用配置，导入它即可。在 `src/devagent/` 下新建 `config.py`：

```python
from pydantic_settings import BaseSettings, SettingsConfigDict

# 定义配置类，自动从 .env 文件读取对应变量
class Settings(BaseSettings):
    # 告诉配置类去读根目录的 .env 文件，编码用 utf-8
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # 下面三个变量名必须和 .env 文件里的名字完全一致
    llm_base_url: str
    llm_api_key: str
    llm_model: str

# 创建一个全局的配置实例，后面所有文件直接导入这个对象用
settings = Settings()
```

关键点：

- 变量名 `llm_base_url` / `llm_api_key` / `llm_model` 必须和 `.env` 里的 `LLM_BASE_URL` / `LLM_API_KEY` / `LLM_MODEL` 对应（pydantic-settings 默认不区分大小写）。
- `env_file=".env"` 是**相对路径**，按「当前运行目录」解析，不是按 `config.py` 所在目录解析。

### 7. 编写 `exceptions.py` —— 自定义异常

在 `src/devagent/` 下新建 `exceptions.py`：

```python
# 项目所有异常的基类，后面所有自定义错误都继承它
class DevAgentBaseError(Exception):
    """DevAgent 项目基础异常类"""
    pass

# 大模型调用相关的错误
class LLMRequestError(DevAgentBaseError):
    """大模型请求失败异常"""
    pass
```

这样上层只要捕获 `DevAgentBaseError`，就能统一处理本项目抛出的所有业务异常。

### 8. 安装依赖

在项目根目录、虚拟环境已激活的前提下执行：

```bash
pip install -e .
```

> `-e` 是开发模式（editable）。项目以 `devagent` 的名字安装，实际通过 `.pth` 文件指向 `src/`，以后改代码不用重新安装，直接生效。

### 9. 验证配置能读出来

在 `test/` 下新建 `test_config.py`：

```python
from src.devagent.config import settings

def test_config():
    print("配置读取成功！")
    print(f"接口地址：{settings.llm_base_url}")
    print(f"模型名称：{settings.llm_model}")
    # 密钥只打印前几位，避免泄露
    print(f"API密钥前5位：{settings.llm_api_key[:5]}...")

if __name__ == "__main__":
    test_config()
```

在**项目根目录**运行：

```bash
python test/test_config.py
```

预期结果：

```text
配置读取成功！
接口地址：https://api.siliconflow.cn/v1/chat/completions
模型名称：deepseek-ai/DeepSeek-V4-Flash
API密钥前5位：sk-xx...
```

终端正常打印出三项配置、没有任何报错，说明配置文件、目录结构、依赖安装都没问题。

### 10. 本项目实际踩过的坑

1. **`ModuleNotFoundError: No module named 'pydantic_setting'`**
   导入时把 `pydantic_settings` 少写了一个 `s`。包名是 `pydantic_settings`，不是 `pydantic_setting`。

2. **`ValidationError: 3 validation errors ... Field required`**
   说明 `Settings()` 一个字段都没读到。常见原因有两个：
   - `.env` 里的变量名和 `config.py` 里的字段名不一致；
   - **运行目录不对**，`.env` 没被找到。本项目实测：在项目根目录执行正常，在 `/tmp` 下执行同样命令就会报 3 个 `Field required`。

3. **`.env` 是按「运行目录」找的**
   `env_file=".env"` 是相对路径。以下方式都能正常运行：

   ```bash
   # 方式一：先进入项目根目录
   cd /Users/mac/Documents/DevAgent
   python test/test_config.py
   ```

   ```bash
   # 方式二：PyCharm 运行配置里把 Working directory 设为项目根目录
   /Users/mac/Documents/DevAgent
   ```

   如果 Working directory 是 `test/`，就会找不到 `.env`。这个问题不能靠改代码绕过（本项目约定不改 `config.py`），只能靠运行配置解决。

4. **`from src.devagent...` 会加载两份模块**
   `src/` 下没有 `__init__.py`，`src` 不是一个包。`from src.devagent.config import settings` 和 `from devagent.config import settings` 会各自加载一份模块，导致 `settings is settings` 为 `False`。正确写法是安装后直接 `from devagent.config import settings`。本项目当前测试脚本仍使用 `src.devagent...`，暂时能跑通，但后续应统一改为 `devagent...`。

### 11. 小结

小结二把「配置」和「异常」两块基础设施搭好了：配置集中在 `.env`，代码通过 `settings` 读取；异常有了统一基类。后面写任何新功能，都直接复用这两样东西。

---

## 小结三：LLM 客户端封装

### 1. 本小结目标

封装一个稳定、可复用的大模型调用客户端，产出核心文件 `llm_client.py`。它自带失败自动重试、统一异常处理。后面整个项目所有需要调用大模型的地方，都直接用它，不用重复写请求代码。

### 2. 为什么做这一步

1. **复用性**：如果每次调用大模型都手写一遍网络请求，代码会重复又混乱。封装成一个类，后面一行导入就能用。
2. **稳定性**：网络请求偶尔会超时、失败，加上自动重试机制，不用手动重新运行，程序自己就能修复临时故障。
3. **统一性**：所有大模型调用都走同一个入口，以后换模型、改地址、加日志，只改这一个文件就行。

### 3. 更新依赖并重新安装

需要两个新库：`requests`（发 HTTP 请求）、`tenacity`（实现自动重试）。`pyproject.toml` 里已经写好，直接重新安装：

```bash
pip install -e .
```

### 4. 编写 `llm_client.py`

在 `src/devagent/` 下新建 `llm_client.py`：

```python
import requests
# 从tenacity导入重试相关的装饰器和配置
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from typing import List, Dict, Any
from src.devagent.config import settings
from src.devagent.exceptions import LLMRequestError

class LLMClient:
    def __init__(self):
        self.llm_base_url = settings.llm_base_url
        self.llm_api_key = settings.llm_api_key
        self.llm_model = settings.llm_model
        self.headers = {
            'Content-Type': 'application/json',
            'Authorization':f"Bearer {self.llm_api_key}"
        }
    @retry(stop=stop_after_attempt(3),
           wait=wait_exponential(multiplier=1, min=1, max=10),
           retry=retry_if_exception_type(requests.exceptions.RequestException)
           )
    def chat(self,meg: List[Dict[str, Any]],) -> dict:

        payload = {
            'messages': meg,
            "model": self.llm_model,
        }

        try:
            response = requests.post(url=self.llm_base_url,
                                 headers=self.headers,
                                 json=payload,
                                 timeout=60
                                 )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise LLMRequestError(f"调用大模型失败：{str(e)}")


llm_client = LLMClient()
```

### 5. 逐块理解

**（1）`__init__`：把配置搬进实例**

从 `settings` 读取接口地址、密钥、模型名，并组装请求头。`Authorization` 用 `Bearer` 认证，`Content-Type` 固定为 `application/json`。

**（2）`@retry`：失败自动重试**

```python
@retry(stop=stop_after_attempt(3),
       wait=wait_exponential(multiplier=1, min=1, max=10),
       retry=retry_if_exception_type(requests.exceptions.RequestException))
```

- `stop_after_attempt(3)`：最多尝试 3 次（首次 + 2 次重试）；
- `wait_exponential(... min=1, max=10)`：等待时间指数递增，最少 1 秒，最多 10 秒，避免把服务器挤爆；
- `retry_if_exception_type(...)`：只有网络请求异常才重试。

**（3）`payload`：请求体**

```python
payload = {
    'messages': meg,
    "model": self.llm_model,
}
```

`messages` 是对话历史，格式为：

```python
[{"role": "user", "content": "你好"}]
```

**（4）`requests.post`：真正发请求**

```python
response = requests.post(url=self.llm_base_url,
                         headers=self.headers,
                         json=payload,
                         timeout=60)
```

- `url` 直接用 `.env` 里的完整地址，不再拼接 `/chat/completions`；
- `timeout=60`：60 秒超时，避免程序一直卡住。

**（5）`raise_for_status()` + `response.json()`**

状态码是 4xx / 5xx（比如密钥错、服务不可用）时自动抛异常；成功则返回解析好的 JSON 字典。

**（6）统一异常**

```python
except requests.exceptions.RequestException as e:
    raise LLMRequestError(f"调用大模型失败：{str(e)}")
```

把 `requests` 的原生异常包装成项目自己的 `LLMRequestError`，上层只认项目异常。

**（7）模块级单例**

```python
llm_client = LLMClient()
```

模块导入时就创建一个全局实例，后面直接 `from devagent.llm_client import llm_client` 使用，不用每次新建。

### 6. 验证调用

在 `test/` 下新建 `llm_client_test.py`：

```python
from src.devagent.llm_client import LLMClient

def test_llm_client(content:str):
    print("loading...")
    messages = [
        {"role": "user", "content": content},
    ]
    res = LLMClient().chat(messages)

    ans = res["choices"][0]["message"]["content"]
    print(ans)

if __name__ == '__main__':
    test_llm_client("用一句话解释什么是api调用")
```

在**项目根目录**运行：

```bash
python test/llm_client_test.py
```

预期结果：

```text
loading...
API 调用就是你的程序向另一个服务发一个请求，对方处理后把结果返回给你。
```

终端先打印 `loading...`，稍等几秒后打印出模型的回答，没有任何报错，说明网络请求、重试机制、配置读取、异常处理都正常工作。

### 7. 常见问题排查

1. **401 Unauthorized**：API 密钥填错了。检查 `.env` 里的 `LLM_API_KEY`，确认没有多余空格。
2. **404 Not Found**：检查 `LLM_BASE_URL` 和模型名是否正确，路径有没有多写或少写。
3. **连接超时**：检查网络能否访问对应平台，或者换一个国内可访问的大模型 API。
4. **超时重试没生效**：确认 `@retry` 装饰器写在函数定义上方，没有缩进错误；同时注意本项目的已知问题（见下一节第 1 条）。

### 8. 本项目实际踩过的坑

1. **重试实际上不会触发（已知问题，暂未修改）**
   `@retry` 只对 `requests.exceptions.RequestException` 生效，但函数内部已经把该异常 `raise` 成了 `LLMRequestError`。tenacity 看到的是 `LLMRequestError`，不匹配重试条件，所以网络失败时不会重试。
   如果要让重试生效，需要调整异常转换与重试条件的配合（例如把重试条件改为 `LLMRequestError`，或只对未包装的异常重试）。当前阶段先记录，不改代码。

2. **`self.model` → `self.llm_model`**
   `__init__` 里属性名是 `llm_model`，`payload` 里如果写成 `self.model` 会直接 `AttributeError`。已修正。

3. **`'message'` → `'messages'`**
   OpenAI 兼容接口的请求字段是 `messages`（复数）。写成单数会被服务端判为参数错误。已修正。

4. **`LLM_BASE_URL` 是完整地址**
   本项目 `.env` 里写的是 `https://api.siliconflow.cn/v1/chat/completions`，所以代码里 `requests.post(url=self.llm_base_url, ...)` 直接使用，不能再拼 `/chat/completions`，否则会变成 `.../chat/completions/chat/completions`。

5. **`from src.devagent...` 与 `from devagent...` 混用**
   与小结二第 4 条相同：`src` 不是包，会加载两份模块。当前测试脚本先能跑通，后续统一改为 `from devagent...`。

### 9. 验收清单

- [x] `.venv` 创建并激活，`python --version` 为 3.12.14；
- [x] `pip install -e .` 安装成功；
- [x] `.env` 三项配置能被 `settings` 正确读取；
- [x] `exceptions.py` 定义 `DevAgentBaseError` 和 `LLMRequestError`；
- [x] `LLMClient().chat(messages)` 能拿到模型返回；
- [x] 测试脚本能打印出模型回答；
- [ ] 重试机制真正生效（已知问题，待后续修正）；
- [ ] 导入路径统一为 `from devagent...`（待后续统一）。

### 10. 小结

小结三把「调用大模型」这件事收口到了一个类里：配置从 `settings` 来，请求走 `requests`，失败有 `tenacity` 兜底，异常统一成 `LLMRequestError`。

到这里，第一阶段的前三个小结完成：**环境 → 配置/异常 → 模型调用** 的最小链路已经打通。下一个小结（小结四）会把「工具」接进来，跑通第一条完整的问答链路。

---

## 小结四：第一个工具与最简问答链路

### 1. 本小结目标

把「读取本地文件」封装成一个工具函数，再写一个 `simple_qa.py`，把「读文件 → 拼提示词 → 调大模型 → 取回答」串成第一条完整的问答链路。

本小结产出：

- `src/devagent/tools/file_tools.py`：`read_file()` 工具；
- `simple_qa.py`：最简问答脚本；
- `test/file_tools_test.py`：工具测试脚本。

### 2. 工具的本质

大模型本身只能看到「你发给它的文本」，它看不到你电脑上的文件，也不能直接执行命令。所以需要工具：

> **工具本质上就是一个普通的 Python 函数**，负责替模型完成「本地才能做」的动作，比如读文件、搜代码、跑测试、查数据库。

本小结的链路是「手动调用工具」：

```text
用户问题
   │
   ▼
simple_qa.py 判断有没有传文件路径
   │
   ├── 有路径 ──▶ read_file() 读出文件内容
   │
   ▼
把「文件内容 + 问题」拼成 prompt
   │
   ▼
llm_client.chat(messages) 调用大模型
   │
   ▼
从返回 JSON 里取出回答，返回给用户
```

注意：这一小结里，**是代码决定要读哪个文件**，模型并不参与「选工具」的决策。让模型自己决定调用哪个工具，是第二阶段 Function Calling 的内容。

### 3. 创建 tools 包

在 `src/devagent/` 下新建 `tools/` 目录，并放入一个空的 `__init__.py`：

```text
src/devagent/
├── __init__.py
├── config.py
├── exceptions.py
├── llm_client.py
└── tools/
    ├── __init__.py
    └── file_tools.py
```

`__init__.py` 的作用是告诉 Python：`tools` 是一个可以导入的包。

### 4. 编写 `read_file` 工具

在 `src/devagent/tools/file_tools.py` 中写入：

```python
import os
from ..exceptions import DevAgentBaseError


def read_file(path):
    if not os.path.exists(path):
        raise DevAgentBaseError("File not found: {}".format(path))

    if not os.path.isfile(path):
        raise DevAgentBaseError("its not file: {}".format(path))

    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return content
    except Exception as e:
        raise DevAgentBaseError("文件读取失败: {}".format(e))
```

### 5. 逐块理解

**（1）先判断路径是否存在**

```python
if not os.path.exists(path):
    raise DevAgentBaseError("File not found: {}".format(path))
```

如果路径不存在，直接抛项目自己的异常，而不是让 `open()` 抛出一长串系统错误。

**（2）再判断是不是文件**

```python
if not os.path.isfile(path):
    raise DevAgentBaseError("its not file: {}".format(path))
```

路径存在，但可能是文件夹。`isfile()` 只对普通文件返回 `True`。

**（3）读取文件**

```python
with open(path, "r", encoding="utf-8", errors="ignore") as f:
    content = f.read()
```

- `encoding="utf-8"`：按 UTF-8 解码；
- `errors="ignore"`：遇到无法解码的字节就跳过，避免直接报错（代价是可能丢字符，后面处理二进制文件时要改进）；
- `with` 会自动关闭文件。

**（4）统一异常**

读取失败时包装成 `DevAgentBaseError`，这样上层只需要认项目自己的异常类型。

**（5）返回值**

`read_file()` 返回的是**字符串**，正好可以拼进 prompt。

### 6. 验证工具

在 `test/` 下新建 `file_tools_test.py`：

```python
from src.devagent.tools.file_tools import read_file

if __name__ == '__main__':
    content = read_file("/Users/mac/Documents/DevAgent/src/devagent/config.py")
    print(content)
```

在项目根目录运行：

```bash
python test/file_tools_test.py
```

预期结果：终端完整打印出 `config.py` 的内容。说明工具能正常读文件。

### 7. 编写最简问答脚本 `simple_qa.py`

在项目根目录新建 `simple_qa.py`：

```python
from src.devagent.tools.file_tools import read_file
from src.devagent.llm_client import llm_client


def simple_file_qa(question, path=None):
    if not path:
        content = ""
    else:
        print("正在读取文件。。。")
        content = read_file(path)

    print("正在调用大模型分析。。。")
    messages = [
        {
            "role":"user",
            "content":f"""
            请根据以下内容回答问题：
            文件内容：
            {content}
            问题：
            {question}
            """
        }
    ]

    result = llm_client.chat(messages)
    answers = result["choices"][0]["message"]["content"]
    return answers

if __name__ == '__main__':
    # ans = simple_file_qa(path = "/Users/mac/Documents/DevAgent/src/devagent/config.py", question="从最基础的底层原理解释一下这段代码，500字以内")
    ans2 = simple_file_qa(question="距离跨年还有几天")
    print(ans2)
```

### 8. 逐块理解

**（1）`path=None` 表示「不读文件」**

```python
def simple_file_qa(question, path=None):
    if not path:
        content = ""
```

`if not path` 同时覆盖 `None` 和空字符串两种情况，比 `if path == ""` 更稳。

**（2）有路径才调用工具**

```python
    else:
        print("正在读取文件。。。")
        content = read_file(path)
```

工具在这一步被手动调用，读到的内容存进 `content`。

**（3）把内容和问题拼成 prompt**

```python
    messages = [
        {
            "role":"user",
            "content":f"""
            请根据以下内容回答问题：
            文件内容：
            {content}
            问题：
            {question}
            """
        }
    ]
```

`f"""..."""` 会把 `content` 和 `question` 直接替换进字符串。这是最朴素的「检索增强」：先从本地拿到资料，再让模型基于资料回答。

**（4）调用大模型**

```python
    result = llm_client.chat(messages)
```

直接复用小结三封装好的全局单例 `llm_client`，不重复写网络请求。

**（5）从返回结果里取回答**

```python
    answers = result["choices"][0]["message"]["content"]
    return answers
```

OpenAI 兼容接口的返回结构：

```text
result["choices"][0]["message"]["content"]
        │            │          │        │
      候选列表     第 1 个     消息对象   正文
```

### 9. 验证两种用法

**用法一：带文件提问**

```python
ans = simple_file_qa(
    path="/Users/mac/Documents/DevAgent/src/devagent/config.py",
    question="从最基础的底层原理解释一下这段代码，500字以内",
)
print(ans)
```

预期结果：

```text
正在读取文件。。。
正在调用大模型分析。。。
（模型基于 config.py 内容给出的解释）
```

**用法二：不带文件，纯问答**

```python
ans2 = simple_file_qa(question="用一句话解释什么是 API 调用")
print(ans2)
```

预期结果：

```text
正在调用大模型分析。。。
（模型的直接回答）
```

在项目根目录运行：

```bash
python simple_qa.py
```

### 10. 本小结踩过的坑 / 已知问题

1. **参数顺序反了（已修）**
   最初定义是 `simple_file_qa(question, path="")`，调用却写成 `simple_file_qa("文件路径", "问题")`，导致 `question` 变成路径、`path` 变成问题，`read_file()` 直接抛 `File not found`。
   现在统一用关键字传参：

   ```python
   simple_file_qa(path="...", question="...")
   ```

   这样即使以后调整参数顺序也不会传错。

2. **无文件时 prompt 里仍有空的「文件内容：」**
   当前 `content = ""`，提示词会变成「文件内容：\n问题：...」。模型通常能理解，但容易答偏。后面可以给「有文件 / 无文件」准备两套提示词。学习阶段先不处理。

3. **文件内容一次性全塞进 prompt**
   `config.py` 这种小文件没问题；读大文件会超出上下文窗口，也会消耗大量 token。后续第三阶段做代码切块 / 检索时再解决。

4. **测试脚本的 `src` 导入问题**
   用 `python test/xxx.py` 运行时，`sys.path` 的第一项是 `test/`，可能出现：

   ```text
   ModuleNotFoundError: No module named 'src'
   ```

   临时办法：在项目根目录加 `PYTHONPATH=.` 运行，或改用：

   ```python
   from devagent.tools.file_tools import read_file
   ```

   因为项目已经 `pip install -e .`，`devagent` 包本身是可导入的。学习阶段先记录，后续统一调整导入路径。

5. **没有捕获异常、没有校验返回结构**
   `read_file()` 的 `DevAgentBaseError`、`llm_client` 的 `LLMRequestError` / `RetryError` 目前都会直接冒出来；`result["choices"][0]` 也假设结构一定正确。后面做 CLI 时再统一处理。

6. **`read_file` 可以读任意路径**
   现在传 `/etc/passwd` 也能读。作为本地学习脚本问题不大，后面接入 Web / Agent 工具时，必须限制在代码仓库根目录内。

7. **示例问题「距离跨年还有几天」不是工具问题**
   模型没有实时日期能力，也没有联网工具，答案不可靠。这属于测试用例选择，不是代码 bug。

### 11. 本小结验收清单

- [x] `tools/` 包和 `__init__.py` 创建完成；
- [x] `read_file()` 能读出 `config.py` 的内容；
- [x] `simple_file_qa(path=..., question=...)` 能基于文件回答；
- [x] `simple_file_qa(question=...)` 能不带文件直接回答；
- [x] 参数顺序已修正，统一使用关键字传参；
- [ ] 模型自动选择工具（第二阶段 Function Calling）；
- [ ] 大文件切块 / 检索（第三阶段 RAG）。

### 12. 小结

小结四把前面三块基础设施真正串了起来：

```text
环境与依赖
   │
配置 / 异常
   │
LLM 客户端
   │
本地工具 read_file
   │
simple_qa：问题 → 读文件 → 拼 prompt → 调模型 → 回答
```

第一阶段到这里完成（4/16）。当前能力边界：

- 工具是**代码手动调用**的，模型不参与决策；
- 文件内容**一次性**塞进 prompt，没有检索、没有分块；
- 没有会话记忆，每次问答都是独立的；
- 没有 CLI / Web 入口。

这正好对应下一阶段要解决的问题：

| 第二阶段小结 | 要解决的问题 |
| --- | --- |
| 工具标准化改造 | 给工具加名称、描述、参数说明，让模型「看得懂」 |
| Function Calling 核心逻辑 | 让模型自己决定调用哪个工具，手写调用循环 |
| 结构化输出与出处标注 | 回答里带上文件路径，方便核对 |
| CLI 命令行入口 | 终端直接 `devagent "问题"` |

---

# 第二阶段：规范篇——自动工具调用 Agent

第二阶段目标：从「代码手动调用工具」过渡到「模型自动决定调用工具」。

当前进度：工具注册表、Agent 框架已搭建，待完善 `llm_client` 对 `tools` 的支持并跑通闭环。

---

## 小结五：工具标准化改造

### 1. 本小结目标

给工具函数加上**元数据描述**，把工具封装成大模型能看懂的「说明书」，为后续 Function Calling 做准备。

### 2. 为什么要标准化

小结四里，工具是代码**手动**调用的：`simple_qa.py` 自己决定要不要读文件、读哪个文件。

到了第二阶段，我们要让**大模型自己决定**调用哪个工具、传什么参数。如果模型连「有哪些工具」都不知道，它就没法做决策。

所以第一步是：用统一的格式，把工具的「名字、作用、参数」描述清楚，再把这个描述发给大模型。

### 3. 工具注册表 `tool_registry.py`

在 `src/devagent/tools/` 新建 `tool_registry.py`：

```python
from .file_tools import read_file

# 所有工具的描述清单，格式严格遵循大模型 Function Calling 规范（OpenAI Tools 格式）
TOOLS_DEFINITION = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取本地指定路径的文本文件内容，用于查看代码文件、配置文件等文本内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "要读取的文件的路径，可以是相对路径或绝对路径"
                    }
                },
                "required": ["file_path"]  # 必填参数
            }
        }
    }
]

# 工具名字 → 实际执行函数的映射表
# 大模型返回要调用的工具名，我们靠这个表找到真正要执行的函数
TOOL_FUNCTIONS = {
    "read_file": read_file
}
```

### 4. `TOOLS_DEFINITION` vs `TOOL_FUNCTIONS`

这两个概念是第二阶段最容易混淆的点，务必要分清：

| 名称 | 类型 | 用途 | 使用方 |
| --- | --- | --- | --- |
| `TOOLS_DEFINITION` | `list` | 工具的「说明书」（JSON Schema），描述工具名、描述、参数结构、必填项等 | 发给大模型（API 请求的 `tools` 字段） |
| `TOOL_FUNCTIONS` | `dict` | 工具名 → Python 实际函数的映射 | 我们自己的代码（解析到 `tool_calls` 后，用它找到真正要执行的函数） |

简单来说：**`TOOLS_DEFINITION` 是「告诉模型有啥」，`TOOL_FUNCTIONS` 是「代码怎么调」**。

### 5. `properties` 里的键名很关键

`parameters.properties` 里的每一个键名，就是**模型调用工具时实际传进来的参数名**。

大模型会严格按照这个 schema 生成 `arguments`：

```json
{"file_path": "/Users/mac/Documents/DevAgent/src/devagent/config.py"}
```

如果我们用 `TOOL_FUNCTIONS["read_file"](**tool_args)` 去调用，而 `read_file` 的函数形参是 `path`，就会报：

```text
TypeError: read_file() got an unexpected keyword argument 'file_path'
```

**结论：Schema 里的参数键名必须和函数的形参名完全一致。**

- **键名（如 `file_path`）**：决定能不能传进去（直接影响能否调用成功）
- **`description`（描述文字）**：只影响模型「要不要选这个工具」「用什么值」，不会影响 Python 传参

统一方式有三种：

1. **改 schema**：把 `file_path` 改成 `path`，和函数保持一致（最省事）
2. **改函数**：把 `read_file(path)` 改成 `read_file(file_path)`，和 schema 保持一致
3. **加参数映射**：在执行工具前，把 `{"file_path": ...}` 转成 `{"path": ...}` 再传入（最通用）

### 6. 小结

小结五只做一件事：**工具标准化**。把「普通 Python 函数」变成「带元数据的工具」，让模型有了「可用工具清单」。

---

## 小结六：Function Calling 核心逻辑

### 1. 本小结目标

搭建 `ToolAgent`，实现「模型自动决定是否调用工具 → 执行工具 → 把结果发回大模型 → 再次思考 → 给出最终答案」的最小闭环。

### 2. 为什么做这一步

小结四是「我问要不要读文件，我来决定」。小结六要变成「我问问题，模型自己决定要不要调工具、调哪个工具」。

这才是 Agent 的雏形：**从「命令式调用」走向「自主决策」**。

### 3. Agent 框架 `tool_agent.py`

在 `src/devagent/agent/` 下新建 `tool_agent.py`：

```python
import json
from devagent.llm_client import llm_client
from devagent.tools.tool_registry import TOOLS_DEFINITION, TOOL_FUNCTIONS

class ToolAgent:
    def __init__(self):
        self.system_prompt = """
        你是一个代码仓库助手，可以调用工具来读取本地文件，然后基于文件内容回答用户的问题。
规则：
1. 如果问题可以直接回答，就直接回答，不要调用工具
2. 如果需要读取文件才能回答，请调用 read_file 工具
3. 调用工具时，参数必须准确，文件路径要正确
4. 最终回答要基于工具返回的内容，不要编造信息
        """.strip()

    def run(self, user_query: str) -> str:
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_query},
        ]

        max_try = 5
        for _ in range(max_try):
            response = llm_client.chat(messages)
            assistant_msg = response["choices"][0]["message"]
            messages.append(assistant_msg)

            if "tool_calls" in assistant_msg and assistant_msg["tool_calls"] is not None:
                tool_calls = assistant_msg["tool_calls"]

                for tool_call in tool_calls:
                    tool_name = tool_call["function"]["name"]
                    tool_args_str = tool_call["function"]["arguments"]
                    tool_call_id = tool_call["id"]

                    tool_args = json.loads(tool_args_str)
                    tool_result = TOOL_FUNCTIONS[tool_name](**tool_args)

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call_id,
                        "content": tool_result
                    })
                continue
            else:
                return assistant_msg["content"]

        return "已达到最大思考轮次，未能完成回答。"


tool_agent = ToolAgent()
```

### 4. 外层循环流程

整个 `run` 方法用 `for` 循环模拟「多轮思考」：

```text
轮次 1
├── 把 [system, user] 发给大模型
├── 拿到 assistant_msg，追加到 messages
└── 如果有 tool_calls → 执行工具 → 追加 role:"tool" 消息 → continue（不返回，进入下一轮）

轮次 2
├── 把 [system, user, assistant(tool_calls), tool(结果)] 全量发给大模型
├── 拿到 assistant_msg，追加到 messages
└── 如果无 tool_calls → return assistant_msg["content"]（最终回答）
```

关键点：

- **每一轮都发全量 `messages`**：大模型需要看到「之前想干啥」「刚才调用了什么工具」「工具返回了什么」，才能接着思考并给出答案。
- **`continue` 的作用**：跳过本轮剩余代码，直接进入下一次循环。意思是「工具已处理完，再开一回合让大模型思考」。
- **`max_try = 5`**：限制最大轮次，防止模型一直调用工具导致死循环。
- **正常场景大多是 1～2 轮**：要用工具就至少 2 轮（决定调用 + 基于结果回答），不需要工具就 1 轮直接返回。

### 5. `json.loads` 和 `**` 解包

大模型返回的 `tool_calls[].function.arguments` 是 **JSON 字符串**，而不是 Python 字典：

```python
tool_args_str = tool_call["function"]["arguments"]  # '{"file_path": "..."}'
tool_args = json.loads(tool_args_str)               # {"file_path": "..."}
tool_result = TOOL_FUNCTIONS[tool_name](**tool_args) # 解包成关键字参数
```

- `json.loads()`：**解析**，把 JSON 字符串还原成 Python 数据结构
- `**tool_args`：**字典解包**，把字典的键值对拆成 `key=value` 形式传给函数

### 6. 测试与当前 Bug

用 `test/test_tool_agent.py` 测试时，模型返回了 XML 而不是标准的 `tool_calls`：

```xml
<tool_call>
<function=read_file>
<parameter=path>
src/devagent/config.py
</parameter>
</function>
</tool_call>
```

这说明 **Function Calling 协议没生效**。

原因：

| Bug | 分析 | 修复思路 |
| --- | --- | --- |
| **1. `llm_client.chat` 没支持 `tools`** | 现在只拼 `messages`、`model`，请求里完全没有 `tools` 字段。 | 给 `chat` 加 `tools=None, tool_choice="auto", temperature=0.1` 参数，传入时加入 `payload["tools"]`、`payload["tool_choice"]` |
| **2. `ToolAgent` 没传 `tools`** | `llm_client.chat(messages)` 没传工具定义，大模型根本不知道有这个工具。 | 改成 `llm_client.chat(messages, tools=TOOLS_DEFINITION, tool_choice="auto")` |
| **3. 用错映射表** | 现在代码里有 `TOOLS_DEFINITION[tool_name](**tool_args_str)` 的写法，`TOOLS_DEFINITION` 是列表不是函数映射表。 | 改用 `TOOL_FUNCTIONS[tool_name](**tool_args)`，且要先 `json.loads` 再解包 |
| **4. 参数名不一致** | `tool_registry` 用 `file_path`，`read_file` 用 `path`，会导致 `TypeError`。 | 两边统一（要么都用 `path`，要么都用 `file_path`，或加参数映射） |
| **5. 未处理工具异常** | 工具抛异常会直接中断整个循环。 | 用 `try/except` 捕获，转成字符串（如 `"工具执行出错：..."`）放进 `role: "tool"` 的 `content`，让模型根据错误信息决定下一步 |

**核心结论：只有在请求里带上 `tools=[...]`，OpenAI 兼容接口才会走 Function Calling，才会返回 `message.tool_calls`（JSON 格式）。不传的话，大模型只会用它自己习惯的方式“模拟”工具调用（比如 XML）。**

### 7. 本小结验收清单

- [x] `tool_registry.py` 创建完成，`TOOLS_DEFINITION` 和 `TOOL_FUNCTIONS` 都有定义
- [x] `ToolAgent` 框架搭建完成（消息历史、循环、工具调用、结果回传）
- [x] 理解 `json.loads` + `**`、循环 + `continue`、全量消息历史的逻辑
- [ ] `llm_client.chat` 支持 `tools` 并传入请求
- [ ] `ToolAgent` 正确用 `TOOL_FUNCTIONS` 调用工具、解析 `tool_calls`
- [ ] 参数名统一，能成功跑通「问文件 → 调用工具 → 回答」闭环
- [ ] 工具异常有兜底处理

### 8. 小结

小结六标志着从「手动调用工具」到「自动工具调用」的思路转变：

```text
小结四：代码说「要读文件」→ 调用 read_file → 拼 prompt → 回答（命令式）
小结六：大模型说「要读文件」→ 解析 tool_calls → 调用 read_file → 把结果发回去 → 大模型回答（决策式）
```

现在的最大差距就是**没把 `tools` 真正发出去**。等把 `llm_client` 和 `ToolAgent` 修好，模型就能按 OpenAI Function Calling 的规范返回 `tool_calls`，整个 Agent 才能真正跑起来。

当前状态：**理论走通，代码闭环待修复**。

---

## 小结七：结构化输出与出处标注

### 1. 本小结目标

**不改核心工具调用逻辑**，只通过优化提示词，强制大模型按固定格式回答，并且必须标注答案来自哪个文件。

做完之后，Agent 的回答从「随意聊天」变成「格式统一、来源可追溯的专业回答」——这也是代码助手最核心的价值。

### 2. 为什么要做这一步

- **可验证**：代码助手的回答必须有依据。标注出处后，你可以直接打开对应文件核对，防止模型编造。
- **更可控**：固定格式方便后续做 CLI 美化、网页展示，不用再从杂乱文本里抠信息。
- **低成本提升**：全程不改循环逻辑，只靠提示词工程就能明显提升质量。

重点：`tool_agent.py` 的核心循环**一行不改**，只替换 `system_prompt`。

### 3. 核心做法：只改提示词

```text
上一节：能调工具了，但输出是自由发挥的自然语言
本节：  工具照旧调，但最终回答必须套进「### 回答 / ### 信息来源」模板
```

### 4. 强制输出格式的系统提示词

打开 `src/devagent/agent/tool_agent.py`，替换 `self.system_prompt`：

```python
self.system_prompt = """
你是一个专业的代码仓库助手，你可以调用工具读取本地文件，基于文件内容回答用户问题。

【核心规则】
1. 能直接回答的问题直接回答，不要调用工具；必须读取文件才能回答的问题，先调用工具获取内容再回答。
2. 绝对不编造代码、不编造文件内容，所有结论必须来自读取到的文件。
3. 回答必须严格按照下面的固定格式输出，不得更改结构。

【输出格式】
### 回答
（在这里写清晰、准确的答案，分点说明更清楚）

### 信息来源
- 文件路径：xxx/xxx.py
- 相关说明：答案来自该文件的哪些部分
""".strip()
```

### 5. 加 Few-Shot 示例提升合规率

只写「格式要求」，模型偶尔仍会跑偏。在提示词里给一个**正确回答的例子**（Few-Shot），能大幅提升格式合规率：

```python
self.system_prompt = """
你是一个专业的代码仓库助手，你可以调用工具读取本地文件，基于文件内容回答用户问题。

【核心规则】
1. 能直接回答的问题直接回答，不要调用工具；必须读取文件才能回答的问题，先调用工具获取内容再回答。
2. 绝对不编造代码、不编造文件内容，所有结论必须来自读取到的文件。
3. 回答必须严格按照固定格式输出，不得更改结构。

【正确输出示例】
### 回答
- 该文件定义了一个 Settings 配置类，用于读取环境变量
- 类中包含 llm_base_url、llm_api_key、llm_model 三个配置字段
- 最后创建了一个全局的 settings 实例供其他模块调用

### 信息来源
- 文件路径：src/devagent/config.py
- 相关说明：答案基于文件中 Settings 类的完整定义

【现在开始处理用户问题】
""".strip()
```

小知识：**明确规则 + 给出示例**，不换模型、不加代码，就能显著提升效果，这是最基础的提示词工程。

### 6. 验证

```bash
python test_tool_agent.py
```

成功标准：

- 回答自动分成「### 回答」和「### 信息来源」两部分
- 信息来源里准确标注了读取的文件路径
- 回答内容和文件实际情况一致，没有编造

多试几个问题，观察格式与来源是否稳定：

```text
src/devagent/exceptions.py 里定义了几个异常类？
llm_client.py 里的 chat_completion 方法有什么参数？
```

### 7. 常见问题排查

| 现象 | 原因 / 排查方向 |
| --- | --- |
| 模型仍不按格式输出 | 调低 `temperature`（本项目默认 0.1）；把格式要求写得更靠前、更醒目；多加一个示例；明确说「不按格式即为错误」 |
| 来源标注错误 | 检查工具结果是否正确加入对话历史；提示词强调「没调用工具就写『无需调用工具』」 |
| 调了工具但回答没用到结果 | 提示词补充「最终回答必须完全基于工具返回的内容」 |

### 8. 本项目实际落地：把格式约束变成代码校验

课程里靠提示词「软约束」，服务化之后我们把它落成了**代码硬校验**，核心在 `src/devagent/agent/parser.py`：

- `parse_answer(content)`：用正则从回答里拆出「### 回答」「### 信息来源」，并抽出所有文件路径。
  - `ANSWER_RE` / `SOURCE_RE`：按 `### 回答`、`### 信息来源` 切块
  - `PATH_RE`：匹配 `xxx.py / .md / .toml / .json ...` 形式的路径
- `validate_sources(parsed, allowed_path)`：校验出处是否「有」且「在本次检索结果内」，返回 `{ok, problems}`。
- `collect_allowed_paths(messages)`：从工具输出（`文件路径：` 行）里收集本次允许引用的文件集合。

> 这就是「出处标注」从提示词约定升级为**可程序化校验**的过程：模型说答案来自某文件，代码会核对这个文件是否真的被读过。

### 9. 本小结验收清单

- [x] 理解「只改提示词、不动循环」也能显著提质
- [x] 掌握固定输出格式（`### 回答` / `### 信息来源`）
- [x] 会用 Few-Shot 示例提升合规率
- [x] 了解 `parser.py` 中 `parse_answer` / `validate_sources` 的校验思路

### 10. 小结

小结七是「零代码改动」的质量升级：

```text
小结六：大模型会自己调工具了，但回答是自由文本
小结七：在同一套循环上，用提示词把回答「格式化 + 可追溯」
```

第二阶段到这里还剩最后一步：把它封装成真正的命令行工具。

---

## 小结八：CLI 命令行入口

### 1. 本小结目标

把智能体封装成真正的命令行工具，以后不用写测试脚本，直接在终端输入 `devagent "你的问题"` 就能运行。

这是第二阶段的收尾——做完你就拥有了一个可直接在终端使用的、带自动工具调用的代码问答助手。

### 2. 为什么要做这一步

- **更像产品**：不用每次写 Python 测试文件，像 `git`、`pip` 一样直接调用。
- **标准化入口**：所有功能走统一命令入口，后续加功能只需加子命令。
- **Python 项目标准技能**：把 Python 代码打包成命令行工具，是工业级项目的必备能力。

重点：之前所有核心代码（工具、Agent、LLM 客户端）**一行不改**，只加一个入口文件和一行配置。

### 3. 编写 CLI 入口 `cli.py`

在 `src/devagent/` 下新建 `cli.py`（本项目当前实现如下）：

```python
import argparse
from .agent.tool_agent import tool_agent


def main():
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(
        description="DevAgent - 你的代码仓库智能助手"
    )

    # 位置参数：用户的问题
    parser.add_argument(
        "query",
        help="你想问的问题，比如 'src/devagent/config.py 是干嘛的'"
    )

    args = parser.parse_args()

    print("=" * 50)
    print("🤖 DevAgent 代码智能助手")
    print("=" * 50)
    print(f"你的问题：{args.query}")
    print("-" * 50)

    try:
        answer = tool_agent.run(args.query)
        print("\n" + answer)
    except Exception as e:
        print(f"\n❌ 执行出错：{str(e)}")


if __name__ == "__main__":
    main()
```

### 4. 注册命令行脚本 `[project.scripts]`

打开根目录 `pyproject.toml`，在 `[project]` 后新增：

```toml
[project.scripts]
devagent = "devagent.cli:main"
```

含义：终端输入 `devagent` 时，执行 `devagent.cli` 模块里的 `main` 函数。

### 5. 重新安装让命令生效

改了打包配置，必须重新安装一次，脚本才会被注册：

```bash
pip install -e .
```

安装后即可使用 `devagent` 命令（仅限当前虚拟环境内）。

### 6. 验证（第二阶段最终验收）

问题带空格**必须用引号括起来**：

```bash
devagent "src/devagent/config.py 这个文件定义了什么？"
```

成功标准：

- 打印欢迎标题和你的问题
- 自动调用 `read_file` 工具
- 输出结构化回答，含「回答」与「信息来源」两部分
- 全程不写任何 Python 测试代码，一条命令搞定

多试几个：

```bash
devagent "1+1等于几"
devagent "llm_client.py 里有什么方法？"
devagent "项目里的异常类有哪些？"
```

### 7. 常见问题排查

| 现象 | 排查方向 |
| --- | --- |
| 提示「devagent 不是内部或外部命令」 | 确认虚拟环境已激活（开头有 `.venv`）；确认执行过 `pip install -e .` 且无报错；重启终端 |
| 报错「参数太多」 | 问题里有空格必须用引号括起来 |
| 和测试脚本效果不一样 | 确认调用的是同一个 `tool_agent`（核心逻辑没改，效果应一致） |

### 8. 第二阶段完整总结

对比第一阶段，项目发生了质的变化：

```text
从手动到自动：第一阶段人手动指定文件/调工具；现在大模型自己决策、自己调工具
从混乱到规范：回答有固定格式、带信息来源，专业可验证
从脚本到产品：从只能跑测试脚本，变成可直接用的命令行工具
```

层层叠加、没有任何一步推翻重来：

```text
底层：Phase0 的配置 / 异常 / LLM 客户端
中层：第一阶段的 read_file 工具
上层：工具注册 → Function Calling 循环 → 提示词优化
外层：CLI 命令行入口
```

### 9. 下一阶段预告

第三阶段「数据篇：知识库 + 记忆」解决当前两个核心痛点：

- **只能读单个文件**：现在必须告诉它文件名；下一阶段把整个代码仓库做成知识库，让它自己搜到相关文件。
- **没有记忆**：现在每次提问都是全新的；下一阶段加会话记忆，支持多轮连续对话。

### 10. 小结

小结八完成，第二阶段「规范篇：自动工具调用 Agent」收官：**你拥有了一个能在终端直接用的代码问答助手**。下一站进入第三阶段·小结 9：代码仓库扫描与切块。

---

# 第三阶段：数据篇——知识库 + 记忆

第三阶段目标：让 Agent 从「知道文件名才会读」升级为「自己搜到相关代码」，并支持多轮会话记忆。

---

## 小结九：代码仓库扫描与切块

### 1. 本小结目标

实现 RAG 的第一步「数据预处理」：

1. **扫描**整个代码仓库，找出所有有效代码文件（自动跳过 `.venv`、`.git` 等无用目录）
2. **切块**：把长文件切成大小合适、块间带重叠的文本块，防止上下文断裂

### 2. 为什么先做这一步

现在 Agent 的局限是「你必须告诉它文件名」。面对陌生大项目根本无从下手。要做 RAG，就得先把所有代码变成可检索的「书页」。

大白话类比：先把所有书收集起来（扫描），再把每本书拆成一页页带页码的纸（切块），后面才能编目放进书架（向量库）。

### 3. 扫描器 `rag/scanner.py`

```python
IGNORE_DIRS = {".git", ".venv", "__pycache__", ".idea", ".vscode",
               "node_modules", "dist", "build", "data"}
ALLOWED_EXTENSIONS = {".py", ".md", ".txt", ".toml", ".json", ".yaml",
                      ".yml", ".js", ".ts", ".html", ".css", ...}

def scan_repo(repo_path: str) -> list[dict[str, str]]:
    # os.walk 遍历；dirs[:] = [...] 原地过滤（关键）
    # 按扩展名筛选；utf-8 + errors="ignore" 读取；空文件跳过
```

关键点：`dirs[:] = [...]` 必须**原地修改**，重新赋值 `dirs = [...]` 不会影响 `os.walk` 的遍历，等于没过滤。

### 4. 分块器 `rag/splitter.py`

```python
def split_text(content, chunk_size=500, chunk_overlap=100):
    # 滑动窗口切分，下一块起点前移 (chunk_size - chunk_overlap)
def split_files(files, chunk_size=500, chunk_overlap=100):
    # 批量切分，每块带上 file_path + chunk_index + content
```

为什么要重叠：一句话若刚好被切在两块边界，没重叠就两块都读不懂；留重叠保证上下文连贯。

### 5. 验证

```bash
python test_scan_split.py
```

成功标准：能扫描到项目全部有效文件；切出多个块；每块带路径和序号。

### 6. 踩坑

| 现象 | 排查 |
| --- | --- |
| 扫描文件特别多 | `IGNORE_DIRS` 没生效，检查是否写成 `dirs[:] = ...` |
| 中文乱码 | 已用 `utf-8 + errors="ignore"`；特殊编码会跳过并告警 |
| 块太碎/太大 | 调 `chunk_size`、`chunk_overlap`，代码项目一般 500–1000 字符一块 |

### 7. 小结

RAG 的数据预处理完成：**能自动遍历仓库 + 能把长文件切成带重叠的块**。下一节接入向量库，把「书页」变成可语义搜索的向量。

---

## 小结十：向量数据库接入

### 1. 本小结目标

接入 Chroma 轻量向量库，把切好的文本块转成向量存进去，实现**语义检索**：输入一句话，自动找出意思最相关的代码片段。

### 2. 两个核心概念

- **嵌入（Embedding）**：把文本转成一串数字（向量），意思越近，向量距离越近。「配置文件」和 `config.py` 字面不同，但向量很接近。
- **向量数据库**：专门存向量、快速算相似度。Chroma 不用装服务，本地文件即可跑。

从「被动读取」升级为「主动检索」。

### 3. 依赖

```toml
"chromadb>=0.5.0",
"sentence-transformers>=2.7.0"
```

```bash
pip install -e .
```

### 4. 向量库封装 `rag/vector_store.py`

```python
class VectorStore:
    def __init__(self, persist_dir="./data/vector_db", collection_name="code_knowledge"):
        os.makedirs(persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.embedding_func = SentenceTransformerEmbeddingFunction(
            model_name="BAAI/bge-small-zh-v1.5")
        self.collection = self.client.get_or_create_collection(
            name=collection_name, embedding_function=self.embedding_func,
            metadata={"description": "代码仓库知识库"})

    def add_document(self, chunks):   # 用 upsert，id = 文件路径#chunk_序号
    def search(self, query, top_k=4): # query → 返回 file_path/content/distance
```

- 用 `PersistentClient`：数据落本地文件，重启不丢。
- id 用 `f"{file_path}#chunk_{i}"`：天然去重，重复入库会覆盖而不会堆积。

### 5. 验证

```bash
python test_vector_store.py
```

成功标准：代码块全部入库；搜「配置文件和环境变量」能返回 `config.py` 片段；按相关度排序。

### 6. 踩坑

| 现象 | 排查 |
| --- | --- |
| 模型下载慢/失败 | 配国内镜像（`HF_ENDPOINT=https://hf-mirror.com`），或换小模型 |
| 缺依赖 | 确认 `pip install -e .` |
| 搜索不准 | 调大 `top_k` / 调整切块大小；中文优先 BGE |
| collection 名报错 | 只能 `[a-zA-Z0-9._-]`，3–512 字符，首尾字母数字（不能含 `/`） |

### 7. 小结

RAG 底座完成：**本地持久化向量库 + 整个仓库入库 + 自然语言语义搜索**。下一节把它接进 Agent，做真正的 RAG 问答。

---

## 小结十一：RAG 检索增强问答

### 1. 本小结目标

把向量检索封装成一个**新工具** `search_codebase`，注册进现有工具体系。Agent 从此具备「全局搜代码」能力：不用给文件名，问问题它就自动搜相关片段再回答，并标注来源。

### 2. 为什么这样做

Agent 原有能力：① 简单问题直答；② 知道文件名时读文件。缺的是第三种：**不知道文件名时先全局搜，再回答**。

**不改核心循环**，只做三步：新增工具函数 → 注册 → 更新提示词。

### 3. 检索工具 `tools/rag_tools.py`

```python
from ..rag.vector_store import vector_store

def search_codebase(query: str, top_k: int = 3) -> str:
    results = vector_store.search(query, top_k=top_k)
    # 格式化成文本：--- 相关片段 N ---\n文件路径：...\n相关度：...\n内容：...
    return "\n\n".join(output_parts)
```

注意输出里的 `文件路径：{path}` —— 这是后续「出处校验」收集允许路径的唯一来源。

### 4. 注册工具

在 `tools/tool_registry.py` 里：`TOOLS_DEFINITION` 增加 `search_codebase` 的 schema，`TOOL_FUNCTIONS` 增加 `"search_codebase": search_codebase`。

### 5. 更新提示词

在系统提示词里写明「两个工具 + 使用流程」：先 `search_codebase` 搜，信息不够再 `read_file` 读整文件，最终基于工具结果作答并标注来源。

### 6. 验证

```bash
python test_rag_agent.py       # 不指定文件名，问「项目里的配置是怎么管理的？」
```

成功标准：Agent 自动调 `search_codebase`；结果含 `config.py`；回答准确并标注来源；全程不用手动指定文件名。

### 7. 踩坑

| 现象 | 排查 |
| --- | --- |
| 不调搜索、直接瞎答 | 工具是否注册进 `TOOLS_DEFINITION`；`chat` 是否传了 `tools=`；提示词是否够强制 |
| 搜索结果不相关 | 调大 `top_k`；确认已入库；提问描述更清晰 |
| 编造内容 | 提示词强调「只基于工具结果」；降低 `temperature` |

### 8. 小结

RAG 完整闭环打通：**扫描 → 切块 → 向量化 → 入库 → 提问检索 → 基于真实代码作答并标注来源**。下一节加会话记忆。

---

## 小结十二：会话记忆持久化

### 1. 本小结目标

给 Agent 加「多轮会话记忆」：能记住上一轮聊了什么，不用每次重新描述。

### 2. 为什么做这一步

之前每次提问都是全新的、无状态。但真实对话需要上下文（「它刚才说的那个文件」）。做法是把 `messages` 持久化到磁盘，按 `session_id` 存取。

### 3. 会话管理 `agent/session.py`

```python
class SessionManager:
    def __init__(self, save_dir="./data/sessions"):
        os.makedirs(save_dir, exist_ok=True)

    def save_session(self, session_id, messages):      # 写 {session_id}.json
    def load_session(self, session_id, system_prompt): # 读；不存在则返回 [system]
    def list_sessions(self):                            # 列出所有会话

session_manager = SessionManager()
```

- 每条会话存成 `data/sessions/{session_id}.json`，`ensure_ascii=False` 保证中文可读。
- 新会话从 `[{role: system, content: system_prompt}]` 起头。

### 4. 接入方式

`GraphAgent.run_with_session(query, session_id)`：先 `load_session` 取出历史 → 追加本轮 `user` → 跑图 → `save_session` 写回。

### 5. 已知缺陷（留到小结二十修）

`load_session` 直接返回磁盘里的 messages，**老会话不会补回 system 提示词**，导致第二轮起角色约束丢失、输出格式崩。修复归属：小结二十「结构化输出校验」。

### 6. 验证

同一 `session_id` 连续问两轮，第二轮能引用第一轮内容即成功。

### 7. 小结

Agent 从「单次问答工具」变成「能连续对话的助手」。下一阶段进入 LangGraph 编排。

---

# 第四阶段：进阶篇——生产就绪服务

> 注：本节起按**重新校准后的计划**（小结 16–26），原始「16=Docker」已顺延到小结 25。

---

## 小结十三：LangGraph 工作流编排

### 1. 本小结目标

用 LangGraph 把「模型 ⇄ 工具」的循环从手写 `for` 升级成**图编排**，搞懂三个核心概念：**状态（State）、节点（Node）、边（Edge）**。

### 2. 三个核心概念

- **State**：贯穿全流程的共享数据（这里主要是 `messages`）。
- **Node**：一个处理函数，接收 state、返回 state 的更新。
- **Edge**：节点间的走向；条件边（conditional edge）根据 state 决定下一步。

### 3. 状态与节点 `agent/graph_agent.py`

```python
class AgentState(TypedDict):
    messages: list[dict[str, Any]]
    current_turn: int
    max_turns: int

def model_node(state):
    response = llm_client.chat(state["messages"], TOOLS_DEFINITION)
    state["messages"].append(response["choices"][0]["message"])
    return {"messages": state["messages"], "current_turn": state["current_turn"] + 1}

def tool_node(state):
    # 取最后一条 assistant 的 tool_calls，逐个执行，追加 role:"tool" 消息

def router(state):
    if state["current_turn"] >= state["max_turns"]: return "end"
    if state["messages"][-1].get("tool_calls"): return "tool"
    return "end"
```

### 4. 装配图

```python
def build_agent_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("model", model_node)
    workflow.add_node("tools", tool_node)
    workflow.set_entry_point("model")
    workflow.add_conditional_edges("model", router, {"tool": "tools", "end": END})
    workflow.add_edge("tools", "model")   # 工具执行完回到模型再思考
    return workflow.compile()
```

`GraphAgent` 封装 `run()` / `run_with_session()`，`max_turns = 5` 防止死循环。

### 5. 为什么值得用图

当前只有 2 个节点一循环，手写也行；但到了小结十八的**多 Agent、条件回退**，手写会变成「面条循环」，而图只需「加节点、连边、加状态字段」。LangGraph 真正威力在后面（多 Agent / 流式 / Checkpoint / 回调）。

### 6. 小结

把手写循环「翻译」成图：`model → tools → model`，条件边决定继续还是结束。这是后续高级特性的地基。

---

## 小结十四：FastAPI 服务化

### 1. 本小结目标

把 Agent 从「命令行工具」升级成 **HTTP 服务**，提供普通问答和流式问答接口。

### 2. 接口设计 `server/main.py`

```python
class ChatRequest(BaseModel):
    query: str
    session_id: str = "default"

@app.post("/api/chat")
def chat(request: ChatRequest):
    return {"answer": multi_agent.run_with_session(request.query, request.session_id)}

@app.get("/api/chat/stream")
async def stream(query: str, session_id: str = "default"):
    async def event_generator():
        yield {"event": "start",  "data": json.dumps({"message": "正在思考..."})}
        answer = await loop.run_in_executor(None, lambda: multi_agent.run_with_session(query, session_id))
        for char in answer:
            yield {"event": "message", "data": json.dumps({"delta": char})}
        yield {"event": "end", "data": json.dumps({"message": "done"})}
    return EventSourceResponse(event_generator())
```

启动：

```bash
uvicorn devagent.server.main:app --reload --port 8000
```

### 3. 关键点：这是「伪流式」

当前实现是**先跑完整答案**（`run_in_executor` 阻塞等待），再 `for char in answer` 逐字符发。用户看到的流式其实是「答案一次性算完再慢慢吐」。真正的端到端流式放到小结二十一。

### 4. 踩坑

| 现象 | 排查 |
| --- | --- |
| 阻塞事件循环 | 同步的 Agent 调用必须放进 `run_in_executor` / 线程池，否则卡死 async |
| 跨域失败 | 前端与后端端口不同，需配置 CORS |
| SSE 不刷新 | 响应头需 `text/event-stream`，代理需关闭缓冲 |

### 5. 小结

Agent 变成可被网页/客户端调用的 Web 服务，为前端页面打好接口。

---

## 小结十五：前端聊天页面

### 1. 本小结目标

做一个简易 Web 聊天界面，调用后端接口，可视化使用 Agent（含流式渲染）。

### 2. 实现 `server/static/index.html`

- 一个消息列表 + 输入框 + 发送按钮。
- 普通请求走 `POST /api/chat`；流式走 `GET /api/chat/stream`（SSE / `EventSource` 或 `fetch` + `ReadableStream`）。
- 维护 `session_id`，实现多轮对话。

### 3. SSE 解析要点（本项目实际修过的坑）

- 事件分隔符要兼容 `\r\n\r\n` 与 `\n\n`。
- 跳过注释行（如代理发出的 `: ping`）。
- 处理 `start` 事件：显示「正在思考...」。
- 处理 `error` 事件：展示错误而不是静默失败。

```js
// 解析 SSE 帧的示意
for (const frame of buffer.split(/\r?\n\r?\n/)) {
  const lines = frame.split(/\r?\n/).filter(l => l && !l.startsWith(":"));
  // 读取 event: / data: 组装
}
```

### 4. 小结

前后端打通，用户可在浏览器里直接和 Agent 对话，流式内容实时上屏。

---

## 小结十六：工具集扩展 + 工具层解耦

### 1. 本小结目标

在原有 `read_file` / `search_codebase` 基础上新增 3 个工具，并把「导入即加载重模型」的锁链断开：

- `file_list`：目录浏览
- `git_log`：提交历史
- `run_tests`：执行测试
- 解耦：`tools` 层不再一 import 就拉起 Chroma/BGE

### 2. 为什么先解耦

原实现里 `tool_registry` / `rag_tools` 一被导入就初始化向量库、加载 BGE，导致「只是 import 工具层」也卡几十秒。做法：把重对象改成**懒加载**，并去掉 `llm_client` 对 `tool_registry` 的反向依赖，避免循环导入。

### 3. 三个新工具

```python
# tools/file_tools.py
def file_list(dir_path: str = ".", max_depth: int = 2):  # 递归列目录（限制深度）

# tools/git_tools.py
def git_log(limit: int = 10, repo_path: str = "."):      # 调 git log，格式化返回

# tools/exec_tools.py
def run_tests(test_path: str = "tests", timeout: int = 60):  # 子进程跑 pytest，返回输出
```

### 4. 注册三步走

固定套路：**写函数 → 注册 schema（`TOOLS_DEFINITION`）→ 加映射（`TOOL_FUNCTIONS`）**，不推翻已有实现。

### 5. 参数对齐核对

schema 里的参数名必须和函数形参完全一致（如 `dir_path`、`limit`、`test_path`、`timeout`），否则 `**kwargs` 解包会 `TypeError`。

> 已知不一致：`run_tests` 默认值 schema/server 用 `"test"`，`exec_tools.py` 用 `"tests"`，需统一。

### 6. 验证

```bash
python test/test_new_tools.py
```

成功标准：三个工具都能被调用并返回合理结果；import 工具层不再卡顿。（`test/` 是脚本式测试，pytest 收集不到 `test_` 函数，直接 `python` 跑。）

### 7. 小结

工具从 2 个扩到 5 个，且工具层解耦、加载更快。下一步进入检索质量与多 Agent。

---

## 小结十七：检索重排 Rerank（含修复索引污染）

### 1. 本小结目标

在向量召回之后加一层 **Rerank（重排）**，提升检索命中质量；同时修复 `scanner` 把 `data/` 会话记录吃进索引的污染问题。

### 2. 为什么需要重排

向量检索是「粗召回」，可能把字面像但语义弱的片段排前面。做法：**先多召回（20 条）→ 用 CrossEncoder 精排 → 取 top_k**。同一个问题，重排前后命中差异会很明显。

### 3. 修复索引污染 `rag/scanner.py`

在 `IGNORE_DIRS` 里加入 `"data"`：

```python
IGNORE_DIRS = {".git", ".venv", "__pycache__", ".idea", ".vscode",
               "node_modules", "dist", "build", "data"}
```

否则 `data/sessions/*.json`、`data/vector_db` 会被当代码入库。

### 4. 重排器 `rag/reranker.py`

```python
_model = None
def _ensure_model():
    global _model
    if _model is None:
        from sentence_transformers import CrossEncoder
        _model = CrossEncoder("BAAI/bge-reranker-base")  # 懒加载
    return _model

def rerank(query, docs, top_k):
    model = _ensure_model()
    pairs = [[query, d["content"]] for d in docs]
    scores = model.predict(pairs)
    for d, s in zip(docs, scores):
        d["rerank_score"] = float(s)
    return sorted(docs, key=lambda x: x["rerank_score"], reverse=True)[:top_k]
```

### 5. 改造检索 `rag/vector_store.py`

```python
def search(self, query, top_k=4):
    results = self.collection.query(query_texts=[query], n_results=max(top_k*5, 20))  # 多召回
    docs = [...]
    try:
        from .reranker import rerank
        docs = rerank(query, docs, top_k)          # 精排
    except Exception as e:
        print(f"[RAG] 重排不可用，回退向量排序：{e}")
        docs = docs[:top_k]                        # 重排失败不影响主流程
    return docs
```

### 6. 验证

```bash
python test/test_rerank.py
```

成功标准：重排后同一问题的 top 结果更贴切；`data/` 不再进入索引。

### 7. 踩坑

- 模型名写错（曾误写 `bge-reranker-v2-mini-l`，改为 `BAAI/bge-reranker-base`）。
- 重排模型首次加载慢，用 `_ensure_model` 懒加载 + 全局缓存。
- 重排异常要降级回退，不能拖垮整个检索。

### 8. 小结

检索从「向量粗排」升级为「召回 + 精排」，质量显著提升。

---

## 小结十八：多 Agent 分工协作

### 1. 本小结目标

把单循环拆成 4 个角色节点，形成「规划 → 检索 → 审查 →（不通过回退）→ 总结」的工作流。

### 2. 为什么要拆

单 Agent 既要想、又要查、还要审、最后写，提示词互相打架。拆成专职角色，每个节点只干一件事，好维护、可回退。

### 3. 四个角色 `agent/multi_agent_graph.py`

| 节点 | 职责 |
| --- | --- |
| `planner` | 理解问题，决定查什么、用哪个工具 |
| `tools` | 执行工具、读代码、查知识库 |
| `reviewer` | 审查信息够不够、准不准、有没有编造 |
| `writer` | 基于素材整理最终答案 |

### 4. 图装配

```python
workflow.add_node("planner", planner)
workflow.add_node("tools", tools)
workflow.add_node("reviewer", reviewer)
workflow.add_node("writer", writer)
workflow.add_edge("tools", "planner")          # 检索完回到规划继续判断
workflow.add_conditional_edges("planner", _after_planner, ...)
workflow.add_conditional_edges("reviewer", _after_reviewer, ...)  # 通过→writer，不通过→回退
workflow.add_edge("writer", END)
```

条件边实现「审查不通过 → 退回规划重搜」的回退机制，这是单 Agent 手写很难维护的。

### 5. 两个高频 Bug（本项目真实踩过）

1. **`planner` 误用 `chat_stream`**：流式返回的是 generator，不能 `["choices"]` 下标取值 → `TypeError: 'generator' object is not subscriptable`。规划阶段应用 `chat()` 拿结构化 `tool_calls`，最终回答才用流式。
2. **`collect_allowed_paths` 原地 `messages.reverse()`**：污染共享 state，导致下一轮消息乱序、来源校验失败。应改成 `messages = messages[::-1]` 用副本。

### 6. 验证

```bash
python test/test_multi_agent.py
```

能完整走「规划 → 工具 → 审查 → 总结」，并正确回退。

### 7. 小结

Agent 从「单体」升级为「团队协作」，可条件分支、可回退，为生产级编排打基础。

---

## 小结十九：MCP 工具服务器

### 1. 本小结目标

把工具集做成标准 **MCP（Model Context Protocol）服务器**，用统一的 Client/Server 协议暴露工具，Agent 通过 MCP 调用。

### 2. 什么是 MCP

一套「工具提供方（Server）」与「调用方（Client）」之间的标准协议。好处：工具与 Agent 解耦，任何支持 MCP 的客户端都能复用同一套工具。

### 3. 服务端 `mcp_server/server.py`

```python
from mcp.server.mcpserver import MCPServer   # mcp 2.x 的写法
mcp = MCPServer("devagent-tools")

@mcp.tool(name="read_file")
def read_file_tool(path: str) -> str: ...

@mcp.tool(name="file_list")
def list_files_tool(dir_path: str) -> str: ...

@mcp.tool(name="search_codebase")
def search_codebase_tool(query: str, top_k: int = 3) -> str: ...

@mcp.tool(name="git_log")
def git_log_tool(limit: int = 10, repo_path: str = ".") -> str: ...

@mcp.tool(name="run_tests")
def run_tests_tool(test_path: str = "test", timeout: int = 60) -> str: ...

mcp.run(transport="stdio")
```

**工具名必须和 Agent 侧一致**（`read_file` / `file_list` / `search_codebase` / `git_log` / `run_tests`），否则 Agent 报 `Unknown tool`。

### 4. 客户端 `mcp_server/client.py`

通过 stdio 启动 server 子进程（`python -m devagent.mcp_server.server`），`list_tools` / `call_tool` 调用。注意：当前实现**每次 `call_tool` 都新起一个服务进程**，会重复加载 BGE/reranker，单次检索 10–16 秒，后续应复用 session。

### 5. 验证

```bash
python test/test_mcp_client.py
```

成功列出 5 个工具，并用 `call_tool("read_file", ...)` 读到真实文件。

### 6. 踩坑

| 现象 | 排查 |
| --- | --- |
| 导入失败 | `mcp` 2.x 用 `mcp.server.mcpserver.MCPServer`，`pyproject` 建议锁 `mcp>=2` |
| Unknown tool | 工具 `name=` 与 Agent 调用名不一致 |
| 很慢 | 每次调用重启进程，需复用 MCP session |

### 7. 小结

工具层标准化、可跨客户端复用，Agent 与工具真正解耦。

---

## 小结二十：结构化输出与出处校验（含修复 system 丢失）

### 1. 本小结目标

把「出处标注」从提示词约定升级为**代码硬校验**，并修复老会话丢失 system 提示词的问题。

### 2. 先修会话缺陷 `agent/session.py`

`load_session` 读回老会话时，若首条不是 system，就补回 system 提示词，避免第二轮起角色约束丢失、输出格式崩。

### 3. 输出解析器 `agent/parser.py`

```python
ANSWER_RE = re.compile(r"###\s*回答(.*?)(?=###\s*信息来源|$)", re.S)
SOURCE_RE = re.compile(r"###\s*信息来源(.*)", re.S)
PATH_RE   = re.compile(r"[\w/.-]+\.(?:py|md|toml|json|yaml|yml|js|ts|html|css)")

def parse_answer(content):
    # 拆出 answer / source_block / sources（所有文件路径）

def validate_sources(parsed, allowed_path):
    # 无来源 → problem；来源不在 allowed_path → problem
    return {"ok": len(problems) == 0, "problems": problems}

def collect_allowed_paths(messages):
    # 从工具输出「文件路径：」行收集本次允许引用的文件
```

### 4. 接入校验与重试

- writer 产出后先 `parse_answer` + `validate_sources`。
- 不通过 → 记录 `_review_ok = False`，让流程回退或重写；通过 → 正常输出。
- 降级策略：校验始终失败时，回答末尾追加「⚠️ 回答未经出处校验」，而不是直接报错。

### 5. 踩坑（本项目真实踩过）

| 现象 | 原因 / 修复 |
| --- | --- |
| `KeyError: '_review_ok'` | writer 用 `state["_review_ok"]` 读取，需保证状态里有该键 |
| 四处误报「未知来源」 | `collect_allowed_paths` 只收 `文件路径：` 行；`read_file` 输出没这一行；`./` 前缀与 `src/...` 不一致 |
| 每轮越来越乱 | `messages.reverse()` 原地反转污染共享 state → 改 `[::-1]` |
| 老会话格式崩 | `load_session` 没补回 system 提示词 |

### 6. 小结

答案「有格式、有出处、可校验、失败可降级」，从提示词软约束变成代码硬保证。

---

## 小结二十一：端到端流式输出

### 1. 本小结目标

把「伪流式」升级为真正的端到端流式：模型 token 一边生成，前端一边渲染，并推送各节点进度（规划中 / 调用工具 / 审查中 / 生成中）。

### 2. 现状问题

`/api/chat/stream` 当前是：先 `run_in_executor` 等**完整答案**算完，再 `for char in answer` 逐字符发。用户看到的「打字机效果」其实是答案已经算完、假装在打字。

### 3. 目标架构

- **规划阶段**用 `chat()`（需要结构化 `tool_calls`，不能流式）。
- **最终回答阶段**用 `chat_stream()` 推 delta。
- 后端用 `iterate_in_threadpool` 把同步生成器桥接成 async，逐块 yield。
- 每个节点进入/结束推一个事件，前端据此显示进度。

### 4. 关键修复：`llm_client.chat_stream` 的 SSE 解析

OpenAI 兼容接口返回的行是**半角** `data:`，而旧代码判断的是**全角** `data：`，导致所有数据被跳过：

```python
# 错误：if not line.startswith("data："):
# 正确：
payload = line.removeprefix("data:").strip()
if payload == "[DONE]":
    break
```

### 5. 前端

- 用 `fetch` + `ReadableStream`（或 `EventSource`）读取 SSE。
- 兼容 `\r\n\r\n`、跳过 `: ping` 注释。
- 新增 `error` 事件处理，出错时展示错误而非静默卡住。

### 6. 验收

同一问题，回答应「边生成边上屏」，且能看到「正在规划 / 调用工具 / 正在生成」等阶段性事件。

### 7. 小结

从「算完再吐」变成「边算边吐」，体验与真实大模型应用一致。

---

## 小结二十二：全链路 Trace 埋点

### 1. 本小结目标

记录每一步的耗时、工具调用、Token/结果等，输出 **JSONL** 日志，便于排查与性能分析。

### 2. 实现 `agent/tracer.py`

```python
class Tracer:
    def __init__(self, path="data/trace.jsonl"): ...
    def set_session(self, session_id): ...
    def record(self, event, **payload): ...       # 追加一行 JSON
    def timed(self, event, **payload): ...         # 上下文管理器，自动记录耗时

class _TimedSection:
    def __enter__(self): ...
    def __exit__(self, *exc): ...                  # 记录 duration / 异常
```

用 `with tracer.timed("tool", name=tool_name):` 包住工具执行，就能自动得到每次调用耗时。

### 3. 埋点位置

- 请求进入 / 结束（query、session_id）
- 每个节点进入 / 结束（planner / tools / reviewer / writer）
- 每次工具调用（工具名、参数、耗时、是否异常）
- 最终回答（长度、是否通过出处校验）

### 4. 日志格式

每行一个 JSON（JSONL）：天然可追加、可流式读取、可直接被 `jq` / BI 工具消费。

### 5. 小结

有了全链路 Trace，性能瓶颈（如每次 MCP 调用重启进程加载模型）和失败点都能一眼定位。

---

## 小结二十三：长期向量记忆

### 1. 本小结目标

在「会话级记忆」（`session.py` 存 messages）之外，增加**跨会话的长期语义记忆**：把重要信息提炼后存进独立向量集合，之后按语义召回。

### 2. 与小结十二的区别

| 类型 | 存储 | 作用 |
| --- | --- | --- |
| 会话记忆（12） | `data/sessions/*.json` | 记住某次对话的上下文 |
| 长期记忆（23） | 独立 Chroma collection | 跨会话记住「知识/偏好/结论」，按语义召回 |

### 3. 实现 `rag/memory_store.py`

```python
def _get_store():
    # PersistentClient(...).get_or_create_collection("memory_knowledge", ...)

def add_memory(text: str, metadata: dict):
    # 写入长期记忆（文本 + 元数据）

def search_memory(query: str, top_k: int = 3):
    # 语义召回最相关的记忆
```

用独立 collection `memory_knowledge`，与代码知识库 `code_knowledge` 隔离，互不污染。

### 4. 踩坑（本项目真实踩过）

| 现象 | 原因 / 修复 |
| --- | --- |
| 重复测试越积越多 | id 用 `hash(text)` + `count()`：`hash` 每进程随机、且无内容去重 → 改用 `hashlib.sha1(text)` + `upsert` |
| 召回结果异常 | `search_memory` 遍历 `res`（dict 的 key）而非 `res["documents"][0]`，遍历对象错了 |
| collection 名非法 | 只能用 `[a-zA-Z0-9._-]`、3–512 字符、首尾字母数字 |

### 5. 小结

Agent 拥有「长期记忆」：一次学到的重要信息，后续会话可按语义召回，配合会话记忆形成完整记忆体系。

---

> 到这里，笔记已补到**小结 23**，与线程/附件中的实际计划（16–26）对齐。小结 24（LLM-as-Judge 评测 + 测试整理）、25（Docker 部署）、26（导出 Excel/CSV）可按同样格式继续补充。
