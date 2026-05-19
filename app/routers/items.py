"""物品管理路由

展示一对多关系的数据库操作和嵌套路由
"""

from typing import Optional

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.dependencies import DbSession, Pagination, SearchQuery
from app.models import Item, User
from app.schemas import (
    ItemCreate,
    ItemUpdate,
    ItemResponse,
    ItemListResponse,
    MessageResponse,
)

router = APIRouter(prefix="/items", tags=["物品管理"])


# ═══════════════════════════════════════════════════════════════
# CREATE
# ═══════════════════════════════════════════════════════════════

@router.post(
    "",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="创建物品",
)
async def create_item(
    db: DbSession,
    item_data: ItemCreate,
) -> Item:
    """创建物品"""
    # 验证用户是否存在
    user_result = await db.execute(select(User).where(User.id == item_data.owner_id))
    if not user_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户 ID {item_data.owner_id} 不存在",
        )

    item = Item(
        name=item_data.name,
        description=item_data.description,
        price=item_data.price,
        is_available=item_data.is_available,
        owner_id=item_data.owner_id,
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


# ═══════════════════════════════════════════════════════════════
# READ (List)
# ═══════════════════════════════════════════════════════════════

@router.get(
    "",
    response_model=ItemListResponse,
    summary="获取物品列表",
)
async def list_items(
    db: DbSession,
    pagination: Pagination,
    search: SearchQuery,
    owner_id: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
) -> dict:
    """获取物品列表，支持按用户和价格过滤"""
    query = select(Item).options(selectinload(Item.owner))

    # 过滤条件
    if owner_id:
        query = query.where(Item.owner_id == owner_id)
    if min_price is not None:
        query = query.where(Item.price >= min_price)
    if max_price is not None:
        query = query.where(Item.price <= max_price)
    if search.keyword:
        query = query.where(Item.name.ilike(f"%{search.keyword}%"))

    # 统计
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar_one()

    # 分页
    query = query.offset(pagination.offset).limit(pagination.page_size)

    result = await db.execute(query)
    items = result.scalars().all()

    return {"total": total, "items": items}


# ═══════════════════════════════════════════════════════════════
# READ (Single)
# ═══════════════════════════════════════════════════════════════

@router.get(
    "/{item_id}",
    response_model=ItemResponse,
    summary="获取物品详情",
)
async def get_item(
    db: DbSession,
    item_id: int,
) -> Item:
    """获取物品详情"""
    result = await db.execute(
        select(Item).options(selectinload(Item.owner)).where(Item.id == item_id)
    )
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"物品 ID {item_id} 不存在",
        )

    return item


# ═══════════════════════════════════════════════════════════════
# UPDATE
# ═══════════════════════════════════════════════════════════════

@router.patch(
    "/{item_id}",
    response_model=ItemResponse,
    summary="更新物品",
)
async def update_item(
    db: DbSession,
    item_id: int,
    item_data: ItemUpdate,
) -> Item:
    """更新物品信息"""
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"物品 ID {item_id} 不存在",
        )

    update_data = item_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)

    await db.commit()
    await db.refresh(item)
    return item


# ═══════════════════════════════════════════════════════════════
# DELETE
# ═══════════════════════════════════════════════════════════════

@router.delete(
    "/{item_id}",
    response_model=MessageResponse,
    summary="删除物品",
)
async def delete_item(
    db: DbSession,
    item_id: int,
) -> dict:
    """删除物品"""
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"物品 ID {item_id} 不存在",
        )

    await db.delete(item)
    await db.commit()

    return {"message": f"物品 '{item.name}' 已删除"}


# ═══════════════════════════════════════════════════════════════
# 用户嵌套路由: /users/{user_id}/items
# ═══════════════════════════════════════════════════════════════

from fastapi import APIRouter as NestedRouter

user_items_router = APIRouter(tags=["用户物品"])


@user_items_router.get(
    "/users/{user_id}/items",
    response_model=ItemListResponse,
    summary="获取用户的所有物品",
)
async def list_user_items(
    db: DbSession,
    user_id: int,
    pagination: Pagination,
) -> dict:
    """获取指定用户的所有物品"""
    # 验证用户
    user_result = await db.execute(select(User).where(User.id == user_id))
    if not user_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"用户 ID {user_id} 不存在",
        )

    query = select(Item).where(Item.owner_id == user_id)
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar_one()

    query = query.offset(pagination.offset).limit(pagination.page_size)
    result = await db.execute(query)
    items = result.scalars().all()

    return {"total": total, "items": items}
