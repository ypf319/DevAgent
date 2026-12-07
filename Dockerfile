# 基础镜像：Python 3.12 slim，体积更小
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# 国内网络构建时用镜像源（可 build 时覆盖）
ARG PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
ENV PIP_INDEX_URL=${PIP_INDEX_URL}

# 先装 CPU 版 torch，避免默认拉取 CUDA 依赖（体积巨大且用不到）
RUN pip install --upgrade pip
RUN pip install --index-url https://download.pytorch.org/whl/cpu \
    --extra-index-url ${PIP_INDEX_URL} torch

# editable 安装需要源码存在，所以先 COPY src 再 install
COPY pyproject.toml ./
COPY src ./src
RUN pip install -e .

# 服务端口
EXPOSE 8000

# 容器启动命令
CMD ["uvicorn", "devagent.server.main:app", "--host", "0.0.0.0", "--port", "8000"]
