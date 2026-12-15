#!/usr/bin/env python3
"""Compose native six-dtype logical reductions on either exact options2317 or captured2299 source."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'call\(([^)]*)\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}')
ADDED = ("rankn_logical230_scalar", "rankn_logical230_tensor",
         "rankn_logical230_emit_response", "rankn_logical230_command")
PARENTS = {
    "options2317": {
        "functions": 2317,
        "bytes": 7205603,
        "sha256": "1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820"
    },
    "captured2299": {
        "functions": 2299,
        "bytes": 7169806,
        "sha256": "ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3"
    }
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular complete input required: " + str(path))
    raw = path.read_bytes()
    key = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(path.lstat()) and len(raw) == before.st_size,
         "input changed during complete read: " + str(path))
    return raw


def functions(raw, header=False):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"): m[0] for m in matches}
    need(len(result) == len(matches), "unique complete HIA function names")
    need((HEADER if header else b"") + b"".join(result.values()) == raw,
         "complete HIA source extent")
    return result


def signatures(bodies):
    return {name: re.match(rb"fn \w+\(([^)\n]*)\)", body)[1].decode().split(",")
            if re.match(rb"fn \w+\(([^)\n]*)\)", body)[1] else []
            for name, body in bodies.items()}


def check_body(name, body, all_bodies):
    definitions = re.findall(rb"^  (\w+):\w+ =", body, re.M)
    blocks = {m[1]: m[2].split(b",") if m[2] else []
              for m in re.finditer(rb"^block (\w+)\(([^\n]*)\)$", body, re.M)}
    parameters = [part.split(b":")[0] for parts in blocks.values() for part in parts]
    need(len(definitions + parameters) == len(set(definitions + parameters)),
         "unique function-wide SSA values: " + name)
    need(all(len(parts) <= 16 for parts in blocks.values()), "native block argument bound")
    for line in body.splitlines():
        if line.startswith((b"  jump ", b"  branch ")):
            for match in re.finditer(rb"(\w+)\(([^)]*)\)", line):
                actual = match[2].split(b",") if match[2] else []
                need(match[1] in blocks and len(actual) == len(blocks[match[1]]),
                     "declared native branch and arity: " + name)
    for match in CALL.finditer(body):
        target = match[2].decode()
        # The complete parent external-import set is checked separately.
        if target in all_bodies:
            expected = re.match(rb"fn \w+\(([^)\n]*)\)", all_bodies[target])[1]
            count = len(expected.split(b",")) if expected else 0
            need((len(match[1].split(b",")) if match[1] else 0) == count,
                 "complete native call arity: " + name + " -> " + target)


def externals(bodies):
    return {match[2].decode() for body in bodies.values() for match in CALL.finditer(body)} - set(bodies)


def compose(parent):
    paths = [Path(parent).absolute(), Path(__file__).resolve(),
             HERE / "profile.json", HERE / "kernels.hepta", HERE / "command.hepta"]
    captured = {str(path): read(path) for path in paths}
    parent_raw = captured[str(paths[0])]
    profile = json.loads(captured[str(HERE / "profile.json")])
    need(profile["schema"] == "heptatorch.rankn-logical230.profile.v1"
         and profile["opcode"] == 230 and profile["wire_version"] == 1,
         "explicit independent opcode230 profile")
    need(profile["accepted_parents"] == PARENTS and profile["default_parent"] == "options2317"
         and profile["parent"] == PARENTS["options2317"], "two exact explicitly admitted parents")
    matches = [(name, pin) for name, pin in PARENTS.items()
               if identity(parent_raw) == {key:pin[key] for key in ("bytes","sha256")}]
    need(len(matches) == 1, "complete input must equal exact options2317 or captured2299")
    parent_name, parent_pin = matches[0]
    before = functions(parent_raw, True)
    parent_count = parent_pin["functions"]
    target_count = parent_count+5
    need(len(before) == parent_count and profile["result_functions"][parent_name] == target_count,
         "exact admitted parent and successor populations")
    # The accepted parent is fixed, and every inherited entry/command body is
    # scanned before a new direct opcode can be composed. A collision fails.
    dispatch = {name: body for name, body in before.items()
                if "command" in name or name == "entry"}
    collisions = [name for name, body in dispatch.items()
                  if re.search(rb'\{\s*"value"\s*:\s*230\s*\}', body)]
    need(not collisions, "opcode230 already appears in inherited dispatch: " + repr(collisions))
    for name, expected in profile["helpers"].items():
        need(name in before and identity(before[name]) == expected,
             "complete inherited numeric/address helper identity: " + name)
    kernels = captured[str(HERE / "kernels.hepta")]
    router = captured[str(HERE / "command.hepta")]
    for name, raw in (("kernels.hepta", kernels), ("command.hepta", router)):
        need(identity(raw) == profile["source_files"][name], "whole authored HIA file: " + name)
    additions = functions(kernels)
    need(tuple(additions) == ADDED, "four complete declared native functions")
    need(tuple(functions(router)) == ("command",), "one complete outer router")
    alias_name = "rankn_logical230_previous_command"
    need(not(set(additions) & set(before)) and alias_name not in before,
         "new extension names do not overwrite parent functions")
    alias = before["command"].replace(b"fn command(", ("fn " + alias_name + "(").encode(), 1)
    need(alias.replace(("fn " + alias_name + "(").encode(), b"fn command(", 1)
         == before["command"], "whole preserved dispatcher alias")
    expected_emit = before["rankn_emit_response"].replace(
        b"fn rankn_emit_response(", b"fn rankn_logical230_emit_response(", 1)
    need(expected_emit.count(b'{"value":147}') == 1, "original response opcode is explicit")
    need(additions["rankn_logical230_emit_response"] ==
         expected_emit.replace(b'{"value":147}', b'{"value":230}', 1),
         "complete original response framing with the new opcode")
    need(parent_raw.count(before["command"]) == 1, "one complete inherited command body")
    tail = alias + kernels
    candidate = parent_raw.replace(before["command"], router, 1) + tail
    after = functions(candidate, True)
    need(len(after) == target_count, "complete successor population")
    need([name for name in before if before[name] != after[name]] == ["command"],
         "all non-router parent bodies are byte-identical")
    need(externals(after) == externals(before), "no new external runtime imports")
    for name in ("command", alias_name, *ADDED):
        check_body(name, after[name], after)
    inverse = candidate[:-len(tail)].replace(router, before["command"], 1)
    need(inverse == parent_raw, "complete byte-for-byte admitted-parent inverse")
    for path, raw in captured.items():
        need(read(path) == raw, "complete input unchanged: " + path)
    report = dict(schema="heptatorch.rankn-logical230.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", parent=identity(parent_raw),
        parent_name=parent_name, parent_functions=parent_count,
        source=identity(candidate), source_sha256=identity(candidate)["sha256"],
        functions=len(after), added_functions=[alias_name, *ADDED],
        changed_parent_functions=["command"], unchanged_parent_functions=parent_count-1,
        complete_parent_inverse=True, inherited_opcode230_collisions=collisions,
        inherited_dispatch_bodies_scanned=len(dispatch), opcode=230,
        response_opcode=230, wire_version=1, helpers=profile["helpers"],
        input_files={path: identity(raw) for path, raw in captured.items()},
        native_executed=False, actual_torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh output directory required")
    source, report = compose(args.parent)
    args.output.mkdir(parents=True)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in
                     ("status", "functions", "source_sha256", "complete_parent_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()
