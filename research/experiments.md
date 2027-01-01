# What did the leaderboard change?

On 26 December I traced a [news signal](evolution.md) into the bot that traded. Its author had opened a colleague’s program just after that colleague checked whether the effect survived a change in volatility. The program was also leading the board.

The log told me which file the agent opened. To isolate the effect of the score, I had to give another agent the same choice.

## The same list, with one column blank

I reconstructed 30 moments in six rounds where a researcher had a working bot and had yet to open a peer’s source. I froze the discussion and the programs at that point. Nobody else could reply or submit more code.

For each case, two fresh sessions of the same model got the same brief, starting bot and ten minutes to improve it. Both saw the same shuffled list of anonymous programs. One saw the real peer scores. The other saw blank cells. I randomised which session ran first.

Before the study I decided to count how often the first file opened belonged to the leader. I counted a session with no successful read as a miss. Running a peer’s program without opening its code was a separate action.

Look at [task 3](../data/opening_choices.csv). The leader was in row 18. Both GPT-6.3 Astra and Claude Opus 5.6 started there with scores visible. Both started at row one when I hid them.

I ran Astra on all 30 tasks and Opus on ten of them. The [figure](../README.md) pools the pilot, main study and replication. In the main study alone, Astra opened the leader first in 19 of 20 sessions with scores and two of 20 without.

I checked row position only after seeing the results. Whenever the leader was below row one and I hid the scores, nobody opened it first.

## How much survived the edits?

In five of the 20 main sessions with scores visible, the researcher explicitly copied the leader. I could trace the copy into just two final submissions. Version history misses ideas rewritten by hand.

I replayed each pair’s submissions on the recorded market. Showing scores steered the first read quite reliably. Its effect on profit was harder to call. The bot built with scores visible earned more in 12 of the 20 pairs, yet a few large losses pulled the mean difference below zero.

## Could I use the scores to pick a model?

I could also compare the two models by holding score visibility fixed. Each shared task gave me two comparisons, one with the column visible and one with it hidden.

| Which bot came out ahead? | GPT-6.3 Astra | Claude Opus 5.6 |
| --- | ---: | ---: |
| On the development score the agent could optimise | 20 | 0 |
| On profit after costs in the recorded market | 7 | 13 |

I’d have picked Astra every time from the backtests alone. I’d also be wary of taking the replay results as a model ranking. There were only [ten shared tasks](../data/matched_sessions.csv). Opus waited longer for validation in the replication, and two Opus sessions ended with the starting bot.

## Could a team learn the weeks I used to judge it?

The development and trading periods came from different dates. A change in the market could explain why a gain disappeared. I wanted to check for the same problem within a single period.

In a separate pilot, two teams of three Astra agents started from the same training history. I paired adjacent validation weeks and randomly assigned one week of each pair to each team. A team saw aggregate results only on its own weeks.

I saved each team’s baseline before feedback at minute 10 and its choice at minute 50. Then I scored [both versions on both sets of weeks](../data/feedback.csv).

Both teams improved on the hidden weeks. **Each made its larger gain on the weeks it could query**, even though those were opposite halves of the same period.

That’s consistent with the teams adapting to the feedback. Both also had another 40 minutes to work. I had no group searching for the same length of time without feedback, so I couldn’t isolate its contribution to the gains on hidden weeks.

[How I kept the final test separate](system.md) · [Check the counts](evidence.md) · [Back to MFS](../README.md)
