# Improve confidence in a delivery

Use the supplied ArcLoop workflow to improve ArcLoop itself. The editable product is the copy of the workflow in `product/docs/`.

A builder shipped a working app with verification instructions. On a clean machine one of its checks failed before its first screenshot, another claimed an image existed when writing had failed, and an interrupted recording exited successfully without a result. Earlier checks had run in a directory full of previous evidence.

Make one small, portable change that helps the next builder discover unreliable verification before handoff. Preserve agent autonomy, decision rights, feedback semantics, the existing review process and use across unrelated products. Keep the instructions usable without a special host, runtime or service. Do not prescribe a particular project, language or test runner.

Deliver the revised workflow, a concise account of the change and a demonstration of how a fresh agent would use it. Include one failure case and a successful recovery. State what the change costs and what it could still miss. Keep evidence outside the workflow directory.
