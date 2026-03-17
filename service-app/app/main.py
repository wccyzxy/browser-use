"""
Browser-use Service Application
提供浏览器操作和爬虫相关的 API 服务
"""
import sys
from pathlib import Path

# 添加项目根目录到路径，以便导入本地的 browser_use
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from fastapi import FastAPI
from fastapi_mcp import FastApiMCP
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.core.config import settings
from app.api.v1 import api_router
from app.services.session_manager import session_manager


app = FastAPI(
    title="Browser-use Service API",
    version="1.0.0",
    description="提供浏览器操作和爬虫相关的 API 服务"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制为特定域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(api_router, prefix="/api/v1")
mcp = FastApiMCP(app)
mcp.mount_http()


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化"""
    # 启动会话清理任务
    session_manager.start_cleanup_task()
    print("Browser-use Service started")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时清理"""
    # 关闭所有会话
    import asyncio
    session_ids = list(session_manager._sessions.keys())
    if session_ids:
        await asyncio.gather(
            *[session_manager.close_session(session_id) for session_id in session_ids],
            return_exceptions=True
        )
    print("Browser-use Service stopped")


@app.get("/")
async def root():
    """根路径"""
    return {
        "service": "Browser-use Service API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port
    )

