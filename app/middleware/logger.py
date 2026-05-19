"""日志中间件

记录所有HTTP请求的详细信息：
- 请求方法和路径
- 状态码
- 请求耗时
- 客户端IP
- 用户代理
"""

import logging
import time
from typing import Callable, Optional

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class LogMiddleware(BaseHTTPMiddleware):
    """HTTP请求日志中间件

    记录所有HTTP请求的关键信息，包括：
    - 请求方法（GET/POST等）
    - 请求路径
    - 状态码
    - 处理时间
    - 客户端IP
    """

    def __init__(self, app, logger: Optional[logging.Logger] = None):
        """初始化日志中间件

        Args:
            app: FastAPI应用实例
            logger: 可选的自定义logger，如未提供则创建默认logger
        """
        super().__init__(app)
        self.logger = logger or self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        """设置默认日志记录器"""

        logger = logging.getLogger("http")
        logger.setLevel(logging.INFO)

        # 避免重复添加handler
        if not logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter(
                fmt="%(asctime)s - %(levelname)s - %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            ))
            logger.addHandler(handler)

        return logger

    async def dispatch(
        self, request: Request, call_next: Callable
    ) -> Response:
        """处理请求并记录日志"""

        start_time = time.time()

        try:
            # 调用下一个中间件或路由处理函数
            response = await call_next(request)

            # 计算请求耗时
            process_time = time.time() - start_time

            # 获取客户端IP
            client_host = request.client.host if request.client else "unknown"

            # 记录请求日志
            self.logger.info(
                f"{request.method:<6} | {request.url.path} | "
                f"Status: {response.status_code} | "
                f"Time: {process_time:.4f}s | IP: {client_host}"
            )

        except Exception as e:
            # 处理异常情况
            process_time = time.time() - start_time
            self.logger.error(
                f"请求处理失败: {request.method} {request.url.path} | "
                f"Error: {str(e)} | Time: {process_time:.4f}s"
            )
            raise

        return response