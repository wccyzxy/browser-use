"""
Pydantic schemas for API requests and responses
"""

from .browser import (
    NavigateRequest,
    NavigateResponse,
    ExtractUrlsResponse,
    GenerateParserRequest,
    GenerateParserResponse,
    ScrapeDetailRequest,
    ScrapeDetailResponse,
    PaginateResponse,
    ScreenshotResponse,
    CreateSessionRequest,
    SessionResponse,
)

__all__ = [
    "NavigateRequest",
    "NavigateResponse",
    "ExtractUrlsResponse",
    "GenerateParserRequest",
    "GenerateParserResponse",
    "ScrapeDetailRequest",
    "ScrapeDetailResponse",
    "PaginateResponse",
    "ScreenshotResponse",
    "CreateSessionRequest",
    "SessionResponse",
]

