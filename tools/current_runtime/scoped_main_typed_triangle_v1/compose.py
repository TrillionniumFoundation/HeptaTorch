#!/usr/bin/env python3
"""Construct the exact typed successor after the complete original main2817 source gate."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_NAMESPACE = "tools/current_runtime/scoped_common2778_coexist225_v1/"
HEADER = "hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n".encode("ascii")
CONFIG_PIN = {
    "bytes": 17159,
    "sha256": "4a16c4869bb64f70054c8716579f8016ad394dda9a267cde90d45f9d7f8ce847"
}
LOCAL_INPUTS = {
    "source-contract.json": {
        "bytes": 17159,
        "sha256": "4a16c4869bb64f70054c8716579f8016ad394dda9a267cde90d45f9d7f8ce847"
    },
    "source-edits.json": {
        "bytes": 1159876,
        "sha256": "a101c8c2ddb08062ac91eedcc9cec5557e2b679710924ccc8bdfaf35ab693b2b"
    },
    "constructor-provenance.json": {
        "bytes": 35824,
        "sha256": "9cdeb79934f0d7af94bc35a0b656feacf414184fb61b56e697c7f729096b3909"
    }
}
_config_raw = (HERE / "source-contract.json").read_bytes()
if len(_config_raw) != CONFIG_PIN["bytes"] or hashlib.sha256(_config_raw).hexdigest() != CONFIG_PIN["sha256"]:
    raise AssertionError("the complete fixed typed successor source contract")
CONFIG = json.loads(_config_raw)
if CONFIG["schema"] != "heptatorch.scoped-main-typed-triangle.source-structure-contract.v1":
    raise AssertionError("the exact source-only structural contract")
SUPPORT = CONFIG["parent_fixed_inputs"]
PARTITION_PREFIX = CONFIG["partition_prefix"]

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def same(raw, fact):
    need(identity(raw) == {key:fact[key] for key in ("bytes","sha256")},
         "every complete exact source identity")

def positions(raw, token):
    result, at = [], 0
    need(token, "nonempty exact source token")
    while True:
        at = raw.find(token,at)
        if at < 0:
            return result
        result.append(at)
        at += 1

def rewrite(original, row):
    same(original,row["original"])
    current = original
    for edit in row["edits"]:
        before,after = edit["before"].encode("ascii"),edit["after"].encode("ascii")
        same(current,edit["input"])
        need(len(positions(current,before)) == edit["count"]
             and positions(current,before) == edit["positions"],
             "every whole-source forward multiplicity and original byte position")
        current = current.replace(before,after)
        same(current,edit["output"])
    same(current,row["current"])
    global_inverse = current
    for edit in reversed(row["edits"]):
        before,after = edit["before"].encode("ascii"),edit["after"].encode("ascii")
        same(global_inverse,edit["output"])
        need(len(positions(global_inverse,after)) == edit["count"],
             "every complete inverse replacement multiplicity")
        global_inverse = global_inverse.replace(after,before)
        same(global_inverse,edit["input"])
    need(global_inverse == original, "whole global inverse recovers every original byte")
    positioned = original
    states = []
    for edit in row["edits"]:
        states.append(positioned)
        before,after = edit["before"].encode("ascii"),edit["after"].encode("ascii")
        for at in reversed(edit["positions"]):
            need(positioned[at:at+len(before)] == before, "exact complete positioned forward")
            positioned = positioned[:at]+after+positioned[at+len(before):]
    need(positioned == current, "complete positional forward equals full global forward")
    for edit, prior in zip(reversed(row["edits"]),reversed(states)):
        before,after = edit["before"].encode("ascii"),edit["after"].encode("ascii")
        shifted = [at+i*(len(after)-len(before)) for i,at in enumerate(edit["positions"])]
        for at in reversed(shifted):
            need(positioned[at:at+len(after)] == after,"whole positioned inverse interval")
            positioned = positioned[:at]+before+positioned[at+len(after):]
        need(positioned == prior,"every complete positional inverse stage")
    need(positioned == original, "whole positioned inverse recovers all original source")
    return current

def load(relative, name, inputs):
    path = ROOT / relative
    raw = path.read_bytes()
    same(raw,SUPPORT[relative])
    inputs[path] = raw
    specification = importlib.util.spec_from_file_location(name,path)
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(path.read_bytes() == raw,"whole fixed source remains unchanged while loading")
    return module

def source_graph(definitions, roots, legacy, support):
    ordered = {name:[target.decode("ascii") for target in legacy.CALL.findall(body)]
               for name,body in definitions.items()}
    external = sorted({target for targets in ordered.values() for target in targets if target not in definitions})
    expected = sorted(support["exports"])
    need(expected == ["cg_putw", "rng_next", "rng_next64", "rng_restore", "rng_seed",
                      "rng_unit32", "rng_unit64", "round_bf16", "round_f16"]
         and all(name in support["definitions"] for name in expected),
         "all nine locally defined exports of the complete fixed RNG support module")
    need(external == expected, "only the nine existing exact support imports")
    active,done = set(),set()
    def visit(name):
        if name in external:
            return
        need(name in definitions and name not in active, "complete acyclic named-call dependency")
        if name in done:
            return
        active.add(name)
        for target in sorted(set(ordered[name])):
            visit(target)
        active.remove(name)
        done.add(name)
    for name in definitions:
        visit(name)
    reverse = {name:[] for name in definitions}
    for name,targets in ordered.items():
        for target in set(targets):
            if target in reverse:
                reverse[target].append(name)
    todo,closure = list(roots),set()
    while todo:
        name = todo.pop()
        if name in closure or name in external:
            continue
        need(name in definitions, "complete local scoped dependency")
        closure.add(name)
        todo.extend(ordered[name])
    return dict(functions=len(definitions),
        complete_function_identities={name:identity(body) for name,body in definitions.items()},
        all_ordered_named_calls=ordered, all_complete_reverse_callers=reverse,
        named_call_occurrences=sum(map(len,ordered.values())),
        complete_external_callees=external, no_recursive_named_components=True,
        scoped_roots=list(roots),
        complete_scoped_closure={name:identity(definitions[name]) for name in sorted(closure)},
        complete_scoped_dependency_count=len(closure))

def typed_scope(all_bodies, names, legacy):
    FUNCTION, CALL, parameters = legacy.FUNCTION, legacy.CALL, legacy.parameters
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
                elif operation in (b"bit.and", b"bit.or", b"int.add.wrap", b"int.mul.wrap",
                                   b"int.sub.wrap", b"int.div.checked", b"int.mul.checked", b"int.rem.checked"):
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

def partition_source(source, partitioner, inputs, expected):
    rng = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"]
    owners = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]
    units = partitioner.partition(source, rng, owners, PARTITION_PREFIX)
    parsed = partitioner.build.parse_source(source)
    need(parsed["functions"] == CONFIG["functions"], "only the exact fixed typed successor candidate")
    manifest = dict(schema="heptatorch.complete-runtime-source.v1",
        name=CONFIG["partition_name"],
        runtime=dict(path="runtime.hepta",sha256=identity(source)["sha256"],
                     **{key:parsed[key] for key in ("functions","blocks","instructions")}),
        units=[dict(name=name,path="units/"+name+".hepta",sha256=identity(raw)["sha256"])
               for name,raw in units])
    with tempfile.TemporaryDirectory(prefix="scoped-main-typed-triangle-source-") as directory:
        root = Path(directory)
        contents = {root/"runtime.hepta":source}
        contents.update({root/"units"/(name+".hepta"):raw for name,raw in units})
        def bind(path, expected_sha256):
            need(path in contents, "only complete actual in-memory partition bytes")
            raw = contents[path]
            need(identity(raw)["sha256"] == expected_sha256, "every complete original source-check bind")
            return raw
        actual, checked, summary = partitioner.build.check_sources(manifest, root, bind)
    need(actual == source and len(checked) == len(units) == CONFIG["expected_units"]
         and summary["functions"] == parsed["functions"],
         "the complete unchanged original source checker and exact actual source unit census")
    records = []
    for entry,raw,part in checked:
        need(part["functions"] == len(part["definitions"]), "full unit definition census")
        records.append(dict(name=entry["name"],source=identity(raw),
            definitions=list(part["definitions"]),imports=sorted(part["imports"]),
            blocks=part["blocks"],instructions=part["instructions"]))
    core = records[1:-1]
    need(all(row["instructions"] <= 3600 and row["blocks"] <= 1000
             and len(row["definitions"]) <= 65 for row in core),
         "unchanged original aggregate grouping limits3600/1000/65")
    observed = dict(source=identity(source),functions=parsed["functions"],units=records,total_units=CONFIG["expected_units"],
        maximum_core_instructions=max(row["instructions"] for row in core),
        maximum_core_blocks=max(row["blocks"] for row in core),
        maximum_core_functions=max(len(row["definitions"]) for row in core),
        original_group_limits=dict(instructions=3600,blocks=1000,functions=65),
        native_executed=False)
    need(observed == expected, "every full independent source partition byte and field agrees")
    return dict(**observed, complete_manifest=manifest,
        complete_original_source_check=summary,
        original_limits=dict(partitioner.build.LIMITS),
        compiler_executed=False, objects_produced=False, runtime_qualified=False)

def complete_definitions(raw):
    lines, result = raw.splitlines(keepends=True), {}
    def visit(node, parents):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            parents = parents + (node.name,)
            first = min([node.lineno] + [item.lineno for item in node.decorator_list]) - 1
            name = ".".join(parents)
            need(name not in result, "one complete lexical source definition")
            result[name] = b"".join(lines[first:node.end_lineno])
        for child in ast.iter_child_nodes(node):
            visit(child, parents)
    visit(ast.parse(raw), ())
    return result


def read_sources():
    inputs = {}
    for relative, pin in SUPPORT.items():
        path = ROOT / relative
        raw = path.read_bytes()
        same(raw, pin)
        inputs[path] = raw
    for name, pin in LOCAL_INPUTS.items():
        path = HERE / name
        raw = path.read_bytes()
        same(raw, pin)
        inputs[path] = raw
    own = Path(__file__).resolve()
    inputs[own] = own.read_bytes()
    return inputs


def prove_helper_sources(inputs):
    document = json.loads(inputs[HERE / "constructor-provenance.json"])
    need(document["schema"] == "heptatorch.scoped-main-typed-triangle.complete-helper-provenance.v1",
         "the complete fixed helper provenance")
    original = inputs[ROOT / document["original_path"]]
    same(original, document["original_file"])
    old = complete_definitions(original)
    current = complete_definitions(inputs[Path(__file__).resolve()])
    results = {}
    for name, row in document["helpers"].items():
        need(name in old and name in current
             and old[name] == row["original_body"].encode("ascii")
             and current[name] == row["current_body"].encode("ascii"),
             "both complete physical helper definitions: " + name)
        same(old[name], row["original"])
        same(current[name], row["current"])
        need(row["complete_body_unchanged"] is (old[name] == current[name]),
             "exact whole-helper preservation disposition")
        results[name] = dict(original=identity(old[name]), current=identity(current[name]),
                             complete_body_unchanged=old[name] == current[name])
    rule = document["typed_rule_extension"]
    before, after = rule["before"].encode("ascii"), rule["after"].encode("ascii")
    need(old["typed_scope"].count(before) == 1
         and current["typed_scope"] == old["typed_scope"].replace(before, after)
         and CONFIG["exact_only_new_typed_opcode"] == "int.rem.checked",
         "one exact typed opcode addition preserves every other original predicate")
    return dict(ledger=identity(inputs[HERE / "constructor-provenance.json"]),
                original_file=identity(original), complete_helpers=results,
                actual_complete_physical_helper_bodies_checked=True)


def exact_inverse_positions(original, row):
    current, stages = original, []
    for edit in row["edits"]:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(before and after and before != after, "nonempty distinct whole source edit")
        same(current, edit["input"])
        need(positions(current, before) == edit["positions"]
             and len(edit["positions"]) == edit["count"], "all exact forward positions")
        if "complete_before" in edit:
            same(before, edit["complete_before"])
            same(after, edit["complete_after"])
        current = current.replace(before, after)
        same(current, edit["output"])
        need(positions(current, after) == edit["inverse_positions"]
             and len(edit["inverse_positions"]) == edit["count"], "all exact inverse positions")
        stages.append(dict(name=edit["name"], count=edit["count"],
                           input=edit["input"], output=edit["output"],
                           positions=edit["positions"], inverse_positions=edit["inverse_positions"]))
    return current, stages


def complete_parent(main_source, donor_source, inputs):
    gate = load(PARENT_NAMESPACE + "check.py", "typed_successor_complete_parent_gate", inputs)
    need(gate.PINS == {path: SUPPORT[path] for path in gate.PINS},
         "every original main2817 checker dependency has its complete fixed identity")
    parent_check = gate.check(main_source, donor_source)
    need(parent_check["schema"] == "heptatorch.scoped-common2778-coexist225.source-check.v1"
         and parent_check["status"] == "PASS_COMPLETE_MAIN2778_UA225_SOURCE_GATE_ONLY"
         and parent_check["functions"] == CONFIG["parent_functions"] == 2817
         and parent_check["source"] == CONFIG["parent_source"]
         and parent_check["source_only"] is True
         and parent_check["native_executed"] is False
         and parent_check["compiler_executed"] is False
         and parent_check["public_qualification"] == "HOLD",
         "the entire actual original source gate passes before new structure admission")
    producer = load(PARENT_NAMESPACE + "compose.py", "typed_successor_complete_parent_producer", inputs)
    parent_source, parent_proof = producer.compose(main_source, donor_source)
    same(parent_source, CONFIG["parent_source"])
    need(parent_proof == parent_check["complete_source_admission"],
         "every repeated parent constructor proof field equals the independent original checker")
    inverse_rows = []
    for name in ("constructor-edits.json", "checker-edits.json", "source-workflow-edits.json"):
        row = json.loads(inputs[ROOT / (PARENT_NAMESPACE + name)])
        original = inputs[ROOT / row["original_path"]]
        current = inputs[ROOT / row["current_path"]]
        need(original == row["original_text"].encode("ascii")
             and rewrite(original, row) == current, "entire original parent source/workflow inverse")
        positioned, stages = exact_inverse_positions(original, row)
        need(positioned == current, "parent complete inverse recorded positions")
        inverse_rows.append(dict(ledger=identity(inputs[ROOT / (PARENT_NAMESPACE + name)]),
            original_path=row["original_path"], current_path=row["current_path"],
            original=identity(original), current=identity(current), complete_stages=stages,
            whole_forward_position_and_global_inverse=True))
    return parent_source, parent_check, gate, inverse_rows


def apply_successor(parent_source, ledger, legacy, build):
    need(ledger["schema"] == "heptatorch.scoped-main-typed-triangle.complete-source-inverse.v1"
         and ledger["parent_functions"] == CONFIG["parent_functions"]
         and ledger["functions"] == CONFIG["functions"]
         and ledger["changed_names"] == CONFIG["changed_functions"]
         and ledger["added_names"] == CONFIG["added_functions"],
         "the exact complete declared typed source transformation")
    same(parent_source, ledger["original"])
    candidate = rewrite(parent_source, ledger)
    positioned, stages = exact_inverse_positions(parent_source, ledger)
    need(candidate == positioned, "both complete recorded source derivations equal")
    same(candidate, CONFIG["candidate_source"])
    old = legacy.units(parent_source, HEADER, CONFIG["parent_functions"])
    current = legacy.units(candidate, HEADER, CONFIG["functions"])
    changed, added = ledger["changed_names"], ledger["added_names"]
    need(list(current)[:len(old)] == list(old) and list(current)[len(old):] == added,
         "every original source definition order and every complete appended body")
    actual_changed = [name for name in old if old[name] != current[name]]
    need(set(actual_changed) == set(changed) and len(actual_changed) == len(changed)
         and set(current) - set(old) == set(added) and not set(old) - set(current),
         "only the complete declared source differences and no removed body")
    for name in changed:
        row = ledger["complete_changed_functions"][name]
        need(old[name] == row["before"].encode("ascii")
             and current[name] == row["after"].encode("ascii"), "complete actual changed body: " + name)
        same(old[name], row["before_identity"])
        same(current[name], row["after_identity"])
    for name in added:
        row = ledger["complete_added_functions"][name]
        need(current[name] == row["body"].encode("ascii"), "complete actual added body: " + name)
        same(current[name], row)
    untouched = {name: identity(raw) for name, raw in old.items() if name not in changed}
    need(untouched == ledger["unchanged_original_functions"]
         and len(untouched) == CONFIG["untouched_parent_functions"]
         and all(old[name] == current[name] for name in untouched),
         "every entire untouched parent function is byte-identical")
    old_parse, new_parse = build.parse_source(parent_source), build.parse_source(candidate)
    need(old_parse["definitions"] == old and new_parse["definitions"] == current,
         "the original independent complete HIA parser agrees on both entire sources")
    abi = []
    for name in old:
        before, after = legacy.FUNCTION.fullmatch(old[name]), legacy.FUNCTION.fullmatch(current[name])
        need(before is not None and after is not None, "both complete function signatures")
        before_args = [pair[1] for pair in legacy.parameters(before[2])]
        after_args = [pair[1] for pair in legacy.parameters(after[2])]
        before_effect = re.search(rb" effects\(([^)]*)\)", old[name].splitlines()[0])[1]
        after_effect = re.search(rb" effects\(([^)]*)\)", current[name].splitlines()[0])[1]
        need(before_args == after_args and before[3] == after[3]
             and set(before_effect.split(b",")) == set(after_effect.split(b",")),
             "every original parameter/result/effect ABI retained without equating parameter spelling")
        if name in changed:
            abi.append(dict(name=name, parameters=[x.decode("ascii") for x in after_args],
                results=after[3].decode("ascii").split(","), effects=after_effect.decode("ascii").split(","),
                parameter_spelling_changed=before[2] != after[2]))
    typed = typed_scope(current, changed + added, legacy)
    need(typed == ledger["complete_typed_SSA"]
         and len(typed) == CONFIG["strict_affected_functions"],
         "every original strict typed SSA field and exact complete affected-function census")
    return candidate, current, typed, dict(original=identity(parent_source),
        current=identity(candidate), complete_stages=stages, changed_functions=changed,
        added_functions=added, complete_unchanged_original_functions=untouched,
        complete_changed_type_and_effect_ABI=abi,
        whole_forward_position_and_global_inverse=True)


def compose(main_source, donor_source):
    inputs = read_sources()
    helpers = prove_helper_sources(inputs)
    parent_source, parent_check, parent_gate, parent_inverses = complete_parent(main_source, donor_source, inputs)
    legacy = load("tools/current_runtime/legacy_autograd_session_v1/compose.py",
                  "typed_successor_complete_original_HIA_parser", inputs)
    partitioner = load("tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
                       "typed_successor_complete_original_partitioner", inputs)
    ledger = json.loads(inputs[HERE / "source-edits.json"])
    candidate, definitions, typed, inverse = apply_successor(parent_source, ledger, legacy, partitioner.build)
    support = partitioner.build.parse_source(
        inputs[ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"], unit=True)
    roots = list(dict.fromkeys(["entry", "command"] + ledger["changed_names"] + ledger["added_names"]))
    graph = source_graph(definitions, roots, legacy, support)
    need(graph["functions"] == CONFIG["functions"]
         and graph["named_call_occurrences"] == CONFIG["expected_complete_call_count"]
         and graph["complete_external_callees"] == CONFIG["expected_complete_external_callees"],
         "all actual named calls, local definitions and the unchanged complete external boundary")
    current_partition = partition_source(candidate, partitioner, inputs, ledger["complete_partition"])
    parent_partition = parent_check["complete_source_admission"]["complete_partition"]["current"]
    actual_code = parent_gate.actual_code(types.SimpleNamespace(**globals()),
        Path(__file__).resolve(), inputs[Path(__file__).resolve()])
    for path, raw in inputs.items():
        need(path.read_bytes() == raw, "every complete source input remains physically unchanged")
    return candidate, dict(schema="heptatorch.scoped-main-typed-triangle.source-admission.v1",
        status="PASS_COMPLETE_TYPED_SUCCESSOR_SOURCE_STRUCTURE_ONLY",
        profile="scoped-main-typed-triangle-source-only", functions=CONFIG["functions"],
        original_source=identity(main_source), donor_source=identity(donor_source),
        parent_source=identity(parent_source), source=identity(candidate),
        complete_parent_source_gate=parent_check,
        complete_parent_source_and_workflow_inverses=parent_inverses,
        complete_source_inverse=inverse, complete_typed_SSA=typed,
        complete_current_call_graph=graph,
        complete_partition=dict(original=parent_partition, current=current_partition),
        complete_helper_provenance=helpers, actual_module_code=actual_code,
        inputs={str(path): identity(raw) for path, raw in inputs.items()},
        source_only=True, compiler_executed=False, native_executed=False,
        runtime_qualified=False, functional_models_complete=False,
        functional_qualification=False, old_runtime_qualification_transferred=False,
        candidate_functional_status=CONFIG["known_functional_review_status"],
        native_stack_or_object_limits_qualified=False, public_qualification="HOLD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--donor", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main_path, donor_path = args.main.resolve(strict=True), args.donor.resolve(strict=True)
    main_raw, donor_raw = main_path.read_bytes(), donor_path.read_bytes()
    candidate, proof = compose(main_raw, donor_raw)
    ledger = json.loads((HERE / "source-edits.json").read_bytes())
    parent = candidate
    for edit in reversed(ledger["edits"]):
        same(parent, edit["output"])
        parent = parent.replace(edit["after"].encode("ascii"), edit["before"].encode("ascii"))
        same(parent, edit["input"])
    same(parent, CONFIG["parent_source"])
    extra = {}
    partitioner = load("tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
                       "typed_successor_original_partition_exporter", extra)
    rng = (ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta").read_bytes()
    owners = (ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta").read_bytes()
    units = partitioner.partition(candidate, rng, owners, PARTITION_PREFIX)
    expected = proof["complete_partition"]["current"]
    need([name for name, raw in units] == [row["name"] for row in expected["units"]],
         "all original exact partition unit names and order")
    for (name, raw), row in zip(units, expected["units"]):
        same(raw, row["source"])
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "source" / "units").mkdir(parents=True)
    (output / "producer").mkdir()
    retained = {"main2778.hepta": main_raw, "donor2487.hepta": donor_raw,
                "parent2817.hepta": parent, "aggregate.hepta": candidate}
    for name, raw in retained.items():
        (output / name).write_bytes(raw)
        need((output / name).read_bytes() == raw, "every complete aggregate copy")
    (output / "source" / "runtime.hepta").write_bytes(candidate)
    for name, raw in units:
        path = output / "source" / "units" / (name + ".hepta")
        path.write_bytes(raw)
        need(path.read_bytes() == raw, "every complete actual partition byte")
    manifest_raw = (json.dumps(expected["complete_manifest"], sort_keys=True, indent=2) + "\n").encode("ascii")
    (output / "source" / "manifest.json").write_bytes(manifest_raw)
    own = {Path(__file__).resolve(): Path(__file__).resolve().read_bytes()}
    own.update({HERE / name: (HERE / name).read_bytes() for name in LOCAL_INPUTS})
    for path, raw in own.items():
        (output / "producer" / path.name).write_bytes(raw)
        need(identity(raw) == proof["inputs"][str(path)]
             and (output / "producer" / path.name).read_bytes() == raw, "complete original producer copies")
    need(main_path.read_bytes() == main_raw and donor_path.read_bytes() == donor_raw
         and all(identity(Path(path).read_bytes()) == fact for path, fact in proof["inputs"].items())
         and all(path.read_bytes() == raw for path, raw in extra.items()),
         "all inputs and original support files unchanged through complete source export")
    proof.update(input_paths=dict(main=str(main_path), donor=str(donor_path)),
        complete_source_copies={name: identity(raw) for name, raw in retained.items()},
        complete_candidate_path="aggregate.hepta",
        complete_partition_manifest=dict(path="source/manifest.json", **identity(manifest_raw)),
        complete_partition_files=[dict(path="source/units/" + name + ".hepta", **identity(raw))
                                  for name, raw in units],
        producer={path.name: identity(raw) for path, raw in own.items()})
    with (output / "source-admission.json").open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: proof[key] for key in ("status", "profile", "functions",
        "parent_source", "source", "source_only", "runtime_qualified",
        "functional_qualification", "public_qualification")}, sort_keys=True))


if __name__ == "__main__":
    main()
