"""用户管理路由

包含用户的增删改查接口，展示 FastAPI 的完整 CRUD 操作
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_session
from app.dependencies import DbSession, Pagination, SearchQuery
from app.models import User
from app.schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserListResponse,
    MessageResponse,
)
from app.utils.logger import get_logger

router = APIRouter(prefix="/users", tags=["用户管理"])
logger = get_logger(__name__)


# ═══════════════════════════════════════════════════════════════
# CREATE
# ═══════════════════════════════════════════════════════════════

@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="创建用户",
    description="创建一个新用户",
)
async def create_user(
    db: DbSession,
    user_data: UserCreate,
) -> User:
    """创建用户"""
    # 检查用户名是否已存在
    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"用户名 '{user_data.username}' 已存在",
        )

    # 检查邮箱是否已存在
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"邮箱 '{user_data.email}' 已被注册",
        )

    # 创建用户 (密码简单处理，实际应使用 bcrypt)
    user = User(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=user_data.password + "_hashed",  # 示例
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


# ═══════════════════════════════════════════════════════════════
# READ (List)
# ═══════════════════════════════════════════════════════════════

@router.get(
    "",
    response_model=UserListResponse,
    summary="获取用户列表",
    description="分页获取用户列表，支持搜索",
)
async def list_users(
    db: DbSession,
    pagination: Pagination,
    search: SearchQuery,
) -> dict:
    """获取用户列表"""
    logger.info(
        f"查询用户列表 - 页码: {pagination.page}, "
        f"每页: {pagination.page_size}, 搜索词: '{search.keyword}'"
    )

    # 构建基础查询
    query = select(User)

    # 搜索过滤
    if search.keyword:
        logger.debug(f"应用搜索过滤: {search.keyword}")
        query = query.where(
            User.username.ilike(f"%{search.keyword}%")
            | User.email.ilike(f"%{search.keyword}%")
            | User.full_name.ilike(f"%{search.keyword}%")
        )

    # 统计总数
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    logger.debug(f"用户总数: {total}")

    # 排序
    sort_column = getattr(User, search.sort_by, User.id)
    if search.sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    # 分页
    query = query.offset(pagination.offset).limit(pagination.page_size)

    # 执行查询
    result = await db.execute(query)
    users = result.scalars().all()

    logger.info(f"返回 {len(users)} 个用户")

    return {
        "total": total,
        "items": users,
    }


# ═══════════════════════════════════════════════════════════════
# READ (Single)
# ═══════════════════════════════════════════════════════════════

@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="获取用户详情",
    description="根据用户 ID 获取详细信息",
)
async def get_user(
    db: DbSession,
    user_id: int,
) -> User:
    """获取用户详情"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户 ID {user_id} 不存在",
        )

    return user


# ═══════════════════════════════════════════════════════════════
# UPDATE
# ═══════════════════════════════════════════════════════════════

@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="更新用户",
    description="部分更新用户信息",
)
async def update_user(
    db: DbSession,
    user_id: int,
    user_data: UserUpdate,
) -> User:
    """更新用户"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户 ID {user_id} 不存在",
        )

    # 只更新提供的字段
    update_data = user_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)
    return user


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="全量更新用户",
    description="替换用户全部信息",
)
async def replace_user(
    db: DbSession,
    user_id: int,
    user_data: UserCreate,
) -> User:
    """全量更新用户"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户 ID {user_id} 不存在",
        )

    user.username = user_data.username
    user.email = user_data.email
    user.full_name = user_data.full_name
    user.hashed_password = user_data.password + "_hashed"

    await db.commit()
    await db.refresh(user)
    return user


# ═══════════════════════════════════════════════════════════════
# DELETE
# ═══════════════════════════════════════════════════════════════

@router.delete(
    "/{user_id}",
    response_model=MessageResponse,
    summary="删除用户",
    description="删除指定用户及其关联数据",
)
async def delete_user(
    db: DbSession,
    user_id: int,
) -> dict:
    """删除用户"""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户 ID {user_id} 不存在",
        )

    await db.delete(user)
    await db.commit()

    return {"message": f"用户 '{user.username}' 已删除"}
