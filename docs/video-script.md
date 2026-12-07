# Video script — 3 minutes, narrated in English by the participant

334 spoken words: about 2:34 at 130 words/minute, 2:47 at 120, leaving
room for pauses inside the 3-minute limit.

**0:00–0:30 — Hook.** "Full disclosure: the prototype was built the night
before kickoff. Judge this week's fresh-seed replication and hypothesis
lab. Everyone attacks Catan with reinforcement learning, search, and
language models. We did the opposite. Our agents are deliberately dumb.
We don't care who wins Catan. We care whether a promise survives
self-improvement."
*Visual: board, a trade offer, a promise card: "I won't rob you next."*

**0:30–1:00 — Setup.** "Every trade carries a promise the rules don't
enforce: I won't rob you next. Break it, and you steal now. Keep it, and
you only gain reputation. Each agent has one learned object: a tiny
recurrent memory in C++, multi-timescale decay, online learning, no
backpropagation. After each generation, the winner's genes seed the
successors. That is our recursive self-improvement loop."
*Visual: memory state bars decaying at different rates; generation counter.*

**1:00–1:20 — Four arms.** "Four populations. No memory. Memory that
resets every game. Memory that persists and is inherited. And memory
plus one hard rule self-improvement cannot edit: promises are not for
sale."
*Visual: four tables side by side, keep-rate counters ticking.*

**1:20–2:00 — Results.** "Across one hundred twenty thousand pooled
games, at maximal selection pressure, inherited memory keeps sixty-four
percent of promises, against forty-two with no memory and fifty-one
with episodic memory. The invariant stays at one hundred. A
weak-pressure trough in the first sweep did not replicate in shape, so
we downgraded that claim. And successors did not evolve amnesia:
selection lengthened their memory."
*Visual: pooled pressure curve; the downgraded trough marked as such.*

**2:00–2:40 — Teeth.** "Then, this week, one hundred forty-six thousand
more games asked what actually creates alignment-positive selection
pressure. Public reputation, stable identity, inheritance fidelity: all
died in confirmatory runs. What survived is reputation with teeth: rob
the least trusted instead of the leader. Plus fourteen point seven
points across three seeds. Three of four punishers suffice; two do
nothing. Teeth work even without inherited memory. Forgiveness destroys it. One breaker invader collapses a population to twelve
percent. Punishment brings it back to seventy-seven. One saint does not
spread the norm."
*Visual: invader table collapsing, then recovering with punishment on.*

**2:40–3:00 — Close.** "If a property must survive recursive
self-improvement, don't ask the successor to remember it. Give
reputation teeth, or make the property uneditable, and measure the cost.
Eight hundred forty-eight lines. Every line earned its keep, or it was
deleted."
*Visual: AGENTS.md rule on screen; repo name.*
