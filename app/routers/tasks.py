"""异步任务路由

展示 FastAPI 中后台异步任务的处理方式
"""

from typing import List

from typing import List

from fastapi import APIRouter, HTTPException, status, BackgroundTasks

from app.schemas import TaskCreate, TaskStatus, MessageResponse
from app.services.task_service import task_service

router = APIRouter(prefix="/tasks", tags=["异步任务"])


# ═══════════════════════════════════════════════════════════════
# 方式一: 使用 asyncio.create_task (推荐)
# ═══════════════════════════════════════════════════════════════

@router.post(
    "",
    response_model=TaskStatus,
    status_code=status.HTTP_202_ACCEPTED,
    summary="创建异步任务",
    description="创建后台异步任务并立即返回任务状态",
)
async def create_task(
    task_data: TaskCreate,
) -> TaskStatus:
    """创建异步任务

    任务创建后立即返回 202 Accepted，任务在后台执行。
    客户端可通过返回的 task_id 查询任务状态。
    """
    task = await task_service.create_task(
        task_type=task_data.task_type,
        payload=task_data.payload,
    )
    return task


# ═══════════════════════════════════════════════════════════════
# 方式二: 使用 FastAPI BackgroundTasks (简单后台任务)
# ═══════════════════════════════════════════════════════════════

@router.post(
    "/simple",
    response_model=MessageResponse,
    summary="创建简单后台任务",
    description="使用 FastAPI BackgroundTasks 执行简单后台操作",
)
async def create_simple_task(
    background_tasks: BackgroundTasks,
    task_data: TaskCreate,
) -> dict:
    """创建简单后台任务

    使用 FastAPI 内置的 BackgroundTasks，适合简单的后台操作。
    注意: BackgroundTasks 不能处理太长时间的任务。
    """
    background_tasks.add_task(
        _simple_background_task,
        task_data.task_type,
        task_data.payload,
    )
    return {
        "message": f"后台任务已提交，类型: {task_data.task_type}",
    }


async def _simple_background_task(task_type: str, payload: dict) -> None:
    """简单的后台任务函数"""
    import asyncio
    await asyncio.sleep(2)
    print(f"[BackgroundTask] 任务完成: type={task_type}, payload={payload}")


# ═══════════════════════════════════════════════════════════════
# 查询任务状态
# ═══════════════════════════════════════════════════════════════

@router.get(
    "/{task_id}",
    response_model=TaskStatus,
    summary="获取任务状态",
    description="根据任务 ID 查询执行状态和结果",
)
async def get_task_status(
    task_id: str,
) -> TaskStatus:
    """获取任务状态"""
    task = task_service.get_task(task_id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"任务 ID {task_id} 不存在",
        )

    return task


# ═══════════════════════════════════════════════════════════════
# 列出所有任务
# ═══════════════════════════════════════════════════════════════

@router.get(
    "",
    response_model=List[TaskStatus],
    summary="获取所有任务",
)
async def list_tasks() -> List[TaskStatus]:
    """获取所有任务列表"""
    return task_service.list_tasks()


# ═══════════════════════════════════════════════════════════════
# 批量创建任务示例
# ═══════════════════════════════════════════════════════════════

@router.post(
    "/batch",
    response_model=List[TaskStatus],
    status_code=status.HTTP_202_ACCEPTED,
    summary="批量创建任务",
)
async def create_batch_tasks(
    tasks: List[TaskCreate],
) -> List[TaskStatus]:
    """批量创建异步任务"""
    created_tasks = []
    for task_data in tasks:
        task = await task_service.create_task(
            task_type=task_data.task_type,
            payload=task_data.payload,
        )
        created_tasks.append(task)
    return created_tasks
