# Analysis and Strategies for Inferenc Round 2

Since we have to give our orders based on signal only, 
we analyze the market in slices of signal.

Let **s be the signal**. The slices that we use are:
- s =0
- 0 < s <= 50
- 50 < s <= 100
- etc.

## signal = 0
### Selling - ask
When the signal is 0, the true value is *almost always* below 50.\
The MM ask is 70.\
tight_ask min: 55.\
True value max: 64.52.

We should always selling above true value, but we also want to beat the tight_ask.\
We try different ask values between 50 and 80 to see which value generates the most PnL.
- 55 perfoms worse
- 60 performs worse
- 65 performs worse
- 70 performs same, as expected
- 75 performs better - our ask gets filled compared to the min of the others, but we are selling at higher price overall
- 80 performs better than 75
- 85 performs better than 80
- 90 performs better than 85
- 95 performs better than 90
- from 100 the performance goes down.

New offset: 95\
Original PnL from selling: 1223.45\
New Strategy PnL: 2414.45\
Volume Captured: 53 units (vs 55 originally)

### Buying - bid
The signal is 0, the true value can only be above 0.\
MM strategy is to bid at 0.\
MM gets filled. Everytime it gets filled, it makes profit.\
There is no better strategy than this, so we do the same.

### ask/bid for signal = 0
- Ask = signal + 95
- Bid = 0

## 0 < signal <= 50
### Selling - ask
The PnL of MM from selling is negative.\
MM sells only when mm_ask is the lowest of all *wide_ask, tight_ask, skewed_ask, noisy_ask, fade_ask*.\
When MM_ask is below the *true_value*, the volume sold is high and causes great losses.\
The MM strategy is to sell with an offset of +70 over the signal.
Therefore we decide to set our **ask price** greater by a certain **offset** than the signal price. \
By trying different offesets we find the optimal offset to be **210**.

New offset: 210\
Original PnL from selling: -5367.42\
New Strategy PnL: 5091.52\
Volume Captured: 64 units (vs 258 originally).

We have to give a fixed ask for 0 and 50, and all the asks for signals between 0 and 50 get interpolated linearly.\
We have ask(0) = 95, and by the above the best choice is ask(50) = 50+210 = 260.\
Interpolating linearly we get ask(s) = $33/10\cdot s + 95$.\

With this stategy the PnL is: 1821.81.

Trying offsets between 210 and 250, the formula is:\
$ask(s,o) = s\cdot(50+ o -95)/50+95$.\
The best result is with offset o= 240.

### Buying - bid
The PnL of MM from buying is positive.\
The strategy of MM is to **always bid 0**. 
Every time that the other bots also bid 0, MM gets filled and since the signal is always >0, MM makes a profit. 

with this strategy the PnL is: 1453.92

### Strategy for 0 < signal <= 50
- Ideally: Ask = signal + 210. In practice: Ask(50) = 240.
- Bid = 0


## 50 < signal <= 100
### Ask - selling
MM strategy is signal + 70.\
Total instances in signal range: 49\
Instances where MM Ask < True Price: 4\
Instances where MM was too cheap BUT not the cheapest: 2.

The MM's PnL from selling is 1100.97.

As above, we can't set ask(s) = s + offset, but it has to be a fixed value for s=100 and the other values are interpolated linearly.

For s= 50 we chose ask(50) = 240.\
If we interpolate linearly between ask(50) = 240 and ask(100) = $100 + o$, where $o$ is the offset:\
$ ask(s,o) = (o-140)/50 *s + 380 - o$.
- With $o=100$: PnL 1342.16
- With $o=105$: PnL 1433.08.
- With $o=110$: PnL 00.0, we don't sell anymore.



### Bid - buying
MM strategy is max(signal - 70,0).\

Total instances in signal range: 49\
Instances where MM Bid > True Price (Adverse Buy): 1\
Instances where MM was too high BUT not the highest: 0.

So MM strategy looks good.\
The problem is that I can't input max(signal-70,0) as a strategy, it has to be a fixed number.\

- MM profit: 938.34
- If we set bid = 0: 666.39

At signal = 50 our bid is 0. If the bid at 100 is x, then between 50 and 100 it gets interpolated linearly.
- If we use linear interpolation, that is bid = 3/5*signal - 30, the PnL is: 527.11

### Strategy for 50 < signal <=100
- Ask(100) = 210
- Bid(100) = 30 or Bid(100) = 0, depending of the results for signal = 150.

## 100 < signal <= 150
### Ask - selling

Ask(100) = 210.
Interpolating linearly between Ask(100) = 210 and Ask(150) = 150 + offset,\
we get the best result for offset = 100.
In which case the PnL is 2486.50

### Bid - buying

The tight_bid is often above the signal and so is the noisy_bid. 
This makes it difficult to beat them: we would have to buy at a very high price, which would (i guess) result in not making a profit. This should be check with analysis.

In 33 instances of 67 total, the signal is higher than the actual value (as expected, 50%).

From the graph: The tight_bid is very close to the true_value.\
Instances where MM was too high BUT not the highest: 0
The mean gap tight_bot - signal is: -54.03\
The variation in the gap tight_bot - signal is: 72.40\
So the tight_bot bids between -120 and 20 from the signal.\
We try to bid at
- signal - 90: PnL 1287.77 (volume 48)
- signal - 100: PnL 1534.63 (volume 48)
- signal - 110: PnL 962.07 (volume 6)

So ideally we would bid **signal - 100**. 

We have to do interpolation as before. 

Need to decide Bid(150), interpolating lineary both with Bid(100) = 0 and Bid(100) = 30.
With Bid(100) =0 and offset $o$, signal $s$:
$$bid(s,o) =  s\cdot (150-o)/50 -300 + 2o$$
- bid(100)=0, bid(150)=150-100: PnL = 574.44
- bid(100)=0, bid(150)=150-110: PnL = 981.52 (vol 24)
- bid(100)=0, bid(150)=150-120: PnL = 1041.07 (vol 24)
- bid(100)=0, bid(150)=150-130: PnL = 520.06 (vol 18)

With Bid(100) =30 and offset $o$, signal $s$:
$$bid(s,o) =  s\cdot (120-o)/50 -210 + 2o$$
- bid(100)=30, bid(150)=150-100: PnL = -11.53 (vol 50)
- bid(100)=30, bid(150)=150-110: PnL = 226.46 (vol 50)
- bid(100)=30, bid(150)=150-120: PnL = 286.38 (vol 48)
- bid(100)=30, bid(150)=150-130: PnL = 559.30 (vol 24)
- bid(100)=30, bid(150)=150-140: PnL = 618.85 (vol 24)

Therefore we decide for Bid(100) = 0 and Bid(150) = 30.

### Strategy for 100 < signal <=150
- Ask(100) = 250.
- Bid (100) = 0, Bid(150) = 30.


## General Analysis
We can not analyze all the ranges 0, 0-50, 50-100, ... separately.


### Strategy 0
For each interval $i$ in $(0,50], (50,100], ...$ we iterate over all fixed offsets $o$ to find the value of $o$ that maximizes pnl(signal + $o$) and set bid/ask(end of interval) = $o$.

A first implementation of the strategy is in *first_optimization.py*.

### Strategy 1: sequential optimization

1. Find the best bid/ask when signal =0.
2. Find the bid/ask for signal = 50 that gives the maximal PnL when we set bid/ask for signals in (0,50] as linear interpolation.
3. Continue with bid/ask for signal = 100, etc.

The best bid/ask for signal =0 are given above, found in *general_analysis.py*.

We illustrate how to work for the range $(0,50]$, and the other ranges are analogous.

Let $bid(0)$ be given by the previous step and $y=bid(50)$.\
Let $b(y)(s)$ be the linear function in $s$ with $b(y)(0) = bid(0)$ and $b(y)(50)=y$.\
Let $pnl(y)$ be the function that computes the PnL obtained by bidding according to $b(y)$.\
We maximize $pnl(y)$ over $y$ (which is the same as minimizing $-pnl(y)$).

To maximize, we use scipy's function minimize, which requires an initial value from which to start the search for the optimal value. We use the value obtained above. 

A manual implementation of this strategy is in *first_optimization.py*, while an algorithmic one is in *final_optimization.py*.

### Strategy 2: full spline optimization

Same as above, but finding the best values for bid/ask for all signals 0,50,100,..., 1000 at the same time, not sequentially. 

Implementation of this strategy is in *final_optimization.py*.

### Comparison and results
All three strategies are implemented and compared in *final_optimization.py*.

**The results**
```
signal,bid_initial,bid_global,bid_sequential,ask_initial,ask_global,ask_sequential
0,0,3,0,96,99,96
50,12,15,6,262,265,262
100,24,27,25,218,221,218
150,46,49,52,254,257,254
200,90,93,75,350,353,350
250,126,129,122,378,381,378
300,200,203,198,404,407,404
350,248,251,248,544,547,544
400,288,291,288,552,555,552
450,322,325,322,574,577,574
500,388,391,388,616,619,616
550,400,403,400,712,715,712
600,498,501,498,706,709,706
650,556,559,556,732,735,732
700,598,601,598,816,819,816
750,652,655,652,854,857,854
800,650,653,650,974,977,974
850,720,723,720,962,965,962
900,782,785,782,1020,1023,1020
950,822,825,822,1028,1031,1028
1000,874,877,874,1096,1099,1096
```
The best result is obtained with **Strategy 1**.
| signal | bid | ask |
| - | - | -|
0 | 0 | 96
50 | 6 | 262
100 | 25 | 218
150 | 52 | 254
200 | 75 | 350
250 | 122 | 378
300 | 198 | 404
350 | 248 | 544
400 | 288 | 552
450 | 322 | 574
500 | 388 | 616
550 | 400 | 712
600 | 498 | 706
650 | 556 | 732
700 | 598 | 816
750 | 652 | 854
800 | 650 | 974
850 | 720 | 962
900 | 782 | 1020
950 | 822 | 1028
1000 | 874 | 1096