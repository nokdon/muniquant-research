# MFS · Multi-agent trading research

I entered the 2026 Munich Quant Championship solo. Each round gave me an hour to build a trading bot for a market I’d never seen.

I built a Python controller that ran **up to 24 research agents in parallel**. They had 52 minutes to study prices and news, write strategies and test each other’s ideas. The controller then evaluated eight finalists on history I’d kept hidden and picked one to trade in the simulator.

In the practice round, six researchers reported the same news pattern before any of them received a matching post from a peer. Later, one researcher shared an extension that made it into five bots.

## Whose code would you open first?

I used backtest scores to shortlist bots. By putting those scores on the message board, was I also deciding which ideas got a second look?

On 26 December an agent picked up a signal from a colleague’s program. The author had posted a test of the idea and was leading the board. I wanted to leave the evidence in place and hide the score.

I took tasks from six archived rounds and ran 40 pairs of ten-minute sessions with GPT-6.3 Astra and Claude Opus 5.6. I kept the model, starting bot, discussion and shuffled list of programs fixed within each pair. Only one session showed the scores.

![With scores visible the agent opened the leader first in 39 of 40 sessions. With scores hidden it did so in four.](figures/attention.png)

Agents opened the leader first **39 times with scores visible and four times with scores hidden**. In all four, the shuffle had put the leader in row one.

I went back through the logs. With scores hidden, **32 of the 33 agents who opened a file started at row one**.

[What made it into the final bots?](research/experiments.md)

## Two teams, then one board

Hiding the scores would still leave every researcher looking at the same first row. In the last three rounds I gave each team its own board, scores included. After 20 minutes I opened both boards so the teams could test each other’s ideas.

![On 29 December, 14 of 18 researchers opened code from the other team after the boards merged.](figures/network.png)

*Each dot is a researcher. A line means one opened the other’s code. [Explore both layouts minute by minute](explorer.html).*

At minute 52, a single ranking could still have shut one team out of the final test. I reserved three spots for each team and gave the coordinator two nominations. On 29 December those two picks finished first and last on the hidden history.

[How the teams evolved](research/evolution.md) · [How one bot got picked](research/system.md)

## Run it locally

I extracted the [message board](src/mfs/collaboration/board.py), [walk-forward tests](src/mfs/validation/walk_forward.py) and [selector](src/mfs/selection) from the 29 December build.

```sh
python3 experiments/analyse.py
python3 experiments/reproduce_selection.py
```

The first script checks the [published observations](research/evidence.md) with Python 3.10+. The second needs NumPy and [replays the selection](research/reproduction.md) from 130 scored programs and two recorded nominations. Both run offline.
