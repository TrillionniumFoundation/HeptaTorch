#!/usr/bin/env python3
"""Derive all original35/F64 observer source around one actual successor.

Every original file is physically bound and recovered byte-for-byte through
the recorded stages. Preparation never grants native or reference PASS.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import types

EXECUTION_HERE = Path(__file__).resolve().parent
ROOT = EXECUTION_HERE.parents[2]
HERE = ROOT / "tools/current_runtime/training_fma3395_int64_full35_v1"
FROZEN_HERE = ROOT / "tools/current_runtime/successor_admission"
METADATA = ROOT / "tools/current_runtime/canonical972_admission/metadata"
ORIGINALS_SHA = "a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"
CONSTRUCTOR_OBSERVER = "tests/current_runtime_original35/observer.py"
CONSTRUCTOR_SHA = "b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"
OBSERVER_INPUTS_SHA = "362dcee9af9f509f04074107a9c297aa235a2ea365ac497912f5387faf9067d2"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("successor observer preparation: " + message)


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def module(path, raw, role):
    result = types.ModuleType(role)
    result.__file__ = str(path)
    sys.modules[role] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


def changed_definitions(rewrite, before, after):
    old, new = rewrite.definitions(before), rewrite.definitions(after)
    need(old.keys() == new.keys(), "only the registered definitions may be adapted")
    return sorted(name for name in old if old[name] != new[name])


def edits(rewrite, raw, rows):
    rows = [dict(label=label, before=before, after=after, count=1)
            for label, before, after in rows if before != after]
    proposed = raw
    for row in rows:
        before, after = row["before"].encode(), row["after"].encode()
        need(before and proposed.count(before) == 1 and after not in proposed,
             "one complete explicit source adapter anchor: " + row["label"])
        proposed = proposed.replace(before, after, 1)
    return rewrite.derive(raw, rows, changed_definitions(rewrite, raw, proposed))


def source_transition(canonical, candidate, profile, original_reader):
    old = original_reader.bodies(canonical, 800)
    new = original_reader.bodies(candidate, profile["functions"])
    need(set(old) <= set(new), "every original800 definition remains in the successor")
    changed = {name for name in old if old[name] != new[name]}
    added = set(new) - set(old)
    shared = set(old) - changed
    delta = original_reader.HEADER + b"".join(new[name] for name in new if name in changed | added)
    contract = dict(schema="heptatorch.canonical-current-complete-source-transition.v1",
        canonical_source_sha256=sha(canonical), source_sha256=sha(candidate), canonical_functions=800,
        functions=profile["functions"], units=profile["units"], canonical_bytes=len(canonical), source_bytes=len(candidate),
        canonical_order=list(old), candidate_order=list(new), unchanged_functions=len(shared),
        shared_body_sha256={name:sha(old[name]) for name in sorted(shared)},
        changed={name:dict(before_sha256=sha(old[name]), before_bytes=len(old[name]),
                           after_sha256=sha(new[name]), after_bytes=len(new[name])) for name in sorted(changed)},
        added={name:dict(sha256=sha(new[name]), bytes=len(new[name])) for name in sorted(added)},
        delta_sha256=sha(delta), delta_functions=len(changed | added),
        actual_profile_source_partition_sha256=profile["source_partition_proof_sha256"],
        source_contract_origin="new complete source-only description after actual successor inverse admission",
        source_lineage_only=True, numerical_qualification_transferred=False, native_execution_performed=False,
        full_pytorch_rewrite_complete=False)
    restored, proof = original_reader.restore(candidate, canonical, delta, contract)
    need(restored == canonical and proof["whole_round_trip_exact"], "whole actual-source forward and inverse")
    return contract, delta, proof


def prepare(admission_path, expected_admission_sha256, output, validation_source):
    need(not sys.flags.optimize and __debug__, "all source checks enabled")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "CPython 3.12 is required for the frozen AST identities and Half input corpus")
    profile_path = ROOT / "tools/current_runtime/training_fma3395_int64_full35_memory_v1/profile.py"
    profile_module = module(profile_path, profile_path.read_bytes(), "successor_prepare_profile")
    inputs = profile_module.Inputs()
    inputs.bind(Path(__file__).resolve())
    locked = profile_module.pins(inputs)
    observer_pins = json.loads(inputs.bind(FROZEN_HERE / "frozen-observer-inputs.json", OBSERVER_INPUTS_SHA))
    receipt = json.loads(inputs.bind(admission_path.resolve(strict=True), expected_admission_sha256))
    need(receipt["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
         and receipt["numerical_qualification_transferred"] is False,
         "one explicitly bound real two-cold admission")
    callback_row = receipt["source_inverse_implementation"]
    callback_path = Path(callback_row["path"])
    callback = profile_module.load(callback_path, "successor_prepare_inverse", inputs, callback_row["sha256"])
    prior_profile = receipt["profile"]
    profile, replay = profile_module.admit_pair(prior_profile["build_directory"], prior_profile["second_build_directory"],
        callback.verify, expected_build_sha256=(prior_profile["build_sha256"], prior_profile["second_build_sha256"]),
        bind=inputs.bind)
    need(profile == prior_profile and replay["profile_sha256"] == receipt["profile_sha256"],
         "complete physical build/source admission replays before source adaptation")
    physical_build = json.loads(inputs.bind(Path(profile["build_directory"]) / "build.json", profile["build_sha256"]))
    manifest_paths = [Path(path) for path,row in physical_build["inputs"].items()
                      if Path(path).name == "manifest.json" and row["sha256"] == profile["manifest_sha256"]]
    need(len(manifest_paths) == 1, "one actual original source-partition manifest in the producer receipt")
    original_manifest = manifest_paths[0]
    original_manifest_raw = inputs.bind(original_manifest, profile["manifest_sha256"])
    need(original_manifest_raw == inputs.bind(Path(profile["source_manifest"]), profile["manifest_sha256"]),
         "original partition input and cold manifest copy have the same entire bytes")
    for unit in json.loads(original_manifest_raw)["units"]:
        need(inputs.bind(original_manifest.parent / unit["path"], unit["sha256"])
             == inputs.bind(Path(profile["build_directory"]) / (unit["name"] + ".hepta"), unit["sha256"]),
             "every original partition input is the actual compiled source")
    metadata_profile = dict(profile, source_manifest=str(original_manifest),
                            cold_build_manifest=profile["source_manifest"],
                            source_manifest_role="actual original source-partition input from the cold producer receipt")
    original_raw = inputs.bind(METADATA / "original-inputs.json", ORIGINALS_SHA)
    inventory = json.loads(original_raw)
    need((inventory["original_group_count"], inventory["original_case_count"],
          inventory["additional_f64_view_cases"], inventory["additional_f64_view_sessions"])
         == (35, 16365, 1124, 1175) and len(inventory["original_files"]) == 205,
         "all original complete observer and F64 denominators remain mandatory")
    originals = {relative:inputs.bind(ROOT / relative, digest) for relative,digest in inventory["original_files"].items()}
    originals[CONSTRUCTOR_OBSERVER] = inputs.bind(ROOT / CONSTRUCTOR_OBSERVER, CONSTRUCTOR_SHA)
    rewrite_raw = inputs.bind(METADATA / "rewrite.py", locked[(METADATA / "rewrite.py").relative_to(ROOT).as_posix()])
    rewrite = module(METADATA / "rewrite.py", rewrite_raw, "successor_original_rewrite")
    output = output.absolute()
    need(output.resolve() == output and not output.exists() and not output.is_relative_to(ROOT),
         "new physically separate source preparation directory")
    output.mkdir(parents=True)
    metadata_dir = output / "metadata"
    recipe_derivations = {}
    n, u = profile["functions"], profile["units"]
    bridge_path = ROOT / "tools/current_runtime/training_fma3395_int64_full35_v1/builder_bridge.py"
    bridge = module(bridge_path, inputs.bind(bridge_path, "3c2442dd89e0989e2363e1e3330b2df08fe471d6b37f14f7376452e1e9f6711c"),
                    "actual3395fma_complete_preparation_builder_bridge")
    bridge_recipe, bridge_recipe_proof = bridge.qualification_recipe(
        originals["tools/current_runtime/qualification.py"], metadata_profile, inputs.bind)
    original_core = inputs.bind(METADATA / "recipes_core.py",
        "6fb220865b1c7a04eeacd94c22f6ecd6d5278773ebece91f44291ed23d78a587")
    qualification_nodes = [node for node in ast.parse(original_core).body
        if isinstance(node, ast.FunctionDef) and node.name == "qualification"]
    need(len(qualification_nodes) == 1, "one complete original qualification recipe")
    qualification_node = qualification_nodes[0]
    qualification_before = b"".join(original_core.splitlines(keepends=True)[
        qualification_node.lineno - 1:qualification_node.end_lineno]).decode()
    qualification_after = ("def qualification(original, profile):\n"
        "    assert original == " + repr(originals["tools/current_runtime/qualification.py"]) + "\n"
        "    assert profile == " + repr(metadata_profile) + "\n"
        "    return " + repr(bridge_recipe) + "\n")
    replacements = {
        "recipes_core.py": [
            ("complete original qualification recipe with whole actual image16 builder proof",
             qualification_before, qualification_after),
            ("exact actual recipe unit count", "assert u == 21", f"assert u == {u}"),
            ("actual resource source description", "actual972 resource paths", "actual successor resource paths")],
        "recipes_numeric.py": [
            ("exact actual numerical-admission unit count", "assert units == 21", f"assert units == {u}"),
            ("actual linked-rounding description", "the actual21-object build links", f"the actual{u}-object build links")],
        "recipes_structural.py": [
            ("exact complete source proof and partition denominators", "assert type(n) is int and n == 972 and u == 21",
             f"assert type(n) is int and n == {n} and u == {u}")],
        "recipes_dependencies.py": [
            ("actual outer reader physical-input description", "all actual21-object build inputs", f"all actual{u}-object build inputs")],
        "rewrite.py": [
            ("explicit successor admission loader", "tools/current_runtime/canonical933_admission/runtime.py",
             "tools/current_runtime/successor_admission/runtime.py")],
    }
    replacements["recipes_core.py"].extend([
  [
    "five additional complete producer paths, same full cold reader",
    "             f\"            require(len(physical) == {4*u+13} and built['functions'] == {n}\\n                    and len(built['units']) == {u} and len(built['processes']) == {u+1},\"),",
    "             f\"            require(len(physical) == {4*u+18} and built['functions'] == {n}\\n                    and len(built['units']) == {u} and len(built['processes']) == {u+1},\"),"
  ],
  [
    "five additional complete producer paths, same full cold reader",
    "        edit('actual physical cold-input description', \"'all73 current physical inputs,15 fresh compilers and1 linker'\", f\"'all{4*u+13} current physical inputs,{u} fresh compilers and1 linker'\"),",
    "        edit('actual physical cold-input description', \"'all73 current physical inputs,15 fresh compilers and1 linker'\", f\"'all{4*u+18} current physical inputs,{u} fresh compilers and1 linker'\"),"
  ],
  [
    "five additional complete producer paths, same full cold reader",
    "             f'build_sha256=report_sha, functions={n}, units={u}, physical_inputs={4*u+13}, files=physical,\\n                compiler_processes={u}, linker_processes=1,'),",
    "             f'build_sha256=report_sha, functions={n}, units={u}, physical_inputs={4*u+18}, files=physical,\\n                compiler_processes={u}, linker_processes=1,'),"
  ],
  [
    "exact actual callback path set before unchanged original cold predicates",
    "    prefix = 'current_adapter_type.CurrentAdapter'\n",
    "    rows.append(edit('complete physical input path census including full actual image16 producer',\n                     \"            built = self.profile.admit_build(directory, bound, report_sha)\\n\",\n                     \"            built = self.profile.admit_build(directory, bound, report_sha)\\n            bridge_path = repository / 'tools/current_runtime/training_fma3395_int64_full35_v1/builder_bridge.py'\\n            bridge_raw = inputs.bind(bridge_path, '3c2442dd89e0989e2363e1e3330b2df08fe471d6b37f14f7376452e1e9f6711c')\\n            physical_bridge = types.ModuleType('actual3395fma_exact_f64_cold_physical_paths')\\n            physical_bridge.__file__ = str(bridge_path)\\n            exec(compile(bridge_raw, str(bridge_path), 'exec', dont_inherit=True, optimize=0), physical_bridge.__dict__)\\n            expected_physical = physical_bridge.expected_physical_paths(\\n                repository, directory, self.profile.PROFILE_PATH, self.profile.PROFILE)\\n            require(sorted(physical) == expected_physical,\\n                    'every original cold input and all five actual image16 producer paths are read through bound')\\n\"))\n    prefix = 'current_adapter_type.CurrentAdapter'\n"
  ]
])
    for name in ("prepare.py", "rewrite.py", "recipes_core.py", "recipes_numeric.py", "recipes_dependencies.py", "recipes_structural.py"):
        path = METADATA / name
        raw = inputs.bind(path, locked[path.relative_to(ROOT).as_posix()])
        changed, proof = edits(rewrite, raw, replacements.get(name, []))
        write(metadata_dir / name, changed)
        recipe_derivations[name] = proof
    write(metadata_dir / "original-inputs.json", original_raw)
    preparer = module(metadata_dir / "prepare.py", (metadata_dir / "prepare.py").read_bytes(), "successor_complete_metadata_preparer")
    derived, records, adapted_profile = preparer.plan(originals, inventory, metadata_profile, structural=True)
    records["additional_original_inputs"] = {CONSTRUCTOR_OBSERVER:CONSTRUCTOR_SHA}
    records["total_original_files_verified"] = 206
    builder_relative = "tools/current_runtime/build.py"
    builder_before = derived[builder_relative]
    need(builder_before == originals[builder_relative] and sha(builder_before) == bridge.BASIS_BUILD,
         "entire original builder remains unchanged before explicit actual image16 derivation")
    builder_after, builder_proof = edits(rewrite, builder_before, bridge.BUILD_EDITS)
    need(len(builder_after) == 18797 and sha(builder_after) == bridge.STAGED_BUILD,
         "the entire source checker equals the separately admitted actual producer inverse")
    derived[builder_relative] = builder_after
    need(builder_relative not in records["files"], "no overlapping original builder derivation")
    records["files"][builder_relative] = dict(original_sha256=sha(builder_before),
        derived_sha256=sha(builder_after), stages=[builder_proof])
    constructor_before = ('    constructor_pins, constructor_transition = checked_transition(\n'
                          '        build, bodies, config["function_pins"], CONSTRUCTORS)\n')
    constructor_after = ('    current_constructor_admission = load(\n'
                         '        ROOT / "tools/current_runtime/successor_admission/constructor.py",\n'
                         '        "successor_original35_constructor_admission")\n'
                         '    constructor_pins, constructor_transition = current_constructor_admission.checked_transition(\n'
                         '        build, bodies, config["function_pins"], CONSTRUCTORS,\n'
                         '        ROOT, directory, inputs, checked_transition)\n')
    before = derived[CONSTRUCTOR_OBSERVER]
    after, proof = edits(rewrite, before, [("actual successor constructor source admission", constructor_before, constructor_after)])
    derived[CONSTRUCTOR_OBSERVER] = after
    records["files"][CONSTRUCTOR_OBSERVER] = dict(original_sha256=sha(before), derived_sha256=sha(after), stages=[proof])
    viewinfo_before = "    viewinfo_pins = {}\n    for name in VIEWINFO_ROOT_FUNCTIONS:\n        expected = config[\"function_pins\"][name]\n        require(name in bodies and sha(bodies[name]) == expected, \"ViewInfo root contract changed: \" + name)\n        viewinfo_pins[name] = expected\n"
    viewinfo_after = "    require(isinstance(constructor_transition, dict)\n            and constructor_transition[\"schema\"] == \"heptatorch.successor.original35-constructor-source-proof.v1\",\n            \"the complete current constructor proof precedes ViewInfo admission\")\n    require((constructor_transition[\"actual_source_sha256\"],\n             constructor_transition[\"actual_native_sha256\"],\n             constructor_transition[\"actual_functions\"],\n             constructor_transition[\"actual_units\"],\n             constructor_transition[\"actual_build_directory\"])\n            == (build[\"source_sha256\"], build[\"native_sha256\"],\n                build[\"functions\"], build[\"units_planned\"], str(directory)),\n            \"ViewInfo proof belongs to this actual source, image, build and directory\")\n    viewinfo_build_raw = inputs.bind(directory / \"build.json\")\n    require(json.loads(viewinfo_build_raw) == build\n            and sha(viewinfo_build_raw) == constructor_transition[\"actual_build_sha256\"],\n            \"the complete ViewInfo proof binds the physical build receipt\")\n    viewinfo_domain = constructor_transition[\"actual_constructor_domain\"]\n    actual_viewinfo_pins = {}\n    viewinfo_pins = {}\n    require(constructor_transition[\"selected_whole_bodies\"] == 27\n            and viewinfo_domain[\"selected_whole_bodies\"] == 27\n            and viewinfo_domain[\"unchanged_whole_bodies\"] == 24\n            and viewinfo_domain[\"changed_functions\"]\n                == [\"graph_reset\", \"to_view_base_node\", \"to_view_base_release\"]\n            and set(viewinfo_domain[\"actual_body_sha256\"])\n                == set(viewinfo_domain[\"historical_body_sha256\"])\n            and len(viewinfo_domain[\"actual_body_sha256\"]) == 27\n            and viewinfo_domain[\"actual_body_sha256\"]\n                == constructor_transition[\"actual_selected_function_pins\"]\n            and viewinfo_domain[\"historical_body_sha256\"]\n                == constructor_transition[\"historical_selected_function_pins\"],\n            \"all 27 original constructor and ViewInfo whole bodies were admitted\")\n    require(constructor_transition[\"source_admission_only\"] is True\n            and constructor_transition[\"native_execution_performed\"] is False\n            and constructor_transition[\"numerical_qualification_transferred\"] is False\n            and constructor_transition[\"original_observe_frozen_domain_unchanged\"] is True\n            and viewinfo_domain[\"source_admission_only\"] is True\n            and viewinfo_domain[\"native_execution_performed\"] is False\n            and viewinfo_domain[\"numerical_qualification_transferred\"] is False\n            and viewinfo_domain[\"complete_original35_numeric_owner_and_journal_gate_still_required\"] is True,\n            \"source-domain admission transfers no native or numerical qualification\")\n    for name in VIEWINFO_ROOT_FUNCTIONS:\n        expected = config[\"function_pins\"][name]\n        require(name in bodies\n                and viewinfo_domain[\"historical_body_sha256\"][name] == expected,\n                \"the original published ViewInfo root contract remains exact: \" + name)\n        observed = sha(bodies[name])\n        require(viewinfo_domain[\"actual_body_sha256\"][name] == observed,\n                \"ViewInfo root is the actual whole body just proved: \" + name)\n        if name not in viewinfo_domain[\"changed_functions\"]:\n            require(observed == expected, \"unchanged whole ViewInfo root: \" + name)\n        elif name in (\"to_view_base_node\", \"to_view_base_release\"):\n            inverse = viewinfo_domain[\"ViewInfo_body_inverses\"][name]\n            require(inverse[\"actual_sha256\"] == observed\n                    and inverse[\"historical_sha256\"] == expected\n                    and inverse[\"count\"] == 1\n                    and inverse[\"whole_body_inverse_exact\"] is True\n                    and inverse[\"all_other_instructions_and_old_writes_unchanged\"] is True,\n                    \"entire private-base ViewInfo call inverse: \" + name)\n        else:\n            reset = viewinfo_domain[\"graph_reset_domain\"]\n            require(reset[\"original_alias\"][\"original_name\"] == name\n                    and reset[\"original_alias\"][\"historical_sha256\"] == expected\n                    and reset[\"original_alias\"][\"whole_body_inverse_exact\"] is True\n                    and reset[\"all_lengths_proved_by_induction\"] is True,\n                    \"complete graph-reset scan and original alias proof\")\n        viewinfo_pins[name] = expected\n        actual_viewinfo_pins[name] = observed\n"
    viewinfo_metadata_before = "    viewinfo[\"published_HIA_root_body_pins\"] = viewinfo_pins\n"
    viewinfo_metadata_after = "    viewinfo[\"published_HIA_root_body_pins\"] = viewinfo_pins\n    viewinfo[\"actual_HIA_root_body_pins\"] = actual_viewinfo_pins\n    viewinfo[\"actual_HIA_root_source_proof\"] = dict(\n        actual_source_sha256=constructor_transition[\"actual_source_sha256\"],\n        selected_whole_bodies=27, source_admission_only=True,\n        complete_proof_key=\"owner800_constructor_transition.actual_constructor_domain\",\n        native_execution_performed=False, numerical_qualification_transferred=False)\n"
    before = derived[CONSTRUCTOR_OBSERVER]
    after, proof = edits(rewrite, before, [
        ("complete original27 constructor proof admits actual ViewInfo roots", viewinfo_before, viewinfo_after),
        ("distinct original and actual ViewInfo source identities", viewinfo_metadata_before, viewinfo_metadata_after)])
    need(changed_definitions(rewrite, before, after) == ["configure"],
         "ViewInfo admission changes only source configuration, never numerical or Owner equations")
    derived[CONSTRUCTOR_OBSERVER] = after
    records["files"][CONSTRUCTOR_OBSERVER]["derived_sha256"] = sha(after)
    records["files"][CONSTRUCTOR_OBSERVER]["stages"].append(proof)
    controls_path = FROZEN_HERE / "control_sources.py"
    controls = module(controls_path, inputs.bind(controls_path), "successor_complete_control_sources")
    derived, records, extra_files, control_proof = controls.apply(
        derived, records, preparer, rewrite, ROOT, inputs, observer_pins, profile)
    coordinator_path = FROZEN_HERE / "coordinator_sources_v3.py"
    coordinator = module(coordinator_path, inputs.bind(coordinator_path, "c83acc6a1d84673e67a89bd514fcaec342668e68c96baf76e7da4bcd4df1b452"), "successor_scoped_complete_census")
    derived, records, extra_files, coordinator_proof = coordinator.apply(
        derived, records, extra_files, rewrite, inputs, adapted_profile)
    domain_path = ROOT / 'tools/current_runtime/training_fma3395_original_domains_v1/prepare.py'
    inputs.bind(domain_path.parent / 'source-lock.json', 'f3923efa2c4ea7fb0218b195a38eec88d3e7621c71d3c2258a564938cbcf638b')
    domain_module = module(domain_path, inputs.bind(domain_path, 'a519ca64562449e0e6c5940add2a50f037465a7cce2ec76923ccd145c546a86f'),
                           'actual_I64_complete_original_consumer_preparation')
    derived, records, extra_files, observed_domain_proof = domain_module.apply(
        derived, records, extra_files, rewrite, inputs)
    for helper_name, expected in (
        ("builder_bridge.py", "3c2442dd89e0989e2363e1e3330b2df08fe471d6b37f14f7376452e1e9f6711c"),
        ("basis-build.py", bridge.BASIS_BUILD),
        ("basis-qualification.py", bridge.BASIS_QUALIFICATION)):
        relative = "tools/current_runtime/training_fma3395_int64_full35_v1/" + helper_name
        need(relative not in originals and relative not in extra_files,
             "separate helper does not replace an original observer or prior helper")
        extra_files[relative] = inputs.bind(ROOT / "tools/current_runtime/training_fma3395_int64_full35_v1" / helper_name, expected)
    generator_path = "tests/current_runtime_generator_binding.py"
    generator_before = derived[generator_path]
    generator_after, generator_proof = edits(rewrite, generator_before, [
        ("entire current builder with the unchanged original builder recovered",
         "    builder = loaded(path, read(path, inputs, BUILDER), 'generator131_actual736_builder')\n",
         "    builder_raw = read(path, inputs)\n"
         "    historical_builder, builder_inverse = current_admission.restore_observer(\n"
         "        'tools/current_runtime/build.py', builder_raw, inputs.bind)\n"
         "    need(sha(historical_builder) == BUILDER, 'complete original builder recovered before actual source check')\n"
         "    builder = loaded(path, builder_raw, 'generator131_actual736_builder')\n"),
    ])
    need(generator_path in records["files"], "registered entire original Generator observer")
    generator_record = records["files"][generator_path]
    need(generator_record["derived_sha256"] == sha(generator_before),
         "all earlier complete Generator derivations retained")
    generator_record["derived_sha256"] = sha(generator_after)
    generator_record["stages"].append(generator_proof)
    derived[generator_path] = generator_after
    for name, expected in (
        ("constructor_domain.py", "0111dcc06e5f4dbee7a2d38c6970b575707927d49011121c6883eca8c18aca6c"),
        ("constructor-domain-pins.json", "7384461d4812308a4301cceecb675d0a37fc39b22d534f0126a2f678cbbf02fc"),
    ):
        relative = "tools/current_runtime/successor_admission/" + name
        need(relative not in originals and relative not in extra_files,
             "missing original constructor helper is additive")
        raw = inputs.bind(HERE / ("basis-" + name), expected)
        extra_files[relative] = raw
    policy_relative = "tools/current_runtime/successor_admission/source_policy.py"
    need(policy_relative in extra_files
         and sha(extra_files[policy_relative]) == "52b5efdfda70249fb96ff464535c0fbdb7409be89f7183020afe9ae7558a48da",
         "the whole original parameter policy produced by original control adapter")
    policy_inverse = json.loads(inputs.bind(HERE / "parameter-policy-inverse.json", "be574953491ce57e6686173752a4318058b9470e0ddc28e5150b38585df3d1a1"))
    policy_current = inputs.bind(HERE / "source_policy.py", "2769d89716b837ccb2f0ebd40391864d06ec993b72585f6811230f11c44e9d5b")
    policy_restored = policy_current
    for edit in reversed(policy_inverse["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(policy_restored.count(after) == edit["count"], "whole parameter policy inverse anchor")
        policy_restored = policy_restored.replace(after, before, edit["count"])
    need(policy_restored == extra_files[policy_relative],
         "all original125/127 predicates recovered before complete current route proof")
    extra_files[policy_relative] = policy_current
    parameter_relative = "tools/current_runtime/successor_admission/outer_parameter.py"
    need(parameter_relative not in originals and parameter_relative not in extra_files,
         "new parameter route proof has its independent source identity")
    extra_files[parameter_relative] = inputs.bind(HERE / "outer_parameter.py",
        "204cfc89d113535111a031437b32c43e6539796e3d01a64ee00ae1e0e6e4ccc1")
    # Add the whole independently reviewed FE97 source proof without replacing
    # any original observer.  Its exact capture remains a separate source input.
    fe_package_relative = "tools/current_runtime/fe97_source_domains_v1"
    fe_package_inputs = json.loads("{\"basis-fe_routes.py\":{\"bytes\":10401,\"sha256\":\"82deed4509ad86400edb7bd4b8b6d843080b0d57c363d69409ca540604a732ac\"},\"bounded_guard.py\":{\"bytes\":12301,\"sha256\":\"573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6\"},\"corruption_controls.py\":{\"bytes\":7056,\"sha256\":\"0283e982b625734f7512ccc3f4be1a28b0b7f52c44913390dcde470cd584becc\"},\"domain_guard.py\":{\"bytes\":13667,\"sha256\":\"7a5295c1c8f99cae5a01dc65e09a8e689490551be939f44ce1bf147a45d1c7a5\"},\"domain_partition.py\":{\"bytes\":5384,\"sha256\":\"9dd38a0d5bc7c55e1c86d705683722d4b244d6af899309df3bb352229c2ea9e2\"},\"engine.py\":{\"bytes\":16472,\"sha256\":\"3fe3accdf2ddb065bf62f1d256dc63ff7a40a06970d25d170e6b1aff24a5b935\"},\"fe_partition.py\":{\"bytes\":5380,\"sha256\":\"d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b\"},\"guard-derivation.json\":{\"bytes\":3215,\"sha256\":\"b1774b381555d81b7004fd42cf6498c56bc3c43020f81ae0427e58a32fe9bc49\"},\"owner-contract.json\":{\"bytes\":13253,\"sha256\":\"1539f3026a33fd692f691891ac9a63fc2b4f74c87311332b6657daf5ee9d7e54\"},\"run_source_check.py\":{\"bytes\":2575,\"sha256\":\"f6bba8da96a9ae3806a2d43ed0b470a0154be5d7d08fb5fa3d3fee8d5f97048a\"},\"source_domains.py\":{\"bytes\":17966,\"sha256\":\"6951c70777373d16718cbc0628d09e998abed79a567506fe03edebad2dc6aa72\"},\"tombstone-contract.json\":{\"bytes\":23576,\"sha256\":\"5175934e9ffd6cf02c165d4dd9efb86f857a3d99afc371e805888dcd169a8262\"},\"source-lock.json\":{\"bytes\":1753,\"sha256\":\"adb996145d25a91e0299275f87b0455378e552eac1d0acace59792b3403880b4\"},\"prepared-fe_routes.py\":{\"bytes\":6449,\"sha256\":\"b9ec3746c147693227c3e66b8f80256a6249540dd1c4892895d7253014da8ff1\"},\"routes-adapter-inverse.json\":{\"bytes\":6642,\"sha256\":\"26240ee9e3cef289cceadb9485d3ea943646a069c326f1cb284acaca35010c3d\"}}")
    fe_package_raw = {}
    for name, expected in sorted(fe_package_inputs.items()):
        relative = fe_package_relative + "/" + name
        need(relative not in originals and relative not in extra_files,
             "separate FE domain helper cannot replace an original observer")
        raw = inputs.bind(ROOT / relative, expected["sha256"])
        need(len(raw) == expected["bytes"], "complete FE source helper byte count: " + name)
        extra_files[relative] = raw
        fe_package_raw[name] = raw
    fe_source_lock = json.loads(fe_package_raw["source-lock.json"])
    need(fe_source_lock["schema"] == "heptatorch.fe97-source-domains.source-lock.v1"
         and set(fe_source_lock["files"]) == set(fe_package_inputs) - {
             "source-lock.json", "prepared-fe_routes.py", "routes-adapter-inverse.json"},
         "every original and derived FE helper is in the complete closed source lock")
    for name, expected in fe_source_lock["files"].items():
        need(expected == fe_package_inputs[name], "full FE helper lock and immutable input pins")
    fe_capture_relative = "tools/current_runtime/training_f32_tanh_vjp_fma_full35_v2/evidence/complete-current-source-recovery-v1/complete-constructor-and-FE-bodies.json.gz"
    need(fe_capture_relative not in originals and fe_capture_relative not in extra_files,
         "complete current-body capture is an additional independent input")
    fe_capture = inputs.bind(ROOT / fe_capture_relative,
        "03d2e1ada23dfaa5fc533f53d06ba6b1d6fa9b7295458b58f325a65f4a4d892b")
    need(len(fe_capture) == 742919, "the whole current1006 compressed capture")
    extra_files[fe_capture_relative] = fe_capture
    # The I64 successor retains every FE body and every transitive callee.
    # Its bridge binds the two entire physical images and runs the original
    # domain prover unchanged; no original FE source file is overwritten.
    I64_fe_helpers = json.loads('{"fe_domains_bridge.py":{"bytes":8986,"sha256":"3bc640c76c9286daba74d21e9bf0cef2d355f5a0d16ad6011b7069547a88643b"},"before.hepta":{"bytes":1976,"sha256":"a01990a2128719007bacc14a714a3ce893181b0328c402c3dcf0c53220a80ac2"},"argument.hepta":{"bytes":2474,"sha256":"6a851dd2e822c035fe22a7cdca43ffa04c8d7eceeccc31b3c38142beee05fe17"},"bridge-lock.json":{"bytes":493,"sha256":"57f2273eddd64b7c5c8f21283d124c8f93bcb6d1704b7a879a07139807113f79"}}')
    for name, expected in sorted(I64_fe_helpers.items()):
        relative = "tools/current_runtime/training_fma3395_int64_full35_fe_v1/" + name
        need(relative not in originals and relative not in extra_files,
             "independent I64 FE proof is additive to all original files")
        helper = inputs.bind(ROOT / relative, expected["sha256"])
        need(len(helper) == expected["bytes"], "entire I64 FE proof source")
        extra_files[relative] = helper
    # Keep the original complete three-tool adapter and every case/control.
    # Only its exact current profile label and physical helper path are derived.
    generator_tool_inputs = json.loads('{"tools/current_runtime/generator131_full35_tools_v1/common.py":{"bytes":17255,"mode":420,"sha256":"5308515a6bd730ac4d3f583bbc7964abe03d22e4e48a32a7a55ac1367d666fd4"},"tools/current_runtime/training_fma3395_int64_full35_tools_v1/generator_tool_source.py":{"bytes":25546,"mode":420,"sha256":"a6bab180c673c53991878ef488c8e7f5fbb26171628a316f38dffa73ff687b9b"},"tools/current_runtime/training_fma3395_int64_full35_tools_v1/process_births.py":{"bytes":3920,"mode":420,"sha256":"1ee2500fff0c8071bd5ddfdf89d5f95ebbcd56b123aefcc33e07d0e8085f7185"},"tools/current_runtime/training_fma3395_int64_full35_tools_v1/process_population.py":{"bytes":31857,"mode":420,"sha256":"886f0e100acc7c9e8c149e7a27cb8c70c0a121daa7760d0a966cc0d16732ec42"}}')
    for relative, expected in sorted(generator_tool_inputs.items()):
        need(relative not in originals, "separate tools do not replace an original206 observer")
        raw = inputs.bind(ROOT / relative, expected["sha256"])
        need(len(raw) == expected["bytes"]
             and (ROOT / relative).stat().st_mode & 0o777 == expected["mode"],
             "every complete independent Generator helper and original mode")
        if relative in extra_files:
            need(extra_files[relative] == raw, "one unchanged already declared tool helper")
        extra_files[relative] = raw
    generator_tool_relative = 'tools/current_runtime/training_fma3395_int64_full35_tools_v1/generator_tool_source.py'
    generator_tool = module(ROOT / generator_tool_relative, extra_files[generator_tool_relative],
                            "complete_original_Generator_tools_current3395_profile")
    generator_originals = {relative: derived[relative] for relative in generator_tool.REPOSITORY_CHANGED}
    generator_derived, generator_tool_proof = generator_tool.repository_sources(
        generator_originals, generator_tool_inputs[generator_tool_relative]["sha256"])
    for relative in generator_tool.REPOSITORY_CHANGED:
        before = generator_originals[relative]
        need(relative in records["files"]
             and records["files"][relative]["derived_sha256"] == sha(before),
             "all earlier complete Generator observer inverses retained")
        rows = [(row["label"], row["before"], row["after"])
                for row in generator_tool_proof["files"][relative]["edits"]]
        after, proof = edits(rewrite, before, rows)
        need(after == generator_derived[relative],
             "whole original adapter and original206 rewrite independently agree")
        derived[relative] = after
        records["files"][relative]["derived_sha256"] = sha(after)
        records["files"][relative]["stages"].append(proof)
    # Preserve every original format check through the complete actual read-only wrapper.
    state_header_helper_inputs = json.loads('{"complete-inputs.json":{"bytes":34330,"sha256":"a34cda586d06c1535fed7b168655bce632fe5322c33f671ca8de3f45d2b643f8"},"observer-inverse.json":{"bytes":1984,"sha256":"5d9ae0f912c8639f0eb7aa23030828bff88a69353a7dd5d4e673a8474a0fc3d8"},"source_tags.py":{"bytes":10797,"sha256":"b968ee34e6b4ffcca417d82ffe6d82ad82347d18727a1a4b8b5b118d81296cc0"}}')
    state_header_helper_raw = {}
    for name, expected in sorted(state_header_helper_inputs.items()):
        relative = "tools/current_runtime/training_fma3395_int64_full35_tags_v1/" + name
        need(relative not in originals and relative not in extra_files,
             "independent state-header proof is additive to every original observer")
        raw = inputs.bind(ROOT / relative, expected["sha256"])
        need(len(raw) == expected["bytes"], "entire state-header format proof input")
        extra_files[relative] = raw
        state_header_helper_raw[name] = raw
    state_header_observer_before = derived[CONSTRUCTOR_OBSERVER]
    state_header_observer_inverse = json.loads(state_header_helper_raw["observer-inverse.json"])
    need(sha(state_header_observer_before) == state_header_observer_inverse["before_sha256"]
         and len(state_header_observer_before) == state_header_observer_inverse["before_bytes"],
         "the entire already-adapted original observer is the exact prior source")
    state_header_observer_after, state_header_observer_proof = edits(rewrite, state_header_observer_before,
        [(row["label"], row["before"], row["after"]) for row in state_header_observer_inverse["edits"]])
    need(sha(state_header_observer_after) == state_header_observer_inverse["after_sha256"]
         and len(state_header_observer_after) == state_header_observer_inverse["after_bytes"]
         and records["files"][CONSTRUCTOR_OBSERVER]["derived_sha256"] == sha(state_header_observer_before),
         "whole original206 ledger and entire observer tag adapter independently agree")
    derived[CONSTRUCTOR_OBSERVER] = state_header_observer_after
    records["files"][CONSTRUCTOR_OBSERVER]["derived_sha256"] = sha(state_header_observer_after)
    records["files"][CONSTRUCTOR_OBSERVER]["stages"].append(state_header_observer_proof)
    preparer.verify_derivations(originals, derived, records)
    for relative, raw in originals.items():
        write(output / "original" / relative, raw)
        write(output / "candidate" / relative, derived[relative])
    canonical = inputs.bind(ROOT / "tools/current_runtime/source/runtime.hepta", profile_module.CANONICAL)
    source = inputs.bind(Path(profile["build_directory"]) / "runtime.hepta", profile["source_sha256"])
    transition_path = ROOT / "tools/current_runtime/canonical933_admission/transition.py"
    transition_raw = inputs.bind(transition_path, locked[transition_path.relative_to(ROOT).as_posix()])
    transition_reader = module(transition_path, transition_raw, "successor_complete_transition")
    contract, delta, inverse = source_transition(canonical, source, profile, transition_reader)
    # Supply the real frozen repository dependencies alongside the isolated
    # observer files. Existing derived files are never overwritten. Reference
    # installations and external native builds are never copied or rewritten.
    copied = {}
    tracked = set(subprocess.check_output(["git", "ls-files", "-z", "--", "tools", "tests", "compatibility", "validation"],
                                         cwd=ROOT).decode().split("\0"))
    for directory in ("tools", "tests", "compatibility", "validation"):
        for origin in sorted((ROOT / directory).rglob("*")):
            if not origin.is_file() or "__pycache__" in origin.parts:
                continue
            relative = origin.relative_to(ROOT)
            if relative.as_posix() not in tracked:
                continue
            if (relative.parts[:3] == ("tools", "current_runtime", "successor_admission")
                    or relative.as_posix() in extra_files):
                continue
            destination = output / "candidate" / relative
            if destination.exists():
                continue
            raw = inputs.bind(origin, observer_pins.get(relative.as_posix()))
            write(destination, raw)
            os.chmod(destination, origin.stat().st_mode & 0o777)
            copied[relative.as_posix()] = sha(raw)
    wheel_origin = Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v4/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl")
    wheel_raw = inputs.bind(wheel_origin, "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
    wheel_record = inputs.records[str(wheel_origin)]
    wheel_mode = wheel_record["mode"]
    need(len(wheel_raw) == wheel_record["bytes"] == 209530490
         and wheel_record["sha256"] == "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
         and (wheel_origin.stat().st_mode & 0o7777) == wheel_mode,
         "complete fixed official wheel and actual bound original mode")
    wheel_relative = "build/pytorch-reference-wheel.whl"
    wheel_destination = output / "candidate" / wheel_relative
    need(not wheel_destination.exists(), "create-only original custody wheel")
    write(wheel_destination, wheel_raw)
    os.chmod(wheel_destination, wheel_mode)
    need(inputs.bind(wheel_destination, sha(wheel_raw)) == wheel_raw
         and inputs.records[str(wheel_destination)]["mode"] == wheel_mode,
         "every official wheel byte and actual original mode copied without replacement or URL fabrication")
    copied[wheel_relative] = sha(wheel_raw)
    wheel_materialization = dict(original=str(wheel_origin), candidate=str(wheel_destination),
        bytes=len(wheel_raw), sha256=sha(wheel_raw), mode=wheel_mode, original_mode=wheel_mode,
        complete_byte_equality=True, complete_mode_equality=True, source_modified=False,
        source_mode_guessed=False, new_reference_execution=False)
    write(output / "original/tools/current_runtime/source/runtime.hepta", canonical)
    candidate_here = output / "candidate/tools/current_runtime/successor_admission"
    generated_runtime = {}
    runtime_path = ROOT / "tools/current_runtime/canonical933_admission/runtime.py"
    runtime_raw = inputs.bind(runtime_path, locked[runtime_path.relative_to(ROOT).as_posix()])
    runtime_rows = [
        ("exact source-derived runtime unit count",
         'and profile["functions"] == contract["functions"] and profile["units"] == contract["units"] == 17,',
         f'and profile["functions"] == contract["functions"] and profile["units"] == contract["units"] == {u},'),
        ("exact current complete cold reader unit count",
         '(profile["source_sha256"], profile["native_sha256"], profile["functions"], 17),',
         f'(profile["source_sha256"], profile["native_sha256"], profile["functions"], {u}),'),
        ("actual runtime physical-unit description", 'all17 objects', f'all{u} objects'),
        ("actual profile physical-unit description", 'functions/17-object profile', f'functions/{u}-object profile'),
    ]
    runtime, runtime_proof = edits(rewrite, runtime_raw, runtime_rows)
    generated_runtime["runtime.py"] = runtime
    generated_runtime["transition.py"] = transition_raw
    command_path = ROOT / "tools/current_runtime/canonical933_admission/command_routes.py"
    command_raw = inputs.bind(command_path, observer_pins[command_path.relative_to(ROOT).as_posix()])
    tree = ast.parse(command_raw)
    guard = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "command_guard")
    command_guard = ast.get_source_segment(command_raw.decode(), guard)
    current_bodies = transition_reader.bodies(source, n)
    import re
    hook_pattern = rb'v494:u64 = call\(v467,v469,v470,v474,v475\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}'
    located = [(name, value.decode()) for name, body in current_bodies.items()
               for value in re.findall(hook_pattern, body)]
    need(len(located) == 1 and located[0][0] == "softmin_protocol_previous_command"
         and located[0][1] == "native_parameterized_elu_unary"
         and located[0][1] in current_bodies,
         "one full current legacy unary hook below the explicitly retained public command wrappers")
    hook_owner, target = located[0]
    need(command_guard.count("native_parameterized_leaky_unary") == 3, "all three original command hook guards")
    command, command_proof = edits(rewrite, command_raw, [("actual unary hook outside unchanged original request domains",
        command_guard, command_guard.replace("native_parameterized_leaky_unary", target))])
    command, actual_domains_proof = domain_module.adapt_routes(command, rewrite, inputs)
    command_proof = dict(original_unary_guard_derivation=command_proof,
        complete_actual_original_domains=actual_domains_proof, whole_original_stages_preserved=True)
    generated_runtime["command_routes.py"] = command
    fe_path = ROOT / "tools/current_runtime/canonical933_admission/fe_routes.py"
    fe_raw = inputs.bind(fe_path, observer_pins[fe_path.relative_to(ROOT).as_posix()])
    need(fe_raw == fe_package_raw["basis-fe_routes.py"],
         "the complete original FE observer agrees with the independent proof basis")
    fe_domain_inverse = json.loads(fe_package_raw["routes-adapter-inverse.json"])
    need(fe_domain_inverse["schema"] == "heptatorch.fe97-source-domains.original-routes-inverse.v1"
         and fe_domain_inverse["basis"] == dict(bytes=len(fe_raw), sha256=sha(fe_raw))
         and len(fe_domain_inverse["edits"]) == 3,
         "all three complete FE domain adaptations and the original reader identity")
    fe_domain_rows = [("complete FE source domain " + str(index), row["old"], row["new"])
                      for index, row in enumerate(fe_domain_inverse["edits"])]
    fe_prepared, fe_domain_proof = edits(rewrite, fe_raw, fe_domain_rows)
    need(fe_prepared == fe_package_raw["prepared-fe_routes.py"]
         and fe_domain_inverse["candidate"] == dict(bytes=len(fe_prepared), sha256=sha(fe_prepared)),
         "entire independently frozen FE source-domain adapter")
    # One original-to-final ledger preserves both the FE source proof and every
    # pre-existing actual cold-build predicate; no intermediate source is used
    # as a replacement for the original observer.
    I64_fe_rows = [('complete I64 source and transitive FE-equivalence bridge', "    path = repository / 'tools/current_runtime/fe97_source_domains_v1/source_domains.py'\n", "    path = repository / 'tools/current_runtime/training_fma3395_int64_full35_fe_v1/fe_domains_bridge.py'\n"), ('entire I64 bridge implementation identity', "    need(len(raw) == 17966 and sha(raw) == '6951c70777373d16718cbc0628d09e998abed79a567506fe03edebad2dc6aa72', 'the complete independently frozen FE97 domain proof')\n", "    need(len(raw) == 8986 and sha(raw) == '3bc640c76c9286daba74d21e9bf0cef2d355f5a0d16ad6011b7069547a88643b', 'the entire independent I64 FE bridge with unmodified original proof')\n")]
    fe, fe_proof = edits(rewrite, fe_raw, fe_domain_rows + I64_fe_rows + [
        ("all actual source-derived FE objects", "and profile['units'] == len(built['units']) == 17", f"and profile['units'] == len(built['units']) == {u}"),
        ("actual FE source-unit description", "complete17-object build", f"complete{u}-object build"),
        ("explicit actual FE support binding scope", "functions=18, complete17_object_build_and_link_admitted=True)",
         f"functions=18, complete_current_build_and_link_admitted=True, actual_object_count={u})"),
    ])
    generated_runtime["fe_routes.py"] = fe
    generated_runtime["constructor.py"] = inputs.bind(FROZEN_HERE / "constructor.py")
    ctor_contract_path = ROOT / "tools/current_runtime/canonical933_constructor_admission/source-contract.json"
    ctor_contract = json.loads(inputs.bind(ctor_contract_path, observer_pins[ctor_contract_path.relative_to(ROOT).as_posix()]))
    ctor_reader_path = ROOT / ctor_contract["transition"]["relative"]
    ctor_reader_raw = inputs.bind(ctor_reader_path, ctor_contract["transition"]["sha256"])
    ctor_source_reader, ctor_source_proof = edits(rewrite, ctor_reader_raw, [
        ("explicit historical source-only argument",
         "def checked_transition(build, bodies, published_pins, constructor_names):",
         "def checked_transition(canonical_source, bodies, published_pins, constructor_names):"),
        ("complete recovered source replaces historical image selector",
         '    reviewed_image = (build["source_sha256"], build["native_sha256"]) == OWNER800\n',
         '    require(sha(canonical_source) == OWNER800[0], "complete recovered canonical800 source")\n    reviewed_image = sha(canonical_source) == OWNER800[0]\n'),
    ])
    generated_runtime["constructor_source_reader.py"] = ctor_source_reader
    generated_runtime["original-inputs.json"] = original_raw
    generated_runtime["actual-profile.json"] = encoded(adapted_profile)
    generated_runtime["derivations.json"] = encoded(records)
    generated_runtime["source-transition.json"] = encoded(contract)
    generated_runtime["delta.hepta"] = delta
    for name, raw in generated_runtime.items():
        write(candidate_here / name, raw)
    for relative, raw in extra_files.items():
        need(relative not in originals, "additional helper source cannot replace a registered original observer")
        write(output / "candidate" / relative, raw)
    mode_contract = json.loads(inputs.bind(ROOT / "tests/current_runtime_metadata10/source.json",
        "e1019b0629106cbd7b439967536f0a7b5768ed921ce3503d722371793a92eb18"))
    stride_contract = json.loads(inputs.bind(ROOT / "tests/current_runtime_asstrided/sources.json",
        "28ebdd8182315916c6caa58220f3225fae30050038b2419f674d28ddcad9639b"))
    need(len(mode_contract["dependencies"]) == 7 and len(stride_contract["repository_files"]) == 23
         and len(stride_contract["reference_files"]) == 11,
         "all original metadata10 and asstrided16 source/reference mode contracts")
    mode_pins = dict(mode_contract["dependencies"])
    for relative, pin in stride_contract["repository_files"].items():
        need(relative not in mode_pins or mode_pins[relative] == pin, "consistent fixed source mode contracts")
        mode_pins[relative] = pin
    reference_pins = {"validation/tensor-to-original16-recovery/" + relative:pin
                      for relative,pin in stride_contract["reference_files"].items()}
    wanted_modes = {relative:pin["mode"] for relative,pin in dict(mode_pins, **reference_pins).items()}
    validation_path = FROZEN_HERE / "validation_inputs.py"
    validation = module(validation_path, inputs.bind(validation_path, "24ce4627ea27fbf4d299d71676a7e3253e5571ad9a77c301b55fe63c3b091c8a"),
                        "successor_complete_immutable_validation_inputs")
    fixture_proof = validation.materialize(validation_source, output / "candidate", inputs.bind, wanted_modes)
    write(output / "fixture-inputs.json", encoded(fixture_proof))
    for relative, pin in mode_pins.items():
        fixed = inputs.bind(ROOT / relative, pin["sha256"])
        need(len(fixed) == pin["bytes"] and pin["mode"] == 0o644,
             "entire declared original dependency and exact mode")
        destination = output / "candidate" / relative
        expected = derived.get(relative, fixed)
        need(destination.read_bytes() == expected, "complete isolated candidate before exact mode")
        os.chmod(destination, pin["mode"])
        inputs.bind(destination, sha(expected))
        if relative in originals:
            original_destination = output / "original" / relative
            need(original_destination.read_bytes() == originals[relative],
                 "complete registered isolated original before exact mode")
            os.chmod(original_destination, pin["mode"])
            inputs.bind(original_destination, sha(originals[relative]))
    for relative, pin in reference_pins.items():
        destination = output / "candidate" / relative
        raw = inputs.bind(destination, pin["sha256"])
        need(len(raw) == pin["bytes"] and (destination.stat().st_mode & 0o777) == pin["mode"],
             "all unchanged original asstrided reference files and exact modes")
    execution_input_path = FROZEN_HERE / "execution_inputs.py"
    execution_input_module = module(execution_input_path,
        inputs.bind(execution_input_path, "45b530679f92f8943e3802cecc5cc1aac3ea80884b0a3936db05d4ed803e0c30"),
        "successor_complete_original35_execution_inputs")
    execution_input_proof = execution_input_module.materialize(ROOT, output, originals, derived, inputs)
    write(output / "execution-inputs.json", encoded(execution_input_proof))
    helper_inputs = {str(Path("tools/current_runtime/successor_admission") / name):sha(raw)
                     for name,raw in generated_runtime.items() if name not in ("actual-profile.json", "derivations.json", "source-transition.json", "delta.hepta")}
    # Every frozen helper is a declared source input, including files that
    # were physically recovered before the local Git index was refreshed.
    for relative, expected in observer_pins.items():
        if relative in extra_files:
            continue
        destination = output / "candidate" / relative
        fixed = inputs.bind(ROOT / relative, expected)
        if destination.exists():
            need(inputs.bind(destination, expected) == fixed,
                 "existing complete frozen helper bytes")
        else:
            write(destination, fixed)
    helper_inputs.update(observer_pins)
    helper_inputs.update({relative:sha(raw) for relative,raw in extra_files.items()})
    for relative, expected in helper_inputs.items():
        need(sha(inputs.bind(output / "candidate" / relative)) == expected,
             "every actual helper source matches its complete configured bytes")
    write(output / "control-source-derivations.json", encoded(control_proof))
    write(output / "coordinator-source-derivations.json", encoded(coordinator_proof))
    write(output / "observed-resource-domain-derivations.json", encoded(observed_domain_proof))
    config = dict(schema="heptatorch.canonical-current-isolated-admission.v1", original_repository=str(output / "original"),
        actual_profile_sha256=sha(encoded(adapted_profile)), derivations_sha256=sha(encoded(records)),
        source_transition_sha256=sha(encoded(contract)), delta_sha256=sha(delta),
        runtime_implementation_sha256=sha(runtime), transition_implementation_sha256=sha(transition_raw),
        derived_qualification_sha256=adapted_profile["derived_qualification_sha256"], helper_inputs=helper_inputs,
        component_admission_inputs={path:row["sha256"] for path,row in replay["inputs"].items()},
        additional_original_inputs={CONSTRUCTOR_OBSERVER:CONSTRUCTOR_SHA},
        actual_complete_source_admission_sha256=expected_admission_sha256,
        actual_source_partition_sha256=profile["source_partition_proof_sha256"],
        native_execution_performed_by_preparation=False, whole_pytorch_rewrite_complete=False)
    config["component_admission_inputs"][str(callback_path)] = callback_row["sha256"]
    write(candidate_here / "run-config.json", encoded(config))
    write(output / "runtime-derivations.json", encoded(dict(runtime=runtime_proof, command_routes=command_proof,
                                                           fe_routes=fe_proof, constructor_source_reader=ctor_source_proof)))
    write(output / "source-transition.json", encoded(contract))
    write(output / "delta.hepta", delta)
    write(output / "source-inverse.json", encoded(inverse))
    write(output / "profile.json", encoded(adapted_profile))
    write(output / "derivations.json", encoded(records))
    write(output / "recipe-derivations.json", encoded(recipe_derivations))
    write(output / "builder-bridge-source-proof.json", encoded(dict(
        qualification=bridge_recipe_proof, staged_builder=builder_proof,
        full_original_cold_predicates_retained=True, expected_unique_physical_paths=134,
        numerical_qualification_transferred=False)))
    inputs.recheck()
    report = dict(schema="heptatorch.successor.original35-observer-preparation.v1",
        status="PREPARED_ALL206_SOURCE_INVERSES_ONLY", source_sha256=profile["source_sha256"],
        native_sha256=profile["native_sha256"], functions=n, units=u,
        original_groups=35, original_cases=16365, additional_f64_cases=1124, additional_f64_sessions=1175,
        original_files=206, derived_files=len(records["files"]), whole_file_inverse_files=206,
        source_admission_sha256=expected_admission_sha256, physical_profile_replayed=True,
        original_files_sha256={relative:sha(raw) for relative,raw in originals.items()},
        derived_files_sha256={relative:sha(raw) for relative,raw in derived.items()},
        profile_sha256=sha(encoded(adapted_profile)), derivations_sha256=sha(encoded(records)),
        manifest_role_binding=dict(original_partition_input=str(original_manifest),
            cold_manifest_copy=profile["source_manifest"], sha256=profile["manifest_sha256"],
            complete_bytes_equal=True, all_unit_sources_bound=True),
        recipe_derivations_sha256=sha(encoded(recipe_derivations)),
        native_execution_performed=False, reference_execution_performed=False,
        numerical_qualification_transferred=False, original35_numerically_qualified=False,
        f64_view_numerically_qualified=False, full_pytorch_rewrite_complete=False,
        copied_dependency_files=len(copied), actual_unary_delegation=target,
        actual_unary_hook_owner=hook_owner, actual_outer_command_routes_admitted=False,
        original_control_successor_sources_prepared=True,
        control_source_derivations_sha256=sha(encoded(control_proof)),
        remaining_execution_gates=["execute all33 original source-admission gates",
            "complete pinned reference custody", "actual all35 and F64 native executions"],
        inputs=inputs.records)
    report["coordinator_source_derivations_sha256"] = sha(encoded(coordinator_proof))
    report["resource_attempt_count_fixed"] = False
    report["oracle_lock_scope"] = "each original reference/native producer, released before outer pure readback"
    report["fixed_validation_tree_sha1"] = fixture_proof["validation_tree_sha1"]
    report["fixed_validation_files"] = fixture_proof["expected_files"]
    report["fixed_validation_bytes"] = fixture_proof["expected_bytes"]
    report["fixture_preparation_sha256"] = sha(encoded(fixture_proof))
    report["original_source_mode_contracts"] = len(mode_pins)
    report["original_reference_mode_contracts"] = len(reference_pins)
    report["fixed_reference_wheel_materialization"] = wheel_materialization
    report["complete_parameter_policy_inverse"] = policy_inverse
    report["complete_generator_builder_admission_inverse"] = generator_proof
    report["complete_independent_generator_tool_source_inverse"] = generator_tool_proof
    report["complete_actual_state_header_observer_inverse"] = state_header_observer_proof
    write(output / "preparation.json", encoded(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--admission", type=Path, required=True)
    parser.add_argument("--expected-admission-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--validation-source", type=Path, required=True)
    args = parser.parse_args()
    result = prepare(args.admission, args.expected_admission_sha256, args.output, args.validation_source)
    print(json.dumps({key:result[key] for key in ("status", "functions", "units", "original_files", "derived_files")}, sort_keys=True))


if __name__ == "__main__":
    main()
