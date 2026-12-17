"""Complete2350 image admission with every original Generator predicate."""
import hashlib
import json
from pathlib import Path
import types

SOURCE = "2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a"
IMAGE = "f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e"
MANIFEST = "77ce49803878379177366c18c9b4d104f735520e820bdb31863afb912b8f529c"
READER = "6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d"
PAIR = "1b55850adfafb9b6e3745316593e5782ca757a664438a01a53169522bdfec99f"
LEGACY = "a7a7ea3155ed5f28c66db48d8da54d1a308567cfdfbea7bc8b8a25f54e02a839"
OWNERS = "88f69967a59faacf87e97d5b1430b3e698c3b14af7345e41c267d6c64d7744f4"
PACKAGE = "tests/triangle_write_views_original_generator131_v1"

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def legacy(repository, inputs):
    path = Path(repository).resolve(strict=True) / "tests/common2019_generator131_v1/binding.py"
    raw = inputs.bind(path, LEGACY)
    result = types.ModuleType("generator2350_whole_original2019_binding")
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(inputs.bind(path, LEGACY) == raw, "whole original binding unchanged")
    return result

def context(repository, inputs):
    value = json.loads(inputs.bind(Path(repository).resolve(strict=True) / PACKAGE / "context.json"))
    need(set(value) == {"schema", "current_reader", "current_profile", "qualifier_package",
         "pair_reader", "pair_first", "pair_second", "pair_producer", "pair_upstream",
         "pair_stack", "pair_support"}
         and value["schema"] == "heptatorch.write-views2350.generator131.paths.v1"
         and all(isinstance(value[key], str) and value[key] for key in value),
         "exact explicit2350 image, qualifier and whole ABI pair paths")
    return value

def bind_current(repository, candidate, build, build_sha, inputs):
    repository, candidate, build = [Path(p).resolve(strict=True) for p in (repository, candidate, build)]
    old = legacy(repository, inputs)
    paths = context(repository, inputs)
    image = old.load(paths["current_reader"], READER, "generator2350_frozen_complete_image", inputs)
    body, image_inverse = image.derive()
    # The original application's admission module keeps its original name.
    admitted_module = image.base.module(body, image.BASE_PATH,
        "generator2350_complete_image_profile", dict(EXACT_IMAGE=image))
    profile = admitted_module.Profile(paths["current_profile"])
    need(profile.repository == repository and profile.build_directory == build,
         "same explicit whole source repository and native build")
    report = profile.admit_build(build, inputs.bind, build_sha)
    report_raw = inputs.bind(build / "build.json", build_sha)
    need(json.loads(report_raw) == report, "same complete actual2350 build receipt")
    complete_pin = profile.config["complete_build_recheck"]
    complete_raw = inputs.bind(Path(complete_pin["path"]), complete_pin["sha256"])
    need(len(complete_raw) == complete_pin["bytes"], "whole paired readback receipt")
    complete = json.loads(complete_raw)
    contract = image.validate(complete, profile.config["paired_build_report"]["path"], inputs.bind)
    need(contract["counts"] == dict(native_products=266, native_processes=86, coordinator_processes=4)
         and contract["parent_mode"] == "provided_exact_2330", "entire actual paired2350 build")
    owner_reader = old.load(repository / PACKAGE / "owners.py", OWNERS,
        "generator2350_original_owner_proof", inputs)
    current_raw = inputs.bind(build / "runtime.hepta", SOURCE)
    builder, owner_inverse = owner_reader.parser(repository, candidate, build, current_raw, inputs)
    manifest_raw = inputs.bind(build / "manifest.json", MANIFEST)
    manifest = json.loads(manifest_raw, object_pairs_hook=builder.unique_object)
    source_root = build.parent / "source"
    need(inputs.bind(source_root / "manifest.json", MANIFEST) == manifest_raw,
         "original full partition manifest equals the actual cold copied manifest")
    runtime, units, summary = builder.check_sources(manifest, source_root, inputs.bind)
    need(summary["source_sha256"] == SOURCE and summary["functions"] == 2350
         and summary["complete_core_bodies_matched"] == 2350 and summary["units_planned"] == 42,
         "all2350 actual source bodies and all42 complete partitions")
    parent, helper = old.source_helpers(repository, inputs)
    restored, whole_inverse = profile.restore_800(runtime, inputs.bind)
    old_runtime, old_units, _, _ = parent.current_source(repository, inputs)
    need(restored == old_runtime, "whole2350 inverse equals exact canonical800 source")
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
    _, new_core = helper.functions(runtime, 2350)
    changed = sorted(name for name in old_core if old_core[name] != new_core[name])
    actual = dict(functions=2350, units=42, source_sha256=SOURCE, native_sha256=IMAGE,
        build_report=dict(bytes=len(report_raw), sha256=sha(report_raw)),
        complete_build_custody_rechecked=True, all_external_build_inputs_rechecked=True,
        complete_parent_and_original_source_inverses_rechecked=True,
        complete_child_source_inverses_rechecked=True, runtime_qualified=False,
        parent_mode=contract["parent_mode"], full_pair_contract=contract,
        complete_input_files=len(complete["inputs"]), complete_report_files=len(complete["reports"]))
    proof = dict(schema="heptatorch.write-views2350.generator131.source-and-native-admission.v1",
        actual_current2350_binding=actual, complete2350_to800_source_inverse=whole_inverse,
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
        "generator2350_whole_original_tool_binding", old.bind_tools.__defaults__, old.bind_tools.__closure__)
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
