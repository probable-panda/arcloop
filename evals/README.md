# Evaluation catalog

The question is whether the same [delivery workflow](../docs/WORKFLOW.md) works across software domains. Keep the task, fixtures and acceptance rules outside the method being evaluated.

See [first attempts across the catalog](COVERAGE.md) for prior deliveries, the queue of untried briefs and links to public results.

| Track | Status | What it tests |
| --- | --- | --- |
| [Game ladder](suite/README.md) | Eight v1 core briefs locked | Input, timing, simulation, agency and creative execution |
| [Software proposals](suite/software/README.md) | Seven draft briefs | A command-line tool, a web service, an existing web app, a native desktop app, a phone app, an iPad creative tool and a recording publisher |
| [Agent proposals](proposals/README.md) | Independently reviewed experiments | Gaps in the existing tasks, starting with 3D motion, persistent routes and recovery |

The [Chromium replay harness](browser/README.md) tests three submitted games using keyboard input and pinned sources. The [iOS simulator procedure](mobile/README.md) checks state and saved files after relaunch. Both preserve remaining hardware and user experience questions.

[Experiment 001](EXPERIMENT_001.md) compares delivery methods after the [single pilot](pong/PILOT_001.md). [Experiment 002](EXPERIMENT_002.md) compares a fresh start with a shared foundation. Neither experiment requires changing the game ladder to admit a new track.

The first [inventory pilot](inventory/PILOT_001.md) exercised the portable workflow on a command-line product. The [evaluator](inventory/README.md) and its fixtures remain separate from the builder's brief.

The [two-link pilot](LINKS_001.md) used a familiar brief and a [new recording task](publish/README.md) to test starting from an empty directory. To try another task, [copy a project prompt](https://probable-panda.github.io/arcloop/start/).

The optional [Mac delivery check](macos/README.md) compares the declared minimum OS with each architecture in the shipped executable. [Its first trial](macos/PILOT_001.md) used six archived submissions and three repairs. Keep it with the coordinator, outside the builder's workspace.

[Stack preference trials](stack/README.md) vary the owner's technology guidance inside selected briefs. Keep the original product checks fixed across variants. The [room reservation trial](reservations/PILOT_001.md) compared two fresh builds with and without a preference for JSON storage.

The [second game evaluation](breakout/README.md) leaves aiming and game feel open. The [first pair](breakout/PAIR_001.md) compares Lumen Harbor and Tidekick. The [model comparison procedure](MODEL_COMPARISONS.md) describes how to preserve and compare playable games across releases.

The [Platformer pilot](platformer/PILOT_001.md) used a one-frame change in jump timing to measure how Tidebell handles a near miss on macOS and the web. The [checks](platformer/README.md) leave the amount of jump forgiveness to each builder.

The [cross-family comparison](FAMILY_001_RESULTS.md) revisited both briefs with six new games and three earlier builds. Its [protocol](FAMILY_001.md) separates delivery, blind play and controlled timing. Each of the four reviewers played a first and a learned attempt on every game in their assigned group.

[Follow-up maintenance](FAMILY_001_MAINTENANCE.md) continued four repairs in separate copies after a provider interruption. The [image check](FAMILY_001_MAINTENANCE.md#repeat-the-image-check) uses two screenshots from passing tests to show how stale evidence can escape a state check. The original comparison scores stand.

Compare runs within the same task using identical starting files and checks. If testing providers, change the provider explicitly and hold the method fixed. If testing the method, keep the provider and model settings fixed. Report differences by task, including failed attempts. A first successful run establishes feasibility only.

The [recursive trial](recursive/README.md) applies ArcLoop to its own workflow. In [Trial 001](SELF_001.md), both methods caught all six planted faults and reviewers found issues outside the initial checks. The decision was to defer the change. Use the [coordinator handoff](../handoffs/SELF_IMPROVEMENT.md) to verify an existing run or prepare the next one.
