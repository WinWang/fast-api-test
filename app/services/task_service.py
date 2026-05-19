"""异步任务服务

使用 asyncio 实现后台异步任务执行
支持任务状态查询和结果获取
"""

import asyncio
import uuid
from datetime import datetime
from typing import Dict, List, Optional

from app.schemas import TaskStatus


class TaskService:
    """异步任务服务类"""

    def __init__(self):
        # 内存中存储任务状态 (生产环境应使用 Redis)
        self._tasks: Dict[str, TaskStatus] = {}

    async def create_task(self, task_type: str, payload: dict) -> TaskStatus:
        """创建新任务"""
        task_id = str(uuid.uuid4())
        task = TaskStatus(
            task_id=task_id,
            status="pending",
            result=None,
            created_at=datetime.now(),
            completed_at=None,
        )
        self._tasks[task_id] = task

        # 启动后台任务
        asyncio.create_task(self._execute_task(task_id, task_type, payload))

        return task

    async def _execute_task(self, task_id: str, task_type: str, payload: dict) -> None:
        """执行异步任务"""
        task = self._tasks.get(task_id)
        if not task:
            return

        task.status = "running"

        try:
            # 模拟不同类型任务的处理
            if task_type == "report":
                result = await self._generate_report(payload)
            elif task_type == "email":
                result = await self._send_email(payload)
            elif task_type == "cleanup":
                result = await self._cleanup_data(payload)
            else:
                result = await self._default_task(task_type, payload)

            task.status = "completed"
            task.result = result

        except Exception as e:
            task.status = "failed"
            task.result = {"error": str(e)}

        task.completed_at = datetime.now()

    async def _generate_report(self, payload: dict) -> dict:
        """生成报告任务"""
        # 模拟耗时操作
        await asyncio.sleep(3)
        return {
            "report_type": payload.get("report_type", "default"),
            "records_processed": payload.get("count", 100),
            "generated_at": datetime.now().isoformat(),
        }

    async def _send_email(self, payload: dict) -> dict:
        """发送邮件任务"""
        # 模拟耗时操作
        await asyncio.sleep(2)
        return {
            "to": payload.get("to", "user@example.com"),
            "subject": payload.get("subject", "Test"),
            "sent_at": datetime.now().isoformat(),
        }

    async def _cleanup_data(self, payload: dict) -> dict:
        """清理数据任务"""
        # 模拟耗时操作
        await asyncio.sleep(1)
        return {
            "cleaned_tables": payload.get("tables", ["logs", "temp"]),
            "rows_deleted": payload.get("rows", 1000),
            "cleaned_at": datetime.now().isoformat(),
        }

    async def _default_task(self, task_type: str, payload: dict) -> dict:
        """默认任务处理"""
        await asyncio.sleep(1)
        return {
            "task_type": task_type,
            "payload": payload,
            "completed_at": datetime.now().isoformat(),
        }

    def get_task(self, task_id: str) -> Optional[TaskStatus]:
        """获取任务状态"""
        return self._tasks.get(task_id)

    def list_tasks(self) -> List[TaskStatus]:
        """列出所有任务"""
        return list(self._tasks.values())


# 全局任务服务单例
task_service = TaskService()


async def get_task_service() -> TaskService:
    """获取任务服务的依赖函数"""
    return task_service
