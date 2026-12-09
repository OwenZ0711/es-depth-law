# Is the depth law of order-flow impact mechanical?

Out-of-sample and out-of-regime tests in E-mini S&P 500 futures across the September 2018 contract roll.
Final paper project for MSCF 46982, Market Microstructure and Algorithmic Trading.

## Question

Cont, Kukanov and Stoikov (2014) show that short-horizon price changes are linear in order-flow imbalance (OFI), with a slope that falls with market depth: slope = c / depth^lambda. Is that depth law a mechanical property of the order book, or does it only reflect depth and information moving together during the day?

The futures roll gives a test. Over a few days liquidity leaves the expiring contract (ESU8) for the next one (ESZ8), while the index, the tick size and the news are the same for both. We estimate the law across the two contracts in the same half hour, fit it on deep pre-roll days, and ask whether it predicts impact in the thin books it never saw. We then ask whether a trader can use it: to time child orders within one contract, and to split an order between the two contracts during the roll.

## Short answer

The reduced-form depth law holds with information held fixed and transfers to thin books it never saw. It is not a by-product of depth and information moving together through the day. But the prices of the two contracts move together, so the large slope of the thin book is a common price change set against that book's small order flow. It is not the price a trader would pay there. Neither trading application saves cost once it is measured properly: timing child orders by depth within one contract saves almost nothing, and splitting an order between the two contracts during the roll does not pay. Both are reported as negative results.

## Main results

All numbers are printed by the notebook. Data: CME Level 2, ESU8 and ESZ8, 19 trading days in September 2018, 10-second bars. Training days are 4-13 Sep, validation days 14-20 Sep, hold-out days 21-28 Sep.

| Result | Estimate | Source |
|---|---|---|
| Share of 10-second mid-price changes explained by best-level OFI, front month | 0.834 (trade imbalance alone 0.433; price-preserving flow only 0.786) | Table 2 |
| Same, thin back months, bars with a one-tick spread | 0.705 in ESU8 after the roll, 0.796 in ESZ8 before it | Table 2 |
| Trades against limit orders, ticks per 1,000 contracts | 1.513 against 1.489; no systematic difference (ratio 0.99 to 1.12 across three specifications) | Table 2b |
| Depth elasticity of impact, front month, pooled over 19 days | 0.913 (day-clustered s.e. 0.025) | Table 3a, panel A |
| Same, within the day (day fixed effects) | 1.065 (0.037), not below 1 | Table 3a, panel A |
| Same, holding the half hour of the day fixed | 0.808 (0.029); 0.865 (0.050) with day effects as well | Table 3a, panel A |
| Depth elasticity across the two contracts in the same half hour | 0.873 (0.028) pooled; 0.906 (0.080) before the roll and 0.624 (0.059) after it | Table 3a, panel B |
| Ex-ante law fitted on training days (depth over the previous 300 seconds) | elasticity 0.80 (95% interval 0.71 to 0.88), level 0.105 | Section 8 |
| R² of that law, hold-out front month (out of sample) | 0.851; constant slope 0.639, time-of-day slope 0.758, boosted trees 0.844 | Table 3b, panel C |
| R² of that law, ESU8 after the roll (out of sample and out of regime) | 0.747; constant slope 0.587, time-of-day slope 0.596, boosted trees 0.684 | Table 3b, panel C |
| R² of that law, ESZ8 before the roll (out of regime, training dates) | 0.741; constant slope 0.200, time-of-day slope 0.202, boosted trees 0.240 | Table 3b, panel C |
| Exact calibration of the law | rejected on hold-out days (p = 0.0002); not rejected in ESU8 after the roll (p = 0.28); in ESZ8 before the roll rejected with window clusters (p = 0.0005) and not with day clusters (p = 0.15) | Table 3b, panel B |
| Correlation of the two contracts' 10-second mid changes | 0.941 before the roll, 0.845 after it | Table 7, panel A |
| Share of impact that is local to one book (1 if separable, 0 if common) | 0.000 (s.e. 0.010) before the roll, 0.133 (0.025) after it; 0.011 to 0.035 after the roll on sums over 30 to 300 seconds | Table 7, panel A |
| Ten-level integrated OFI, all events | R² 0.981 to 0.985, but the flow that levels 2 to 10 record at price-changing events gives 0.977 to 0.988 by itself | Table 3c, panel A |
| Gain from levels 2 to 10 on price-preserving events, hold-out days | −0.1 to +3.9 points of R² as one integrated series; +5.0 to +9.9 as a multiple regression | Table 3c, panel B |
| Five-minute depth forecast, skill against persistence | validation days 0.277 (ridge) and 0.319 (boosted trees); hold-out days 0.036 and 0.066, both intervals include zero | Table 4 |
| Negative result: timing child orders by forecast depth, saving against TWAP on hold-out days (transient bound) | −0.31% for a half-hour parent and +0.55% for a session parent (interval −1.07% to +1.89%), below a clock-only schedule in both cases (+0.29% and +1.35%; under the permanent bound +0.06% and +0.27% against +0.13% and +0.28% for the clock); an oracle that knows realised depth saves +1.40% and +4.51% | Table 5, panel B |
| Negative result: splitting an order between the two contracts after the roll, saving as a share of front-only transient impact, for parents of 5 / 10 / 20% of half-hour volume | +25.4 / +30.0 / +32.1% only if impact were local to each book; −2.0 / +1.1 / +2.8% when only the local part can be diversified; −6.2 / −3.3 / −1.7% if impact is common | Table 6; Table 7, panel B |

How to read the table:

- The R² rows give each bar's own order flow to every model; only the slope is ex ante. ESZ8 before the roll is out of regime but lies on the training dates, so it is not out of sample in time. ESU8 after the roll falls on the validation days because ESU8 stops trading on 20 Sep; no parameter of the law is tuned on those days.
- The pooled cross-contract regression has an R² of 0.979. That is not evidence of a tight law: 89% of the variance of the log depth ratio lies between the two sides of the roll.
- Impact is close to permanent in reduced form. Under the permanent bound a parent of 1% of volume costs 0.65 ticks per contract (0.56 bp) over a half hour, against 0.0036 ticks (0.0031 bp) under the transient bound, so the percentage savings above are small in absolute terms under either bound.
- The decision the routing analysis supports is to stay in the front month.

## Relation to prior work

The regressions follow Cont, Kukanov and Stoikov (2014). A depth exponent below one has been reported for a futures contract before, by Jin, Kearney, Li and Yang (2023) for soybean meal futures, and Takahashi (2025) relates E-mini impact to reciprocal depth with the exponent fixed at one. To our knowledge a free depth exponent of OFI impact has not been estimated for the E-mini before. We are not aware of prior work that uses the contrast between front and back month during the roll to test the depth scaling; the closest antecedent is Hyun, Park and Lee (2016), who compare the nearby and second-month KOSPI 200 futures. The cross-impact test is in the spirit of Tomas, Mastromatteo and Benzaquen (2022), who estimate cross-impact between the first two E-mini maturities. On multi-level OFI, Xu, Gould and Howison (2019) note that a move of the best price shifts every deeper rank, and Cont, Kukanov and Stoikov note that best-level OFI includes the price-changing events; we quantify the effect for a one-tick market, where it also bears on the integrated measure of Cont, Cucuringu and Zhang (2023).

## Repository layout

| Path | Contents |
|---|---|
| `notebook/es_depth_law.ipynb` | The executed notebook (q cells and Python cells, PyKX q-first mode) |
| `notebook/es_depth_law.html` | HTML export of the executed notebook |
| `notebook/src/*.txt` | Notebook source, one file per group of sections (`01_data` to `07_conclusion`) |
| `q/pipeline.q` | The q functions: event-level multi-level OFI, server-side bar aggregation, features, and the per-window regression in q (`olsw`). The build copies them into the notebook, which never loads this file |
| `paper/` | The six-page write-up: `paper.tex`, `paper.pdf`, the shared `preamble.tex` and `figs/` |
| `requirements.txt` | Python packages of the course environment |
| `tools/set_credentials.py` | Stores the course kdb+ login in the system keyring (run once per machine) |
| `tools/check_env.py` | Checks Python, packages, the PyKX licence, the stored login and the connection to the server |
| `tools/run_all.py` | Builds the notebook from source, executes it against the course database and exports HTML; `--paper` also builds `paper/paper.pdf` |
| `tools/build_nb.py` | Assembles the notebook from `notebook/src` and `q/pipeline.q` |
| `tools/make_submission.py` | Checks the three files to hand in and zips them into `dist/`; `--test` also runs the notebook alone in an empty folder |
| `tools/fetch.py`, `tools/dev_run.py`, `tools/dev_test.py`, `tools/kx.py` | Development helpers (local cache, offline runs of the Python cells, q unit tests) |

## Quick start for teammates

1. Clone the repository and open a terminal in its folder.
2. Install the packages into the course Python environment (Python 3.10 or newer, with PyKX licensed as in the class notebooks):
   ```bash
   pip install -r requirements.txt
   ```
3. Connect to the CMU network or the VPN.
4. Store your course kdb+ login in the system keyring. Do this once per machine; nothing is written to the repository.
   ```bash
   python tools/set_credentials.py
   ```
5. Check the setup. The script prints one line per requirement and how to fix a failure.
   ```bash
   python tools/check_env.py
   ```
6. Build, execute and export the notebook:
   ```bash
   python tools/run_all.py
   ```

A full run takes about three minutes, nearly all of it server queries (32 contract-days). Results are deterministic: the random seed is fixed. `python tools/run_all.py --paper` also builds `paper/paper.pdf` and needs `tectonic` or `latexmk`.

For work on the Python cells without the server, `python tools/fetch.py` writes the bars once to the local cache and `ES_OFI_CACHE=1 python tools/dev_run.py` then runs every Python cell offline and writes the figures to `cache/figs/`.

## Data

CME Level 2 market depth for ES futures, September 2018, served from the course kdb+ database. **No market data is stored in this repository.** The notebook pulls what it needs at run time and writes nothing to disk. The optional development cache (`cache/`, created by `tools/fetch.py` or by running with `ES_OFI_CACHE=1`) is git-ignored. It holds licensed data: it must not be copied or shared, and it must be deleted when the course ends.

## What to hand in

Exactly three files, which `python tools/make_submission.py` checks and zips into `dist/es_depth_law_submission.zip`:

| File | Source in this repository |
|---|---|
| `es_depth_law.ipynb` | `notebook/es_depth_law.ipynb` |
| `es_depth_law.html` | `notebook/es_depth_law.html` |
| `es_depth_law_paper.pdf` | `paper/paper.pdf` (six pages) |

Nothing else here is submitted. The notebook is self-contained: all q and Python code is inside it, and it runs with no other file present (`python tools/make_submission.py --test` proves it by running the notebook alone in an empty folder).

**Editing.** The notebook is generated. Change `notebook/src/*.txt` or `q/pipeline.q` and run `python tools/run_all.py`; edits made directly in the `.ipynb` are overwritten by the next build. The paper is `paper/paper.tex` and is at its six-page limit, so check the page count after any change.

## Status

The notebook, its HTML export and the six-page paper are complete. The author line of the paper (`paper/paper.tex`, the `\author` line) still needs the team's names.

## References

- Cont, R., Kukanov, A. and Stoikov, S. (2014). The price impact of order book events. *Journal of Financial Econometrics* 12(1), 47-88.
- Cont, R., Cucuringu, M. and Zhang, C. (2023). Cross-impact of order flow imbalance in equity markets. *Quantitative Finance* 23(10), 1373-1393.
- Hyun, C., Park, J. and Lee, K. (2016). The effect of limit order flows at the best quotes on price changes. *Risk and Decision Analysis* 6(1), 23-36.
- Jin, M., Kearney, F., Li, Y. and Yang, Y. C. (2023). Order book price impact in the Chinese soybean futures market. *International Journal of Finance & Economics* 28(1), 606-625.
- Takahashi, M. (2025). Returns and order flow imbalances: intraday dynamics and macroeconomic news effects. Working paper, arXiv:2508.06788.
- Tomas, M., Mastromatteo, I. and Benzaquen, M. (2022). How to build a cross-impact model from first principles: theoretical requirements and empirical results. *Quantitative Finance* 22(6), 1017-1036.
- Xu, K., Gould, M. D. and Howison, S. D. (2019). Multi-level order-flow imbalance in a limit order book. *Market Microstructure and Liquidity* 4(3-4), 1950011.

The full reference list is in section 12 of the notebook.
