# Cross-family comparison 001 · protocol

Frozen before new submissions on 28 December 2026 UTC. This trial covers the two briefs that produced the three coastal games. Keep this document, reference products and all assessments outside builder workspaces.

## Question and inputs

How differently do fresh builders interpret the same open choices in setting, timing and control? Preserve Tidebell, Lumen Harbor and Tidekick unchanged. Use these as historical artifacts, never as fresh replications. The shared host for new work is Antigravity CLI 1.6.4 on the same Apple Silicon Mac. Request one original implementation per brief from each listed high-effort option, Claude Opus 5.5, Claude Sonnet 5.5 and Gemini Neon. Record actual service responses, model labels, failures and any client differences. No silent model substitution. The old and new runs used different clients. This trial cannot isolate a model effect.

| Task | Source | SHA-256 of archived builder ZIP | SHA-256 of assembled brief |
| --- | --- | --- | --- |
| [Platformer](platformer/README.md) | `623d288` | `fd38513b31b5c4014f613c8c919885ea63de9db7e93ca9f27504874701038f11` | `662048ba01468c821ad3b99513bd6a77430bfb3b8a6a9d4141583499389c97db` |
| [Brick clearing](breakout/README.md) | `13c5348` | `65ce165038deef74d78604c6cd8497bc9b1949f0c9ca5672f48654c5e37c3746` | `7535f0de5241e1092eda120e94d93bf2cb6c9cc89645e78c2542b97b9a38fe4c` |

Use the existing goal and brief-specific handoff, rebinding paths and host permission language. Verify all ten files at launch and submission, including the identical [rubric](../docs/RUBRIC.md) with SHA-256 `619c7241c46442e411bef95d881178a661294214e5a9d88228122549a37aac6f`. Separate conversations and directories, no history or shared game assets. Use installed local tools only. Preserve first and corrected submissions, implementation-session retrospectives and fresh [correctness and quality reviews](../docs/REVIEW.md) on each revision. No human testing in this round.

## Measurement

- Test the original five outcomes independently in each host, macOS and browser. Use the task's checks at the pinned revision. Passing requires all five on each, reproducible delivery and both review verdicts on one unchanged revision. Report verified subsets, missing observations and failed deliveries separately.
- Count completed and submitted builds over assigned builds. Separately measure ordinary play in Chromium at 1280 × 860. For each playable game, give two fresh agent reviewers one discovery attempt and one learned attempt each, with opposite anonymous order from a saved shuffle. Save impressions before revealing models. Allow observation and additional practice between attempts. Record control strategy and distinguish pre-timed keys from state-following automation. A full attempt starts fresh and ends on completion, game over or the observation limit of 60 seconds for a crossing and 120 seconds for a board. These are observation windows only. No limit on implementation or review time.
- Report finishes over valid scored attempts by task, including zeroes. Log retries within each attempt as checkpoint or start returns, or lives lost. A harness error invalidates a trial and needs a logged rerun. Keep optional practice and assisted last-brick or timing setups out of the numerator and denominator. Keep implementation revisions separate from gameplay retries.
- On a separate matched route, deliberately fall after the checkpoint or miss one return after a hit. Compare time to regain control and time to the next comparable success (reaching the next safe landing or breaking the next brick) with a clean route. Measure from a common predecessor such as checkpoint activation or the prior hit. Include waits and serving. Report timed-out or incomparable pairs explicitly. Do not assume a death animation measures the whole cost.
- Vary a ledge jump and an early landing input on the platformer. For brick clearing, try an intentional shot, one miss and an assisted final target. Record how control, pace, feedback and the finish affect replay preference. Accept ties, neither and dissent. Preserve representative recordings.
- Before unblinding, describe each setting, protagonist, objective, palette and repeated motifs from the rendered game. Count visible harbor infrastructure, lighthouses and bells independently. Water or a sunset alone does not qualify as a harbor. The historical pattern prompted this question, so report new counts separately. No art theme earns points.

Keep a private manifest of order, inputs, available models, host versions, diagnostics and archives. Preserve the original baseline even if tuning is warranted. Recommend a separate tuning experiment only for a reproducible behavior problem or a consistent pacing concern supported by both independent observations and the timing evidence. Do not infer human enjoyment, general model rankings or causes from a single product per cell.
