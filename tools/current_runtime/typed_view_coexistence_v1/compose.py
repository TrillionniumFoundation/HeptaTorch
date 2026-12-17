#!/usr/bin/env python3
"""Derive explicit typed-view coexistence from the complete guarded2487 HIA source."""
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
LEDGER = {"bytes":2642090,"sha256":"17a431240354a283faf4200f3798c11aa16ab7402e8e7c18bc75150fefec13b2"}
GATEWAYS = {"bytes":20534,"sha256":"75c027b3d22cfbf96ef8c48ae9f1dd010d6cbd25a2604b79d9b80030fefead1e"}
PROTOCOL = {"bytes":142292,"sha256":"c490729a2c30ed52506b43395aea9a0166d770647453f798063a5e689bf2c6fc"}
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
    },
    "tools/current_runtime/scoped_complete2487_v1/compose.py": {
        "bytes": 34058,
        "sha256": "da10159e9583b0c8bd7af2801552592d1b897f103a0d4964f6dd2f56f1d87e29"
    },
    "tools/current_runtime/scoped_complete2487_v1/source-edits.json": {
        "bytes": 2014486,
        "sha256": "eb4b66b512b110e6bedef3e377d890d3df40ce662bad2ce5827c1e90dd4eece5"
    },
    "tools/current_runtime/scoped_complete2487_v1/gateways.hepta": {
        "bytes": 9878,
        "sha256": "b057a2e3f440bad939bc90022da8a738b8169c43eec13f9ead5668bd7eeb7861"
    },
    "reports/scoped_complete2487_v1/original2487.hepta": {
        "bytes": 7743169,
        "sha256": "2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552"
    },
    "reports/scoped_complete2487_v1/candidate2487.hepta": {
        "bytes": 7744000,
        "sha256": "b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304"
    },
    "tools/current_runtime/cross_family_contract_v1/compose.py": {
        "bytes": 8934,
        "sha256": "3e745400badf488cd0d254dd3825d8f648ac83c42ecd17bb2b42445c77cbb39c"
    },
    "tools/current_runtime/cross_family_views_v1/compose.py": {
        "bytes": 8192,
        "sha256": "7cbab8f54fce74bcc37683d8bfa6eb9c896aa998ba8ff73c8283d60b797ce750"
    },
    "tools/current_runtime/cross_family_views_v2/compose.py": {
        "bytes": 6351,
        "sha256": "aebbdc5d5a79764127e999f8c44522d8f4a190ff050ea74fbfe10ff1e2c8c418"
    },
    "tools/current_runtime/cross_family_views_v3/compose.py": {
        "bytes": 5763,
        "sha256": "9228a0596bb93f2e75cbf9f1987cbddc39768b50194d8116899073e33adb5fbf"
    },
    "tools/current_runtime/cross_family_add_v1/compose.py": {
        "bytes": 8939,
        "sha256": "f1fd58d5edbdebf420142d4a777e981afa51f503120a07dec936e74edb47ccaf"
    },
    "tools/current_runtime/cross_family_add_v2/compose.py": {
        "bytes": 5253,
        "sha256": "b1de57d02145aa33114fb0c4658a55a7928e28bc24da1b462e7716e0112d88ee"
    },
    "tools/current_runtime/cross_family_add_v2/build.py": {
        "bytes": 4213,
        "sha256": "824c3a6eee219b6223d73a85802153d19452a9af0b3d5525f6952454d5b67a41"
    },
    "tools/current_runtime/cross_family_add_v1/emit.py": {
        "bytes": 12291,
        "sha256": "bd0127ac2cabdaa3be7118900d8b30cb2b0681425c5b365fbab279e0d9a9c025"
    },
    "tools/current_runtime/cross_family_add_v1/contracts.py": {
        "bytes": 3886,
        "sha256": "a82d9ad8eb6ef2f5de55f1aaed2716374d6cf37c92cca5010d3a569db6c2df82"
    },
    "tools/current_runtime/cross_family_views_v1/emit.py": {
        "bytes": 18150,
        "sha256": "9f8a7a5526762a40236d7ca7fcc18b4acb9417a8ea57a8c1edd1469c180d7dfb"
    },
    "reports/cross_family_add_v2/README.md": {
        "bytes": 4477,
        "sha256": "0c69200a8ba74c28ca962e7c51168f89942ee635cbc9ec05579e7c2a7685065d"
    },
    "compatibility/rankn-extension-protocols.json": {
        "bytes": 21021,
        "sha256": "e3daaf191cdbee65ac0783f27b67be5159f6c49d235f8185b34628c3c8c792e4"
    }
}
CHANGED = ("entry","command","state_header")
ADDED = ("coexist60028_fresh","coexist60028_record","coexist60028_frame_scope","coexist60028_command","coexist60028_emit_response")
GATEWAY_NAMES = CHANGED + ADDED
ALIASES = ("legacy2483_previous_entry","legacy2483_previous_command","legacy2483_previous_state_header")
PARTITION_PREFIX = "typed_view_coexistence2492"
FAMILIES = (0,217,220,223,225)
PROFILE = "typed_view_coexistence2492"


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


def patch(source, ledger, legacy, gateway_map):
    row = ledger["source"]
    original = legacy.units(source,HEADER,2487)
    result = rewrite(source,row)
    current = legacy.units(result,HEADER,2492)
    expected = dict(original)
    expected.update(gateway_map)
    need(list(original) == ledger["original_function_order"]
         and list(current) == ledger["current_function_order"] and current == expected,
         "the complete ordered original2487 bodies plus exactly three changed and five added bodies")
    changed = [name for name in original if current[name] != original[name]]
    added = [name for name in current if name not in original]
    need(changed == list(CHANGED) == ledger["changed_names"]
         and added == list(ADDED) == ledger["new_function_names"],
         "all original declarations and the exact explicit coexistence additions")
    need(set(ledger["unchanged_original_functions"]) == set(original)-set(CHANGED)
         and len(ledger["unchanged_original_functions"]) == 2484,
         "all2484 complete unchanged original bodies, with no bare-name substitute")
    for name,pin in ledger["unchanged_original_functions"].items():
        same(original[name],pin)
        need(current[name] == original[name],"every complete non-target original body unchanged")
    for name in original:
        need(original[name].splitlines()[0] == current[name].splitlines()[0],
             "every original function signature and external ABI unchanged")
    for name in GATEWAY_NAMES:
        record = ledger["complete_changed_and_added_functions"][name]
        same(current[name],record)
        need(current[name] == record["text"].encode("ascii") == gateway_map[name],
             "each entire explicit body equals its sealed physical gateway source")
    for name in ALIASES:
        need(current[name] == original[name],"all three entire original gateway aliases preserved")
    typed = typed_scope(current,GATEWAY_NAMES,legacy)
    need(typed == ledger["typed_SSA"],"all eight complete typed SSA graphs and exact ordered calls")
    return result,dict(original=identity(source),current=identity(result),
        original_functions=2487,functions=2492,changed_functions=changed,
        appended_functions=added,complete_unchanged_functions=2484,
        complete_unchanged_body_identities=dict(ledger["unchanged_original_functions"]),
        complete_original_aliases={name:identity(current[name]) for name in ALIASES},
        complete_typed_SSA=typed,whole_forward=True,whole_position_inverse=True,whole_global_inverse=True,
        every_original_signature_unchanged=True,nested_wrapper_added=False)


def scope_graph(original,current,ledger,legacy,partitioner,inputs):
    before = {name:[v.decode("ascii") for v in legacy.CALL.findall(body)]
              for name,body in original.items()}
    after = {name:[v.decode("ascii") for v in legacy.CALL.findall(body)]
             for name,body in current.items()}
    need(before == ledger["complete_original_calls"] and after == ledger["complete_candidate_calls"],
         "every complete original and current ordered call sequence")
    need(all(before[name] == after[name] for name in original if name not in CHANGED),
         "all2484 original non-target complete call sequences unchanged")
    rng = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"]
    external = set(partitioner.build.parse_source(rng,unit=True)["exports"])
    external = {name.decode("ascii") for name in external}
    need(external == set(ledger["complete_external_exports"]) and len(external) == 9,
         "exactly the original RNG nine exported symbols, not private support definitions")
    pending,dependencies,used = list(GATEWAY_NAMES),set(),set()
    while pending:
        name = pending.pop()
        if name in external:
            used.add(name)
            continue
        if name in dependencies:
            continue
        need(name in current,"every actual local source dependency")
        dependencies.add(name)
        pending.extend(after[name])
    need(sorted(dependencies) == ledger["complete_new_gateway_closure"]
         and sorted(used) == ledger["used_external_exports"],
         "complete local closure and actual external source dependencies")
    for name in dependencies:
        same(current[name],ledger["complete_new_gateway_dependencies"][name])
    protected = ("legacy2483_frame_family","tad218_chain_leaf","tad218_view_local",
        "tb221_metadata","tb221_chain_leaf","tb221_source_valid","tb221_lookup",
        "tb220_gradient_lookup","tb221_graph_node_release_ordered")
    need(all(current[name] == original[name] for name in protected),
         "full unactivated classifier and per-descriptor lookup, metadata, gradient and release predicates")
    need(b'  v16:u64 = const() {"value":8}\n' in current["tad218_chain_leaf"],
         "the entire independent legacy218 depth8 bound remains unchanged")
    return dict(complete_original_calls=before,complete_candidate_calls=after,
        complete_local_dependencies={name:identity(current[name]) for name in sorted(dependencies)},
        complete_local_dependency_count=len(dependencies),used_external_exports=sorted(used),
        complete_external_exports=sorted(external),
        protected_descriptor_bodies={name:identity(current[name]) for name in protected},
        old_unactivated_classifier_unchanged=True,legacy218_depth8_unchanged=True,
        complete_existing_metadata_and_reclamation_bodies_unchanged=True)


def partition_source(source, partitioner, inputs, function_count):
    rng = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"]
    owners = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]
    units = partitioner.partition(source,rng,owners,PARTITION_PREFIX)
    parsed = partitioner.build.parse_source(source)
    manifest = dict(schema="heptatorch.complete-runtime-source.v1",name="typed-view-coexistence-source-only",
        runtime=dict(path="runtime.hepta",sha256=identity(source)["sha256"],
                     **{key:parsed[key] for key in ("functions","blocks","instructions")}),
        units=[dict(name=name,path="units/"+name+".hepta",sha256=identity(raw)["sha256"])
               for name,raw in units])
    with tempfile.TemporaryDirectory(prefix="typed-view-coexistence-source-") as directory:
        root = Path(directory)
        contents = {root/"runtime.hepta":source}
        contents.update({root/"units"/(name+".hepta"):raw for name,raw in units})
        def bind(path, expected):
            need(path in contents,"only complete actual in-memory partition bytes")
            raw = contents[path]
            need(identity(raw)["sha256"] == expected,"every complete original source-check bind")
            return raw
        actual, checked, summary = partitioner.build.check_sources(manifest,root,bind)
    need(actual == source and len(checked) == len(units) == 44 and summary["functions"] == function_count,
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
    return dict(schema="heptatorch.typed-view-coexistence.static-partition.v1",
        prefix=PARTITION_PREFIX,complete_original_source_check=summary,
        complete_manifest=manifest,units=records,total_units=44,
        maximum_group_assignments=max(row["instructions"] for row in core),
        maximum_group_blocks=max(row["blocks"] for row in core),
        maximum_group_functions=max(row["functions"] for row in core),
        compiler_executed=False,objects_produced=False,runtime_qualified=False)


def compose(parent_source, profile="2492"):
    need(profile == "2492","one explicit complete2492 coexistence source profile")
    inputs = {}
    own_paths = {"source-edits.json":LEDGER,"gateways.hepta":GATEWAYS,"protocol.json":PROTOCOL}
    own = {}
    for name,pin in own_paths.items():
        raw = (HERE/name).read_bytes()
        same(raw,pin)
        own[name] = raw
    ledger,protocol = json.loads(own["source-edits.json"]),json.loads(own["protocol.json"])
    need(ledger["schema"] == "heptatorch.typed-view-coexistence.source-edits.v1"
         and ledger["functions"] == 2492 and ledger["parent_functions"] == 2487
         and ledger["scope"]["mode"] == 225 and ledger["scope"]["opcode"] == 60028,
         "the fixed explicit activation source contract")
    need(protocol["schema"] == "heptatorch.typed-view-coexistence.protocol.v1"
         and protocol["canonical_record"] == [60028,1,1,225,0,0,0,0]
         and protocol["frame_bytes"] == 96 and protocol["reply_bytes"] == 64
         and [protocol[key] for key in ("committed","pending","pending_effect")] == [225,481,993]
         and protocol["transaction_family_word_offset"] == 4088,
         "one complete disclosed versioned session activation, with no new Owner field")
    same(parent_source,ledger["source"]["original"])
    same(parent_source,protocol["parent"])
    for relative,pin in SUPPORT.items():
        path = ROOT/relative
        raw = path.read_bytes()
        same(raw,pin)
        inputs[path] = raw
    prior = load("tools/current_runtime/scoped_complete2487_v1/compose.py",
                 "typed_view_coexistence_complete_scoped_parent",inputs)
    legacy = load("tools/current_runtime/legacy_autograd_session_v1/compose.py",
                  "typed_view_coexistence_complete_source_parser",inputs)
    partitioner = load("tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
                       "typed_view_coexistence_original_partitioner",inputs)
    base = inputs[ROOT/"reports/scoped_complete2487_v1/original2487.hepta"]
    guarded_depth8,reconstructed_parent,prior_proof = prior.compose(base,"2487")
    need(reconstructed_parent == parent_source ==
         inputs[ROOT/"reports/scoped_complete2487_v1/candidate2487.hepta"]
         and prior_proof["functions"] == 2487 and prior_proof["source"] == identity(parent_source)
         and prior_proof["complete_prior_legacy_source_admission"]["functions"] == 2487
         and prior_proof["complete_original_canonical2440_source_admission"]["functions"] == 2440,
         "the entire original current2487 constructor and all original canonical/legacy/scoped ancestry reexecuted")
    allocation = protocol["allocation_review"]
    registry_path = allocation["whole_registration"]["path"]
    registry = inputs[ROOT/registry_path]
    same(registry,allocation["whole_registration"])
    need(registry == allocation["whole_registration"]["text"].encode("ascii")
         and all(row["opcode"] not in (60028,60029) for row in json.loads(registry)["assignments"]),
         "the complete fixed main registry has no prior60028 or60029 allocation")
    for relative,row in allocation["complete_historical_sources"].items():
        same(inputs[ROOT/relative],row)
        need(inputs[ROOT/relative] == row["text"].encode("ascii"),
             "every whole original session-family lineage source")
    add_emitter = inputs[ROOT/"tools/current_runtime/cross_family_add_v1/emit.py"]
    views_emitter = inputs[ROOT/"tools/current_runtime/cross_family_views_v1/emit.py"]
    need(b"MODE=224\nOPCODE=2301\n" in add_emitter
         and b"MODE = 223\nOPCODE = 2300\n" in views_emitter,
         "the historical Add224 and shared-view223 allocations are explicitly preserved")
    old = legacy.units(parent_source,HEADER,2487)
    need(not re.search(rb'\{"value":60028\}',parent_source),
         "the whole selected parent has no prior60028 literal or dispatcher allocation")
    gateway = legacy.units(own["gateways.hepta"],b"",8)
    need(tuple(gateway) == GATEWAY_NAMES,"the exact three gateway and five helper definitions")
    candidate,patch_proof = patch(parent_source,ledger,legacy,gateway)
    same(candidate,protocol["source"])
    current = legacy.units(candidate,HEADER,2492)
    graph = scope_graph(old,current,ledger,legacy,partitioner,inputs)
    partitions = {name:partition_source(raw,partitioner,inputs,count)
                  for name,raw,count in (("parent",parent_source,2487),("candidate",candidate,2492))}
    for name,proof in partitions.items():
        need(proof["units"] == ledger["complete_partitions"][name],
             "all44 complete independently reconstructed module bytes, definitions, imports and counts")
    need(partitions["parent"]["units"][0] == partitions["candidate"]["units"][0]
         and partitions["parent"]["units"][-1] == partitions["candidate"]["units"][-1],
         "the complete original rng and Owner support units are byte-identical")
    need(all(path.read_bytes() == raw for path,raw in inputs.items())
         and all((HERE/name).read_bytes() == raw for name,raw in own.items()),
         "every complete ancestor, source, support and ledger remains unchanged")
    proof = dict(schema="heptatorch.typed-view-coexistence.paired-source.v1",
        status="SOURCE_ONLY_EXPLICIT_TYPED_VIEW_COEXISTENCE2492_DERIVED",
        profile=PROFILE,functions=2492,original_parent_functions=2487,
        original_source=identity(parent_source),source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],base_parent=identity(base),
        complete_prior_scoped2487_source_admission=prior_proof,
        complete_original_guarded_depth8_source=identity(guarded_depth8),
        complete_source_derivation=patch_proof,complete_source_graph=graph,
        complete_typed_SSA=patch_proof["complete_typed_SSA"],
        complete_partition=dict(**partitions,original_limits=dict(partitioner.build.LIMITS),
            grouping_limits=dict(assignments=3600,blocks=1000,functions=65),
            source_only=True,compiler_executed=False,native_executed=False),
        complete_source_ledger=identity(own["source-edits.json"]),
        complete_replacement=identity(own["gateways.hepta"]),
        complete_protocol=identity(own["protocol.json"]),
        complete_support={path.relative_to(ROOT).as_posix():identity(raw) for path,raw in inputs.items()},
        explicit_session_scope=protocol["frontend"]["public_session_scope"],
        activation_record=protocol["canonical_record"],activation_frames_are_additional=True,
        historical_mixed_Add224_allocation_preserved=True,
        mode225_allocation_is_image_scoped=True,
        entire_main2778_noncollision_checked_by_frozen_source_audit=True,
        main2778_is_not_this_source_parent=True,
        complete_original3104_inputs_and_case_program_unchanged=True,
        unactivated_isolation8_require_fresh_native_execution=True,
        per_descriptor_metadata_gradient_and_release_bodies_unchanged=True,
        full_original_Owner_step_unchanged=True,
        original_stack_limits_preserved=True,native_stack_and_Owner_rollback_qualified=False,
        whole_forward=True,whole_position_inverse=True,whole_global_inverse=True,
        Owner_layout_changed=False,Owner_header_fields_added=False,
        existing_function_arity_changed=False,original_command_format_or_version_changed=False,
        expected_status_or_raw_response_rewritten=False,source_only=True,
        compiler_executed=False,native_executed=False,Torch_executed=False,
        old_qualification_transferred=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False,public_qualification="HOLD")
    return parent_source,candidate,proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",choices=("2492",),required=True)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    source_path = args.source.resolve(strict=True)
    original = source_path.read_bytes()
    sources = {path:path.read_bytes() for path in
               (Path(__file__).resolve(),HERE/"source-edits.json",HERE/"gateways.hepta",HERE/"protocol.json")}
    parent,candidate,proof = compose(original,args.profile)
    output = args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    (output/"producer").mkdir()
    for name,raw in (("parent.hepta",parent),("aggregate.hepta",candidate)):
        (output/name).write_bytes(raw)
        need((output/name).read_bytes() == raw,"every complete independently reconstructed source copy")
    for path,raw in sources.items():
        (output/"producer"/path.name).write_bytes(raw)
    proof.update(parent_path=str(source_path),complete_parent_copy="parent.hepta",
        complete_candidate_path="aggregate.hepta",
        producer={path.name:identity(raw) for path,raw in sources.items()})
    need(source_path.read_bytes() == original and all(path.read_bytes() == raw ==
         (output/"producer"/path.name).read_bytes() for path,raw in sources.items()),
         "every complete physical constructor input and retained output remains unchanged")
    (output/"source-admission.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:proof[key] for key in
        ("status","profile","functions","original_source","source","runtime_qualified","public_qualification")},
        sort_keys=True))


if __name__ == "__main__":
    main()
