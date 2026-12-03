from devagent.tools.tool_registry import TOOLS_DEFINITION, TOOL_FUNCTIONS
from devagent.tools.file_tools import read_file


def test_registry_mapping_consistent():
    for tool in TOOLS_DEFINITION:
        name = tool["function"]["name"]
        assert name in TOOL_FUNCTIONS


def test_read_file_returns_content():
    content = read_file("src/devagent/config.py")
    assert isinstance(content, str)
    assert len(content) > 0
