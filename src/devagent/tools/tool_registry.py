from .file_tools import *
from .rag_tools import *
from .git_tools import *
from .exec_tools import *

TOOLS_DEFINITION = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取本地指定路径的文本文件内容，用于查看代码文件、配置文件等文本内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "要读取的文件的路径，可以是相对路径或绝对路径"
                    }
                },
                "required": ["path"]  # 必填参数
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "file_list",
            "description": "列出指定目录下的文件和子目录树，用于快速了解项目结构；默认展开两层，并自动忽略 .git、.venv、data 等目录",
            "parameters": {
                "type": "object",
                "properties": {
                    "dir_path": {
                        "type": "string",
                        "description": "要查看的目录路径，默认当前目录",
                        "default": "."
                    },
                    "max_depth": {
                        "type": "integer",
                        "description": "最大递归深度，默认 2",
                        "default": 2
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_codebase",
            "description": "在整个代码仓库中进行语义搜索，查找与问题最相关的代码片段。当不知道具体文件名、需要全局查找相关代码时使用",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索的关键词或问题描述"
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "返回最相关的片段数量，默认3",
                        "default": 3
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "git_log",
            "description": "查看代码仓库最近的提交记录，了解代码变更历史",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "description": "返回最近多少条，默认10", "default": 10},
                    "repo_path": {"type": "string", "description": "仓库路径，默认当前目录", "default": "."}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_tests",
            "description": "用 pytest 运行项目测试，验证代码是否可用。输出超过2000字符会被截断。只在需要验证功能时调用",
            "parameters": {
                "type": "object",
                "properties": {
                    "test_path": {"type": "string", "description": "测试目录或文件，默认 test", "default": "test"},
                    "timeout": {"type": "integer", "description": "超时秒数，默认60", "default": 60}
                }
            }
        }
    }
]

TOOL_FUNCTIONS = {
    "read_file": read_file,
    "file_list": file_list,
    "search_codebase": search_codebase,
    "git_log": git_log,
    "run_tests": run_tests,
}