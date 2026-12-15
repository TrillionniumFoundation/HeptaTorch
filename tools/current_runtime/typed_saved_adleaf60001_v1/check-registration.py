#!/usr/bin/env python3
"""Check the independent Saved AD-leaf extension60001; preserve main225..229 allocation."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CONST = re.compile(rb'^  (\w+):u64 = const\(\) \{"value":(\d+)\}$', re.M)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def functions(raw, whole=False):
    found = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in found}
    need(len(result) == len(found), "unique complete HIA functions")
    if whole:
        need(HEADER + b"".join(result.values()) == raw, "complete runtime extent")
    return result


def normalized(body):
    return re.sub(rb"^fn \w+\(", b"fn command(", body, count=1)


def read_body(root, item, inputs):
    path = root / item["path"]
    raw = path.read_bytes()
    inputs[item["path"]] = identity(raw)
    if "python_constant" in item:
        tree = ast.parse(raw, filename=str(path))
        nodes = [n.value for n in tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == item["python_constant"] for t in n.targets)]
        need(len(nodes) == 1, "one explicit router constant: " + item["path"])
        raw = ast.literal_eval(nodes[0])
        need(isinstance(raw, bytes), "literal HIA bytes; no producer execution")
    bodies = functions(raw)
    need(item["function"] in bodies, "complete registered function: " + item["function"])
    body = bodies[item["function"]]
    need(identity(body) == item["body"], "registered whole function identity: " + item["function"])
    return body


def arguments(body):
    match = re.match(rb"fn \w+\(([^\n]*)\) ->", body)
    need(match is not None, "complete function signature")
    return [part.split(b":")[0] for part in match[1].split(b",")]


def direct_selectors(body):
    """Read direct wire-word comparisons in the registered dispatcher form."""
    args = arguments(body)
    if len(args) != 6:
        return set()
    words = {m[1] for m in re.finditer(rb'^  (\w+):u64 = call\((\w+),(\w+)\) \{"function":"getr"\}$', body, re.M)
             if (m[2], m[3]) == (args[0], args[3])}
    constants = {m[1]: int(m[2]) for m in CONST.finditer(body)}
    result = set()
    for match in re.finditer(rb'^  (\w+):bool = compare\.eq\((\w+),(\w+)\)$', body, re.M):
        left, right = match[2], match[3]
        for word, value in ((left, right), (right, left)):
            if word in words and value in constants and re.search(rb'^  branch ' + match[1] + rb' ', body, re.M):
                result.add(constants[value])
    return result


def check_response(body, opcode):
    args = arguments(body)
    need(len(args) == 5, "registered response ABI")
    constants = {m[1]: int(m[2]) for m in CONST.finditer(body)}
    at = {args[2]}
    for match in re.finditer(rb'^  (\w+):u64 = int\.add\.wrap\((\w+),(\w+)\)$', body, re.M):
        if ((match[2] in at and constants.get(match[3]) == 0)
                or (match[3] in at and constants.get(match[2]) == 0)):
            at.add(match[1])
    writes = [constants.get(m[4]) for m in re.finditer(
        rb'^  (\w+):u64 = call\((\w+),(\w+),(\w+)\) \{"function":"putw"\}$', body, re.M)
        if m[2] == args[1] and m[3] in at]
    need(writes == [opcode], "exact response opcode at byte zero: " + str(opcode))


def load_registry(root, registry):
    entries = registry["extensions"]
    need(registry["scope"] == [60001], "explicit partial opcode scope")
    need([e["opcode"] for e in entries] == registry["scope"], "unique ordered extension allocation")
    need(len({e["owner"] for e in entries}) == len(entries), "one owner per registered opcode")
    inputs, admitted = {}, {}
    for entry in entries:
        router = read_body(root, entry["router"], inputs)
        response = read_body(root, entry["response"], inputs)
        need(direct_selectors(router) == {entry["opcode"]}, "dispatcher selects its allocated wire opcode")
        need(('"function":"' + entry["handler"] + '"').encode() in router,
             "dispatcher calls the registered handler")
        check_response(response, entry["opcode"])
        admitted[entry["opcode"]] = dict(entry=entry, router=router, response=response)
    retired = []
    for entry in registry["retired_conflicting_claims"]:
        router = read_body(root, entry["router"], inputs)
        need(direct_selectors(router) == {entry["opcode"]}, "retained historical conflict is explicit")
        retired.append(dict(entry=entry, router=router))
    return admitted, retired, inputs


def check_runtime(raw, admitted, retired, required):
    bodies = functions(raw, whole=True)
    scope = set(admitted)
    retired_handlers = {x["entry"]["handler"] for x in retired}
    need(not retired_handlers.intersection(bodies), "retired conflicting Saved228 handler is not an admitted extension")
    routed = {opcode: [] for opcode in admitted}
    for name, body in bodies.items():
        if name != "command" and not name.endswith("_command"):
            continue
        selected = direct_selectors(body) & scope
        for opcode in selected:
            expected = admitted[opcode]
            need(normalized(body) == normalized(expected["router"]),
                 "unregistered or conflicting dispatcher for opcode " + str(opcode) + ": " + name)
            routed[opcode].append(name)
    present = []
    for opcode, item in admitted.items():
        entry = item["entry"]
        has_handler = entry["handler"] in bodies
        need(has_handler == bool(routed[opcode]), "handler and exact dispatcher presence agree: " + str(opcode))
        if has_handler:
            need(bodies.get(entry["response"]["function"]) == item["response"],
                 "current complete response emitter: " + str(opcode))
            present.append(opcode)
    need(set(required) <= set(present), "all requested extension opcodes are present")
    return dict(source=identity(raw), functions=len(bodies), present_opcodes=present,
                registered_dispatcher_aliases={str(k): v for k, v in routed.items() if v})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--registry", type=Path, default=HERE / "registry.json")
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--require", default="", help="Comma-separated registered opcodes required in --runtime")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    registry_raw = args.registry.read_bytes()
    registry = json.loads(registry_raw)
    admitted, retired, inputs = load_registry(args.root.resolve(), registry)
    required = [int(x) for x in args.require.split(",") if x]
    need(not required or args.runtime is not None, "--require needs --runtime")
    need(set(required) <= set(admitted), "only explicitly registered opcodes can be required")
    report = dict(schema="heptatorch.extension-opcodes.check.v1", status="PASS_REGISTERED_EXTENSION_SOURCE_CONSISTENCY",
                  scope=registry["scope"], registry=identity(registry_raw), inputs=inputs,
                  unlisted_opcodes_audited=False, native_executed=False, runtime_qualified=False)
    if args.runtime:
        report["runtime"] = check_runtime(args.runtime.read_bytes(), admitted, retired, required)
        report["status"] = "PASS_REGISTERED_EXTENSION_RUNTIME_SOURCE_CONSISTENCY"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            json.dump(report, stream, sort_keys=True, indent=2)
            stream.write("\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
