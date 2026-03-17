# Browser-use Service App Dockerfile - 完整版
ARG HTTP_PROXY
ARG HTTPS_PROXY
FROM python:3.12-slim

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEBIAN_FRONTEND=noninteractive \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    DISPLAY=:99

# 安装系统依赖和浏览器
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    ca-certificates \
    gnupg \
    fonts-liberation \
    fonts-noto-color-emoji \
    libappindicator3-1 \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libc6 \
    libcairo2 \
    libcups2 \
    libdbus-1-3 \
    libexpat1 \
    libfontconfig1 \
    libgbm1 \
    libgcc1 \
    libglib2.0-0 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libstdc++6 \
    libx11-6 \
    libx11-xcb1 \
    libxcb1 \
    libxcomposite1 \
    libxcursor1 \
    libxdamage1 \
    libxext6 \
    libxfixes3 \
    libxi6 \
    libxrandr2 \
    libxrender1 \
    libxss1 \
    libxtst6 \
    lsb-release \
    xdg-utils \
    xvfb \
    && rm -rf /var/lib/apt/lists/*

# 安装 Chromium 浏览器
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

# 创建工作目录
WORKDIR /app

# 复制整个 browser-use 项目
COPY .. /app/

# 安装 browser-use 依赖（使用 uv 或 pip）
RUN pip install --no-cache-dir -e .

# 进入 service-app 目录并安装服务依赖
WORKDIR /app/service-app
RUN pip install --no-cache-dir -r requirements.txt

# 安装 Playwright 浏览器（作为备选）
RUN pip install --no-cache-dir playwright && \
    playwright install chromium

# 暴露端口
EXPOSE 8001

# 启动命令（使用 xvfb 虚拟显示）
CMD ["sh", "-c", "Xvfb :99 -screen 0 1024x768x24 & python main.py"]