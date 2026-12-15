#!/usr/bin/env python3
"""Append a conservative cross-family contract layer with a whole-parent inverse."""
import argparse
import hashlib
import json
import re
import stat
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT_SHA256 = "e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d"
PARENT_BYTES = 6837493
PARENT_FUNCTIONS = 2191
PREFIX = "cross217220_"
EXPECTED = {
    "cross217220_canonical", "cross217220_exact_storage",
    "cross217220_gradient_contract", "cross217220_leaf_contract",
    "cross217220_existing_view_contract",
}
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)\n]*)\) -> \(([^)\n]*)\)[^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "whole stable input")
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "every complete unique native function")
    return result


def parameters(raw):
    if not raw:
        return []
    values = [p.split(b":") for p in raw.split(b",")]
    need(all(len(p) == 2 and re.fullmatch(rb"\w+", p[0]) for p in values),
         "complete typed argument list")
    return values


def check_ssa(name, raw, signatures):
    blocks = {}
    definitions = []
    for match in re.finditer(rb"^block (\w+)\(([^\n]*)\)$", raw, re.M):
        need(match[1] not in blocks, "unique block: " + name)
        params = parameters(match[2])
        blocks[match[1]] = params
        definitions.extend(p[0] for p in params)
    assignments = re.findall(rb"^  (\w+):\w+ =", raw, re.M)
    definitions += assignments
    need(len(definitions) == len(set(definitions)), "unique complete SSA: " + name)
    local = None
    for line in raw.splitlines():
        block = re.fullmatch(rb"block (\w+)\(([^\n]*)\)", line)
        if block:
            local = dict(parameters(block[2]))
            continue
        if not line.startswith(b"  "):
            continue
        need(local is not None, "instruction in a declared block")
        assignment = re.match(rb"  (\w+):(\w+) = (\S+)\(([^)]*)\)", line)
        if assignment:
            variable, dtype, operation, args = assignment.groups()
            args = args.split(b",") if args else []
            need(all(arg in local for arg in args), "block-local defined operands: " + name)
            if operation == b"call":
                callee = CALL.search(line)
                need(callee is not None and callee[1] in signatures,
                     "whole declared native callee: " + name)
                wanted, result = signatures[callee[1]]
                need([local[arg] for arg in args] == wanted and dtype == result,
                     "exact callee arity and types: " + name)
            need(variable not in local, "single assignment in block")
            local[variable] = dtype
            continue
        if line.startswith(b"  branch "):
            condition = line.split()[1]
            need(local.get(condition) == b"bool", "typed branch condition")
        if line.startswith((b"  branch ", b"  jump ")):
            for target in re.finditer(rb"(\w+)\(([^)]*)\)", line):
                args = target[2].split(b",") if target[2] else []
                need(target[1] in blocks and all(arg in local for arg in args),
                     "existing block and complete defined branch operands")
                need([local[arg] for arg in args] == [p[1] for p in blocks[target[1]]],
                     "exact branch arity and types")
        elif line.startswith(b"  ret("):
            args = line[6:-1].split(b",") if line[6:-1] else []
            need(len(args) == 1 and local.get(args[0]) == b"u64",
                 "one fully defined u64 result")
        else:
            need(False, "unparsed native instruction: " + repr(line))


def compose(parent):
    parent = Path(parent).resolve(strict=True)
    raw = read(parent)
    need(pin(raw) == {"bytes": PARENT_BYTES, "sha256": PARENT_SHA256},
         "exact complete fixed2191 source")
    before = functions(raw)
    need(len(before) == PARENT_FUNCTIONS and not any(n.startswith(PREFIX) for n in before),
         "complete fixed parent and fresh function namespace")
    kernels = read(HERE / "kernels.hepta")
    added = functions(kernels)
    need(set(added) == EXPECTED and b"".join(added.values()) == kernels,
         "all five complete new contract functions and no hidden native text")
    candidate = raw + kernels
    after = functions(candidate)
    need(len(after) == PARENT_FUNCTIONS + len(EXPECTED)
         and set(after) == set(before) | EXPECTED, "entire2196 population")
    need(all(after[name] == body for name, body in before.items()),
         "all2191 complete existing native bodies remain identical")
    need(candidate[:-len(kernels)] == raw
         and hashlib.sha256(candidate[:-len(kernels)]).hexdigest() == PARENT_SHA256,
         "whole byte inverse, including all parent nonfunction text")
    signatures = {}
    for match in FUNCTION.finditer(candidate):
        signatures[match[1]] = ([p[1] for p in parameters(match[2])], match[3])
    old_external = {m[1] for m in CALL.finditer(raw)} - set(signatures)
    new_external = {m[1] for m in CALL.finditer(candidate)} - set(signatures)
    need(old_external == new_external, "no new external dependency")
    for name, body in added.items():
        check_ssa(name, body, signatures)
    protected = ["entry", "command", "state_header", "ua_family", "ua_frame_family",
                 "tensor_row_release", "dtype_original_graph_node_release",
                 "gradient_binding", "gradient_reference_retain", "gradient_reference_release"]
    need(all(name in before and before[name] == after[name] for name in protected),
         "existing session guard and all mutation/release gateways remain exact")
    report = {
        "schema": "heptatorch.cross217220.contract-source.v1",
        "status": "PASS_EXACT_SOURCE_COMPOSITION_AND_TYPED_SSA_ONLY",
        "parent": {"path": str(parent), **pin(raw), "functions": len(before)},
        "candidate": {**pin(candidate), "functions": len(after)},
        "kernels": pin(kernels), "added_functions": {n: pin(b) for n, b in added.items()},
        "parent_functions": {n: pin(b) for n, b in before.items()},
        "whole_parent_byte_inverse": True, "all_parent_bodies_unchanged": True,
        "native_compiler_executed": False, "native_runtime_executed": False,
        "session_guard_changed": False, "cross_family_commands_enabled": False,
        "cross_family_graph_qualified": False,
        "untagged_layout_classification_is_constructor_provenance": False,
        "scope": "Conservative canonical rank5-64 Half/BF16 structural intersection only; no automatic dispatch changes.",
        "required_next": [
            "Explicit provenance for newly admitted mixed view nodes",
            "Common actual edge and leaf accumulation contract with IEEE and Version validation",
            "One ordered release implementation across every admitted node kind",
            "Actual original and mixed-parent native, Torch, Owner, rollback and lifetime qualification",
        ],
    }
    need(read(parent) == raw and read(HERE / "kernels.hepta") == kernels,
         "whole original inputs unchanged throughout composition")
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    candidate, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "aggregate.hepta").open("xb") as stream:
        stream.write(candidate)
    with (args.output / "source-admission.json").open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: report[key] for key in ("status", "candidate", "whole_parent_byte_inverse",
          "native_compiler_executed", "cross_family_commands_enabled", "cross_family_graph_qualified")},
          sort_keys=True))


if __name__ == "__main__":
    main()
