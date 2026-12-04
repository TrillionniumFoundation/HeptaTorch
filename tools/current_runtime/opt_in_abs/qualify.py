#!/usr/bin/env python3
"""Compare scoped native abs to the locked CPU Torch oracle and #114."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

PARENT = "782280331abbfd3904b2857371288aa4a0af8386ce71d54f3be50508bc3a34f5"
CANDIDATE = "7edd4cfc4b92a9a06db7eb0d26e67a8904d070dc40d4a18ec77b4401d09f6073"
OP = 26
HELPERS = {
    32: ("19f7d91ab895c33684211aaa1d7b8ff7fbb8e91750ced4d5b4485bf420770d4f", 39),
    64: ("13993b6e2765d41a86741a39c68bea903087448e3a53a3aca8c3e3f995d06264", 98),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path, name, expected=None):
    if expected and sha(path.read_bytes()) != expected:
        raise ValueError(f"unexpected {name} source")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def error_unchanged(session, commands, code):
    before = session.owner()["bytes"]
    session.error(commands, code)
    assert session.owner()["bytes"] == before


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for arg in ("repository", "parent", "candidate", "output"):
        ap.add_argument("--" + arg, required=True, type=Path)
    a = ap.parse_args()
    if sys.flags.optimize:
        raise RuntimeError("assertions required")
    repo, parent, candidate, out = (p.resolve() for p in (a.repository, a.parent, a.candidate, a.output))
    assert sha(parent.read_bytes()) == PARENT and sha(candidate.read_bytes()) == CANDIDATE
    out.mkdir(parents=True, exist_ok=False)
    wire = load(repo / "tests/integer_tensor_review/wire/protocol.py", "heptatorch_abs_wire")
    sys.path.insert(0, str(repo / "tests"))
    from half_logical.native import Memory

    base = wire.Session(parent, directory=out / "parent")
    native = wire.Session(candidate, directory=out / "candidate")
    rows, oracle_checks, regressions = [], None, 0
    for width, (digest, read) in HELPERS.items():
        helper = load(repo / f"tools/current_runtime/opt_in_frac_f{width}/qualify.py", f"frac{width}", digest)
        helper.OPERATIONS = {OP: "abs"}
        inputs = list(helper.cases())
        # Exercise all vector-body/tail boundaries with signed signaling and
        # quiet NaNs in every lane, not only the predecessor's round thresholds.
        sign = 1 << (width - 1)
        inf = 0x7F800000 if width == 32 else 0x7FF0000000000000
        q = 1 << (22 if width == 32 else 51)
        words = (sign, sign | inf | 1, sign | inf | q | 7, inf | 3, sign | 1, sign | inf, inf)
        for count in (*range(1, 35), 63, 64, 65):
            inputs.append(((count,), tuple(words[i % len(words)] for i in range(count))))
        observed, prov = helper.observe_torch(repo, out, inputs, OP)
        assert oracle_checks is None or oracle_checks == prov["checks"]
        oracle_checks = prov["checks"]
        for (shape, values), (strides, expected) in zip(inputs, observed, strict=True):
            (x,) = base.run([helper.tensor(wire, shape, values)])
            error_unchanged(base, [(3, OP, x["value"])], 4 if width == 32 else 7)
            base.run([(41, x["value"])])
            row = helper.run_positive(wire, Memory, native, shape, values, strides, expected, OP)
            row["dtype"] = f"f{width}"
            rows.append(row)
        # Check the old trunc/floor/ceil/frac entry paths and their actual
        # descriptor/data frames, including NaNs, in equivalent clean sessions.
        old = wire.Session(parent, directory=out / f"prior{width}-parent")
        new = wire.Session(candidate, directory=out / f"prior{width}-candidate")

        def same(commands):
            nonlocal regressions
            packet = wire.packet(commands)
            left, right = old.exchange(packet), new.exchange(packet)
            assert left == right and wire.parse(left)[0] == 0
            regressions += 1
            return wire.parse(left)[1]

        (x,) = same([helper.tensor(wire, (len(words),), words)])
        for code in (19, 20, 21, 22):
            (y,) = same([(3, code, x["value"])])
            same([(13, y["value"]), (read, y["value"], 0, len(words))])
            same([(41, y["value"])])
        same([(41, x["value"])])
        old.finish()
        new.finish()

    h32 = load(repo / "tools/current_runtime/opt_in_frac_f32/qualify.py", "boundary32", HELPERS[32][0])
    (grad,) = native.run([h32.tensor(wire, (2,), (0, 0xBF800000), requires=1)])
    error_unchanged(native, [(3, OP, grad["value"])], 5)
    native.run([(41, grad["value"])])
    (backing,) = native.run([h32.tensor(wire, (4,), (0, 0xBF800000, 1, 0x80000000))])
    for shape, stride, offset in (((2, 2), (1, 2), 0), ((2,), (1,), 1)):
        config = struct.pack("<10Q", len(shape), *shape, *([0] * (4 - len(shape))),
                             *stride, *([0] * (4 - len(shape))), offset)
        (view,) = native.run([(111, backing["value"], wire.Payload(config), 80)])
        error_unchanged(native, [(3, OP, view["value"])], 7)
        native.run([(41, view["value"])])
    native.run([(41, backing["value"])])
    (integer,) = native.run([(97, 2, wire.Payload(struct.pack("<9Q", 1, 0, 1, 0, 0, 0, 160, 8, 1)))])
    error_unchanged(native, [(3, OP, integer["value"])], 7)
    native.run([(41, integer["value"])])

    # Observe retained backing counts without assuming every non-Tensor row
    # belongs to a public resource. The original native ownership audit is
    # mandatory, and no Tensor, Version, Hold, or Generator row survives.
    terminal_counts = {}
    for label, runtime in (("parent", base), ("candidate", native)):
        assert runtime.run([(53,)])[0]["value"] == 1
        counts = Memory(runtime.owner()["bytes"]).live_counts()
        assert all(counts[i] == 0 for i in (0, 2, 3, 6)), counts
        terminal_counts[label] = counts
        runtime.finish()
    report = {
        "status": "SCOPED_PASS", "operator": "aten::abs(Tensor)", "wire": [3, OP],
        "parent_sha256": PARENT, "candidate_sha256": CANDIDATE, "oracle_checks": oracle_checks,
        "cases": {f"f{w}": sum(r["dtype"] == f"f{w}" for r in rows) for w in HELPERS},
        "elements": {f"f{w}": sum(r["elements"] for r in rows if r["dtype"] == f"f{w}") for w in HELPERS},
        "parent_refusals_with_unchanged_owners": len(rows),
        "candidate_boundary_refusals_with_unchanged_owners": 4,
        "previous_byte_exact_frames": regressions, "terminal_live_counts": terminal_counts,
        "canonical_credit": False, "rows": rows,
    }
    (out / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
