"""
Application entry point
"""
import sys
from pathlib import Path

# 添加项目根目录到路径，以便导入本地的 browser_use
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.main import app
import uvicorn
from app.core.config import settings

if __name__ == "__main__":
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port
    )

