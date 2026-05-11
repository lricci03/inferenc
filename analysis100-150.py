import pandas as pd
import matplotlib.pyplot as plt

# Load your data
#df = pd.read_csv('auction_history.csv').iloc[:200]
df = pd.read_csv('auction_history.csv')

# =============== signal bewteen 100 and 150 =============


# ================= ASK analysis (selling) ===================

# 1. Filter: signal between 100 and 150
filtered_df = df[(df['mm_signal'] > 100) & (df['mm_signal'] <= 150)].copy()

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
ax1.set_xlabel('Occurrences (Filtered for Signal 100-150)')
ax1.set_title('Market Maker Pricing and Sales (Signal 100-150)')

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


# =========== check how MM ask compares to other bots' asks and true value

# 1. Filter for 100 < signal <= 150
mask = (df['mm_signal'] > 100) & (df['mm_signal'] <= 150) 
df_sub = df[mask].copy()

# 2. Competitor check: Find the lowest ask from all bots
competitor_asks = ['bot_tight_ask', 'bot_wide_ask', 'bot_skewed_ask', 'bot_noisy_ask', 'bot_fade_ask']
df_sub['min_bot_ask'] = df_sub[competitor_asks].min(axis=1)

# 3. Define the conditions
total_instances = len(df_sub)
is_adverse = df_sub['mm_ask'] < df_sub['true_value']
is_not_cheapest = df_sub['mm_ask'] > df_sub['min_bot_ask']

# 4. Calculate counts
count_total = total_instances
count_adverse = is_adverse.sum()
count_adverse_not_leader = (is_adverse & is_not_cheapest).sum()

print(f"Total instances in signal range: {count_total}")
print(f"Instances where MM Ask < True Price: {count_adverse}")
print(f"Instances where MM was too cheap BUT not the cheapest: {count_adverse_not_leader}")





# =========== check what happens when we increase the ask by an offset ================

import pandas as pd

# Load your file
df = pd.read_csv('auction_history.csv')

# 1. Apply the Signal Filter [100, 150]
mask = (df['mm_signal'] > 100) & (df['mm_signal'] <= 150)
df_sub = df[mask].copy()

# 2. Define competitors to find the 'Price to Beat'
competitors = ['bot_tight_ask', 'bot_wide_ask', 'bot_skewed_ask', 'bot_noisy_ask', 'bot_fade_ask']
df_sub['best_bot_ask'] = df_sub[competitors].min(axis=1)

# 3. Apply New Strategy 
o = 100 # new offset 
m = (o - 60) / 50
c = 330 - 2 * o
df_sub['alt_ask'] = m * df_sub['mm_signal'] + c


# 4. Check Price Priority: Do we still have the lowest price?
df_sub['still_wins'] = df_sub['alt_ask'] <= df_sub['best_bot_ask']

# 5. Calculate New Volume and PnL
# Volume becomes 0 if we are no longer the cheapest
df_sub['alt_volume'] = df_sub['mm_num_buys'].where(df_sub['still_wins'], 0)
df_sub['alt_pnl'] = (df_sub['alt_ask'] - df_sub['true_value']) * df_sub['alt_volume']

# 6. Calculate old PnL from selling
original_sell_pnl = ((df_sub['mm_ask'] - df_sub['true_value']) * df_sub['mm_num_buys']).sum()

# Final Stats for the 100-150 Signal Range
print(f"--- Signal Range (100, 150] Analysis ---")
print(f"New offset: {o}")
print(f"Original PnL: {df_sub['mm_pnl'].sum():.2f}")
print(f"Original PnL from selling: {original_sell_pnl:.2f}")
print(f"New Strategy PnL: {df_sub['alt_pnl'].sum():.2f}")
print(f"Volume Captured: {df_sub['alt_volume'].sum()} units (vs {df_sub['mm_num_buys'].sum()} originally)")






# ================= BID analysis (buying) ===================

# Max bid of competitors
competitor_bids = ['bot_tight_bid', 'bot_wide_bid', 'bot_skewed_bid', 'bot_noisy_bid', 'bot_fade_bid']
df_sub['max_bot_bid'] = df_sub[competitor_bids].max(axis=1)

# 1. Filter: signal between 100 and 150
filtered_df = df_sub[(df_sub['mm_signal'] > 100) & (df_sub['mm_signal'] <= 150)].copy()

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
ax1.set_xlabel('Occurrences (Filtered for Signal 100-150)')
ax1.set_title('bids (Signal 100-150)')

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

# =========== check how MM bid compares to other bots' bids and true value =======


# 1. Filter for 100 < signal <= 150
mask = (df['mm_signal'] > 100) & (df['mm_signal'] <= 150)
df_sub = df[mask].copy()

# 2. Competitor check: Find the HIGHEST bid from all other bots
competitor_bids = ['bot_tight_bid', 'bot_wide_bid', 'bot_skewed_bid', 'bot_noisy_bid', 'bot_fade_bid']
df_sub['max_bot_bid'] = df_sub[competitor_bids].max(axis=1)

# 3. Define the conditions for Bids
total_instances = len(df_sub)
'''
# Adverse Selection: Paying more than the asset is actually worth
is_adverse_bid = df_sub['mm_bid'] > df_sub['true_value']

# Not the leader: Someone else had a higher (more aggressive) bid
is_not_highest_bid = df_sub['mm_bid'] < df_sub['max_bot_bid']

# 4. Calculate counts
count_total = total_instances
count_adverse_buy = is_adverse_bid.sum()
# "Bullets dodged": You were overpriced, but someone else was even more overpriced
count_adverse_not_leader = (is_adverse_bid & is_not_highest_bid).sum()
'''
print(f"Total instances in signal range: {total_instances}")
#print(f"Instances where MM Bid > True Price (Adverse Buy): {count_adverse_buy}")
#print(f"Instances where MM was too high BUT not the highest: {count_adverse_not_leader}")
print(f"The mean gap tight_bot - signal is: {(df['bot_tight_bid'] - df['mm_signal']).mean()}")
print(f"The variation in the gap tight_bot - signal is: {(df['bot_tight_bid'] - df['mm_signal']).std()}")

# Strategy: Bid at - offset wrt to signal 
offset = 100
df_sub['alt_bid'] = df_sub['mm_signal'] - offset

competitors = ['bot_tight_bid', 'bot_wide_bid', 'bot_skewed_bid', 'bot_noisy_bid', 'bot_fade_bid']
df_sub['best_bot_bid'] = df_sub[competitors].max(axis=1)

# Check if this beats the tight bot
df_sub['beats_tight'] = df_sub['alt_bid'] > df_sub['bot_tight_bid']

# Calculate PnL (True Value - What you paid)
df_sub['alt_pnl'] = (df_sub['true_value'] - df_sub['alt_bid']) * df_sub['mm_num_sells'].where(df_sub['beats_tight'], 0)

df_sub['still_wins'] = df_sub['alt_bid'] >= df_sub['best_bot_bid']

# 5. Calculate New Volume and PnL
# Volume becomes 0 if we are no longer the cheapest
df_sub['alt_volume'] = df_sub['mm_num_sells'].where(df_sub['still_wins'], 0)

print(f"Strategy: Bid at -{offset} wrt to signal ")
print(f"New Strategy Total PnL: {df_sub['alt_pnl'].sum():.2f}")
print(f"Total Volume Captured: {df_sub['alt_volume'].sum()}")





# =========== check what happens when we increase the ask by an offset value ================


# 1. Apply the Signal Filter (100, 150]
mask = (df['mm_signal'] > 100) & (df['mm_signal'] <= 150)
df_sub = df[mask].copy()

# 2. Define competitors to find the 'Price to Beat'
competitors = ['bot_tight_bid', 'bot_wide_bid', 'bot_skewed_bid', 'bot_noisy_bid', 'bot_fade_bid']
df_sub['best_bot_bid'] = df_sub[competitors].max(axis=1)

# 3. Apply New Strategy: interpolating beween bid(100)=0, bid(150)=150-new_offset:
new_offset = 140
df_sub['alt_bid'] = (df_sub['mm_signal']*(120-new_offset)/50) - 210 + 2*new_offset

# 4. Check Price Priority: Do we still have the highest price?
df_sub['still_wins'] = df_sub['alt_bid'] >= df_sub['best_bot_bid']

# 5. Calculate New Volume and PnL
# Volume becomes 0 if we are no longer the cheapest
df_sub['alt_volume'] = df_sub['mm_num_sells'].where(df_sub['still_wins'], 0)
df_sub['alt_pnl'] = (df_sub['true_value'] -df_sub['alt_bid']) * df_sub['alt_volume']

# 6. Calculate old PnL from buying
original_buy_pnl = ((df_sub['true_value'] - df_sub['mm_bid']) * df_sub['mm_num_sells']).sum()

# Final Stats for the 100-150 Signal Range
print(f"--- Signal Range (100, 150] Analysis ---")
print(f"Original PnL: {df_sub['mm_pnl'].sum():.2f}")
print(f"Original PnL from buying: {original_buy_pnl:.2f}")
print(f"New Strategy PnL with offset {new_offset}: {df_sub['alt_pnl'].sum():.2f}")
print(f"Volume Captured: {df_sub['alt_volume'].sum()} units (vs {df_sub['mm_num_sells'].sum()} originally)")


