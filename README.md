# Which promotion merits a follow-up trial?

Promotion 1 has the highest average weekly sales. The raw gap against promotion 3 is 2.735 thousand per store. Comparing stores inside the same market increases the estimated difference to 4.975 thousand. Market mix changes the size of the result.

The first decision is what counts as an observation. The file has 548 rows, but there are 137 stores measured for four weeks each. A row-level test would count a store's treatment assignment four times.

## Results

Differences in mean weekly sales per store, in thousands of the source currency. Each contrast uses only markets containing both promotions, weighted by the combined number of participating stores in that pair.

| Contrast | Markets | Stores | Difference | 95% bootstrap interval | Drop one market |
|---|---:|---:|---:|---:|---:|
| 1 minus 2 | 9 | 89 | +9.777 | 8.848 to 10.686 | 9.237 to 10.018 |
| 1 minus 3 | 10 | 90 | +4.975 | 4.026 to 5.917 | 4.750 to 5.372 |
| 2 minus 3 | 9 | 89 | -4.560 | -5.669 to -3.462 | -4.786 to -4.364 |

Market 2 has no stores on promotion 2. Filling that cell with zero would turn missing coverage into zero sales. The three estimates use different populations, so their differences need not add up.

## Reproduce

Use Python 3.12 in a fresh virtual environment.

~~~sh
python -m pip install -r requirements.txt
python study.py
python -m unittest -v
~~~

The first run caches a [pinned marketing campaign CSV](https://github.com/SarahShafqat/Kaggle-Datasets/blob/f20fd12b065e2aa8d4ee436e984d275655b2de50/WA_Marketing-Campaign.csv). [results.json](results.json) contains means, included markets and adjusted p-values. Tests include a constructed outcome where markets differ but treatments are identical within a market.

## Limits and next decision

1. The store summaries preserve the unit of assignment. Within each market and promotion, resample stores with replacement 10,000 times. Intervals are pointwise, conditional on observed markets. Single-store cells have no within-cell resampling variation.
2. Shuffle assignment 10,000 times inside markets at fixed arm sizes. Apply Holm correction across the three pairwise tests. The smallest attainable unadjusted p-value is 1/10,001. These tests assume exchangeability within markets. The file alone cannot verify randomization.
3. Removing any one market leaves the direction of every comparison unchanged. That does not resolve unmeasured differences between stores.

For a follow-up, randomize 1 versus 3 within markets, collect pre-period sales and measure contribution margin after promotion costs. Revenue alone cannot establish a profit advantage.
