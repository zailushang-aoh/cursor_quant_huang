"""
TqSDK 中国国内期货量化交易系统 - 主入口
6 Agent 架构：Data / Strategy / Risk / Execution / Portfolio / Ops
"""

import logging
import sys
import warnings
from datetime import date
from pathlib import Path

# 若 workspace 内有 Tqsdk 源码，优先使用
_root = Path(__file__).resolve().parent
for _p in [_root / "Tqsdk" / "tqsdk-python", _root / "tqsdk-python"]:
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p.parent))
        break

try:
    from tqsdk import TqApi, TqAuth, TqSim, TqBacktest, BacktestFinished
    from tqsdk.exceptions import TqRiskRuleError
except ImportError:
    print("请先安装 TqSDK: pip install tqsdk -U")
    sys.exit(1)

from src.quant_system.data_agent import MainContractManager
from src.quant_system.strategy_agent import DoubleMAStrategy
from src.quant_system.risk_agent import RiskManager
from src.quant_system.execution_agent import ExecutionAgent
from src.quant_system.portfolio_agent import PortfolioManager
from src.quant_system.ops_agent import OpsLogger


def run_backtest(
    symbol: str = "DCE.m2505",
    start_dt: date = None,
    end_dt: date = None,
    auth: tuple = None,
):
    """
    回测模式运行
    symbol: 合约代码，如 DCE.m2505, SHFE.rb2505
    """
    start_dt = start_dt or date(2024, 1, 1)
    end_dt = end_dt or date(2024, 6, 1)
    auth = auth or ("", "")

    api = TqApi(
        backtest=TqBacktest(start_dt=start_dt, end_dt=end_dt),
        auth=TqAuth(auth[0], auth[1]),
    )

    # 1. Data Agent: 获取 K 线
    klines = api.get_kline_serial(symbol, 60, data_length=100)

    # 2. Strategy Agent
    strategy = DoubleMAStrategy(api, symbol, short_period=5, long_period=20)

    # 3. Risk Agent (回测时跳过订单频率限制，避免 TargetPosTask 触发 TqRuleOrderRateLimit)
    risk = RiskManager(api, [symbol], open_counts_limit=20, open_volumes_limit=10, backtest=True)
    risk.add_rules()

    # 4. Execution Agent
    executor = ExecutionAgent(api)

    # 5. Portfolio Agent
    portfolio = PortfolioManager(api)

    # 6. Ops Agent
    logger = OpsLogger("backtest")

    logger.info(f"回测启动: {symbol} {start_dt} ~ {end_dt}")

    try:
        while True:
            api.wait_update()
            if api.is_changing(klines):
                if len(klines) < strategy.long_period + 1:
                    continue
                account = portfolio.get_account()
                pos = portfolio.get_position(symbol)
                target = strategy.on_bar(klines, account, pos)
                if target and symbol in target:
                    tv = target[symbol]
                    executor.set_target_volume(symbol, tv)
                    logger.info(f"目标持仓: {symbol} {tv}")
            if api.is_changing(portfolio.get_account()):
                acc = portfolio.get_account()
                logger.info(f"账户: 可用={acc.available:.2f} 权益={acc.balance:.2f}")
    except BacktestFinished:
        logger.info("回测正常结束")
    except TqRiskRuleError as e:
        logger.warning(f"风控触发，回测中止: {e}")
    except Exception as e:
        logger.error(f"回测异常: {e}", exc_info=True)
    finally:
        logging.getLogger("asyncio").setLevel(logging.CRITICAL)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=RuntimeWarning)
            try:
                api.close()
            except Exception:
                pass
        logger.info("回测结束")


def run_sim(
    symbol: str = "DCE.m2505",
    auth: tuple = None,
):
    """
    模拟交易模式
    需要有效的快期账户 auth=(username, password)
    """
    auth = auth or ("", "")
    if auth == ("", ""):
        print("模拟交易需要快期账户，请设置 auth=(用户名, 密码)")
        print("或使用 run_backtest() 进行回测")
        return

    api = TqApi(TqSim(init_balance=100000), auth=TqAuth(auth[0], auth[1]))

    klines = api.get_kline_serial(symbol, 60, data_length=100)
    strategy = DoubleMAStrategy(api, symbol, short_period=5, long_period=20)
    risk = RiskManager(api, [symbol])
    risk.add_rules()
    executor = ExecutionAgent(api)
    portfolio = PortfolioManager(api)
    logger = OpsLogger("sim")

    logger.info(f"模拟交易启动: {symbol}")

    try:
        while True:
            api.wait_update()
            if api.is_changing(klines):
                if len(klines) < strategy.long_period + 1:
                    continue
                account = portfolio.get_account()
                pos = portfolio.get_position(symbol)
                target = strategy.on_bar(klines, account, pos)
                if target and symbol in target:
                    executor.set_target_volume(symbol, target[symbol])
    except KeyboardInterrupt:
        logger.info("用户中断")
    finally:
        api.close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="TqSDK 量化交易系统")
    parser.add_argument("--mode", choices=["backtest", "sim"], default="backtest")
    parser.add_argument("--symbol", default="DCE.m2505")
    parser.add_argument("--user", default="", help="快期账户用户名")
    parser.add_argument("--password", default="", help="快期账户密码")
    parser.add_argument("--start", default="2024-01-01", help="回测开始日期")
    parser.add_argument("--end", default="2024-06-01", help="回测结束日期")
    args = parser.parse_args()

    auth = (args.user, args.password)

    if args.mode == "backtest":
        start_dt = date.fromisoformat(args.start)
        end_dt = date.fromisoformat(args.end)
        run_backtest(symbol=args.symbol, auth=auth, start_dt=start_dt, end_dt=end_dt)
    else:
        run_sim(symbol=args.symbol, auth=auth)
