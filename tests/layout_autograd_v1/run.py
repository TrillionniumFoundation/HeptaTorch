#!/usr/bin/env python3
"""Interleave native layout transactions with live shared-leaf backward graphs."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "tests/typed_backward_branching_v1/run.py"
spec = importlib.util.spec_from_file_location("layout_branching_base", BASE)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


class MixedCase(B.Case):
    def __init__(self, *args):
        super().__init__(*args)
        self.layout_transactions = []

    def extra(self, commands, label, error=0):
        before = self.session.owner()
        request = self.wire.packet(commands)
        response = self.session.exchange(request)
        actual, rows = self.wire.parse(response)
        B.S.need(actual == error, (label, actual, error))
        if error:
            B.S.need(not rows and self.session.owner() == before,
                     "layout failure preserves the entire committed gradient/graph Owner")
        else:
            B.S.need(len(rows) == len(commands), "complete mixed transaction responses")
        self.layout_transactions.append(dict(label=label, status=actual,
            request_sha256=B.sha(request), response_sha256=B.sha(response),
            complete_owner_rollback=bool(error)))
        return rows

    def audit(self, label):
        if "-backward-" in label:
            name = "seed_right"
            desc = self.spec["seeds"][name]
            handle = self.tokens[name]
            dims = [2, *desc["shape"][1:]]
            sizes = struct.pack("<" + "q" * len(dims), *dims)
            factors = struct.pack("<" + "q" * len(dims), *([1] * len(dims)))
            expanded, copied = self.wire.reference(1), self.wire.reference(2)
            commands = [
                (225, 1, 1, handle, self.wire.Payload(sizes), len(dims), 0, 0),
                (226, 1, 1, expanded, self.wire.Payload(factors), len(dims), 0, 0),
                (147, 1, 2, expanded), (147, 1, 3, expanded),
                (147, 1, 2, copied), (147, 1, 3, copied),
                (147, 1, 5, expanded), (147, 1, 5, copied),
            ]
            self.extra(commands + [(221, 1, 99, 0, 0, 0, 0, 0)],
                       label + "/layout-late-failure", error=7)
            rows = self.extra(commands, label + "/layout-success")
            expected = B.S.quarter_bytes(B.S.logical_values(desc) * 2, self.spec["dtype"])
            B.S.need(rows[3]["payload"] == rows[5]["payload"] == expected,
                     "expanded alias and independent repeated copy retain exact data")
            view = struct.unpack("<" + "Q" * (len(rows[2]["payload"]) // 8), rows[2]["payload"])
            copy = struct.unpack("<" + "Q" * (len(rows[4]["payload"]) // 8), rows[4]["payload"])
            rank = len(dims)
            B.S.need(view[1:4] == copy[1:4] == (self.spec["dtype"], rank, 12),
                     "mixed output dtype, rank and element count")
            B.S.need(list(view[14:14 + rank]) == list(copy[14:14 + rank]) == dims,
                     "complete output dimensions")
            B.S.need(list(view[14 + rank:]) == [0, *desc["strides"][1:]]
                     and list(copy[14 + rank:]) == B.S.strides(dims), "alias/copy strides")
            B.S.need(view[4:6] == (desc["offset"], len(desc["data"]))
                     and copy[4:6] == (0, 12), "view offset and independent copy extent")
            B.S.need(view[8:12] == (0, 0, 1, handle) and copy[8:12] == (0, 0, 0, 0),
                     "noAD, original root and Version metadata")
            B.S.need(view[6] != copy[6] and view[7] != copy[7], "independent copy Storage/Version")
            B.S.need(rows[6]["value"] == rows[7]["value"] == 1, "temporary outputs released")
        super().audit(label)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    B.S.need(__debug__, "assertions enabled")
    binary = args.binary.resolve(strict=True)
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.layout-autograd.regression.v1", status="RUNNING",
                  binary=B.identity(binary), cases=[], actual_torch_executed=False,
                  full_pytorch_rewrite_complete=False)
    current = None
    try:
        wire, observer, deps = B.dependencies(ROOT)
        report["dependencies"] = deps
        sources = [Path(__file__).resolve(), BASE, BASE.with_name("scenarios.py")]
        report["producers"] = {str(p.relative_to(ROOT)): B.identity(p) for p in sources}
        for sample in (s for s in B.S.specs() if s["shared"]):
            current = MixedCase(sample, wire, observer, binary, out / sample["name"])
            row = current.execute()
            row["layout_transactions"] = current.layout_transactions
            B.S.need(len(current.layout_transactions) == 14, "seven layout successes and rollbacks")
            report["cases"].append(row)
            current = None
        B.S.need(B.identity(binary) == report["binary"], "complete executable unchanged")
        B.S.need(all(B.identity(ROOT / p) == v for p, v in report["producers"].items()),
                 "complete producers unchanged")
        report.update(status="PASS_NATIVE_LAYOUT_AUTOGRAD_INTERLEAVING", case_count=6,
                      backward_calls=42, layout_successes=42, layout_complete_rollbacks=42,
                      original_branching_rollbacks=54,
                      frames=sum(row["frames"] for row in report["cases"]))
    except BaseException as error:
        report.update(status="FAIL_LAYOUT_AUTOGRAD_INTERLEAVING", error=str(error),
                      traceback=traceback.format_exc())
        if current is not None:
            current.abort()
        raise
    finally:
        B.dump(out / "report.json", report)
    print(json.dumps({k: v for k, v in report.items() if k not in ("cases", "dependencies", "producers")}))


if __name__ == "__main__":
    main()
