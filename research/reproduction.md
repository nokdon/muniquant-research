# Replay the 29 December selection

The two nominations from the [research log](system.md) are inputs to this replay. You can reconstruct which eight programs qualified and which one traded.

Use Python 3.10 or later. In a virtual environment, run these commands from the repository root.

```sh
python3 -m pip install .
python3 experiments/reproduce_selection.py
python3 -m unittest discover -s tests
```

If you already have `numpy>=1.26,<3`, the replay works without installation. To redraw [the ranking figure](../figures/shortlist.svg), add `--svg shortlist.svg` to the replay command.

You should see **V066** selected, with **V035** second. The replay’s last line confirms that the shortlist, bootstrap draws and scores match the archived run.

## Follow the inputs

1. **Rank the programs.** In [development.csv](../data/selection/development.csv), compare `V076` and `V066`. They share an author and all nine scores. They have different source code, so both versions remain in the ranking. The controller orders the 130 eligible programs by their unrounded mean score. I assigned aliases in the original ID order to preserve tie breaks.
2. **Freeze the shortlist.** The [team selector](../src/mfs/selection/shortlist.py) takes the top three distinct versions from each team and then the two [recorded nominations](../data/selection/round.json). It counts a given combination of code, settings and seed once. If a place is still empty, the next distinct version in the overall ranking takes it.
3. **Open the holdout.** Only now does the [replay](../experiments/reproduce_selection.py) load the [five-day blocks](../data/selection/holdout_blocks.csv). Each finalist has 34 blocks. Block 1 covers the same five days for all eight bots.
4. **Score the finalists.** For each of 1,000 draws the [bootstrap](../src/mfs/selection/bootstrap.py) samples 34 blocks with replacement. All finalists get the same sequence of blocks. Repeated weeks contribute their trades as well as their returns. The highest mean score wins.

The script reads the [archived answer](../tests/fixtures/dec29.json) only after it has selected a winner. It checks the IDs, the draw sequence by digest and every final score. The file also records which programs would have filled the shortlist without nominations. Only the actual finalists have held-out returns. I can reconstruct the alternative shortlist, but I can’t score the two replacements.

## Why the replay works without the market data

The controller scored a draw using Sharpe after costs and the number of completed trades. I could recover both from three numbers per block, leaving the hourly trading paths private.

Let $S$ be the sum of hourly returns after costs, $Q$ the sum of their squares and $T$ the completed trade count across the sampled blocks. Each draw here has $n=2040$ hours. The sample variance and annualised Sharpe are

$$
s^2 = \frac{Q-S^2/n}{n-1}, \qquad
h = \sqrt{252\cdot12}\,\frac{S/n}{s}.
$$

With at least one completed trade, the internal selection score is

$$
u = \left(50.5 + 4.95\,\mathrm{clip}(h,-10,10)\right)\min(1,T/8).
$$

A draw with no completed trades scores zero. An active constant path has undefined Sharpe. The [block implementation](../src/mfs/selection/blocks.py) rejects unresolved variance and expects complete blocks. The full controller also handles shorter histories and a partial final block. Tournament points were calculated separately.

Summing in blocks changes floating-point rounding. I compare scores to an absolute tolerance of $10^{-10}$. The [replay tests](../tests/test_replay.py) also compare the two implementations on constructed hourly paths.

## What came from the competition build

I extracted these components from S014, the build I ran on 29 December. The code calls the two-team policy S13 and the earlier three-team policy S12.

| Component | Original source | What changed for this repository |
| --- | --- | --- |
| [Message board](../src/mfs/collaboration/board.py) | `workspace/__init__.py`, `contracts.py`, `round.py` | Kept SQLite transactions, visibility rules, private replies and recovery. The caller supplies trusted roles and elapsed time. Removed provider launchers and single-team modes. |
| [Walk-forward tests](../src/mfs/validation/walk_forward.py) | `selection/ranking.py`, `round.py` | Kept the time splits, fits on past data, duplicate replay check and one-bar delay. Local callbacks replace private workers. The caller supplies the development history. |
| [Selection](../src/mfs/selection) | `selection/ranking.py`, `selection/votes.py` | Kept team places, duplicate checks, vetoes, scoring, tie breaks and the full-path bootstrap. Removed single-team policies. |
| [Offline replay](../experiments/reproduce_selection.py) | Written for this release | Uses recorded window scores and block totals. It runs without a model, a broker or the original strategies. |

[How one bot got picked](system.md) · [Check the research logs](evidence.md) · [Back to MFS](../README.md)
