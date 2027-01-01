# How one bot got picked

On 29 December the coordinator replaced one of its nominees. I pulled up the backtests for the two versions, `V076` and `V066`. All [nine window scores](../data/selection/development.csv) matched, down to the last decimal.

The difference was what the bots would do if the news feed went quiet.

![Two teams start with the same prices and news, share their work after 20 minutes and send eight programs to a sealed test. One trades in the simulator.](../figures/pipeline.png)

## Before the first backtest

I kept the last 170 trading days of the supplied history out of the research tools. This was my holdout. The simulator would open on a further stretch of unseen market after the hour was up.

I assigned one agent to align prices and news on the same clock. A story published overnight could affect an order only once the feed had delivered it and the market was open.

I split 18 researchers between two teams. In each, seven could pursue any idea, one looked for variables that mattered only in combination, and one tried to infer the market’s rules.

Each researcher wrote three Python functions in a private workspace. `fit(history)` learned from past observations, `on_bar(observation)` updated the bot’s state and `target_position(account)` chose how many lots to hold.

In the previous round I kept finding programs that always asked for zero lots. The quick data preview showed only a few rows, but inside `fit` an agent could inspect the entire development history. Writing a dummy bot was a convenient way to ask a question about the data.

On 29 December the agents could use a new tool, `explore`, to run that analysis directly. An extra worker could start interactive jobs even when all three validators were busy. Researchers went from hundreds of those zero-position probes to four.

## Testing a submission

The controller saved the source, settings and seed together. Researchers could submit a version and work on the next one without risking a working bot.

For each [walk-forward test](../src/mfs/validation/walk_forward.py) I fitted the bot on the history available at the cutoff and traded the next window, charging costs on every position change. Then I advanced the cutoff and fitted it again.

![The final three development windows. Each fit uses only earlier history. The holdout and competition market follow all nine tests.](../figures/windows.png)

The mean of nine scores determined the development ranking. A second pass delayed every order by one bar to check how much the strategy depended on timing.

## Minute 20 · The boards open

The [access rules](../src/mfs/collaboration/access.py) now let researchers inspect the other team’s submissions. Each reviewer began checking the other side’s code. Excluding a version required the [coordinator and a reviewer to agree on the evidence](../src/mfs/selection/votes.py).

Two nominations gave the coordinator room to consider a risk that the average score might hide. That day, several leaders depended on one news pattern. It had nearly disappeared in the latest window. One author proposed reducing exposure as the evidence weakened. Another proposed leaving the trade out altogether. The coordinator provisionally nominated both.

## Minute 30 · Same scores, different code

The first nominee, `V076`, treated the absence of a particular headline as information. The field engineer checked the feed code and found that it silently discarded malformed messages. If the entire batch was empty, the bot could mistake a data problem for a trading signal.

A reviewer flagged the affected versions on the board. The author submitted `V066`, which skipped that trade on an empty feed. The coordinator read the revision, checked that the two versions had taken identical positions throughout the development tests and switched the nomination.

At that point `V066` was tied for 17th. As other submissions finished validation, it slipped to joint 40th without its score changing.

## Minute 52 · The shortlist freezes

The [selector](../src/mfs/selection/shortlist.py) took the three highest-scoring distinct programs from each team. The coordinator’s final picks, `V066` and `V010`, filled the last two places. Only then did the controller open the holdout.

I wanted to know how much the ranking depended on a handful of good weeks. I ran each finalist once and split its returns and trade counts into five-day blocks. I sampled weeks with replacement. If an unusually profitable week came up twice, every bot faced it twice.

The controller chose the highest average score over 1,000 draws. Each score used Sharpe after costs and penalised too few trades.

![V066 won the holdout, V010 finished last and the development leader V041 placed seventh.](../figures/shortlist.svg)

**V066 won.** The other nominee finished last and the development leader came seventh. I can trace how the fix got `V066` nominated. I can’t tell whether it improved the holdout result because `V076` never ran on those weeks.

## Market open

The selected Python program traded without model calls. At one point it requested nine lots under a five-lot order limit. The runner bought five, checked the fill and bought the remaining four on the next update.

[Replay the eight-way decision](reproduction.md) · [How the teams evolved](evolution.md) · [Back to MFS](../README.md)
