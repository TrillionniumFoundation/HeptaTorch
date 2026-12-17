#!/usr/bin/env python3
"""Integrate the exact positive canonical scoped223 source into recovered main2778."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LEDGER = {"bytes":1339928,"sha256":"ddbea7c58373bfec3eb6bd401cce1b71cc0dbc5f3394c7d812e7572db00a0170"}
PATCHES = {"bytes":122617,"sha256":"c39c70a63ba7550e2dffe0ddc1296a47e4f4773c69a5acbc543c69629f7f1930"}
MAIN = {"bytes":9123451,"sha256":"c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"}
DONOR = {"bytes":7744000,"sha256":"b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304"}
SUPPORT = {
    "tools/current_runtime/legacy_autograd_session_v1/compose.py": {
        "bytes": 22562,
        "sha256": "43c8f3734c1ca9e74fa6bce63443628b96c3b11b67842fa44aaaf5120903323c"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
        "bytes": 6372,
        "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
        "bytes": 18770,
        "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
        "bytes": 23515,
        "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
        "bytes": 19708,
        "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    },
    "tools/current_runtime/scoped_complete2487_v1/compose.py": {
        "bytes": 34058,
        "sha256": "da10159e9583b0c8bd7af2801552592d1b897f103a0d4964f6dd2f56f1d87e29"
    },
    "tools/current_runtime/scoped_complete2487_v1/source-edits.json": {
        "bytes": 2014486,
        "sha256": "eb4b66b512b110e6bedef3e377d890d3df40ce662bad2ce5827c1e90dd4eece5"
    },
    "reports/scoped_common2778_source_recovery_v1/actual50006093153/root-complete-source-readback.json": {
        "bytes": 717710,
        "sha256": "bca4657367ae75fdda67f6ad0665cff53304a5f3a4a34713f83a033acb827f08"
    }
}
PARTITION_PREFIX = "scoped_common2778_union"
RECOVERY_PATH = "reports/scoped_common2778_source_recovery_v1/actual50006093153/root-complete-source-readback.json"
DONOR_LEDGER_PATH = "tools/current_runtime/scoped_complete2487_v1/source-edits.json"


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
                                   b"int.sub.wrap", b"int.div.checked", b"int.mul.checked"):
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


def restore_complete(current, row):
    same(current, row["current"])
    original = current
    for edit in reversed(row["edits"]):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        same(original, edit["output"])
        need(len(positions(original, after)) == edit["count"], "complete donor inverse multiplicity")
        original = original.replace(after, before)
        same(original, edit["input"])
    same(original, row["original"])
    need(rewrite(original, row) == current, "complete donor reverse and forward agree")
    return original


def admit_main(raw, recovery_raw, legacy):
    same(raw, MAIN)
    recovery = json.loads(recovery_raw)
    need(recovery["schema"] == "heptatorch.common2778.root-complete-original-source-recovery.v1"
         and recovery["status"] == "PASS_COMPLETE_ACTUAL_SOURCE_THREE_EXPORTS_AND_INDEPENDENT_FUNCTION_CALLGRAPH_RECONSTRUCTION"
         and recovery["run"] == 50006093153 and recovery["job"] == 154143837818
         and recovery["head"] == "ba10ce0fa901c2768bf082e30a90c4eeb14c2515"
         and recovery["official_conclusion"] == "success"
         and recovery["unfiltered_JSON_records"] == 145,
         "complete original successful source-only recovery identity")
    definitions = legacy.units(raw, HEADER, 2778)
    records = [dict(name=name, **identity(body),
                    named_call_occurrences=len(legacy.CALL.findall(body)))
               for name, body in definitions.items()]
    graph = recovery["complete_callgraph_reconstruction"]
    need(graph["whole_source"] == identity(raw) and graph["functions"] == 2778
         and graph["complete_node_identities"] == records
         and graph["total_named_call_occurrences"] == sum(row["named_call_occurrences"] for row in records)
         and all(graph[key] is True for key in (
             "all_complete_function_bodies_equal", "all_ordered_callee_edges_equal",
             "all_complete_reverse_caller_lists_equal", "all_named_external_callee_lists_equal")),
         "every full recovered main body and all named call occurrences match independent evidence")
    exports = recovery["complete_source_exports"]
    need([row["channel"] for row in exports] == ["aggregate", "functions", "callgraph"]
         and exports[0]["raw"] == identity(raw)
         and all(row[key] is True for row in exports for key in (
             "all_chunk_indices_offsets_and_hashes", "complete_zlib_extent_and_Adler32", "whole_raw_identity")),
         "all three entire source transport channels remain admitted")
    need(recovery["qualification"]["source_reconstruction_only"] is True
         and recovery["qualification"]["native_or_compiler_execution_in_recovery"] is False
         and recovery["qualification"]["numerical_qualification_transferred"] is False,
         "source reconstruction is not native or numerical qualification")
    results = recovery["actual_source_and_transport_results"]
    need(len(results) == 3 and all(json.loads(row["raw_json"]) == row["value"] for row in results)
         and results[0]["value"]["final_source"] == dict(MAIN, functions=2778)
         and results[0]["value"]["status"] == "PASS_COMPLETE2778_ORIGINAL_SOURCE_RECONSTRUCTION_ONLY"
         and results[0]["value"]["stage_count"] == 12
         and results[0]["value"]["native_executed"] is False
         and results[0]["value"]["compiler_executed"] is False,
         "entire original actual source result and transport records")
    return definitions, recovery


def admit_donor(raw, ledger_raw, legacy):
    same(raw, DONOR)
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.scoped-complete2487.source-edits.v1"
         and ledger["functions"] == ledger["parent_functions"] == 2487
         and ledger["allowed_committed_families"] == [0, 217, 220, 223]
         and ledger["transaction_family_word_offset"] == 4088
         and ledger["scoped2300_family"] == 223 and ledger["native_executed"] is False
         and ledger["runtime_qualified"] is False,
         "entire immutable complete2487 source contract")
    original = restore_complete(raw, ledger["profiles"]["candidate"])
    parent = rewrite(original, ledger["profiles"]["parent"])
    need(rewrite(parent, ledger["profiles"]["pair"]) == raw,
         "entire original2487 and guarded depth8 parent recovered and both forwards agree")
    definitions = legacy.units(raw, HEADER, 2487)
    original_definitions = legacy.units(original, HEADER, 2487)
    parent_definitions = legacy.units(parent, HEADER, 2487)
    graph = {name: [item.decode("ascii") for item in legacy.CALL.findall(body)]
             for name, body in definitions.items()}
    need(graph == ledger["all_original_call_edges"]
         and graph == {name:[item.decode("ascii") for item in legacy.CALL.findall(body)]
                       for name,body in original_definitions.items()},
         "all original donor ordered call edges remain exact")
    for profile, bodies in (("candidate", definitions), ("parent", parent_definitions)):
        row = ledger["profiles"][profile]
        need(list(bodies) == list(original_definitions)
             and [name for name in bodies if bodies[name] != original_definitions[name]] == row["changed_names"]
             and not row["new_function_names"],
             "complete donor function order, exact changes and no hidden additions")
        need(set(row["unchanged_original_functions"]) == set(bodies)-set(row["changed_names"]),
             "all unchanged donor bodies enumerated")
        for name, pin in row["unchanged_original_functions"].items():
            same(bodies[name], pin)
            need(bodies[name] == original_definitions[name], "whole unchanged donor body")
    return definitions, original, parent, dict(
        original_source=identity(original), parent_source=identity(parent), source=identity(raw),
        functions=2487, complete_source_ledger=identity(ledger_raw),
        complete_original_inverse=True, complete_depth8_parent_inverse=True,
        complete_candidate_forward=True, complete_pair_forward=True,
        current_call_graph_preserved=True, native_qualification_transferred=False)


def apply_current(main_raw, donor_definitions, patch_raw, ledger, legacy, portable):
    same(main_raw, ledger["original"])
    same(patch_raw, ledger["patch_source"])
    need(ledger["schema"] == "heptatorch.scoped-common2778-union.source-edits.v1"
         and ledger["parent_functions"] == 2778 and ledger["functions"] == 2809
         and ledger["new_mode"] == 223 and ledger["new_opcode"] == 2300
         and ledger["new_opcode_version"] == 1
         and ledger["all_main_legacy_opcode_versions_retained"] is True
         and ledger["explicit_compatible_lineage_successor_included"] is False,
         "only the explicitly declared bounded scoped223 integration")
    original = legacy.units(main_raw, HEADER, 2778)
    patches = legacy.units(patch_raw, HEADER, 52)
    changed, added = ledger["changed_names"], ledger["added_names"]
    need(len(changed) == len(set(changed)) == 21 and len(added) == len(set(added)) == 31
         and set(changed) <= set(original) and not (set(added) & set(original))
         and list(patches) == changed+added, "exact whole changed and added source populations")
    current = main_raw
    need(len(ledger["edits"]) == 22, "twenty-one whole replacements and one complete append")
    for edit in ledger["edits"]:
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        same(before, edit["before_source"])
        same(after, edit["after_source"])
        need(edit["count"] == 1 and positions(current, before) == edit["positions_before"],
             "every complete original interval and forward multiplicity")
        global_next = current.replace(before, after)
        at = edit["positions_before"][0]
        positioned_next = current[:at]+after+current[at+len(before):]
        need(global_next == positioned_next and positions(global_next, after) == edit["positions_after"],
             "entire global and positioned forward states agree")
        current = global_next
    same(current, ledger["current"])
    backwards = current
    for edit in reversed(ledger["edits"]):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        need(positions(backwards, after) == edit["positions_after"], "complete inverse positions and multiplicity")
        at = edit["positions_after"][0]
        positioned = backwards[:at]+before+backwards[at+len(after):]
        backwards = backwards.replace(after, before)
        need(backwards == positioned, "entire global and positioned inverse states agree")
    need(backwards == main_raw, "every original recovered main byte is restored")
    definitions = legacy.units(current, HEADER, 2809)
    expected = dict(original)
    expected.update(patches)
    need(definitions == expected and list(definitions) == list(original)+added,
         "all existing definitions retain order and only the declared full functions change")
    need(set(ledger["unchanged_original_functions"]) == set(original)-set(changed)
         and len(ledger["unchanged_original_functions"]) == 2757,
         "all2757 complete original unchanged functions are enumerated")
    for name, pin in ledger["unchanged_original_functions"].items():
        same(original[name], pin)
        need(definitions[name] == original[name], "every complete other main body unchanged")
    transactions = ledger["complete_function_transactions"]
    need(len(transactions) == 52 and len({row["name"] for row in transactions}) == 52
         and {row["name"] for row in transactions} == set(patches),
         "all complete function transactions and origins")
    for row in transactions:
        name, body = row["name"], definitions[row["name"]]
        same(body, row["current"])
        if row["kind"] == "changed":
            need(name in changed and row["before"].encode("ascii") == original[name]
                 and row["after"].encode("ascii") == body, "entire changed current function")
            same(original[name], row["original"])
            if row["edits"] is not None:
                reproduced = original[name]
                for edit in row["edits"]:
                    before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
                    need(len(positions(reproduced, before)) == 1, "one precise native control edit")
                    reproduced = reproduced.replace(before, after)
                need(reproduced == body, "all original numerical body bytes outside precise edits remain")
        else:
            need(row["kind"] == "added" and name in added and row["body"].encode("ascii") == body,
                 "one complete appended definition")
            origin = row["origin"]
            source_name = origin["source_name"]
            if origin["kind"] == "whole-complete2487-function":
                need(body == donor_definitions[source_name], "entire unchanged scoped donor function")
                same(body, origin["identity"])
            elif origin["kind"] in ("complete-main-alias", "complete-dual-tag-donor-parser"):
                source = original[source_name] if origin["kind"] == "complete-main-alias" else donor_definitions[source_name]
                same(source, origin["original"])
                before, after = ("fn "+source_name+"(").encode(), ("fn "+name+"(").encode()
                need(source.startswith(before) and after+source[len(before):] == body,
                     "complete original body alias changes only definition name")
            else:
                need(origin["kind"] == "complete-main-frame-guard-extension"
                     and source_name == "ua_frame_family"
                     and origin["legacy_opcode_selection_all_versions_unchanged"] is True
                     and origin["new_opcode2300_version1_only"] is True,
                     "exact original all-version classifier extension")
                source = original[source_name]
                same(source, origin["original"])
                for edit in origin["edits"]:
                    before, after = edit["before"].encode(), edit["after"].encode()
                    need(len(positions(source, before)) == 1, "exact main classifier interval")
                    source = source.replace(before, after)
                before, after = ("fn "+source_name+"(").encode(), ("fn "+name+"(").encode()
                need(source.startswith(before) and after+source[len(before):] == body,
                     "entire main classifier plus the four declared scoped additions")
    prior_signatures = portable.parse_source(main_raw)["signatures"]
    current_signatures = portable.parse_source(current)["signatures"]
    need(all(current_signatures[name] == signature for name,signature in prior_signatures.items()),
         "all2778 original complete argument/result/effect ABIs preserved")
    typed = typed_scope(definitions, changed+added, legacy)
    need(typed == ledger["complete_typed_SSA"], "all52 actual full definitions match independent complete typed SSA")
    need(definitions["ua_frame_family"] == original["ua_frame_family"]
         and definitions["storage_capacity"] == original["storage_capacity"]
         and definitions["command"] == patches["command"],
         "original classifier, capacity policy and declared top dispatcher")
    for name,pin in ledger["complete_donor_scope_functions"].items():
        same(definitions[name],pin)
        need(definitions[name] == donor_definitions[name], "all21 full scoped donor bodies")
    return current, definitions, typed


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


def partition_source(source, partitioner, inputs, expected):
    rng = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"]
    owners = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]
    units = partitioner.partition(source, rng, owners, PARTITION_PREFIX)
    parsed = partitioner.build.parse_source(source)
    need(parsed["functions"] in (2778, 2809), "only the exact parent or scoped candidate")
    manifest = dict(schema="heptatorch.complete-runtime-source.v1",
        name="scoped-common2778-union-source-only",
        runtime=dict(path="runtime.hepta",sha256=identity(source)["sha256"],
                     **{key:parsed[key] for key in ("functions","blocks","instructions")}),
        units=[dict(name=name,path="units/"+name+".hepta",sha256=identity(raw)["sha256"])
               for name,raw in units])
    with tempfile.TemporaryDirectory(prefix="scoped-common2778-union-source-") as directory:
        root = Path(directory)
        contents = {root/"runtime.hepta":source}
        contents.update({root/"units"/(name+".hepta"):raw for name,raw in units})
        def bind(path, expected_sha256):
            need(path in contents, "only complete actual in-memory partition bytes")
            raw = contents[path]
            need(identity(raw)["sha256"] == expected_sha256, "every complete original source-check bind")
            return raw
        actual, checked, summary = partitioner.build.check_sources(manifest, root, bind)
    need(actual == source and len(checked) == len(units) == 53
         and summary["functions"] == parsed["functions"],
         "the complete unchanged original source checker and exactly53 actual source units")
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
    observed = dict(source=identity(source),functions=parsed["functions"],units=records,total_units=53,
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


def compose(main_source, donor_source):
    inputs = {}
    for relative, pin in SUPPORT.items():
        path = ROOT/relative
        raw = path.read_bytes()
        same(raw, pin)
        inputs[path] = raw
    sources = {path:path.read_bytes() for path in
               (Path(__file__).resolve(), HERE/"source-edits.json", HERE/"patches.hepta")}
    same(sources[HERE/"source-edits.json"], LEDGER)
    same(sources[HERE/"patches.hepta"], PATCHES)
    inputs.update(sources)
    legacy = load("tools/current_runtime/legacy_autograd_session_v1/compose.py",
                  "scoped_common2778_original_function_contract", inputs)
    partitioner = load("tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
                       "scoped_common2778_original_partitioner", inputs)
    # The fixed partitioner imports the complete original build module physically.
    same((ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py").read_bytes(),
         SUPPORT["tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"])
    original, recovery = admit_main(main_source, inputs[ROOT/RECOVERY_PATH], legacy)
    donor, donor_original, donor_parent, donor_proof = admit_donor(
        donor_source, inputs[ROOT/DONOR_LEDGER_PATH], legacy)
    ledger = json.loads(sources[HERE/"source-edits.json"])
    candidate, current, typed = apply_current(main_source, donor, sources[HERE/"patches.hepta"],
                                              ledger, legacy, partitioner.build)
    roots = list(ledger["complete_donor_scope_functions"])
    support = partitioner.build.parse_source(
        inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"], unit=True)
    graph = source_graph(current, roots, legacy, support)
    need(graph["complete_scoped_dependency_count"] == 404, "all404 current main-aware scoped dependencies")
    partitions = dict(
        original=partition_source(main_source, partitioner, inputs, ledger["complete_partition"]["original"]),
        current=partition_source(candidate, partitioner, inputs, ledger["complete_partition"]["current"]))
    need(current["scoped2778_previous_command"].replace(
             b"fn scoped2778_previous_command(", b"fn command(", 1) == original["command"],
         "entire actual60027 dispatcher retained without replacing its newer command chain")
    preserved_dispatch = ("rankn_typed_classify_previous_command",
                          "rankn_logical_not_previous_command",
                          "rankn_logical_binary_previous_command",
                          "rankn_expand225_previous_command")
    need(all(current[name] == original[name] for name in preserved_dispatch),
         "all existing next-dispatcher bodies and legacy UA routing retained")
    for path, raw in inputs.items():
        need(path.read_bytes() == raw, "every fixed complete source remains unchanged")
    proof = dict(schema="heptatorch.scoped-common2778-union.source-admission.v1",
        status="PASS_COMPLETE_MAIN2778_SCOPED223_SOURCE_INVERSES_ONLY",
        profile="scoped-common2778-union2809-v1", functions=2809,
        main_functions=2778, original_source=identity(main_source),
        donor_source=identity(donor_source), source=identity(candidate),
        complete_original_main_recovery=recovery,
        complete_donor_source_admission=donor_proof,
        complete_main_inverse=identity(main_source),
        complete_donor_original_inverse=identity(donor_original),
        complete_donor_depth8_inverse=identity(donor_parent),
        changed_functions=ledger["changed_names"], added_functions=ledger["added_names"],
        complete_preserved_main_bodies=ledger["unchanged_original_functions"],
        complete_typed_SSA=typed, complete_current_call_graph=graph,
        complete_partition=partitions,
        exact_unchanged_current_dispatchers={name:identity(current[name]) for name in preserved_dispatch},
        complete_current_dispatcher_alias=identity(current["scoped2778_previous_command"]),
        original_legacy_classifier_body=identity(current["ua_frame_family"]),
        main_legacy_opcode_selection_all_versions_preserved=True,
        scoped_opcode=2300, scoped_version=1, scoped_mode=223,
        complete_changed_ABIs_preserved=True, complete_main_source_order_preserved=True,
        exact_existing_owner_fields_preserved=True, original_resource_limits_unchanged=True,
        explicit_compatible_lineage_successor_included=False,
        observed_case12_legacy_coexistence_fixed=False,
        source_only=True, compiler_executed=False, native_executed=False,
        runtime_qualified=False, old_numerical_qualification_transferred=False,
        public_qualification="HOLD",
        inputs={str(path):identity(raw) for path,raw in inputs.items()})
    return candidate, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--donor", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main_path, donor_path = args.main.resolve(strict=True), args.donor.resolve(strict=True)
    main_raw, donor_raw = main_path.read_bytes(), donor_path.read_bytes()
    candidate, proof = compose(main_raw, donor_raw)
    donor_ledger_path = ROOT/DONOR_LEDGER_PATH
    donor_ledger_raw = donor_ledger_path.read_bytes()
    same(donor_ledger_raw, SUPPORT[DONOR_LEDGER_PATH])
    donor_ledger = json.loads(donor_ledger_raw)
    donor_original = restore_complete(donor_raw, donor_ledger["profiles"]["candidate"])
    donor_parent = rewrite(donor_original, donor_ledger["profiles"]["parent"])
    need(identity(donor_original) == proof["complete_donor_original_inverse"]
         and identity(donor_parent) == proof["complete_donor_depth8_inverse"],
         "independently retained complete donor inverses match the admitted source proof")
    sources = {path:path.read_bytes() for path in
               (Path(__file__).resolve(), HERE/"source-edits.json", HERE/"patches.hepta")}
    need(all(identity(raw) == proof["inputs"][str(path)] for path,raw in sources.items()),
         "complete actual composer inputs match their admitted identities")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output/"producer").mkdir()
    retained = {"main2778.hepta":main_raw, "donor2487.hepta":donor_raw,
                "donor-original2487.hepta":donor_original, "donor-parent2487.hepta":donor_parent,
                "aggregate.hepta":candidate}
    for name, raw in retained.items():
        (output/name).write_bytes(raw)
        need((output/name).read_bytes() == raw, "entire independently retained aggregate source")
    for path, raw in sources.items():
        (output/"producer"/path.name).write_bytes(raw)
    need(main_path.read_bytes() == main_raw and donor_path.read_bytes() == donor_raw
         and donor_ledger_path.read_bytes() == donor_ledger_raw
         and all(path.read_bytes() == raw == (output/"producer"/path.name).read_bytes()
                 for path,raw in sources.items()),
         "all complete source inputs and fresh retained producer copies remain exact")
    proof.update(input_paths=dict(main=str(main_path), donor=str(donor_path)),
        complete_source_copies={name:identity(raw) for name,raw in retained.items()},
        complete_candidate_path="aggregate.hepta",
        producer={path.name:identity(raw) for path,raw in sources.items()})
    (output/"source-admission.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:proof[key] for key in (
        "status", "profile", "functions", "original_source", "donor_source", "source",
        "explicit_compatible_lineage_successor_included", "runtime_qualified",
        "public_qualification")}, sort_keys=True))


if __name__ == "__main__":
    main()
