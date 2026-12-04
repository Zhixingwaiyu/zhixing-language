# app/utils/logger.py
import logging
import sys
from typing import Optional


def setup_logger(
    name: str = "app",
    level: int = logging.INFO,
    log_file: Optional[str] = None,
) -> logging.Logger:
    """
    创建并配置 logger

    Args:
        name: logger 名称
        level: 日志级别
        log_file: 可选的日志文件路径

    Returns:
        配置好的 Logger 实例
    """
    logger = logging.getLogger(name)

    # 防止重复添加 handler
    if logger.handlers:
        return logger

    logger.setLevel(level)

    # 日志格式
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 控制台输出
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    logger.propagate = False

    # 可选：文件输出
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# 创建全局 logger 实例
logger = setup_logger("annotate")


def get_logger(name: str) -> logging.Logger:
    """
    获取子 logger（用于不同模块）

    Args:
        name: 模块名，通常传 __name__

    Returns:
        子 Logger 实例

    用法：
        from app.utils.logger import get_logger
        logger = get_logger(__name__)
    """
    return logging.getLogger(f"annotate.{name}")
