#!/usr/bin/env python3
"""Derive guarded depth8 and positive64 profiles from the complete current2487 HIA source."""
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
LEDGER = {"bytes":2014486,"sha256":"eb4b66b512b110e6bedef3e377d890d3df40ce662bad2ce5827c1e90dd4eece5"}
GATEWAYS = {"bytes":9878,"sha256":"b057a2e3f440bad939bc90022da8a738b8169c43eec13f9ead5668bd7eeb7861"}
SUPPORT = {
    "tools/current_runtime/legacy_autograd_session_v1/compose.py": {
        "bytes": 22562,
        "sha256": "43c8f3734c1ca9e74fa6bce63443628b96c3b11b67842fa44aaaf5120903323c"
    },
    "tools/current_runtime/legacy_autograd_session_v1/source-edits.json": {
        "bytes": 96416,
        "sha256": "16ceac2c37761447d4c440993d7f1f7000c07db6f39eb5c0dbb146c33bdf6e7e"
    },
    "tools/current_runtime/legacy_autograd_session_v1/gateways.hepta": {
        "bytes": 9050,
        "sha256": "ae4085b805973cba1a0335d976f2be50a7c5c0d6f1322ef7f247911206ed8674"
    },
    "tools/current_runtime/unified_autograd_v1/gateways.hepta": {
        "bytes": 20427,
        "sha256": "e6e679044d2f123cb79e68c9e3e7a94c02828e71f4262f27a0ca4852333d540c"
    },
    "tests/unified_autograd_isolation_v1/run.py": {
        "bytes": 25073,
        "sha256": "e88ae70119673dafd05104bedd28f5459cd4028ed8e3903a1010bc4f40dc2d12"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/compose.py": {
        "bytes": 10773,
        "sha256": "cb35defe0d2926719255deb0699402a3430ca64e59219c03e0358da5cf600f95"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json": {
        "bytes": 28465,
        "sha256": "428851e9c096d15551438f1003a7fb83f5d92b7f77d7cf9dd5d30fcefa62452c"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/leaf_enable.hepta": {
        "bytes": 1590,
        "sha256": "d276b12b6394866333f1031572d235fadabfab341c527f916f9623e09fe7f4cb"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/compose.py": {
        "bytes": 13327,
        "sha256": "0bfeb3580f93ad2c6180631702caef5a6f0bfdb2089a8b83e1c777bcaaa4c615"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/source-edits.json": {
        "bytes": 867253,
        "sha256": "b14e5218f07985c6cd8df3a9db003efb8d91c567111a13eb7c71875495b33320"
    },
    "tools/current_runtime/scoped_view_positive_depth64_v1/patches.hepta": {
        "bytes": 14248,
        "sha256": "0d386c1ebd8df90bea5002e9bcd2e46157da96df69740cb2d40100e9afddb65f"
    },
    "tools/current_runtime/scoped_legacy_session_v1/compose.py": {
        "bytes": 14312,
        "sha256": "ec22565a215090a672ddd8f15dcd62cca547ab719286b62ae95d15b8525e95c4"
    },
    "tools/current_runtime/scoped_legacy_session_v1/source-edits.json": {
        "bytes": 965760,
        "sha256": "d42deb04add54d3bca7461255b2dea53ff8f9ae5b24055212b43ec428dc1db90"
    },
    "tools/current_runtime/scoped_legacy_session_v1/gateways.hepta": {
        "bytes": 9872,
        "sha256": "17849e67b49d189b8a7a192153d5b34cf9bdaae01e40a4288f80cd1d847a7450"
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
    "reports/legacy_autograd_session_v1/original2483.hepta": {
        "bytes": 7734059,
        "sha256": "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
    },
    "reports/f32_factory_explicit_modes_v1/original2440.hepta": {
        "bytes": 7567571,
        "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
    },
    "reports/public_leaf_canonical_handle_v1/candidate2440.hepta": {
        "bytes": 7567779,
        "sha256": "56eb22d233e4d5da359a7fc218612d0d2d5c78284f4026f5c62b6185897c497e"
    }
}
GATEWAY_NAMES = ("entry","command","state_header","legacy2483_frame_family")
CHANGED = ("command","state_header","legacy2483_frame_family")
SCOPE_NAMES = ("cross217220_canonical","cross217220_view_meta","cross217220_attach217","cross217220_create220","cross217220_gradient_canonical")
ALIASES = ("entry","legacy2483_previous_entry","legacy2483_previous_command","legacy2483_previous_state_header")
PARTITION_PREFIX = "scope_complete2487"
FAMILIES = (0,217,220,223)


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


def patch(source, profile, ledger, legacy, gateway_map, scope_map):
    row = ledger["profiles"][profile]
    original = legacy.units(source,HEADER,2487)
    result = rewrite(source,row)
    current = legacy.units(result,HEADER,2487)
    expected = dict(original)
    expected.update(gateway_map)
    if profile == "candidate":
        expected.update(scope_map)
    need(list(current) == list(original) and current == expected,
         "complete2487 order and exactly the explicitly selected whole-body replacements")
    changed = [name for name in original if current[name] != original[name]]
    need(changed == row["changed_names"] and not row["new_function_names"],
         "complete original function census with no nested wrapper or appended function")
    need(set(row["unchanged_original_functions"]) == set(original)-set(changed),
         "every unmodified original body is independently enumerated")
    for name,pin in row["unchanged_original_functions"].items():
        same(original[name],pin)
        need(current[name] == original[name],"every complete other current2487 body unchanged")
    for name,pin in ledger["complete_unchanged_entry_and_aliases"].items():
        same(original[name],pin)
        need(current[name] == original[name],"the existing complete entry and all three original-body aliases")
    for name in original:
        need(legacy.CALL.findall(original[name]) == legacy.CALL.findall(current[name]),
             "the entire ordered original call sequence, not only selected callees")
        need(original[name].splitlines()[0] == current[name].splitlines()[0],
             "every complete function declaration and ABI unchanged")
    typed = legacy.typed_gateways(current,GATEWAY_NAMES) + typed_scope(current,SCOPE_NAMES,legacy)
    need(typed == ledger["typed_gateways_and_scope"][profile],
         "all four complete gateways and five complete scope bodies have exact typed SSA")
    proof = dict(original=identity(source),current=identity(result),functions=2487,
        complete_original_functions=2487,complete_unchanged_functions=len(row["unchanged_original_functions"]),
        changed_functions=changed,appended_functions=[],
        complete_original_aliases={name:identity(current[name]) for name in ALIASES[1:]},
        complete_existing_entry=identity(current["entry"]),
        complete_typed_SSA=typed,whole_forward=True,whole_position_inverse=True,whole_global_inverse=True,
        complete_original_call_sequence_unchanged=True,undeclared_native_dependencies_added=False,
        existing_entry_unchanged=True,nested_wrapper_added=False)
    return result,proof


def scope_graph(original,current,ledger,legacy):
    before = {name:[v.decode("ascii") for v in legacy.CALL.findall(body)]
              for name,body in original.items()}
    after = {name:[v.decode("ascii") for v in legacy.CALL.findall(body)]
             for name,body in current.items()}
    need(before == after == ledger["all_original_call_edges"],
         "all2487 ordered complete call sequences and full source graph")
    pending,dependencies = list(SCOPE_NAMES),set()
    while pending:
        name = pending.pop()
        if name in dependencies:
            continue
        need(name in current,"every actual scoped local dependency")
        dependencies.add(name)
        pending.extend(after[name])
    callers = {name:[] for name in current}
    for name,targets in after.items():
        for target in set(targets):
            if target in callers:
                callers[target].append(name)
    pending,reverse = list(SCOPE_NAMES),set()
    while pending:
        name = pending.pop()
        if name in reverse:
            continue
        reverse.add(name)
        pending.extend(callers[name])
    direct = {name:sorted(callers[name]) for name in SCOPE_NAMES}
    need(sorted(dependencies) == ledger["complete_scope_dependencies"] and len(dependencies) == 235
         and sorted(reverse) == ledger["complete_scope_reverse_callers"] and len(reverse) == 512
         and direct == ledger["complete_scope_direct_callers"],
         "complete current235 local dependencies and512 reverse callers, distinct from historical2440")
    for name in dependencies:
        same(current[name],ledger["complete_scope_dependency_identities"][name])
    need(current["tad218_chain_leaf"] == original["tad218_chain_leaf"]
         and b'  v16:u64 = const() {"value":8}\n' in current["tad218_chain_leaf"],
         "the whole separate legacy218 source and its original depth8 bound")
    return dict(complete_original_call_sequence_unchanged=True,
        dependencies={name:identity(current[name]) for name in sorted(dependencies)},
        direct_callers={name:{caller:identity(current[caller]) for caller in names}
                        for name,names in direct.items()},
        reverse_callers=sorted(reverse),dependencies_count=235,reverse_callers_count=512,
        legacy218_depth8_unchanged=True)


def partition_source(source, partitioner, inputs):
    rng = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"]
    owners = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]
    units = partitioner.partition(source,rng,owners,PARTITION_PREFIX)
    parsed = partitioner.build.parse_source(source)
    manifest = dict(schema="heptatorch.complete-runtime-source.v1",name="scoped-complete2487-source-only",
        runtime=dict(path="runtime.hepta",sha256=identity(source)["sha256"],
                     **{key:parsed[key] for key in ("functions","blocks","instructions")}),
        units=[dict(name=name,path="units/"+name+".hepta",sha256=identity(raw)["sha256"])
               for name,raw in units])
    with tempfile.TemporaryDirectory(prefix="scoped-complete2487-source-") as directory:
        root = Path(directory)
        contents = {root/"runtime.hepta":source}
        contents.update({root/"units"/(name+".hepta"):raw for name,raw in units})
        def bind(path, expected):
            need(path in contents,"only complete actual in-memory partition bytes")
            raw = contents[path]
            need(identity(raw)["sha256"] == expected,"every complete original source-check bind")
            return raw
        actual, checked, summary = partitioner.build.check_sources(manifest,root,bind)
    need(actual == source and len(checked) == len(units) == 44 and summary["functions"] == 2487,
         "the complete unchanged original source checker and exactly44 actual source units")
    records = []
    for entry,raw,part in checked:
        records.append(dict(name=entry["name"],source=identity(raw),
            definitions=list(part["definitions"]),imports=sorted(part["imports"]),
            functions=part["functions"],blocks=part["blocks"],instructions=part["instructions"]))
    core = records[1:-1]
    need(all(row["instructions"] <= 3600 and row["blocks"] <= 1000
             and row["functions"] <= 65 for row in core),
         "unchanged original aggregate grouping limits3600/1000/65")
    return dict(schema="heptatorch.scoped-complete2487.static-partition.v1",
        prefix=PARTITION_PREFIX,complete_original_source_check=summary,
        complete_manifest=manifest,units=records,total_units=44,
        maximum_group_assignments=max(row["instructions"] for row in core),
        maximum_group_blocks=max(row["blocks"] for row in core),
        maximum_group_functions=max(row["functions"] for row in core),
        compiler_executed=False,objects_produced=False,runtime_qualified=False)


def compose(base_parent, profile):
    need(profile == "2487","one complete current2487 paired source profile")
    inputs = {}
    ledger_path,gateway_path = HERE/"source-edits.json",HERE/"gateways.hepta"
    ledger_raw,gateway_raw = ledger_path.read_bytes(),gateway_path.read_bytes()
    same(ledger_raw,LEDGER)
    same(gateway_raw,GATEWAYS)
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.scoped-complete2487.source-edits.v1"
         and ledger["functions"] == ledger["parent_functions"] == 2487
         and ledger["transaction_family_word_offset"] == 4088
         and ledger["allowed_committed_families"] == list(FAMILIES)
         and ledger["changed_gateway_functions"] == list(CHANGED)
         and ledger["changed_scope_functions"] == list(SCOPE_NAMES),
         "the exact complete2487 source and explicit scoped-family/positive64 contract")
    same(base_parent,ledger["base"])
    for relative,pin in SUPPORT.items():
        path = ROOT/relative
        raw = path.read_bytes()
        same(raw,pin)
        inputs[path] = raw
    legacy = load("tools/current_runtime/legacy_autograd_session_v1/compose.py",
                  "scoped_complete2487_original_legacy",inputs)
    canonical = load("tools/current_runtime/public_leaf_canonical_handle_v1/compose.py",
                     "scoped_complete2487_original_canonical",inputs)
    scoped = load("tools/current_runtime/scoped_legacy_session_v1/compose.py",
                  "scoped_complete2487_historical_scope",inputs)
    partitioner = load("tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
                       "scoped_complete2487_original_partitioner",inputs)
    canonical2483 = inputs[ROOT/"reports/legacy_autograd_session_v1/original2483.hepta"]
    reconstructed_base,legacy_proof = legacy.compose(canonical2483)
    need(reconstructed_base == base_parent and legacy_proof["functions"] == 2487
         and legacy_proof["original_canonical_leaf_source_admission"]["functions"] == 2483,
         "entire original legacy2487 constructor and full canonical2483 ancestry reexecuted")
    canonical2440,canonical2440_proof = canonical.compose(
        inputs[ROOT/"reports/f32_factory_explicit_modes_v1/original2440.hepta"],"2440")
    need(canonical2440 == inputs[ROOT/"reports/public_leaf_canonical_handle_v1/candidate2440.hepta"],
         "entire original canonical2440 constructor reexecuted for the historical scope donor")
    donor_parent,donor_candidate,scope_proof = scoped.compose(canonical2440,"2444")
    old = legacy.units(base_parent,HEADER,2487)
    historical = legacy.units(canonical2440,HEADER,2440)
    left_donor,right_donor = legacy.units(donor_parent,HEADER,2444),legacy.units(donor_candidate,HEADER,2444)
    scope_map = {name:right_donor[name] for name in SCOPE_NAMES}
    for row in ledger["complete_prior_2440_boundary_matches"]:
        name = row["name"]
        same(old[name],row)
        need(old[name] == historical[name] == left_donor[name],
             "every complete original current2487 scope body equals the exact historical2440 body")
    old_gateway_raw = inputs[ROOT/"tools/current_runtime/legacy_autograd_session_v1/gateways.hepta"]
    need(old_gateway_raw == b"".join(legacy.derive_gateways(
        inputs[ROOT/"tools/current_runtime/unified_autograd_v1/gateways.hepta"]).values()),
         "all four complete original gateways derive from their entire historical source")
    need(rewrite(old_gateway_raw,ledger["gateway_source"]) == gateway_raw,
         "exactly four explicit family223 edits in the existing gateway set")
    donor_gateway = inputs[ROOT/"tools/current_runtime/scoped_legacy_session_v1/gateways.hepta"]
    need(donor_gateway.count(b"scope2440_") == 6
         and donor_gateway.replace(b"scope2440_",b"legacy2483_") == gateway_raw,
         "whole independently reconstructed scoped2444 gateways with only existing symbol-prefix correspondence")
    gateway_map = legacy.units(gateway_raw,b"",4)
    need(tuple(gateway_map) == GATEWAY_NAMES
         and gateway_map["entry"] == old["entry"],
         "four existing gateway names and the unchanged complete existing entry")
    parent,parent_proof = patch(base_parent,"parent",ledger,legacy,gateway_map,scope_map)
    candidate,candidate_proof = patch(base_parent,"candidate",ledger,legacy,gateway_map,scope_map)
    need(rewrite(parent,ledger["profiles"]["pair"]) == candidate,
         "the complete guarded pair differs only by five exact scope functions with both inverses")
    left,right = legacy.units(parent,HEADER,2487),legacy.units(candidate,HEADER,2487)
    differences = [name for name in left if left[name] != right[name]]
    need(differences == list(SCOPE_NAMES)
         and set(ledger["profiles"]["pair"]["unchanged_original_functions"]) == set(left)-set(SCOPE_NAMES),
         "the five exact ordered pair differences and all2482 other complete bodies")
    for name,pin in ledger["profiles"]["pair"]["unchanged_original_functions"].items():
        same(left[name],pin)
        need(left[name] == right[name],"every complete non-target pair body unchanged")
    graph = scope_graph(old,right,ledger,legacy)
    partitions = {name:partition_source(raw,partitioner,inputs)
                  for name,raw in (("base",base_parent),("parent",parent),("candidate",candidate))}
    memberships = {name:[(row["name"],row["definitions"],row["imports"]) for row in value["units"]]
                   for name,value in partitions.items()}
    need(memberships["base"] == memberships["parent"] == memberships["candidate"],
         "all44 unit names, complete function order and import population unchanged")
    base_changed = [i-1 for i,(a,b) in enumerate(zip(partitions["base"]["units"],partitions["parent"]["units"]))
                    if a["source"] != b["source"]]
    pair_changed = [i-1 for i,(a,b) in enumerate(zip(partitions["parent"]["units"],partitions["candidate"]["units"]))
                    if a["source"] != b["source"]]
    need(base_changed == ledger["changed_groups_base_parent"] == [0,35,40]
         and pair_changed == ledger["changed_groups_parent_candidate"] == [2,13],
         "actual complete source partitions: three guard groups and two positive64 groups")
    for name,value in partitions.items():
        need([value[key] for key in ("maximum_group_assignments","maximum_group_blocks","maximum_group_functions")]
             == [3597,995,65],"complete current grouping maxima within unchanged original limits")
    complete_partition = dict(**partitions,original_limits=dict(partitioner.build.LIMITS),
        grouping_limits=dict(assignments=3600,blocks=1000,functions=65),
        base_to_parent_changed_groups=base_changed,parent_to_candidate_changed_groups=pair_changed,
        complete_partition_membership_unchanged=True,pair_unchanged_units=42,
        compiler_executed=False,native_executed=False)
    need(all(path.read_bytes() == raw for path,raw in inputs.items())
         and ledger_path.read_bytes() == ledger_raw and gateway_path.read_bytes() == gateway_raw,
         "every complete ancestor, support, constructor, source and ledger remains unchanged")
    proof = dict(schema="heptatorch.scoped-complete2487.paired-source.v1",
        status="SOURCE_ONLY_COMPLETE2487_SCOPED_SESSION_FAMILIES_AND_POSITIVE64_DERIVED",
        profile="scoped_complete2487",functions=2487,original_parent_functions=2487,
        original_source=identity(parent),source=identity(candidate),source_sha256=identity(candidate)["sha256"],
        base_parent=identity(base_parent),canonical2483=identity(canonical2483),canonical2440=identity(canonical2440),
        complete_prior_legacy_source_admission=legacy_proof,
        complete_prior_scoped2444_source_admission=scope_proof,
        complete_original_canonical2440_source_admission=canonical2440_proof,
        complete_profiles=dict(parent=parent_proof,candidate=candidate_proof),
        complete_typed_SSA=dict(parent=parent_proof["complete_typed_SSA"],candidate=candidate_proof["complete_typed_SSA"]),
        complete_partition=complete_partition,complete_current_scope_graph=graph,
        complete_source_ledger=identity(ledger_raw),complete_replacement=identity(gateway_raw),
        complete_support={path.relative_to(ROOT).as_posix():identity(raw) for path,raw in inputs.items()},
        complete_gateway_source_inverse=True,complete_historical_gateway_derivation=True,
        changed_gateway_functions=list(CHANGED),changed_scope_functions=differences,unchanged_function_count=2482,
        complete_unchanged_functions={name:identity(left[name]) for name in left if name not in SCOPE_NAMES},
        complete_original_entry_and_aliases={name:identity(left[name]) for name in ALIASES},
        transaction_family_word_offset=4088,allowed_committed_families=list(FAMILIES),
        legacy_version1_only=True,explicit_v2_v3_routes_unchanged=True,scoped2300_family=223,
        original_call_graph_unchanged=True,existing_entry_unchanged=True,nested_wrapper_added=False,
        complete_original3104_inputs_unchanged=True,old88_parent_depth9_refusals_preserved=True,
        old88_depth9_refusals_apply_to_successor=False,successor_depth65_refusals_require_actual_qualification=True,
        original_empty_scoped_view_refusal_preserved=True,legacy218_depth8_unchanged=True,
        scopes=ledger["scope_boundaries"],whole_forward=True,whole_position_inverse=True,whole_global_inverse=True,
        Owner_layout_changed=False,Owner_header_fields_added=False,function_arity_changed=False,
        command_format_or_version_changed=False,expected_status_or_raw_response_rewritten=False,
        source_only=True,compiler_executed=False,native_executed=False,Torch_executed=False,
        old_qualification_transferred=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False,public_qualification="HOLD")
    return parent,candidate,proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",choices=("2487",),required=True)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    source_path = args.source.resolve(strict=True)
    base = source_path.read_bytes()
    sources = {path:path.read_bytes() for path in
               (Path(__file__).resolve(),HERE/"source-edits.json",HERE/"gateways.hepta")}
    parent,candidate,proof = compose(base,args.parent)
    output = args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    (output/"producer").mkdir()
    for name,raw in (("base.hepta",base),("parent.hepta",parent),("aggregate.hepta",candidate)):
        (output/name).write_bytes(raw)
        need((output/name).read_bytes() == raw,"entire independently reproduced aggregate source")
    for path,raw in sources.items():
        (output/"producer"/path.name).write_bytes(raw)
    proof.update(parent_path=str(source_path),complete_base_copy="base.hepta",
        complete_parent_copy="parent.hepta",complete_candidate_path="aggregate.hepta",
        producer={path.name:identity(raw) for path,raw in sources.items()})
    need(source_path.read_bytes() == base and all(path.read_bytes() == raw ==
         (output/"producer"/path.name).read_bytes() for path,raw in sources.items()),
         "every actual constructor source and all retained copies remain unchanged")
    (output/"source-admission.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:proof[key] for key in
        ("status","profile","functions","original_source","source","runtime_qualified","public_qualification")},
        sort_keys=True))


if __name__ == "__main__":
    main()
