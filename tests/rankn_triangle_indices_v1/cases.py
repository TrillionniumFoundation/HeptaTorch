"""Frozen constructor inputs; mathematical boundary cases are separately named."""
import hashlib
import json
import struct

MIN = -(1 << 63)
MAX = (1 << 63) - 1


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def cases():
    inputs = {(a, r, c, k) for a in (1, 2) for r in range(9) for c in range(9)
              for k in (-10, -3, -1, 0, 1, 3, 10)}
    inputs.update((a, r, c, k) for a in (1, 2)
                  for r, c in ((1, 31), (31, 1), (3, 17), (17, 3), (7, 19),
                               (19, 7), (16, 16), (31, 31))
                  for k in (-40, -19, -8, -2, -1, 0, 1, 2, 8, 19, 40))
    inputs.update((a, r, c, 0) for a in (1, 2)
                  for r, c in ((-1, 2), (2, -1), (-1, 0), (0, -1)))
    return [dict(id=f"a{a}-r{r}-c{c}-k{k}", action=a, rows=r, columns=c, diagonal=k)
            for a, r, c, k in sorted(inputs)]


def boundaries():
    rows = []
    def add(name, a, r, c, k, pairs=None, status=0):
        row = dict(id="boundary-" + name, action=a, rows=r, columns=c,
                   diagonal=k, expected_status=status, mathematical_boundary=True)
        if pairs is not None:
            row["pairs"] = pairs
        rows.append(row)
    for a in (1, 2):
        for k in (MIN, MIN + 1, MAX - 1, MAX):
            for r, c in ((0, 5), (5, 0), (1, 1), (3, 7), (7, 3)):
                add(f"extreme-{a}-{r}-{c}-{k}", a, r, c, k)
    add("huge-lower-empty", 1, MAX, MAX, MIN, [])
    add("huge-upper-empty", 2, MAX, MAX, MAX, [])
    add("huge-lower-single", 1, MAX, MAX, -(MAX - 1), [[MAX - 1, 0]])
    add("huge-upper-single", 2, MAX, MAX, MAX - 1, [[0, MAX - 1]])
    add("huge-lower-three", 1, MAX, MAX, -(MAX - 2),
        [[MAX - 2, 0], [MAX - 1, 0], [MAX - 1, 1]])
    add("huge-upper-three", 2, MAX, MAX, MAX - 2,
        [[0, MAX - 2], [0, MAX - 1], [1, MAX - 1]])
    for a in (1, 2):
        k = MAX if a == 1 else MIN
        add(f"over-pair-limit-{a}", a, 1, 8388609, k, status=2)
        add(f"huge-full-count-{a}", a, MAX, MAX, k, status=2)
    return rows


def expected(row):
    status = row.get("expected_status", 2 if min(row["rows"], row["columns"]) < 0 else 0)
    if status:
        return dict(status=status)
    pairs = row.get("pairs")
    if pairs is None:
        pairs = [(i, j) for i in range(row["rows"]) for j in range(row["columns"])
                 if (j - i <= row["diagonal"] if row["action"] == 1 else j - i >= row["diagonal"])]
    n = len(pairs)
    flat = [p[0] for p in pairs] + [p[1] for p in pairs]
    raw = struct.pack("<" + "q" * len(flat), *flat).hex()
    return dict(status=0, result=dict(dtype=2, shape=[2, n], strides=[max(1, n), 1],
                offset=0, numel=2 * n, width=8, storage_bytes=16 * n,
                physical_hex=raw, logical_hex=raw, version=0))


def coverage(rows):
    return dict(cases=len(rows), actions=[1, 2], dtype_ids=[2],
                invalid_dimensions=sum(min(r["rows"], r["columns"]) < 0 for r in rows),
                empty_dimensions=sum(min(r["rows"], r["columns"]) == 0 for r in rows))
