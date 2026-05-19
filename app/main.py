"""FastAPI 应用入口

应用主模块，负责：
- 创建 FastAPI 应用实例
- 注册路由
- 管理生命周期事件（启动/关闭）
- 配置中间件
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db, close_db
from app.middleware.logger import LogMiddleware
from app.routers import users, items, tasks
from app.routers.items import user_items_router


# ═══════════════════════════════════════════════════════════════
# 生命周期管理
# ═══════════════════════════════════════════════════════════════

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理

    startup: 初始化数据库连接，创建表
    shutdown: 关闭数据库连接
    """
    # === 启动阶段 ===
    print(f"🚀 {settings.app_name} v{settings.app_version} 正在启动...")

    # 初始化数据库（创建表）
    await init_db()
    print("✅ 数据库初始化完成")

    yield  # 应用运行期间

    # === 关闭阶段 ===
    print("🛑 正在关闭应用...")
    await close_db()
    print("✅ 数据库连接已关闭")


# ═══════════════════════════════════════════════════════════════
# 创建 FastAPI 应用
# ═══════════════════════════════════════════════════════════════

def create_app() -> FastAPI:
    """创建并配置 FastAPI 应用"""

    app = FastAPI(
        title=settings.app_name,
        description="""
## FastAPI 示例工程

这是一个功能完整的 FastAPI 示例项目，展示了：

- **依赖注入**: 数据库会话、分页参数、配置等
- **异步操作**: async/await 全链路异步
- **数据库 CRUD**: SQLAlchemy 2.0 + aiosqlite 异步 ORM
- **数据验证**: Pydantic v2 请求/响应模型
- **异步任务**: asyncio 后台任务 + BackgroundTasks
- **路由组织**: APIRouter 模块化路由
- **自动文档**: Swagger UI / ReDoc

### 主要模块

| 模块 | 路径 | 说明 |
|------|------|------|
| 用户管理 | `/users` | 用户的增删改查 |
| 物品管理 | `/items` | 物品的增删改查 + 用户嵌套 |
| 异步任务 | `/tasks` | 后台异步任务创建和查询 |
        """,
        version=settings.app_version,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        openapi_tags=[
            {"name": "用户管理", "description": "用户的增删改查操作"},
            {"name": "物品管理", "description": "物品的增删改查及用户关联"},
            {"name": "异步任务", "description": "后台异步任务创建和状态查询"},
        ],
    )

    # ═══════════════════════════════════════════════════════════
    # 注册中间件
    # ═══════════════════════════════════════════════════════════

    # CORS 中间件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 生产环境应限制具体域名
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 日志中间件
    app.add_middleware(LogMiddleware)

    # ═══════════════════════════════════════════════════════════
    # 注册路由
    # ═══════════════════════════════════════════════════════════

    # 主路由
    app.include_router(users.router)
    app.include_router(items.router)
    app.include_router(tasks.router)

    # 嵌套路由
    app.include_router(user_items_router)

    # ═══════════════════════════════════════════════════════════
    # 根路由
    # ═══════════════════════════════════════════════════════════

    @app.get("/", tags=["根路径"])
    async def root():
        """根路径 - 返回应用信息"""
        return {
            "app_name": settings.app_name,
            "version": settings.app_version,
            "docs": "/docs",
            "redoc": "/redoc",
        }

    @app.get("/health", tags=["健康检查"])
    async def health_check():
        """健康检查端点"""
        return {"status": "healthy"}

    return app


# 创建应用实例（供 Uvicorn 使用）
app = create_app()

# ═══════════════════════════════════════════════════════════════
# 入口（直接运行）
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
