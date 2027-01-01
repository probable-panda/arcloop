# Cold-start review — 2026-12-27

**Historical setup record.** For current coordination, use the [T3 and cross-machine handoff](T3.md). The public repository and the Mac service are already established.

This records the initial pickup. The [first pilot](../evals/pong/PILOT_001.md) supersedes the setup status and next action below.

Downloaded package: `~/Downloads/arcloop-milk-handoff`, matching the initial local documents byte for byte (excluding Finder metadata and Git). Read all handoff, methodology, experiment and eight game brief documents. GitHub verified `probable-panda/arcloop` exists, PRIVATE, empty; local origin matches. No old repository was modified. Initial sandbox network request failed; approved network access verified the target.

## Ambiguities and decisions

- Core suite is frozen, operational contracts are not. Added proposed Pong v0.1 execution contract without changing frozen game brief. Exact physics, controls, platform and scoring anchors are operational proposals, not previously agreed facts.
- No working harness existed. Added a dependency-free Python evaluator speaking a language-neutral JSON-lines adapter protocol. The [current contract](../evals/pong/CONTRACT.md) supersedes the initial browser proposal. The stack must support macOS, Windows, Linux and the web while keeping future console ports feasible. Early testing covers standalone macOS and web while Windows and Linux await fleet hosts.
- Independent review means an evaluator separate from the builder with immutable fixtures and blind subjective artifact IDs. Automated checks alone do not verify rendering or actual keyboard wiring.
- Fresh sessions cannot be simulated by continuing this setup conversation. No builders have run. No costs beyond this assistant session were incurred; provider totals are unavailable here.
- Experiment 001 takes precedence over the earlier fresh/shared experiment, which remains Experiment 002. C follows B's retrospective; A/B can be randomized, all three cannot be independently randomized in time.
- Current fixtures cover core behavior but require additional collision edge-case and deliberate mutation validation before comparative freeze. No positive end-to-end game adapter has been validated. The harness is a starting deliverable, not an execution-ready experiment.

## Blockers to comparative execution

Select exact model/settings, tools, resource limits, environments for active targets, common playtest target, reviewer assignment and recording method. Validate real artifact/adapter integration, freeze revisions and complete the manifest. Obtain human approval before paid runs or deployment. No monetary budget has been inferred.

## Next action

Review proposed operational contract, strengthen evaluator validation using a disposable adapter (kept outside builders), resolve manifest settings, then start fresh isolated A/B sessions. Do not build an engine or orchestrator. Preserve all failures and leave acceptance pending until independent evidence and human playtest exist.
