# Weekly Report Script (English)

Speak slowly. About 40–60 seconds per slide.

## 1. Title
Today I will report on defining and testing the Phase 1 properties of agreement among LLM agents.

## 2. This Week at a Glance
This is the flow of this week. I defined the properties of Phase 1, which is the agreement phase. I tested them in 58 runs with five to ten agents. The main finding is that safety always held, but termination often failed. This week I focus only on Phase 1. Phase 2, where agents act on the agreement, comes later.

## 3. Introduction
Classical consensus has three properties: Agreement, Validity, and Termination. However, LLM agent studies measure them only operationally. In the table, each row is one line of work: the middle column shows what it found, and the right column shows its relation to my work. Berdoz et al. show that LLM agents often fail to finish agreement; I add formal properties and a decision event. De Marzo et al. show that LLM agents follow the majority; this explains how my agents converge. Ben-Or's protocol uses a random coin to break ties; this is what my agents lack. So my motivation is to define the properties so that we can measure them, and then find where they break.

## 4. Proposed Definitions
These are the four properties I defined. Each row is one property, with its definition and its type. P1 Agreement: no two agents decide different values. P2 Validity: a decided value was some agent's initial proposal. P3 Termination: every agent decides within T rounds. These three are classical. (click) I added P4 Integrity: an agent decides at most once and never changes it. This is implicit in classical consensus, but an LLM agent may change its mind after deciding, so I made it explicit.

## 5. Methods: How One Run Works
This diagram shows one run. First, each robot gets one private fact, a reason for A, B, or C. In round zero, each robot makes its first proposal. Then, in each round, a robot reads the others' last proposals and sends its own proposal. If at least seven of the ten proposals are the same, the robot writes "DECIDE" in its own log. If not, it goes to the next round. The run stops when all robots have decided, or when round ten is reached. The LLM does the proposing and deciding. A program gives the facts, delivers the messages, and keeps the logs.

## 6. Methods: The Prompt Each Robot Receives
This is the actual prompt that robot R1 received in round two. At the top is the system prompt. Then come the options, its private fact, the rule in yellow, its own log, and the messages from the previous round. Please look at the yellow part. The rule says only when to decide: if seven or more robots propose the same option. It does not say how to change a proposal. This point is important for the results.

## 7. Methods: The Code That Builds the Prompt
This is the Python function that builds that prompt. The same text is given to every robot; only the private fact, the log, and the received messages change. The full code and all run logs are on GitHub.

## 8. Methods: Experiment Setup
This table shows the setup. The first row is the system model: agents work in synchronous rounds, there is no shared memory, and each agent has only its own log. A decision is the first time an agent writes "DECIDE v" in its own log. For now, all agents are treated as correct. The task is for robots to choose one rendezvous point from A, B, and C. Each robot has one private fact that favors one option, for example, "B has a charger." The rule in the prompt is: decide when at least two thirds of the proposals are the same, which is seven out of ten. I varied the number of agents, the initial split, and whether a tie-break rule is given. In total I ran 58 runs, each up to ten rounds. The model is Claude Haiku through the Claude Code command-line tool. All runs use advisory mode, where the rule is written only in the prompt.

## 9. Results 1
This graph shows, for each property, the percentage of runs where it held. Higher is better. Agreement, Validity, and Integrity held in all 58 runs. Termination held in only 28 of 58 runs, which is 48 percent. Note that Integrity was never really tested: no conflicting message arrived after a decision.

## 10. Results 2
This slide has two graphs, both for ten agents, ten runs each. The x-axis is the initial split. The left graph shows the percentage of runs that terminated; higher is better. With a clear majority, 6-2-2, all runs terminated. With a narrow majority or a tie, only one to four runs out of ten terminated. The right graph shows how often an agent changed its proposal in one round. Note that the prompt never told the agents to switch; they follow the majority on their own. With a clear majority, the rate is 20 percent. At a perfect tie, 5-5-0, it is only 0.5 percent. So ties freeze because agents rarely switch at a tie.

## 11. Results 3
Next, I added a tie-break rule: if no option reaches two thirds for two rounds, move to the most common option; on a tie, choose the earliest letter. The table shows the results. With five and ten agents, all runs terminated. However, the right column shows that every agent not on the winning option switched in round one, without waiting two rounds. So the waiting condition was ignored. Also, with a two-two tie, the result was always "A". The letter order, not the private facts, decided the result.

## 12. Discussion
On the left is what we can say. With an advisory rule, failures are in liveness, not safety. Agents add an unwritten "follow the majority" rule. This acts like a biased coin: strong with a clear majority, but weak at a tie, which is exactly where Ben-Or needs a coin. On the right is what we cannot say yet. My rule had a gap: it never said how to update a proposal. A strict program following it would never terminate. Also, I have no deterministic baseline and no enforced mode yet. Integrity was not tested, every agent read all messages, and I ran only three to ten runs per condition.

## 13. Next Week and Questions
Next week I will do three things. First, fill the gap with an explicit rule: move to the majority, and on a tie, choose randomly. Second, run the same rule with a plain program, without any LLM, as a baseline. Third, compare advisory and enforced modes on the same rule.
I have three questions. First, is "a decided value was some agent's initial proposal" the right Validity, or should it use the private facts? Second, should an agent that switches without being told count as correct or deviating? Third, can the LLM's own switching count as a random coin, or must the protocol provide one? Thank you.
