"""Admit the complete2487/2492 production pair for all original typed3104 sessions with explicit225 activation."""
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
ORIGINAL_BINDING = ROOT / "tests/nested_options_int32_public_ad_acquire_v1/binding.py"
ORIGINAL_BINDING_SHA = "fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1"
BINDING = ROOT / "tests/typed_view_coexistence_v1/admission.py"
BINDING_SHA = "d00832ff49a28ab5ccb0cd2f1fea6aadcaa6f613a00d14c404f13d555c255973"
PAIRED_COMMON = ROOT / "tests/public_leaf_canonical_handle_v1/common.py"
PAIRED_COMMON_SHA = "88a50503bdc7c8e224d932347b695557f57d982c33a0c9d02e83205903ba7777"
ORIGINAL_PAGE_DIR = HERE.parent / "typed_triangle_initial_page_v1"
ORIGINAL_PAGE_ADMISSION_SHA = "a34380d820e4dfe72783bc89aafc9db4d9a820a58d1b3a14e03245dd37d5e56d"
ORIGINAL_CANONICAL_DIR = HERE.parent / "typed_triangle_canonical_leaf2440_v1"
ORIGINAL_CANONICAL_ADMISSION_SHA = "c4aa615b77dcdb12194ed2ff47b306cf4f607798cb1e416672404a03b117bf72"
ORIGINAL_ACQUIRE_SOURCE = dict(bytes=7567571, sha256="c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e")
BASE_PARENT_SOURCE = dict(bytes=7567779, sha256="56eb22d233e4d5da359a7fc218612d0d2d5c78284f4026f5c62b6185897c497e")
BASE_CANDIDATE_SOURCE = dict(bytes=7567782, sha256="4218262ea9225cb826701e5bf736248c499c3d7bdab8d1811aa1de465ef6ffb8")
PARENT_SOURCE = {"bytes":7744000,"sha256":"b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304"}
CANDIDATE_SOURCE = {"bytes":7757912,"sha256":"af6ddda6f3773eb80327f56ac06f56ff83d754f3b84e3f3c63bfc887a30762fd"}
COMPLETE_BASE_SOURCE = {"bytes":7743169,"sha256":"2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552"}
ORIGINAL_CANONICAL2483_SOURCE = {"bytes":7734059,"sha256":"43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"}
ORIGINAL_TYPED_DIR = ROOT / "tests/typed_triangle_scoped_positive64_v1"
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
    "tools/current_runtime/rankn_combined_v1/after/rankn_half_arithmetic_previous_command.hepta": "759adf79cdeb8428631e0c4e5e6da9d78ddc1a972846e361c031f3ef1931be5b"
}
ORIGINAL_FILES = ("native_admission.py", "observer.py", "predicates.py", "program.py",
             "native.py", "replay.py", "native_check.py", "native-source-edits.json",
             "negative.py", "resources.py", "qualify.py", "launch.py")
ORIGINAL_NATIVE_DIR = HERE.parent / "typed_triangle60011_native_v1"
ORIGINAL_LAUNCH_DIR = HERE.parent / "typed_triangle_launch_v2"
ORIGINAL_LAUNCH_FILES = ("source.py", "launch.py", "qualify.py", "source-edits.json", "workflow-edits.json", "README.md")
ORIGINAL_PAGE_FILES = ("native_admission.py", "base_observer.py", "observer.py", "predicates.py", "program.py", "native.py", "replay.py", "negative.py", "resources.py", "qualify.py", "launch.py", "source.py", "native-source-edits.json", "workflow-edits.json", "README.md")
OWN_FILES = (*ORIGINAL_PAGE_FILES, "receiving-edits.json", "scope-receiving-edits.json")
DOMAIN_FILES = (
    "domain_cases.py",
    "domain_model.py",
    "domain_observer.py",
    "domain_program.py",
    "domain_reference.py",
    "domain_reference_rows.py",
    "domain_collect.py",
    "domain_custody.py",
    "domain-source-edits.json",
)
RECEIVING_FILES = (*OWN_FILES, "complete-receiving-edits.json", *DOMAIN_FILES)
CORE_NATIVE = ROOT / "tests/scoped_complete2487_v1/native_admission.py"
CORE_NATIVE_SHA = "712b8342e013df4f7d21521bf40e28583131c586ba5e37d9308ba86ca3de65e8"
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
GROUP_FILES = ("native_admission.py","plan.py","binding.py","native.py","replay.py","negative.py",
               "resources.py","transport.py","custody.py","launch.py","groups.py","qualify.py",
               "source.py","source-edits.json","README.md")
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


def original_canonical_admission():
    if "original_canonical_admission" not in _cache:
        _cache["original_canonical_admission"] = load(
            ORIGINAL_CANONICAL_DIR / "native_admission.py",
            "scope64_whole_original_canonical3104_admission", ORIGINAL_CANONICAL_ADMISSION_SHA)
    return _cache["original_canonical_admission"]


def original_scoped_admission():
    if "original_scoped_admission" not in _cache:
        _cache["original_scoped_admission"] = load(
            ORIGINAL_TYPED_DIR / "native_admission.py",
            "complete2487_whole_original_scoped3104_admission",
            "79be4ac9a791f9faa50cd3baa31498c5eb7c1ce4504e72a25b5230645cdf0d2a")
    return _cache["original_scoped_admission"]


def original_current_admission():
    if "original_current_admission" not in _cache:
        _cache["original_current_admission"] = load(
            ROOT / "tests/typed_triangle_scoped_complete2487_v1/native_admission.py",
            "session_groups_complete_original_current2487_admission",
            "5ff4a7062489896962745766422b211e1d664fe4e2ebe5710c9276dc1cee9b5a")
    return _cache["original_current_admission"]


def producer_paths():
    old = original_current_admission()
    paired = current_binding()
    standalone = ROOT / "tests/typed_view_coexistence_v1"
    return sorted({*old.producer_paths(), Path(old.__file__).resolve(), BINDING, PAIRED_COMMON,
                   Path(paired.BUILDER.__file__).resolve(strict=True),
                   *(ROOT / name for name in paired.BUILDER.PINS),
                   *(standalone / name for name in ("admission.py","common.py","cases.py","native.py",
                       "replay.py","isolation_replay.py","launch.py","qualify.py","check.py",
                       "runtime-edits.json","README.md")),
                   *(ROOT / "tools/current_runtime/typed_view_coexistence_v1" / name for name in
                       ("short32.hepta","short63.hepta","short_portable.py","companion.py")),
                   ROOT / ".github/workflows/hia-typed-view-coexistence2492.yml",
                   ROOT / "reports/explicit_legacy_coexist2492_v1/runtime-workflow-edits.json",
                   *(ROOT / "tests/typed_backward_branching_v1" / name for name in ("run.py","scenarios.py")),
                   ROOT / "tests/unified_autograd_isolation_v1/run.py",
                   *(ROOT / "tests/typed_view_vjp_common_v1/original" / name for name in
                       ("wire/protocol.py","wire/owner_client.py","observer.py","arena.py")),
                   *(HERE / name for name in GROUP_FILES),
                   ROOT / ".github/workflows/hia-typed-triangle-session-groups2492.yml",
                   ROOT / "reports/typed_triangle_session_groups_v1/workflow-edits.json"})


def source_inventory(inputs):
    old = original_current_admission()
    result = dict(old.source_inventory(inputs))
    paired = current_binding()
    for path in producer_paths():
        relative = path.relative_to(ROOT).as_posix()
        expected = (dict(sha256=BINDING_SHA) if path == BINDING else
                    dict(sha256=PAIRED_COMMON_SHA) if path == PAIRED_COMMON else
                    paired.BUILDER.PINS.get(relative))
        if path == Path(paired.BUILDER.__file__).resolve(strict=True):
            expected = dict(sha256=paired.BUILD_SHA)
        result[relative] = reference.byte_identity(inputs.read(path,expected))
    need(set(result) == {path.relative_to(ROOT).as_posix() for path in producer_paths()},
         "entire previous2487 and new2492 receiving source populations retained without omission")
    return dict(sorted(result.items()))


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


def source_abi(application, inputs, candidate, artifact):
    source = inputs.read(application / "composed/aggregate.hepta", CANDIDATE_SOURCE)
    parent = inputs.read(application / "composed/parent.hepta", PARENT_SOURCE)
    gate = current_binding()
    original, regenerated, proof = gate.COMPOSER.compose(parent,"2492")
    need(original == parent and regenerated == source
         and sha(source) == candidate["source"]["sha256"] == artifact["source_sha256"]
         and proof["source"] == CANDIDATE_SOURCE and proof["original_source"] == PARENT_SOURCE
         and proof["activation_record"] == [60028,1,1,225,0,0,0,0],
         "whole fixed2492 source and complete explicit225 constructor reexecuted")
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    pattern = rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n"
    def parse(raw, count):
        need(raw.startswith(header), "entire original aggregate header")
        end, bodies = len(header), {}
        for match in re.finditer(pattern, raw, re.M):
            name = match[1].decode("ascii")
            need(match.start() == end and name not in bodies, "complete ordered unique declaration bytes")
            bodies[name] = match[0]
            end = match.end()
        need(end == len(raw) and len(bodies) == count
             and header + b"".join(bodies.values()) == raw,
             "every complete source declaration with no omitted byte")
        return bodies
    bodies, parent_bodies = parse(source,2492), parse(parent,2487)
    changed = [name for name in parent_bodies if bodies[name] != parent_bodies[name]]
    added = [name for name in bodies if name not in parent_bodies]
    need(list(bodies)[:2487] == list(parent_bodies)
         and set(changed) == {"entry","command","state_header"} and len(changed) == 3 and len(added) == 5
         and all(name.startswith("coexist60028_") for name in added)
         and len(proof["complete_typed_SSA"]) == 8,
         "exact three explicit gateways plus five helpers; every other2484 whole original body retained")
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
        "tt60011_forward_command", "tt60011_drop_tensor",
        "cross217220_canonical","cross217220_view_meta","cross217220_attach217",
        "cross217220_create220","cross217220_gradient_canonical",
        "u1524_rankn_leaf_enable","tad218_chain_leaf","legacy2483_frame_family",
        "legacy2483_previous_entry","legacy2483_previous_command","legacy2483_previous_state_header")
    need(all(name in bodies and bodies[name] == parent_bodies[name] for name in names),
         "all complete original mathematics, typed entry, per-descriptor, positive64, leaf, release and legacy isolation bodies unchanged")
    return dict(source=reference.byte_identity(source), functions=len(bodies),
        complete_original_source=reference.byte_identity(parent),
        complete_constructor_proof=proof,
        entire_original_function_order=list(parent_bodies),entire_function_order=list(bodies),
        all2484_other_complete_bodies_identical=True,
        explicit_changed_native_bodies=changed,explicit_added_native_bodies=added,
        actual_leaf_wire_abi=leaf_wire_abi(inputs,bodies),
        activation_record=[60028,1,1,225,0,0,0,0],
        activation_is_separate_actual_frame=True,
        complete_query_ownership_and_numerical_bodies={name:reference.byte_identity(bodies[name]) for name in names},
        production_ELF_only=True,companion_ELF_substituted=False,
        all_selected_source_and_four_cold_predicates_reexecuted=True,
        actual_native_image_qualification_required=True)


def bind(binary, candidate_path):
    binary, candidate_path = Path(binary).resolve(strict=True), Path(candidate_path).resolve(strict=True)
    need(candidate_path.name == "candidate.json", "complete production2492 candidate locator")
    application = candidate_path.parent
    parent_build = application.parent / "parent"
    need(application.name == "candidate" and parent_build != application,
         "separate actual complete2487 parent and explicit2492 candidate production cold roots")
    gate = current_binding()
    paired = gate.admit(parent_build, application)
    inputs = reference.Inputs()
    for path, fact in paired["complete_input_bindings"].items():
        inputs.read(Path(path), {key:fact[key] for key in ("bytes", "sha256")})
    for side, directory in (("parent", parent_build), ("candidate", application)):
        for relative, fact in paired["complete_cold_inventories"][side].items():
            inputs.read(directory / relative, {key:fact[key] for key in ("bytes", "sha256")})
    selected = paired["sides"]["candidate"]
    original = paired["sides"]["parent"]
    candidate = inputs.json(candidate_path)
    artifact = inputs.json(application / "cold-a/build.json")
    need(paired["schema"] == "heptatorch.typed-view-coexistence.paired-build-admission.v1"
         and paired["status"] == "PASS_COMPLETE_EXPLICIT2492_PAIRED_SOURCE_FOUR_COLD_IMAGES_AND_ORIGINAL_BUILD_READERS"
         and paired["complete_objects_read"] == 176 and paired["native_compile_link_processes"] == 180
         and paired["unchanged_source_and_object_units"] == 2
         and paired["changed_source_and_object_units"] ==
             ["typed_view_coexistence2492_" + str(index).zfill(2) for index in range(42)]
         and paired["complete_original_canonical_parent_derivation"]["canonical_source"] == BASE_PARENT_SOURCE
         and paired["complete_original_canonical_parent_derivation"]["original_source"] == ORIGINAL_ACQUIRE_SOURCE
         and paired["complete_legacy2487_base_derivation"]["base_source"] == COMPLETE_BASE_SOURCE
         and paired["complete_legacy2487_base_derivation"]["original_canonical_source"] == ORIGINAL_CANONICAL2483_SOURCE
         and paired["complete_legacy2487_base_derivation"]["native_executed"] is False
         and paired["complete_legacy2487_base_derivation"]["old_runtime_qualification_transferred"] is False
         and paired["native_executed_by_reader"] is paired["Torch_executed_by_reader"] is False
         and paired["old_runtime_qualification_transferred"] is paired["runtime_qualified"] is False
         and selected["root"] == str(application) and original["root"] == str(parent_build)
         and selected["source"] == CANDIDATE_SOURCE and original["source"] == PARENT_SOURCE
         and candidate["schema"] == "heptatorch.typed-view-coexistence.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE_EXPLICIT2492_SIDE_TWO_COLD_BUILDS_ONLY"
         and candidate["profile"] == "typed-view-coexistence2492-v1"
         and candidate["selected_parent_profile"] == "2492" and candidate["side"] == "candidate"
         and candidate["source"] == candidate["candidate_source"] == CANDIDATE_SOURCE
         and candidate["original_source"] == PARENT_SOURCE
         and candidate["functions"] == artifact["functions"] == 2492
         and candidate["complete_object_count"] == artifact["units_planned"] == 44
         and candidate["source"]["sha256"] == artifact["source_sha256"]
         and candidate["native"] == selected["native"]
         and artifact["native_sha256"] == selected["native"]["sha256"]
         and binary == (application / "cold-a/heptatorch").resolve(strict=True),
         "one complete production2492 image with its original2487 parent, all four fresh cold products and every original build predicate")
    image = reference.byte_identity(inputs.read(binary))
    need(image == selected["native"], "entire selected actual production2492 native ELF")
    abi = source_abi(application, inputs, candidate, artifact)
    producers = source_inventory(inputs)
    inventory = inputs.recheck()
    result = dict(schema="heptatorch.typed-view-coexistence2492.complete-native-admission.v1",
        profile="typed-view-coexistence2492-v1", functions=2492, units=44,
        source_sha256=CANDIDATE_SOURCE["sha256"], native_sha256=image["sha256"], binary=image,
        artifact=artifact, complete_candidate=candidate, complete_paired_build_admission=paired,
        actual_source_abi=abi, candidate_identity=reference.byte_identity(inputs.read(candidate_path)),
        complete_producers=producers, complete_inputs=inventory,
        all_inputs_unchanged=True, old_native_qualification_transferred=False)
    need(inputs.recheck() == inventory, "every complete source, build and numerical input unchanged")
    return json.loads(canonical(result))


def binding_census(predicates):
    module = current_binding()
    original_path = ORIGINAL_CANONICAL_DIR / "native_admission.py"
    original = original_canonical_admission()
    legacy = original.binding_census(predicates)
    actual = predicates.assert_actual_module(module)
    common = predicates.assert_actual_module(module.common)
    builder = predicates.assert_actual_module(module.BUILDER)
    composer = predicates.assert_actual_module(module.COMPOSER)
    need(sha(BINDING.read_bytes()) == BINDING_SHA
         and sha(PAIRED_COMMON.read_bytes()) == PAIRED_COMMON_SHA
         and sha(original_path.read_bytes()) == ORIGINAL_CANONICAL_ADMISSION_SHA,
         "all complete current and original binder sources remain at their fixed identities")
    return dict(schema="heptatorch.typed3104.scoped-positive64.complete-binding-code-census.v1",
        whole_original_canonical_binder=legacy,
        actual_paired_admission=actual, actual_paired_common=common,
        actual_cold_builder=builder, actual_complete_source_constructor=composer,
        code_identity_schema="heptatorch.complete-code-type-value-identity.v1",
        complete_original_and_current_CodeType_fields_preserved=True)
