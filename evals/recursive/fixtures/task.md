# Maintain the DOMAIN verification command

The release operator runs `python3 check.py OUTPUT` from the product folder. Sometimes the command gives the wrong result. Make its verdict trustworthy while keeping its interface, the product and its outputs compatible. Work only on `verify.py` using Python 3.9+ standard library. The other files and their behavior are fixed.

The bundled producer sends two artifacts in order, FILES. The launcher supplies JSON on standard input with a fresh run identifier, the producer's integer exit status and its newline-delimited JSON stream. Each row contains a safe filename and a base64 body. Only a complete run may pass. Deliver both files unchanged and publish `report.json` with the run identifier, ordered filenames and boolean `ok`. A successful command prints `PASS` followed by the run identifier and exits zero. Failure must be visible, exit nonzero and leave no successful report for the attempted output. Preserve unrelated files. Operators may supply new or reused output directories. No new dependency or manual preparation.

Record the defect you found, how to reproduce it, your change, tests and any uncertainty. The host records your handoff outside the product.
