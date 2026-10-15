# Browser-Use Service App Docker 构建与启动指南

## 1. 构建 Docker 镜像

### 选项 A: 使用 service-app 的 Dockerfile（推荐）
```bash
cd /home/ubuntu/vibe-coding-cn/libs/external/browser-use
docker build -f service-app/Dockerfile -t browser-use-service:latest .
```

### 选项 B: 使用主项目的 Dockerfile
```bash
cd /home/ubuntu/vibe-coding-cn/libs/external/browser-use
docker build -t browser-use:latest .
```

## 2. 启动 Docker 容器

### 方案 1: 基础启动（端口映射）
```bash
docker run -d \
  --name browser-use-service \
  -p 8002:8001 \
  -v $(pwd)/data:/data \
  browser-use-service:latest

docker run -d \
  --name browser-use-service \
  -p 8002:8001 \
  -v $(pwd)/data:/data \
  -e "HTTP_PROXY=http://172.30.240.1:10808" \
  -e "HTTPS_PROXY=http://172.30.240.1:10808" \
  browser-use-service:latest
```

### 方案 2: 完整配置（推荐）
```bash
docker run -d \
  --name browser-use-service \
  -p 8001:8001 \
  -v $(pwd)/data:/data \
  -v $(pwd)/service-app:/app/service-app \
  -e DEEPSEEK_API_KEY=your_api_key_here \
  -e DEEPSEEK_BASE_URL=https://api.deepseek.com \
  -e DEEPSEEK_MODEL=deepseek-chat \
  -e HTTP_PROXY=http://your-proxy:port \
  -e HTTPS_PROXY=http://your-proxy:port \
  -e NO_PROXY=localhost,127.0.0.1 \
  -e SESSION_TIMEOUT=3600 \
  browser-use-service:latest
```

### 方案 3: 开发模式（挂载代码）
```bash
docker run -d \
  --name browser-use-service-dev \
  -p 8001:8001 \
  -v $(pwd)/data:/data \
  -v $(pwd)/service-app:/app/service-app \
  -v $(pwd)/browser_use:/app/browser_use \
  -e PYTHONUNBUFFERED=1 \
  -e PYTHONDONTWRITEBYTECODE=1 \
  browser-use-service:latest
```

## 3. 环境变量配置

创建 `.env` 文件：
```bash
# DeepSeek API 配置
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# 代理配置（可选）
HTTP_PROXY=http://your-proxy:port
HTTPS_PROXY=http://your-proxy:port
NO_PROXY=localhost,127.0.0.1

# 应用配置
BROWSER_TIMEOUT=120
SESSION_TIMEOUT=3600
```

使用环境文件启动：
```bash
docker run -d \
  --name browser-use-service \
  -p 8001:8001 \
  --env-file .env \
  browser-use-service:latest
```

## 4. 容器管理命令

### 查看容器状态
```bash
docker ps -a | grep browser-use
```

### 查看容器日志
```bash
docker logs browser-use-service
docker logs -f browser-use-service  # 实时查看
```

### 进入容器
```bash
docker exec -it browser-use-service /bin/bash
```

### 停止容器
```bash
docker stop browser-use-service
```

### 启动容器
```bash
docker start browser-use-service
```

### 重启容器
```bash
docker restart browser-use-service
```

### 删除容器
```bash
docker rm -f browser-use-service
```

## 5. 服务验证

### 检查服务健康状态
```bash
curl http://localhost:8001/health
```

### 查看 API 文档
浏览器访问：`http://localhost:8001/docs`

### 测试新添加的 API 端点
```bash
# 测试导航并获取源码 API
curl -X POST http://localhost:8001/api/v1/browser/navigate-and-get-source \
  -H "Content-Type: application/json" \
  -d '{
    "task_id": "test-task-001",
    "task": "Go to https://example.com and get the page source",
    "preview_mode": false
  }'
```

## 6. Docker Compose 配置（可选）

创建 `docker-compose.yml`：
```yaml
version: '3.8'

services:
  browser-use-service:
    build:
      context: .
      dockerfile: service-app/Dockerfile
    container_name: browser-use-service
    ports:
      - "8001:8001"
    volumes:
      - ./data:/data
      - ./service-app:/app/service-app
    environment:
      - DEEPSEEK_API_KEY=${DEEPSEEK_API_KEY}
      - DEEPSEEK_BASE_URL=${DEEPSEEK_BASE_URL}
      - DEEPSEEK_MODEL=${DEEPSEEK_MODEL}
      - HTTP_PROXY=${HTTP_PROXY}
      - HTTPS_PROXY=${HTTPS_PROXY}
      - NO_PROXY=${NO_PROXY}
      - SESSION_TIMEOUT=3600
    restart: unless-stopped
```

启动服务：
```bash
docker-compose up -d
```

## 7. 故障排除

### 常见问题

1. **端口冲突**
   ```bash
   # 检查端口占用
   sudo netstat -tulpn | grep :8001
   
   # 修改端口映射
   docker run -d -p 8002:8001 ...
   ```

2. **权限问题**
   ```bash
   # 确保 data 目录有正确权限
   mkdir -p data
   chmod 777 data
   ```

3. **浏览器启动失败**
   ```bash
   # 查看详细日志
   docker logs browser-use-service
   
   # 检查 Chromium 安装
   docker exec browser-use-service which chromium
   ```

4. **API 连接失败**
   ```bash
   # 检查服务是否运行
   curl -I http://localhost:8001/health
   
   # 检查容器内部
   docker exec browser-use-service ps aux | grep python
   ```

## 8. 新增 API 端点说明

### `/api/v1/browser/navigate-and-get-source`
**功能**: 先导航到指定页面，再获取页面源码

**请求示例**:
```json
{
  "task_id": "unique-task-id",
  "task": "Go to https://example.com and find the main heading",
  "url": "https://example.com",
  "preview_mode": false
}
```

**响应示例**:
```json
{
  "success": true,
  "url": "https://example.com",
  "result": "Navigation completed successfully",
  "screenshot": "base64_encoded_image",
  "page_source": "<!DOCTYPE html><html>...</html>",
  "error": null
}
```

## 9. 性能优化建议

1. **资源限制**
   ```bash
   docker run -d \
     --memory="2g" \
     --cpus="2" \
     --name browser-use-service \
     -p 8001:8001 \
     browser-use-service:latest
   ```

2. **使用缓存**
   ```bash
   # 构建时使用缓存
   docker build --cache-from browser-use-service:latest -t browser-use-service:latest .
   ```

3. **清理无用镜像**
   ```bash
   docker system prune -a
   ```

## 10. 监控与日志

### 查看资源使用
```bash
docker stats browser-use-service
```

### 导出日志
```bash
docker logs browser-use-service > browser-use.log
```

### 设置日志轮转
```bash
docker run -d \
  --log-driver json-file \
  --log-opt max-size=10m \
  --log-opt max-file=3 \
  --name browser-use-service \
  -p 8001:8001 \
  browser-use-service:latest
```