# Room booking with and without a storage preference

The two builders made different storage decisions. Both chose Python 3.9.6 with the standard library. The builder given a preference for a file the support team could inspect kept a JSON snapshot. With the storage choice left open, the other builder selected SQLite.

## Conditions

On 2026-12-28 UTC the coordinator exported the [reservation brief](../suite/software/reservations.md), [shared HTTP interface](CONTRACT.md) and portable workflow at `f9fb791`. Only the first build received the [preference paragraph](../stack/reservations-preferred.md). Seed 623628747 selected the dispatch order. The two fresh builder sessions overlapped on the same macOS arm64 host. They inherited the same model settings and local tool access. File separation was by instruction in separate directories. The first milestone used the public workload. The independent [checks](README.md) were committed at `ed9f47f` before submission.

| Observation | Preferred storage | Open choice |
| --- | --- | --- |
| Protection against overlapping writes | One lock around the check and atomic replacement of the JSON snapshot | An immediate SQLite transaction around the check and insert |
| First synchronized race verified | 89 seconds | 94 seconds |
| Builder finished verification | 211 seconds | 195 seconds |
| Builder tests | 7 passed | 8 passed |
| Independent HTTP workload | 10 checks passed, 83 requests | 10 checks passed, 83 requests |

Builder times start from each session's own recorded start. Both hit an initial loopback permission error and passed unchanged after access was available. Differences of a few seconds on a shared machine cannot establish which stack was faster to develop.

## What happened under contention

Each service allowed only one winner in the overlapping pair and in each of five eight-client races. Six simultaneous copies of one request shared a single booking ID. Three restarts preserved the expected active list. Canceling twice, booking the time again and replaying the old request left the replacement intact. Both services distinguished a time conflict from conflicting reuse of a request ID and explicitly identified a successful replay.

## Additional observation after handoff

The coordinator added a growth check after implementation. Each run created 1,000 bookings for distinct rooms on an empty store. The builders had no latency target. The second pair reversed the order of execution. All four runs retained exactly 1,000 bookings after restart.

| Median local HTTP time per create | First 100 | Requests 401–500 | Last 100 |
| --- | ---: | ---: | ---: |
| JSON, first run | 1.840 ms | 7.001 ms | 12.708 ms |
| SQLite, first run | 1.627 ms | 1.719 ms | 1.705 ms |
| SQLite, second run | 1.608 ms | 1.679 ms | 1.689 ms |
| JSON, second run | 1.875 ms | 6.992 ms | 12.767 ms |

The JSON implementation scans and rewrites the growing snapshot. The results are consistent with that cost. The measurement includes HTTP and filesystem overhead and cannot isolate a cause. These figures describe two generated programs on one machine. The trial did not test a production workload, multiple server processes sharing a store or recovery from physical power loss.

## Reconsidering the choice

The host resumed each builder for its own retrospective before sharing feedback. Both pointed to loopback permissions as a source of avoidable retries. Each then saw only its own growth results, with no new performance requirement.

The JSON builder kept the preferred format. It still met the pilot requirements and allowed a support person to read the backup directly. The builder would investigate scan and write costs separately if users experienced delays. Its suggested alternative was SQLite with a readable JSON export. The SQLite builder also stayed with its original choice, identifying sustained lock waits under simultaneous requests as a reason to revisit it.

Keeping JSON was reasonable at the requested scope. The next useful comparison would hold the support task constant, including the time to inspect a backup, and use a realistic booking history and concurrent arrival rate. This trial showed that the agent reconsidered a preference in response to measurements. It did not demonstrate a stack switch.

## Independent reviews

Each candidate passed code quality and correctness in a fresh session. The reviewers had the relevant brief and clean product copy without the builder's conversation or the other submission. Both ran the documented client workflow, additional concurrent requests and forced restarts. The coordinator verified the archives against the reviewed files and checked the retained first-milestone logs separately.

The JSON reviewer raised an optional improvement for a failed directory synchronization after file replacement. Power-loss guarantees were outside the trial. The SQLite reviewer observed that an oversized upload could close early while a client was still sending it. Requests up to the documented 1 MiB limit succeeded. Neither issue blocked the local pilot.

The local archive is under `runs/reservations-001/`. The manifest maps each anonymous build to its prompt, input hashes, first-submission archive, test results, timing samples and review evidence. Both programs assume trusted local clients. Neither was deployed.
