# When should the agents talk?

## Before practice · Six trading rules

I started with six rules and a program that picked between them. The program did well in my test markets. Then I removed the markets with a repeating intraday pattern and its advantage disappeared.

I borrowed an idea from Lean, the theorem prover. Let the search be as messy as it needs to be and keep the checker small. I wrote the market clock, backtester and order runner before the competition files arrived. The agents could write any strategy once they saw the data.

There’s a limit to the analogy. I could check which information a program used, what it traded and how much it paid in costs. I couldn’t check whether a pattern would survive the next market.

## Practice · Six researchers

In the practice round, six agents reported the same pattern in under three minutes. Did they find it six times, or did one find it and the others read the post?

![For each researcher, the time of its post precedes the first logged delivery of a matching post from a peer.](../figures/practice.png)

I matched each researcher’s first post to the first time the board returned a similar post by a peer. **All six had posted before the first matching delivery.** The shaded gap separates those events. All six had the same data, so agreement alone still said little about the strength of the signal.

Later, one researcher published an extension. I traced it through the board and the saved code into five of the six bots. The same group had both rediscovered an idea and built on someone else’s work. I asked each researcher to post its own hypothesis before reading anyone else’s work. After that, it could choose who to talk to.

## Rounds 1–4 · One board

In the first scored round, two places on the shortlist went to the highest scores and two to the coordinator’s picks. Parallel backtests let me expand it to eight. I also doubled the research group from six to twelve. In one round, seven saw shared findings by default and five could ask for them.

In round three, a bug delayed the opening headlines. I fixed the clock and replayed each researcher’s last bot. In the intervals when all twelve held positions, they took the same side over 90% of the time.

## Rounds 5–7 · A head start that backfired

I let the agents refit earlier programs on each new market. I also tried reserving shortlist places for strategies that held up when I delayed their orders by one bar. In round six, that route let the 18th-ranked bot through. It won the final test.

In round seven, all six researchers improved their starting bot’s backtest score. **All six revisions earned less than the originals** when I replayed them on that round’s recorded market. Every candidate had hit the score ceiling in six of eight test windows. The researchers had spent the hour competing on the remaining two.

## Rounds 8–10 · A fresh start

I removed the starter library from the agents’ workspace and went back to six researchers, each with a blank file. Then I put six GPT-6.3 Astra and six Claude Opus 5.6 researchers on one board. This time I could follow a single idea across models.

![A GPT-6.3 Astra researcher posted a pattern. A Claude Opus 5.6 researcher tested and implemented it. Another GPT-6.3 Astra researcher read that source and incorporated the finding in the selected program.](../figures/signal.png)

The first researcher flagged a small sample. The second checked whether volatility explained the pattern. The third read that implementation, repeated the test and used it in the bot that traded. I counted one discovery and two follow-ups.

## Rounds 11–14 · Private teams, then a shared board

I wanted room for rival ideas to develop before everyone could see a leader. I gave three teams of eight private boards for 20 minutes and two shortlist places each. The eight finalists still had an average pairwise return correlation above 0.9 on the hidden history. All three teams still saw the same market.

I tried two larger teams for the last three rounds. Each group of nine now had three places. The coordinator could still nominate two more. [One nominee won the final test from joint 40th.](system.md)

[Back to MFS](../README.md) · [What the model comparisons showed](experiments.md)
