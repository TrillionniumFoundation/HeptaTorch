#!/usr/bin/env python3
"""Restore transaction-scoped legacy autograd admission on the complete canonical2483 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LEDGER_SHA256 = "16ceac2c37761447d4c440993d7f1f7000c07db6f39eb5c0dbb146c33bdf6e7e"
GATEWAYS_SHA256 = "ae4085b805973cba1a0335d976f2be50a7c5c0d6f1322ef7f247911206ed8674"
CHANGED = ("entry", "command", "state_header")
CLASSIFIER = "legacy2483_frame_family"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)\n]*)\) -> \(([^)\n]*)\) effects\([^)\n]*\) entry\((\w+)\)\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}')
SUPPORT = {
    "tools/current_runtime/public_leaf_canonical_handle_v1/compose.py": {"bytes": 10773, "sha256": "cb35defe0d2926719255deb0699402a3430ca64e59219c03e0358da5cf600f95"},
    "tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json": {"bytes": 28465, "sha256": "428851e9c096d15551438f1003a7fb83f5d92b7f77d7cf9dd5d30fcefa62452c"},
    "tools/current_runtime/public_leaf_canonical_handle_v1/leaf_enable.hepta": {"bytes": 1590, "sha256": "d276b12b6394866333f1031572d235fadabfab341c527f916f9623e09fe7f4cb"},
    "tools/current_runtime/unified_autograd_v1/gateways.hepta": {"bytes": 20427, "sha256": "e6e679044d2f123cb79e68c9e3e7a94c02828e71f4262f27a0ca4852333d540c"},
    "tests/unified_autograd_isolation_v1/run.py": {"bytes": 25073, "sha256": "e88ae70119673dafd05104bedd28f5459cd4028ed8e3903a1010bc4f40dc2d12"},
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {"bytes": 19708, "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {"bytes": 23515, "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},
}


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "complete byte input")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def same(raw, expected):
    need(identity(raw) == {key: expected[key] for key in ("bytes", "sha256")},
         "complete source byte and SHA256 identity")


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete source input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "complete stable source input")
    return raw


def units(raw, header, count):
    need(raw.startswith(header), "exact complete aggregate prefix")
    result, end = {}, len(header)
    for match in FUNCTION.finditer(raw):
        name = match[1].decode("ascii")
        need(match.start() == end and name not in result, "complete ordered unique HIA functions")
        result[name] = match[0]
        end = match.end()
    need(end == len(raw) and len(result) == count
         and header + b"".join(result.values()) == raw,
         "every aggregate byte and the exact complete function census")
    return result


def one(raw, before, after):
    need(before and after and before != after and raw.count(before) == 1,
         "one complete nonempty literal transformation")
    return raw.replace(before, after, 1)


def derive_gateways(historical):
    prior = units(historical, b"", 19)
    frame = one(prior["ua_frame_family"], b"fn ua_frame_family(", b"fn legacy2483_frame_family(")
    frame = one(frame,
        b"  v51:u64 = select(v41,v47,v50)\n",
        b'  legacy_at8:u64 = const() {"value":8}\n'
        b"  legacy_version_at:u64 = int.add.wrap(v32,legacy_at8)\n"
        b'  legacy_version:u64 = call(v24,legacy_version_at) {"function":"getr"}\n'
        b'  legacy_one:u64 = const() {"value":1}\n'
        b"  legacy_selected:bool = compare.eq(legacy_version,legacy_one)\n"
        b"  legacy_family:u64 = select(v41,v47,v50)\n"
        b"  v51:u64 = select(legacy_selected,legacy_family,v49)\n")
    entry = prior["entry"]
    need(entry.count(b'{"function":"ua2019_entry"}') == 2
         and entry.count(b'{"function":"ua_frame_family"}') == 1, "complete historical entry call census")
    entry = entry.replace(b'{"function":"ua2019_entry"}', b'{"function":"legacy2483_previous_entry"}')
    entry = one(entry, b'{"function":"ua_frame_family"}', b'{"function":"legacy2483_frame_family"}')
    state = one(prior["state_header"], b'{"function":"ua2019_state_header"}',
                b'{"function":"legacy2483_previous_state_header"}')
    original_command = prior["command"]
    boundary = b"block complete("
    need(original_command.count(boundary) == 1, "whole original successful-command effect tail")
    command = (
        b"fn command(v0:readbuf,v1:mutbuf,v2:mutbuf,v3:u64,v4:u64,v5:u64) -> (u64) effects(read,write,trap) entry(start)\n"
        b"block start(v0:readbuf,v1:mutbuf,v2:mutbuf,v3:u64,v4:u64,v5:u64)\n"
        b'  legacy_result:u64 = call(v0,v1,v2,v3,v4,v5) {"function":"legacy2483_previous_command"}\n'
        b"  jump complete(v0,v1,v2,v3,v4,v5,legacy_result)\n"
        + original_command[original_command.index(boundary):])
    command = one(command,
        b"  v94:bool = bool.or(v88,v93)\n",
        b"  legacy_effect:bool = bool.or(v88,v93)\n"
        b'  legacy_at8:u64 = const() {"value":8}\n'
        b"  legacy_version_at:u64 = int.add.wrap(v53,legacy_at8)\n"
        b'  legacy_version:u64 = call(v50,legacy_version_at) {"function":"getr"}\n'
        b'  legacy_one:u64 = const() {"value":1}\n'
        b"  legacy_selected:bool = compare.eq(legacy_version,legacy_one)\n"
        b"  v94:bool = bool.and(legacy_effect,legacy_selected)\n")
    return dict(entry=entry, command=command, state_header=state, legacy2483_frame_family=frame)


def rewrite(original, edits):
    current = original
    need(len(edits) == 4, "three complete wrappers and one complete append edit")
    for edit in edits:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(edit["count"] == 1, "single whole-source edit multiplicity")
        same(current, edit["stage_before"])
        need(current.count(before) == 1
             and edit["positions_before"] == [current.index(before)], "complete forward position")
        at = current.index(before)
        current = one(current, before, after)
        need(edit["positions_after"] == [at] and current[at:at + len(after)] == after,
             "complete output position in this sequential stage")
        same(current, edit["stage_after"])
    positional = global_inverse = current
    for edit in reversed(edits):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        same(positional, edit["stage_after"])
        same(global_inverse, edit["stage_after"])
        at, = edit["positions_after"]
        need(positional[at:at + len(after)] == after, "complete positional inverse interval")
        positional = positional[:at] + before + positional[at + len(after):]
        global_inverse = one(global_inverse, after, before)
        same(positional, edit["stage_before"])
        same(global_inverse, edit["stage_before"])
    need(positional == global_inverse == original, "both complete inverses recover every original byte")
    return current


def parameters(raw):
    if not raw:
        return []
    result = [part.split(b":") for part in raw.split(b",")]
    need(all(len(part) == 2 and re.fullmatch(rb"[A-Za-z_]\w*", part[0])
             and re.fullmatch(rb"\w+", part[1]) for part in result),
         "complete typed parameters")
    return result


def typed_gateways(all_bodies, names):
    signatures = {}
    for name, raw in all_bodies.items():
        match = FUNCTION.fullmatch(raw)
        need(match is not None and match[1].decode() == name, "complete local function signature")
        signatures[name.encode()] = ([part[1] for part in parameters(match[2])],
                                    match[3].split(b","), match[4])
    integer = lambda value: re.fullmatch(rb"(?:u(?:8|16|32|64)|i(?:8|16|32|64)|usize|isize)", value) is not None
    proofs = []
    for name in names:
        raw = all_bodies[name]
        wanted_args, wanted_result, entry = signatures[name.encode()]
        blocks, defined = {}, set()
        for match in re.finditer(rb"^block (\w+)\(([^)]*)\)$", raw, re.M):
            need(match[1] not in blocks, "unique complete block")
            params = parameters(match[2])
            blocks[match[1]] = dict(params=params, edges=[], closed=False)
            for variable, _ in params:
                need(variable not in defined, "unique SSA block argument")
                defined.add(variable)
        need(entry in blocks and [part[1] for part in blocks[entry]["params"]] == wanted_args,
             "whole typed entry arguments")
        current, local, calls, instructions = None, {}, [], 0
        def types(args):
            values = args.split(b",") if args else []
            need(all(value in local for value in values), "all operands defined in their block")
            return [local[value] for value in values]
        def edge(target, args):
            actual = types(args)
            need(target in blocks and actual == [part[1] for part in blocks[target]["params"]],
                 "complete existing target and exact branch arity/types")
            current["edges"].append(target)
        for line in raw.splitlines():
            if line.startswith(b"fn ") or line == b"end":
                continue
            block = re.fullmatch(rb"block (\w+)\(([^)]*)\)", line)
            if block:
                need(current is None or current["closed"], "every previous block terminated")
                current = blocks[block[1]]
                local = dict(current["params"])
                continue
            need(current is not None and not current["closed"], "instruction in one live block")
            instructions += 1
            assignment = re.fullmatch(rb"  (\w+):(\w+) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?", line)
            if assignment:
                variable, dtype, operation, args, encoded = assignment.groups()
                need(variable not in defined, "unique complete SSA definition")
                actual = types(args)
                attributes = json.loads(encoded) if encoded else None
                valid = False
                if operation == b"const":
                    valid = (not actual and integer(dtype) and type(attributes) is dict
                             and set(attributes) == {"value"} and type(attributes["value"]) is int
                             and attributes["value"] >= 0
                             and (dtype != b"u64" or attributes["value"] < 1 << 64))
                elif operation == b"call":
                    callee = CALL.fullmatch(encoded or b"")
                    target = signatures.get(callee[1]) if callee else None
                    valid = target is not None and actual == target[0] and [dtype] == target[1]
                    if valid:
                        calls.append(callee[1].decode("ascii"))
                elif re.fullmatch(rb"compare\.(?:eq|ne|lt|le|gt|ge)", operation):
                    valid = dtype == b"bool" and len(actual) == 2 and actual[0] == actual[1] and integer(actual[0]) and attributes is None
                elif operation == b"select":
                    valid = len(actual) == 3 and actual == [b"bool", dtype, dtype] and attributes is None
                elif operation in (b"bool.and", b"bool.or"):
                    valid = dtype == b"bool" and actual == [b"bool", b"bool"] and attributes is None
                elif operation in (b"bit.and", b"bit.or", b"int.add.wrap", b"int.mul.wrap"):
                    valid = integer(dtype) and actual == [dtype, dtype] and attributes is None
                elif operation == b"buffer.len":
                    valid = dtype == b"usize" and len(actual) == 1 and actual[0] in (b"readbuf", b"mutbuf") and attributes is None
                elif operation == b"int.cast":
                    valid = integer(dtype) and len(actual) == 1 and integer(actual[0]) and attributes == {"mode": "wrap"}
                need(valid, "complete typed native operation: " + name + ": " + line.decode("ascii"))
                local[variable] = dtype
                defined.add(variable)
                continue
            branch = re.fullmatch(rb"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", line)
            if branch:
                need(local.get(branch[1]) == b"bool", "defined boolean branch condition")
                edge(branch[2], branch[3])
                edge(branch[4], branch[5])
                current["closed"] = True
                continue
            jump = re.fullmatch(rb"  jump (\w+)\(([^)]*)\)", line)
            if jump:
                edge(jump[1], jump[2])
                current["closed"] = True
                continue
            result = re.fullmatch(rb"  ret\(([^)]*)\)", line)
            need(result is not None and types(result[1]) == wanted_result, "exact complete return arity/types")
            current["closed"] = True
        need(current is not None and current["closed"], "last complete block terminated")
        pending, reached = [entry], set()
        while pending:
            block = pending.pop()
            if block in reached:
                continue
            reached.add(block)
            pending.extend(blocks[block]["edges"])
        need(reached == set(blocks), "all actual source blocks reachable")
        proofs.append(dict(name=name, parameters=[v.decode() for v in wanted_args],
            results=[v.decode() for v in wanted_result], blocks=len(blocks),
            edges=sum(len(block["edges"]) for block in blocks.values()),
            instructions=instructions, ssa_definitions=len(defined), calls=calls,
            all_blocks_reachable=True, all_call_and_branch_arity_and_types=True))
    return proofs


def original_canonical(source, snapshots):
    path = "tools/current_runtime/public_leaf_canonical_handle_v1/compose.py"
    spec = importlib.util.spec_from_file_location("legacy2483_complete_canonical_parent", ROOT / path)
    need(spec is not None and spec.loader is not None, "original canonical source module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    leaf_ledger = json.loads(snapshots["tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json"])
    edit = leaf_ledger["whole_source_edit"]
    need(edit["count"] == 1, "one original canonical leaf edit")
    original = one(source, edit["after"].encode("ascii"), edit["before"].encode("ascii"))
    reproduced, proof = module.compose(original, "2483")
    need(reproduced == source and proof["source_sha256"] == identity(source)["sha256"]
         and proof["whole_forward"] and proof["whole_position_inverse"] and proof["whole_global_inverse"],
         "whole original canonical leaf constructor and complete inverse reexecuted")
    return proof


def compose(source):
    need(type(source) is bytes, "whole canonical source input")
    paths = {name: ROOT / name for name in SUPPORT}
    snapshots = {name: read(path) for name, path in paths.items()}
    for name, raw in snapshots.items():
        same(raw, SUPPORT[name])
    ledger_path, gateway_path = HERE / "source-edits.json", HERE / "gateways.hepta"
    ledger_raw, gateway_raw = read(ledger_path), read(gateway_path)
    need(identity(ledger_raw)["sha256"] == LEDGER_SHA256
         and identity(gateway_raw)["sha256"] == GATEWAYS_SHA256, "complete frozen local source inputs")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.canonical2483.legacy-autograd-session.source-edits.v1",
         "exact source derivation schema")
    same(source, ledger["parent"])
    before = units(source, HEADER, 2483)
    parent_proof = original_canonical(source, snapshots)
    expected_gateways = derive_gateways(snapshots["tools/current_runtime/unified_autograd_v1/gateways.hepta"])
    need(gateway_raw == b"".join(expected_gateways.values()), "complete derived historical guard and version boundary")
    gateways = units(gateway_raw, b"", 4)
    need(gateways == expected_gateways, "all four complete gateway functions")
    result = rewrite(source, ledger["whole_edits"])
    same(result, ledger["candidate"])
    after = units(result, HEADER, 2487)
    need(list(after) == list(before) + [CLASSIFIER] + ["legacy2483_previous_" + name for name in CHANGED],
         "complete original order plus four declared appended functions")
    expected = dict(before)
    expected.update(gateways)
    aliases = {}
    for name in CHANGED:
        alias = "legacy2483_previous_" + name
        body = one(before[name], ("fn " + name + "(").encode(), ("fn " + alias + "(").encode())
        need(after[alias] == body, "every original entry/command/header byte retained except declaration name")
        aliases[alias] = identity(body)
        expected[alias] = body
    need(after == expected and sum(after[name] == before[name] for name in before) == 2480,
         "all 2480 other complete original functions unchanged")
    for name, pin in ledger["protected_complete_functions"].items():
        same(before[name], pin)
        need(after[name] == before[name], "complete protected numerical/dispatch/Owner function")
    old_external = set(CALL.findall(source)) - {name.encode() for name in before}
    new_external = set(CALL.findall(result)) - {name.encode() for name in after}
    need(old_external == new_external, "no new external dependency")
    proof = typed_gateways(after, [*CHANGED, CLASSIFIER])
    need(proof == ledger["typed_gateway_bodies"], "all four complete typed control-flow proofs")
    classifier_calls = set(CALL.findall(after[CLASSIFIER]))
    need(classifier_calls == {b"getr", b"getw"}
         and b"putw" not in after[CLASSIFIER], "complete family scan is read-only")
    need(b'"value":4088}' not in source
         and b'"value":4088}' not in snapshots["tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]
         and b'"value":4088}' not in snapshots["tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"],
         "no preexisting direct control-word use in the full fixed aggregate/Owner/RNG sources")
    need(all(read(paths[name]) == raw for name, raw in snapshots.items())
         and read(ledger_path) == ledger_raw and read(gateway_path) == gateway_raw,
         "every original/current source input unchanged")
    report = dict(schema="heptatorch.canonical2483.legacy-autograd-session.source-admission.v1",
        status="PASS_COMPLETE_LEGACY_SESSION_SOURCE_ONLY", profile="legacy-autograd-session2487-v1",
        source_only=True, functions=2487, original_source=identity(source), source=identity(result),
        source_sha256=identity(result)["sha256"], original_canonical_leaf_source_admission=parent_proof,
        complete_source_ledger=identity(ledger_raw), complete_gateways=identity(gateway_raw),
        full_forward=True, full_position_inverse=True, full_global_inverse=True,
        unchanged_function_count=2480, changed_functions=list(CHANGED), appended_functions=list(after)[2483:],
        complete_original_body_aliases=aliases, typed_gateway_bodies=proof,
        complete_unchanged_functions={name: identity(body) for name, body in before.items() if name not in CHANGED},
        complete_support_sources={name: identity(raw) for name, raw in snapshots.items()},
        legacy_version=1, legacy_selector_offset=4088, legacy_committed_values=[0, 217, 220],
        new_version_and_explicit_mixed_routes_excluded=True,
        numeric_and_current_dispatch_bodies_changed=False, allocator_and_Owner_transaction_bodies_changed=False,
        old_tests_or_expected_errors_changed=False, original_failed_run=49930625347,
        original_failure_reclassified=False, native_compiler_executed=False, native_executed=False,
        Torch_executed=False, previous_qualification_transferred=False, backward422_qualified=False,
        current_new_routes_regression_qualified=False, public_acceptance_promoted=False)
    return result, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source_path = args.source.resolve(strict=True)
    inputs = (Path(__file__).resolve(), HERE / "source-edits.json", HERE / "gateways.hepta")
    producer = {path: read(path) for path in inputs}
    source = read(source_path)
    result, proof = compose(source)
    need(read(source_path) == source and all(read(path) == raw for path, raw in producer.items()),
         "all whole constructor inputs unchanged before publication")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "producer").mkdir()
    (output / "parent2483.hepta").write_bytes(source)
    (output / "aggregate.hepta").write_bytes(result)
    for path, raw in producer.items():
        (output / "producer" / path.name).write_bytes(raw)
    proof.update(parent_path=str(source_path), complete_parent_copy="parent2483.hepta",
        complete_candidate_copy="aggregate.hepta",
        producer={path.name: identity(raw) for path, raw in producer.items()})
    need(read(output / "parent2483.hepta") == source and read(output / "aggregate.hepta") == result
         and read(source_path) == source
         and all(read(path) == raw == read(output / "producer" / path.name) for path, raw in producer.items()),
         "all complete input and output source bytes unchanged")
    (output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({key: proof[key] for key in
        ("status", "profile", "functions", "source_sha256", "unchanged_function_count",
         "original_failure_reclassified", "backward422_qualified", "current_new_routes_regression_qualified")},
        sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
