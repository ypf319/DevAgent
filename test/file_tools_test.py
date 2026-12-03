from devagent.tools.file_tools import *

if __name__ == '__main__':
    content = read_file("src/devagent/config.py")
    print(content)