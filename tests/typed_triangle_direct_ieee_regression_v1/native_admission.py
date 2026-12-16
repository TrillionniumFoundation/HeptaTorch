"""Complete2462 mapped IEEE and CFG admission, frozen3104 regression and fresh direct104 successors."""
import ast
import hashlib
import inspect
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE_DIR = HERE.parent / "typed_triangle60011_v2"
BUDGET_SOURCE_PATHS = (
    "tests/typed_triangle_reference_budget_v1/admission.py",
    "tests/typed_triangle_reference_budget_v1/collect.py",
    "tests/typed_triangle_reference_budget_v1/verify.py",
    "tests/typed_triangle_reference_budget_v1/check.py",
    "tests/typed_triangle_reference_budget_v1/source-edits.json",
    "tests/typed_triangle_reference_budget_v1/workflow-edits.json",
    "tests/typed_triangle_reference_budget_v1/README.md",
    ".github/workflows/hia-typed-triangle-reference-budget.yml",
    "tests/typed_triangle60011_v2/cases.py",
    "tests/typed_triangle60011_v2/model.py",
    "tests/typed_triangle60011_v2/reference.py",
    "tests/typed_triangle60011_v2/reference_rows.py",
    "tests/typed_triangle60011_v2/reference_admission.py",
    "tests/typed_triangle60011_v2/collect.py",
    "tests/typed_triangle60011_v2/reference_custody.py",
    "tests/typed_triangle60011_v2/reference_check.py",
    "tests/typed_triangle60011_v2/reference-edits.json",
    "tests/typed_triangle60011_v2/original/cases3040.py",
    "tests/typed_triangle60011_v2/README.md",
    ".github/workflows/hia-typed-triangle-reference.yml",
    "reports/typed_triangle60011_v2/reference-source-review.json",
)
RECEIVING_SOURCE_PATHS = (
    "tests/typed_triangle60011_native_v1/native_admission.py",
    "tests/typed_triangle60011_native_v1/observer.py",
    "tests/typed_triangle60011_native_v1/predicates.py",
    "tests/typed_triangle60011_native_v1/program.py",
    "tests/typed_triangle60011_native_v1/native.py",
    "tests/typed_triangle60011_native_v1/replay.py",
    "tests/typed_triangle60011_native_v1/resources.py",
    "tests/typed_triangle60011_native_v1/negative.py",
    "tests/typed_triangle60011_native_v1/launch.py",
    "tests/typed_triangle60011_native_v1/qualify.py",
    "tests/typed_triangle60011_native_v1/native_check.py",
    "tests/typed_triangle60011_native_v1/native-source-edits.json",
    "tests/typed_triangle60011_native_v1/NATIVE.md",
    "tests/typed_triangle60011_native_v1/native-workflow-edits.json",
    ".github/workflows/hia-typed-triangle-native.yml",
    "tests/typed_triangle_direct_layout_v1/cases.py",
    "tests/typed_triangle_direct_layout_v1/model.py",
    "tests/typed_triangle_direct_layout_v1/reference.py",
    "tests/typed_triangle_direct_layout_v1/reference_rows.py",
    "tests/typed_triangle_direct_layout_v1/reference_admission.py",
    "tests/typed_triangle_direct_layout_v1/collect.py",
    "tests/typed_triangle_direct_layout_v1/reference_custody.py",
    "tests/typed_triangle_direct_layout_v1/reference_check.py",
    "tests/typed_triangle_direct_layout_v1/reference-edits.json",
    "tests/typed_triangle_direct_layout_v1/README.md",
    "tests/typed_triangle_direct_layout_v1/reference-workflow-edits.json",
    ".github/workflows/hia-typed-triangle-direct-layout-reference.yml",
    "tests/typed_triangle60011_layout_probe_v1/observe.py",
    "tests/typed_triangle60011_layout_probe_v1/source-edits.json",
    "tests/typed_triangle60011_layout_probe_v1/workflow-source-inverse.json",
    "tests/typed_triangle60011_layout_probe_v1/README.md",
    ".github/workflows/hia-typed-triangle-direct-layout-probe.yml",
    "tests/typed_triangle_direct_ieee_native_v1/program.py",
    "tests/typed_triangle_direct_ieee_native_v1/observer.py",
    "tests/typed_triangle_direct_ieee_native_v1/native.py",
    "tests/typed_triangle_direct_ieee_native_v1/replay.py",
    "tests/typed_triangle_direct_ieee_native_v1/native_check.py",
    "tests/typed_triangle_direct_ieee_native_v1/qualify.py",
    "tests/typed_triangle_direct_ieee_native_v1/launch.py",
    "tests/typed_triangle_direct_ieee_native_v1/native-source-edits.json",
    "tests/typed_triangle_direct_ieee_native_v1/NATIVE.md",
    "tests/typed_triangle_direct_ieee_native_v1/native-workflow-edits.json",
    ".github/workflows/hia-typed-triangle-direct-ieee-native.yml",
    "tests/typed_triangle_direct_ieee_regression_v1/NATIVE.md"
)
BINDING = ROOT / "tests/nested_options_int32_public_ad_direct_ieee_v1/binding.py"
BINDING_SHA = "aa191cb0592d28e0c817dbab2c6115cccdd9f655ffa837b581780fcadaf932f5"
ORIGINAL_PINS = {
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_expand_v1/reference.py": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd",
    "tests/f32_public_ad_lifecycle_v3/derive.py": "8e99445be68533856138a2f0aeb6a8f1ac0a019fd7a9421b96d159f6d0d55deb",
    "tests/rankn_triangle_autograd_v1/native.py": "ccc223ba9fd7e745f82d832f40b8ebec8d17c76bee0355b2a3f3a959e0dd10f9",
    "tests/rankn_triangle_autograd_v1/replay.py": "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945",
    "tests/rankn_triangle_autograd_v1/observer.py": "c554f048723f5d2c2416693443348fced9c52270e81f2d42b8f09f304f6b0728",
    "tests/rankn_triangle_autograd_v1/cases.py": "07946baf32345e4b7cc0099eda118a406dae92863d98390cee44da5330d16e80",
    "tests/rankn_triangle_autograd_v1/reference.py": "3e2aa8abc51709c0d330e14f7df2b8b2c94f037425f047d020e3bb6aa1260179",
    "tests/rankn_triangle_autograd_v1/reference_rows.py": "ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df",
    "tests/rankn_triangle_v1/cases.py": "90ff2154d1ba195afad894e42bcf2d5885c5b4cfca15712cedbd5b0e00acf9b1",
    "tests/rankn_expand_v1/run.py": "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab",
    "tests/rankn_expand_v1/fixed_cases.py": "fe5ef6e001fa683905daa89af648309a2c7261383c323093bbb07d0aee027a2f",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/rankn_triangle_autograd_v1/resources.py": "fe39b511fb42cf07c427ac0b5035fdce633a8316d3cb9207fc61fe3ee54beb03",
    "tests/rankn_triangle_resources_v1/verify.py": "214ee39ba539772789a6ea4326b408d9bb6f8a4fcdcc7a1041ef1a369a7652b6",
    "tools/current_runtime/rankn_triangle_autograd_v1/recheck.py": "5982f34e84bb534e6be36ac3b05f4a7e4b1d644a8257f0752425c17de0372751",
    "tools/current_runtime/rankn_unified_v1/profile.json": "11209e68d2f213c466aab0cb493f3ee0b82888b853bb6c4bca0d82440eee6a2f",
    "tools/current_runtime/rankn_combined_v1/after/rankn_half_arithmetic_previous_command.hepta": "759adf79cdeb8428631e0c4e5e6da9d78ddc1a972846e361c031f3ef1931be5b",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/kernels.hepta": "b34c4a6ba5fe8ccfbe38506bac2783f24ab71fcbcc25e3652e0975c145868f95",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/changes.hepta": "36169e793b51de035f2589c15d5a144b0333d9f15070ec42e313eae0838e6e57",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/source-edits.json": "afd5a463b75798e362d9bdec69e62b2dc9bdf02c807e1a80433194a82df01c7e",
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/patch.py": "c62b49c5c0166c87e908fc9eb01de5279251f3f38ccc9867307a7c4c4d6b5fe5",
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/kernels.hepta": "4e3a675ee76def44940a63a93b6d6a392a0d9e04d731487c4839240ee78a680e",
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/changes.hepta": "7bb16e8dfa322eb4ec5f48ae182a63d784b3b5db89f0cb6544157771a5b5e9f0",
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/source-edits.json": "1fd73488a8680f7f8b070f9251ef5cbb70433ae9dc10ef435788ca1e1917a174",
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/README.md": "a4d82520a361df36af955969ef973028e96b4b00652c7d703ee0fdbba62b0de4",
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/changes.hepta": "11bec758c241f16c995ba522f79d9c038410b56b891fdb7a3ed198d55234b71b",
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/source-edits.json": "550b7508a6091dca8e479421a4c90a9679b0244e8f2225504f8e3db7b159bb92",
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/patch.py": "6748297a0e540bd8cd8d00141213d4ae674a0e1d8412fe800be5628fc65a3a21",
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/README.md": "4ffa427e66dd9bcbd83ffc14dbc56a827e199f4b1997fd8b55c59019a6437bbe",
    "tests/typed_triangle_direct_ieee_reference_v1/reference_admission.py": "8bd399690b370c59751d751846a984563b932e99947fca7cb277cbf97c8099b7",
    "tests/typed_triangle_direct_ieee_reference_v1/reference_rows.py": "fcfd5d2d08f0c59e8af691a7b318e7889d96dc88dca44c18a079e62b8f091f53",
    "tests/typed_triangle_direct_ieee_reference_v1/collect.py": "eee59bb550e350231ebc51e8c755d7e78af96f17f11e551a4f80992c9a8d6134",
    "tests/typed_triangle_direct_ieee_reference_v1/reference_custody.py": "62fd4deb1174196e1d09b294156e89051c5d3eeb71e4e1180d271b2c41f966fa",
    "tests/typed_triangle_direct_ieee_reference_v1/source-edits.json": "aaedbc7e00ed39fd398923ffec62fce04a3e8a37ef40c389c0341152df4b4347",
    "tests/typed_triangle_direct_ieee_reference_v1/reference_check.py": "7ff106361fb575bd6e1625f8526cc6c28ab105279d2de36da6fa5cfe995b437d",
    "tests/typed_triangle_direct_ieee_reference_v1/README.md": "b48f9eb71bb59241ee5fda14efc4ae8df072609a3d7ff8479cbf795e73880e0c",
    "tests/typed_triangle_direct_ieee_reference_v1/workflow-edits.json": "1742ac719186406de0895153e071d2661292dce3a71aa1b477648dace3ef8534",
    ".github/workflows/hia-typed-triangle-direct-ieee-reference.yml": "8d64e0de455381f0e96770ffc255f7d83ce7f02d042937947b86caaab1c5db61",
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/compose.py": "6a2c5546e3e4ab5620a393eccc6e4faf6257c18838846a537916355808353097",
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/derive.py": "bd2a8f5426e422814582c54d765631dcd962395597f0a96912d92b1e840b5760",
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/build.py": "367d42bd6969697807f3328d991a9f39ec165ffaffe2c1bfccde1e608685e919",
    "tests/nested_options_int32_public_ad_direct_ieee_v1/binding.py": "aa191cb0592d28e0c817dbab2c6115cccdd9f655ffa837b581780fcadaf932f5",
    "tests/nested_options_int32_public_ad_direct_ieee_v1/preflight.py": "2961a387991b59d3cf91710dfc6b1fd3655cb0f57a05911adb7a349cfc1a4722",
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/workflow-edits.json": "ca05254a6cd4971de09a53dd06a297765c4740ba7743e325ff9f96d444d8e783",
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/README.md": "a61e34bcd5074709766a74b1d6b5b4b4f3b8a4b6744b927bd5f455bb9c94d8c9",
    ".github/workflows/hia-nested-options-int32-public-ad-direct-ieee.yml": "198e692ab4eefc5ce2f43207f2e0b9ef9ad6b70c5ce0322dff148701b93452cf",
    "tests/typed_triangle_direct_layout_ieee_v1/model.py": "d95c106559ba2bcfd192de9e7a9698515e97e59224934f24b40e06b1d6154657",
    "tests/typed_triangle_direct_layout_ieee_v1/check.py": "5514986bcde49201b60c0043ce9dc4a67db98de26120e7401374967ca16b4bd5",
    "tests/typed_triangle_direct_layout_ieee_v1/source-edits.json": "437d5f542cfdaba3e41876859bda7aa61b6019a8b509130f029467ea0f18e890"
}
OWN_FILES = ("native_admission.py", "observer.py", "predicates.py", "program.py",
             "native.py", "replay.py", "native_check.py", "native-source-edits.json",
             "negative.py", "resources.py", "qualify.py", "launch.py")
_reference_path = REFERENCE_DIR / "reference_admission.py"
_reference_raw = _reference_path.read_bytes()
if hashlib.sha256(_reference_raw).hexdigest() != "b5fa0c40d973926c880dc520c8f8f5c67d875a81031e96393f4957114eaef8de":
    raise ValueError("complete frozen typed3104 actual-reference admission")
_spec = importlib.util.spec_from_file_location("typed2440_complete_reference_custody", _reference_path)
reference = importlib.util.module_from_spec(_spec)
exec(compile(_reference_raw, str(_reference_path), "exec", dont_inherit=True, optimize=0), reference.__dict__)
if _reference_path.read_bytes() != _reference_raw:
    raise ValueError("whole reference admission changed during import")
need, load, sha = reference.need, reference.load, reference.sha
canonical = reference.canonical
_cache = {}


def framework():
    if "original_replay" not in _cache:
        for relative, expected in ORIGINAL_PINS.items():
            need(sha((ROOT / relative).read_bytes()) == expected,
                 "complete original transport, numerical and physical predicate source: " + relative)
        path = ROOT / "tests/rankn_triangle_autograd_v1/replay.py"
        _cache["original_replay"] = load(path, "typed2440_single_original_replay_module",
            ORIGINAL_PINS[path.relative_to(ROOT).as_posix()])
        value = _cache["original_replay"]
        need(value.s is value.native.s and value.s.wire.Payload is value.native.s.wire.Payload,
             "live and replay consume the same unchanged actual wire Payload class")
    return _cache["original_replay"]


def current_binding():
    if "binding" not in _cache:
        _cache["binding"] = load(BINDING, "typed2440_complete_source_and_cold_pair", BINDING_SHA)
    return _cache["binding"]


def current_reference_admission():
    if "current_reference" not in _cache:
        path = ROOT / "tests/typed_triangle_direct_ieee_reference_v1/reference_admission.py"
        _cache["current_reference"] = load(path, "direct2462_complete_fresh104_source_admission",
            ORIGINAL_PINS[path.relative_to(ROOT).as_posix()])
    return _cache["current_reference"]


def producer_paths():
    return sorted({*reference.producer_paths(), *current_reference_admission().producer_paths(), BINDING,
                   *(ROOT / name for name in ORIGINAL_PINS),
                   *(HERE / name for name in OWN_FILES),
                   *(ROOT / name for name in BUDGET_SOURCE_PATHS),
                   *(ROOT / name for name in RECEIVING_SOURCE_PATHS)})


def source_inventory(inputs):
    result = {}
    for path in producer_paths():
        relative = path.relative_to(ROOT).as_posix()
        expected = BINDING_SHA if path == BINDING else ORIGINAL_PINS.get(relative)
        raw = inputs.read(path, None if expected is None else dict(sha256=expected))
        result[relative] = reference.byte_identity(raw)
    return result


def leaf_wire_abi(inputs, bodies=None):
    profile_path = "tools/current_runtime/rankn_unified_v1/profile.json"
    dispatch_path = "tools/current_runtime/rankn_combined_v1/after/rankn_half_arithmetic_previous_command.hepta"
    profile_raw = inputs.read(ROOT / profile_path, dict(sha256=ORIGINAL_PINS[profile_path]))
    dispatch = inputs.read(ROOT / dispatch_path, dict(sha256=ORIGINAL_PINS[dispatch_path]))
    profile = json.loads(profile_raw)
    route = [item for item in profile["operations"] if item["handler"] == "u1524_rankn_leaf_command"]
    need(route == [dict(parent_opcode=164, opcode=202, handler="u1524_rankn_leaf_command",
                       operation="strict leaf and detached alias management")],
         "entire frozen unified profile maps the original164 leaf family to actual wire202")
    check = (b'block check12(r12:readbuf,o12:mutbuf,s12:mutbuf,rec12:u64,at12:u64,floor12:u64,opcode12:u64)\n'
             b'  target12:u64 = const() {"value":202}\n'
             b'  selected12:bool = compare.eq(opcode12,target12)\n'
             b'  branch selected12 invoke12(r12,o12,s12,rec12,at12,floor12) previous(r12,o12,s12,rec12,at12,floor12)\n')
    invoke = (b'block invoke12(ir12:readbuf,io12:mutbuf,is12:mutbuf,irec12:u64,iat12:u64,ifloor12:u64)\n'
              b'  result12:u64 = call(ir12,io12,is12,irec12,iat12,ifloor12) {"function":"u1524_rankn_leaf_command"}\n'
              b'  ret(result12)\n')
    need(dispatch.count(check) == dispatch.count(invoke) == 1,
         "complete real dispatch branch and callee agree with the full profile")
    current = None
    if bodies is not None:
        name = "rankn_half_arithmetic_previous_command"
        handler, emitter = "u1524_rankn_leaf_command", "u1524_rankn_leaf_emit_response"
        need(bodies[name] == dispatch and handler in bodies and emitter in bodies
             and ('{"function":"' + emitter + '"}').encode() in bodies[handler]
             and bodies[emitter].count(b'const() {"value":202}') == 1
             and b'const() {"value":164}' not in bodies[emitter],
             "entire actual current dispatch and original leaf response ABI use202 without a host wire adapter")
        current = {key:reference.byte_identity(bodies[key]) for key in (name, handler, emitter)}
    return dict(opcode=202, original_parent_opcode=164, version=1,
                actions=dict(enable=1, query=2, read=3, release=4, alias=5),
                complete_profile=reference.byte_identity(profile_raw),
                complete_dispatch=reference.byte_identity(dispatch),
                complete_current_functions=current, host_opcode_translation_used=False)


def source_abi_original2461(application, inputs, candidate, artifact):
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"

    def parse(raw, count, prefix=header):
        matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", raw, re.M))
        need(raw.startswith(prefix) and len(matches) == count, "every entire expected native declaration")
        end, result = len(prefix), {}
        for match in matches:
            name = match[1].decode()
            need(match.start() == end and name not in result, "no duplicate declaration or omitted source byte")
            result[name], end = match[0], match.end()
        need(end == len(raw), "entire native source parsed without a trailing byte")
        return result

    source = inputs.read(application / "direct2461/aggregate.hepta", candidate["sources"]["direct2461"])
    need(reference.byte_identity(source) == dict(bytes=7613085,
         sha256="78e70d3f0b61012d60907f804f0eb89edf9e35b926eebc6f83dd085bf947399f"),
         "complete frozen2461 intermediate source bound through the current full constructor")
    bodies = parse(source, 2461)
    parent = inputs.read(application / "acquire2440/aggregate.hepta", candidate["sources"]["acquire2440"])
    parent_bodies = parse(parent, 2440)
    need(sha(parent) == "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e",
         "complete actual frozen acquire2440 predecessor")
    typed = inputs.read(application / "typed2440/aggregate.hepta", candidate["sources"]["typed2440"])
    typed_bodies = parse(typed, 2440)
    need(list(typed_bodies) == list(parent_bodies)
         and [name for name in parent_bodies if parent_bodies[name] != typed_bodies[name]] ==
             ["f32_public_ad_v2_command"],
         "entire frozen typed2440 and explicit F32-acquire predecessor relation preserved")
    directory = ROOT / "tools/current_runtime/typed_triangle60011_direct_layout_v1"
    sources = {}
    for name in ("kernels.hepta", "changes.hepta", "source-edits.json"):
        path = directory / name
        sources[name] = inputs.read(path, dict(sha256=ORIGINAL_PINS[path.relative_to(ROOT).as_posix()]))
    ledger = json.loads(sources["source-edits.json"])
    added = parse(sources["kernels.hepta"], 21, b"")
    changed = parse(sources["changes.hepta"], 9, b"")
    need(list(added) == ledger["added_functions"] and list(changed) == ledger["changed_functions"]
         and list(bodies) == [*parent_bodies, *added]
         and set(name for name in parent_bodies if bodies[name] != parent_bodies[name]) == set(changed),
         "exact21 additions,9 replacements,2431 unchanged bodies and complete original order")
    need(all(bodies[name] == body for name, body in {**added, **changed}.items()),
         "each actual added or replaced HIA body is the entire fixed direct-layout producer")
    proofs = {}
    for row in ledger["complete_function_inverses"]:
        name, value = row["name"], parent_bodies[row["name"]].decode()
        need(reference.byte_identity(value.encode()) == row["before"]
             and reference.byte_identity(bodies[name]) == row["after"],
             "complete actual predecessor and changed function identities")
        for edit in row["edits"]:
            need(value.count(edit["before"]) == edit["count"], "exact full body forward edit count")
            value = value.replace(edit["before"], edit["after"])
        need(value.encode() == bodies[name], "whole current changed body reproduced")
        for edit in reversed(row["edits"]):
            need(value.count(edit["after"]) == edit["count"], "exact full body inverse edit count")
            value = value.replace(edit["after"], edit["before"])
        need(value.encode() == parent_bodies[name], "entire actual predecessor body recovered")
        proofs[name] = dict(before=row["before"], after=row["after"], whole_inverse=True)
    need(set(proofs) == set(changed) and
         header + b"".join(parent_bodies[name] if name in changed else bodies[name] for name in parent_bodies) == parent,
         "entire actual2440 parent source recovered from2461 without qualification transfer")
    names = (
        "record", "record_body", "history_original_record", "mixed_original_record",
        "to_view_root_retain", "to_view_base_release", "node_retain", "graph_release_edge",
        "rankn_make_descriptor", "rankn_create_from_wire", "rankn_adview_common_write_query",
        "tb220_grad_valid", "tb220_get_grad", "tb220_clear_grad", "tb220_drop_gradient",
        "tb221_graph_node_release_ordered", "tb221_metadata",
        "cross217220_source_leaf", "cross217220_leaf_contract",
        "gradient_binding", "gradient_unbind", "gradient_reference_retain", "gradient_reference_release",
        "tt60011_identity", "tt60011_tensor", "tt60011_local", "tt60011_direct_leaf",
        "tt60011_vjp", "tt60011_backward", "tt60011_command217", "tt60011_command221",
        "tt60011_forward_command", "tt60011_drop_tensor")
    need(all(name in bodies and parent_bodies[name] == typed_bodies[name] for name in names),
         "every original typed mathematical, physical, release and protocol dependency is intact in the full actual parent")
    preserved = ledger["preserved_complete_functions"]
    need(len(preserved) == 89 and len(set(preserved)) == 89
         and all(bodies[name] == parent_bodies[name] for name in preserved),
         "every complete original Owner, allocator, gradient-reference, IEEE, public-view and optimizer policy stays fixed")
    return dict(source=reference.byte_identity(source), functions=len(bodies),
        complete_original_acquire_source=reference.byte_identity(parent),
        complete_original_typed_source=reference.byte_identity(typed),
        entire_original_acquire_function_order=list(parent_bodies), entire_original_typed_function_order=list(typed_bodies),
        preserved_acquire_parent_has_only_the_original_F32_acquisition_change=True,
        parent_unchanged_functions=2431, added_functions=list(added), changed_functions=list(changed),
        all_complete_changed_function_inverses=proofs, entire_function_order=list(bodies),
        actual_leaf_wire_abi=leaf_wire_abi(inputs, bodies),
        complete_query_ownership_and_numerical_bodies={name:reference.byte_identity(bodies[name]) for name in names},
        complete_preserved_policies={name:reference.byte_identity(bodies[name]) for name in preserved},
        all_full_source_and_cold_predicates_reexecuted=True, old_nonC_refusals_require_explicit_current_migration=True,
        actual_native_image_qualification_required=True)

def source_abi(application, inputs, candidate, artifact):
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"

    def parse(raw, count, prefix=header):
        matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", raw, re.M))
        need(raw.startswith(prefix) and len(matches) == count, "every entire expected native declaration")
        end, result = len(prefix), {}
        for match in matches:
            name = match[1].decode()
            need(match.start() == end and name not in result, "no duplicate declaration or omitted source byte")
            result[name], end = match[0], match.end()
        need(end == len(raw), "entire native source parsed without a trailing byte")
        return result
    original = source_abi_original2461(application, inputs, candidate, artifact)
    parent = inputs.read(application / "direct2461/aggregate.hepta", candidate["sources"]["direct2461"])
    parent_admission = inputs.json(application / "direct2461/source-admission.json")
    source = inputs.read(application / "composed/aggregate.hepta", candidate["sources"]["composed"])
    source_admission = inputs.json(application / "composed/source-admission.json")
    need(sha(source) == candidate["source_sha256"] == artifact["source_sha256"]
         and reference.byte_identity(parent) == original["source"]
         and source_admission["schema"] == "heptatorch.nested-options-int32-public-ad-direct-ieee.source.v1"
         and source_admission["status"] == "PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_INVERSES"
         and source_admission["functions"] == 2462
         and source_admission["source"] == reference.byte_identity(source)
         and source_admission["parent"] == reference.byte_identity(parent)
         and source_admission["complete_original_direct2461_source_admission"] == parent_admission,
         "entire frozen2461 intermediate and actual final2462 source, admission and selected ELF agree")
    current_path = ROOT / "tools/current_runtime/typed_triangle60011_direct_ieee_v1/patch.py"
    cfg_path = ROOT / "tools/current_runtime/typed_triangle60011_direct_cfg_v1/patch.py"
    math = load(current_path, "direct2462_entire_mapped_operand_patch",
                ORIGINAL_PINS[current_path.relative_to(ROOT).as_posix()])
    structural = load(cfg_path, "direct2462_entire_independent_CFG_patch",
                      ORIGINAL_PINS[cfg_path.relative_to(ROOT).as_posix()])
    mapped, math_proof = math.apply(parent, reference.byte_identity(parent))
    repeated, structural_proof = structural.apply(mapped, reference.byte_identity(mapped), 2462)
    need(repeated == source
         and source_admission["complete_mapped2462_source_before_CFG"] == reference.byte_identity(mapped)
         and source_admission["complete_mapped_operand_source_admission"] == json.loads(canonical(math_proof))
         and source_admission["complete_structural_CFG_source_admission"] == json.loads(canonical(structural_proof))
         and source_admission["complete_parent_inverse_identity"] == reference.byte_identity(parent)
         and source_admission["complete_intermediate_mapped_inverse_identity"] == reference.byte_identity(mapped),
         "complete actual mathematical and structural layers reexecute with every proof field and whole-source inverse")
    for proof in (math_proof, structural_proof):
        for path, expected in proof["complete_inputs"].items():
            inputs.read(Path(path), expected)
    before, after, middle = parse(parent, 2461), parse(source, 2462), parse(mapped, 2462)
    math_names = ("tdl60011_prepare_direct", "tt60011_backward")
    cfg_names = ("tdl60011_contains", "tdl60011_descriptor_valid")
    added = ("tdl60011_layout_accumulation_pass",)
    changed = set(math_names + cfg_names)
    need(list(after) == [*before, *added] == list(middle)
         and {name for name in before if before[name] != after[name]} == changed
         and {name for name in before if before[name] != middle[name]} == set(math_names)
         and {name for name in middle if middle[name] != after[name]} == set(cfg_names)
         and all(after[name] == before[name] for name in before if name not in changed),
         "every complete final function in original order: four changed, one added,2457 unchanged")
    need(math_proof["complete_parent_inverse"] is True
         and math_proof["complete_parent_inverse_identity"] == reference.byte_identity(parent)
         and structural_proof["complete_parent_inverse"] is True
         and structural_proof["complete_parent_inverse_identity"] == reference.byte_identity(mapped)
         and structural_proof["every_current_block_reachable"] is True
         and source_admission["complete_current_CFG"] == json.loads(canonical(structural_proof["current_full_source_CFG"]))
         and math_proof["complete_Owner_support"] == structural_proof["complete_Owner_support"],
         "entire old and intermediate bytes remain recoverable, every final block is reachable and all Owner support is unchanged")
    preserved = original["complete_preserved_policies"]
    need(len(preserved) == 89
         and all(after[name] == before[name] and reference.byte_identity(after[name]) == fact
                 for name, fact in preserved.items()),
         "all89 whole original Owner, allocator, shared IEEE, gradient-reference, public-view and optimizer policies remain unchanged")
    return dict(source=reference.byte_identity(source), functions=2462,
        complete_original2461_source_abi=original,
        complete_original2461_source_admission=parent_admission,
        complete_final_source_admission=source_admission,
        complete_mapped_operand_source_admission=json.loads(canonical(math_proof)),
        complete_structural_CFG_source_admission=json.loads(canonical(structural_proof)),
        complete_mapped_intermediate=reference.byte_identity(mapped),
        changed_functions=sorted(changed), added_functions=list(added), parent_unchanged_functions=2457,
        entire_function_order=list(after), actual_leaf_wire_abi=leaf_wire_abi(inputs, after),
        complete_current_query_ownership_and_numerical_bodies={
            name:reference.byte_identity(after[name]) for name in original["complete_query_ownership_and_numerical_bodies"]},
        complete_changed_and_added_bodies={name:reference.byte_identity(after[name]) for name in [*math_names,*cfg_names,*added]},
        complete_preserved_policies={name:reference.byte_identity(after[name]) for name in preserved},
        all_full_source_and_cold_predicates_reexecuted=True,
        actual_native_image_qualification_required=True,
        frozen2461_failed_compile_and_original104_failed_model_preserved=True,
        exact_current_104_operand_geometry_reference_required=True,
        old_native_qualification_transferred=False)


def bind(binary, candidate_path):
    binary, candidate_path = Path(binary).resolve(strict=True), Path(candidate_path).resolve(strict=True)
    need(candidate_path.name == "candidate.json", "complete application candidate locator")
    application = candidate_path.parent
    gate = current_binding()
    inputs = gate.Inputs()
    artifact, inverse, selected, cold = gate.admit_application(application, inputs)
    candidate = inputs.json(candidate_path)
    need(candidate["schema"] == "heptatorch.nested-options-int32-public-ad-direct-ieee.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE2462_DIRECT_IEEE_NATIVE_BUILD_ONLY"
         and candidate["functions"] == artifact["functions"] == 2462
         and candidate["units"] == artifact["units"]
         and type(candidate["units"]) is int and candidate["units"] > 0
         and candidate["source_sha256"] == artifact["source_sha256"] == cold["source_sha256"]
         and candidate["native_sha256"] == artifact["native_sha256"] == cold["native_sha256"]
         and binary == selected.resolve(strict=True)
         and binary == (application / "native/heptatorch").resolve(strict=True),
         "full candidate, artifact proof, both cold products and selected actual image are the same2462 application")
    image = reference.byte_identity(inputs.read(binary))
    need(image["sha256"] == artifact["native_sha256"], "entire selected native ELF")
    abi = source_abi(application, inputs, candidate, artifact)
    producers = source_inventory(inputs)
    inventory = inputs.recheck()
    result = dict(schema="heptatorch.typed-triangle-direct-ieee.complete2462-native-admission.v1",
        profile="nestedint32publicaddirectieee_2462", functions=2462, units=candidate["units"],
        source_sha256=candidate["source_sha256"], native_sha256=image["sha256"], binary=image,
        artifact=artifact, complete_candidate=candidate, complete_artifact_inverse=inverse,
        complete_cold_pair=cold, actual_source_abi=abi, candidate_identity=reference.byte_identity(inputs.read(candidate_path)),
        complete_producers=producers, complete_inputs=inventory,
        all_inputs_unchanged=True, old_native_qualification_transferred=False)
    need(inputs.recheck() == inventory, "entire complete source, build and numerical input census unchanged")
    # Preserve the entire value through the report JSON ABI, including every inherited tuple/list field.
    return json.loads(canonical(result))


def binding_census(predicates):
    module = current_binding()
    raw = module._derived
    need(type(raw) is bytes and len(raw) == 85530
         and sha(raw) == "9e9fc45f822c1526a592a27e14fe43437c11b6c24871d92708e61077fa57527f"
         and sha(BINDING.read_bytes()) == BINDING_SHA,
         "complete current derived85530-byte direct-IEEE binder and its frozen original ancestors")
    filename = str(module._previous_path) + ":complete-direct-ieee2462-admission"
    tree = ast.parse(raw)
    code = compile(raw, filename, "exec", dont_inherit=True, optimize=0)
    expected = {value.co_name: value for value in code.co_consts
                if type(value) is predicates.types.CodeType}
    checked = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            actual = getattr(module, node.name)
            need(inspect.isfunction(actual)
                 and predicates.code_value(actual.__code__) == predicates.code_value(expected[node.name]),
                 "all19 fields of the actual complete derived binding function: " + node.name)
            checked[node.name] = predicates.code_identity(actual.__code__)
        elif isinstance(node, ast.ClassDef):
            actual = getattr(module, node.name)
            need(inspect.isclass(actual), "actual complete derived binding class")
            methods = {value.co_name: value for value in expected[node.name].co_consts
                       if type(value) is predicates.types.CodeType}
            declared = {value.name for value in node.body
                        if isinstance(value, (ast.FunctionDef, ast.AsyncFunctionDef))}
            present = {key for key,value in vars(actual).items()
                       if inspect.isfunction(value) or isinstance(value, (classmethod, staticmethod))}
            need(present == declared, "all complete derived binding methods, with no extra or missing callable")
            for name in sorted(declared):
                method = vars(actual)[name]
                if isinstance(method, (classmethod, staticmethod)):
                    method = method.__func__
                need(predicates.code_value(method.__code__) == predicates.code_value(methods[name]),
                     "all19 fields of actual complete derived binding method: " + node.name + "." + name)
                checked[node.name + "." + name] = predicates.code_identity(method.__code__)
    need(checked and module._derived == raw and sha(BINDING.read_bytes()) == BINDING_SHA,
         "complete actual derived binder and source unchanged through every callable")
    return dict(path=BINDING.relative_to(ROOT).as_posix(), source_sha256=BINDING_SHA,
                complete_derived=reference.byte_identity(raw), exact_compile_filename=filename,
                code_identity_schema="heptatorch.complete-code-type-value-identity.v1", callables=checked)
