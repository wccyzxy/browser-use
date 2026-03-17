"""
Browser 操作服务
"""
import sys
import asyncio
import base64
import json
import logging
import time
from typing import Dict, List, Optional, Any
from pathlib import Path

# 添加项目根目录到路径，以便导入本地的 browser_use
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from browser_use import Agent, Browser
from browser_use.llm import ChatDeepSeek
from app.core.config import settings
from app.services.session_manager import session_manager
import os

# 配置日志
logger = logging.getLogger(__name__)


class BrowserService:
    """浏览器操作服务"""
    
    def __init__(self):
        # 设置代理（如果配置了）
        if settings.http_proxy:
            os.environ['HTTP_PROXY'] = settings.http_proxy
        if settings.https_proxy:
            os.environ['HTTPS_PROXY'] = settings.https_proxy
        if settings.no_proxy:
            os.environ['NO_PROXY'] = settings.no_proxy
        
        # 使用 DeepSeek LLM
        self.llm = ChatDeepSeek(
            base_url=settings.deepseek_base_url,
            model=settings.deepseek_model,
            api_key=settings.deepseek_api_key,
        )
        
        # 初始化缓存
        self._page_cache = {}
        self._cache_max_size = 100  # 最大缓存条目数
        self._cache_ttl = 300  # 缓存有效期（秒）
    
    async def navigate_to_page(
        self,
        session_id: str,
        task: str,
        url: Optional[str] = None
    ) -> Dict[str, Any]:
        """导航到指定页面
        
        Args:
            session_id: 会话 ID
            task: 任务描述，从 API 传入
            url: 目标 URL（可选，用于返回结果）
        """
        browser = session_manager.get_session(session_id)
        if not browser:
            raise ValueError(f"Session {session_id} not found")
        
        # 记录开始信息
        start_time = time.time()
        logger.info(f"[navigate_to_page] Starting - session_id: {session_id[:8]}, task: {task[:100]}, url: {url}")
        
        agent = Agent(
            task=task,
            llm=self.llm,
            browser=browser,
            max_actions_per_step=5,
            step_timeout=settings.browser_timeout,
        )
        
        try:
            # 运行 Agent
            logger.info(f"[navigate_to_page] Running agent...")
            history = await agent.run()
            execution_time = time.time() - start_time
            
            # 详细记录 history 信息
            logger.info(f"[navigate_to_page] Agent completed in {execution_time:.2f}s")
            logger.info(f"[navigate_to_page] History steps: {history.number_of_steps()}")
            logger.info(f"[navigate_to_page] Is done: {history.is_done()}")
            logger.info(f"[navigate_to_page] Is successful: {history.is_successful()}")
            logger.info(f"[navigate_to_page] Has errors: {history.has_errors()}")
            
            # 获取最终结果
            result = history.final_result() or ""
            
            # 获取截图
            screenshot_path = Path(f"/tmp/screenshot_{session_id}.png")
            await browser.take_screenshot(path=str(screenshot_path), full_page=False)
            
            # 读取截图并转换为 base64
            screenshot_base64 = None
            if screenshot_path.exists():
                with open(screenshot_path, 'rb') as f:
                    screenshot_base64 = base64.b64encode(f.read()).decode('utf-8')
                screenshot_path.unlink()  # 删除临时文件
            
            return {
                'success': True,
                'url': url or await browser.get_current_page_url(),
                'result': result,
                'screenshot': screenshot_base64,
            }
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': str(e),
            }
    
    async def extract_detail_urls(
        self,
        session_id: str,
        task: str
    ) -> Dict[str, Any]:
        """提取详情页 URL 列表
        
        Args:
            session_id: 会话 ID
            task: 任务描述，从 API 传入
        """
        browser = session_manager.get_session(session_id)
        if not browser:
            raise ValueError(f"Session {session_id} not found")
        
        agent = Agent(
            task=task,
            llm=self.llm,
            browser=browser,
            max_actions_per_step=3,
            step_timeout=settings.browser_timeout,
        )
        
        try:
            history = await agent.run()
            result = history.final_result() or ""

            # 尝试从结果中提取 URL 列表
            urls = self._extract_urls_from_result(result)

            # 获取截图
            screenshot_path = Path(f"/tmp/screenshot_{session_id}.png")
            await browser.take_screenshot(path=str(screenshot_path), full_page=False)
            
            # 读取截图并转换为 base64
            screenshot_base64 = None
            if screenshot_path.exists():
                with open(screenshot_path, 'rb') as f:
                    screenshot_base64 = base64.b64encode(f.read()).decode('utf-8')
                screenshot_path.unlink() 

            return {
                'success': True,
                'url': await browser.get_current_page_url(),
                'result': {
                    'urls': urls
                },
                'screenshot': screenshot_base64,
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'url': await browser.get_current_page_url(),
                'result': {
                    'urls': []
                },
                'screenshot': None,
            }
    
    async def generate_parser(
        self,
        session_id: str,
        task: str,
        detail_url: str,
        task_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """生成详情页解析器代码
        
        Args:
            session_id: 会话 ID
            task: 任务描述，从 API 传入
            detail_url: 详情页 URL
            task_id: 任务 ID（可选，用于生成 parser_id）
        """
        browser = session_manager.get_session(session_id)
        if not browser:
            raise ValueError(f"Session {session_id} not found")
        
        # 先导航到详情页（如果需要）
        nav_task = f"Navigate to {detail_url}"
        nav_result = await self.navigate_to_page(session_id, nav_task, detail_url)
        if not nav_result.get('success'):
            return {
                'success': False,
                'error': f"Failed to navigate to {detail_url}: {nav_result.get('error')}",
            }
        
        agent = Agent(
            task=task,
            llm=self.llm,
            browser=browser,
            max_actions_per_step=5,
            step_timeout=settings.browser_timeout,
        )
        
        try:
            history = await agent.run()
            parser_code = history.final_result() or ""
            
            # 清理和验证解析器代码
            parser_code = self._clean_parser_code(parser_code)
            
            return {
                'success': True,
                'parserCode': parser_code,
                'parserId': f"parser_{task_id}_{int(asyncio.get_event_loop().time())}" if task_id else None,
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
            }
    
    async def scrape_detail_page(
        self,
        session_id: str,
        url: str,
        parser_code: str
    ) -> Dict[str, Any]:
        """使用解析器爬取详情页数据"""
        browser = session_manager.get_session(session_id)
        if not browser:
            raise ValueError(f"Session {session_id} not found")
        
        # 导航到详情页
        nav_task = f"Navigate to {url}"
        nav_result = await self.navigate_to_page(session_id, nav_task, url)
        if not nav_result.get('success'):
            return {
                'success': False,
                'error': f"Failed to navigate to {url}: {nav_result.get('error')}",
            }
        
        # 执行解析器代码
        try:
            # 获取页面内容 - 使用 DOM 服务获取页面快照
            from browser_use.dom.service import DomService
            dom_service = DomService(browser)
            snapshot = await dom_service.get_snapshot()
            # 获取 markdown 格式的页面内容，如果没有则使用 HTML
            if hasattr(snapshot, 'markdown') and snapshot.markdown:
                page_source = snapshot.markdown
            elif hasattr(snapshot, 'html') and snapshot.html:
                page_source = snapshot.html
            else:
                # 如果都没有，尝试从 agent 历史中获取
                page_source = str(snapshot)
            
            # 创建一个安全的执行环境
            exec_globals = {
                'html': page_source,
                'url': url,
                '__builtins__': __builtins__,
            }
            
            # 执行解析器代码
            exec(parser_code, exec_globals)
            
            # 尝试获取提取的数据
            extracted_data = exec_globals.get('data', {})
            if not extracted_data:
                # 如果没有 data 变量，尝试执行函数
                if 'extract' in exec_globals:
                    extracted_data = exec_globals['extract'](page_source, url)
                elif 'parse' in exec_globals:
                    extracted_data = exec_globals['parse'](page_source, url)
            
            return {
                'success': True,
                'extractedData': extracted_data,
                'url': url,
            }
        except Exception as e:
            return {
                'success': False,
                'error': f"Failed to execute parser: {str(e)}",
            }
    
    async def check_and_navigate_to_next_page(
        self,
        session_id: str,
        task: str
    ) -> Dict[str, Any]:
        """检查并导航到下一页
        
        Args:
            session_id: 会话 ID
            task: 任务描述，从 API 传入
        """
        browser = session_manager.get_session(session_id)
        if not browser:
            raise ValueError(f"Session {session_id} not found")
        
        agent = Agent(
            task=task,
            llm=self.llm,
            browser=browser,
            max_actions_per_step=3,
            step_timeout=settings.browser_timeout,
        )
        
        try:
            history = await agent.run()
            result = history.final_result() or ""
            
            # 检查是否成功导航
            has_next_page = 'has_next_page: true' in result.lower() or 'success' in result.lower()
            
            # 获取当前 URL
            current_url = await browser.get_current_page_url()
            
            return {
                'success': True,
                'hasNextPage': has_next_page,
                'currentPage': current_url,
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'hasNextPage': False,
            }
    
    async def get_screenshot(
        self,
        session_id: str,
        full_page: bool = False
    ) -> Dict[str, Any]:
        """获取当前页面截图"""
        browser = session_manager.get_session(session_id)
        if not browser:
            raise ValueError(f"Session {session_id} not found")
        
        try:
            screenshot_path = Path(f"/tmp/screenshot_{session_id}.png")
            await browser.take_screenshot(
                path=str(screenshot_path),
                full_page=full_page
            )
            
            # 读取截图并转换为 base64
            screenshot_base64 = None
            if screenshot_path.exists():
                with open(screenshot_path, 'rb') as f:
                    screenshot_base64 = base64.b64encode(f.read()).decode('utf-8')
                screenshot_path.unlink()  # 删除临时文件
            
            return {
                'success': True,
                'screenshot': screenshot_base64,
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
            }
    
    async def get_page_source(
        self,
        session_id: str
    ) -> Dict[str, Any]:
        """获取当前页面源码"""
        browser = session_manager.get_session(session_id)
        if not browser:
            raise ValueError(f"Session {session_id} not found")
        
        try:
            # 获取当前页面
            page = await browser.must_get_current_page()
            
            # 获取页面源码
            page_source = await page.get_page_source()
            
            # 获取当前 URL
            current_url = await browser.get_current_page_url()
            
            return {
                'success': True,
                'page_source': page_source,
                'url': current_url,
            }
        except Exception as e:
            logger.error(f"Error getting page source: {str(e)}")
            return {
                'success': False,
                'error': str(e),
            }
    
    async def navigate_and_get_page_source(
        self,
        session_id: str,
        task: str,
        url: Optional[str] = None
    ) -> Dict[str, Any]:
        """导航到指定页面并获取页面源码
        
        Args:
            session_id: 会话 ID
            task: 任务描述，从 API 传入
            url: 目标 URL（可选，用于返回结果）
        """
        browser = session_manager.get_session(session_id)
        if not browser:
            raise ValueError(f"Session {session_id} not found")
        
        # 记录开始信息
        start_time = time.time()
        logger.info(f"[navigate_and_get_page_source] Starting - session_id: {session_id[:8]}, task: {task[:100]}, url: {url}")
        
        agent = Agent(
            task=task,
            llm=self.llm,
            browser=browser,
            max_actions_per_step=5,
            step_timeout=settings.browser_timeout,
        )
        
        try:
            # 运行 Agent 进行导航
            logger.info(f"[navigate_and_get_page_source] Running agent for navigation...")
            history = await agent.run()
            execution_time = time.time() - start_time
            
            # 详细记录 history 信息
            logger.info(f"[navigate_and_get_page_source] Agent completed in {execution_time:.2f}s")
            logger.info(f"[navigate_and_get_page_source] History steps: {history.number_of_steps()}")
            logger.info(f"[navigate_and_get_page_source] Is done: {history.is_done()}")
            logger.info(f"[navigate_and_get_page_source] Is successful: {history.is_successful()}")
            logger.info(f"[navigate_and_get_page_source] Has errors: {history.has_errors()}")
            
            # 获取最终结果
            result = history.final_result() or ""
            
            # 获取当前页面源码
            page = await browser.must_get_current_page()
            page_source = await page.get_page_source()
            
            # 获取当前 URL
            current_url = await browser.get_current_page_url()
            
            return {
                'success': True,
                'url': current_url,
                'result': result,
                'page_source': page_source,
            }
        except Exception as e:
            logger.error(f"[navigate_and_get_page_source] Error: {str(e)}")
            return {
                'success': False,
                'error': str(e),
            }
    
    async def navigate_and_get_page_source_fast(
        self,
        session_id: str,
        task: str,
        url: Optional[str] = None
    ) -> Dict[str, Any]:
        """快速导航到指定页面并获取页面源码（优化版）
        
        优化策略：
        1. 使用更快的 Agent 配置
        2. 并行获取页面源码
        3. 减少不必要的日志
        4. 优化等待时间
        
        Args:
            session_id: 会话 ID
            task: 任务描述，从 API 传入
            url: 目标 URL（可选，用于返回结果）
        """
        browser = session_manager.get_session(session_id)
        if not browser:
            raise ValueError(f"Session {session_id} not found")
        
        page = None
        
        try:
            # 1. 为每个任务创建新的标签页
            page = await browser.new_page(url or 'about:blank')
            logger.debug(f"Task {session_id}: Created new page")
            
            # 2. 等待10秒让页面加载
            await asyncio.sleep(5)
            logger.debug(f"Task {session_id}: Waited 5 seconds")
            
            # 3. 获取页面源码
            page_source = await page.get_page_source()
            
            # 获取当前 URL
            current_url = await browser.get_current_page_url()
            
            return {
                'success': True,
                'url': current_url,
                'result': f"Navigated to {url or 'new page'} and waited 5 seconds",
                'page_source': page_source,
            }
        except Exception as e:
            logger.error(f"[navigate_and_get_page_source] Error: {str(e)}")
            return {
                'success': False,
                'error': str(e),
            }
        finally:
            # 4. 关闭标签页（如果创建成功）
            if page:
                try:
                    await browser.close_page(page)
                    logger.debug(f"Task {session_id}: Closed page")
                except Exception as close_error:
                    logger.warning(f"Task {session_id}: Error closing page: {close_error}")
    
      
    def _extract_urls_from_result(self, result: str) -> List[str]:
        """从结果中提取 URL 列表"""
        urls = []
        
        # 尝试解析 JSON
        try:
            # 查找 JSON 数组
            import re
            json_match = re.search(r'\[.*?\]', result, re.DOTALL)
            if json_match:
                urls = json.loads(json_match.group())
        except:
            pass
        
        # 如果 JSON 解析失败，尝试提取 URL
        if not urls:
            import re
            url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
            urls = re.findall(url_pattern, result)
        
        # 去重
        return list(set(urls))
    
    def _clean_parser_code(self, code: str) -> str:
        """清理解析器代码"""
        # 移除 markdown 代码块标记
        if code.startswith('```'):
            lines = code.split('\n')
            if lines[0].startswith('```'):
                lines = lines[1:]
            if lines[-1].strip() == '```':
                lines = lines[:-1]
            code = '\n'.join(lines)
        
        return code.strip()
    
    async def batch_navigate_and_get_page_source(
        self,
        main_task_id: str,
        tasks: List[Dict[str, Any]],
        preview_mode: bool = False,
        max_concurrent: int = 4
    ) -> Dict[str, Any]:
        """批量导航并获取页面源码（简化并行处理）
        
        每个任务流程：
        1. browser.new_page(url) 创建新标签页
        2. 等待10秒让页面加载
        3. 获取页面源码
        4. close_page(page) 关闭标签页
        
        Args:
            main_task_id: 主任务 ID，用于会话管理
            tasks: 任务列表，每个任务包含 task_id, task, url
            preview_mode: 是否为预览模式
            max_concurrent: 最大并发数（1-4）
        
        Returns:
            包含所有任务结果的字典
        """
        import asyncio
        from typing import List, Dict, Any
        
        # 验证任务数量
        if len(tasks) > 4:
            return {
                'success': False,
                'error': f'Too many tasks: {len(tasks)}. Maximum is 4.'
            }
        
        # 获取或创建浏览器会话
        session_id = await session_manager.get_or_create_session(
            task_id=main_task_id,
            preview_mode=preview_mode
        )
        
        browser = session_manager.get_session(session_id)
        if not browser:
            return {
                'success': False,
                'error': f'Session {session_id} not found'
            }
        
        total_start_time = time.time()
        logger.info(f"[batch_navigate_and_get_page_source] Starting batch of {len(tasks)} tasks, max_concurrent: {max_concurrent}")
        
        try:
            # 创建信号量控制并发数
            semaphore = asyncio.Semaphore(max_concurrent)
            
            async def process_single_task(task_data: Dict[str, Any]) -> Dict[str, Any]:
                """处理单个任务：创建标签页 → 等待10秒 → 获取源码 → 关闭标签页"""
                task_id = task_data['task_id']
                task = task_data['task']
                url = task_data.get('url')
                
                task_start_time = time.time()
                logger.debug(f"[batch] Starting task {task_id}, url: {url}")
                
                async with semaphore:
                    page = None
                    try:
                        # 1. 为每个任务创建新的标签页
                        page = await browser.new_page(url or 'about:blank')
                        logger.debug(f"[batch] Task {task_id}: Created new page")
                        
                        # 2. 等待10秒让页面加载
                        await asyncio.sleep(10)
                        logger.debug(f"[batch] Task {task_id}: Waited 10 seconds")
                        
                        # 3. 获取页面源码
                        page_source = await page.get_page_source()
                        
                        # 获取当前 URL
                        current_url = await browser.get_current_page_url()
                        
                        task_execution_time = time.time() - task_start_time
                        logger.debug(f"[batch] Task {task_id} completed in {task_execution_time:.2f}s")
                        
                        return {
                            'task_id': task_id,
                            'success': True,
                            'url': current_url,
                            'result': f"Navigated to {url or 'new page'} and waited 10 seconds",
                            'page_source': page_source,
                            'execution_time': task_execution_time,
                            'error': None,
                        }
                        
                    except Exception as e:
                        task_execution_time = time.time() - task_start_time
                        logger.error(f"[batch] Error in task {task_id}: {str(e)}")
                        return {
                            'task_id': task_id,
                            'success': False,
                            'execution_time': task_execution_time,
                            'error': str(e),
                        }
                    finally:
                        # 4. 关闭标签页（如果创建成功）
                        if page:
                            try:
                                await browser.close_page(page)
                                logger.debug(f"[batch] Task {task_id}: Closed page")
                            except Exception as close_error:
                                logger.warning(f"[batch] Task {task_id}: Error closing page: {close_error}")
            
            # 并行处理所有任务
            tasks_to_process = [
                process_single_task(task_data) 
                for task_data in tasks
            ]
            
            results = await asyncio.gather(*tasks_to_process, return_exceptions=True)
            
            # 处理异常结果
            processed_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    processed_results.append({
                        'task_id': tasks[i]['task_id'],
                        'success': False,
                        'execution_time': 0,
                        'error': str(result),
                    })
                else:
                    processed_results.append(result)
            
            # 统计信息
            successful_tasks = sum(1 for r in processed_results if r.get('success'))
            failed_tasks = len(processed_results) - successful_tasks
            total_execution_time = time.time() - total_start_time
            
            # 计算平均执行时间（排除失败的任务）
            successful_times = [
                r['execution_time'] for r in processed_results 
                if r.get('success') and 'execution_time' in r
            ]
            avg_execution_time = sum(successful_times) / len(successful_times) if successful_times else 0
            
            logger.info(f"[batch_navigate_and_get_page_source] Batch completed in {total_execution_time:.2f}s. "
                       f"Success: {successful_tasks}/{len(tasks)}, Avg: {avg_execution_time:.2f}s per task")
            
            return {
                'success': True,
                'main_task_id': main_task_id,
                'total_tasks': len(tasks),
                'successful_tasks': successful_tasks,
                'failed_tasks': failed_tasks,
                'total_execution_time': total_execution_time,
                'avg_execution_time': avg_execution_time,
                'results': processed_results,
            }
            
        except Exception as e:
            total_execution_time = time.time() - total_start_time
            logger.error(f"[batch_navigate_and_get_page_source] Batch error: {str(e)}")
            return {
                'success': False,
                'main_task_id': main_task_id,
                'total_tasks': len(tasks),
                'successful_tasks': 0,
                'failed_tasks': len(tasks),
                'total_execution_time': total_execution_time,
                'avg_execution_time': 0,
                'results': [],
                'error': str(e),
            }
    


