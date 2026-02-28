"""
风险控制模块
集成 tqsdk.risk_rule：开仓次数、手数、订单频率限制
"""

from typing import List, Optional

try:
    from tqsdk import TqApi
    from tqsdk.risk_rule import (
        TqRuleOpenCountsLimit,
        TqRuleOpenVolumesLimit,
        TqRuleOrderRateLimit,
    )
    from tqsdk.exceptions import TqRiskRuleError
    TQSDK_AVAILABLE = True
except ImportError:
    TqApi = None
    TqRuleOpenCountsLimit = None
    TqRuleOpenVolumesLimit = None
    TqRuleOrderRateLimit = None
    TqRiskRuleError = Exception
    TQSDK_AVAILABLE = False


class RiskManager:
    """
    风控管理器
    在首次下单前通过 api.add_risk_rule() 添加规则
    """

    def __init__(
        self,
        api,
        symbols: List[str],
        open_counts_limit: int = 20,
        open_volumes_limit: int = 50,
        order_rate_limit: int = 5,
        account=None,
        backtest: bool = False,
    ):
        self.api = api
        self.symbols = symbols
        self.account = account
        self.backtest = backtest
        self._rules_added = False
        self._config = {
            "open_counts_limit": open_counts_limit,
            "open_volumes_limit": open_volumes_limit,
            "order_rate_limit": order_rate_limit,
        }

    def add_rules(self, exchange_ids: Optional[List[str]] = None) -> None:
        """添加风控规则，需在首次下单前调用。回测模式下不添加订单频率限制。"""
        if not TQSDK_AVAILABLE or self._rules_added:
            return
        sym = self.symbols[0] if self.symbols else "DCE.m2505"
        ex = exchange_ids or [sym.split(".")[0] if "." in sym else "DCE"]
        try:
            r1 = TqRuleOpenCountsLimit(
                self.api, self._config["open_counts_limit"], self.symbols or [sym], self.account
            )
            r2 = TqRuleOpenVolumesLimit(
                self.api, self._config["open_volumes_limit"], self.symbols or [sym], self.account
            )
            self.api.add_risk_rule(r1)
            self.api.add_risk_rule(r2)
            # 回测时跳过订单频率限制：回测在 1 秒内可产生大量 tick，TargetPosTask 会触发多次下单/撤单，易触发 TqRuleOrderRateLimit
            if not self.backtest:
                r3 = TqRuleOrderRateLimit(
                    self.api, self._config["order_rate_limit"], ex, self.account
                )
                self.api.add_risk_rule(r3)
            self._rules_added = True
        except Exception:
            pass  # 无 risk_rule 时忽略
