#!/bin/bash
# TqSDK 量化交易系统 - 回测启动脚本
# 用法: ./run_backtest.sh [--user 账号] [--password 密码]
cd "$(dirname "$0")"
export PYTHONPATH="$PWD"
python main.py --mode backtest "$@"
