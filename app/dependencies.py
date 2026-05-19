"""依赖注入系统

使用 FastAPI 的 Depends 实现依赖注入
包括数据库会话、分页参数、认证等
"""

from typing import Annotated, Optional

from fastapi import Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings, settings
from app.database import get_db_session


# ═══════════════════════════════════════════════════════════════
# 数据库会话依赖
# ═══════════════════════════════════════════════════════════════

DbSession = Annotated[AsyncSession, Depends(get_db_session)]
"""数据库会话依赖类型别名

使用方式:
    @router.get("/users")
    async def list_users(db: DbSession):
        ...
"""


# ═══════════════════════════════════════════════════════════════
# 配置依赖
# ═══════════════════════════════════════════════════════════════

async def get_settings() -> Settings:
    """获取应用配置"""
    return settings


AppSettings = Annotated[Settings, Depends(get_settings)]
"""配置依赖类型别名"""


# ═══════════════════════════════════════════════════════════════
# 分页参数依赖
# ═══════════════════════════════════════════════════════════════

class PaginationParams:
    """分页参数类"""

    def __init__(
        self,
        page: int = Query(1, ge=1, description="页码"),
        page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    ):
        self.page = page
        self.page_size = page_size
        self.offset = (page - 1) * page_size


Pagination = Annotated[PaginationParams, Depends()]
"""分页参数依赖类型别名"""


# ═══════════════════════════════════════════════════════════════
# 搜索参数依赖
# ═══════════════════════════════════════════════════════════════

class SearchParams:
    """搜索参数类"""

    def __init__(
        self,
        keyword: Optional[str] = Query(None, description="搜索关键词"),
        sort_by: str = Query("id", description="排序字段"),
        sort_order: str = Query("desc", pattern="^(asc|desc)$", description="排序方向"),
    ):
        self.keyword = keyword
        self.sort_by = sort_by
        self.sort_order = sort_order


SearchQuery = Annotated[SearchParams, Depends()]
"""搜索参数依赖类型别名"""


# ═══════════════════════════════════════════════════════════════
# 简单的 API Key 认证依赖 (示例)
# ═══════════════════════════════════════════════════════════════

from fastapi.security import APIKeyHeader
from fastapi import HTTPException, status

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: Optional[str] = Depends(api_key_header)) -> str:
    """验证 API Key (示例实现)"""
    # 实际项目中应从环境变量或数据库读取
    valid_keys = {"test-api-key-123", "test-api-key-456"}

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key is missing",
        )

    if api_key not in valid_keys:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key",
        )

    return api_key


ApiKeyAuth = Annotated[str, Depends(verify_api_key)]
"""API Key 认证依赖类型别名"""
