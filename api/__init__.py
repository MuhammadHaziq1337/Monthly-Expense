from fastapi import APIRouter
from api.health import router as health_router
from api.profile import router as profile_router
from api.categories import router as categories_router
from api.transactions import router as transactions_router
from api.budgets import router as budgets_router
from api.analytics import router as analytics_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(health_router)
api_router.include_router(profile_router)
api_router.include_router(categories_router)
api_router.include_router(transactions_router)
api_router.include_router(budgets_router)
api_router.include_router(analytics_router)
