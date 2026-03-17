"""
Browser session 管理服务
"""
import sys
import asyncio
import time
import logging
from typing import Dict, Optional, List
from uuid import uuid4
from pathlib import Path

# 添加项目根目录到路径，以便导入本地的 browser_use
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from browser_use import Browser
from browser_use.browser.profile import ProxySettings

logger = logging.getLogger(__name__)
from app.core.config import settings


class SessionManager:
    """管理浏览器会话"""
    
    def __init__(self):
        self._sessions: Dict[str, Dict] = {}
        self._cleanup_task: Optional[asyncio.Task] = None

        # 记录环境信息
        import os
        import platform
        logger.info(f"Browser session manager initialized on {platform.system()} {platform.release()}")
        logger.info(f"DISPLAY: {os.environ.get('DISPLAY', 'Not set')}")
        logger.info(f"XDG_SESSION_TYPE: {os.environ.get('XDG_SESSION_TYPE', 'Not set')}")
        logger.info(f"WAYLAND_DISPLAY: {os.environ.get('WAYLAND_DISPLAY', 'Not set')}")
    
    async def create_session(
        self, 
        session_id: Optional[str] = None,
        task_id: Optional[str] = None,
        preview_mode: bool = False
    ) -> str:
        """创建新的浏览器会话
        
        Args:
            session_id: 会话 ID，如果不提供则自动生成
            task_id: 任务 ID，用于关联任务（每个 task_id 只能有一个会话）
            preview_mode: 是否为预览模式，预览模式下不会自动清理
            
        Returns:
            会话 ID
            
        Raises:
            ValueError: 如果 task_id 已经存在会话
        """
        # 如果提供了 task_id，检查是否已存在该 task_id 的会话
        if task_id:
            existing_sessions = self.get_sessions_by_task_id(task_id)
            if existing_sessions:
                raise ValueError(
                    f"Task {task_id} already has an active session: {existing_sessions[0]}. "
                    f"Each task_id can only have one session."
                )
        
        if session_id is None:
            session_id = str(uuid4())
        
        # 检查 session_id 是否已存在
        if session_id in self._sessions:
            raise ValueError(f"Session {session_id} already exists")
        
        # 记录浏览器配置
        headless_mode = False if preview_mode else settings.headless
        logger.info(f"Creating browser for task {task_id}: headless={headless_mode}, preview_mode={preview_mode}")

        # 配置代理设置
        proxy_settings = None
        if settings.http_proxy or settings.https_proxy:
            # 使用 HTTPS 代理作为主要代理，如果没有则使用 HTTP 代理
            proxy_server = settings.https_proxy or settings.http_proxy
            proxy_bypass = settings.no_proxy or 'localhost,127.0.0.1,::1'

            proxy_settings = ProxySettings(
                server=proxy_server,
                bypass=proxy_bypass
            )
            logger.info(f"Using proxy: {proxy_server}, bypass: {proxy_bypass}")

        try:
            browser = Browser(
                headless=headless_mode,
                keep_alive=True,
                window_size={'width': 1920, 'height': 1080},
                proxy=proxy_settings
            )
            logger.info(f"Browser instance created for task {task_id}")

            # 如果是 preview_mode，立即启动浏览器以显示窗口
            logger.info(f"Starting browser for task {task_id}")
            await browser.start()
            logger.info(f"Browser started successfully for task {task_id}")

        except Exception as e:
            logger.error(f"Failed to create/start browser for task {task_id}: {str(e)}")
            logger.error(f"Browser configuration: headless={headless_mode}, preview_mode={preview_mode}")
            # 在 Windows 环境下，如果没有图形界面，尝试 headless 模式
            if not headless_mode and ("display" in str(e).lower() or "headless" in str(e).lower()):
                logger.warning("Display not available, falling back to headless mode")
                try:
                    browser = Browser(
                        headless=True,
                        keep_alive=True,
                        window_size={'width': 1280, 'height': 720},
                        proxy=proxy_settings
                    )
                    await browser.start()
                    logger.info(f"Browser started successfully in headless fallback mode for task {task_id}")
                except Exception as e2:
                    logger.error(f"Headless fallback also failed for task {task_id}: {str(e2)}")
                    raise e2
            else:
                raise e
        
        self._sessions[session_id] = {
            'session': browser,
            'task_id': task_id,
            'preview_mode': preview_mode,
            'created_at': time.time(),
            'last_used': time.time(),
        }
        
        return session_id
    
    async def get_or_create_session(
        self,
        task_id: str,
        preview_mode: bool = False
    ) -> str:
        """获取或创建会话（确保每个 task_id 只有一个会话）
        
        Args:
            task_id: 任务 ID
            preview_mode: 是否为预览模式
            
        Returns:
            会话 ID（如果已存在则返回现有会话，否则创建新会话）
        """
        existing_sessions = self.get_sessions_by_task_id(task_id)
        if existing_sessions:
            # 返回现有的会话 ID
            return existing_sessions[0]
        
        # 创建新会话
        return await self.create_session(
            task_id=task_id,
            preview_mode=preview_mode
        )
    
    def get_session(self, session_id: str) -> Optional[Browser]:
        """获取浏览器会话"""
        if session_id not in self._sessions:
            return None
        
        session_data = self._sessions[session_id]
        session_data['last_used'] = time.time()
        return session_data['session']
    
    async def close_session(self, session_id: str) -> bool:
        """关闭浏览器会话"""
        if session_id not in self._sessions:
            return False
        
        session_data = self._sessions[session_id]
        browser = session_data['session']
        
        # 强制关闭浏览器
        try:
            await browser.kill()
        except Exception as e:
            # 即使关闭失败，也继续删除会话记录
            logger.warning(f"Error closing browser session {session_id}: {e}")
        
        del self._sessions[session_id]
        return True
    
    def cleanup_expired_sessions(self):
        """清理过期的会话
        
        注意：preview_mode 的会话不会被自动清理，必须通过 close 接口手动关闭
        """
        current_time = time.time()
        expired_sessions = []
        
        for session_id, session_data in self._sessions.items():
            # 跳过 preview_mode 的会话
            if session_data.get('preview_mode', False):
                continue
            
            # 检查是否过期
            if current_time - session_data['last_used'] > settings.session_timeout:
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            # 注意：这里不能直接 await，因为 cleanup_expired_sessions 是同步方法
            # 在实际使用中，应该通过异步方法调用 close_session
            asyncio.create_task(self.close_session(session_id))
    
    def get_session_info(self, session_id: str) -> Optional[Dict]:
        """获取会话信息"""
        if session_id not in self._sessions:
            return None
        
        session_data = self._sessions[session_id]
        return {
            'session_id': session_id,
            'task_id': session_data.get('task_id'),
            'preview_mode': session_data.get('preview_mode', False),
            'created_at': session_data.get('created_at'),
            'last_used': session_data.get('last_used'),
        }
    
    def get_sessions_by_task_id(self, task_id: str) -> List[str]:
        """根据 task_id 获取所有相关的会话 ID
        
        注意：正常情况下应该只返回一个会话 ID，因为每个 task_id 只能有一个会话
        """
        session_ids = []
        for session_id, session_data in self._sessions.items():
            if session_data.get('task_id') == task_id:
                session_ids.append(session_id)
        return session_ids
    
    def get_session_by_task_id(self, task_id: str) -> Optional[str]:
        """根据 task_id 获取会话 ID（返回第一个找到的）
        
        注意：每个 task_id 应该只有一个会话，所以返回第一个即可
        """
        sessions = self.get_sessions_by_task_id(task_id)
        return sessions[0] if sessions else None
    
    def start_cleanup_task(self):
        """启动定期清理任务"""
        async def cleanup_loop():
            while True:
                await asyncio.sleep(300)  # 每5分钟清理一次
                self.cleanup_expired_sessions()
        
        if self._cleanup_task is None:
            self._cleanup_task = asyncio.create_task(cleanup_loop())


# 全局会话管理器实例
session_manager = SessionManager()

