"""日志工具模块

提供统一的日志配置和获取logger的方法
"""

import logging
from typing import Optional

from app.config import settings


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """获取或创建一个logger

    Args:
        name: logger名称，通常使用 __name__

    Returns:
        配置好的logger实例
    """
    if name is None:
        name = "app"

    logger = logging.getLogger(name)

    # 避免重复配置
    if logger.handlers:
        return logger

    # 设置日志级别
    level = getattr(logging, settings.log.level.upper(), logging.INFO)
    logger.setLevel(level)

    # 控制台handler
    if settings.log.console_enabled:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)

        formatter = logging.Formatter(
            fmt=settings.log.format,
            datefmt=settings.log.date_format,
        )
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # 文件handler
    if settings.log.file_enabled:
        from logging.handlers import RotatingFileHandler

        import os

        # 确保日志目录存在
        os.makedirs(os.path.dirname(settings.log.file_path), exist_ok=True)

        file_handler = RotatingFileHandler(
            settings.log.file_path,
            maxBytes=settings.log.max_file_size * 1024 * 1024,
            backupCount=settings.log.backup_count,
            encoding="utf-8",
        )
        file_handler.setLevel(level)

        formatter = logging.Formatter(
            fmt=settings.log.format,
            datefmt=settings.log.date_format,
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger