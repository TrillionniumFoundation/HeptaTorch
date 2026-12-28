#!/usr/bin/env python3
"""Exact release-branch controls plus native malformed-request comparisons.

The finite model executes the complete changed function and its unchanged
selectors. The legacy view validator, complete chain validator, and previous
release layer are explicit call boundaries, not simulated Owner qualification.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import struct
import sys

FUNCTION = "unifiedhalf2876_previous_tensor_row_release"
SELECTORS = ("typedview2765_view_selected", "typedviewinline2776_previous_view_selected",
             "typedviewinline2776_view_selected")
CUTPOINTS = ("typedview2765_view_valid", "stridedretain60025_chain_depth",
             "typedview2765_previous_tensor_row_release")


def need(condition, label):
    if not condition:
        raise AssertionError(label)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def functions(assembly):
    raw = (assembly / "source82/tools/current_runtime/source/runtime.hepta").read_bytes()
    return {m[1]: m[0] for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n", raw.decode(), re.M)}


class BranchVM:
    def __init__(self, bodies, fields, legacy=0, chain=1):
        self.bodies, self.fields, self.legacy, self.chain = bodies, fields, legacy, chain
        self.trace, self.error, self.steps = [], 0, 0
        self.memory = {8: 3, **{4096 + offset: value for offset, value in fields.items()}}

    def call(self, name, args):
        self.trace.append((name, tuple(args)))
        if name == "dptr":
            need(args == [0, 1], "known bounded fixture descriptor")
            return 4096
        if name == "r43_local_getw_scan3920v1_04":
            need(args[1] in self.memory, "initialized exact fixture word")
            return self.memory[args[1]]
        if name == "typedview2765_view_valid":
            return self.legacy
        if name == "stridedretain60025_chain_depth":
            return self.chain
        if name == "typedview2765_previous_tensor_row_release":
            return 97
        if name == "terror":
            self.error = args[1]
            return 0
        need(name in self.bodies, "only declared complete function bodies")
        text = self.bodies[name]
        blocks = {}
        for match in re.finditer(r"^block (\w+)\(([^\n]*)\)\n([\s\S]*?)(?=^block |^end\n)", text, re.M):
            blocks[match[1]] = ([p.split(":")[0] for p in match[2].split(",") if p], match[3].splitlines())
        block = re.search(r" entry\((\w+)\)", text)[1]
        current = args
        while True:
            params, lines = blocks[block]
            need(len(params) == len(current), "exact block argument count")
            registers = dict(zip(params, current))
            for line in lines:
                line = line.strip()
                self.steps += 1
                need(self.steps < 1000, "finite complete branch execution")
                instruction = re.fullmatch(r"(\w+):\w+ = ([\w.]+)\(([^)]*)\)(?: (.*))?", line)
                if instruction:
                    dst, op, operands, attributes = instruction.groups()
                    vals = [registers[v] for v in operands.split(",") if v]
                    attr = json.loads(attributes) if attributes else {}
                    if op == "const": result = attr["value"]
                    elif op == "call": result = self.call(attr["function"], vals)
                    elif op == "int.add.wrap": result = (vals[0] + vals[1]) & ((1 << 64) - 1)
                    elif op == "bool.and": result = vals[0] and vals[1]
                    elif op == "bool.or": result = vals[0] or vals[1]
                    elif op == "select": result = vals[1] if vals[0] else vals[2]
                    elif op == "compare.eq": result = vals[0] == vals[1]
                    elif op == "compare.ne": result = vals[0] != vals[1]
                    elif op == "compare.gt": result = vals[0] > vals[1]
                    elif op == "compare.ge": result = vals[0] >= vals[1]
                    elif op == "compare.lt": result = vals[0] < vals[1]
                    elif op == "compare.le": result = vals[0] <= vals[1]
                    else: raise AssertionError("unmodeled instruction " + op)
                    registers[dst] = result
                    continue
                branch = re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", line)
                if branch:
                    condition, yes, ya, no, na = branch.groups()
                    block, actual = (yes, ya) if registers[condition] else (no, na)
                    current = [registers[v] for v in actual.split(",") if v]
                    break
                ret = re.fullmatch(r"ret\((\w+)\)", line)
                need(ret is not None, "complete supported terminator")
                return registers[ret[1]]
            else:
                raise AssertionError("missing terminator")


def model(before, after):
    changed = [n for n in before if before[n] != after[n]]
    need(set(before) == set(after) and changed == [FUNCTION], "only intended complete function changed")
    names = (FUNCTION, *SELECTORS)
    rows = []
    default = {0: 5, 32: 1, 40: 44, 176: 112, 200: 0, 208: 1, 240: 1, 304: 1, 576: 5}

    def check(label, edits, legacy, chain, expected, old_expected, same_trace=False):
        fields = {**default, **edits}
        old, new = (BranchVM({n: body[n] for n in names}, fields, legacy, chain) for body in (before, after))
        actual = (new.call(FUNCTION, [0, 1]), new.error)
        original = (old.call(FUNCTION, [0, 1]), old.error)
        need(actual == expected and original == old_expected, "control " + label)
        if same_trace:
            need(new.trace == old.trace, "legacy instruction-call trace retained " + label)
        rows.append({"label": label, "fields": fields, "legacy_validator": legacy,
                     "chain_validator_depth": chain, "before": original, "after": actual,
                     "legacy_trace_identical": new.trace == old.trace,
                     "chain_called": any(n == CUTPOINTS[1] for n, args in new.trace),
                     "trace": new.trace})

    for dtype, rank, origin in itertools.product((5, 6), (5, 6, 64), (112, 113)):
        check(f"strict_named_accept_{dtype}_{rank}_{origin}", {0: rank, 176: origin, 576: dtype}, 0, 1, (1, 0), (0, 9))
        check(f"strict_chain_reject_{dtype}_{rank}_{origin}", {0: rank, 176: origin, 576: dtype}, 0, 0, (0, 9), (0, 9))
    for rank, origin in itertools.product((0, 1, 4), (112, 113)):
        check(f"low_rank_reject_{rank}_{origin}", {0: rank, 176: origin}, 0, 1, (0, 9), (0, 9))
    for origin in (0, 1, 111, 114, 65535):
        check(f"other_origin_reject_{origin}", {176: origin}, 0, 1, (0, 9), (0, 9))
    for offset, value in ((200, 1), (208, 0), (32, 0), (40, 43), (240, 0), (304, 0), (576, 4), (576, 7), (0, 65)):
        check(f"original_delegation_{offset}_{value}", {offset: value}, 0, 1, (97, 0), (97, 0), True)
    for rank, origin in itertools.product((0, 4, 5, 64), (0, 112, 113)):
        check(f"legacy_valid_preserved_{rank}_{origin}", {0: rank, 176: origin}, 1, 0, (1, 0), (1, 0), True)
    return {"status": "PASS_EXACT_BRANCH_MODEL", "cases": rows, "case_count": len(rows),
            "executed_complete_bodies": {n: pin(after[n].encode()) for n in names},
            "unchanged_explicit_call_boundaries": {n: pin(after[n].encode()) for n in CUTPOINTS},
            "limitation": "Legacy validator and complete chain validator returns are controlled call boundaries. This checks routing and refusal preservation, not their full Owner obligations or native execution."}


def native_controls(module, binary, output):
    image = pin(binary.read_bytes())
    rows = []
    for dtype in ("float16", "bfloat16"):
        session = module.TensorSession(str(binary), expected_sha256=image["sha256"],
                                       trace_directory=output / dtype, timeout=10)
        root = None
        try:
            raw = bytes.fromhex("003c0040003800bc00c00000" if dtype == "float16" else "803f0040003f80bf00c00000")
            root = session.from_bytes(raw, (1, 1, 1, 2, 3), dtype=getattr(module, dtype), requires_grad=True)
            before = root.metadata()
            need(session.audit(), "live constructed root audit")
            from heptatorch._native import NativeError, Payload
            calls = [
                ("duplicate_permutation_axis", (159, 1, 2, root._handle, Payload(struct.pack("<5q", 0, 1, 2, 4, 4)), 5)),
                ("out_of_range_permutation_axis", (159, 1, 2, root._handle, Payload(struct.pack("<5q", 0, 1, 2, 3, 5)), 5)),
                ("wrong_root_incarnation", (159, 1, 2, root._handle ^ (1 << 32), Payload(struct.pack("<5q", 0, 1, 2, 4, 3)), 5)),
                ("unsupported_view_action", (159, 1, 99, root._handle, 0, 0)),
            ]
            for label, args in calls:
                try:
                    session.native.command(*args)
                except NativeError as error:
                    rows.append({"dtype": dtype, "label": label, "native_status": error.status})
                else:
                    raise AssertionError("malformed native request accepted: " + label)
                need(session.audit(), "live audit after rejected " + label)
                need(root.metadata() == before, "root metadata unchanged by " + label)
            view = root.permute((0, 1, 2, 4, 3))
            stale = view._handle
            need(session.audit(), "valid view remains supported")
            view.release()
            need(session.audit(), "view release audit before stale-handle rejection")
            try:
                session.native.command(147, 1, 5, stale)
            except NativeError as error:
                rows.append({"dtype": dtype, "label": "already_released_view_handle", "native_status": error.status})
            else:
                raise AssertionError("stale native handle accepted")
            need(session.audit(), "live audit after stale native handle")
            need(root.metadata() == before, "root metadata unchanged by rejected stale handle")
        finally:
            if root is not None:
                root.release()
            need(session.audit(), "final native controls audit")
            session.close()
    need(pin(binary.read_bytes()) == image, "native image unchanged")
    return {"image": {"path": str(binary), **image}, "cases": rows, "case_count": len(rows),
            "live_and_cleanup_audits_passed": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ("before-assembly", "after-assembly", "before-build", "after-build", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "use -I -S -B without optimization")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    before, after = (functions(p.resolve(strict=True)) for p in (args.before_assembly, args.after_assembly))
    report = {"schema": "heptatorch.highrank-half-view-release-controls.r50.v1",
              "model": model(before, after), "native": {}, "whole_owner_wire_qualification": False}
    (output / "MODEL.json").write_text(json.dumps(report["model"], sort_keys=True, indent=2) + "\n")
    for group in ("client14", "canonical-client14"):
        left = {str(p.relative_to(args.before_assembly / group)): pin(p.read_bytes())
                for p in sorted((args.before_assembly / group).rglob("*")) if p.is_file()}
        right = {str(p.relative_to(args.after_assembly / group)): pin(p.read_bytes())
                 for p in sorted((args.after_assembly / group).rglob("*")) if p.is_file()}
        need(len(left) == 14 and left == right, "complete unchanged clients")
    sys.path.insert(0, str((args.after_assembly / "client14").resolve()))
    import heptatorch
    for name, build in (("before", args.before_build), ("after", args.after_build)):
        report["native"][name] = native_controls(heptatorch, (build / "heptatorch").resolve(strict=True), output / name)
        (output / (name.upper() + "_NATIVE.json")).write_text(json.dumps(report["native"][name], sort_keys=True, indent=2) + "\n")
    need(report["native"]["before"]["cases"] == report["native"]["after"]["cases"], "all rejected native statuses preserved")
    report["status"] = "PASS_BRANCH_AND_NATIVE_REFUSAL_CONTROLS"
    (output / "REPORT.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "model_cases": report["model"]["case_count"],
                      "native_before_cases": report["native"]["before"]["case_count"],
                      "native_after_cases": report["native"]["after"]["case_count"]}))


if __name__ == "__main__":
    main()
