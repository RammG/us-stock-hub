from app.routers.news import router as news_router
from app.routers.stocks import router as stocks_router
from app.routers.investments import router as investments_router

__all__ = ["news_router", "stocks_router", "investments_router"]
