#!/usr/bin/env python3
"""Compose explicit225 typed-view coexistence into the whole current main2778 lineage."""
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
PARENT_NAMESPACE = "tools/current_runtime/scoped_common2778_union_v1/"
DONOR_NAMESPACE = "tools/current_runtime/typed_view_coexistence_v1/"
MAIN = {"bytes":9123451,"sha256":"c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"}
PARENT = {"bytes":9190348,"sha256":"7810093bfe84f5e83072075823b27f76bba84c08d8bc3a2e66cdab0740c52a32"}
DONOR = {"bytes":7744000,"sha256":"b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304"}
DONOR2492 = {"bytes":7757912,"sha256":"af6ddda6f3773eb80327f56ac06f56ff83d754f3b84e3f3c63bfc887a30762fd"}
CANDIDATE = {"bytes":9213149,"sha256":"fa36c63961c39fb0937fbf7036363b45348ba9da2e05624468201eb9dce74cc9"}
LOCAL_INPUTS = {
    "source-edits.json": {
        "bytes": 1210758,
        "sha256": "c605bf6226e9c19fa042981b86d948721e6c6eacff529ef7ef58ce91b4187ad9"
    },
    "patches.hepta": {
        "bytes": 83416,
        "sha256": "d2520b82721df4744dff549a22ff65fd9495627677c04dfdd765198697342547"
    },
    "descriptor-closure.json": {
        "bytes": 2406680,
        "sha256": "2133e2198be632ec3e20a90aa2ecdb56c07e2a41d309da7cd8ce30d9b28c7888"
    }
}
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
    },
    "tools/current_runtime/scoped_common2778_union_v1/patches.hepta": {
        "bytes": 122617,
        "sha256": "c39c70a63ba7550e2dffe0ddc1296a47e4f4773c69a5acbc543c69629f7f1930"
    },
    "tools/current_runtime/scoped_common2778_union_v1/source-edits.json": {
        "bytes": 1339928,
        "sha256": "ddbea7c58373bfec3eb6bd401cce1b71cc0dbc5f3394c7d812e7572db00a0170"
    },
    "tools/current_runtime/scoped_common2778_union_v1/compose.py": {
        "bytes": 39301,
        "sha256": "0a4ee524825176f4f08229181989be093e8ac4346efe75d944410d600edd178f"
    },
    "tools/current_runtime/scoped_common2778_union_v1/constructor-edits.json": {
        "bytes": 70961,
        "sha256": "2ea3fa0ca950c97396f4ae24459c14d2d9db631ceb3a828245853a135b2ac4fe"
    },
    "tools/current_runtime/scoped_common2778_union_v1/model.py": {
        "bytes": 13691,
        "sha256": "a5dcf4c0dcd593fb7fdf7f67c8aca64547befc3c3d327e0376f7c9c2d87b5fbd"
    },
    "tools/current_runtime/scoped_common2778_union_v1/contract.json": {
        "bytes": 7745,
        "sha256": "9d84e34f20d2067fc9f1c8d5e4ced1e60b3bbec33cbe82acb13ffe23c38207a6"
    },
    "tools/current_runtime/scoped_common2778_union_v1/README.md": {
        "bytes": 6239,
        "sha256": "a6dabeac19d73a762779b1900cc265ffcdfcca4736d79ed91a41dc70fd500529"
    },
    "reports/scoped_common2778_union_v1/root-conditional-gradient-source-review.json": {
        "bytes": 252815,
        "sha256": "6e735bba00b483b6a86343068484b475c85aeaba9bc2952ff4ce3a3245e47907"
    },
    "tools/current_runtime/scoped_common2778_union_v1/check.py": {
        "bytes": 21211,
        "sha256": "d81d88f590226dac315a844289da87aa44983f8d771c04928b5079b261d658c4"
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
    },
    "tools/current_runtime/typed_view_coexistence_v1/compose.py": {
        "bytes": 35502,
        "sha256": "1eab15ba33f4a30cc92b654d9aa233c7ec293c6a013c6a6a3c05e869fd05c949"
    },
    "tools/current_runtime/typed_view_coexistence_v1/source-edits.json": {
        "bytes": 2642090,
        "sha256": "2319b8f4b99217ec744ef72d0b89c34cf7b860f90e33d7601fdd650c140b7498"
    },
    "tools/current_runtime/typed_view_coexistence_v1/gateways.hepta": {
        "bytes": 20534,
        "sha256": "75c027b3d22cfbf96ef8c48ae9f1dd010d6cbd25a2604b79d9b80030fefead1e"
    },
    "tools/current_runtime/typed_view_coexistence_v1/protocol.json": {
        "bytes": 142292,
        "sha256": "c490729a2c30ed52506b43395aea9a0166d770647453f798063a5e689bf2c6fc"
    },
    "tools/current_runtime/typed_view_coexistence_v1/constructor-edits.json": {
        "bytes": 102665,
        "sha256": "5b96013a6a866e06058d6f694c0ae22daa1e48b694e289bdf3675559beca228a"
    }
}
PARTITION_PREFIX = "scoped_common2778_coexist225"
CHANGED = tuple(["entry","state_header","command","rankn_expand225_previous_command","gradient_binding","gradient_reference_retain","gradient_reference_release","dtype_original_gradient_audit","stridedchain2414_previous_graph_node_release","stridedchain2414_previous_tensor_row_release","strided60015_previous_private_tensor","tosgd_family","tosgd_previous_base_valid","tosgd_previous_descriptor_valid","tsgd229_step","tosgd_max_occurrence","tosgd_max_previous_occurrence","tosgd_wd_occurrence","tosgd_try_plain_occurrence","tosgd_try_max_occurrence","tosgd_try_wd_occurrence","tb221_metadata","u1542_rankn_adview_descriptor_valid","u1542_rankn_adview_public_state_valid","gradient_shape_matches","f64ad_global_dtype_audit"])
ADDED = tuple(["coexist60028_fresh","coexist60028_record","coexist60028_frame_scope","coexist60028_command","coexist60028_emit_response","coexist2778_previous_command","coexist2778_tensor_row_release","coexist2778_descriptor_valid"])
DONOR_HELPERS = ADDED[:5]
ROOTS = tuple(["u1542_rankn_adview_admit","coexist2778_descriptor_valid","u1542_rankn_adview_descriptor_valid","u1542_rankn_adview_public_state_valid","u1542_rankn_adview_or_original_descriptor_valid","tensor_row_release","dtype_original_graph_node_release","scalar_previous_dtype_audit","f64ad_global_dtype_audit","dtype_original_gradient_audit","gradient_binding","gradient_reference_retain","gradient_reference_release","gradient_shape_matches","private_tensor","tb220_private_gradient","half_dtype_audit","u1524_rankn_fill_admit","ua2019_scalar_previous_dtype_audit","ua2077_scalar_previous_dtype_audit"])
ADMIT_CALLERS = ["half_dtype_audit","u1524_rankn_fill_admit","ua2019_scalar_previous_dtype_audit","ua2077_scalar_previous_dtype_audit","f64ad_global_dtype_audit"]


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


def apply_current(parent_source, donor_candidate, patch_source, ledger, legacy, build):
    same(parent_source,PARENT)
    same(donor_candidate,DONOR2492)
    same(patch_source,ledger["patch_source"])
    need(ledger["schema"] == "heptatorch.scoped-common2778-coexist225.complete-source-inverse.v1"
         and ledger["parent_functions"] == 2809 and ledger["functions"] == 2817
         and ledger["changed_names"] == list(CHANGED) and ledger["added_names"] == list(ADDED),
         "complete bounded26-body/eight-addition source transformation")
    original = legacy.units(parent_source,HEADER,2809)
    donor = legacy.units(donor_candidate,HEADER,2492)
    candidate = rewrite(parent_source,ledger)
    current = legacy.units(candidate,HEADER,2817)
    patches = legacy.units(patch_source,HEADER,34)
    need(list(current)[:2809] == list(original)
         and list(current)[2809:] == list(ADDED)
         and list(patches) == list(CHANGED+ADDED),
         "complete original source order and exact appended definitions")
    changed = [name for name in original if original[name] != current[name]]
    need(set(changed) == set(CHANGED) and len(changed) == 26
         and set(current)-set(original) == set(ADDED) and not set(original)-set(current),
         "exact complete function difference without missing or unrelated bodies")
    for name in CHANGED:
        row = ledger["complete_changed_functions"][name]
        need(original[name] == row["before"].encode("ascii")
             and current[name] == row["after"].encode("ascii") == patches[name],
             "whole exact changed source body: "+name)
        same(original[name],row["before_identity"])
        same(current[name],row["after_identity"])
    for name in ADDED:
        row = ledger["complete_added_functions"][name]
        need(current[name] == row["body"].encode("ascii") == patches[name],
             "whole exact added source body: "+name)
        same(current[name],row)
    untouched = {name:identity(body) for name,body in original.items() if name not in CHANGED}
    need(len(untouched) == 2783 and untouched == ledger["unchanged_original_functions"]
         and all(current[name] == original[name] for name in untouched),
         "all2783 other complete current main parent functions remain byte-identical")
    before,after = build.parse_source(parent_source),build.parse_source(candidate)
    need(before["definitions"] == original and after["definitions"] == current
         and all(after["signatures"][name] == before["signatures"][name] for name in original),
         "independent full parse and all2809 original function type/effect signatures")
    donor_helpers = {}
    for name in DONOR_HELPERS:
        raw = donor[name]
        mapped = raw.replace(b'{"function":"legacy2483_previous_state_header"}',
                             b'{"function":"ua2019_state_header"}')
        mapped = mapped.replace(b'{"function":"legacy2483_frame_family"}',
                                b'{"function":"scoped2778_frame_family"}')
        need(mapped == current[name], "whole donor activation helper with exact main callee mapping: "+name)
        donor_helpers[name] = dict(original=identity(raw),current=identity(mapped),
            original_state_header_calls=raw.count(b'{"function":"legacy2483_previous_state_header"}'),
            original_classifier_calls=raw.count(b'{"function":"legacy2483_frame_family"}'))
    need(sum(row["original_state_header_calls"] for row in donor_helpers.values()) == 1
         and sum(row["original_classifier_calls"] for row in donor_helpers.values()) == 1,
         "exactly the two declared existing main call-target substitutions")
    need(current["coexist2778_previous_command"].replace(
             b"fn coexist2778_previous_command(",b"fn command(",1) == original["command"],
         "the entire prior scoped/main60027 dispatcher is retained as one exact alias")
    preserved_dispatchers = ("ua_frame_family","scoped2778_frame_family","scoped2778_previous_command",
        "rankn_typed_classify_previous_command","rankn_logical_not_previous_command",
        "rankn_logical_binary_previous_command")
    need(all(current[name] == original[name] for name in preserved_dispatchers),
         "all previous main classification/60027/60026/60025 dispatch bodies remain exact")
    typed = typed_scope(current,CHANGED+ADDED,legacy)
    expected = {row["name"]:row for row in ledger["complete_typed_SSA"]["checked"]}
    need(len(typed) == len(expected) == 34 and all(
        all(row[key] == expected[row["name"]][key] for key in ("blocks","edges","instructions"))
        and len(row["calls"]) == expected[row["name"]]["calls"] for row in typed),
         "all34 actual typed CFG/SSA definitions and exact finite census")
    same(candidate,CANDIDATE)
    return candidate,current,typed,donor_helpers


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


def closure_admission(definitions, graph, legacy, raw):
    archived = json.loads(raw)
    need(archived["source_functions"] == 2817
         and archived["complete_closure_function_count"] == 294
         and archived["source"] == graph["complete_candidate_source"],
         "the exact full2817 source and complete294-function closure")
    need(graph["complete_function_identities"] == archived["complete_current_source_function_identities"],
         "all2817 complete function identities match the independently reviewed slice")
    roots = archived["requested_roots"]
    need(roots == list(ROOTS) and graph["scoped_roots"] == roots
         and graph["complete_scoped_dependency_count"] == 294,
         "all20 full current admission/lifetime roots")
    direct = {name:targets.count("u1542_rankn_adview_admit")
              for name,targets in graph["all_ordered_named_calls"].items()}
    need(direct == archived["complete_current_reverse_admit_census"]
         and [name for name in definitions if direct[name]] == ADMIT_CALLERS
         and all(direct[name] == 1 for name in ADMIT_CALLERS),
         "all five complete actual admit callers and every named call occurrence")
    aggregate, actual_writers, terror_callers = set(), [], []
    for name,row in archived["complete_dependency_functions"].items():
        body = definitions[name]
        need(body == row["body"].encode("ascii"), "whole current dependency body: "+name)
        same(body,row)
        need(graph["all_ordered_named_calls"][name] == row["ordered_calls"],
             "whole ordered dependency calls: "+name)
        lines = body.decode("ascii").splitlines()
        effects = re.fullmatch(rb"fn \w+\([^)]*\) -> \([^)]*\) effects\(([^)]*)\) entry\(\w+\)",
                               body.splitlines()[0])
        need(effects is not None, "complete dependency effect declaration")
        inventory, block = [], None
        for number,line in enumerate(lines,1):
            match = re.fullmatch(r"block (\w+)\([^)]*\)",line)
            if match:
                block = match[1]
            assignment = re.fullmatch(r"  (?:\w+:\w+|_) = ([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
            if assignment is None:
                continue
            operation, arguments, encoded = assignment.groups()
            attributes = json.loads(encoded) if encoded else None
            if operation in ("buffer.store","buffer.fill_range","buffer.copy_range") or (
                    operation == "call" and attributes == {"function":"terror"}):
                inventory.append(dict(line=number,block=block,operation=operation,
                    arguments=arguments.split(",") if arguments else [],
                    attributes=attributes,source=line))
        need(dict(effects=effects[1].decode().split(","),sites=inventory) == row["direct_effect_inventory"],
             "complete actual primitive-write and terror inventory: "+name)
        if any(site["operation"].startswith("buffer.") for site in inventory):
            actual_writers.append(name)
        if "terror" in graph["all_ordered_named_calls"][name]:
            terror_callers.append(name)
    need(sorted(actual_writers) == archived["primitive_write_functions"]
         and sorted(terror_callers) == archived["direct_terror_callers"],
         "all four direct primitive writers and all27 direct terror callers remain explicit")
    rows = []
    for row in archived["complete_root_closures"]:
        root = row["name"]
        todo, reached = [root],set()
        while todo:
            name = todo.pop()
            if name in reached or name not in definitions:
                continue
            reached.add(name)
            todo.extend(graph["all_ordered_named_calls"][name])
        complete = [dict(name=name,**identity(definitions[name])) for name in sorted(reached)]
        need(complete == row["whole_closure"] and len(reached) == row["functions"]
             and sum(len(definitions[name]) for name in reached) == row["complete_closure_bytes"],
             "each entire current dependency closure: "+root)
        same(definitions[root],row["complete_root_identity"])
        need(sorted(reached.intersection(actual_writers)) == row["primitive_writers"]
             and sorted(reached.intersection(terror_callers)) == row["direct_terror_callers"],
             "per-root actual primitive/error write reachability")
        aggregate.update(reached)
        rows.append(row)
    need(set(archived["complete_dependency_functions"]) == aggregate
         and graph["complete_scoped_closure"] == {
             name:identity(definitions[name]) for name in sorted(aggregate)},
         "the complete union of all20 reviewed dependency roots, without omitted bodies")
    return dict(source=identity(raw),complete_roots=rows,complete_dependency_functions=294,
        complete_dependency_bytes=sum(len(definitions[name]) for name in aggregate),
        complete_admit_callers=ADMIT_CALLERS,primitive_writers=sorted(actual_writers),
        direct_terror_callers=sorted(terror_callers),
        whole_admission_read_only_claimed=False,
        first_error_tversion_terror_putw_preserved=True,native_executed=False)


def partition_source(source, partitioner, inputs, expected):
    rng = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"]
    owners = inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]
    units = partitioner.partition(source, rng, owners, PARTITION_PREFIX)
    parsed = partitioner.build.parse_source(source)
    need(parsed["functions"] == 2817, "only the exact2817 main-aware mode225 candidate")
    manifest = dict(schema="heptatorch.complete-runtime-source.v1",
        name="scoped-common2778-coexist225-source-only",
        runtime=dict(path="runtime.hepta",sha256=identity(source)["sha256"],
                     **{key:parsed[key] for key in ("functions","blocks","instructions")}),
        units=[dict(name=name,path="units/"+name+".hepta",sha256=identity(raw)["sha256"])
               for name,raw in units])
    with tempfile.TemporaryDirectory(prefix="scoped-common2778-coexist225-source-") as directory:
        root = Path(directory)
        contents = {root/"runtime.hepta":source}
        contents.update({root/"units"/(name+".hepta"):raw for name,raw in units})
        def bind(path, expected_sha256):
            need(path in contents, "only complete actual in-memory partition bytes")
            raw = contents[path]
            need(identity(raw)["sha256"] == expected_sha256, "every complete original source-check bind")
            return raw
        actual, checked, summary = partitioner.build.check_sources(manifest, root, bind)
    need(actual == source and len(checked) == len(units) == 54
         and summary["functions"] == parsed["functions"],
         "the complete unchanged original source checker and exactly54 actual source units")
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
    observed = dict(source=identity(source),functions=parsed["functions"],units=records,total_units=54,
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
    same(main_source,MAIN)
    same(donor_source,DONOR)
    inputs = {}
    for relative,pin in SUPPORT.items():
        path = ROOT/relative
        raw = path.read_bytes()
        same(raw,pin)
        inputs[path] = raw
    own_sources = {Path(__file__).resolve():Path(__file__).resolve().read_bytes()}
    for name,pin in LOCAL_INPUTS.items():
        raw = (HERE/name).read_bytes()
        same(raw,pin)
        own_sources[HERE/name] = raw
    inputs.update(own_sources)
    parent_checker = load(PARENT_NAMESPACE+"check.py","coexist225_complete_parent_source_gate",inputs)
    need(parent_checker.PINS == {path:SUPPORT[path] for path in parent_checker.PINS},
         "all original scoped/main source-gate dependencies remain exact")
    parent_check = parent_checker.check(main_source,donor_source)
    need(parent_check["status"] == "PASS_COMPLETE_SCOPED223_MAIN2778_SOURCE_GATE_ONLY"
         and parent_check["functions"] == 2809 and parent_check["source_only"] is True
         and parent_check["native_executed"] is False and parent_check["mode225_qualified"] is False
         and parent_check["source"] == PARENT,
         "the full original corrected2809 source gate executes before the new integration")
    parent_producer = load(PARENT_NAMESPACE+"compose.py","coexist225_complete_parent_producer",inputs)
    parent_source,parent_source_proof = parent_producer.compose(main_source,donor_source)
    same(parent_source,PARENT)
    need(parent_source_proof == parent_check["complete_source_admission"]
         and parent_source_proof["source"] == identity(parent_source),
         "complete repeated original parent source admission equals every original checker field")
    donor_producer = load(DONOR_NAMESPACE+"compose.py","coexist225_complete_donor_producer",inputs)
    need(donor_producer.SUPPORT == {path:SUPPORT[path] for path in donor_producer.SUPPORT},
         "all full original2492 donor constructor dependencies remain exact")
    donor_parent,donor_candidate,donor_proof = donor_producer.compose(donor_source,"2492")
    need(donor_parent == donor_source
         and donor_proof["schema"] == "heptatorch.typed-view-coexistence.paired-source.v1"
         and donor_proof["status"] == "SOURCE_ONLY_EXPLICIT_TYPED_VIEW_COEXISTENCE2492_DERIVED"
         and donor_proof["functions"] == 2492,
         "the full existing donor constructor and its prior guarded2487 ancestry are executed")
    same(donor_candidate,DONOR2492)
    donor_inverse = json.loads(inputs[ROOT/(DONOR_NAMESPACE+"constructor-edits.json")])
    donor_original_path = donor_inverse["original_path"]
    donor_original = inputs[ROOT/donor_original_path]
    need(donor_original == donor_inverse["original_text"].encode("utf-8")
         and rewrite(donor_original,donor_inverse) == inputs[ROOT/(DONOR_NAMESPACE+"compose.py")],
         "whole original donor constructor forward/position/global inverse")
    for name,row in donor_inverse["preserved_complete_definitions"].items():
        raw = row["text"].encode("utf-8")
        same(raw,row)
        need(donor_original.count(raw) == inputs[ROOT/(DONOR_NAMESPACE+"compose.py")].count(raw) == 1,
             "every entire protected original donor helper: "+name)
    legacy = load("tools/current_runtime/legacy_autograd_session_v1/compose.py",
                  "coexist225_complete_original_function_parser",inputs)
    partitioner = load("tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
                       "coexist225_complete_original_partitioner",inputs)
    ledger = json.loads(own_sources[HERE/"source-edits.json"])
    candidate,current,typed,donor_helpers = apply_current(parent_source,donor_candidate,
        own_sources[HERE/"patches.hepta"],ledger,legacy,partitioner.build)
    support = partitioner.build.parse_source(
        inputs[ROOT/"tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"],unit=True)
    graph = source_graph(current,ROOTS,legacy,support)
    graph["complete_candidate_source"] = identity(candidate)
    closure = closure_admission(current,graph,legacy,own_sources[HERE/"descriptor-closure.json"])
    parent_partition = parent_check["complete_source_admission"]["complete_partition"]["current"]
    need(all(parent_partition[key] == value for key,value in ledger["complete_partition"]["original"].items()),
         "every field of the complete original53-unit parent partition is retained")
    current_partition = partition_source(candidate,partitioner,inputs,ledger["complete_partition"]["current"])
    for path,raw in inputs.items():
        need(path.read_bytes() == raw,"every complete parent/donor/current source input remains unchanged")
    proof = dict(schema="heptatorch.scoped-common2778-coexist225.source-admission.v1",
        status="PASS_COMPLETE_MAIN2778_UA225_SOURCE_INVERSES_ONLY",
        profile="scoped-common2778-coexist225-2817-v1",functions=2817,
        main_functions=2778,parent_functions=2809,donor_functions=2492,
        original_source=identity(main_source),immediate_parent=identity(parent_source),
        donor_source=identity(donor_source),donor_coexistence_source=identity(donor_candidate),
        source=identity(candidate),complete_parent_source_gate=parent_check,
        complete_donor_source_admission=donor_proof,
        complete_donor_constructor_inverse=dict(
            original=donor_inverse["original"],current=donor_inverse["current"],
            edits=len(donor_inverse["edits"]),complete_protected_helpers=7,
            ledger=identity(inputs[ROOT/(DONOR_NAMESPACE+"constructor-edits.json")]),
            whole_forward_position_and_global_inverse=True),
        complete_immediate_parent_inverse=identity(parent_source),
        changed_functions=list(CHANGED),added_functions=list(ADDED),
        complete_preserved_parent_bodies=ledger["unchanged_original_functions"],
        complete_typed_SSA=typed,complete_current_call_graph=graph,
        complete_descriptor_closure=closure,complete_donor_helper_mapping=donor_helpers,
        complete_partition=dict(original=parent_partition,current=current_partition),
        complete_current_dispatcher_alias=identity(current["coexist2778_previous_command"]),
        original_all_version_classifier=identity(current["ua_frame_family"]),
        activation=dict(words=[60028,1,1,225,0,0,0,0],mode=225,fresh_only=True),
        all_original_modes_and_versions_preserved=True,all_untargeted_current_main_kernels_preserved=True,
        original_owner_layout_unchanged=True,original_resource_limits_unchanged=True,
        matching_full_descriptor_validators_required=True,
        whole_admission_read_only_claimed=False,
        first_error_and_failed_transaction_discard_required=True,
        existing_main_release_protocol=[211,1,4],
        continuation221_version3_release_accepted=False,
        hosted_source_models_replayed_here=False,full_case12_native_qualified=False,
        unmodified_continuation3104_qualified=False,source_only=True,
        compiler_executed=False,native_executed=False,runtime_qualified=False,
        public_qualification="HOLD",old_numerical_qualification_transferred=False,
        inputs={str(path):identity(raw) for path,raw in inputs.items()})
    return candidate,proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main",type=Path,required=True)
    parser.add_argument("--donor",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    main_path,donor_path = args.main.resolve(strict=True),args.donor.resolve(strict=True)
    main_raw,donor_raw = main_path.read_bytes(),donor_path.read_bytes()
    candidate,proof = compose(main_raw,donor_raw)
    parent_inputs = {}
    parent_producer = load(PARENT_NAMESPACE+"compose.py",
                           "coexist225_complete_cli_parent_producer",parent_inputs)
    need(all(identity(raw) == proof["inputs"][str(path)] for path,raw in parent_inputs.items()),
         "the complete CLI parent producer equals its admitted source snapshot")
    parent_source,parent_source_proof = parent_producer.compose(main_raw,donor_raw)
    need(parent_source_proof == proof["complete_parent_source_gate"]["complete_source_admission"],
         "every field of the whole CLI parent reconstruction equals the admitted original proof")
    donor_ledger_path = ROOT/(DONOR_NAMESPACE+"source-edits.json")
    donor_ledger_raw = donor_ledger_path.read_bytes()
    same(donor_ledger_raw,SUPPORT[DONOR_NAMESPACE+"source-edits.json"])
    donor_ledger = json.loads(donor_ledger_raw)
    donor_candidate = rewrite(donor_raw,donor_ledger["source"])
    same(parent_source,PARENT)
    same(donor_candidate,DONOR2492)
    sources = {Path(__file__).resolve():Path(__file__).resolve().read_bytes()}
    sources.update({HERE/name:(HERE/name).read_bytes() for name in LOCAL_INPUTS})
    need(all(identity(raw) == proof["inputs"][str(path)] for path,raw in sources.items()),
         "all exact complete running producer files match the admitted snapshots")
    output = args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    (output/"producer").mkdir()
    retained = {"main2778.hepta":main_raw,"scoped2809.hepta":parent_source,
        "donor2487.hepta":donor_raw,"donor2492.hepta":donor_candidate,"aggregate.hepta":candidate}
    for name,raw in retained.items():
        (output/name).write_bytes(raw)
        need((output/name).read_bytes() == raw,"every entire fresh aggregate copy")
    for path,raw in sources.items():
        (output/"producer"/path.name).write_bytes(raw)
    need(main_path.read_bytes() == main_raw and donor_path.read_bytes() == donor_raw
         and donor_ledger_path.read_bytes() == donor_ledger_raw
         and all(path.read_bytes() == raw for path,raw in parent_inputs.items())
         and all(identity(Path(path).read_bytes()) == pin for path,pin in proof["inputs"].items())
         and all(path.read_bytes() == raw == (output/"producer"/path.name).read_bytes()
                 for path,raw in sources.items()),
         "all admitted original source inputs and fresh producer copies remain exact")
    proof.update(input_paths=dict(main=str(main_path),donor=str(donor_path)),
        complete_source_copies={name:identity(raw) for name,raw in retained.items()},
        complete_candidate_path="aggregate.hepta",
        producer={path.name:identity(raw) for path,raw in sources.items()})
    with (output/"source-admission.json").open("x",encoding="utf-8") as stream:
        stream.write(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:proof[key] for key in ("status","profile","functions",
        "original_source","immediate_parent","source","runtime_qualified",
        "unmodified_continuation3104_qualified","public_qualification")},sort_keys=True))


if __name__ == "__main__":
    main()
