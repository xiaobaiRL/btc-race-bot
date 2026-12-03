"""Sniper mean-reversion bot for the make.fun BTC race (bars-replay/v1).

Long-only, one position at a time, symbol CBBTC. Stays in cash except after a
sharp short-horizon drop (at least 0.8% over the last 15 or 30 bars), buys it,
and exits fast: a trailing stop off the post-entry peak, a hard take-profit and
stop-loss around the average entry price, a time stop, and a rally-fade exit
(sell when the trailing 30-bar return reaches +0.5%: strength fades in this
market). Pure function of the bars seen: no clock, no randomness, no
environment reads. All price comparisons are done in integer price units.
Strategy: sniper mean reversion. Stays in cash and buys cbBTC only after a sharp drop of 0.8% or more over 15 or 30 minutes. Exits on a trailing stop, take-profit, stop-loss, rally fade or time stop. Deterministic: a pure function of the bars seen.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"

# Strategy parameters (fractions as integer ten-thousandths where compared).
ENTRY_DROP_15 = 9920   # buy when close <= close[-16] * 9920/10000  (-0.8%)
ENTRY_DROP_30 = 9920   # ... or close <= close[-31] * 9920/10000    (-0.8%)
TRAIL = 9960           # exit when close <= peak_close * 9960/10000 (-0.4%)
TAKE_PROFIT = 10090    # exit when close >= entry * 10090/10000     (+0.9%)
STOP_LOSS = 9950       # exit when close <= entry * 9950/10000      (-0.5%)
FADE = 10050           # exit when close >= close[-31] * 10050/10000 (+0.5%)
TIME_STOP = 90         # exit after this many bars held
SIZE_PCT = 90          # buy notional = SIZE_PCT% of cash
COOLDOWN = 5           # bars to wait after an exit decision before re-entry
MIN_CLOSES = 31        # bars of history required before any trading logic
MAX_SLIPPAGE_BPS = 400
MIN_NOTIONAL = 1_000_000  # 1 USDC in quote units


class Bot:
    def __init__(self):
        self.closes = []          # integer closes of CBBTC bars, oldest first
        self.peak_close = None    # max close since the entry-decision bar
        self.bars_held = 0        # batches since the position first appeared
        self.was_holding = False  # position present on the previous batch
        self.last_exit_seq = None # state.seq of the last exit decision

    def on_batch(self, state, batch):
        # Record this batch's CBBTC close, if the batch carries a bar for it.
        bar = None
        for b in batch["bars"]:
            if b["symbol"] == SYMBOL:
                bar = b
        if bar is not None:
            self.closes.append(int(bar["c"]))
        if state.warming_up:
            return []
        close = state.close(SYMBOL)
        if close is None or len(self.closes) < MIN_CLOSES:
            return []

        holding = state.positions.get(SYMBOL)

        if holding is not None:
            if not self.was_holding:
                # Position first appeared: the entry decision was last batch,
                # whose close already seeded peak_close.
                self.bars_held = 0
                if self.peak_close is None:
                    self.peak_close = close
            else:
                self.bars_held += 1
            if close > self.peak_close:
                self.peak_close = close
            self.was_holding = True

            sym = state.symbols[SYMBOL]
            capital = state.hello["capital"]
            entry_price = (
                holding.cost
                * 10 ** (sym["qty_scale"] + sym["price_scale"] - capital["quote_scale"])
                // holding.qty
            )
            exit_now = (
                close * 10000 <= self.peak_close * TRAIL
                or self.bars_held >= TIME_STOP
                or close * 10000 >= entry_price * TAKE_PROFIT
                or close * 10000 <= entry_price * STOP_LOSS
                or close * 10000 >= self.closes[-31] * FADE
            )
            if exit_now:
                self.last_exit_seq = state.seq
                self.peak_close = None
                self.was_holding = False
                return [{
                    "side": "sell",
                    "symbol": SYMBOL,
                    "qty": holding.qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                }]
            return []

        # Flat.
        self.was_holding = False
        self.peak_close = None
        if self.last_exit_seq is not None and state.seq - self.last_exit_seq < COOLDOWN:
            return []
        if (
            close * 10000 <= self.closes[-16] * ENTRY_DROP_15
            or close * 10000 <= self.closes[-31] * ENTRY_DROP_30
        ):
            notional = (state.cash * SIZE_PCT) // 100
            room = state.weight_room(SYMBOL)
            if notional > room:
                notional = room
            if notional < MIN_NOTIONAL:
                return []
            self.peak_close = close  # entry-decision bar's close seeds the peak
            return [{
                "side": "buy",
                "symbol": SYMBOL,
                "notional_quote_units": notional,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }]
        return []


_bot = Bot()

if __name__ == "__main__":
    makefun_bars.run(_bot.on_batch)
