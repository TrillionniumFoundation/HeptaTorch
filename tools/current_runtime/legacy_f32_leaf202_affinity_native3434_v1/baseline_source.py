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


def bind(admission, base, contract):
    fixed = common.bind_inputs(base, contract)
    inputs = common.Inputs()
    directory = admission / "complete-source"
    result_raw = inputs.read(directory / "result.json")
    result = decode(result_raw)
    need(result["status"] == "PASS_ACTUAL_PYTHON3434_COMPOSITION_AND62_UNIT_SOURCE_PARTITION"
         and result["source"] == common.SOURCE and result["source_functions"] == 3434
         and result["complete_fixed_inputs"] == 24 and result["all_complete_inputs_unchanged"] is True
         and result["original_Python_executed"] is True
         and result["all3434_original_block_SSA_and_call_gates_executed"] is True
         and result["original_object_limit"] == 64
         and result["total_native_defined_functions"] == 3462 and result["global_exports"] == 3445
         and result["native_executed"] is False and result["native_or_numerical_qualification"] is False,
         "actual complete current3434 production Python source proof")
    inputs.read(directory / "composed.hepta", common.SOURCE)
    partition_raw = inputs.read(directory / "packed62/partition.json")
    partition = decode(partition_raw)
    need(result["actual62_partition"]["complete_original_report"] == partition,
         "complete original partition report retained inside the actual source proof")
    independent = decode(inputs.read(directory / "independent-source-check/build.json"))
    need(independent == result["independent_source_check"]["complete_original_report"]
         and independent["limits"] == contract["source_partition_limits"]
         and independent["profile"] == contract["partition_name"]
         and independent["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and independent["processes"] == [] and independent["units"] == []
         and independent["all_inputs_unchanged"] is True,
         "unchanged independent source builder and every original budget")
    source_fields = {key: partition[key] for key in SOURCE_FIELDS}
    need({key: independent[key] for key in SOURCE_FIELDS} == source_fields,
         "both actual whole-source checkers agree on every original source field")
    proof = dict(source=common.SOURCE, actual_source_result=identity(result_raw),
                 complete_partition=dict(current=dict(complete_original_source_check=source_fields)))
    packed = check_partition(directory / "packed62", contract, proof, directory / "composed.hepta")
    fixed.finish()
    binding = dict(source_result=identity(result_raw), complete_original_partition=packed,
                   complete_source_proof_files=inputs.finish(), fixed_inputs_unchanged=True)
    return proof, binding


def admit(output, base, contract):
    inputs = common.bind_inputs(base, contract)
    old, supervisor = originals(inputs, base, contract)
    directory = output / "processes" / "source"
    directory.mkdir(parents=True, exist_ok=False)
    argv = [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["source_checker_path"])),
            "--repository", str(common.ROOT), "--output", str(output / "complete-source")]
    receipt = supervisor.execute(argv, directory, contract["outer_phase_timeout_seconds"], cwd=base)
    old.check_receipt(receipt, directory)
    need(receipt["argv"] == argv and receipt["timeout_seconds"] == 1800,
         "actual complete Python source invocation under the original supervisor")
    proof, binding = bind(output, base, contract)
    return dict(schema="heptatorch.current3434.actual-source-admission.v1",
                status="PASS_CURRENT3434_SOURCE_ADMISSION_ONLY", source=common.SOURCE,
                functions=3434, units=62, complete_source_proof=proof,
                complete_source_binding=binding, supervised_processes=[receipt],
                complete_fixed_inputs=inputs.finish(), all_fixed_inputs_unchanged=True,
                original_Python_executed=True, compiler_executed=False, linker_executed=False,
                application_executed=False, Torch_executed=False, runtime_qualified=False,
                full_pytorch_rewrite_complete=False, qualification="HOLD")
