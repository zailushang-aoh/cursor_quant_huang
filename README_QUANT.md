# TqSDK 中国国内期货量化交易系统

基于 6 Agent 架构的可运行量化交易系统。

## 安装

```bash
pip install -r requirements.txt
```

若使用 workspace 内 Tqsdk 源码，无需安装 tqsdk，系统会自动从 `Tqsdk/tqsdk-python` 加载。

## 运行

在项目根目录执行（确保 `main.py` 与 `src/` 同目录）：

### 回测模式

需快期账户（免费用户每日可回测 3 次）：

```bash
python main.py --mode backtest --symbol DCE.m2505 --user 快期账户 --password 密码
```

或使用启动脚本（自动设置 PYTHONPATH）：
```bash
# Windows
run_backtest.bat --user 账号 --password 密码

# Linux/Mac
./run_backtest.sh --user 账号 --password 密码
```

### 模拟交易（需快期账户）

```bash
python main.py --mode sim --symbol DCE.m2505 --user 你的快期账户 --password 密码
```

## 项目结构

```
src/quant_system/
├── data_agent/       # 数据感知：主力合约、夜盘对齐
├── strategy_agent/   # 策略研发：双均线等
├── risk_agent/       # 风控：开仓限制、订单频率
├── execution_agent/  # 执行：下单、TargetPosTask
├── portfolio_agent/  # 组合：持仓、资金
└── ops_agent/        # 运维：日志、监控
```

## 扩展

- 修改 `main.py` 中的 `symbol`、`start_dt`、`end_dt` 进行不同回测
- 在 `strategy_agent` 中实现新策略并替换 `DoubleMAStrategy`
- 在 `data_agent` 中接入主力合约自动换月逻辑
