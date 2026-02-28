"""
策略基类
与 Data Agent 协作使用连续主力 K 线
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseStrategy(ABC):
    """策略基类"""

    def __init__(self, api, symbol: str, **kwargs):
        self.api = api
        self.symbol = symbol
        self.params = kwargs

    @abstractmethod
    def on_bar(self, klines, account, positions) -> Optional[Dict[str, Any]]:
        """
        每根 K 线更新时调用
        返回目标持仓 {symbol: target_volume} 或 None 表示不调仓
        """
        pass

    def on_init(self, klines) -> None:
        """策略初始化，可计算预加载指标"""
        pass
