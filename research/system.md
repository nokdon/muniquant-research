# How one bot got picked

On 29 December the strategy that traded was tied for 40th in development. I had eight places on the shortlist. Here’s how it got one.

![Two teams study the same history, then exchange code and results. The controller freezes the shortlist at minute 52 and runs the final test.](../figures/pipeline.png)

## Start · What the agents could see

I put prices and news on the same clock. A story published after Friday’s close could first affect a trade once the feed had delivered it and the market was open again. I kept the last 170 trading days of history out of every research tool.

The 24 agents that day included 18 researchers, two reviewers, a coordinator and three support roles. Each team had seven researchers free to pursue any idea. An eighth looked for variables that worked only in combination. The ninth tried to infer the market’s rules and devise a test that could prove that explanation wrong.

## Research · From an idea to a program

Each agent had a private Python workspace. It could probe a hypothesis, save a version and queue a full backtest while it worked on the next one. My controller saved the source, settings and seed. A failed rewrite couldn’t erase a working submission.

| Function | What the researcher wrote |
| --- | --- |
| `fit(history)` | Learn from the available history and store the state needed to trade. |
| `on_bar(observation)` | Update the state as prices and news arrive. |
| `target_position(account)` | Choose how many lots to hold. |

For each test I fitted the strategy on the history available at that point, then traded the next window. I moved the cutoff forward and repeated the process, charging costs on each change in position. A second pass delayed every order by one bar.

![The training history grows at each test. The final block stays hidden until the shortlist is fixed.](../figures/windows.png)

The data engineer handled unfamiliar file formats. A field engineer could repair a broken submission and send it back through validation. The director took over unresolved incidents.

## Minute 20 · Peer review

The boards opened. Researchers could inspect the other team’s programs, rerun them and send back a counterexample. Each team’s reviewer switched sides. A veto required agreement between the reviewer and the coordinator.

## Minute 52 · Eight finalists

Each team got three places for its best distinct versions. The coordinator could nominate two more from anywhere in the archive. The controller filled unused places by score and froze the list before opening the hidden history.

![Development rank on the left and holdout rank on the right. A nominee tied for 40th won. The other nominee came last.](../figures/shortlist.svg)

I ran each finalist once on the hidden history. Then I resampled five-day blocks of returns and trade counts, drawing the same blocks for every bot. This **paired block bootstrap** let me compare them in samples where a particularly good week might repeat or disappear.

In each sample I calculated Sharpe after costs and penalised too few trades. The highest average score won. The coordinator’s two picks finished first and last. The development leader came seventh.

[Reproduce the shortlist and all eight final scores](reproduction.md) from the published summaries.

## Market open · Python takes over

The selected program traded without model calls. The runner checked the account, sized each order and recorded fills. When the bot asked for nine lots under a five-lot order limit, the runner bought five, checked the fill and bought the remaining four on the next update.

[Back to MFS](../README.md) · [The score experiment](experiments.md)
