"""
Browser 操作 API 路由
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from typing import Optional

logger = logging.getLogger(__name__)

from app.services.browser_service import BrowserService
from app.services.session_manager import session_manager
from app.schemas.browser import (
	NavigateRequest,
	NavigateResponse,
	ExtractUrlsRequest,
	ExtractUrlsResponse,
	GenerateParserRequest,
	GenerateParserResponse,
	ScrapeDetailRequest,
	ScrapeDetailResponse,
	PaginateRequest,
	PaginateResponse,
	ScreenshotRequest,
	ScreenshotResponse,
	CreateSessionRequest,
	SessionResponse,
	GetPageSourceRequest,
	GetPageSourceResponse,
	NavigateAndGetSourceRequest,
	NavigateAndGetSourceResponse,
	NavigateAndGetSourceFastRequest,
	NavigateAndGetSourceFastResponse,
	BatchNavigateAndGetSourceRequest,
	BatchNavigateAndGetSourceResponse,
	SearchRequest,
	SearchResponse,
	HtmlToMdRequest,
	HtmlToMdResponse,
)

router = APIRouter()
browser_service = BrowserService()


@router.post('/session', response_model=SessionResponse)
async def create_session(request: CreateSessionRequest):
	"""创建新的浏览器会话

	注意：每个 task_id 只能有一个会话。如果该 task_id 已存在会话，将返回现有会话。
	"""
	logger.info(f'Creating session for task {request.task_id}, preview_mode: {request.preview_mode}')

	try:
		# 使用 get_or_create_session 确保每个 task_id 只有一个会话
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)
		session_data = session_manager._sessions[session_id]

		logger.info(f'Session created successfully: {session_id}')

		return SessionResponse(
			task_id=session_data.get('task_id'),
			preview_mode=session_data.get('preview_mode', False),
			created_at=session_data['created_at'],
			last_used=session_data['last_used'],
		)
	except ValueError as e:
		logger.warning(f'ValueError creating session for task {request.task_id}: {str(e)}')
		raise HTTPException(status_code=400, detail=str(e))
	except Exception as e:
		logger.error(f'Unexpected error creating session for task {request.task_id}: {str(e)}')
		# 处理其他异常（如浏览器启动失败等）
		raise HTTPException(status_code=503, detail=f'Failed to create browser session: {str(e)}')


@router.delete('/session/task/{task_id}')
async def close_session(task_id: str):
	"""通过 task_id 关闭浏览器会话

	注意：preview_mode 的会话必须通过此接口手动关闭，不会被自动清理
	"""
	session_id = session_manager.get_session_by_task_id(task_id)
	if not session_id:
		raise HTTPException(status_code=404, detail=f'Session not found for task {task_id}')

	success = await session_manager.close_session(session_id)
	if not success:
		raise HTTPException(status_code=404, detail='Session not found')
	return {'success': True, 'message': 'Session closed'}


@router.get('/session/task/{task_id}', response_model=SessionResponse)
async def get_session(task_id: str):
	"""通过 task_id 获取会话信息"""
	session_id = session_manager.get_session_by_task_id(task_id)
	if not session_id:
		raise HTTPException(status_code=404, detail=f'Session not found for task {task_id}')

	session_info = session_manager.get_session_info(session_id)
	if not session_info:
		raise HTTPException(status_code=404, detail='Session not found')

	return SessionResponse(
		task_id=session_info.get('task_id'),
		preview_mode=session_info.get('preview_mode', False),
		created_at=session_info.get('created_at'),
		last_used=session_info.get('last_used'),
	)


@router.post('/navigate', response_model=NavigateResponse)
async def navigate(request: NavigateRequest):
	"""导航到指定页面"""
	try:
		# 通过 task_id 获取或创建会话
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)

		result = await browser_service.navigate_to_page(session_id=session_id, task=request.task, url=request.url)

		if result.get('success'):
			return NavigateResponse(
				success=True,
				url=result.get('url'),
				result=result.get('result'),
				screenshot=result.get('screenshot'),
			)
		else:
			return NavigateResponse(
				success=False,
				error=result.get('error'),
			)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))


@router.post('/extract-urls', response_model=ExtractUrlsResponse)
async def extract_urls(request: ExtractUrlsRequest):
	"""提取详情页 URL 列表"""
	try:
		# 通过 task_id 获取或创建会话
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)

		result = await browser_service.extract_detail_urls(session_id=session_id, task=request.task)

		return ExtractUrlsResponse(
			success=result.get('success', False),
			url=result.get('url'),
			result=result.get('result'),
			screenshot=result.get('screenshot'),
		)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))


@router.post('/generate-parser', response_model=GenerateParserResponse)
async def generate_parser(request: GenerateParserRequest):
	"""生成详情页解析器"""
	try:
		# 通过 task_id 获取或创建会话
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)

		result = await browser_service.generate_parser(
			session_id=session_id, task=request.task, detail_url=request.url, task_id=request.task_id
		)

		return GenerateParserResponse(
			success=result.get('success', False),
			parser_code=result.get('parserCode'),
			parser_id=result.get('parserId'),
			error=result.get('error'),
		)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))


@router.post('/scrape-detail', response_model=ScrapeDetailResponse)
async def scrape_detail(request: ScrapeDetailRequest):
	"""爬取详情页数据"""
	try:
		# 通过 task_id 获取或创建会话
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)

		result = await browser_service.scrape_detail_page(session_id=session_id, url=request.url, parser_code=request.parser_code)

		return ScrapeDetailResponse(
			success=result.get('success', False),
			extracted_data=result.get('extractedData'),
			url=result.get('url'),
			error=result.get('error'),
		)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))


@router.post('/paginate', response_model=PaginateResponse)
async def paginate(request: PaginateRequest):
	"""检查并导航到下一页"""
	try:
		# 通过 task_id 获取或创建会话
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)

		result = await browser_service.check_and_navigate_to_next_page(session_id=session_id, task=request.task)

		return PaginateResponse(
			success=result.get('success', False),
			has_next_page=result.get('hasNextPage', False),
			current_page=result.get('currentPage'),
			error=result.get('error'),
		)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))


@router.post('/screenshot', response_model=ScreenshotResponse)
async def get_screenshot(request: ScreenshotRequest):
	"""获取当前页面截图"""
	try:
		# 通过 task_id 获取或创建会话
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)

		result = await browser_service.get_screenshot(session_id=session_id, full_page=request.full_page)

		return ScreenshotResponse(
			success=result.get('success', False),
			screenshot=result.get('screenshot'),
			error=result.get('error'),
		)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))


@router.post('/get-page-source', response_model=GetPageSourceResponse)
async def get_page_source(request: GetPageSourceRequest):
	"""获取当前页面源码"""
	try:
		# 通过 task_id 获取或创建会话
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)

		result = await browser_service.get_page_source(session_id=session_id)

		return GetPageSourceResponse(
			success=result.get('success', False),
			page_source=result.get('page_source'),
			url=result.get('url'),
			error=result.get('error'),
		)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))


@router.post('/navigate-and-get-source', response_model=NavigateAndGetSourceResponse)
async def navigate_and_get_source(request: NavigateAndGetSourceRequest):
	"""导航到指定页面并获取页面源码"""
	try:
		# 通过 task_id 获取或创建会话
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)

		result = await browser_service.navigate_and_get_page_source(session_id=session_id, task=request.task, url=request.url)

		if result.get('success'):
			return NavigateAndGetSourceResponse(
				success=True,
				url=result.get('url'),
				result=result.get('result'),
				page_source=result.get('page_source'),
			)
		else:
			return NavigateAndGetSourceResponse(
				success=False,
				error=result.get('error'),
			)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))


@router.post('/navigate-and-get-source-fast', response_model=NavigateAndGetSourceFastResponse)
async def navigate_and_get_source_fast(request: NavigateAndGetSourceFastRequest):
	"""快速导航到指定页面并获取页面源码（优化版）"""
	try:
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)

		result = await browser_service.navigate_and_get_page_source_fast(
			session_id=session_id, task=request.task, url=request.url, wait_seconds=request.wait_seconds
		)

		if result.get('success'):
			return NavigateAndGetSourceFastResponse(
				success=True,
				url=result.get('url'),
				result=result.get('result'),
				page_source=result.get('page_source'),
			)
		else:
			return NavigateAndGetSourceFastResponse(
				success=False,
				error=result.get('error'),
			)
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e))


@router.post('/batch-navigate-and-get-source', response_model=BatchNavigateAndGetSourceResponse)
async def batch_navigate_and_get_source(request: BatchNavigateAndGetSourceRequest):
	"""批量导航并获取页面源码（并行处理）

	每个任务流程：
	1. 创建新标签页
	2. 等待10秒让页面加载
	3. 获取页面源码
	4. 关闭标签页

	最多同时处理4个任务。
	"""
	try:
		# 验证任务数量
		if len(request.tasks) > 4:
			return BatchNavigateAndGetSourceResponse(
				success=False,
				main_task_id=request.main_task_id,
				total_tasks=len(request.tasks),
				successful_tasks=0,
				failed_tasks=len(request.tasks),
				total_execution_time=0,
				avg_execution_time=0,
				results=[],
				error=f'Too many tasks: {len(request.tasks)}. Maximum is 4.',
			)

		# 准备任务数据
		tasks_data = []
		for task_item in request.tasks:
			tasks_data.append({'task_id': task_item.task_id, 'task': task_item.task, 'url': task_item.url})

		# 调用批量处理方法
		result = await browser_service.batch_navigate_and_get_page_source(
			main_task_id=request.main_task_id,
			tasks=tasks_data,
			preview_mode=request.preview_mode,
			max_concurrent=request.max_concurrent,
			wait_seconds=request.wait_seconds,
		)

		if result.get('success'):
			return BatchNavigateAndGetSourceResponse(
				success=True,
				main_task_id=result['main_task_id'],
				total_tasks=result['total_tasks'],
				successful_tasks=result['successful_tasks'],
				failed_tasks=result['failed_tasks'],
				total_execution_time=result['total_execution_time'],
				avg_execution_time=result['avg_execution_time'],
				results=result['results'],
				error=None,
			)
		else:
			return BatchNavigateAndGetSourceResponse(
				success=False,
				main_task_id=request.main_task_id,
				total_tasks=len(request.tasks),
				successful_tasks=0,
				failed_tasks=len(request.tasks),
				total_execution_time=result.get('total_execution_time', 0),
				avg_execution_time=0,
				results=[],
				error=result.get('error', 'Unknown error'),
			)

	except Exception as e:
		logger.error(f'Error in batch_navigate_and_get_source: {str(e)}')
		return BatchNavigateAndGetSourceResponse(
			success=False,
			main_task_id=request.main_task_id,
			total_tasks=len(request.tasks),
			successful_tasks=0,
			failed_tasks=len(request.tasks),
			total_execution_time=0,
			avg_execution_time=0,
			results=[],
			error=str(e),
		)


@router.post('/search', response_model=SearchResponse)
async def search(request: SearchRequest):
	"""执行 Google 搜索并解析结果

	1. 构建 Google 搜索 URL: https://www.google.com/search?q={query}
	2. 调用 browser_service.navigate_and_get_page_source_fast 获取页面源码
	3. 解析搜索结果页面，提取 items
	"""
	try:
		# 构建 Google 搜索 URL
		import urllib.parse

		encoded_query = urllib.parse.quote(request.query)
		search_url = f'https://www.google.com/search?q={encoded_query}'

		# 通过 task_id 获取或创建会话
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)

		# 调用快速导航方法获取页面源码
		result = await browser_service.navigate_and_get_page_source_fast(
			session_id=session_id, task=f'Search Google for: {request.query}', url=search_url
		)

		if not result.get('success'):
			return SearchResponse(
				success=False,
				items=[],
				error=result.get('error'),
			)

		# 解析搜索结果
		page_source = result.get('page_source', '')
		if page_source:
			# 导入解析函数
			from bs4 import BeautifulSoup
			import re

			def parse_results(html_content):
				"""解析Google搜索结果页面"""
				soup = BeautifulSoup(html_content, 'html.parser')
				results = []

				# 查找所有搜索结果（需要根据Google的实际HTML结构调整
				search_div = soup.find('div', id='search')
				if not search_div:
					return results

				search_results = search_div.find_all('div', attrs={'data-rpos': True})
				valid_results = []
				for result in search_results:
					rpos = result.get('data-rpos', '')
					try:
						rpos_int = int(rpos)
						if rpos_int < 0:
							continue
					except ValueError:
						continue

					# People Also Ask
					if result.find('div', attrs={'data-initq': True}):
						continue
					valid_results.append(result)

				for position, result in enumerate(valid_results, 1):
					try:
						# 提取标题
						title_elem = result.find('h3')
						if not title_elem:
							title_elem = result.find('div', attrs={'role': 'heading'})
						if not title_elem:
							title_elem = result.find('div', class_='tNxQIb ynAwRc OSrXXb')
						title = title_elem.get_text() if title_elem else 'N/A'

						# 提取描述
						desc_elem = result.find('div', class_='VwiC3b')  # Google描述的类名
						if not desc_elem:
							desc_elem = result.find('div', class_='vqseUe')
						if not desc_elem:
							desc_elem = result.find('div', class_='qCr3Hd vwPXuf')
						if not desc_elem:
							desc_elem = result.find('div', class_='ITZIwc p4wth')
						description = 'N/A'
						if desc_elem:
							desc_copy = desc_elem.__copy__()
							for a_tag in desc_copy.find_all('a'):
								a_tag.decompose()  # 删除a标签
							description = desc_copy.get_text(separator=' ', strip=True)

						# 提取链接
						link_elem = result.find('a')
						url = link_elem.get('href') if link_elem else 'N/A'
						# 清理Google的URL重定向
						if url and url.startswith('/url?q='):
							match = re.search(r'/url\?q=([^&]+)', url)
							if match:
								url = match.group(1)

						# 创建结果字典
						result_data = {'position': position, 'title': title, 'url': url, 'description': description}

						results.append(result_data)

					except Exception as e:
						logger.warning(f'解析第{position}个结果时出错: {e}')
						continue

				return results

			items = parse_results(page_source)
		else:
			items = []

		return SearchResponse(
			success=True,
			items=items,
			# page_source=page_source,
		)

	except Exception as e:
		logger.error(f'Error in search: {str(e)}')
		return SearchResponse(
			success=False,
			items=[],
			error=str(e),
		)


@router.post('/html-to-md', response_model=HtmlToMdResponse)
async def html_to_md(request: HtmlToMdRequest):
	"""将指定 URL 的 HTML 转换为 Markdown

	1. 调用 browser_service.navigate_and_get_page_source_fast 获取页面源码
	2. 使用 html2text 将 HTML 转换为 Markdown
	"""
	try:
		# 通过 task_id 获取或创建会话
		session_id = await session_manager.get_or_create_session(task_id=request.task_id, preview_mode=request.preview_mode)

		# 调用快速导航方法获取页面源码
		result = await browser_service.navigate_and_get_page_source_fast(
			session_id=session_id, task=f'Navigate to URL: {request.url}', url=request.url
		)

		if not result.get('success'):
			return HtmlToMdResponse(
				success=False,
				error=result.get('error'),
			)

		# 转换 HTML 为 Markdown
		page_source = result.get('page_source', '')
		markdown = ''

		if page_source:
			try:
				import html2text
				from bs4 import BeautifulSoup

				soup = BeautifulSoup(page_source, 'html.parser')
				title = soup.title.string if soup.title else ''

				description = ''
				meta_desc = soup.find('meta', attrs={'name': 'description'})
				if meta_desc and meta_desc.get('content'):
					description = meta_desc.get('content')

				h = html2text.HTML2Text()
				h.ignore_links = False
				body_markdown = h.handle(str(soup.body)) if soup.body else ''
				markdown = f"""---
title: {title}
description: {description}
---

{body_markdown}
"""
			except Exception as e:
				logger.error(f'Error converting HTML to Markdown: {str(e)}')
				markdown = f'Error converting HTML to Markdown: {str(e)}'

		return HtmlToMdResponse(
			success=True,
			# page_source=page_source,
			markdown=markdown,
		)

	except Exception as e:
		logger.error(f'Error in html_to_md: {str(e)}')
		return HtmlToMdResponse(
			success=False,
			error=str(e),
		)
