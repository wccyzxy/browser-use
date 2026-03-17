# Browser-use Service App

提供浏览器操作和爬虫相关的 API 服务，基于 browser-use 库构建。

## 功能特性

- ✅ **浏览器会话管理**：支持多会话并发操作
- ✅ **页面导航**：智能导航到指定页面
- ✅ **URL 提取**：自动识别并提取详情页 URL
- ✅ **AI 解析器生成**：使用 AI 自动生成详情页数据解析器
- ✅ **数据提取**：使用生成的解析器提取结构化数据
- ✅ **自动翻页**：支持列表页自动翻页处理
- ✅ **截图功能**：获取页面截图

## 项目结构

```
service-app/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 应用入口
│   ├── api/                 # API 路由
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       └── browser.py   # 浏览器操作路由
│   ├── core/                # 核心配置
│   │   ├── __init__.py
│   │   └── config.py        # 应用配置
│   ├── services/            # 业务逻辑服务
│   │   ├── __init__.py
│   │   ├── browser_service.py    # 浏览器操作服务
│   │   └── session_manager.py   # 会话管理服务
│   └── schemas/             # Pydantic 模式
│       ├── __init__.py
│       └── browser.py       # 浏览器 API 模式
├── main.py                  # 应用入口点
├── requirements.txt         # 依赖列表
└── README.md               # 本文档
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 环境变量配置

创建 `.env` 文件：

```env
# DeepSeek 配置
DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1

# 代理配置（可选，如果需要代理访问 DeepSeek API）
HTTP_PROXY=http://127.0.0.1:10809
HTTPS_PROXY=http://127.0.0.1:10809
NO_PROXY=localhost,127.0.0.1,::1

# Browser 配置
BROWSER_HEADLESS=false
BROWSER_TIMEOUT=60

# API 配置
API_HOST=0.0.0.0
API_PORT=8001

# 会话管理
SESSION_TIMEOUT=3600
```

## 运行服务

```bash
python main.py
```

或使用 uvicorn：

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

服务将在 `http://localhost:8001` 启动。

API 文档：`http://localhost:8001/docs`

## API 端点

### 会话管理

- `POST /api/v1/browser/session` - 创建新的浏览器会话
- `DELETE /api/v1/browser/session/{session_id}` - 关闭浏览器会话

### 浏览器操作

- `POST /api/v1/browser/navigate` - 导航到指定页面
- `POST /api/v1/browser/extract-urls` - 提取详情页 URL 列表
- `POST /api/v1/browser/generate-parser` - 生成详情页解析器
- `POST /api/v1/browser/scrape-detail` - 爬取详情页数据
- `POST /api/v1/browser/paginate` - 检查并导航到下一页
- `GET /api/v1/browser/screenshot` - 获取当前页面截图

## API 使用示例

### 1. 创建会话并导航

```python
import requests

# 创建会话
response = requests.post("http://localhost:8001/api/v1/browser/session")
session_id = response.json()["session_id"]

# 导航到页面
response = requests.post(
    "http://localhost:8001/api/v1/browser/navigate",
    json={
        "url": "https://example.com",
        "instructions": "Navigate to the product list page",
        "session_id": session_id
    }
)
```

### 2. 提取详情页 URL

```python
response = requests.post(
    "http://localhost:8001/api/v1/browser/extract-urls",
    json={
        "session_id": session_id,
        "selector": "a.product-link"  # 可选
    }
)
urls = response.json()["urls"]
```

### 3. 生成解析器

```python
response = requests.post(
    "http://localhost:8001/api/v1/browser/generate-parser",
    json={
        "session_id": session_id,
        "url": "https://example.com/product/123",
        "task_id": "task_123"
    }
)
parser_code = response.json()["parser_code"]
```

### 4. 爬取详情页数据

```python
response = requests.post(
    "http://localhost:8001/api/v1/browser/scrape-detail",
    json={
        "session_id": session_id,
        "url": "https://example.com/product/123",
        "parser_code": parser_code
    }
)
data = response.json()["extracted_data"]
```

### 5. 翻页

```python
response = requests.post(
    "http://localhost:8001/api/v1/browser/paginate",
    json={
        "session_id": session_id
    }
)
has_next = response.json()["has_next_page"]
```

## 技术栈

- **FastAPI** - 现代、快速的 Web 框架
- **browser-use** - AI 驱动的浏览器自动化库（使用项目本地的 browser_use 模块）
- **DeepSeek API** - LLM 服务（用于 AI 解析器生成和浏览器自动化）
- **Pydantic** - 数据验证
- **Uvicorn** - ASGI 服务器

## 重要说明

本项目使用**项目本地的 browser_use 模块**，而不是通过 pip 安装的 browser-use 包。代码会自动将项目根目录（browser-use）添加到 Python 路径中，以便正确导入本地的 browser_use 模块。

这意味着：
- 不需要单独安装 browser-use 包
- 使用的是项目目录下的 browser_use 源代码
- 可以方便地修改和调试 browser_use 的功能

## 注意事项

1. **会话管理**：每个浏览器操作都需要一个有效的 session_id。会话会在超时后自动清理。
2. **资源清理**：使用完毕后记得关闭会话，避免资源泄漏。
3. **并发限制**：建议根据服务器资源限制并发会话数量。
4. **错误处理**：所有 API 都返回标准的 success/error 响应格式。

## 开发指南

### 添加新的 API 端点

1. 在 `app/api/v1/browser.py` 中添加新的路由
2. 在 `app/services/browser_service.py` 中实现业务逻辑
3. 在 `app/schemas/browser.py` 中定义请求/响应模式

### 扩展功能

- 可以添加更多的浏览器操作（如点击、输入、滚动等）
- 可以添加数据持久化功能
- 可以添加任务队列支持批量处理

