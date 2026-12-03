from devagent.agent.parser import parse_answer, validate_sources

content = """### 回答
配置通过 pydantic-settings 从 .env 读取。

### 信息来源
- 文件路径：src/devagent/config.py
- 相关说明：Settings 类定义
"""

parsed = parse_answer(content)
print(parsed)
print(validate_sources(parsed, {"src/devagent/config.py"}))

# 缺来源的反例
bad = parse_answer("### 回答\n随便说一段。")
print(validate_sources(bad, set()))