"""
API v1 routes
"""

from fastapi import APIRouter

from app.api.v1 import browser

api_router = APIRouter()

api_router.include_router(browser.router, prefix="/browser", tags=["browser"])

