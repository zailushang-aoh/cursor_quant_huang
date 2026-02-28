"""
交易执行模块
下单、撤单、TargetPosTask 目标持仓调仓
"""

from typing import Dict, Optional

try:
    from tqsdk import TargetPosTask
    TQSDK_AVAILABLE = True
except ImportError:
    TargetPosTask = None
    TQSDK_AVAILABLE = False


class ExecutionAgent:
    """
    交易执行 Agent
    与 Risk Agent 配合，经风控校验后执行
    """

    def __init__(self, api, account=None):
        self.api = api
        self.account = account
        self._target_pos_tasks: Dict[str, object] = {}

    def get_target_pos_task(self, symbol: str):
        """获取或创建 TargetPosTask"""
        if symbol not in self._target_pos_tasks and TQSDK_AVAILABLE:
            self._target_pos_tasks[symbol] = TargetPosTask(
                self.api, symbol, account=self.account
            )
        return self._target_pos_tasks.get(symbol)

    def set_target_volume(self, symbol: str, volume: int) -> None:
        """设置目标持仓"""
        task = self.get_target_pos_task(symbol)
        if task:
            task.set_target_volume(volume)

    def insert_order(
        self,
        symbol: str,
        direction: str,
        offset: str,
        volume: int,
        limit_price: Optional[float] = None,
    ):
        """下单"""
        kwargs = {"symbol": symbol, "direction": direction, "offset": offset, "volume": volume}
        if self.account:
            kwargs["account"] = self.account
        if limit_price is not None:
            kwargs["limit_price"] = limit_price
        return self.api.insert_order(**kwargs)

    def cancel_order(self, order) -> None:
        """撤单"""
        self.api.cancel_order(order)
