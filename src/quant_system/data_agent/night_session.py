"""
夜盘时间对齐
国内期货夜盘 21:00-次日 02:30 (部分品种 23:00/01:00)，正确处理跨日时间戳
"""

from datetime import datetime, time, timedelta
from typing import Optional, Tuple

# 常见品种夜盘结束时间 (北京时间)
# 21:00-23:00: 部分有色金属、贵金属
# 21:00-01:00: 部分品种
# 21:00-02:30: 黑色、化工等
NIGHT_SESSION_END = {
    "23:00": ["au", "ag", "cu", "al", "zn", "pb", "ni", "sn"],
    "01:00": ["m", "y", "p", "c", "a", "b", "jd", "l", "v", "pp", "j", "jm", "i"],
    "02:30": ["rb", "hc", "bu", "ru", "nr", "sp", "eg", "eb", "pg", "ta", "ma", "fg", "rm", "sa", "pf"],
}


def get_night_end_time(symbol_root: str) -> time:
    """获取品种夜盘结束时间"""
    s = symbol_root.lower()
    for end, symbols in NIGHT_SESSION_END.items():
        if s in symbols:
            h, m = map(int, end.split(":"))
            return time(h, m)
    return time(2, 30)  # 默认 02:30


def to_trading_date(dt: datetime, symbol_root: str) -> datetime:
    """
    将时间戳转换为交易日期（考虑夜盘跨日）
    夜盘 21:00-次日 02:30 属于前一交易日
    """
    date_part = dt.date()
    t = dt.time()
    night_end = get_night_end_time(symbol_root)
    # 凌晨 00:00 - night_end 属于前一交易日
    if time(0, 0) <= t < night_end:
        date_part = date_part - timedelta(days=1)
    return datetime.combine(date_part, time(0, 0))


def is_night_session(dt: datetime, symbol_root: str) -> bool:
    """判断是否在夜盘时段"""
    t = dt.time()
    night_end = get_night_end_time(symbol_root)
    # 21:00 - 24:00
    if time(21, 0) <= t:
        return True
    # 00:00 - night_end
    if t < night_end:
        return True
    return False
