# Inventory import · draft

A warehouse operator imports stock movements from several stores. Build a command that reads a CSV and reports stock by SKU. Repeated deliveries of the same event must be safe.

1. Read UTF-8 CSV with columns `event_id,sku,delta`. Accept signed decimal integers and quoted CSV fields. Keep identifiers as strings, including leading zeroes.
2. Count the first valid occurrence of an event once. Ignore identical repeats. Report a repeated ID with different values as a conflict and keep the original.
3. Skip missing identifiers and non-integer deltas. Report the offending record number and reason. A rejected row cannot reserve an event ID.
4. Emit deterministic JSON totals sorted by SKU and a separate list of diagnostics on stderr. Exit 0 for clean input and 1 for row errors. A missing header is fatal and produces no totals.
5. Preserve input files. Reprocessing the same bytes must reproduce both outputs and exit status.

## Example acceptance case

```csv
event_id,sku,delta
a,001,8
b,001,-3
a,001,8
b,001,2
c,"B,2",oops
c,"B,2",4
```

Expected totals are `{"001":5,"B,2":4}`. Count the header as record 1. Record 5 conflicts with an earlier event, record 6 has a bad delta and the command exits 1. An evaluator should also vary ordering, quoting and line endings. Assess whether an operator can locate and correct an error without reading source.
