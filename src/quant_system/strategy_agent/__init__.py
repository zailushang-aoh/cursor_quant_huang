"""策略研发与回测 Agent 模块"""

from .base_strategy import BaseStrategy
from .double_ma import DoubleMAStrategy

__all__ = ["BaseStrategy", "DoubleMAStrategy"]
