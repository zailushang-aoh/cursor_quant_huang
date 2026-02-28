"""
运维监控与日志模块
日志记录、异常告警、运行状态监控
"""

import logging
from datetime import datetime
from typing import Any, Optional

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


class OpsLogger:
    """
    运维日志
    可扩展：钉钉/企业微信推送
    """

    def __init__(self, name: str = "quant_system"):
        self.logger = logging.getLogger(name)

    def info(self, msg: str, **kwargs) -> None:
        self.logger.info(msg, extra=kwargs)

    def warning(self, msg: str, **kwargs) -> None:
        self.logger.warning(msg, extra=kwargs)

    def error(self, msg: str, exc_info: bool = False, **kwargs) -> None:
        self.logger.error(msg, exc_info=exc_info, extra=kwargs)

    def log_order(self, symbol: str, direction: str, volume: int, status: str) -> None:
        self.info(f"订单 {status}: {symbol} {direction} {volume}手")

    def log_risk_trigger(self, rule: str, detail: str) -> None:
        self.warning(f"风控触发 [{rule}]: {detail}")
