#!/usr/bin/env python3
"""Retain all original six-dtype recipes while adding explicit32-bit logical inputs."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "80e675670887509d4eb436d88892208fe1ec96ea986c7b53151ea19e7c69db55"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def check():
    need(__debug__, "all assertions enabled")
    ledger_raw = (HERE / "source-edits.json").read_bytes()
    need(identity(ledger_raw)["sha256"] == LEDGER_SHA, "entire fixed reference source ledger")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.int32-logical.complete-reference-derivations.v1"
         and len(ledger["files"]) == 6, "all six complete original reference producers")
    bound, proofs = {}, {}
    def read(path):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        need(bound.setdefault(str(path), identity(raw)) == identity(raw), "whole input unchanged")
        return raw
    read(HERE / "source-edits.json")
    for relative, row in ledger["files"].items():
        original = read(ROOT / row["original_path"])
        current = read(ROOT / relative)
        need(identity(original) == row["original"] and identity(current) == row["derived"],
             "complete original and extended physical producer")
        body, offsets = original, []
        for edit in row["edits"]:
            old, new, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(old != new and count > 0 and body.count(old) == count, "every exact source edit")
            cursor = 0
            for _ in range(count):
                at = body.index(old, cursor)
                body = body[:at] + new + body[at+len(old):]
                offsets.append((at, old, new))
                cursor = at + len(new)
        need(body == current, "entire current physical file derived")
        for at, old, new in reversed(offsets):
            need(body[at:at+len(new)] == new, "whole source inverse offset")
            body = body[:at] + old + body[at+len(new):]
        need(body == original, "every original producer byte restored")
        ast.parse(current, filename=relative)
        proofs[relative] = dict(original=row["original"], derived=row["derived"],
                                complete_original_source_inverse=True, edits=len(offsets))
    populations = {}
    for family, old_package, total, added, reductions in (
        (230, "rankn_logical_reduce230_v1", 568, 79, 1704),
        (231, "rankn_logical_axes231_v1", 330, 45, 13960),
    ):
        old = load(ROOT / "tests" / old_package / "cases.py", "int32_complete_old_" + str(family))
        current = load(ROOT / "tests" / ("rankn_int32_logical" + str(family) + "_v1") / "cases.py",
                       "int32_complete_current_" + str(family))
        original_rows, rows = old.cases(), current.cases()
        extra = [row for row in rows if row["dtype"] == 7]
        need(len(rows) == len({row["id"] for row in rows}) == total and len(extra) == added,
             "exact entire extended population")
        need([row for row in rows if row["dtype"] != 7] == original_rows,
             "every original recipe retained in its complete original relative order")
        need(current.grad_input_cases() == old.grad_input_cases()
             and len(current.grad_input_cases()) == 5,
             "all original F32/Half/BF16 gradient inputs retained exactly")
        need(current.WIDTH[7] == 4 and current.NAMES[7] == "int32"
             and {k:v for k,v in current.WIDTH.items() if k != 7} == old.WIDTH
             and {k:v for k,v in current.NAMES.items() if k != 7} == old.NAMES,
             "one explicit signed32-bit dtype with all existing types unchanged")
        for row in extra:
            raw = bytes.fromhex(row["physical_hex"])
            need(row["width"] == 4 and len(raw) == 4 * row["storage_elements"],
                 "complete new physical input has exact32-bit element width")
        calls = 3 * len(rows) if family == 230 else sum(len(current.reductions(row)) for row in rows)
        need(calls == reductions, "all original and added logical invocations counted")
        if family == 231:
            need(current.invalid_axes() == old.invalid_axes() and len(current.invalid_axes()) == 105,
                 "all original actual-reference normalized-axis refusals retained")
            need(all(current.reductions(row) == old.reductions(row) for row in original_rows),
                 "every original dimension argument and keepdim choice retained")
        populations[str(family)] = dict(original_cases=len(original_rows), added_Int32_cases=added,
            total_cases=total, native_reduction_population=calls,
            original_grad_input_cases=5, all_original_recipes_preserved=True,
            population_sha256=current.digest(rows))
    for path in HERE.glob("*.py"):
        ast.parse(read(path), filename=str(path))
    for path, expected in bound.items():
        need(identity(Path(path).read_bytes()) == expected, "all complete source inputs unchanged")
    return dict(schema="heptatorch.int32-logical.complete-source.v1",
        status="PASS_COMPLETE_ORIGINAL_AND_INT32_LOGICAL_RECIPES",
        complete_source_inverses=proofs, populations=populations, complete_inputs=bound,
        native_executed=False, actual_reference_executed=False, full_pytorch_rewrite_complete=False)


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k:report[k] for k in ("status", "populations")}, sort_keys=True))


if __name__ == "__main__":
    main()
