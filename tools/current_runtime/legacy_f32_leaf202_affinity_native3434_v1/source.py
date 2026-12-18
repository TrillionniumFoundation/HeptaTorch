"""Bind the actual current3434 Python source gate and its complete original-budget partition."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "b18faa8ca7aee08517f4854a93590800990594999705a79359e87f131ccc1b55":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("public32_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save


ORIGINAL_COLD = "tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py"
SUPERVISOR = "tests/current_runtime_process.py"
SOURCE_FIELDS = ("functions", "blocks", "instructions", "units_planned",
                 "complete_core_bodies_matched", "global_exports", "module_dependencies", "source_sha256")


def originals(inputs, base, contract):
    old = inputs.module(base / ORIGINAL_COLD, "current3434_unchanged_original_cold_checks",
                        contract["base_inputs"][ORIGINAL_COLD])
    supervisor = inputs.module(base / SUPERVISOR, "current3434_unchanged_process_supervisor",
                               contract["base_inputs"][SUPERVISOR])
    return old, supervisor


def check_partition(directory, contract, proof, candidate):
    inputs = common.Inputs()
    plan_path = contract["source_plan_path"]
    plan = decode(inputs.read(common.relative(common.ROOT, plan_path),
                              contract["repository_inputs"][plan_path]))
    need(plan["source"] == common.SOURCE and plan["complete_function_count"] == 3434
         and plan["units_planned"] == 62 and plan["total_native_defined_functions"] == 3462
         and plan["global_exports"] == 3445 and plan["all_core_bodies_matched"] is True,
         "fixed complete62 source plan")
    source = inputs.read(candidate, common.SOURCE)
    need(inputs.read(directory / "runtime.hepta", common.SOURCE) == source,
         "every complete original core byte retained")
    manifest_raw = inputs.read(directory / "manifest.json", plan["manifest_identity"])
    need(manifest_raw == plan["manifest_raw"].encode("ascii")
         and decode(manifest_raw) == plan["manifest"], "whole exact planned manifest")
    partition_raw = inputs.read(directory / "partition.json")
    partition = decode(partition_raw)
    need(partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and partition["functions"] == partition["complete_core_bodies_matched"] == 3434
         and partition["units_planned"] == 62 and partition["global_exports"] == 3445
         and partition["source_sha256"] == common.SOURCE["sha256"]
         and partition["module_dependencies"] == plan["module_dependencies"]
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "actual original complete source/body/import/provider/module-DAG gates")
    wanted = proof["complete_partition"]["current"]["complete_original_source_check"]
    need({key: partition[key] for key in SOURCE_FIELDS} == wanted,
         "every original source acceptance field equals the separately admitted partition")
    need(len(plan["unit_roster"]) == len(plan["manifest"]["units"]) == 62,
         "all original62 complete units")
    for row in plan["unit_roster"]:
        inputs.read(common.relative(directory, row["path"]), row["source"])
    return dict(manifest=identity(manifest_raw), partition=identity(partition_raw),
                complete_files=inputs.finish())


def baseline_contract(contract):
    result = dict(contract)
    for key in ("source_plan_path", "partitioner_path", "partition_name", "partition_prefix"):
        result[key] = contract["baseline_" + key]
    return result


def baseline_module(inputs, contract):
    return inputs.module(HERE / "baseline_source.py", "current3434_complete_original_first_fit",
                         contract["local_inputs"]["baseline_source.py"])


def bind(admission, base, contract):
    inputs = common.bind_inputs(base, contract)
    baseline = baseline_module(inputs, contract)
    original_proof, original_binding = baseline.bind(admission, base, baseline_contract(contract))
    baseline_raw = inputs.read(admission / "baseline-first-fit-result.json")
    baseline_report = decode(baseline_raw)
    need(baseline_report["status"] == "PASS_CURRENT3434_SOURCE_ADMISSION_ONLY"
         and baseline_report["source"] == common.SOURCE
         and baseline_report["functions"] == 3434 and baseline_report["units"] == 62
         and baseline_report["complete_source_proof"] == original_proof
         and baseline_report["complete_source_binding"] == original_binding
         and baseline_report["original_Python_executed"] is True
         and baseline_report["compiler_executed"] is False
         and baseline_report["linker_executed"] is False
         and baseline_report["application_executed"] is False
         and baseline_report["Torch_executed"] is False
         and baseline_report["runtime_qualified"] is False,
         "entire original3434 composition, original65 refusal and first-fit acceptance retained")
    directory = admission / "affinity62"
    partition_raw = inputs.read(directory / "partition.json")
    partition = decode(partition_raw)
    need(partition["frozen_complete_plan"] == contract["repository_inputs"][contract["source_plan_path"]]
         and partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and partition["complete_source_call_sites"] == 38626
         and partition["predicted_external_source_call_sites"] == 32057
         and partition["actual_ELF_relocation_rows_received"] is False,
         "actual full fixed-mapping emission and all source call counts")
    independent_raw = inputs.read(admission / "affinity-independent/build.json")
    independent = decode(independent_raw)
    source_fields = {key: partition[key] for key in SOURCE_FIELDS}
    need(independent["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and independent["limits"] == contract["source_partition_limits"]
         and independent["profile"] == contract["partition_name"]
         and independent["processes"] == [] and independent["units"] == []
         and independent["all_inputs_unchanged"] is True
         and independent["result_executable_executed"] is False
         and independent["torch_executed"] is False
         and {key: independent[key] for key in SOURCE_FIELDS} == source_fields,
         "unchanged independent full source builder agrees on every affinity source field")
    proof = dict(source=common.SOURCE,
        actual_source_result=original_proof["actual_source_result"],
        complete_original_first_fit_proof=original_proof,
        complete_partition=dict(current=dict(complete_original_source_check=source_fields)),
        complete_frozen_plan=partition["frozen_complete_plan"],
        complete_affinity_partition_report=identity(partition_raw),
        complete_affinity_independent_report=identity(independent_raw),
        source_call_sites=38626, predicted_external_source_call_sites=32057,
        actual_ELF_relocations_received=False)
    packed = check_partition(directory, contract, proof, admission / "complete-source/composed.hepta")
    binding = dict(complete_original_first_fit_result=identity(baseline_raw),
        complete_original_first_fit_binding=original_binding,
        complete_affinity_partition=packed,
        complete_affinity_independent_report=identity(independent_raw),
        complete_source_proof_files=inputs.finish(), fixed_inputs_unchanged=True)
    return proof, binding


def admit(output, base, contract):
    inputs = common.bind_inputs(base, contract)
    baseline = baseline_module(inputs, contract)
    original_result = baseline.admit(output, base, baseline_contract(contract))
    save(output / "baseline-first-fit-result.json", original_result)
    old, supervisor = originals(inputs, base, contract)
    commands = (
        ("affinity-partition", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["partitioner_path"])),
            "--runtime", str(output / "complete-source/composed.hepta"),
            "--rng", str(common.relative(common.ROOT, contract["rng_path"])),
            "--owners", str(common.relative(common.ROOT, contract["owners_path"])),
            "--name", contract["partition_name"], "--prefix", contract["partition_prefix"],
            "--output", str(output / "affinity62")]),
        ("affinity-independent", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["affinity_builder_path"])),
            "--manifest", str(output / "affinity62/manifest.json"),
            "--source-root", str(output / "affinity62"), "--check-only",
            "--output", str(output / "affinity-independent")]),
    )
    receipts = list(original_result["supervised_processes"])
    for phase, argv in commands:
        directory = output / "processes" / phase
        directory.mkdir(parents=True, exist_ok=False)
        receipt = supervisor.execute(argv, directory, contract["outer_phase_timeout_seconds"], cwd=base)
        old.check_receipt(receipt, directory)
        need(receipt["argv"] == argv and receipt["timeout_seconds"] == 1800,
             "actual fixed affinity source invocation under the unchanged original supervisor")
        receipts.append(receipt)
    proof, binding = bind(output, base, contract)
    return dict(schema="heptatorch.current3434_affinity.actual-source-admission.v1",
        status="PASS_CURRENT3434_AFFINITY_SOURCE_ADMISSION_ONLY", source=common.SOURCE,
        functions=3434, units=62, complete_source_proof=proof, complete_source_binding=binding,
        complete_original_first_fit_result=identity(read(output / "baseline-first-fit-result.json")[0]),
        supervised_processes=receipts, complete_fixed_inputs=inputs.finish(),
        all_fixed_inputs_unchanged=True, original_Python_executed=True,
        frozen_mapping_emitted_and_reparsed=True, compiler_executed=False, linker_executed=False,
        application_executed=False, Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, qualification="HOLD")
