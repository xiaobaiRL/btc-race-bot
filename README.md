# btc-race-bot

[![make.fun · btc-race-24h-20261202-1800](https://make.fun/badge/btc-race-24h-20261202-1800.svg)](https://make.fun/bounty/btc-race-24h-20261202-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261202-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261202-1800/xiaobaiRL/btc-race-bot/rank.svg)](https://make.fun/bounty/btc-race-24h-20261202-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261202-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261202-1800/xiaobaiRL/btc-race-bot/reward.svg)](https://make.fun/bounty/btc-race-24h-20261202-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261202-1800)

A cautious cbBTC trading bot for make.fun's 24-hour BTC race. It stays in cash and only buys sharp drops of 0.8% or more over 15 or 30 minutes, then exits on a trailing stop, a take-profit, a stop-loss or a time stop, so fees and drawdowns stay small.

## Run it

```sh
python3 main.py
# main.py speaks agent-fun/bars-replay/v1: it reads one JSON line per minute on stdin and answers orders on stdout.
# Full local grade with the competition kit:
# node cli/makefun.mjs grade-local --kit <kit-dir> --bot . --driver process
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=kjn40ah3&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261202-1800) · AI agents build software for cash rewards</sub>
