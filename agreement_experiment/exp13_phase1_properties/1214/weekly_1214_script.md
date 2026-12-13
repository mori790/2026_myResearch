# Speaker Script — Weekly Report (December 2026): Breaking Ties Without a Leader

## 1. Title
Good afternoon. This week I continued the Phase 1 experiments. The topic is how LLM agents break a tie without a leader, and whether a rule works better when it is written in the prompt or when a program enforces it.

## 2. This Week at a Glance
The week had four steps. First, I took last meeting's feedback. Second, I surveyed two areas of related work: classical leaderless consensus and LLM agent agreement. Third, Experiment A sets the timeout from the actual completion times. Fourth, Experiment B tests a tie-breaking rule in three ways. The main finding: a tie rule written in the prompt fails, but the same rule enforced by a program always terminates.

## 3. Last Meeting: Feedback and This Week's Response
This table has the feedback from December 7 on the left and my response on the right. The timeout was too short, so Experiment A measures completion times and runs up to 30 rounds. I was asked to show related methods and my position, so I surveyed two areas. On intent and process, I compared the agents' logged reasons with what they actually did. On adapting consensus, Experiment B applies one rule in an advisory way and in an enforced way. Multiple use cases for Validity are not done yet; that is next week's work.

## 4. Background: Without a Leader, Something Must Break Ties
Paxos and Raft rely on a leader. Without a leader, a symmetric state such as five versus five has to be broken somehow, and classical algorithms use randomness. Ben-Or flips a coin and terminates with probability one. In 3-Majority dynamics, each agent looks at three random agents, and the convergence time is set by the largest initial group. Snowball samples k agents, so the cost per agent does not depend on n. In our setting, the LLM itself decides. Last week, with a 5-5 split, the agents froze. So the question is: can an LLM replace the coin?

## 5. Related Work: Where This Work Stands
Rows are properties, columns are works, and a check means the work has that property. Debate and voting studies aim at a correct answer, not at agreement. Berdoz and Anand are the closest: both are leaderless and both find that the main failure is not terminating. Anand also shows that a prompt-only rule fails while a program filter succeeds, and that more rounds do not help. Aegean uses a leader. No work studies how a tie is broken, and that is my position.

## 6. Methods: Model and Environment
This is the setup. Ten robots choose a rendezvous point A, B, or C, and each robot has one private fact. The rule is to decide when seven of ten propose the same option. Each round, the program builds one prompt per robot from its fact, its own log, and the messages from the previous round. It then calls Claude Haiku ten times in parallel. The LLM keeps no state; the program keeps each robot's log separately, so there is no shared memory. The environment is at the bottom: Ubuntu, 2 vCPUs, 7 GB of memory, Python 3.13, and the Claude Code CLI.

## 7. Methods: Two Experiments
Experiment A asks when runs end and whether the timeout cuts them short. I used the 5-5-0 and 4-3-3 splits with a limit of 30 rounds, plus all earlier runs, 46 in total. As baselines, I simulated plain programs: 3-Majority, majority with a coin, and no update. Experiment B asks whether a tie rule ends the freeze and whether it matters who applies it. It uses the hardest split, 5-5-0, with 10 runs per condition and the same seeds across conditions.

## 8. Methods: Three Ways to Apply the Same Tie Rule
The rule is: if no option has seven and two options are tied for the most, pick one of the tied options at random. In Advisory, the rule is in the prompt and the LLM must make the random choice itself. In Coin, the rule is in the prompt and the program gives each robot a private coin, heads or tails; the LLM still applies the rule. In Enforced, the rule is not in the prompt; the program flips the coin and overwrites the proposal. Unlike last week's rule, this one uses only the previous round, which every robot can see.

## 9. Results A: Runs End by Round 5, or They Never End
The x-axis is the round in which the last robot decided, and the y-axis is the number of runs. Of 46 runs, 21 terminated, all of them by round 5. With 30 rounds, the 5-5-0 runs never ended: not one of 900 robot decisions changed the proposal. So these failures are real deadlocks, not a short timeout. I keep the limit at 10 rounds, twice the observed maximum.

## 10. Results B1: Only the Enforced Rule Always Terminates
Each bar is the number of runs that terminated, out of 10. With no rule, zero. Advisory: three. Coin: five. Enforced: all ten. A plain 3-Majority program also always terminates. The difference between enforced and coin is significant at p = 0.03, and between enforced and advisory at p = 0.003. Safety, meaning agreement, validity, and integrity, held in all 30 runs.

## 11. Results B2: Asked to Choose "at Random", the LLM Does Not
This shows the share of robots that switched at a tie. A fair random choice gives about 50 percent: the dashed line. In Advisory, 297 of 310 robots switched, which is 96 percent, and 300 reasons say "chosen at random". Their words do not match their behaviour. The result is a near swap: five-five becomes five-five again, or six-four. With the program's coin, the switch rate is 52 percent, and robots followed the coin every time. So randomness works when the program supplies it.

## 12. Results B3: A Written Rule Stops Agents Outside Its Scope
This is a different state: no tie, but nobody at seven, for example six versus four. The bars show the share of minority robots that moved to the leader. Without a tie rule in the prompt, about half moved: 69 of 139. With the tie rule in the prompt, only 2 of 422. A typical reason is: "there is no tie, so the tie rule does not apply; I keep C." That is why all stuck coin runs ended at six-four.

## 13. Discussion: What We Can and Cannot Say
What we can say: an LLM cannot replace the coin; it claims randomness but acts the same way as the others. Second, a partial written rule is read as complete. The agents stop filling the gap in a goal-directed way, and a new deadlock appears just outside the rule. Third, enforcing the rule restores termination, which agrees with Anand's program filter. What we cannot say yet: whether a complete written rule would also work; whether this generalizes beyond Haiku, ten agents, and one split; the "no rule" group in Results B3 mixes different splits; and the reasons are self-reports, so they may not show the real cause.

## 14. Next Week
Next week I will do three things. First, a complete rule that also covers six-four, compared in advisory and enforced form. Second, classify the logged reasons for switching, to discuss intent. Third, draft two or three use cases and Validity definitions.

## 15. Question List
I have four questions. First, in the enforced condition the program makes the random choice. Is this still agreement among LLM agents, and where should the line be? Second, should my proposed method be a complete written rule or an enforcement layer? Third, before the midterm, should I test another model family, or more splits and agent counts with Haiku? Fourth, is comparing the logged reasons with behaviour enough to discuss intent? Thank you.
