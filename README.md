# MFS · Multi-agent trading research

I entered the Munich Quant Championship solo. Each round gave me one hour to turn prices and news from an unfamiliar market into a trading bot.

I built a Python controller for an autonomous team of up to **24 LLM researchers**. They wrote trading strategies, backtested them and reviewed each other’s code in parallel. The controller tested the finalists on unseen data and picked one bot to trade in the simulator.

**When should the agents talk?** In the practice round, six researchers reported the same pattern before any of them saw a similar post. Later, one agent’s extension made it into five bots.

For the last three rounds I split the researchers into two teams. Each had a private board for 20 minutes. Then I let them compare notes.

![On 29 December, 18 researchers started in two groups. Once the boards opened, 14 read code from the other team.](figures/network.png)

*Each dot is a researcher. A line means one opened the other’s code. Both panels come from the access logs.*

[How the teams evolved](research/evolution.md) · [The selection pipeline](research/system.md) · [GPT-6.3 Astra, Claude Opus 5.6 and backtest scores](research/experiments.md) · [Explore the logs](research/evidence.md)

Across [14 scored simulations](data/rounds.csv), mean per-round Sharpe rose from **0.49** in the first week to **3.54** in the second. The markets changed too.

## Reproduce the experiments

On 29 December, a bot tied for **40th out of 130** in development won the final test. The backtest leader finished seventh. You can reconstruct how both made the shortlist and follow all eight finalists through the same 1,000 bootstrap draws.

```sh
python3 experiments/analyse.py
python3 experiments/reproduce_selection.py
```

The first command needs only Python 3.10+. The second also needs NumPy. Both run offline. Open [explorer.html](explorer.html) locally to follow the agents’ code reads minute by minute.

## Inside the controller

| Question | Implementation |
| --- | --- |
| What could a researcher see before the boards opened? | [SQLite board](src/mfs/collaboration/board.py) · [Access rules](src/mfs/collaboration/access.py) |
| Could a strategy see the window it would trade? | [Walk-forward evaluation](src/mfs/validation/walk_forward.py) |
| How did a nominee get past the leaders? | [Team quotas and nominations](src/mfs/selection/shortlist.py) · [Reviewer votes](src/mfs/selection/votes.py) |
| How did every bot get the same sampled weeks? | [Paired block bootstrap](src/mfs/selection/bootstrap.py) · [Replay from block totals](src/mfs/selection/blocks.py) |

I extracted these components from S014, the build I ran on 29 December. The [replay notes](research/reproduction.md) explain the changes and which results can be checked from the public data.

Run the [test suite](tests) from the repository root in a virtual environment.

```sh
python3 -m pip install .
python3 -m unittest discover -s tests
```
