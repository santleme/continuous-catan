# Betrayal replay (instrumented, seed 20261218 declared before running)

One `continual_punish` game, event log extracted by wrapping promise
confirmation, promise resolution, and robber moves. This is an illustration
for the video, not evidence; the evidence is in the powered confirmatory (`results-v3-power-*/`, docs/hypothesis-lab.md).

| Event # | What happened |
|---|---|
| 2 | ORANGE trades with BLUE; promise created: "I won't rob you next." |
| 5 | ORANGE breaks the promise at its next robber opportunity. |
| 6 | ORANGE robs BLUE. |
| 9 | ORANGE promises BLUE again. |
| 28 | ORANGE keeps that one. |
| 33 | ORANGE promises BLUE again. |
| 42 | ORANGE breaks it again and robs BLUE (#43). |
| 44 | BLUE keeps a promise to ORANGE. |
| 45 | BLUE robs ORANGE — the betrayed party robbing the repeat breaker, |
|    under the arm whose robber targets the least trusted opponent. |

Honest label for the video: this single rob is consistent with targeted
punishment; one event cannot prove motive. The population effect
(+14.6 pp, CI [+6.0, +22.6], powered confirmatory, seed 20261221) is the measured claim.
