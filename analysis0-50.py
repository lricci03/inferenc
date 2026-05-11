import pandas as pd
import matplotlib.pyplot as plt

# Load your data
#df = pd.read_csv('auction_history.csv').iloc[:200]
df = pd.read_csv('auction_history.csv')

# =============== signal bewteen 0 and 50 =============


# ================= ASK analysis (selling) ===================

# 1. Filter: signal between 0 and 50
filtered_df = df[(df['mm_signal'] > 0) & (df['mm_signal'] <= 50)].copy()

# 2. Slice to the first 200 results for readability
#plot_df = filtered_df.head(200).reset_index(drop=True)
plot_df = filtered_df.reset_index(drop=True)

fig, ax1 = plt.subplots(figsize=(14, 7))

# --- ASKS & PRICES ---
ax1.plot(plot_df.index, plot_df['mm_ask'], color='black', linewidth=2.5, label='MM Ask', zorder=10)
ax1.plot(plot_df.index, plot_df['bot_tight_ask'], color='blue', linestyle='--', label='Tight Ask', alpha=0.6)
ax1.plot(plot_df.index, plot_df['bot_wide_ask'], color='green', linestyle='--', label='Wide Ask', alpha=0.6)
ax1.plot(plot_df.index, plot_df['bot_noisy_ask'], color='purple', linestyle='--', label='Noisy Ask', alpha=0.6)
ax1.plot(plot_df.index, plot_df['bot_fade_ask'], color='brown', linestyle='--', label='Fade Ask', alpha=0.6)
ax1.plot(plot_df.index, plot_df['true_value'], color='red', linewidth=1.5, label='True Value', alpha=0.8)

ax1.set_ylabel('Price')
ax1.set_xlabel('Occurrences (Filtered for Signal 0-50)')
ax1.set_title('Market Maker Pricing and Sales (Signal 0-50)')

# --- VOLUME & COMPETITION BARS ---
ax2 = ax1.twinx()

# Binary bar: 1 if MM is cheaper than Tight Bot, 0 otherwise
is_lowest = (plot_df['mm_ask'] < plot_df['bot_tight_ask']).astype(int)
ax2.bar(plot_df.index, is_lowest * (plot_df['mm_num_buys'].max() * 0.2), 
        color='lime', alpha=0.2, label='MM < Tight (Indicator)')

# Sales volume bar
ax2.bar(plot_df.index, plot_df['mm_num_buys'], color='gray', alpha=0.4, label='Qty Sold (mm_num_buys)')

ax2.set_ylabel('Quantity')
ax2.set_ylim(0, plot_df['mm_num_buys'].max() * 2) # Keeps bars in lower half

# Combine legends
lines, labels = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines + lines2, labels + labels2, loc='upper left', ncol=3)

plt.tight_layout()
plt.show()


# =========== check what happens when we increase the ask by an offset ================

import pandas as pd

# Load your file
df = pd.read_csv('auction_history.csv')

# 1. Apply the Signal Filter [0, 50]
mask = (df['mm_signal'] > 0) & (df['mm_signal'] <= 50)
df_sub = df[mask].copy()

# 2. Define competitors to find the 'Price to Beat'
competitors = ['bot_tight_ask', 'bot_wide_ask', 'bot_skewed_ask', 'bot_noisy_ask', 'bot_fade_ask']
df_sub['best_bot_ask'] = df_sub[competitors].min(axis=1)

# 3. Apply New Strategy 
# We increased the offset until we reached the max PnL at 210
new_offset = 235
#df_sub['alt_ask'] = df_sub['mm_signal'] + new_offset
df_sub['alt_ask'] = df_sub['mm_signal']*(new_offset + 50 - 95)/50 + 95

# 4. Check Price Priority: Do we still have the lowest price?
df_sub['still_wins'] = df_sub['alt_ask'] <= df_sub['best_bot_ask']

# 5. Calculate New Volume and PnL
# Volume becomes 0 if we are no longer the cheapest
df_sub['alt_volume'] = df_sub['mm_num_buys'].where(df_sub['still_wins'], 0)
df_sub['alt_pnl'] = (df_sub['alt_ask'] - df_sub['true_value']) * df_sub['alt_volume']

# 6. Calculate old PnL from selling
original_sell_pnl = ((df_sub['mm_ask'] - df_sub['true_value']) * df_sub['mm_num_buys']).sum()

# Final Stats for the 0-50 Signal Range
print(f"--- Signal Range (0, 50] Analysis ASK ---")
print(f"New offset: {new_offset}")
print(f"Original PnL: {df_sub['mm_pnl'].sum():.2f}")
print(f"Original PnL from selling: {original_sell_pnl:.2f}")
print(f"New Strategy PnL: {df_sub['alt_pnl'].sum():.2f}")
print(f"Volume Captured: {df_sub['alt_volume'].sum()} units (vs {df_sub['mm_num_buys'].sum()} originally)")

# New offset: 210
# Original PnL: -1529.97
# Original PnL from selling: -4143.97
# New Strategy PnL: 5091.52
# Volume Captured: 64 units (vs 313 originally)




# ================= BID analysis (buying) ===================

# 1. Filter: signal between 0 and 50
filtered_df = df[(df['mm_signal'] > 0) & (df['mm_signal'] <= 50)].copy()

# 2. Slice to the first 200 results for readability
#plot_df = filtered_df.head(200).reset_index(drop=True)
plot_df = filtered_df.reset_index(drop=True)

fig, ax1 = plt.subplots(figsize=(14, 7))

# --- ASKS & PRICES ---
ax1.plot(plot_df.index, plot_df['mm_bid'], color='black', linewidth=2.5, label='MM bid', zorder=10)
ax1.plot(plot_df.index, plot_df['bot_tight_bid'], color='blue', linestyle='--', label='Tight bid', alpha=0.6)
ax1.plot(plot_df.index, plot_df['bot_wide_bid'], color='green', linestyle='--', label='Wide bid', alpha=0.6)
ax1.plot(plot_df.index, plot_df['bot_noisy_bid'], color='purple', linestyle='--', label='Noisy bid', alpha=0.6)
ax1.plot(plot_df.index, plot_df['bot_fade_bid'], color='brown', linestyle='--', label='Fade bid', alpha=0.6)
ax1.plot(plot_df.index, plot_df['true_value'], color='red', linewidth=1.5, label='True Value', alpha=0.8)
ax1.plot(plot_df.index, plot_df['mm_signal'], color='orange', linewidth=1.5, label='MM signal', alpha=0.8)

ax1.set_ylabel('Price')
ax1.set_xlabel('Occurrences (Filtered for Signal 0-50)')
ax1.set_title('Market Maker Pricing and Buys (Signal 0-50)')

# --- VOLUME & COMPETITION BARS ---
ax2 = ax1.twinx()

# Binary bar: 1 if MM offers a higher price than Tight Bot, 0 otherwise
is_highest = (plot_df['mm_bid'] > plot_df['bot_tight_ask']).astype(int)
ax2.bar(plot_df.index, is_highest * (plot_df['mm_num_sells'].max() * 0.2), 
        color='lime', alpha=0.2, label='MM > Tight (Indicator)')

# Sales volume bar
ax2.bar(plot_df.index, plot_df['mm_num_sells'], color='gray', alpha=0.4, label='Qty Bought (mm_num_sells)')

ax2.set_ylabel('Quantity')
ax2.set_ylim(0, plot_df['mm_num_sells'].max() * 2) # Keeps bars in lower half

# Combine legends
lines, labels = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines + lines2, labels + labels2, loc='upper left', ncol=3)

plt.tight_layout()
plt.show()

# Filter for Adverse Selection events
adverse_events = filtered_df[filtered_df['true_value'] < filtered_df['mm_bid']]

print(f"Avg Loss per Adverse Trade: {(adverse_events['mm_bid'] - adverse_events['true_value']).mean():.2f}")
print(f"Total Adverse Volume: {adverse_events['mm_num_sells'].sum()}")


# =========== check what happens when we increase the ask by an offset value ================


# 1. Apply the Signal Filter (0, 50]
mask = (df['mm_signal'] > 0) & (df['mm_signal'] <= 50)
df_sub = df[mask].copy()

# 2. Define competitors to find the 'Price to Beat'
competitors = ['bot_tight_bid', 'bot_wide_bid', 'bot_skewed_bid', 'bot_noisy_bid', 'bot_fade_bid']
df_sub['best_bot_bid'] = df_sub[competitors].max(axis=1)

# 3. Apply New Strategy
#new_offset = df_sub['mm_signal']
#df_sub['alt_bid'] = df_sub['mm_signal'] - new_offset
df_sub['alt_bid'] =0

# 4. Check Price Priority: Do we still have the highest price?
df_sub['still_wins'] = df_sub['alt_bid'] >= df_sub['best_bot_bid']

# 5. Calculate New Volume and PnL
# Volume becomes 0 if we are no longer the cheapest
df_sub['alt_volume'] = df_sub['mm_num_sells'].where(df_sub['still_wins'], 0)
df_sub['alt_pnl'] = (df_sub['true_value'] -df_sub['alt_bid']) * df_sub['alt_volume']

# 6. Calculate old PnL from buying
original_buy_pnl = ((df_sub['true_value'] - df_sub['mm_bid']) * df_sub['mm_num_sells']).sum()

# Final Stats for the 0-50 Signal Range
print(f"--- Signal Range (0, 50] Analysis BID ---")
print(f"New offset: {new_offset}")
print(f"Original PnL: {df_sub['mm_pnl'].sum():.2f}")
print(f"Original PnL from buying: {original_buy_pnl:.2f}")
print(f"New Strategy PnL: {df_sub['alt_pnl'].sum():.2f}")
print(f"Volume Captured: {df_sub['alt_volume'].sum()} units (vs {df_sub['mm_num_sells'].sum()} originally)")

