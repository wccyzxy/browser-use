"""
Browser API schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class NavigateRequest(BaseModel):
	"""导航请求"""

	task_id: str = Field(..., description='任务 ID')
	task: str = Field(..., description='任务描述，描述需要执行的导航操作')
	url: Optional[str] = Field(None, description='目标 URL（可选，task 中可能已包含）')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')


class NavigateResponse(BaseModel):
	"""导航响应"""

	success: bool
	url: Optional[str] = None
	result: Optional[str] = None
	screenshot: Optional[str] = None
	error: Optional[str] = None


class ExtractUrlsRequest(BaseModel):
	"""提取 URL 请求"""

	task_id: str = Field(..., description='任务 ID')
	task: str = Field(..., description='任务描述，描述如何提取详情页 URL')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')


class ExtractUrlsResponse(BaseModel):
	"""提取 URL 响应"""

	success: bool
	url: Optional[str] = None
	result: Optional[Dict[str, Any]] = Field(None, description='提取的结果')
	screenshot: Optional[str] = Field(None, description='执行完成后的页面截图')
	error: Optional[str] = None


class GenerateParserRequest(BaseModel):
	"""生成解析器请求"""

	task_id: str = Field(..., description='任务 ID')
	task: str = Field(..., description='任务描述，描述如何生成解析器')
	url: str = Field(..., description='详情页 URL')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')


class GenerateParserResponse(BaseModel):
	"""生成解析器响应"""

	success: bool
	parser_code: Optional[str] = Field(None, alias='parserCode', description='生成的解析器代码')
	parser_id: Optional[str] = Field(None, alias='parserId', description='解析器 ID')
	error: Optional[str] = None

	class Config:
		populate_by_name = True


class ScrapeDetailRequest(BaseModel):
	"""爬取详情页请求"""

	task_id: str = Field(..., description='任务 ID')
	url: str = Field(..., description='详情页 URL')
	parser_code: str = Field(..., alias='parserCode', description='解析器代码')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')

	class Config:
		populate_by_name = True


class ScrapeDetailResponse(BaseModel):
	"""爬取详情页响应"""

	success: bool
	extracted_data: Optional[Dict[str, Any]] = Field(None, alias='extractedData', description='提取的数据')
	url: Optional[str] = None
	error: Optional[str] = None

	class Config:
		populate_by_name = True


class PaginateRequest(BaseModel):
	"""翻页请求"""

	task_id: str = Field(..., description='任务 ID')
	task: str = Field(..., description='任务描述，描述如何检查并导航到下一页')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')


class PaginateResponse(BaseModel):
	"""翻页响应"""

	success: bool
	has_next_page: bool = Field(False, alias='hasNextPage', description='是否有下一页')
	current_page: Optional[str] = Field(None, alias='currentPage', description='当前页面 URL')
	error: Optional[str] = None

	class Config:
		populate_by_name = True


class ScreenshotRequest(BaseModel):
	"""截图请求"""

	task_id: str = Field(..., description='任务 ID')
	full_page: bool = Field(False, description='是否截取整页')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')


class ScreenshotResponse(BaseModel):
	"""截图响应"""

	success: bool
	screenshot: Optional[str] = None
	error: Optional[str] = None


class CreateSessionRequest(BaseModel):
	"""创建会话请求"""

	task_id: str = Field(..., description='任务 ID')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')


class SessionResponse(BaseModel):
	"""会话响应（不包含 session_id，外部不可见）"""

	task_id: str
	preview_mode: bool = False
	created_at: float
	last_used: float


class GetPageSourceRequest(BaseModel):
	"""获取页面源码请求"""

	task_id: str = Field(..., description='任务 ID')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')


class GetPageSourceResponse(BaseModel):
	"""获取页面源码响应"""

	success: bool
	page_source: Optional[str] = Field(None, alias='pageSource', description='页面 HTML 源码')
	url: Optional[str] = None
	error: Optional[str] = None

	class Config:
		populate_by_name = True


class NavigateAndGetSourceRequest(BaseModel):
	"""导航并获取源码请求"""

	task_id: str = Field(..., description='任务 ID')
	task: str = Field(..., description='任务描述，描述需要执行的导航操作')
	url: Optional[str] = Field(None, description='目标 URL（可选，task 中可能已包含）')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')


class NavigateAndGetSourceResponse(BaseModel):
	"""导航并获取源码响应"""

	success: bool
	url: Optional[str] = None
	result: Optional[str] = None
	screenshot: Optional[str] = None
	page_source: Optional[str] = Field(None, alias='pageSource', description='页面 HTML 源码')
	error: Optional[str] = None

	class Config:
		populate_by_name = True


class NavigateAndGetSourceFastRequest(BaseModel):
	"""快速导航并获取源码请求"""

	task_id: str = Field(..., description='任务 ID')
	task: str = Field(..., description='任务描述，描述需要执行的导航操作')
	url: str = Field(..., description='目标 URL（可选，task 中可能已包含）')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')
	use_cache: bool = Field(True, description='是否使用缓存')
	wait_seconds: Optional[int] = Field(None, ge=1, description='页面加载等待时间（秒），默认使用 PAGE_LOAD_WAIT_TIME 环境变量')


class NavigateAndGetSourceFastResponse(BaseModel):
	"""快速导航并获取源码响应"""

	success: bool
	url: Optional[str] = None
	result: Optional[str] = None
	page_source: Optional[str] = Field(None, alias='pageSource', description='页面 HTML 源码')
	cached: Optional[bool] = Field(False, description='是否来自缓存')
	execution_time: Optional[float] = Field(None, description='执行时间（秒）')
	error: Optional[str] = None

	class Config:
		populate_by_name = True


class BatchTaskItem(BaseModel):
	"""批量任务中的单个任务项"""

	task_id: str = Field(..., description='任务 ID（在批量中唯一）')
	task: str = Field(..., description='任务描述')
	url: Optional[str] = Field(None, description='目标 URL（可选）')


class BatchNavigateAndGetSourceRequest(BaseModel):
	"""批量导航并获取源码请求"""

	main_task_id: str = Field(..., description='主任务 ID，用于会话管理')
	tasks: List[BatchTaskItem] = Field(..., description='任务列表，最多4个')
	preview_mode: bool = Field(False, description='是否为预览模式')
	max_concurrent: int = Field(4, ge=1, le=4, description='最大并发数，1-4')
	wait_seconds: Optional[int] = Field(None, ge=1, description='页面加载等待时间（秒），默认使用 PAGE_LOAD_WAIT_TIME 环境变量')


class BatchTaskResult(BaseModel):
	"""批量任务中单个任务的结果"""

	task_id: str
	success: bool
	url: Optional[str] = None
	result: Optional[str] = None
	page_source: Optional[str] = Field(None, alias='pageSource', description='页面 HTML 源码')
	execution_time: Optional[float] = Field(None, description='执行时间（秒）')
	error: Optional[str] = None

	class Config:
		populate_by_name = True


class BatchNavigateAndGetSourceResponse(BaseModel):
	"""批量导航并获取源码响应"""

	success: bool
	main_task_id: str
	total_tasks: int
	successful_tasks: int
	failed_tasks: int
	total_execution_time: float = Field(..., description='总执行时间（秒）')
	avg_execution_time: float = Field(..., description='平均每个任务执行时间（秒）')
	results: List[BatchTaskResult] = Field(..., description='各个任务的结果')
	error: Optional[str] = None

	class Config:
		populate_by_name = True


class SearchItem(BaseModel):
	"""搜索结果项"""

	position: int
	title: str
	url: str
	description: str


class SearchRequest(BaseModel):
	"""搜索请求"""

	task_id: str = Field(..., description='任务 ID')
	query: str = Field(..., description='搜索查询内容')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')


class SearchResponse(BaseModel):
	"""搜索响应"""

	success: bool
	items: List[SearchItem] = Field([], description='搜索结果列表')
	page_source: Optional[str] = Field(None, alias='pageSource', description='页面 HTML 源码')
	error: Optional[str] = None

	class Config:
		populate_by_name = True


class HtmlToMdRequest(BaseModel):
	"""HTML 转 Markdown 请求"""

	task_id: str = Field(..., description='任务 ID')
	url: str = Field(..., description='目标 URL')
	preview_mode: bool = Field(False, description='是否为预览模式，预览模式下不会自动清理')


class HtmlToMdResponse(BaseModel):
	"""HTML 转 Markdown 响应"""

	success: bool
	page_source: Optional[str] = Field(None, alias='pageSource', description='页面 HTML 源码')
	markdown: Optional[str] = Field(None, description='转换后的 Markdown 内容')
	error: Optional[str] = None

	class Config:
		populate_by_name = True
