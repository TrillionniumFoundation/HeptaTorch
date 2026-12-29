#!/usr/bin/env python3
"""Read-only same-unit whole-body alpha-equivalence scan; no source installation."""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
import lzma
from pathlib import Path
import re


HEADER = re.compile(r"^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)$")
BLOCK = re.compile(r"^block (\w+)\(([^)]*)\)$")
TOKEN = re.compile(r"(?<![\w.])[A-Za-z_]\w*(?![\w.])")
TYPED = re.compile(r"\b([A-Za-z_]\w*):([A-Za-z_]\w*)\b")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def definitions(raw):
    lines = raw.decode().splitlines(keepends=True)
    found = {}
    i = 0
    while i < len(lines):
        if lines[i].startswith("fn ") and " external()" not in lines[i]:
            start = i
            header = HEADER.fullmatch(lines[i].rstrip("\n"))
            require(header is not None, "complete supported HIA header")
            name = header[1]
            while i < len(lines) and lines[i] != "end\n":
                i += 1
            require(i < len(lines) and name not in found, "one complete unique definition")
            found[name] = "".join(lines[start:i + 1])
        i += 1
    return found


def params(text):
    values = [] if not text else [tuple(x.split(":")) for x in text.split(",")]
    require(all(len(x) == 2 and re.fullmatch(r"\w+", x[0]) and re.fullmatch(r"\w+", x[1]) for x in values), "typed parameters")
    return values


def normalize(body):
    lines = body.splitlines(keepends=True)
    header = HEADER.fullmatch(lines[0].rstrip("\n"))
    require(header is not None, "supported complete header")
    variables, types, labels = {}, {}, {}

    def declare(name, kind):
        if name not in variables:
            variables[name] = "VAR_" + str(len(variables))
            types[name] = kind
        require(types[name] == kind, "consistent variable type")

    for name, kind in params(header[2]):
        declare(name, kind)
    for line in lines[1:]:
        block = BLOCK.fullmatch(line.rstrip("\n"))
        if block:
            require(block[1] not in labels, "unique block label")
            labels[block[1]] = "BLOCK_" + str(len(labels))
            for name, kind in params(block[2]):
                declare(name, kind)
        elif " = " in line:
            for name, kind in TYPED.findall(line.split(" = ", 1)[0]):
                declare(name, kind)
    require(set(variables).isdisjoint(labels), "disjoint value and label namespaces")
    mapping = variables | labels
    normalized = []
    for i, line in enumerate(lines):
        prefix, separator, attributes = line.partition(" {")
        if i == 0:
            prefix = prefix.replace("fn " + header[1] + "(", "fn FUNCTION(", 1)
        prefix = TOKEN.sub(lambda m: mapping.get(m[0], m[0]), prefix)
        normalized.append(prefix + separator + attributes)
    return "".join(normalized), variables, labels, header


def calls(body):
    found = []
    for line in body.splitlines():
        if " = call(" in line:
            require(" {" in line, "literal call attribute")
            attributes = json.loads(line.partition(" {")[1] + line.partition(" {")[2])
            require(set(attributes) == {"function"} and isinstance(attributes["function"], str), "exact call target")
            found.append(attributes["function"])
    return sorted(set(found))


def reachable(graph, start, forbidden):
    active, done = set(), set()

    def visit(name):
        require(name != forbidden, "canonical reaches alias")
        require(name in graph, "unknown reachable call target")
        if name in done:
            return
        require(name not in active, "reachable call cycle")
        active.add(name)
        for target in graph[name]:
            visit(target)
        active.remove(name)
        done.add(name)

    visit(start)
    return sorted(done)


def wrapper(body, target):
    lines = body.splitlines()
    header = HEADER.fullmatch(lines[0])
    require(header[3] == "u64", "single u64 result")
    require(lines[1] == "block " + header[5] + "(" + header[2] + ")", "identity original entry parameters")
    arguments = [name for name, kind in params(header[2])]
    value = "r53_exact_forward_result"
    require(value not in arguments, "fresh result")
    return (lines[0] + "\n" + lines[1] + "\n  " + value + ":u64 = call(" + ",".join(arguments)
            + ') {"function":"' + target + '"}\n  ret(' + value + ")\nend\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--patch-spec", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    require(not args.output.exists(), "fresh review output")
    spec_raw = args.patch_spec.read_bytes()
    spec = json.loads(lzma.decompress(spec_raw))
    candidate = args.candidate.resolve(strict=True)
    actual = {x.relative_to(candidate).as_posix(): pin(x.read_bytes()) for x in candidate.rglob("*") if x.is_file()}
    require(actual == spec["after_files"], "all exact frozen 110 candidate files")
    definitions_by_name, owners, units, groups, rejected = {}, {}, {}, defaultdict(list), []
    unit_definitions, exported = {}, {}
    for path in sorted((candidate / "source82/tools/current_runtime/source/units").glob("*.hepta")):
        raw = path.read_bytes()
        local = definitions(raw)
        unit_definitions[path.name] = local
        units[path.name] = pin(raw)
        exports = re.findall(r"^exports\(([^)]*)\)$", raw.decode(), re.M)
        require(len(exports) == 1, "one complete physical unit export list")
        for name in exports[0].split(",") if exports[0] else []:
            require(name in local and name not in exported, "one exact exported owner")
            exported[name] = path.name + "::" + name
        for name, body in local.items():
            key = path.name + "::" + name
            require(key not in definitions_by_name, "one physical local function owner")
            definitions_by_name[key], owners[key] = body, path.name
            try:
                normalized, variables, labels, header = normalize(body)
            except ValueError as error:
                rejected.append({"name": name, "reason": str(error)})
                continue
            groups[(path.name, normalized)].append(key)
    require(len(units) == 64, "all64 physical units")
    graph = {}
    for key, body in definitions_by_name.items():
        owner = owners[key]
        graph[key] = []
        for target in calls(body):
            if target in unit_definitions[owner]:
                graph[key].append(owner + "::" + target)
            else:
                require(target in exported, "exact external export resolution")
                graph[key].append(exported[target])
    unknown = {target for edges in graph.values() for target in edges if target not in graph}
    require(not unknown, "complete literal call graph")
    selected = []
    for (owner, normalized), names in sorted(groups.items()):
        if len(names) < 2:
            continue
        canonical_key = sorted(names)[0]
        canonical = canonical_key.split("::", 1)[1]
        canonical_body = definitions_by_name[canonical_key]
        for alias_key in sorted(names)[1:]:
            name = alias_key.split("::", 1)[1]
            body = definitions_by_name[alias_key]
            assignments = len(re.findall(r"^  .* = ", body, re.M))
            if assignments <= 1:
                continue
            try:
                after = wrapper(body, canonical)
                reach = reachable(graph, canonical_key, alias_key)
            except ValueError as error:
                rejected.append({"name": name, "canonical": canonical, "reason": str(error)})
                continue
            left, left_values, left_labels, hleft = normalize(body)
            right, right_values, right_labels, hright = normalize(canonical_body)
            require(left == right, "independent entire alpha-normalized equality")
            inverse_values = {v: k for k, v in right_values.items()}
            inverse_labels = {v: k for k, v in right_labels.items()}
            mapping = {k: inverse_values[v] for k, v in left_values.items()} | {k: inverse_labels[v] for k, v in left_labels.items()}
            renamed = []
            for i, line in enumerate(body.splitlines(keepends=True)):
                prefix, separator, attributes = line.partition(" {")
                if i == 0:
                    prefix = prefix.replace("fn " + name + "(", "fn " + canonical + "(", 1)
                renamed.append(TOKEN.sub(lambda m: mapping.get(m[0], m[0]), prefix) + separator + attributes)
            require("".join(renamed) == canonical_body, "whole original bytes after explicit bijection")
            require(after.splitlines()[0] == body.splitlines()[0], "wrapper exact original ABI and effects")
            selected.append({"alias": name, "canonical": canonical, "physical_unit": owner,
                             "alias_graph_key": alias_key, "canonical_graph_key": canonical_key,
                             "physical_unit_pin": units[owner], "before": {"text": body, **pin(body)},
                             "canonical_before": {"text": canonical_body, **pin(canonical_body)},
                             "after_proposal": {"text": after, **pin(after)}, "name_bijection": mapping,
                             "normalized": pin(left), "whole_body_bijection_bytes_equal": True,
                             "signature_and_effects_preserved": True, "identity_call_argument_order": [n for n, t in params(hleft[2])],
                             "original_canonical_reachable": reach, "instructions_saved": assignments - 1,
                             "blocks_saved": len(left_labels) - 1})
    combined_graph = {name: list(edges) for name, edges in graph.items()}
    for row in selected:
        combined_graph[row["alias_graph_key"]] = [row["canonical_graph_key"]]
    for row in selected:
        row["combined_canonical_reachable"] = reachable(combined_graph, row["canonical_graph_key"], row["alias_graph_key"])
        row["combined_no_alias_reentry_or_cycle"] = True
    require(actual == {x.relative_to(candidate).as_posix(): pin(x.read_bytes()) for x in candidate.rglob("*") if x.is_file()}, "all candidate files unchanged")
    result = {"schema": "heptatorch.highcomplex.same-unit-alpha-review.r53.v1",
              "status": "PASS_STATIC_WHOLE_BODY_EQUIVALENCE_SCAN_ONLY", "controller": pin(Path(__file__).read_bytes()),
              "patch_spec": pin(spec_raw), "patch_spec_decoded": pin(lzma.decompress(spec_raw)),
              "candidate_files": actual, "units": units, "unit_count": len(units),
              "graph_function_count": len(graph), "call_graph": graph, "graph_complete": not unknown,
              "candidates": selected, "candidate_count": len(selected), "rejected": rejected,
              "proposed_instructions_saved": sum(r["instructions_saved"] for r in selected),
              "proposed_blocks_saved": sum(r["blocks_saved"] for r in selected),
              "source_modified": False, "native_executed": False, "actual_image_bytes_saved": None,
              "actual_stack_delta": None, "runtime_qualified": False, "full_pytorch_rewrite_complete": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    args.output.write_bytes(gzip.compress(payload, mtime=0))
    print(json.dumps({k: result[k] for k in ("status", "unit_count", "graph_function_count", "candidate_count", "proposed_instructions_saved", "proposed_blocks_saved", "source_modified", "native_executed")}))
    print(json.dumps({"output": str(args.output), "pin": pin(args.output.read_bytes())}))


if __name__ == "__main__":
    main()
