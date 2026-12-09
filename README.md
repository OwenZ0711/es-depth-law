# Is the depth law of order-flow impact mechanical?

Out-of-sample and out-of-regime tests in E-mini S&P 500 futures across the September 2018 contract roll.
Final paper project for MSCF 46982, Market Microstructure and Algorithmic Trading.

## Question

Cont, Kukanov and Stoikov (2014) show that short-horizon price changes are linear in order-flow imbalance (OFI), with a slope inversely proportional to market depth. Is that depth law a mechanical property of the order book, or does it only reflect depth and information moving together during the day?

The futures roll gives a test. Over a few days liquidity leaves the expiring contract (ESU8) for the next one (ESZ8), while the index, the tick size and the news are the same for both. We fit the law on deep pre-roll days and ask whether it predicts impact in the thin books it never saw.

## Main results

| Result | Estimate |
|---|---|
| Share of 10-second mid-price changes explained by best-level OFI, front month | 83% (trade imbalance alone: 43%) |
| Depth elasticity of impact within the day | 0.91 (s.e. 0.03) |
| Depth elasticity across the two contracts in the same half hour | 0.84 (s.e. 0.02), R² 0.99 |
| Impact of trades against limit-order flow, ticks per 1,000 contracts | 1.51 against 1.49, equality not rejected |
| Out-of-sample R² of the lagged-depth law, hold-out days | 0.85 (constant slope: 0.64) |
| Same law in the thin post-roll ESU8 book | 0.75 (constant slope: 0.59) |
| Same law in the very thin pre-roll ESZ8 book | 0.75 (constant slope: 0.23) |
| Timing child orders by forecast depth within one contract | no saving over TWAP |
| Splitting a large order across the two contracts after the roll | saves 25-32% of impact cost, about 97% of the oracle saving |

Level-ranked multi-level OFI reaches an R² of 0.98, but most of that is mechanical in a one-tick market; with price-preserving events only, ten levels add about four points over the best level.

## Repository layout

| Path | Contents |
|---|---|
| `notebook/es_depth_law.ipynb` | The executed notebook (q cells and Python cells, PyKX q-first mode) |
| `notebook/es_depth_law.html` | HTML export of the executed notebook |
| `notebook/src/*.txt` | Notebook source, one file per section |
| `q/pipeline.q` | The q functions: event-level multi-level OFI, server-side bar aggregation, features |
| `tools/build_nb.py` | Assembles the notebook from `notebook/src` and `q/pipeline.q` |
| `tools/fetch.py`, `tools/dev_run.py`, `tools/dev_test.py`, `tools/kx.py` | Development helpers (local cache, offline runs, unit tests) |

## Running it

Requirements: access to the course kdb+ database (CMU network or VPN, credentials in the system keyring as in the class notebooks) and the course Python environment: `pykx`, `keyring`, `numpy`, `pandas`, `matplotlib`, `statsmodels`, `scikit-learn`. No extra packages.

```bash
python tools/build_nb.py
```

```bash
jupyter nbconvert --to notebook --execute --output es_depth_law.ipynb notebook/es_depth_law.ipynb
```

A full run takes about two and a half minutes, nearly all of it server queries (32 contract-days). Results are deterministic: the random seed is fixed.

## Data

CME Level 2 market depth for ES futures, September 2018, served from the course kdb+ database. **No market data is stored in this repository.** The notebook pulls what it needs at run time and writes nothing to disk. The optional development cache (`ES_OFI_CACHE=1`) writes to `cache/`, which is git-ignored and must be deleted when the course ends, as the data licence requires.

## Status

The notebook and its HTML export are complete. The six-page PDF write-up is not written yet.

## References

- Cont, R., Kukanov, A. and Stoikov, S. (2014). The price impact of order book events. *Journal of Financial Econometrics* 12(1), 47-88.
- Xu, K., Gould, M. D. and Howison, S. D. (2019). Multi-level order-flow imbalance in a limit order book. *Market Microstructure and Liquidity* 4(3-4).
- Cont, R., Cucuringu, M. and Zhang, C. (2023). Cross-impact of order flow imbalance in equity markets. *Quantitative Finance* 23(10), 1373-1393.
- Takahashi, M. (2025). Returns and order flow imbalances: intraday dynamics and macroeconomic news effects. arXiv:2508.06788.
