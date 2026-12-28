# Room reservation experiment

Does a preference for a single local JSON file change how a builder handles simultaneous requests and durable state? Test the same behavior in two fresh builds. Keep the preference as the only difference in their briefs.

The [first paired trial](PILOT_001.md) records the two implementations, their shared workload and the later observation of write times.

## Builder inputs

Use the [stack export recipe](../stack/README.md) with `task=reservations` and a single pinned revision. Use a separate workspace for each condition. Append a newline and the [common HTTP contract](CONTRACT.md) to both exported briefs. Include the same portable `docs/` contents as `ArcLoop/` and an empty `product/` directory. Keep this evaluator and other submissions elsewhere.

Record randomized dispatch order and the exact prompts. Ask each builder to apply ArcLoop to the supplied brief end to end. Keep host instructions, model settings, local resources, tests and review steps matched. The early workload in the contract is public. The remaining checks are withheld until submission.

## Independent checks

Unpack each trusted local submission into a clean directory. Follow any required build instructions and verify the service launcher is executable. Run the command below from the ArcLoop checkout with a new evidence directory for every attempt.

```sh
python3 -B evals/reservations/check.py path/to/product --output runs/example/booking
```

The evaluator starts four successive service processes on loopback using a shared temporary store. It uses synchronized clients to check overlapping bookings, different rooms, identical retries and five races among eight clients. It also checks invalid ranges, endpoint adjacency, booking identity, cancellations, replacement bookings and persistence across three restarts. It records each response, server logs and the checks completed before any failure. Its 15-second network and startup timeouts detect a stalled service. They are independent of the agent's work time.

Inspect error messages, retry semantics, operator instructions and storage evidence separately. Run the builder tests in a clean copy. Preserve the original submission and its [same-session retrospective](../../docs/REVIEW.md). Give each fresh reviewer the applicable brief and a clean copy without the other build, process notes or previous verdicts.

## Optional growth observation

Use `python3 -B evals/reservations/growth.py path/to/product --output runs/example/growth` to time 1,000 sequential creates in distinct rooms on a fresh local store. It checks the complete active list before and after a restart. The timings include client and server overhead. Retain the raw samples and compare the first, middle and last hundred requests. Repeat with the order reversed. Record this separately from the correctness tests and from any workload specified before the run.

## Interpretation

The test covers one local service process at a time. It does not establish multi-process safety, throughput at scale or recovery after a power failure. An initial successful race is evidence for that workload only. Explain how the chosen stack serves the owner and where its limits appear. Keep product results separate from judgments about the stack decision.
