#!/usr/bin/env python3
"""Read complete HIA uses, block arguments, order and dominance; execute no native code."""
import argparse
import gzip
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from capacity_scan import definitions, pin, require, TYPED, HEADER, BLOCK, params


def operands(text):
    parts = [] if not text else text.split(",")
    require(all(re.fullmatch(r"[A-Za-z_]\w*", x) for x in parts), "simple named operands")
    return parts


def inspect(body):
    header = HEADER.fullmatch(body.splitlines()[0])
    require(header is not None, "complete header")
    blocks, declared, references, edges = {}, {}, [], []
    current = None
    for number, line in enumerate(body.splitlines(), 1):
        if line.startswith("fn "):
            continue
        if line.startswith("block "):
            m = BLOCK.fullmatch(line)
            require(m is not None and m[1] not in blocks, "unique complete block")
            current = m[1]
            blocks[current] = {"parameters": params(m[2]), "line": number}
            for name, kind in params(m[2]):
                require(name not in declared, "unique block parameter declaration")
                declared[name] = {"block": current, "line": number, "type": kind}
            continue
        uses = []
        if " = " in line:
            left, right = line.strip().split(" = ", 1)
            parsed = re.fullmatch(r"([A-Za-z_][\w.]*)\(([^)]*)\)(?: \{.*\})?", right)
            require(parsed is not None, "complete instruction grammar")
            uses = operands(parsed[2])
            for name, kind in TYPED.findall(left):
                require(name not in declared, "unique instruction declaration")
                declared[name] = {"block": current, "line": number, "type": kind}
        elif line.startswith("  branch "):
            parsed = re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", line)
            require(parsed is not None, "complete branch grammar")
            uses = [parsed[1]] + operands(parsed[3]) + operands(parsed[5])
            edges.extend([(current, parsed[2], operands(parsed[3])), (current, parsed[4], operands(parsed[5]))])
        elif line.startswith("  jump "):
            parsed = re.fullmatch(r"  jump (\w+)\(([^)]*)\)", line)
            require(parsed is not None, "complete jump grammar")
            uses = operands(parsed[2])
            edges.append((current, parsed[1], uses))
        elif line.startswith("  ret("):
            parsed = re.fullmatch(r"  ret\(([^)]*)\)", line)
            require(parsed is not None, "complete return grammar")
            uses = operands(parsed[1])
        else:
            require(line in ("end", ""), "every source line classified: " + line)
        references.extend({"variable": name, "line_in_function": number, "block": current,
                           "source_line": line} for name in uses)
    require(header[5] in blocks and blocks[header[5]]["parameters"] == params(header[2]), "entry ABI parameters")
    targets = {name: [] for name in blocks}
    predecessors = {name: set() for name in blocks}
    for origin, target, arguments in edges:
        require(target in blocks, "declared branch target")
        require(len(arguments) == len(blocks[target]["parameters"]), "exact branch argument arity")
        targets[origin].append(target)
        predecessors[target].add(origin)
    reached, todo = set(), [header[5]]
    while todo:
        block = todo.pop()
        if block in reached:
            continue
        reached.add(block)
        todo.extend(targets[block])
    dominance = {name: ({name} if name == header[5] else set(reached)) for name in reached}
    changed = True
    while changed:
        changed = False
        for name in reached - {header[5]}:
            incoming = predecessors[name] & reached
            common = set.intersection(*(dominance[x] for x in incoming)) if incoming else set()
            new = common | {name}
            if dominance[name] != new:
                dominance[name] = new
                changed = True
    missing, forward, nonlocal_uses, not_dominated = [], [], [], []
    for use in references:
        declaration = declared.get(use["variable"])
        if declaration is None:
            missing.append(use)
        elif declaration["block"] == use["block"]:
            if declaration["line"] >= use["line_in_function"]:
                forward.append(use | {"declaration": declaration})
        else:
            record = use | {"declaration": declaration}
            nonlocal_uses.append(record)
            if use["block"] not in reached or declaration["block"] not in dominance[use["block"]]:
                not_dominated.append(record)
    edge_types = []
    for origin, target, arguments in edges:
        for argument, (_, expected) in zip(arguments, blocks[target]["parameters"]):
            if argument in declared and declared[argument]["type"] != expected:
                edge_types.append({"origin": origin, "target": target, "argument": argument,
                                   "actual": declared[argument]["type"], "expected": expected})
    return {"values_declared": len(declared), "blocks": len(blocks), "reachable_blocks": len(reached),
            "operand_uses": len(references), "unbound_uses": missing, "same_block_use_before_definition": forward,
            "cross_block_uses": nonlocal_uses, "cross_block_not_proven_dominated": not_dominated,
            "branch_argument_type_mismatches": edge_types}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--expected-index-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(not args.output.exists(), "fresh review record")
    raw = args.index.read_bytes()
    require(pin(raw)["sha256"] == args.expected_index_sha256, "explicit complete index pin")
    index = json.loads(raw)
    before = {p.relative_to(args.candidate).as_posix(): pin(p.read_bytes()) for p in args.candidate.rglob("*") if p.is_file()}
    require(before == index["files"] and len(before) == 110, "all complete110 inputs")
    source = args.candidate / "source82/tools/current_runtime/source"
    rows, issues = [], []
    for path in [source / "runtime.hepta"] + sorted((source / "units").glob("*.hepta")):
        local = definitions(path.read_bytes())
        for name, body in local.items():
            row = {"path": path.relative_to(args.candidate).as_posix(), "function": name, "body": pin(body), **inspect(body)}
            rows.append(row)
            if any(row[key] for key in ("unbound_uses", "same_block_use_before_definition", "cross_block_not_proven_dominated", "branch_argument_type_mismatches")):
                issues.append(row)
    require(before == {p.relative_to(args.candidate).as_posix(): pin(p.read_bytes()) for p in args.candidate.rglob("*") if p.is_file()}, "all inputs unchanged")
    result = {"schema": "heptatorch.highcomplex.complete-use-def-review.r53.v1",
              "status": "FAIL_USE_DEF_OR_DOMINANCE" if issues else "PASS_COMPLETE_OPERANDS_BOUND",
              "index": pin(raw), "controller": pin(Path(__file__).read_bytes()),
              "files": before, "functions_checked_including_aggregate_copies": len(rows),
              "operand_uses_checked": sum(r["operand_uses"] for r in rows),
              "issues": issues, "rows": rows, "source_unchanged": True, "native_executed": False,
              "scope": "Whole aggregate and all64 physical units; complete operand declarations, block arguments/types, same-block order, and standard CFG dominance. No native or general semantic qualification."}
    payload = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(gzip.compress(payload, mtime=0))
    print(json.dumps({k: result[k] for k in ("status", "functions_checked_including_aggregate_copies", "operand_uses_checked", "issues", "source_unchanged", "native_executed")}))
    print(json.dumps({"output": str(args.output), "pin": pin(args.output.read_bytes())}))
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
