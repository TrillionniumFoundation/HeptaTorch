#!/usr/bin/env python3
"""Bind complete resource source obligations to the actual fresh1173 baseline.

Creates one sibling helper module without changing the prepared candidate.
The actual cold terminal, both images, full206 observer inverses, complete
actual1173-to800 source chain and exact predecessor adapter are required.
This command starts no native, Torch, compiler or execution coordinator.
"""
import argparse
import hashlib
import json
import re
import stat
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
REWRITE = "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
PREPARER = "f3acc0f97249f49a77ece1eb442db0d69be508ee3376b13bfe84ef96ec991a11"
COLD_JOB = "__COMMON1217_UNIQUE_COLD_JOB_REQUIRED__"
COLD_VARIANTS = None
COLD_REFUSALS = None
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
PROJECT = "7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219"
CONTRACT = "abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9"
SOURCE = "00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
ADAPTER = "tests/current_runtime_resources/adapter.py"
TEMPLATE_KEYS = frozenset(("schema", "inputs", "candidate_source_sha256",
    "candidate_project_sha256", "candidate_contract_sha256", "candidate_functions",
    "candidate_units", "candidate_native_sha256", "baseline_preparation_sha256",
    "native_executed", "numerical_qualification_transferred"))
OWNED_INPUTS = frozenset(("bind.py", "bind.derivation.json", "binder-parent.py", "README.md",
    "marker_proof1173.template.py", "patch_adapter1173.template.py", "prepare_resources1173.template.py",
    "source_controls.py", "marker_controls.py", "physical_controls.py", "derive_resource_templates.py",
    "resource-template-derivations.json", "original-marker_proof.py", "original-patch_adapter.py",
    "original-prepare.py", "original-owner-state.py"))

def need(value, message):
    if not value:
        raise ValueError("original35 activation1173 resource binding: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def load(path, raw, role):
    module = types.ModuleType(role)
    module.__file__ = str(path)
    sys.modules[role] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def read(path, expected):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(tuple(getattr(before,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
         == tuple(getattr(after,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
         and len(raw) == before.st_size and sha(raw) == expected,
         "stable complete externally pinned source: " + str(path))
    return raw

def require_terminal(value):
    need(type(value) is dict and value.get("job_id") == COLD_JOB
         and value.get("state") == "succeeded" and type(value.get("exit_code")) is int and value["exit_code"] == 0
         and all(value.get(key) is True for key in ("audit_recorded", "output_complete", "output_durable",
                                                   "terminal_publication_confirmed"))
         and value.get("timed_out") is False and value.get("cancelled") is False
         and value.get("automatic_retry") is False, "the actual unique1173 successful authoritative terminal")
    for channel in ("stdout", "stderr"):
        row = value["log_bytes"][channel]
        need(type(row["seen"]) is int and row["seen"] == row["stored"]
             and value["log_synced"][channel] is True and value["log_truncated"][channel] is False
             and value["log_errors"][channel] is None, "complete authoritative " + channel)
    need(value["log_bytes"]["stderr"]["stored"] == 0, "the successful cold has no stderr")
    return value

def require_preparation(base, native, source):
    need(base["status"] == "PREPARED_ALL206_SOURCE_INVERSES_ONLY"
         and base["source_sha256"] == source and base["native_sha256"] == native
         and base["functions"] == 1217 and base["units"] == 24
         and base["original_files"] == base["whole_file_inverse_files"] == 206
         and base["original_groups"] == 35 and base["original_cases"] == 16365
         and base["additional_f64_cases"] == 1124 and base["additional_f64_sessions"] == 1175
         and base["native_execution_performed"] is False and base["reference_execution_performed"] is False
         and base["numerical_qualification_transferred"] is False
         and base["physical_profile_replayed"] is True,
         "the complete actual1173 baseline, not a source placeholder or inherited numerical result")

def digest(value):
    need(type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None,
         "externally supplied complete SHA256")
    return value

def exact_binding(raw, placeholder, actual):
    digest(actual)
    before, after = placeholder.encode(), actual.encode()
    need(raw.count(before) == 1 and after not in raw, "one absent actual identity binding")
    changed = raw.replace(before, after, 1)
    need(changed.count(after) == 1 and changed.replace(after, before, 1) == raw,
         "whole-file exact identity-binding inverse")
    compile(changed, "<bound-resource-source>", "exec", dont_inherit=True, optimize=0)
    return changed, dict(before_sha256=sha(raw), after_sha256=sha(changed),
        replacements=[dict(before=placeholder, after=actual, count=1)],
        whole_file_inverse_exact=True, only_actual_identity_filled=True)

def source_contract(expected):
    digest(expected)
    raw = read(HERE / "template-contract.json", expected)
    contract = json.loads(raw)
    need(set(contract) == TEMPLATE_KEYS and
         contract["schema"] == "heptatorch.original35.common1217.resource-template.v1",
         "exact complete resource template schema")
    need(contract["candidate_functions"] == 1217 and contract["candidate_units"] == 24
         and contract["candidate_native_sha256"] is None and contract["baseline_preparation_sha256"] is None
         and contract["native_executed"] is False and contract["numerical_qualification_transferred"] is False
         and contract["candidate_source_sha256"] == SOURCE
         and contract["candidate_project_sha256"] == PROJECT
         and contract["candidate_contract_sha256"] == CONTRACT,
         "source-only unbound1173 templates cannot carry numerical qualification")
    need(set(contract["inputs"]) == OWNED_INPUTS, "entire fixed implementation and original byte basis")
    inputs = {name: read(HERE / name, digest(pin)) for name, pin in contract["inputs"].items()}
    need(inputs["bind.py"] == read(Path(__file__).resolve(), contract["inputs"]["bind.py"]),
         "executed binder is the complete sealed implementation")
    record = json.loads(inputs["bind.derivation.json"])
    changed = inputs["bind.py"].decode()
    need(record["original_sha256"] == sha(inputs["binder-parent.py"])
         and record["derived_sha256"] == sha(inputs["bind.py"]), "complete binder derivation endpoints")
    for edit in reversed(record["edits"]):
        need(changed.count(edit["after"]) == edit["count"], "one entire binder inverse anchor")
        changed = changed.replace(edit["after"], edit["before"], edit["count"])
    need(changed.encode() == inputs["binder-parent.py"], "whole original actual206 binder inverse")
    records = json.loads(inputs["resource-template-derivations.json"])
    need(set(records) == {"patch_adapter1173.template.py", "prepare_resources1173.template.py"},
         "both complete previously controlled helper derivations")
    for name, record in records.items():
        changed = inputs[name].decode()
        need(sha(inputs[name]) == record["after_sha256"]
             and sha(inputs[record["original"]]) == record["before_sha256"], "entire source derivation endpoints")
        for edit in reversed(record["edits"]):
            need(changed.count(edit["after"]) == edit["count"], "one complete template inverse anchor")
            changed = changed.replace(edit["after"], edit["before"], edit["count"])
        need(changed.encode() == inputs[record["original"]], "all original template bytes recovered")
    marker = load(HERE / "marker_proof1173.template.py", inputs["marker_proof1173.template.py"],
                  "original35_activation1173_resource_template")
    need(marker.SOURCE == SOURCE and marker.CANONICAL == CANONICAL
         and marker.IMAGE == "__ACTUAL1173_IMAGE_REQUIRED__", "exact unbound actual1173 marker basis")
    return marker, contract, raw, inputs

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-template-contract-sha256", required=True)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--expected-base-preparation-sha256", required=True)
    parser.add_argument("--expected-native-sha256", required=True)
    parser.add_argument("--cold-terminal", type=Path, required=True)
    parser.add_argument("--expected-cold-terminal-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3,12) and "torch" not in sys.modules,
         "isolated unoptimized CPython3.12 -I -S -B without Torch")
    template, own, own_raw, own_inputs = source_contract(args.expected_template_contract_sha256)
    for value in (args.expected_native_sha256, args.expected_base_preparation_sha256,
                  args.expected_cold_terminal_sha256):
        digest(value)
    terminal_raw = read(args.cold_terminal.resolve(strict=True), args.expected_cold_terminal_sha256)
    terminal = require_terminal(json.loads(terminal_raw))
    prepared = args.prepared.resolve(strict=True)
    need(not prepared.is_relative_to(ROOT), "independent actual baseline")
    for name in ("resource-preparation.json", "f64-successor-preparation.json", "unified-preparation.json"):
        need(not (prepared / name).exists(), "bind exact baseline before any source extension: " + name)
    output = args.output.absolute()
    need(output.parent == ROOT / "tools/current_runtime" and output.resolve() == output
         and not output.exists(), "one new sibling module, without overwriting any frozen source")
    native = args.expected_native_sha256
    common_path = ROOT / "tools/current_runtime/successor_admission/profile.py"
    common = load(common_path, read(common_path, PROFILE), "resource1173_fixed_inputs")
    inputs = common.Inputs()
    inputs.bind(Path(__file__).resolve(), own["inputs"]["bind.py"])
    inputs.bind(HERE / "template-contract.json", args.expected_template_contract_sha256)
    for name, raw in own_inputs.items():
        inputs.bind(HERE / name, sha(raw))
    inputs.bind(args.cold_terminal.resolve(strict=True), args.expected_cold_terminal_sha256)
    base_raw = inputs.bind(prepared / "preparation.json", args.expected_base_preparation_sha256)
    base = json.loads(base_raw)
    require_preparation(base, native, template.SOURCE)
    repository = prepared / "candidate"
    current = repository / "tools/current_runtime/successor_admission"
    config_raw = inputs.bind(current / "run-config.json")
    config = json.loads(config_raw)
    runtime_path = current / "runtime.py"
    runtime_raw = inputs.bind(runtime_path, config["runtime_implementation_sha256"])
    runtime = load(runtime_path, runtime_raw, "resource1173_complete_actual_runtime")
    profile = runtime.profile(inputs.bind)
    need(profile["source_sha256"] == template.SOURCE and profile["native_sha256"] == native
         and profile["functions"] == 1217 and profile["units"] == 24, "exact actual profile")
    need(sha(encoded(profile)) == base["profile_sha256"], "whole baseline profile identity")
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    actual = runtime.actual_source(inputs.bind)
    canonical, whole_source_inverse = runtime.restore_canonical(actual, inputs.bind)
    need(sha(actual) == template.SOURCE and sha(canonical) == CANONICAL, "whole actual1173 to original800")
    chain_path = args.cold_terminal.resolve(strict=True).parent / "chain.json"
    chain = json.loads(inputs.bind(chain_path))
    need(chain["status"] == "PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY"
         and chain["source_sha256"] == template.SOURCE and chain["project_sha256"] == PROJECT
         and chain["source_contract_sha256"] == CONTRACT and chain["native_sha256"] == native
         and chain["build_sha256"] == [profile["build_sha256"], profile["second_build_sha256"]],
         "the successful unique chain is this exact pair and actual image")
    derivation_raw = inputs.bind(current / "derivations.json", base["derivations_sha256"])
    records = json.loads(derivation_raw)
    need(config["derivations_sha256"] == sha(derivation_raw), "same complete206 derivation set")
    old_pins, new_pins = base["original_files_sha256"], base["derived_files_sha256"]
    need(len(old_pins) == len(new_pins) == 206 and set(old_pins) == set(new_pins),
         "all206 physically prepared originals and successors")
    originals = {relative: inputs.bind(prepared / "original" / relative, pin)
                 for relative, pin in old_pins.items()}
    derived = {relative: inputs.bind(repository / relative, new_pins[relative]) for relative in originals}
    original_preparer_path = ROOT / "tools/current_runtime/canonical972_admission/metadata/prepare.py"
    original_preparer = load(original_preparer_path, inputs.bind(original_preparer_path, PREPARER),
                            "resource1173_original_all206_inverse")
    original_preparer.verify_derivations(originals, derived, records)
    rewrite_path = ROOT / "tools/current_runtime/canonical972_admission/metadata/rewrite.py"
    rewrite = load(rewrite_path, inputs.bind(rewrite_path, REWRITE), "resource1173_exact_frozen_rewrite")
    pair_path = chain_path.parent / "two-cold/report.json"
    pair = json.loads(inputs.bind(pair_path, chain["pair_report_sha256"]))
    need(pair["status"] == "PASS_TWO_COLD_BUILDS_ONLY" and pair["source_sha256"] == SOURCE
         and pair["functions"] == 1217 and pair["units"] == 24 and pair["objects_reused"] is False
         and pair["native_sha256"] == native and pair["build_sha256"] == chain["build_sha256"],
         "same complete pair without reusing source preflight objects")
    builds = [chain_path.parent / "two-cold" / ("native-" + str(index)) for index in (1,2)]
    need(pair["cold_directories"] == list(map(str, builds))
         and profile["build_directory"] == str(builds[0]), "both actual declared build directories")
    for directory, build_pin in zip(builds, pair["build_sha256"], strict=True):
        inputs.bind(directory / "build.json", build_pin)
        inputs.bind(directory / "runtime.hepta", SOURCE)
        inputs.bind(directory / "heptatorch", native)
    source_controls = json.loads(inputs.bind(chain_path.parent / "two-cold/source-controls.json",
                                            chain["source_controls_sha256"]))
    need(type(COLD_VARIANTS) is int and COLD_VARIANTS > 0 and type(COLD_REFUSALS) is int
         and COLD_REFUSALS == 2*COLD_VARIANTS,"actual frozen common cold control population must be explicitly bound")
    need(source_controls["status"] == "PASS_SOURCE_CONTROLS_ONLY"
         and source_controls["corrupted_candidates"] == COLD_VARIANTS and source_controls["production_refusals"] == COLD_REFUSALS
         and source_controls["inherited111_executions"] == 1, "the complete final861 refusal set")
    actual_functions, historical_functions = template.functions(actual), template.functions(canonical)
    composition = template.verify_source(actual_functions, historical_functions)
    original_map = {
        "original-marker_proof.py": ROOT / "tools/current_runtime/successor_resource_allocation/marker_proof.py",
        "original-patch_adapter.py": ROOT / "tools/current_runtime/successor_resource_allocation/patch_adapter.py",
        "original-prepare.py": ROOT / "tools/current_runtime/successor_resource_allocation/prepare.py",
        "original-owner-state.py": ROOT / "tests/differentiable_view_preserve_resource_review/owner_state.py",
        "binder-parent.py": ROOT / "tools/current_runtime/original35_activation1173_dtype/bind.py",
    }
    for name, path in original_map.items():
        need(inputs.bind(path, sha(own_inputs[name])) == own_inputs[name], "whole original physical helper: " + name)
    adapter = derived[ADAPTER]
    need(records["files"][ADAPTER]["derived_sha256"] == sha(adapter), "full admitted actual predecessor adapter")
    restored, adapter_inverse = runtime.restore_observer(ADAPTER, adapter, inputs.bind)
    need(restored == originals[ADAPTER] and adapter_inverse["whole_file_inverse_exact"],
         "all original adapter bytes retained before new admission")
    rendered = {}
    source_proofs = {}
    rendered["marker_proof.py"], source_proofs["marker_proof.py"] = exact_binding(
        own_inputs["marker_proof1173.template.py"], "__ACTUAL1173_IMAGE_REQUIRED__", native)
    rendered["patch_adapter.py"], source_proofs["patch_adapter.py"] = exact_binding(
        own_inputs["patch_adapter1173.template.py"], "__ACTUAL1173_BASE_ADAPTER_REQUIRED__", sha(adapter))
    rendered["prepare.py"] = own_inputs["prepare_resources1173.template.py"]
    for name in ("source_controls.py", "marker_controls.py", "physical_controls.py"):
        rendered[name] = own_inputs[name]
    marker = load(output / "marker_proof.py", rendered["marker_proof.py"], "resource1173_bound_marker")
    patcher = load(output / "patch_adapter.py", rendered["patch_adapter.py"], "resource1173_bound_adapter_patcher")
    need(marker.IMAGE == native and marker.SOURCE == SOURCE and patcher.BASE_ADAPTER == sha(adapter),
         "only the actual complete predecessor and native identities are admitted")
    changed_adapter, adapter_stage = patcher.derive(adapter, sha(rendered["marker_proof.py"]), rewrite)
    # The patcher is exercised on the actual full baseline before any helper is
    # written. No mutated observer or altered native case is executed here.
    old = load(output / "source_controls.py", rendered["source_controls.py"], "resource1173_original_controls")
    extra = load(output / "marker_controls.py", rendered["marker_controls.py"], "resource1173_extra_controls")
    physical = load(output / "physical_controls.py", rendered["physical_controls.py"], "resource1173_physical_controls")
    original_controls = old.run(marker, actual_functions[marker.ALIAS], historical_functions[marker.ALIAS])
    added_controls = extra.run(marker, actual_functions, historical_functions)
    physical_controls = physical.run(marker, own_inputs["original-owner-state.py"])
    need(len(original_controls["controls"]) == 10 and added_controls["refusal_count"] == 52
         and physical_controls["refusal_count"] == 32, "all unchanged10 and added52/32 refusals")
    source_definition = dict(schema="heptatorch.successor.resource7-source-contract.v1",
        inputs={name: sha(raw) for name, raw in rendered.items()}, source_sha256=SOURCE,
        native_sha256=native, functions=1217, units=24, base_adapter_sha256=sha(adapter),
        base_preparation_sha256=args.expected_base_preparation_sha256,
        cold_terminal_sha256=args.expected_cold_terminal_sha256,
        template_contract_sha256=args.expected_template_contract_sha256,
        original_cases=7, native_execution_performed=False, full_pytorch_rewrite_complete=False)
    rendered["source-contract.json"] = encoded(source_definition)
    inputs.recheck()
    need(not any(k == "torch" or k.startswith("torch.") for k in sys.modules), "no reference execution")
    need(not any((prepared / name).exists() for name in
                 ("resource-preparation.json", "f64-successor-preparation.json", "unified-preparation.json")),
         "same unextended actual baseline after all read-only binding")
    output.mkdir()
    for name, raw in rendered.items():
        with (output / name).open("xb") as stream:
            stream.write(raw)
    original_dir = output / "original-inputs"
    original_dir.mkdir()
    for name, raw in own_inputs.items():
        with (original_dir / name).open("xb") as stream:
            stream.write(raw)
    result = dict(schema="heptatorch.original35.activation1173.resource-source-binding.v1",
        status="PASS_ACTUAL206_BASELINE_AND_COMPLETE_RESOURCE_SOURCE_BINDING_ONLY",
        source_sha256=SOURCE, project_sha256=PROJECT, source_contract_sha256=CONTRACT,
        native_sha256=native, functions=1217, units=24, base_adapter_sha256=sha(adapter),
        base_preparation_sha256=args.expected_base_preparation_sha256,
        cold_terminal_sha256=args.expected_cold_terminal_sha256, cold_job_id=COLD_JOB,
        template_contract_sha256=args.expected_template_contract_sha256,
        prepared=str(prepared), output=str(output), original_files_verified=206,
        actual_profile=profile, complete_actual_source_inverse=whole_source_inverse,
        complete_marker_source_composition=composition, source_inverses=source_proofs,
        actual_predecessor_adapter_inverse=adapter_inverse,
        actual_predecessor_patcher_preflight=dict(derived_sha256=sha(changed_adapter), proof=adapter_stage),
        original_controls=original_controls, additional_controls=added_controls,
        complete_owner_controls=physical_controls, original_resource_budgets_or_numeric_predicates_modified=False,
        outputs={name: dict(bytes=len(raw), sha256=sha(raw)) for name, raw in rendered.items()},
        inputs=inputs.records, native_executed=False, Torch_executed=False,
        baseline_modified=False, numerical_qualification_transferred=False,
        next_steps=["bind dtype helpers before extending this same baseline",
                    "execute declared resource source extension",
                    "exact original87 F64 source extension and unified source seal",
                    "all33 source gates then actual F64 and all35 native plus physical readback"])
    with (output / "binding.json").open("xb") as stream:
        stream.write(encoded(result))
    print(json.dumps({key: result[key] for key in ("status", "source_sha256", "native_sha256",
        "original_files_verified", "output")}, sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
