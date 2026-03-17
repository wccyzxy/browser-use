"""
应用配置
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# 加载 .env 文件
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class Settings(BaseSettings):
    """应用配置"""
    
    # DeepSeek 配置
    deepseek_api_key: str = os.getenv('DEEPSEEK_API_KEY', '')
    deepseek_model: str = os.getenv('DEEPSEEK_MODEL', 'deepseek-chat')
    deepseek_base_url: str = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
    
    # 代理配置（可选，用于访问 DeepSeek API）
    http_proxy: Optional[str] = os.getenv('HTTP_PROXY')
    https_proxy: Optional[str] = os.getenv('HTTPS_PROXY')
    no_proxy: Optional[str] = os.getenv('NO_PROXY', 'localhost,127.0.0.1,::1')
    
    # Browser-use 配置
    headless: bool = os.getenv('BROWSER_HEADLESS', 'false').lower() == 'true'
    browser_timeout: int = int(os.getenv('BROWSER_TIMEOUT', '60'))
    
    # API 配置
    api_host: str = os.getenv('API_HOST', '0.0.0.0')
    api_port: int = int(os.getenv('API_PORT', '8001'))
    
    # 会话管理
    session_timeout: int = int(os.getenv('SESSION_TIMEOUT', '3600'))  # 1小时
    
    class Config:
        env_file = '.env'
        case_sensitive = False
        extra = 'ignore'  # 忽略 .env 文件中未定义的额外字段


settings = Settings()

