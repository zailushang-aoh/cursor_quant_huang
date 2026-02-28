"""
主力合约识别与自动换月
按持仓量 (open_interest) 最大判定主力合约，换月时做前复权处理
"""

from typing import Dict, List, Optional, Tuple
import pandas as pd


# 国内期货品种与交易所映射 (常见品种)
SYMBOL_EXCHANGE_MAP = {
    "cu": "SHFE", "al": "SHFE", "zn": "SHFE", "pb": "SHFE", "ni": "SHFE",
    "sn": "SHFE", "au": "SHFE", "ag": "SHFE", "rb": "SHFE", "hc": "SHFE",
    "ss": "SHFE", "bu": "SHFE", "ru": "SHFE", "nr": "SHFE", "sp": "SHFE",
    "m": "DCE", "y": "DCE", "p": "DCE", "c": "DCE", "cs": "DCE", "a": "DCE",
    "b": "DCE", "jd": "DCE", "l": "DCE", "v": "DCE", "pp": "DCE", "j": "DCE",
    "jm": "DCE", "i": "DCE", "eg": "DCE", "eb": "DCE", "pg": "DCE", "lh": "DCE",
    "sr": "CZCE", "cf": "CZCE", "cy": "CZCE", "pm": "CZCE", "wh": "CZCE",
    "ri": "CZCE", "lr": "CZCE", "ap": "CZCE", "cj": "CZCE", "ta": "CZCE",
    "oi": "CZCE", "ma": "CZCE", "fg": "CZCE", "rm": "CZCE", "sf": "CZCE",
    "sm": "CZCE", "zc": "CZCE", "ur": "CZCE", "sa": "CZCE", "pf": "CZCE",
    "if": "CFFEX", "ic": "CFFEX", "ih": "CFFEX", "im": "CFFEX",
}


class MainContractManager:
    """
    主力合约管理器
    - 基于 open_interest 识别主力
    - 换月窗口期自动切换
    - 前复权处理
    """

    def __init__(self, api, symbol_root: str, exchange_id: str = None):
        """
        Args:
            api: TqApi 实例
            symbol_root: 品种代码，如 "cu", "m", "rb"
            exchange_id: 交易所，如 "SHFE", "DCE"，不传则从 SYMBOL_EXCHANGE_MAP 推断
        """
        self.api = api
        self.symbol_root = symbol_root.upper() if len(symbol_root) <= 2 else symbol_root
        self.exchange_id = exchange_id or SYMBOL_EXCHANGE_MAP.get(
            self.symbol_root.lower(), "SHFE"
        )
        self._current_main: Optional[str] = None
        self._quotes: Dict[str, object] = {}
        self._adjustment_ratio = 1.0  # 前复权比例

    def get_main_contract(self, symbol_list: List[str]) -> Optional[str]:
        """
        从合约列表中选出持仓量最大的主力合约
        """
        if not symbol_list:
            return None
        max_oi = -1
        main = None
        for sym in symbol_list:
            q = self._quotes.get(sym)
            if q is not None and hasattr(q, "open_interest"):
                oi = getattr(q, "open_interest", 0) or 0
                if oi > max_oi:
                    max_oi = oi
                    main = sym
        return main

    def subscribe_quotes(self, symbol_list: List[str]) -> None:
        """订阅合约行情以获取 open_interest"""
        for sym in symbol_list:
            if sym not in self._quotes:
                self._quotes[sym] = self.api.get_quote(sym)

    def update_main(self, symbol_list: List[str]) -> Optional[str]:
        """
        更新主力合约，若发生换月则返回新主力
        """
        self.subscribe_quotes(symbol_list)
        new_main = self.get_main_contract(symbol_list)
        if new_main and new_main != self._current_main:
            old_main = self._current_main
            self._current_main = new_main
            return new_main
        return None

    def get_current_main(self) -> Optional[str]:
        return self._current_main

    def adjust_klines(
        self, old_klines: pd.DataFrame, new_klines: pd.DataFrame,
        switch_price: float
    ) -> pd.DataFrame:
        """
        换月时对旧合约 K 线做前复权
        switch_price: 换月时的价差（新合约首价 - 旧合约末价）
        """
        if old_klines is None or old_klines.empty:
            return new_klines
        ratio = 1.0 + (switch_price / old_klines["close"].iloc[-1]) if old_klines["close"].iloc[-1] else 1.0
        adjusted = old_klines.copy()
        for col in ["open", "high", "low", "close"]:
            if col in adjusted.columns:
                adjusted[col] = adjusted[col] * ratio
        return pd.concat([adjusted, new_klines], ignore_index=True)


def get_underlying_symbol(full_symbol: str) -> str:
    """从 SHFE.cu2503 提取 cu"""
    parts = full_symbol.split(".")
    if len(parts) >= 2:
        s = parts[1]
        return "".join(c for c in s if c.isalpha())
    return full_symbol
