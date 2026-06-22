from .health import health_router

routers = [
    health_router,
]

__all__ = ["routers"]
