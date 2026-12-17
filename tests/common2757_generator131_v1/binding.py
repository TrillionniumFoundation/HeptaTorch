"""Complete common2757 and workspace32 admission for every original131 predicate."""
import hashlib
import json
from pathlib import Path
import stat
import types

HERE = Path(__file__).resolve().parent
SOURCE = "3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3"
IMAGE = "27e649da79c37abd600c65ba28c87b45bb1976527edb7db225eaa6cb96ba1a7a"
MANIFEST = "ca9c8e89cc109f36e1c1f2cdb0ac9675ec254c09687b38ef93fea037cfa802e9"
SHARED = "8321d1f69cd198c15be1023fc48716ddf7f664b66285913c172eea8dad68f12f"
SHARED_LOCK = "7f1301c1d0f2183e59011380d9ca190648bfbeb4c96da79a6eba132d10ee6660"
LEGACY = "a7a7ea3155ed5f28c66db48d8da54d1a308567cfdfbea7bc8b8a25f54e02a839"
OWNERS = "e0dae54c04ba3b3c2627957eaf9cd17bb6c9abb3f80458aa9420ace3cc724768"
CONTRACT = "8cce1ff90cec7e34a166f03a7363f89fc4f5e7c450ad28b84a626b66b1016b6a"
PAIR = "fd6abb7d7f268491914ee202147f4d4fbce9458e677b04abc8569d6547cf0845"
GENERATED = "tests/common2757_generator131_generated_v1"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def legacy(repository, inputs):
    path = Path(repository).resolve(strict=True) / "tests/common2019_generator131_v1/binding.py"
    raw = inputs.bind(path, LEGACY)
    result = types.ModuleType("generator2757_whole_original2019_binding")
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(inputs.bind(path, LEGACY) == raw, "whole original binding unchanged")
    return result


def context(repository, inputs):
    repository = Path(repository).resolve(strict=True)
    value = json.loads(inputs.bind(repository / GENERATED / "context.json"))
    need(set(value) == {"schema", "current_reader", "pair_reader", "pair_first", "pair_second",
                        "pair_producer", "pair_upstream", "pair_stack", "pair_support"}
         and value["schema"] == "heptatorch.common2757.generator131.paths.v1"
         and all(type(item) is str and item for item in value.values()),
         "all and only the explicit whole current build and workspace32 tool locations")
    need(Path(value["current_reader"]).resolve(strict=True) == repository / "tests/common_frontier2757_v1/binding.py",
         "the staged complete common2757 reader is the declared image admission")
    return value


def bind_current(repository, candidate, build, build_sha, inputs):
    repository, candidate, build = [Path(path).resolve(strict=True) for path in (repository, candidate, build)]
    old = legacy(repository, inputs)
    paths = context(repository, inputs)
    shared = old.load(paths["current_reader"], SHARED, "generator2757_complete_actual_build_reader", inputs)
    inputs.bind(Path(paths["current_reader"]).with_name("binding-lock.json"), SHARED_LOCK)
    for path in shared.source_paths():
        inputs.bind(path)
    actual = shared.bind(build / "build.json", build / "heptatorch")
    need(actual["functions"] == 2757 and actual["source_sha256"] == SOURCE
         and actual["native_sha256"] == IMAGE and len(actual["objects"]) == 52
         and actual["exact_full_artifact_reader"] and actual["exact_source_reconstructed"]
         and actual["all_four_complete_source_inverses"] and actual["independent_complete_parent_byte_inverse"]
         and actual["complete_outer_build"]["all_three_outer_processes_read_completely"]
         and actual["complete_outer_build"]["all_sixteen_outer_inputs_unchanged"]
         and actual["component_numerical_qualification_transferred"] is False,
         "all current2757 complete sources, native artifacts and real cold processes")
    report_raw = inputs.bind(build / "build.json", build_sha)
    report = json.loads(report_raw)
    need(report["native_sha256"] == IMAGE and report["source_sha256"] == SOURCE
         and report["units_planned"] == 52 and report["functions"] == 2757,
         "same exact complete current2757 native receipt")
    owner_reader = old.load(HERE / "owners.py", OWNERS, "generator2757_original_owner_reader", inputs)
    current_raw = inputs.bind(build / "runtime.hepta", SOURCE)
    builder, owner_inverse = owner_reader.parser(repository, candidate, build, current_raw, inputs)
    manifest_raw = inputs.bind(build / "manifest.json", MANIFEST)
    manifest = json.loads(manifest_raw, object_pairs_hook=builder.unique_object)
    source_root = build.parent / "partition"
    need(inputs.bind(source_root / "manifest.json", MANIFEST) == manifest_raw,
         "entire current partition manifest equals the actual native copied manifest")
    runtime, units, summary = builder.check_sources(manifest, source_root, inputs.bind)
    need(runtime == current_raw and summary["source_sha256"] == SOURCE and summary["functions"] == 2757
         and summary["complete_core_bodies_matched"] == 2757 and summary["units_planned"] == 52,
         "all2757 entire source bodies and all52 complete partitions")
    parent, helper = old.source_helpers(repository, inputs)
    relation = old.load(HERE / "source_contract.py", CONTRACT, "generator2757_complete_textual_inverse", inputs)
    restored, whole_inverse = relation.restore_canonical(repository, runtime, inputs.bind)
    old_runtime, old_units, _, _ = parent.current_source(repository, inputs)
    need(restored == old_runtime, "whole2757 textual inverse equals exact canonical800 source")
    old712, inverse712 = parent.parent_source_files(repository, inputs)
    for name, raw in old712.items():
        need(inputs.bind(candidate / name, sha(raw)) == raw, "every complete original712 source fixture")
    witness = json.loads(inputs.bind(repository / "tests/current_runtime_generator_binding.json"))
    roots = witness["generator_functions"]
    need(len(roots) == len(set(roots)) == 11, "all original eleven Generator roots")
    current, current_edges = old.generator_closure(units, roots)
    previous, previous_edges = old.generator_closure(old_units, roots)
    need(current == previous and current_edges == previous_edges and len(current) == 29
         and sum(map(len, current_edges.values())) == 55,
         "every original Generator body and actual module-local/import-resolved call remains exact")
    old_support = {entry["name"]: raw for entry, raw, _ in old_units if entry["name"] in ("rng03", "owners")}
    support = {entry["name"]: raw for entry, raw, _ in units if entry["name"] in ("rng03", "owners")}
    need(set(support) == set(old_support) == {"rng03", "owners"}
         and support["rng03"] == old_support["rng03"] and sha(support["owners"]) == owner_reader.CURRENT
         and owner_inverse["complete_inverse_bytes_equal"] and owner_inverse["unchanged_complete_functions"] == 9,
         "whole unchanged RNG and the original complete Owner opcode142 inverse")
    _, old_core = helper.functions(old_runtime, 800)
    _, new_core = helper.functions(runtime, 2757)
    changed = sorted(name for name in old_core if old_core[name] != new_core[name])
    need(len(changed) == 90 and changed == sorted(whole_inverse["modified_functions"]),
         "the entire explicit source delta and original parser agree")
    # Bind every physical current build member into the unchanged original
    # Inputs reader as well as the strict producer-specific complete reader.
    inventory = {}
    for path in sorted(build.parent.rglob("*")):
        before = path.lstat()
        need(not path.is_symlink(), "no substituted current build member")
        if stat.S_ISDIR(before.st_mode):
            continue
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "ordinary single-link entire current build member")
        raw = inputs.bind(path)
        inventory[str(path.relative_to(build.parent))] = dict(bytes=len(raw), sha256=sha(raw),
            mode=stat.S_IMODE(before.st_mode))
    for path, pin in actual["complete_outer_build"]["inputs"].items():
        raw = inputs.bind(Path(path), pin["sha256"])
        need(len(raw) == pin["bytes"], "every full actual outer cold input")
    for path, pin in report["inputs"].items():
        raw = inputs.bind(Path(path), pin["sha256"])
        need(len(raw) == pin["bytes"], "every full actual native cold input")
    need(inputs.bind(build / "runtime.hepta", SOURCE) == runtime,
         "same actual complete source throughout admission")
    proof = dict(schema="heptatorch.common2757.generator131.source-and-native-admission.v1",
        actual_current2757_binding=actual, complete2757_to800_textual_source_inverse=whole_inverse,
        original800_to712_source_only_inverse=inverse712, generator_roots=roots,
        unchanged_generator_dependency_bodies={name: sha(current[name]) for name in sorted(current)},
        unchanged_generator_module_resolved_call_edges=current_edges,
        whole_rng_and_owning_dispatcher_modules={name: dict(bytes=len(raw), sha256=sha(raw)) for name, raw in support.items()},
        current_owner_support_inverse_and_original_scalar_predicate_proof=owner_inverse,
        current_modified_original_functions=changed, original_tensor_dispatch_opcodes=[38, 39],
        required_tensor_observed_domain="original complete84Q plus original finite Tensor/Sum domain",
        complete_current_build_inventory=inventory,
        every_original94_and_dispatch37_assertion_still_required=True,
        historical_ELF_or_objects_substituted=False, historical_runtime_PASS_transferred=False,
        universal_Tensor_semantic_equivalence_claimed=False, runtime_qualified=False)
    return runtime, units, summary, manifest_raw, report, proof


def bind_tools(args, inputs):
    old = legacy(args.repository, inputs)
    namespace = dict(old.bind_tools.__globals__, context=context, PAIR=PAIR)
    original = types.FunctionType(old.bind_tools.__code__, namespace,
        "generator2757_whole_original_tool_binding", old.bind_tools.__defaults__, old.bind_tools.__closure__)
    pair, raw = original(args, inputs)
    need(pair["schema"] == "heptatorch.generator131.abi-linkers-input32-image16-workspace32.pair.v1"
         and pair["original_inputs"] == 422 and pair["additional_inputs"] == 3
         and pair["total_input_files"] == len(pair["inputs"]) == 425
         and pair["input_bytes"] == pair["tool_workspace_bytes"] == 33554432
         and pair["application_image_limit"] == 16777216
         and pair["pair_source_derivation"]["complete_original_source_inverse"] is True
         and pair["pair_source_derivation"]["changed_functions"] == ["bind_pair"]
         and pair["pair_source_derivation"]["all_original_complete_process_and_stream_predicates_retained"] is True,
         "all425 whole tool inputs and the complete strict original workspace32 pair inverse")
    need(len(pair["reader_sources"]) == 3, "complete original reader, wrapper and counted edits")
    for path, pin in pair["reader_sources"].items():
        value = inputs.bind(Path(path), pin["sha256"])
        need(len(value) == pin["bytes"], "complete strict pair-reader derivation input")
    return pair, raw
