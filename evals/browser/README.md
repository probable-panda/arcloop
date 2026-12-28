# Offline Chromium replay

Use this harness with the three reviewed copies listed in `approved.json`. Each copy must contain its `web/` assets, `brief.md`, `HANDOFF.md` and matching `source-id.txt`. The manifest pins their SHA-256 digests. Review code and update the manifest and replay plans explicitly before changing candidates.

The original submissions stay in the operator's private archive. To recreate a checked input, use the exact archived product snapshot and its frozen input. Place `web/` and `HANDOFF.md` under the game key alongside `brief.md` from its inputs. Set `source-id.txt` to the run ID, a single space and the submission digest from the build receipt in ASCII without a trailing newline. The run IDs are `20261228t174130z-p27` (04-sokoban), `20261228t184208z-p31` (06-tidekeepers) and `20261228t180055z-p29` (08-night-shift). Do not transfer a pass to a later revision.

Run these commands from the harness directory. Set `ROOT` to the directory containing the three copies. A fresh run needs a trusted Playwright installation and a compatible local Chromium. Set `PLAYWRIGHT_DIR` to the absolute Playwright package directory and `CHROMIUM_PATH` to the absolute executable path if using a custom installation. Otherwise Node resolves `playwright` and Playwright uses its default Chromium. Tested with Node 24.19, Playwright 1.62.1 and Chromium 159.0.8154.6.

```sh
ROOT=..
node verify.cjs run "$ROOT"
node verify.cjs check "$ROOT"
node test.cjs "$ROOT"
```

- `run` invalidates any previous success before preflight. Use one writer per root. It launches sandboxed headless Chromium with a new offline context per game. Playwright fulfills only the expected local page assets from memory at an intercepted origin. Network requests outside the allowlist fail. No submission code runs in Node.
- The first key is sent without a click. The harness reads page state after each group of keys and compares selected values with the expectations in `scenarios.cjs`. Traces use U, D, L and R for arrows, + for Enter and . for Space. Other keys are literal.
- The run writes `browser-evidence/receipt.json`, per-game JSON traces and viewport PNGs beside the copies. A nonzero exit means the requested operation failed. Keep evidence with its original source identities and harness.
- `check` needs only Node. It rechecks the saved receipt against current inputs, runner code, planned checkpoints and evidence hashes. This checks consistency of historical evidence. A fresh browser result requires `run`.
- `test.cjs` uses disposable copies to verify rejection of modified code, a changed source ID, missing files, changed trace bytes and an old success after a failed retry with a malformed manifest or missing entry. It needs a passing saved receipt and no browser.

This covers automated keyboard routes in headless Chromium. Native GUI behavior, physical keys, pointer controls, direct file URLs, human playtesting and review verdicts remain outside its scope.
