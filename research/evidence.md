# Follow the code reads

Open [explorer.html](../explorer.html) locally to inspect two rounds minute by minute. Or run the following command from the repository root to reproduce the counts in the research notes. The explorer works offline. The count script uses the Python standard library.

```sh
python3 experiments/analyse.py
```

## Two layouts

| Challenge | Researchers | Cross-team reads, minutes 1–20 | Cross-team reads, minutes 21–52 | Readers who crossed teams |
| --- | ---: | ---: | ---: | ---: |
| 27 Dec | 3 teams of 8 | 0 | 125 | 24 of 24 |
| 29 Dec | 2 teams of 9 | 0 | 70 | 14 of 18 |

These were different markets. A read shows access to code. Establishing that an agent used an idea also took a review of messages and later revisions.

## What’s in the files

- [Three teams](../data/three_rooms.csv) and [two teams](../data/two_rooms.csv) contain one row per successful request for another researcher’s source before the shortlist froze. I matched the requested version to its saved author. The letter identifies the team. In each team the first six researchers used GPT-6.3 Astra and the rest used Claude Opus 5.6. Minutes start at 1. Repeated reads count separately in the table. The diagrams draw each pair once per panel, in either direction.
- [Practice](../data/practice.csv) gives elapsed seconds from the first report of one pattern. The second timestamp is each author’s first logged receipt of a peer’s post about that pattern.
- [Shared board](../data/model_roles.csv) compares four open research roles and two specialist roles. Deliveries count distinct public findings returned per recipient, excluding their own. An agent can open the same program more than once.
- [First choices](../data/opening_choices.csv) has one row per task and model. The program list stayed in the same shuffled order across the pair. The ten tasks that appear twice have one pair per model. A blank means no successful peer code read. Direct replay requests are a separate operation. The row-one observation came after I inspected the data.
- [Matched sessions](../data/matched_sessions.csv) covers the ten shared tasks in both score settings. A replay flag records a direct request to run a peer’s program. A fallback means the starting program stood as the final submission. Each comparison concerns one recorded market.
- [Feedback pilot](../data/feedback.csv) contains raw Sharpe for two snapshots of each group’s choice. Group A saw scores on the weeks hidden from Group B and vice versa. These are development tests, separate from the competition results.
- [Scored rounds](../data/rounds.csv) give the displayed, rounded Sharpe for each date. The two weekly means give every round equal weight.
- [Selection inputs](../data/selection) contain the window scores and block totals for the [29 December replay](reproduction.md).

[The analysis script](../experiments/analyse.py) works from the derived observations. The trading programs, prompts, market archives and original agent logs stay private. The tables reproduce the counts, while the case studies also draw on my review of the private records.

[Back to MFS](../README.md) · [Read the experiments](experiments.md)
