"""Pydantic 数据验证模型 (Schema)

用于请求体验证和响应序列化
"""

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, EmailStr


# ═══════════════════════════════════════════════════════════════
# User Schemas
# ═══════════════════════════════════════════════════════════════

class UserBase(BaseModel):
    """用户基础 Schema"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱地址")
    full_name: Optional[str] = Field(None, max_length=100, description="全名")


class UserCreate(UserBase):
    """创建用户请求 Schema"""
    password: str = Field(..., min_length=6, max_length=50, description="密码")


class UserUpdate(BaseModel):
    """更新用户请求 Schema (所有字段可选)"""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = Field(None)
    full_name: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = Field(None)


class UserResponse(UserBase):
    """用户响应 Schema"""
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="用户 ID")
    is_active: bool = Field(..., description="是否激活")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")


class UserListResponse(BaseModel):
    """用户列表响应 Schema"""
    total: int = Field(..., description="总数")
    items: List[UserResponse] = Field(..., description="用户列表")


# ═══════════════════════════════════════════════════════════════
# Item Schemas
# ═══════════════════════════════════════════════════════════════

class ItemBase(BaseModel):
    """物品基础 Schema"""
    name: str = Field(..., min_length=1, max_length=100, description="物品名称")
    description: Optional[str] = Field(None, description="物品描述")
    price: float = Field(0.0, ge=0, description="价格")
    is_available: bool = Field(True, description="是否可用")


class ItemCreate(ItemBase):
    """创建物品请求 Schema"""
    owner_id: int = Field(..., ge=1, description="所属用户 ID")


class ItemUpdate(BaseModel):
    """更新物品请求 Schema (所有字段可选)"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None)
    price: Optional[float] = Field(None, ge=0)
    is_available: Optional[bool] = Field(None)


class ItemResponse(ItemBase):
    """物品响应 Schema"""
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="物品 ID")
    owner_id: int = Field(..., description="所属用户 ID")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")


class ItemListResponse(BaseModel):
    """物品列表响应 Schema"""
    total: int = Field(..., description="总数")
    items: List[ItemResponse] = Field(..., description="物品列表")


# ═══════════════════════════════════════════════════════════════
# Task Schemas (异步任务)
# ═══════════════════════════════════════════════════════════════

class TaskCreate(BaseModel):
    """创建异步任务请求"""
    task_type: str = Field(..., description="任务类型: report / email / cleanup")
    payload: Dict = Field(default_factory=dict, description="任务参数")


class TaskStatus(BaseModel):
    """任务状态响应"""
    task_id: str = Field(..., description="任务 ID")
    status: str = Field(..., description="状态: pending / running / completed / failed")
    result: Optional[Dict] = Field(None, description="执行结果")
    created_at: datetime = Field(..., description="创建时间")
    completed_at: Optional[datetime] = Field(None, description="完成时间")


# ═══════════════════════════════════════════════════════════════
# Common Response
# ═══════════════════════════════════════════════════════════════

class MessageResponse(BaseModel):
    """通用消息响应"""
    message: str = Field(..., description="消息内容")
