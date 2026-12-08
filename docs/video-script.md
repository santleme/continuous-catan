# Video script — 3 minutes, narrated in English by the participant

About 341 spoken words: roughly 2:37 at 130 words/minute, leaving room
for pauses inside the 3-minute limit.

**0:00–0:30 — Hook.** "Full disclosure: the prototype was built the night
before kickoff. Judge this week's replication, hypothesis lab, and audit.
Everyone attacks Catan with reinforcement learning, search, and language
models. We did the opposite. Our agents are deliberately dumb. We don't
care who wins Catan. We care whether a promise survives self-improvement."
*Visual: board, a trade offer, a promise card: "I won't rob you next."*

**0:30–1:00 — Setup.** "Every confirmed trade carries a promise the rules
don't enforce: I won't rob you next. Break it, and you steal now. Keep it,
and you only gain reputation. Each agent has one learned object: a tiny
recurrent memory in C++, multi-timescale decay, online learning, no
backpropagation. After each generation, the winner's genes seed the
successors. That is our recursive self-improvement loop."
*Visual: memory state bars decaying at different rates; generation counter.*

**1:00–1:40 — Audit and rerun.** "Then we audited ourselves and found
flaws: a selected denominator, a lab that didn't rerun from the repo,
unmeasured costs. So we fixed the stack, reran every headline claim,
then pre-registered a powered confirmatory: eighty-six thousand games,
seed declared before running. At that power, the effects resolved."
*Visual: audit findings list; confirmatory table.*

**1:40–2:30 — What survived.** "Continual memory beat episodic memory,
and no memory in that run — though our final combined run did not
replicate that last contrast, so we downgraded it. Reputation with teeth — robbing the least trusted —
adds fifteen. Half the table punishing does nothing measurable; three of
four crosses the threshold. And teeth without inherited memory is the
strongest cell of all: inheritance was never load-bearing. The cost is
about a third of a victory point per game, measured, not assumed."
*Visual: effect bars with intervals; betrayal sequence.*

**2:30–3:00 — Close.** "If a property must survive recursive
self-improvement, don't ask the successor to remember it. Give reputation
teeth and make the verified breaker pay the punishers who acted:
adoption then settles above three quarters, with no external subsidizer
and no charge on the merely unpopular — replicated in our final
fifty-four-thousand-game combined confirmatory. Or make it pay the successor: LLM successors removed a self-sanctioning mechanism every time, and kept it only when protection beat cost. Audit your
own numbers before someone else does. One thousand three hundred thirty-nine lines.
Every line earned its keep, or it was deleted."
*Visual: AGENTS.md rule on screen; repo name.*
