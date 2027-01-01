# Reading the research logs

Open [explorer.html](../explorer.html) locally and select **29 Dec · Two teams**. Move the clock from minute 20 to minute 21 and select **B7**. The first cross-team link is easy to miss in the full graph.

In the [source requests](../data/two_rooms.csv), B7 opens A7’s code twice. A9 then opens B7’s. The graph draws one line per pair, even if a researcher makes several requests. A line alone can’t tell you which way an idea travelled.

## Check the observations

Run this from the repository root with Python 3.10 or later. It reads the published tables using only the standard library.

```sh
python3 experiments/analyse.py
```

| To check | Start with | What to look for |
| --- | --- | --- |
| Could a matching post have reached any author before all six reported the practice signal? | [Practice](../data/practice.csv) | Compare the latest post with the earliest delivery. Both clocks start at the first report. |
| Did the teams exchange code once they could? | [27 December](../data/three_rooms.csv) and [29 December](../data/two_rooms.csv) | Compare the first letter of the reader and author IDs. Count each reader once after minute 20. |
| Which model posted more in the same role? | [Matched roles](../data/model_roles.csv) | Pair rows by role. A delivery means the board returned a peer’s finding to an agent. |
| Did the agent open the leader first? | [Opening choices](../data/opening_choices.csv) | Compare each first read with the leader’s row. A blank means no code opened. |
| Did the backtest and recorded market favour the same model? | [Matched sessions](../data/matched_sessions.csv) | Match both the task and the score setting. A fallback kept the starting program. |
| Did gains carry over to hidden weeks? | [Feedback pilot](../data/feedback.csv) | Subtract minute 10 from minute 50 within each team and each set of weeks. The teams saw opposite halves. |

The network files cover successful requests for another researcher’s source up to the freeze. I matched each version to its author. Within each team, researchers 1–6 used GPT-6.3 Astra and the others used Claude Opus 5.6. Selecting a dot shows incoming and outgoing requests separately.

## Where the public record ends

The [analysis script](../experiments/analyse.py) also averages the [14 reported Sharpe ratios](../data/rounds.csv) in two groups of seven, weighting each round equally.

I used the original messages, version histories and market replays to trace copies and edits, compare the six revisions on 23 December, check how showing scores affected profit and reconstruct the nomination change on 29 December. Those records stay private, along with the trading strategies and prompts.

For the final selection I could publish enough to check the decision itself. The [replay](reproduction.md) starts from the scores and nominations recorded before anyone opened the holdout.

[Back to MFS](../README.md) · [The leaderboard experiment](experiments.md)
