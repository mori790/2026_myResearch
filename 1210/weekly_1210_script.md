# Weekly Report Script (English)

Speak slowly. About 40–60 seconds per slide.

## 1. Title
Today I will report on defining and testing the Phase 1 properties of agreement among LLM agents.

## 2. This Week at a Glance
This is the flow of this week. I started from the feedback on the concept talk. Then I defined the properties of Phase 1, which is the agreement phase. I tested them in 58 runs with five to ten agents. The main finding is that safety always held, but termination often failed. This week I focus only on Phase 1. Phase 2, where agents act on the agreement, comes later.

## 3. Last Meeting: Feedback on the Concept Talk
This table shows the feedback from the concept talk on the left and what I did on the right. I updated all references to their published versions, and I added access dates to non-paper sources. About the other failure types in the MAST paper: system design issues are 44.2 percent and task verification is 23.5 percent. The idea of re-running the agreement in enforced mode is kept for Phase 2. The question "why not use only enforced?" needs evidence, and that is this week's topic. So I decided to first define Agreement, Validity, and Termination for LLM agents, and then test where they break.

## 4. Introduction
Classical consensus has three properties: Agreement, Validity, and Termination. However, existing LLM agent studies measure agreement only operationally. For example, Berdoz et al. define "valid consensus" as all honest agents holding the same value that someone proposed first. There is no formal decision event, and no rule that forbids changing a decided value. (click) In their results, most failures were liveness failures, meaning no decision, not wrong values. (click) So my motivation is to define these properties so that we can measure them for LLM agents, and then find where they break.

## 5. Related Work
Each row is one line of work. The middle column shows what it found, and the right column shows how it relates to my work. Berdoz et al. show that LLM agents often fail to finish agreement; I add formal properties and a decision event. De Marzo et al. show that LLM agents follow the majority; this explains how my agents converge. Ben-Or's protocol uses a random coin to break ties, and terminates with probability one; this is what my agents lack. Avalanche, by Team Rocket, uses sampling and majority with only a few peers per agent; it is a candidate rule for many agents.

## 6. Methods: System Model
This is the system model. There are n LLM agents working in synchronous rounds. There is no shared memory. Each agent has only its own log, shown in yellow, and one private fact. In each round, an agent sends its proposal, A, B, or C, and reads the other agents' last proposals. A decision is the first time an agent writes "DECIDE v" in its own log. For now, all agents are treated as correct; there are no malicious agents yet.

## 7. Proposed Definitions
These are the four properties I defined. Each row is one property, with its definition and its type. P1 Agreement: no two agents decide different values. P2 Validity: a decided value was some agent's initial proposal. P3 Termination: every agent decides within T rounds. These three are classical. (click) I added P4 Integrity: an agent decides at most once and never changes it. This is implicit in classical consensus, but an LLM agent may change its mind after deciding, so I made it explicit.

## 8. Methods: Experiment Setup
This table shows the setup. The task is for robots to choose one rendezvous point from A, B, and C. Each robot has one private fact that favors one option, for example, "B has a charger." The rule in the prompt is: decide when at least two thirds of the proposals are the same, which is seven out of ten. I varied the number of agents, the initial split, and whether a tie-break rule is given. In total I ran 58 runs, each up to ten rounds. The model is Claude Haiku through the Claude Code command-line tool. All runs use advisory mode, where the rule is written only in the prompt.

## 9. Results 1
This graph shows, for each property, the percentage of runs where it held. Higher is better. Agreement, Validity, and Integrity held in all 58 runs. Termination held in only 28 of 58 runs, which is 48 percent. Note that Integrity was never really tested: no conflicting message arrived after a decision.

## 10. Results 2
This graph shows the percentage of runs that terminated, for each initial split with ten agents. Higher means more success. With a clear majority, 6-2-2, all ten runs terminated. With a narrow majority, 4-3-3, only three of ten. With ties, 4-4-2 gave four of ten, and 5-5-0 gave only one of ten. In most of the stuck runs, no agent ever changed its proposal.

## 11. Results 3
This graph shows how often an agent changed its proposal in one round. Note that the prompt never told the agents to switch. They follow the majority on their own. With a clear majority, the rate is 20 percent. At a perfect tie, 5-5-0, it is only 0.5 percent. So agents switch often when it is not needed, and rarely when it is needed to break a tie.

## 12. Results 4
Next, I added a tie-break rule: if no option reaches two thirds for two rounds, move to the most common option; on a tie, choose the earliest letter. The table shows the results. With five and ten agents, all runs terminated. However, the right column shows that every agent not on the winning option switched in round one, without waiting two rounds. So the waiting condition was ignored. Also, with a two-two tie, the result was always "A". The letter order, not the private facts, decided the result.

## 13. Discussion
On the left is what we can say. With an advisory rule, failures are in liveness, not safety. Agents add an unwritten "follow the majority" rule. This acts like a biased coin: strong with a clear majority, but weak at a tie, which is exactly where Ben-Or needs a coin. On the right is what we cannot say yet. My rule had a gap: it never said how to update a proposal. A strict program following it would never terminate. Also, I have no deterministic baseline and no enforced mode yet. Integrity was not tested, every agent read all messages, and I ran only three to ten runs per condition.

## 14. Next Week
Next week I will do three things. First, fill the gap with an explicit update rule: move to the majority, and on a tie, choose randomly. Second, run the same rule with a plain program, without any LLM, as a baseline. Third, compare advisory and enforced modes on the same rule.

## 15. Question List
I have three questions. First, is "a decided value was some agent's initial proposal" the right Validity for LLM agents, or should it use the private facts? Second, should an agent that switches without being told be counted as correct, or as deviating? Third, is it fair to treat the LLM's own switching as a random coin, or must the protocol always provide one? Thank you.
