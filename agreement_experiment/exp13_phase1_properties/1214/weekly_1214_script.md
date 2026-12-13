# Speaker Script — Weekly Report (December 2026): Breaking Ties Without a Leader

## 1. Title
Good afternoon. This week I continued the Phase 1 experiments. The topic is how LLM agents break a tie without a leader, and whether a rule works better when it is written in the prompt or when a program enforces it.

## 2. This Week: From Last Feedback to Findings
This table is the whole week on one slide. Each row is one piece of feedback from December 7. The left column is the feedback, the middle column is what I did, and the right column is what I found. First, the timeout was too short. Experiment A measured the completion times with up to 30 rounds: runs end by round 5, or they never end. Second, I surveyed related work, and no work studies how ties are broken. Third, Experiment B applied one tie rule in an advisory way and in an enforced way. With the rule written in the prompt, only 3 to 5 of 10 runs ended; with the rule enforced, all 10 ended. Fourth, on intent, the robots say they chose at random, but they do not act randomly. Validity use cases are next week's work.

## 3. Background: Without a Leader, Something Must Break Ties
Paxos and Raft rely on a leader. Without a leader, a symmetric state such as five versus five has to be broken somehow, and classical algorithms use randomness. Ben-Or flips a coin and terminates with probability one. In 3-Majority dynamics, each agent looks at three random agents, and the convergence time is set by the largest initial group. Snowball samples k agents, so the cost per agent does not depend on n. In our setting, the LLM itself decides. Last week, with a 5-5 split, the agents froze. So the question is: can an LLM replace the coin?

## 4. Related Work: Where This Work Stands
Rows are properties, columns are works, and a check means the work has that property. Debate and voting studies aim at a correct answer, not at agreement. Berdoz and Anand are the closest: both are leaderless and both find that the main failure is not terminating. Anand also shows that a prompt-only rule fails while a program filter succeeds, and that more rounds do not help. Aegean uses a leader. No work studies how a tie is broken, and that is my position.

## 5. Methods: Model and Environment
This is the setup. Ten robots choose a rendezvous point A, B, or C, and each robot has one private fact. The rule is to decide when seven of ten propose the same option. Each round, the program builds one prompt per robot from its fact, its own log, and the messages from the previous round. It then calls Claude Haiku ten times in parallel. The LLM keeps no state; the program keeps each robot's log separately, so there is no shared memory. The environment is at the bottom: Ubuntu, 2 vCPUs, 7 GB of memory, Python 3.13, and the Claude Code CLI.

## 6. Methods: Two Experiments
Experiment A asks whether the timeout cuts runs short. I used the 5-5-0 and 4-3-3 splits with up to 30 rounds, plus all 46 earlier runs. As baselines, I ran the same start with plain programs: 3-Majority, majority with a coin, and no update. Experiment B uses the hardest split, 5-5-0, with 10 runs per condition and the same seeds. The rule is: if no option has seven and two are tied for the most, pick one of the tied options at random. In the table, each row is a condition. In Advisory, the rule is in the prompt and the LLM makes the random choice. In Coin, the rule is in the prompt and the program gives each robot a private coin. In Enforced, the rule is not in the prompt, and the program flips the coin and overwrites the proposal.

## 7. Results A: Runs End by Round 5, or They Never End
The x-axis is the round in which the last robot decided, and the y-axis is the number of runs. Of 46 runs, 21 terminated, all of them by round 5. With 30 rounds, the 5-5-0 runs never ended: not one of 900 robot decisions changed the proposal. So these failures are real deadlocks, not a short timeout. I keep the limit at 10 rounds, twice the observed maximum.

## 8. Results B1: Only the Enforced Rule Always Terminates
Each bar is the number of runs that terminated, out of 10. With no rule, zero. Advisory: three. Coin: five. Enforced: all ten. A plain 3-Majority program also always terminates. The difference between enforced and coin is significant at p = 0.03, and between enforced and advisory at p = 0.003. Safety, meaning agreement, validity, and integrity, held in all 30 runs.

## 9. Results B2: Why the Written Rule Fails — Two Failure Modes
The written rule fails in two ways. The left chart is the moment of a five-five tie: the share of robots that switched. A fair coin gives 50 percent, the dashed line. In Advisory, 96 percent switched, 297 of 310, and 300 reasons say "random". They claim randomness but all move the same way, so five-five just swaps. With the program's coin, it is 52 percent. The right chart is a different state: no tie, but nobody at seven, such as six-four. It shows the share of minority robots that moved to the leader. Without a tie rule, about half moved. With the tie rule written in the prompt, only 2 of 422 moved. Their reason is: "there is no tie, so the rule does not apply." So the stuck runs end at six-four.

## 10. Discussion: What We Can and Cannot Say
What we can say: an LLM cannot replace the coin; it claims randomness but acts the same way as the others. Second, a partial written rule is read as complete. The agents stop filling the gap in a goal-directed way, and a new deadlock appears just outside the rule. Third, enforcing the rule restores termination, which agrees with Anand's program filter. What we cannot say yet: whether a complete written rule would also work; whether this generalizes beyond Haiku, ten agents, and one split; the "no rule" group in Results B2 (2) mixes different splits; and the reasons are self-reports, so they may not show the real cause.

## 11. Next Week and Questions
Next week I will do three things: a complete rule that also covers six-four, compared in advisory and enforced form; a classification of the logged reasons for switching; and a draft of two or three use cases for Validity. I have four questions. First, in the enforced condition the program makes the random choice. Is this still agreement among LLM agents? Second, should my proposed method be a complete written rule or an enforcement layer? Third, before the midterm, should I test another model family, or more splits and agent counts with Haiku? Fourth, is comparing the logged reasons with behaviour enough to discuss intent? Thank you.
