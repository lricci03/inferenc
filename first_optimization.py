import pandas as pd
import numpy as np
from scipy.optimize import minimize, differential_evolution

# Load your data
df = pd.read_csv('auction_history.csv')

def solve_for_bins(df, is_buy=True):
    # 1. Setup Signal Bins
    bins = list(range(0, 1001, 50))
    results = []
    
    # 2. Identify Competitors & Target Columns
    if is_buy:
        competitors = ['bot_tight_bid', 'bot_wide_bid', 'bot_skewed_bid', 'bot_noisy_bid', 'bot_fade_bid']
        qty_col = 'mm_num_sells' # Vol MM buys
        best_price_func = lambda x: x.max(axis=1) # Highest bid wins
    else:
        competitors = ['bot_tight_ask', 'bot_wide_ask', 'bot_skewed_ask', 'bot_noisy_ask', 'bot_fade_ask']
        qty_col = 'mm_num_buys' # Vol MM sells
        best_price_func = lambda x: x.min(axis=1) # Lowest ask wins

    # 3. Loop through Bins
    for i in range(len(bins)):
        if i ==0:
            subset = df[df['mm_signal']==0]
            high = 0
        else: 
            low, high = bins[i-1], bins[i]
            subset = df[(df['mm_signal'] > low) & (df['mm_signal'] <= high)].copy()
            if subset.empty: continue
            
        best_other = best_price_func(subset[competitors])
        
        # 4. Brute Force Offsets (e.g., -150 to +50 in steps of 2)
        best_o, max_pnl = 0, 0
        for o in np.arange(-150, 251, 2):
            test_price = subset['mm_signal'] + o
            
            if is_buy:
                wins = test_price >= best_other
                pnl = ((subset['true_value'] - test_price) * subset[qty_col]).where(wins, 0).sum()
            else:
                wins = test_price <= best_other
                pnl = ((test_price - subset['true_value']) * subset[qty_col]).where(wins, 0).sum()
            
            if pnl > max_pnl:
                max_pnl, best_o = pnl, o
        
        results.append({'signal_bin': high, 'opt_offset': best_o, 'pnl': max_pnl})
    
    return pd.DataFrame(results)

# Run it
buy_optimization = solve_for_bins(df, is_buy=True)
ask_optimization = solve_for_bins(df, is_buy=False)

print("bid", buy_optimization)
print("ask", ask_optimization)

# ============ RESULTS ==========
'''
bid     signal_bin  opt_offset      pnl
0            0         -38   416.12
1           50         -76  1033.24
2          100        -104   766.44
3          150        -110  2161.55
4          200        -124  1060.66
5          250        -100  2334.86
6          300        -102  1616.18
7          350        -112  1129.98
8          400        -128   461.73
9          450        -112  2588.05
10         500        -150  1484.42
11         550        -102  1591.23
12         600         -94  1137.32
13         650        -102   564.31
14         700         -98  1125.97
15         750        -150   720.32
16         800        -130   673.96
17         850        -118  1944.31
18         900        -128  1461.01
19         950        -126  1785.98
20        1000        -108  1637.34
21        1050        -146   875.28
22        1100        -150   355.32
ask     signal_bin  opt_offset      pnl
0            0         212  5219.52
1           50         118  1577.70
2          100         104  2990.86
3          150         150  2420.05
4          200         128  1541.49
5          250         104  2047.09
6          300         194  1104.09
7          350         152   838.88
8          400         124  2795.78
9          450         116  1736.34
10         500         162  1540.89
11         550         106  2140.26
12         600          82   871.91
13         650         116  2185.97
14         700         104  1935.66
15         750         174  2580.32
16         800         112  2767.05
17         850         120  1446.94
18         900          78  3701.40
19         950          96   386.70
20        1000           0     0.00
21        1050           0     0.00
22        1100           0     0.00
'''


# ============== ANALYSIS WITH LINEAR INTERPOLATION ==============


import pandas as pd
import numpy as np
from scipy.optimize import minimize

# Convert Offsets to absolute Prices for the starting guess
initial_bid_prices = buy_optimization['signal_bin'] + buy_optimization['opt_offset']
initial_ask_prices = ask_optimization['signal_bin'] + ask_optimization['opt_offset']

knot_locations = buy_optimization['signal_bin'].values


# --- Pre-calculate competition for the objective function ---
bid_competitors = ['bot_tight_bid', 'bot_wide_bid', 'bot_skewed_bid', 'bot_noisy_bid', 'bot_fade_bid']
ask_competitors = ['bot_tight_ask', 'bot_wide_ask', 'bot_skewed_ask', 'bot_noisy_ask', 'bot_fade_ask']

df['max_bot_bid'] = df[bid_competitors].max(axis=1)
df['min_bot_ask'] = df[ask_competitors].min(axis=1)

# 1. Define the interpolation logic using the bins from your previous results
# We extract the 'knots' directly from the signal_bin column
def get_interpolated_price(signal, knot_values, knot_locations):
    return np.interp(signal, knot_locations, knot_values)

# 2. Define the objective function (Total PnL)
def objective(knot_prices, df, is_buy, knot_locations):
    # np.interp(x, xp, fp)
    # x: current signals
    # xp: the knot signals (0, 50, 100...)
    # fp: the absolute prices at those knots (what we are optimizing)
    prices = np.interp(df['mm_signal'].values, knot_locations, knot_prices)
    
    if is_buy:
        # PnL = True Value - Price Paid
        wins = prices >= df['max_bot_bid'].values
        pnl = (df['true_value'].values - prices) * df['mm_num_sells'].values
    else:
        # PnL = Price Sold - True Value
        wins = prices <= df['min_bot_ask'].values
        pnl = (prices - df['true_value'].values) * df['mm_num_buys'].values
        
    return -np.sum(np.where(wins, pnl, 0))


# --- RUN GLOBAL OPTIMIZATION ---

# ====== FOR BIDS ===========

is_buy = True # Set to False for Asks
knot_locations = [0, 50]
initial_prices = [0, 12] # Ask at 0 and Ask at 50 - based on the above results


def f_to_interp(knot_prices):
    # Important: Force the prices to stay within a realistic range
    # e.g., don't let the bid at 50 go above 50 or below 0
    if knot_prices[0] < -100 or knot_prices[1] > 200:
        return 1e10 # Return a 'bad score' if it wiggles too far
    
    return objective(knot_prices, df, is_buy, knot_locations)

# 'Nelder-Mead' is the best for jagged, non-smooth market data
bid_result = minimize(f_to_interp, initial_prices, method='Nelder-Mead', tol=1e-3)
bid_result_rounded = np.round(bid_result.x)

print("Optimized Knot Prices:", bid_result_rounded)
#print("Maximized PnL:", -bid_result.fun)

# Optimized Knot Prices: [0. 0.]

# Finding optimal price for signal = 100
is_buy = True # Set to False for Asks
knot_locations = [50, 100]
initial_price = 100-76
def f_to_interp_100(knot_price):
    price = knot_price[0] 
    
    # Also fixed the logic: price cannot be > 200 AND < -100 simultaneously.
    # Use 'or' to catch values outside the range.
    if price > 200 or price < -100:
        return 1e10 
    bid_50=0
    return objective([bid_50, price], df, is_buy, knot_locations)


# 'Nelder-Mead' is the best for jagged, non-smooth market data
bid_result = minimize(f_to_interp_100, initial_price, method='Nelder-Mead', tol=1e-3)
bid_result_rounded = np.round(bid_result.x)

print("Optimized Knot Price at 100:", bid_result_rounded)

#Optimized Knot Price at 100: [25.]

is_buy = True # Set to False for Asks
knot_locations = [100, 150]
initial_price = 150-104
def f_to_interp_150(knot_price):
    # Extract the scalar from the array Scipy sends
    price = knot_price[0] 
    
    # Also fixed the logic: price cannot be > 200 AND < -100 simultaneously.
    # Use 'or' to catch values outside the range.
    if price > 200 or price < -100:
        return 1e10 
    bid_100 = 25
    return objective([bid_100, price], df, is_buy, knot_locations)
# 'Nelder-Mead' is the best for jagged, non-smooth market data
bid_result = minimize(f_to_interp_150, initial_price, method='Nelder-Mead', tol=1e-3)
bid_result_rounded = np.round(bid_result.x)

print("Optimized Knot Price at 150:", bid_result_rounded)

# Optimized Knot Price at 150: [52.]

is_buy = True # Set to False for Asks
knot_locations = [150, 200]
initial_price = 200-110
def f_to_interp_200(knot_price):
    # Extract the scalar from the array Scipy sends
    price = knot_price[0] 
    
    # Also fixed the logic: price cannot be > 200 AND < -100 simultaneously.
    # Use 'or' to catch values outside the range.
    if price > 200 or price < -100:
        return 1e10 
    bid_200 = 52
    return objective([bid_200, price], df, is_buy, knot_locations)
# 'Nelder-Mead' is the best for jagged, non-smooth market data
bid_result = minimize(f_to_interp_200, initial_price, method='Nelder-Mead', tol=1e-3)
bid_result_rounded = np.round(bid_result.x)

print("Optimized Knot Price at 200:", bid_result_rounded)
# Optimized Knot Price at 200: [75.]

s_buy = True # Set to False for Asks
knot_locations = [200, 250]
initial_price = 250-124
def f_to_interp_250(knot_price):
    # Extract the scalar from the array Scipy sends
    price = knot_price[0] 
    
    # Also fixed the logic: price cannot be > 200 AND < -100 simultaneously.
    # Use 'or' to catch values outside the range.
    if price > 200 or price < -100:
        return 1e10 
    bid_250 = 75
    return objective([bid_250, price], df, is_buy, knot_locations)
# 'Nelder-Mead' is the best for jagged, non-smooth market data
bid_result = minimize(f_to_interp_250, initial_price, method='Nelder-Mead', tol=1e-3)
bid_result_rounded = np.round(bid_result.x)

print("Optimized Knot Price at 250:", bid_result_rounded)
# Optimized Knot Price at 250: [122.]



# ================ LOOP using CHATGPT ==========
# Here we iteratively optimize all points 100, 150, 200, ...

is_buy = True   # Set False for asks

# This contains the full best-price curve:
# starts at signal_bin = 0
initial_bid_prices = (
    buy_optimization['signal_bin'] +
    buy_optimization['opt_offset']
).values

optimized_prices = {}

# Go through:
# 50-100, 100-150, ..., 950-1000
for left_knot in range(50, 1000, 50):

    right_knot = left_knot + 50
    knot_locations = [left_knot, right_knot]

    # Initial guess from your existing curve
    initial_price = initial_bid_prices[right_knot // 50]

    # Previous optimized knot value
    if left_knot == 50:
        left_price = 0
    else:
        left_price = optimized_prices[left_knot]

    def objective_wrapper(knot_price):
        price = knot_price[0]

        # Penalty for invalid prices
        if price > 200 or price < -100:
            return 1e10

        return objective(
            [left_price, price],
            df,
            is_buy,
            knot_locations
        )

    result = minimize(
        objective_wrapper,
        [initial_price],
        method='Nelder-Mead',
        tol=1e-3
    )

    best_price = np.round(result.x[0])

    optimized_prices[right_knot] = best_price

    print(f"Optimized Knot Price at {right_knot}: {best_price}")


    # ============== Here we optimize all points 100, 150, ... at the same time

    from scipy.optimize import minimize
import numpy as np

is_buy = True

# Knot locations:
# 50,100,150,...,1000
knot_locations = list(range(50, 1001, 50))

# Initial guesses from your existing curve
# index 0 = signal 0
initial_bid_prices = (
    buy_optimization['signal_bin'] +
    buy_optimization['opt_offset']
).values

# We optimize:
# p100,p150,...,p1000
# (NOT p50 because p50 is fixed at 0 here)
initial_guess = [
    initial_bid_prices[k // 50]
    for k in knot_locations[1:]
]

def full_spline_objective(prices):

    # prices contains:
    # [p100, p150, p200, ..., p1000]

    # Add fixed starting point
    full_prices = [0] + list(prices)

    # Hard bounds penalty
    if np.any(np.array(full_prices) > 200):
        return 1e10

    if np.any(np.array(full_prices) < -100):
        return 1e10

    return objective(
        full_prices,
        df,
        is_buy,
        knot_locations
    )

result = minimize(
    full_spline_objective,
    x0=initial_guess,
    method='Nelder-Mead',
    tol=1e-3
)

optimized_prices = np.round(result.x)

# Add back the fixed p50 = 0
full_curve = [0] + list(optimized_prices)

for k, p in zip(knot_locations, full_curve):
    print(f"Signal {k}: {p}")