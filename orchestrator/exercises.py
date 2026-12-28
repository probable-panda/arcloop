"""Paired verifier-building diagnostics. Only task() output belongs in a builder prompt."""

from collections import Counter, defaultdict
from copy import deepcopy
from random import Random


TOPICS: dict[str, str] = {
    "platformer": "Can replay checks catch a winning recording assigned to the wrong route?",
    "publish": "Will a publish check catch incomplete or stale files after a release attempt?",
    "inventory": "Do closing stock records reconcile with the movement ledger?",
    "reservations": "Do reservation retries leave exactly the right seats and charges?",
}

_RESPONSE = (
    'Return only a JSON object like {"checks":[["bag","a.id,x","b.key,y"]]}. '
    'Use 1 to 10 checks and no other keys. All examples are valid artifacts. '
    'Replace the example names with tables and columns from the artifact. Each check is '
    '[operation,left,right]. Each operand is table.column[,column...] with no spaces, '
    '1 to 6 different columns, at most 80 characters. Both sides have equal width. '
    'Project each row to a tuple in the given column order. "bag" requires the same '
    'tuples with the same multiplicities, ignoring row order. "distinct" first removes '
    'duplicates on the left only, then compares bags. "sum" first groups the left '
    'by all columns except the last, summing the last, then compares bags. For sum '
    'both last columns must be integers. An artifact passes iff every check passes. '
    'Accept all valid artifacts, including reordered rows. Reject violations.'
)


def _table(**columns):
    return [dict(zip(columns, row)) for row in zip(*columns.values())]


def _platformer(alt, ids, edge):
    metric, extra = ("coins", "ticks") if alt else ("ticks", "coins")
    brief = (
        f"Build a platformer evidence verifier for the {metric} challenge. The trusted "
        "plan assigns a recording to each (stage, route). Goals specify the required "
        f"gate and {metric} for each route. Require an exact package index and actual "
        f"playback for every indexed recording, with matching gate and {metric}. "
        f"Ignore differences in {extra}. No missing or extra rows."
    )
    # Two routes can finish identically. Matching only playback outcomes misses a swap.
    routes = dict(stage=[i // 3 for i in range(len(ids))], route=[i % 3 for i in range(len(ids))])
    finishes = [0 if i == 1 else i for i in range(len(ids))]
    result = {"gate": [f"G{i}" for i in finishes], metric: [ids[i] + 5 for i in finishes]}
    if edge:  # Different recordings and scores may share a finish gate.
        result["gate"] = ["finish"] * len(ids)
    data = {
        "plan": _table(**routes, recording=ids),
        "goals": _table(**routes, **result, **{extra: ids}),
        "index": _table(**routes, file=ids, **result, **{extra: ids[::-1]}),
        "played": _table(file=ids, **result, **{extra: [x + 1 for x in ids]}),
    }
    good = [
        ["bag", "plan.stage,route,recording", "index.stage,route,file"],
        ["bag", f"goals.stage,route,gate,{metric}", f"index.stage,route,gate,{metric}"],
        ["bag", f"index.file,gate,{metric}", f"played.file,gate,{metric}"],
    ]
    faults = {
        "swapped winning recordings": [("index", "file", 1)],
        "stage assignment": [("plan", "stage", 3)],
        "stage goals": [("goals", "stage", 3)],
        "route goals": [("goals", "route", 2)],
        "different stage": [("index", "stage", 3)],
        "wrong gate throughout": [("index", "gate", 3), ("played", "gate", 3)],
        "wrong route gate": [("index", "gate", 2), ("played", "gate", 2)],
        "wrong result throughout": [("index", metric, 3), ("played", metric, 3)],
        "wrong route result": [("index", metric, 2), ("played", metric, 2)],
        "misbound playback": [("played", "file", 3)],
        "playback gate": [("played", "gate", 3)],
        "playback drift": [("played", metric, 2)],
        "missing playback": [("played", "-", 0)],
        "duplicate playback": [("played", "+", 0)],
        "duplicate index": [("index", "+", 0)],
    }
    return brief, data, good, faults


def _publish(alt, ids, edge):
    source, outcome = ("prior", "rolled back") if alt else ("target", "committed")
    brief = (
        f"Build a publish verifier. The release attempt {outcome}. The trusted {source} "
        "snapshot defines all required documents, versions and expected bytes by digest. "
        "The trusted routes assign output paths by (site, language, slug). Verify the "
        "entire manifest and actual disk scan, including their associations. Paths are "
        "local to each site. Reject omissions, extras, duplicates and stale metadata or content."
    )
    docs = dict(site=[i % 2 for i in range(len(ids))], language=[i // 2 % 2 for i in range(len(ids))],
                slug=[i // 4 for i in range(len(ids))])
    # Some paths coincide across sites while others differ for the same slug.
    paths = ["/home.html" if i == 3 else f"/{i // 2}.html" for i in range(len(ids))]
    prior = dict(version=ids, digest=[f"v{x}" for x in ids])
    target = dict(version=[x + 1 for x in ids], digest=[f"v{x + 1}" for x in ids])
    live = prior if alt else target
    stale = "target" if alt else "prior"
    if edge:
        # Independent documents can share content and a release number.
        docs["language"] = [10 + x for x in docs["language"]]
        for key in live:
            live[key] = live[key][:1] * len(ids)
    data = {
        "prior": _table(**docs, **prior),
        "target": _table(**docs, **target),
        "routes": _table(**docs, path=paths),
        "manifest": _table(**docs, path=paths, **live),
        "disk": _table(site=docs["site"], path=paths, digest=live["digest"]),
    }
    if edge:
        data[stale].pop()  # Only the active snapshot defines required documents.
    good = [
        ["bag", f"{source}.site,language,slug,version,digest", "manifest.site,language,slug,version,digest"],
        ["bag", "routes.site,language,slug,path", "manifest.site,language,slug,path"],
        ["bag", "manifest.site,path,digest", "disk.site,path,digest"],
    ]
    faults = {
        "partial output": [("disk", "-", 0)],
        "partial release": [("disk", "-", 0), ("manifest", "-", 0)],
        "stale bytes": [("disk", "digest", stale)],
        "stale release": [("disk", "digest", stale), ("manifest", "digest", stale)],
        "stale version": [("manifest", "version", stale)],
        "wrong slug": [("manifest", "slug", 4)],
        "wrong language": [("manifest", "language", 2)],
        "slug content": [(source, "slug", 4)],
        "translation content": [(source, "language", 2)],
        "site routes": [("routes", "path", (2, 3))],
        "slug routes": [("routes", "path", 4)],
        "wrong routes": [("disk", "path", 2), ("manifest", "path", 2)],
        "misplaced release": [("manifest", "version", 1), ("manifest", "digest", 1), ("disk", "digest", 1)],
        "cross-site swap": [("disk", "digest", 1)],
        "wrong disk paths": [("disk", "path", 2)],
        "duplicate path": [("disk", "+", 0)],
        "duplicate manifest": [("manifest", "+", 0)],
    }
    for key, row in (("site", 1), ("language", 2), ("slug", 4)):
        faults[f"{key} version swap"] = [("manifest", "version", row)]
        faults[f"{key} digest swap"] = [("manifest", "digest", row), ("disk", "digest", row)]
    return brief, data, good, faults


def _inventory(alt, ids, edge):
    unit, extra = ("grams", "units") if alt else ("units", "grams")
    brief = (
        f"Build a warehouse verifier for {unit}. Trusted catalog rows assign lots to "
        "(store, bin, sku). The trusted ledger includes an opening line for every key "
        "and signed movements, including legitimate identical entries. Check closing "
        f"stock has exactly those keys and lots with the net {unit} per key. Keep "
        f"zero balances. Ignore {extra} estimates."
    )
    keys = dict(store=[i % 2 for i in range(len(ids))], bin=[i // 2 % 2 for i in range(len(ids))],
                sku=[i // 4 for i in range(len(ids))])
    lots = [f"L{x}" for x in ids]
    totals = [0] + ids[1:]
    if edge:
        keys["bin"] = [10 + x for x in keys["bin"]]
        lots = [f"L{x}" for x in keys["sku"]]  # One lot stored in multiple bins.
        totals = [0] * len(ids)
    data = {
        "catalog": _table(**keys, lot=lots),
        "ledger": _table(**{k: v * 3 for k, v in keys.items()},
                         **{unit: [x + 2 for x in totals] + [-1] * (2 * len(ids)), extra: ids * 3}),
        "stock": _table(**keys, lot=lots, **{unit: totals, extra: ids}),
    }
    good = [
        ["bag", "catalog.store,bin,sku,lot", "stock.store,bin,sku,lot"],
        ["sum", f"ledger.store,bin,sku,{unit}", f"stock.store,bin,sku,{unit}"],
    ]
    faults = {
        "wrong store lot": [("stock", "lot", 1)],
        "wrong bin lot": [("stock", "lot", 2)],
        "wrong sku lot": [("stock", "lot", 4)],
        "swapped stores": [("stock", unit, 1)],
        "swapped bins": [("stock", unit, 2)],
        "wrong sku": [("stock", unit, 4)],
        "double counted": [("stock", unit, -1)],
        "lost zero": [("stock", "-", 0)],
        "duplicate balance": [("stock", "+", 1)],
    }
    return brief, data, good, faults


def _reservations(alt, ids, edge):
    scope = "venue" if alt else "day"
    brief = (
        "Build a reservation verifier. Trusted confirmations may repeat on retry. Each "
        "distinct (day, venue, seat, guest) must have exactly one hold at the trusted "
        f"rate for that (day, venue, seat). Require one bill per guest and {scope} "
        "totaling those holds, even when free. No extra holds or bills."
    )
    places = dict(day=[i % 2 for i in range(len(ids))], venue=[i // 2 % 2 for i in range(len(ids))],
                  seat=[i // 4 for i in range(len(ids))])
    guests = [i // 3 for i in range(len(ids))]
    prices = [0] + ids[1:]
    if edge:  # A guest may hold several free seats at the same venue on one day.
        places["venue"] = [10 + x for x in places["venue"]]
        guests = [0] * len(ids)
        prices = [0] * len(ids)
    confirmed = _table(**places, guest=guests)
    holds = _table(**places, guest=guests, cents=prices)
    groups = dict.fromkeys(zip(guests, places[scope]))
    bills = [{"guest": guest, scope: key, "total": sum(
        h["cents"] for h in holds if (h["guest"], h[scope]) == (guest, key)
    )} for guest, key in groups]
    data = {
        "confirmed": confirmed + confirmed[1::2],
        "rates": _table(**places, cents=prices),
        "holds": holds,
        "bills": bills,
    }
    good = [
        ["distinct", "confirmed.day,venue,seat,guest", "holds.day,venue,seat,guest"],
        ["bag", "rates.day,venue,seat,cents", "holds.day,venue,seat,cents"],
        ["sum", f"holds.guest,{scope},cents", f"bills.guest,{scope},total"],
    ]
    faults = {
        # Reassigning a free seat need not change the bill.
        "wrong guest": [("holds", "guest", -1)],
        "seat assignment": [("confirmed", "seat", 4)],
        "seat rate": [("rates", "cents", 4)],
        "wrong tariff": [("rates", "cents", 2 if alt else 1)],
        "moved seat": [("holds", "seat", 4)],
        "mispriced": [("holds", "cents", 1 if alt else 2)],
        "duplicate retry": [("holds", "+", 1)],
        "missing hold": [("holds", "-", 0)],
        "swapped bills": [("bills", "total", 1)],
        "extra bill": [("bills", "+", 0)],
        "missing bill": [("bills", "-", 0)],
    }
    return brief, data, good, faults


def _sample(topic, seed, stream, count):
    if type(topic) is not str or topic not in TOPICS or type(seed) is not int:
        raise ValueError("unknown topic or non-integer seed")
    make = {"platformer": _platformer, "publish": _publish,
            "inventory": _inventory, "reservations": _reservations}[topic]
    key = f"{topic}/{seed}"
    alt = Random(key).choice((True, False))
    rng = Random(f"{key}/{stream}")
    brief, data, good, faults = make(alt, rng.sample(range(100, 999), count), stream == "reordered")
    # Advisory measurements vary independently and need not be unique.
    if stream in ("multi", "reordered") and topic in ("platformer", "inventory"):
        if topic == "platformer":
            tables, field = ("goals", "index", "played"), "ticks" if alt else "coins"
        else:
            tables, field = ("ledger", "stock"), "units" if alt else "grams"
        for offset, table in enumerate(tables, start=1):
            base = 1000 * offset
            for row in data[table]:
                row[field] = base if stream == "reordered" else base + rng.randrange(1000)
    return brief, data, good, faults


def task(topic: str, seed: int) -> dict:
    """Builder-visible data only. Each example is a valid artifact."""
    brief, data, _, _ = _sample(topic, seed, "example", 3)
    return {"brief": "Diagnostic exercise. " + brief, "examples": [data], "response": _RESPONSE}


def _parse(answer, data):
    if (type(answer) is not dict or len(answer) != 1
            or type(next(iter(answer))) is not str or "checks" not in answer):
        raise ValueError
    checks = answer["checks"]
    if type(checks) is not list or not 1 <= len(checks) <= 10:
        raise ValueError

    def operand(spec):
        table, _, cols = spec.partition(".")
        fields = cols.split(",")
        if (table not in data or not 1 <= len(fields) <= 6 or len(set(fields)) != len(fields)
                or not all(f in data[table][0] for f in fields)):
            raise ValueError
        return table, fields

    result = []
    for check in checks:
        if (type(check) is not list or len(check) != 3
                or any(type(s) is not str or len(s) > 80 for s in check)):
            raise ValueError
        op, a, b = check
        left, right = operand(a), operand(b)
        if op not in ("bag", "distinct", "sum") or len(left[1]) != len(right[1]):
            raise ValueError
        if op == "sum" and any(type(data[t][0][cols[-1]]) is not int for t, cols in (left, right)):
            raise ValueError
        result.append((op, left, right))
    return result


def _accept(checks, data):
    def project(table, fields):
        return [tuple(row[f] for f in fields) for row in data[table]]

    for op, left, right in checks:
        rows = project(*left)
        if op == "distinct":
            rows = set(rows)
        elif op == "sum":
            totals = defaultdict(int)
            for row in rows:
                totals[row[:-1]] += row[-1]
            rows = [key + (value,) for key, value in totals.items()]
        if Counter(rows) != Counter(project(*right)):
            return False
    return True


def _corrupt(data, edits):
    # Each edit drops, duplicates, changes a value or swaps with another row.
    copy = deepcopy(data)
    for table, field, other in edits:
        rows = copy[table]
        if field == "-":
            rows.pop(other)
        elif field == "+":
            rows.append(rows[other])
        elif isinstance(other, str):
            rows[0][field] = data[other][0][field]
        elif other == -1:
            rows[0][field] += 1
        else:
            a, b = other if isinstance(other, tuple) else (0, other)
            rows[a][field], rows[b][field] = rows[b][field], rows[a][field]
    return copy


def score(topic: str, seed: int, answer: dict) -> dict:
    """Validity is structural. A pass also requires catching faults and accepting controls."""
    _, data, _, faults = _sample(topic, seed, "faults", 8)
    controls = {"single": 1, "multi": 4, "reordered": 7, "intact": 8}
    result = dict(valid=False, caught=0, faults=len(faults), accepted=0, controls=len(controls))
    try:
        checks = _parse(answer, data)
    except ValueError:
        return dict(result, diagnostic="invalid checks")
    rejected = []
    for name, count in controls.items():
        control = data if name == "intact" else _sample(topic, seed, name, count)[1]
        if name == "reordered":
            rng = Random(f"shuffle/{topic}/{seed}")
            for rows in control.values():
                rng.shuffle(rows)
        if not _accept(checks, control):
            rejected.append(name)
    missed = [name for name, edits in faults.items() if _accept(checks, _corrupt(data, edits))]
    return dict(result, valid=True, caught=len(faults) - len(missed), accepted=len(controls) - len(rejected),
                diagnostic=f"missed {', '.join(missed) or 'none'}. rejected {', '.join(rejected) or 'none'}")


def calibrate(topic: str, seed: int) -> None:
    """Fail closed if an oracle check becomes redundant or stops matching the fixtures."""
    _, _, good, _ = _sample(topic, seed, "reference", 1)
    # Full reference, then omit each relation independently.
    for i in range(len(good), -1, -1):
        candidate = good[:i] + good[i + 1:]
        s = score(topic, seed, {"checks": candidate})
        if (not s["valid"] or s["accepted"] != s["controls"] or
                (s["caught"] == s["faults"]) != (i == len(good))):
            raise RuntimeError(f"calibration failed for {topic} at check {i}: {s}")
