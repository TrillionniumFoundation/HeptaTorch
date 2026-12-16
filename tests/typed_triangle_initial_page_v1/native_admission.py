"""Complete2440 source/cold admission and one shared original transport/Payload/replay module graph."""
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
BINDING = ROOT / "tests/nested_options_int32_public_ad_acquire_v1/binding.py"
BINDING_SHA = "fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1"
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
OWN_FILES = ("native_admission.py", "base_observer.py", "observer.py", "predicates.py", "program.py", "native.py", "replay.py", "negative.py", "resources.py", "qualify.py", "launch.py", "source.py", "native-source-edits.json", "workflow-edits.json", "README.md")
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


def producer_paths():
    return sorted({*reference.producer_paths(), BINDING,
                   *(ROOT / name for name in ORIGINAL_PINS),
                   *(HERE / name for name in OWN_FILES),
                   *(ROOT / name for name in BUDGET_SOURCE_PATHS),
                   *(ORIGINAL_NATIVE_DIR / name for name in ORIGINAL_FILES),
                   *(ORIGINAL_LAUNCH_DIR / name for name in ORIGINAL_LAUNCH_FILES)})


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


def source_abi(application, inputs, candidate, artifact):
    source = inputs.read(application / "composed/aggregate.hepta")
    need(sha(source) == candidate["source_sha256"] == artifact["source_sha256"],
         "every actual current HIA source byte belongs to the admitted image")
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", source, re.M))
    need(source.startswith(header) and len(matches) == 2440,
         "entire exact2440 current source declarations")
    end, bodies = len(header), {}
    for match in matches:
        need(match.start() == end and match[1].decode() not in bodies,
             "no unparsed or duplicate native function bytes")
        bodies[match[1].decode()] = match[0]
        end = match.end()
    need(end == len(source), "every byte of the current source belongs to its complete declaration census")
    parent = inputs.read(application / "typed2440/aggregate.hepta", candidate["sources"]["typed2440"])
    parent_matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", parent, re.M))
    parent_bodies = {match[1].decode(): match[0] for match in parent_matches}
    need(parent == header + b"".join(parent_bodies.values())
         and len(parent_matches) == len(parent_bodies) == 2440
         and list(parent_bodies) == list(bodies)
         and [name for name in bodies if bodies[name] != parent_bodies[name]] == ["f32_public_ad_v2_command"],
         "complete original typed2440 source order and2439 unchanged bodies, with only the explicit F32 acquisition successor")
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
    need(all(name in bodies for name in names), "complete current physical/protocol source dependency population")
    need(all(bodies[name] == parent_bodies[name] for name in names),
         "every complete typed mathematical, physical, release and protocol body equals its frozen parent")
    return dict(source=reference.byte_identity(source), functions=len(bodies),
        complete_original_typed_source=reference.byte_identity(parent),
        entire_original_typed_function_order=list(parent_bodies),
        all2439_other_complete_bodies_identical=True,
        sole_changed_F32_body="f32_public_ad_v2_command",
        entire_function_order=list(bodies),
        actual_leaf_wire_abi=leaf_wire_abi(inputs, bodies),
        complete_query_ownership_and_numerical_bodies={name:reference.byte_identity(bodies[name]) for name in names},
        all_full_source_and_cold_predicates_reexecuted=True,
        actual_native_image_qualification_required=True)


def bind(binary, candidate_path):
    binary, candidate_path = Path(binary).resolve(strict=True), Path(candidate_path).resolve(strict=True)
    need(candidate_path.name == "candidate.json", "complete application candidate locator")
    application = candidate_path.parent
    gate = current_binding()
    inputs = gate.Inputs()
    artifact, inverse, selected, cold = gate.admit_application(application, inputs)
    candidate = inputs.json(candidate_path)
    need(candidate["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.cold-build.v1"
         and candidate["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_NATIVE_BUILD_ONLY"
         and candidate["functions"] == artifact["functions"] == 2440
         and candidate["units"] == artifact["units"] == 44
         and candidate["source_sha256"] == artifact["source_sha256"] == cold["source_sha256"]
         and candidate["native_sha256"] == artifact["native_sha256"] == cold["native_sha256"]
         and binary == selected.resolve(strict=True)
         and binary == (application / "native/heptatorch").resolve(strict=True),
         "full candidate, artifact proof, both cold products and selected actual image are the same2440 application")
    image = reference.byte_identity(inputs.read(binary))
    need(image["sha256"] == artifact["native_sha256"], "entire selected native ELF")
    abi = source_abi(application, inputs, candidate, artifact)
    producers = source_inventory(inputs)
    inventory = inputs.recheck()
    result = dict(schema="heptatorch.typed-triangle60011-v2.complete2440-native-admission.v1",
        profile="nestedint32publicadacquire_2440", functions=2440, units=44,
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
    need(type(raw) is bytes and len(raw) == 61104
         and sha(raw) == "8201e7d5565f3f9ba92cee6d3e72727527593616ada155772dab732374460359"
         and sha(BINDING.read_bytes()) == BINDING_SHA,
         "complete original derived61104-byte acquisition binder and its frozen wrapper")
    filename = str(module._previous_path) + ":complete-public-acquire2440-admission"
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
