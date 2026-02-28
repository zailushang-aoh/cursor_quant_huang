@echo off
REM TqSDK 量化交易系统 - 回测启动脚本
REM 用法: run_backtest.bat [--user 账号] [--password 密码]
set PYTHONPATH=%~dp0
python "%~dp0main.py" --mode backtest %*
