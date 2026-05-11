import pandas as pd
import matplotlib.pyplot as plt

# Load your data
#df = pd.read_csv('auction_history.csv').iloc[:200]
df = pd.read_csv('auction_history.csv')

'''
# Create the plot
plt.figure(figsize=(12, 6))

# Plot the primary price lines
#plt.plot(df['period'], df['true_value'], label='True Value', color='black', linewidth=2)
plt.plot(df['period'], df['mm_signal'], label='MM Signal', color='blue', linestyle='--')
plt.plot(df['period'], df['mm_bid'], label='MM Bid', color='green')
plt.plot(df['period'], df['mm_ask'], label='MM Ask', color='red')

# Formatting the graph
plt.title('Market Maker Pricing Dynamics')
plt.xlabel('Period')
plt.ylabel('Price')
plt.legend()
plt.grid(True, alpha=0.3)

# Display the plot
plt.show()

# Plot the spread of the Market Maker 

plt.figure(figsize=(12, 6))
plt.plot(df['period'], df['mm_ask'] - df['mm_bid'], label='MM Spread', color='orange')
plt.title('Market Maker Spread')
plt.xlabel('Period')
plt.ylabel('Spread Width')

plt.show()


import pandas as pd
import matplotlib.pyplot as plt

# Assuming df['mm_signal'] is your 's'
sigma = 50

plt.figure(figsize=(12, 6))

# Plot the signal
plt.plot(df['period'], df['mm_signal'], label='Signal (s)', color='blue')

# Calculate boundaries (95% confidence)
upper_v = df['mm_signal'] + (2 * sigma)
lower_v = df['mm_signal'] - (2 * sigma)

# Plot the boundaries
plt.plot(df['period'], upper_v, color='blue', alpha=0.2, linestyle='--')
plt.plot(df['period'], lower_v, color='blue', alpha=0.2, linestyle='--')
plt.plot(df['period'], df['mm_bid'], label='MM Bid', color='green')
plt.plot(df['period'], df['mm_ask'], label='MM Ask', color='red')

# Shade the area between them to represent the "possible V" range
plt.fill_between(df['period'], lower_v, upper_v, color='blue', alpha=0.1, label='95% Probable V')

plt.title('Signal vs. Potential True Value Boundaries')
plt.legend()
plt.show()


# ================= Compute average bid, ask and differences for MM =================

sigma = 50
upper_v = df['mm_signal'] + (2 * sigma)
lower_v = df['mm_signal'] - (2 * sigma)

# 1. Average Spread
avg_spread = (df['mm_ask'] - df['mm_bid']).mean()

# 2. Average difference from the signal (offset)
avg_ask_offset = (df['mm_ask'] - df['mm_signal']).mean()
avg_bid_offset = (df['mm_signal'] - df['mm_bid']).mean()

# 3. Average difference from the 95% boundaries
# Positive value means the quote is OUTSIDE the boundary (more conservative)
# Negative value means the quote is INSIDE the boundary (more aggressive)
avg_ask_boundary_diff = (df['mm_ask'] - upper_v).mean()
avg_bid_boundary_diff = (lower_v - df['mm_bid']).mean()

print(f"Average MM Spread: {avg_spread:.2f}")
print(f"Avg Ask Offset from Signal: {avg_ask_offset:.2f}")
print(f"Avg Bid Offset from Signal: {avg_bid_offset:.2f}")
print(f"Avg Ask distance from Upper Boundary: {avg_ask_boundary_diff:.2f}")
print(f"Avg Bid distance from Lower Boundary: {avg_bid_boundary_diff:.2f}")

summary = {
    "Spread Volatility": (df['mm_ask'] - df['mm_bid']).std(),
    "Breach Rate (%)": ((df['true_value'] > df['mm_ask']) | (df['true_value'] < df['mm_bid'])).mean() * 100,
    "Max PnL Loss": df['mm_pnl'].min(),
    "Total PnL": df['mm_pnl'].sum()
}
print(summary)


# ================= Compute average bid, ask and differences for TIGHT BOT =================

sigma = 50
upper_v = df['mm_signal'] + (2 * sigma)
lower_v = df['mm_signal'] - (2 * sigma)

# 1. Average Spread
avg_spread = (df['bot_tight_ask'] - df['bot_tight_bid']).mean()

# 2. Average difference from the signal (offset)
avg_ask_offset = (df['bot_tight_ask'] - df['mm_signal']).mean()
avg_bid_offset = (df['mm_signal'] - df['bot_tight_bid']).mean()

# 3. Average difference from the 95% boundaries
# Positive value means the quote is OUTSIDE the boundary (more conservative)
# Negative value means the quote is INSIDE the boundary (more aggressive)
avg_ask_boundary_diff = (df['bot_tight_ask'] - upper_v).mean()
avg_bid_boundary_diff = (lower_v - df['bot_tight_bid']).mean()

print(f"Average TIGHT BOT Spread: {avg_spread:.2f}")
print(f"Avg Ask Offset from Signal: {avg_ask_offset:.2f}")
print(f"Avg Bid Offset from Signal: {avg_bid_offset:.2f}")
print(f"Avg Ask distance from Upper Boundary: {avg_ask_boundary_diff:.2f}")
print(f"Avg Bid distance from Lower Boundary: {avg_bid_boundary_diff:.2f}")

summary = {
    "Spread Volatility": (df['bot_tight_ask'] - df['bot_tight_bid']).std(),
    "Breach Rate (%)": ((df['true_value'] > df['bot_tight_ask']) | (df['true_value'] < df['bot_tight_bid'])).mean() * 100,
}
print(summary)

# ================= Compute average bid, ask and differences for WIDE BOT =================

sigma = 50
upper_v = df['mm_signal'] + (2 * sigma)
lower_v = df['mm_signal'] - (2 * sigma)

# 1. Average Spread
avg_spread = (df['bot_wide_ask'] - df['bot_wide_bid']).mean()

# 2. Average difference from the signal (offset)
avg_ask_offset = (df['bot_wide_ask'] - df['mm_signal']).mean()
avg_bid_offset = (df['mm_signal'] - df['bot_wide_bid']).mean()

# 3. Average difference from the 95% boundaries
# Positive value means the quote is OUTSIDE the boundary (more conservative)
# Negative value means the quote is INSIDE the boundary (more aggressive)
avg_ask_boundary_diff = (df['bot_wide_ask'] - upper_v).mean()
avg_bid_boundary_diff = (lower_v - df['bot_wide_bid']).mean()

print(f"Average WIDE BOT Spread: {avg_spread:.2f}")
print(f"Avg Ask Offset from Signal: {avg_ask_offset:.2f}")
print(f"Avg Bid Offset from Signal: {avg_bid_offset:.2f}")
print(f"Avg Ask distance from Upper Boundary: {avg_ask_boundary_diff:.2f}")
print(f"Avg Bid distance from Lower Boundary: {avg_bid_boundary_diff:.2f}")

summary = {
    "Spread Volatility": (df['bot_wide_ask'] - df['bot_wide_bid']).std(),
    "Breach Rate (%)": ((df['true_value'] > df['bot_wide_ask']) | (df['true_value'] < df['bot_wide_bid'])).mean() * 100,
}
print(summary)


# ================== Analyze the ask prices ============
import pandas as pd
import matplotlib.pyplot as plt

fig, ax1 = plt.subplots(figsize=(14, 7))

# 1. Plot all Ask strategies on the left Y-axis
ax1.plot(df['period'], df['mm_ask'], label='MM Ask', color='black', linewidth=2.5, zorder=10)
ax1.plot(df['period'], df['bot_tight_ask'], label='Tight Ask', alpha=0.7, linestyle='--')
ax1.plot(df['period'], df['bot_wide_ask'], label='Wide Ask', alpha=0.7, linestyle='--')
ax1.plot(df['period'], df['bot_skewed_ask'], label='Skewed Ask', alpha=0.7, linestyle='--')
ax1.plot(df['period'], df['bot_noisy_ask'], label='Noisy Ask', alpha=0.7, linestyle='--')
ax1.plot(df['period'], df['bot_fade_ask'], label='Fade Ask', alpha=0.7, linestyle='--')

# Plot True Value as a reference to see who was "wrong"
ax1.plot(df['period'], df['true_value'], label='True Value', color='red', linewidth=1.5, alpha=0.8)

ax1.set_xlabel('Period')
ax1.set_ylabel('Price')
ax1.set_title('Ask Price Strategies vs. MM Sales Volume (Adverse Selection)')

# 2. Plot MM Sales Volume (mm_num_buys) on the right Y-axis
ax2 = ax1.twinx()
ax2.bar(df['period'], df['mm_num_buys'], color='gray', alpha=0.3, label='MM Sales (Market Buys)')
ax2.set_ylabel('Quantity Sold by MM')

# Ensure the bars don't overlap the top of the price lines
ax2.set_ylim(0, df['mm_num_buys'].max() * 2.5)

# Legend handling
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', ncol=2)

plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.show()



# =========== Analysis ASK ==============
# slicing to see better

# Select only the first 100 timestamps for clarity
# Use df.iloc[500:600] if you want to see a specific section later in the file
df_slice = df.iloc[:100]

# Create the stacked plot
fig, (ax1, ax3) = plt.subplots(2, 1, figsize=(14, 10), sharex=True, 
                               gridspec_kw={'height_ratios': [3, 1]})

# --- TOP PLOT: Comparative Asks & Sales Volume ---
ax1.plot(df_slice['period'], df_slice['mm_ask'], label='MM Ask', color='black', linewidth=2.5, zorder=10)
ax1.plot(df_slice['period'], df_slice['bot_tight_ask'], label='Tight Ask', alpha=0.6, linestyle='--')
ax1.plot(df_slice['period'], df_slice['bot_fade_ask'], label='Fade Ask', alpha=0.6, linestyle=':')
ax1.plot(df_slice['period'], df_slice['true_value'], label='TRUE VALUE', color='red', linewidth=1.5, alpha=0.8)

# Overlay Sales Volume (mm_num_buys)
ax2 = ax1.twinx()
ax2.bar(df_slice['period'], df_slice['mm_num_buys'], color='gray', alpha=0.2, label='Qty Sold')
ax2.set_ylabel('Quantity Sold')
ax2.set_ylim(0, df_slice['mm_num_buys'].max() * 3) 

ax1.set_ylabel('Price Level')
ax1.set_title('First 100 Periods: MM Strategy vs. Competitors')
ax1.legend(loc='upper left', ncol=2)

# --- BOTTOM PLOT: Profitability (PnL) ---
# Coloring bars based on profit or loss
colors = ['green' if x >= 0 else 'red' for x in df_slice['mm_pnl']]
ax3.bar(df_slice['period'], df_slice['mm_pnl'], color=colors, alpha=0.7)
ax3.axhline(0, color='black', linewidth=0.8)
ax3.set_ylabel('MM PnL')
ax3.set_xlabel('Period')

plt.tight_layout()
plt.show()


# ========== CHECK WHEN MM SELLS =================


fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True, gridspec_kw={'height_ratios': [3, 1]})

# --- TOP PLOT: The Competition ---
ax1.plot(df['period'], df['mm_ask'], label='MM Ask', color='black', linewidth=2, zorder=10)
ax1.plot(df['period'], df['bot_tight_ask'], label='Tight Ask', color='blue', linestyle='--', alpha=0.7)
ax1.plot(df['period'], df['true_value'], label='True Value', color='red', alpha=0.5)

# Highlight periods where MM is cheaper than Tight Bot
mm_is_cheapest = df['mm_ask'] < df['bot_tight_ask']
ax1.fill_between(df['period'], df['mm_ask'].min(), df['mm_ask'].max(), 
                 where=mm_is_cheapest, color='green', alpha=0.1, label='MM is Lowest Price')

ax1.set_ylabel('Price')
ax1.set_title('MM Sales Logic: MM Ask vs. Tight Bot Ask')
ax1.legend(loc='upper left')

# --- BOTTOM PLOT: Sales Volume (mm_num_buys) ---
ax2.bar(df['period'], df['mm_num_buys'], color='gray', label='Qty Sold (mm_num_buys)')
ax2.set_ylabel('Qty Sold')
ax2.set_xlabel('Period')

plt.tight_layout()
plt.show()

# --- ANALYTICAL CHECK ---
# Check if sales ever happen when MM is NOT the cheapest
leaked_trades = df[(df['mm_num_buys'] > 0) & (df['mm_ask'] >= df['bot_tight_ask'])]
print(f"Number of trades where MM was NOT below tight ask: {len(leaked_trades)}")
'''


# =============== signal bewteen 0 and 50 =============

# 1. Filter: signal between 0 and 50
filtered_df = df[(df['mm_signal'] >= 0) & (df['mm_signal'] <= 50)].copy()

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

# Filter for Adverse Selection events
adverse_events = filtered_df[filtered_df['true_value'] > filtered_df['mm_ask']]

print(f"Avg Loss per Adverse Trade: {(adverse_events['mm_ask'] - adverse_events['true_value']).mean():.2f}")
print(f"Total Adverse Volume: {adverse_events['mm_num_buys'].sum()}")
# Avg Loss per Adverse Trade: -40.69 --- this is a lot when sigma=50
# Total Adverse Volume: 181

# =========== check what happens when we increase the ask by 41 ================

import pandas as pd

# Load your file
df = pd.read_csv('auction_history.csv')

# 1. Apply the Signal Filter [0, 50]
mask = (df['mm_signal'] >= 0) & (df['mm_signal'] <= 50)
df_sub = df[mask].copy()

# 2. Define competitors to find the 'Price to Beat'
competitors = ['bot_tight_ask', 'bot_wide_ask', 'bot_skewed_ask', 'bot_noisy_ask', 'bot_fade_ask']
df_sub['best_bot_ask'] = df_sub[competitors].min(axis=1)

# 3. Apply New Strategy (Example: Offset of 75)
# Since avg loss was 40, an offset of 75 gives you a 'cushion'
new_offset = 210
df_sub['alt_ask'] = df_sub['mm_signal'] + new_offset

# 4. Check Price Priority: Do we still have the lowest price?
df_sub['still_wins'] = df_sub['alt_ask'] < df_sub['best_bot_ask']

# 5. Calculate New Volume and PnL
# Volume becomes 0 if we are no longer the cheapest
df_sub['alt_volume'] = df_sub['mm_num_buys'].where(df_sub['still_wins'], 0)
df_sub['alt_pnl'] = (df_sub['alt_ask'] - df_sub['true_value']) * df_sub['alt_volume']

# Final Stats for the 0-50 Signal Range
print(f"--- Signal Range [0, 50] Analysis ---")
print(f"New offset: {new_offset}")
print(f"Original PnL: {df_sub['mm_pnl'].sum():.2f}")
print(f"New Strategy PnL: {df_sub['alt_pnl'].sum():.2f}")
print(f"Volume Captured: {df_sub['alt_volume'].sum()} units (vs {df_sub['mm_num_buys'].sum()} originally)")

# New offset: 210
# Original PnL: -1529.97
# New Strategy PnL: 5091.52
# Volume Captured: 64 units (vs 313 originally)