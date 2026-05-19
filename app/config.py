"""应用配置管理

使用 pydantic-settings 从环境变量加载配置
"""

from pydantic_settings import BaseSettings


class LogSettings(BaseSettings):
    """日志配置类"""

    # 日志级别: DEBUG, INFO, WARNING, ERROR, CRITICAL
    level: str = "INFO"

    # 日志格式
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    # 日期格式
    date_format: str = "%Y-%m-%d %H:%M:%S"

    # 是否输出到控制台
    console_enabled: bool = True

    # 是否输出到文件
    file_enabled: bool = False

    # 日志文件路径
    file_path: str = "logs/app.log"

    # 日志文件最大大小（MB）
    max_file_size: int = 10

    # 保留的日志文件数量
    backup_count: int = 5

    model_config = {"env_prefix": "LOG_"}


class Settings(BaseSettings):
    """应用配置类"""

    # 应用基础配置
    app_name: str = "FastAPI Test"
    app_version: str = "0.1.0"
    debug: bool = True

    # 数据库配置
    database_url: str = "sqlite+aiosqlite:///./test.db"

    # 服务器配置
    host: str = "0.0.0.0"
    port: int = 8000

    # 异步任务配置
    max_workers: int = 4
    task_timeout: int = 30

    # 日志配置
    log: LogSettings = LogSettings()


# 全局配置单例
settings = Settings()
