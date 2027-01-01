# Why I split the research team

My first bot used recent history to choose among six trading rules. It beat a fixed baseline on my test markets. When I removed the markets with a repeating intraday pattern, the advantage disappeared.

I’d designed both the rules and the markets. What if the competition market had a pattern none of my six rules could capture?

I liked the way Lean, the theorem prover, separates the search for a proof from the job of checking it. I built the market clock, backtester and order runner in advance. The agents would write strategies once they saw the data. The checker could catch a bot using tomorrow’s news. It couldn’t tell me whether today’s pattern would last.

## Practice · Did one agent tell the other five?

I asked each researcher to post an opening hypothesis before reading the board. Once it posted, it could start working with anyone else.

All six reported the same relationship between opening news and returns. I lined up each report with the first time its author received a similar post from a peer.

![The final report appeared 149 seconds after the first. The first matching delivery came at 178 seconds.](../figures/practice.png)

The last author posted **29 seconds before** the first matching delivery. Six agents with similar instructions and the same history could agree without reading each other’s findings.

Later, one researcher posted four more features. I found them in the author’s code and in four other bots. One recipient used them only in the second half of the trading day. I wanted to keep that kind of revision possible.

## 17–20 December · What to do with six more researchers

After the first scored round I let the six researchers queue batches of backtests and expanded the shortlist from four to eight.

Once someone had a promising prediction, I wanted to pursue two questions at once. How much could we earn from it after costs? What did it still fail to explain? I doubled the team to twelve and assigned researchers to each question.

Did the different assignments produce different trades? I fixed a timing error in the opening news and replayed the 19 December bots. During intervals when all twelve held positions, **they were on the same side over 90% of the time**.

I tried changing how easily an early idea could spread. On 20 December seven researchers received findings by default. The other five had to ask. All twelve still had access to the same board.

After that round I replayed the eligible submissions on the history I’d held back for the finalists. Six programs would have made money there. All six had been ready early in the round. None had made the shortlist.

## 21–23 December · Starting from yesterday’s code

I was throwing away working programs twice. The shortlist dropped most of them after 52 minutes. When the next round opened, even the finalists were gone. Each agent started with a blank file.

I ran earlier finalists on later markets twice, once with a fresh fit and once by updating the bot’s old state through the new history. Positions matched in 35 of 36 comparisons across three markets. I gave the agents the code and had them refit it.

With twelve researchers competing for two slots to run quick checks, I cut the team back to six on 23 December. All six had the same catalogue of past strategies.

After the round I compared each author’s first submission with its highest-scoring version. **All six improved their backtest score. All six earned less on the recorded market.**

I opened the scores window by window. Every candidate had hit the ceiling in the first six of eight windows. The entire ranking depended on the other two.

Five of the first submissions used yesterday’s code unchanged. On replay they took the top five places by Sharpe. None had made the shortlist.

## 24–26 December · Following an idea across models

I’d handed everyone the same catalogue and asked them to improve their weakest window. With only two windows left to compete on, that gave them very similar problems to solve. I dropped both the catalogue and the instruction.

Six Claude Opus 5.6 researchers started from scratch for the next two rounds. I wondered what a second model would contribute if I gave it the same assignments.

On 26 December I paired each Opus role with a GPT-6.3 Astra researcher. In all six pairs, Astra posted more findings and Opus received more of its peers’ findings. A longer tool response alone could raise that second count, so I looked for an idea I could trace into code.

![An Astra researcher reports a news effect. An Opus researcher checks it against volatility. A second Astra researcher reads that implementation and repeats the test.](../figures/signal.png)

The first author flagged a small sample. The second checked whether changing volatility explained the result. The third agent’s log shows no delivery of the original posts. It does show the agent opening the second author’s source, repeating the test and adding the signal to the bot that traded.

I disabled just that signal and replayed the programs. It helped both Opus implementations I checked. In the selected bot, profit barely moved and Sharpe edged down.

The file the third agent opened was leading the board at the time. [Would it have opened the same file if I’d hidden the score?](experiments.md)

## 27–30 December · Splitting the board

With 24 researchers about to start, I didn’t want one early leader to set the agenda for everyone. I gave three teams of eight their own boards for 20 minutes, enough time for a first submission in the earlier rounds. Then I opened them for the remaining 32 minutes. I reserved two automatic shortlist places per team so each search would reach the hidden test.

All 24 opened code from another team after the merge. Yet the eight finalists’ returns on the hidden history still had an average pairwise correlation above 0.9. Separate boards couldn’t guarantee different trades.

For the last three rounds I kept all six Opus researchers and cut the Astra roster from eighteen to twelve. With two teams I could keep the full set of six Astra roles in each, add three Opus researchers and give each team three places. The coordinator kept two nominations.

## Did the changes help?

Mean per-round Sharpe rose from **0.49 in week one to 3.54 in week two** across the [14 scored rounds](../data/rounds.csv). The markets changed too. I ran the same build on 24 and 25 December. On their respective recordings, even the best bot from the 25th had a lower Sharpe than the median bot from the 24th.

I can’t isolate the effect of the redesign from those results. I could trace one decision all the way to the bot that traded. On 29 December the coordinator switched nominees after an edit that left every development score unchanged.

[How one bot got picked](system.md) · [Inspect the access logs](evidence.md) · [Back to MFS](../README.md)
