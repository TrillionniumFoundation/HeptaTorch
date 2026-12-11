#!/usr/bin/env python3
"""Bind original35 dtype observer templates to a physically admitted fresh1173 baseline.

This command only creates a new sibling source module. It never starts native,
Torch, a compiler, the baseline preparer, or an execution coordinator.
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
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
TEMPLATE_KEYS = frozenset(("schema", "inputs", "original_inputs", "candidate_source_sha256",
    "candidate_project_sha256", "candidate_contract_sha256", "candidate_functions",
    "candidate_units", "candidate_native_sha256", "baseline_preparation_sha256",
    "native_executed", "numerical_qualification_transferred"))

def need(value, message):
    if not value:
        raise ValueError("original35 activation1173 dtype binding: " + message)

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

def source_contract(expected):
    raw = read(HERE / "template-contract.json", expected)
    contract = json.loads(raw)
    need(set(contract) == TEMPLATE_KEYS and contract["schema"] == "heptatorch.original35.common1217.dtype-template.v1",
         "exact template schema and fields")
    need(contract["candidate_functions"] == 1217 and contract["candidate_units"] == 24
         and contract["candidate_native_sha256"] is None and contract["baseline_preparation_sha256"] is None
         and contract["native_executed"] is False and contract["numerical_qualification_transferred"] is False,
         "unbound templates carry no image, baseline identity, or numerical credit")
    inputs = {}
    for name, pin in contract["inputs"].items():
        need(Path(name).name == name, "only exact owned source files")
        inputs[name] = read(HERE / name, pin)
    need(set(inputs) == {"templates.py", "bind.py", "source_controls.py", "README.md"},
         "the whole fixed template implementation")
    template = load(HERE / "templates.py", inputs["templates.py"], "original35_activation1173_templates")
    need(contract["original_inputs"] == template.ORIGINALS
         and contract["candidate_source_sha256"] == template.SOURCE
         and contract["candidate_project_sha256"] == template.PROJECT
         and contract["candidate_contract_sha256"] == template.CONTRACT,
         "whole fixed source basis and all ten original helper identities")
    return template, contract, raw, inputs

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
        template.digest(value)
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
    common = load(common_path, read(common_path, PROFILE), "dtype1173_fixed_inputs")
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
    runtime = load(runtime_path, runtime_raw, "dtype1173_complete_actual_runtime")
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
         and chain["source_sha256"] == template.SOURCE and chain["project_sha256"] == template.PROJECT
         and chain["source_contract_sha256"] == template.CONTRACT and chain["native_sha256"] == native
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
                            "dtype1173_original_all206_inverse")
    original_preparer.verify_derivations(originals, derived, records)
    rewrite_path = ROOT / "tools/current_runtime/canonical972_admission/metadata/rewrite.py"
    rewrite = load(rewrite_path, inputs.bind(rewrite_path, REWRITE), "dtype1173_exact_frozen_rewrite")
    template_inputs = {name: inputs.bind(ROOT / "tools/current_runtime/successor_dtype_observers" / name, pin)
                       for name, pin in template.ORIGINALS.items()}
    observer_pins = {relative: sha(derived[relative]) for relative in template.OLD_OBSERVERS}
    for relative, pin in observer_pins.items():
        need(records["files"][relative]["derived_sha256"] == pin, "entire candidate observer and whole derivation")
        restored, proof = runtime.restore_observer(relative, derived[relative], inputs.bind)
        need(restored == originals[relative] and proof["whole_file_inverse_exact"], "actual predecessor observer inverse")
    binding = dict(native_sha256=native, observer_sha256=observer_pins, module_name=output.name)
    rendered, source_proofs = template.render(template_inputs, binding)
    template_proof = template.verify_render(template_inputs, binding, rendered, source_proofs)
    # Exercise both original patchers on the real admitted predecessor bytes
    # before any generated helper source becomes available to execution.
    patcher = load(output / "patch_f64.py", rendered["patch_f64.py"], "dtype1173_exact_f64_patcher")
    coordinator = load(output / "patch_original35.py", rendered["patch_original35.py"], "dtype1173_exact35_patcher")
    preflight = {}
    for relative in patcher.PINS:
        changed, proof = patcher.derive(relative, derived[relative], rewrite)
        preflight[relative] = dict(derived_sha256=sha(changed), proof=proof)
    changed, proof = coordinator.derive(derived[coordinator.RELATIVE], rewrite)
    preflight[coordinator.RELATIVE] = dict(derived_sha256=sha(changed), proof=proof)
    inputs.recheck()
    need(not any(k == "torch" or k.startswith("torch.") for k in sys.modules), "no reference execution")
    output.mkdir()
    for name, raw in rendered.items():
        with (output / name).open("xb") as stream:
            stream.write(raw)
    original_dir = output / "original-inputs"
    original_dir.mkdir()
    for name, raw in template_inputs.items():
        with (original_dir / name).open("xb") as stream:
            stream.write(raw)
    result = dict(schema="heptatorch.original35.activation1173.dtype-source-binding.v1",
        status="PASS_ACTUAL206_BASELINE_AND_ALL10_WHOLE_SOURCE_INVERSES_ONLY",
        source_sha256=template.SOURCE, project_sha256=template.PROJECT,
        source_contract_sha256=template.CONTRACT, native_sha256=native, functions=1217, units=24,
        base_preparation_sha256=args.expected_base_preparation_sha256,
        cold_terminal_sha256=args.expected_cold_terminal_sha256, cold_job_id=COLD_JOB,
        template_contract_sha256=args.expected_template_contract_sha256,
        prepared=str(prepared), output=str(output), binding=binding,
        original_files_verified=206, actual_profile=profile, source_template_proof=template_proof,
        complete_actual_source_inverse=whole_source_inverse, source_inverses=source_proofs,
        actual_predecessor_patcher_preflight=preflight,
        outputs={name: dict(bytes=len(raw), sha256=sha(raw)) for name,raw in rendered.items()},
        inputs=inputs.records, native_executed=False, Torch_executed=False,
        baseline_modified=False, numerical_qualification_transferred=False,
        next_steps=["prepare unique12570 reference", "root resource source extension",
                    "exact original87 F64 source extension", "unified source seal",
                    "all33 source gates then actual F64 and all35 native plus physical readback"])
    with (output / "binding.json").open("xb") as stream:
        stream.write(encoded(result))
    print(json.dumps({key: result[key] for key in ("status", "source_sha256", "native_sha256",
        "original_files_verified", "output")}, sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
