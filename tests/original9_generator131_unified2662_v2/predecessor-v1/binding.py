"""Complete2662 image admission with every original Generator predicate."""
import hashlib
import json
from pathlib import Path
import types

SOURCE = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
IMAGE = "631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de"
MANIFEST = "353216f1672e722d5fca9dcbd86d244425c48afbb120a8a1554fb003a7435aff"
READER = "259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13"
PAIR = "1b55850adfafb9b6e3745316593e5782ca757a664438a01a53169522bdfec99f"
LEGACY = "a7a7ea3155ed5f28c66db48d8da54d1a308567cfdfbea7bc8b8a25f54e02a839"
OWNERS = "e787c3a12dedcf608309e3bd0459376ec9585932be0630ad6518a703fd8c3fe9"
PACKAGE = "tests/original9_generator131_unified2662_v1"

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def legacy(repository, inputs):
    path = Path(repository).resolve(strict=True) / "tests/common2019_generator131_v1/binding.py"
    raw = inputs.bind(path, LEGACY)
    result = types.ModuleType("generator2662_whole_original2019_binding")
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(inputs.bind(path, LEGACY) == raw, "whole original binding unchanged")
    return result

def context(repository, inputs):
    value = json.loads(inputs.bind(Path(repository).resolve(strict=True) / PACKAGE / "context.json"))
    need(set(value) == {"schema", "current_reader", "current_profile", "qualifier_package",
         "pair_reader", "pair_first", "pair_second", "pair_producer", "pair_upstream",
         "pair_stack", "pair_support"}
         and value["schema"] == "heptatorch.write-views2662.generator131.paths.v1"
         and all(isinstance(value[key], str) and value[key] for key in value),
         "exact explicit2662 image, qualifier and whole ABI pair paths")
    return value

def bind_current(repository, candidate, build, build_sha, inputs):
    repository, candidate, build = [Path(p).resolve(strict=True) for p in (repository, candidate, build)]
    old = legacy(repository, inputs)
    paths = context(repository, inputs)
    image = old.load(paths["current_reader"], READER, "generator2662_frozen_complete_image", inputs)
    body, image_inverse = image.derive()
    # The original application's admission module keeps its original name.
    admitted_module = image.base.module(body, image.BASE_PATH,
        "generator2662_complete_image_profile", dict(EXACT_IMAGE=image))
    profile = admitted_module.Profile(paths["current_profile"])
    need(profile.repository == repository and profile.build_directory == build,
         "same explicit whole source repository and native build")
    bridge=old.load(repository/PACKAGE/"admission_bridge.py","adfab44715587204b3388acb005502bf94d9572e06e2238db45313f6f32ff1db","generator2662_real_original_parent_bridge",inputs)
    report = bridge.admit(image, profile, build, inputs.bind, build_sha, paths)
    report_raw = inputs.bind(build / "build.json", build_sha)
    need(json.loads(report_raw) == report, "same complete actual2662 build receipt")
    complete_pin = profile.config["complete_build_recheck"]
    complete_raw = inputs.bind(Path(complete_pin["path"]), complete_pin["sha256"])
    need(len(complete_raw) == complete_pin["bytes"], "whole paired readback receipt")
    complete = json.loads(complete_raw)
    contract = image.validate(complete, profile.config["paired_build_report"]["path"], inputs.bind)
    need(contract["counts"] == dict(native_products=320, native_processes=104, coordinator_processes=4)
         and contract["parent_mode"] == "explicit_unified2662_complete20_intel_l9", "entire actual paired2662 build")
    owner_reader = old.load(repository / PACKAGE / "owners.py", OWNERS,
        "generator2662_original_owner_proof", inputs)
    current_raw = inputs.bind(build / "runtime.hepta", SOURCE)
    builder, owner_inverse = owner_reader.parser(repository, candidate, build, current_raw, inputs)
    manifest_raw = inputs.bind(build / "manifest.json", MANIFEST)
    manifest = json.loads(manifest_raw, object_pairs_hook=builder.unique_object)
    source_root = build.parent / "source"
    need(inputs.bind(source_root / "manifest.json", MANIFEST) == manifest_raw,
         "original full partition manifest equals the actual cold copied manifest")
    runtime, units, summary = builder.check_sources(manifest, source_root, inputs.bind)
    need(summary["source_sha256"] == SOURCE and summary["functions"] == 2662
         and summary["complete_core_bodies_matched"] == 2662 and summary["units_planned"] == 51,
         "all2662 actual source bodies and all51 complete partitions")
    parent, helper = old.source_helpers(repository, inputs)
    restored, whole_inverse = profile.restore_800(runtime, inputs.bind)
    old_runtime, old_units, _, _ = parent.current_source(repository, inputs)
    need(restored == old_runtime, "whole2662 inverse equals exact canonical800 source")
    old712, inverse712 = parent.parent_source_files(repository, inputs)
    for name, raw in old712.items():
        need(inputs.bind(candidate / name, sha(raw)) == raw, "every whole original712 source fixture")
    witness = json.loads(inputs.bind(repository / "tests/current_runtime_generator_binding.json"))
    roots = witness["generator_functions"]
    need(len(roots) == len(set(roots)) == 11, "all original eleven Generator roots")
    current, current_edges = old.generator_closure(units, roots)
    previous, previous_edges = old.generator_closure(old_units, roots)
    need(current == previous and current_edges == previous_edges,
         "all original Generator/RNG bodies and resolved local/import edges unchanged")
    old_support = {entry["name"]: raw for entry, raw, _ in old_units if entry["name"] in ("rng03", "owners")}
    support = {entry["name"]: raw for entry, raw, _ in units if entry["name"] in ("rng03", "owners")}
    need(set(support) == set(old_support) == {"rng03", "owners"}
         and support["rng03"] == old_support["rng03"] and sha(support["owners"]) == owner_reader.CURRENT
         and owner_inverse["complete_inverse_bytes_equal"] and owner_inverse["unchanged_complete_functions"] == 9,
         "whole unchanged RNG and original Owner opcode142 inverse")
    _, old_core = helper.functions(old_runtime, 800)
    _, new_core = helper.functions(runtime, 2662)
    changed = sorted(name for name in old_core if old_core[name] != new_core[name])
    actual = dict(functions=2662, units=51, source_sha256=SOURCE, native_sha256=IMAGE,
        build_report=dict(bytes=len(report_raw), sha256=sha(report_raw)),
        complete_build_custody_rechecked=True, all_external_build_inputs_rechecked=True,
        complete_parent_and_original_source_inverses_rechecked=True,
        complete_child_source_inverses_rechecked=True, runtime_qualified=False,
        parent_mode=contract["parent_mode"], full_pair_contract=contract,
        complete_input_files=len(complete["inputs"]), complete_report_files=contract["complete_reports"])
    proof = dict(schema="heptatorch.write-views2662.generator131.source-and-native-admission.v1",
        actual_current2662_binding=actual, complete2662_to800_source_inverse=whole_inverse,
        original800_to712_source_only_inverse=inverse712, generator_roots=roots,
        unchanged_generator_dependency_bodies={name: sha(current[name]) for name in sorted(current)},
        unchanged_generator_module_resolved_call_edges=current_edges,
        whole_rng_and_owning_dispatcher_modules={name: dict(bytes=len(raw), sha256=sha(raw)) for name, raw in support.items()},
        current_owner_support_inverse_and_original_scalar_predicate_proof=owner_inverse,
        current_modified_original_functions=changed, original_tensor_dispatch_opcodes=[38, 39],
        required_tensor_observed_domain="original complete84Q plus low-rank Sum source domain",
        every_original94_and_dispatch37_assertion_still_required=True,
        historical_ELF_or_objects_substituted=False, historical_runtime_PASS_transferred=False,
        complete_image_profile_source_inverse=image_inverse, historical_parent_cold_builds_reexecuted=False)
    for path, pin in complete["inputs"].items():
        raw = inputs.bind(Path(path), pin["sha256"])
        need(len(raw) == pin["bytes"], "every complete paired input")
    for path, pin in report["inputs"].items():
        raw = inputs.bind(Path(path), pin["sha256"])
        need(len(raw) == pin["bytes"], "every whole actual cold external input")
    profile.bind_producers(inputs.bind)
    need(inputs.bind(build / "runtime.hepta", SOURCE) == runtime, "same actual source throughout")
    return runtime, units, summary, manifest_raw, report, proof

def bind_tools(args, inputs):
    old = legacy(args.repository, inputs)
    # The whole original function executes with only these explicit dependencies.
    namespace = dict(old.bind_tools.__globals__, context=context, PAIR=PAIR)
    original = types.FunctionType(old.bind_tools.__code__, namespace,
        "generator2662_whole_original_tool_binding", old.bind_tools.__defaults__, old.bind_tools.__closure__)
    pair, raw = original(args, inputs)
    need(pair["schema"] == "heptatorch.generator131.abi-linkers-input32-image16.pair.v1"
         and pair["original_inputs"] == 422 and pair["additional_inputs"] == 1
         and pair["total_input_files"] == len(pair["inputs"]) == 423
         and pair["input_bytes"] == 33554432 and pair["application_image_limit"] == 16777216
         and pair["pair_source_derivation"]["complete_original_source_inverse"] is True
         and pair["pair_source_derivation"]["changed_functions"] == ["bind_pair"],
         "all423 tool inputs and the whole image16 reader inverse")
    need(len(pair["reader_sources"]) == 3, "whole original reader, wrapper and edit source")
    for path, pin in pair["reader_sources"].items():
        value = inputs.bind(Path(path), pin["sha256"])
        need(len(value) == pin["bytes"], "complete pair-reader derivation source")
    return pair, raw
