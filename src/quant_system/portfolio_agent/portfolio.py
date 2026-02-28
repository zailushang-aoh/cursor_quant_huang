"""
投资组合管理模块
持仓汇总、资金管理、多品种权重分配
"""

from typing import Dict, List, Optional


class PortfolioManager:
    """
    组合管理器
    使用 api.get_account()、api.get_position() 获取账户与持仓
    """

    def __init__(self, api):
        self.api = api

    def get_account(self):
        """获取资金账户"""
        return self.api.get_account()

    def get_position(self, symbol: str):
        """获取指定合约持仓"""
        return self.api.get_position(symbol)

    def get_all_positions(self, symbols: List[str]) -> Dict[str, object]:
        """获取多合约持仓"""
        return {s: self.api.get_position(s) for s in symbols}

    def get_available(self) -> float:
        """可用资金"""
        acc = self.get_account()
        return getattr(acc, "available", 0.0) or 0.0

    def get_balance(self) -> float:
        """账户余额"""
        acc = self.get_account()
        return getattr(acc, "balance", 0.0) or 0.0
