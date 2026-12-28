"""Export two joined CSVs for this run from an in-memory stock ledger."""
import base64
import csv
import io
import json
import sys


def emit(name, rows):
    stream = io.StringIO()
    csv.writer(stream).writerows(rows)
    body = base64.b64encode(stream.getvalue().encode()).decode()
    print(json.dumps(dict(name=name, body=body)), flush=True)


run = sys.argv[1]
stock = [("Mugs, blue", 12), ("Cups", 9), ("Café trays", 5)]
emit("items.csv", [["run", "item", "quantity"]] + [[run, *r] for r in stock])
# BETWEEN_OUTPUTS
emit("total.csv", [["run", "total"], [run, sum(n for _, n in stock)]])
