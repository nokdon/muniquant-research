# What did the agents learn from each other?

A high score made a program easy to find. I wanted to know what the agents would read if I took the scores away.

## I hid one column

I built 30 tasks from six archived rounds. Each agent had ten minutes, a starting strategy and a shuffled list of anonymous programs. I ran all 30 tasks twice with GPT-6.3 Astra and repeated ten pairs with Claude Opus 5.6. Within each pair the model, code, list order and tools stayed the same. I showed backtest scores in one session and hid them in the other.

![In 40 pairs, agents opened the highest-scoring program first 39 times with scores and four times without. In those four cases the leader occupied row one.](../figures/attention.png)

Each column is a pair. The pale bands mark the four cases where the leader happened to occupy the first row.

With scores visible, agents opened the leader first in **39 of 40** sessions. Without scores, they did it **four times**. All four were in the shaded columns.

The surprise was what replaced the scores. Of the 33 agents that opened a peer’s code with scores hidden, **32 started at row one**. I noticed this while reviewing the logs. Hiding the scores had left another cue in plain sight.

How far did that influence travel? In the main study’s 20 Astra sessions with scores visible, five agents explicitly copied the leader’s code. Only two final versions still descended from that copy. The version history can miss ideas rewritten by hand.

## GPT-6.3 Astra and Claude Opus 5.6

In the shared-board round, I gave both models the same six research roles. Astra posted more findings in every role pair. Opus received more distinct findings from peers in every pair. A board entry counted as received when a tool returned it to the agent. I could see that exchange even when it left no trace in the code.

In the score experiment, ten tasks had runs from both models. Two score settings per task gave me 20 matched comparisons.

| What I counted | GPT-6.3 Astra | Claude Opus 5.6 |
| --- | ---: | ---: |
| Sessions that directly replayed a peer’s program | 0 | 10 |
| Higher development score | 20 | 0 |
| Higher profit on the recorded market | 7 | 13 |

If I’d judged the models by the score my agents saw, I’d have picked Astra every time. Its advantage carried over to only seven replays. These are ten reused tasks, and two Opus sessions fell back to the starting bot. I wouldn’t use this sample to rank the models.

## Could the agents learn the test?

I split the development weeks in two and gave two groups of three GPT-6.3 Astra agents the same research history. Each group could see evaluation results on a different half. I saved their choices at minutes 10 and 50 and scored both snapshots on both halves.

Both groups improved on the hidden weeks, but each improved much more on its own visible weeks. That gap gave me a reason to keep the final test sealed. The pilot leaves open how much of the gain came from simply having another 40 minutes to search.

[Back to MFS](../README.md) · [Reproduce the counts](evidence.md)
