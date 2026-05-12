# ============================================================
# FULL BID + ASK OPTIMIZATION (GLOBAL + SEQUENTIAL)
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize

# ============================================================
# LOAD DATA
# ============================================================

df = pd.read_csv('auction_history.csv')

# ============================================================
# COMPETITION
# ============================================================

bid_competitors = [
    'bot_tight_bid','bot_wide_bid','bot_skewed_bid',
    'bot_noisy_bid','bot_fade_bid'
]

ask_competitors = [
    'bot_tight_ask','bot_wide_ask','bot_skewed_ask',
    'bot_noisy_ask','bot_fade_ask'
]

df['max_bot_bid'] = df[bid_competitors].max(axis=1)
df['min_bot_ask'] = df[ask_competitors].min(axis=1)

# ============================================================
# OBJECTIVE
# ============================================================

def objective(prices, df, is_buy, knots):

    interp_prices = np.interp(df['mm_signal'], knots, prices)

    if is_buy:
        wins = interp_prices >= df['max_bot_bid'].values
        pnl = (df['true_value'].values - interp_prices) * df['mm_num_sells'].values
    else:
        wins = interp_prices <= df['min_bot_ask'].values
        pnl = (interp_prices - df['true_value'].values) * df['mm_num_buys'].values

    return -np.sum(np.where(wins, pnl, 0))

# ============================================================
# KNOTS
# ============================================================

knot_locations = list(range(0, 1001, 50))
n = len(knot_locations)

# ============================================================
# INITIAL BIN SOLUTION (ASSUME ALREADY DEFINED)
# ============================================================

def solve_for_bins(df, is_buy=True):
    bins = list(range(0, 1001, 50))
    results = []

    if is_buy:
        competitors = bid_competitors
        qty_col = 'mm_num_sells'
        best_price_func = lambda x: x.max(axis=1)
    else:
        competitors = ask_competitors
        qty_col = 'mm_num_buys'
        best_price_func = lambda x: x.min(axis=1)

    for i in range(len(bins)):

        if i == 0:
            subset = df[df['mm_signal'] == 0]
            high = 0
        else:
            low, high = bins[i - 1], bins[i]
            subset = df[
                (df['mm_signal'] > low) &
                (df['mm_signal'] <= high)
            ].copy()

            if subset.empty:
                continue

        best_other = best_price_func(subset[competitors])

        best_o = 0
        max_pnl = -1e18

        for o in np.arange(-150, 251, 2):

            test_price = subset['mm_signal'] + o

            if is_buy:
                wins = test_price >= best_other
                pnl = ((subset['true_value'] - test_price)
                       * subset[qty_col]).where(wins, 0).sum()
            else:
                wins = test_price <= best_other
                pnl = ((test_price - subset['true_value'])
                       * subset[qty_col]).where(wins, 0).sum()

            if pnl > max_pnl:
                max_pnl = pnl
                best_o = o

        results.append({
            'signal_bin': high,
            'opt_offset': best_o,
            'pnl': max_pnl
        })

    return pd.DataFrame(results)

bid_optimization = solve_for_bins(df, is_buy=True)

ask_optimization = solve_for_bins(df, is_buy=False)
# ============================================================
# INITIAL CURVES
# ============================================================

initial_bid = (
    bid_optimization['signal_bin']
    + bid_optimization['opt_offset']
).values[:n]

initial_ask = (
    ask_optimization['signal_bin']
    + ask_optimization['opt_offset']
).values[:n]

# ============================================================
# ================= GLOBAL OPTIMIZATION ======================
# ============================================================

def optimize_global(prices, is_buy):

    def f(x):

        if np.any(x > 200) or np.any(x < -100):
            return 1e10

        return objective(x, df, is_buy, knot_locations)

    return minimize(
        f,
        x0=prices,
        method='Powell',
        options={'maxiter': 5000, 'disp': True}
    ).x

# BID GLOBAL
global_bid = optimize_global(initial_bid, True)

# ASK GLOBAL
global_ask = optimize_global(initial_ask, False)

# ============================================================
# ================= SEQUENTIAL OPTIMIZATION ==================
# ============================================================

def optimize_sequential(initial_prices, is_buy):

    seq = {}
    seq[0] = initial_prices[0]

    for i in range(1, n):

        left = knot_locations[i-1]
        right = knot_locations[i]

        left_price = seq[left]
        init_price = initial_prices[i]

        def local(x):

            p = x[0]

            if p > 200 or p < -100:
                return 1e10

            return objective(
                [left_price, p],
                df,
                is_buy,
                [left, right]
            )

        res = minimize(
            local,
            [init_price],
            method='Nelder-Mead',
            tol=1e-3
        )

        seq[right] = res.x[0]

    return np.array([seq[k] for k in knot_locations])

# BID SEQUENTIAL
seq_bid = optimize_sequential(initial_bid, True)

# ASK SEQUENTIAL
seq_ask = optimize_sequential(initial_ask, False)

# ============================================================
# PNL
# ============================================================

initial_pnl = (
    -objective(initial_bid, df, True, knot_locations)
    -objective(initial_ask, df, False, knot_locations)
)

global_pnl = (
    -objective(global_bid, df, True, knot_locations)
    -objective(global_ask, df, False, knot_locations)
)

seq_pnl = (
    -objective(seq_bid, df, True, knot_locations)
    -objective(seq_ask, df, False, knot_locations)
)

print("\n==================== PNL COMPARISON ====================")

print("Initial PnL: ", initial_pnl)
print("Global PnL:  ", global_pnl)
print("Sequential:  ", seq_pnl)

# ============================================================
# PLOT
# ============================================================

plt.figure(figsize=(14,7))

# BID
plt.plot(knot_locations, initial_bid, '--', label='BID initial')
plt.plot(knot_locations, global_bid, label='BID global')
plt.plot(knot_locations, seq_bid, label='BID sequential')

# ASK
plt.plot(knot_locations, initial_ask, '--', label='ASK initial')
plt.plot(knot_locations, global_ask, label='ASK global')
plt.plot(knot_locations, seq_ask, label='ASK sequential')

plt.title("Bid & Ask: Global vs Sequential Optimization")
plt.xlabel("Signal")
plt.ylabel("Price")
plt.grid(True)
plt.legend()
plt.show()

# ============================================================
# SAVE
# ============================================================

# INTEGER CONVERSION (FINAL OUTPUT ONLY)

bid_initial_int = np.round(initial_bid).astype(int)
bid_global_int = np.round(global_bid).astype(int)
bid_seq_int = np.round(seq_bid).astype(int)

ask_initial_int = np.round(initial_ask).astype(int)
ask_global_int = np.round(global_ask).astype(int)
ask_seq_int = np.round(seq_ask).astype(int)

pd.DataFrame({
    'signal': knot_locations,

    'bid_initial': initial_bid,
    'bid_global': global_bid,
    'bid_sequential': seq_bid,

    'ask_initial': initial_ask,
    'ask_global': global_ask,
    'ask_sequential': seq_ask

}).to_csv("full_bid_ask_comparison.csv", index=False)

print("\nSaved full_bid_ask_comparison.csv")

pd.DataFrame({
    'signal': knot_locations,

    'bid_initial': bid_initial_int,
    'bid_global': bid_global_int,
    'bid_sequential': bid_seq_int,

    'ask_initial': ask_initial_int,
    'ask_global': ask_global_int,
    'ask_sequential': ask_seq_int
}).to_csv("full_bid_ask_comparison_int.csv", index=False)

print("\nSaved full_bid_ask_comparison_int.csv")

print("| signal | bid | ask |")
print("| - | - | -|")
for i, signal in enumerate(knot_locations):
    print(f"{signal} | {bid_seq_int[i]} | {ask_seq_int[i]}")