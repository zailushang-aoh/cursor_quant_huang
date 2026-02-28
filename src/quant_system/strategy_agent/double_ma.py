"""
双均线策略示例
使用 tqsdk.ta 或简单均线计算
"""

from typing import Any, Dict, Optional

from .base_strategy import BaseStrategy

try:
    from tqsdk import ta
except ImportError:
    ta = None


class DoubleMAStrategy(BaseStrategy):
    """
    双均线策略：短均线上穿长均线做多，下穿做空
    """

    def __init__(self, api, symbol: str, short_period: int = 5, long_period: int = 20, **kwargs):
        super().__init__(api, symbol, short_period=short_period, long_period=long_period, **kwargs)
        self.short_period = short_period
        self.long_period = long_period
        self._target_volume = 0

    def on_bar(self, klines, account, positions) -> Optional[Dict[str, Any]]:
        if klines is None or len(klines) < self.long_period + 1:
            return None
        close = klines["close"]
        if hasattr(close, "iloc"):
            close = close.values
        short_ma = sum(close[-self.short_period:]) / self.short_period
        long_ma = sum(close[-self.long_period:]) / self.long_period
        prev_short = sum(close[-self.short_period - 1:-1]) / self.short_period
        prev_long = sum(close[-self.long_period - 1:-1]) / self.long_period
        # 金叉做多
        if prev_short <= prev_long and short_ma > long_ma:
            self._target_volume = 1
        # 死叉做空
        elif prev_short >= prev_long and short_ma < long_ma:
            self._target_volume = -1
        return {self.symbol: self._target_volume}
