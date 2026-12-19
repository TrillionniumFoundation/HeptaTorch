"""Admit exact Bool and ordinary57 composition after the complete original3434 gate."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "7c029d0dc8f543de8640f73687a7a0e413b7a6aa74b37ec20aed4494a9d2c22c":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("bool3435_complete_common")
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
    old = inputs.module(base / ORIGINAL_COLD, "bool3435_unchanged_original_cold_checks",
                        contract["base_inputs"][ORIGINAL_COLD])
    supervisor = inputs.module(base / SUPERVISOR, "bool3435_unchanged_process_supervisor",
                               contract["base_inputs"][SUPERVISOR])
    return old, supervisor


def original_parent(inputs, contract):
    prefix = contract["original3434_gate_namespace"]
    path = prefix + "/source.py"
    module = inputs.module(common.relative(common.ROOT, path), "bool3435_complete_original3434_source",
                           contract["repository_inputs"][path])
    contract_path = prefix + "/contract.json"
    raw = inputs.read(common.relative(common.ROOT, contract_path),
                      contract["repository_inputs"][contract_path])
    value = decode(raw)
    need(value["candidate"] == contract["parent"] and value["functions"] == 3434
         and value["units"] == 62 and value["cold_builds"] == 2,
         "unchanged original parent gate, never new-image qualification")
    return module, value


def check_partition(directory, contract, proof, candidate):
    inputs = common.Inputs()
    plan_path = contract["source_plan_path"]
    plan = decode(inputs.read(common.relative(common.ROOT, plan_path), contract["repository_inputs"][plan_path]))
    need(plan["source"] == common.SOURCE and plan["complete_function_count"] == 3435
         and plan["units_planned"] == 62 and plan["total_native_defined_functions"] == 3463
         and plan["global_exports"] == 3446 and plan["all_core_bodies_matched"] is True,
         "fixed complete3435 sixty-two-unit plan")
    source = inputs.read(candidate, common.SOURCE)
    need(inputs.read(directory / "runtime.hepta", common.SOURCE) == source, "all candidate core bytes retained")
    manifest_raw = inputs.read(directory / "manifest.json", plan["manifest_identity"])
    need(manifest_raw == plan["manifest_raw"].encode("ascii") and decode(manifest_raw) == plan["manifest"],
         "complete emitted original-format manifest equals the frozen plan")
    partition_raw = inputs.read(directory / "partition.json")
    partition = decode(partition_raw)
    need(partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and partition["functions"] == partition["complete_core_bodies_matched"] == 3435
         and partition["units_planned"] == 62 and partition["global_exports"] == 3446
         and partition["source_sha256"] == common.SOURCE["sha256"]
         and partition["module_dependencies"] == plan["module_dependencies"]
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "all original complete body/import/provider/module-DAG predicates")
    need(partition["frozen_complete_plan"] == contract["repository_inputs"][plan_path]
         and partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and partition["complete_source_call_sites"] == 38629
         and partition["predicted_external_source_call_sites"] == 32060
         and partition["actual_ELF_relocation_rows_received"] is False,
         "complete actual3435 source emission and unchanged relocation prediction bound")
    wanted = proof["complete_partition"]["current"]["complete_original_source_check"]
    need({key: partition[key] for key in SOURCE_FIELDS} == wanted, "all admitted source acceptance fields")
    need(len(plan["unit_roster"]) == len(plan["manifest"]["units"]) == 62, "all complete original-budget units")
    for row in plan["unit_roster"]:
        inputs.read(common.relative(directory, row["path"]), row["source"])
    return dict(manifest=identity(manifest_raw), partition=identity(partition_raw), complete_files=inputs.finish())


def bind(admission, base, contract):
    inputs = common.bind_inputs(base, contract)
    parent, parent_contract = original_parent(inputs, contract)
    original_proof, original_binding = parent.bind(admission / "original3434", base, parent_contract)
    parent_raw = inputs.read(admission / "original3434/result.json")
    parent_result = decode(parent_raw)
    need(parent_result["status"] == "PASS_CURRENT3434_AFFINITY_SOURCE_ADMISSION_ONLY"
         and parent_result["source"] == contract["parent"]
         and parent_result["complete_source_proof"] == original_proof
         and parent_result["complete_source_binding"] == original_binding
         and all(parent_result[key] is False for key in (
             "compiler_executed", "linker_executed", "application_executed", "Torch_executed", "runtime_qualified")),
         "complete independent original3434 source-only parent admission")
    source = inputs.read(admission / "complete-source/composed.hepta", common.SOURCE)
    need(inputs.read(admission / "bool-composition/aggregate.hepta", common.SOURCE) == source,
         "entire strict composition is the actual native input")
    lock_path = contract["composer_namespace"] + "/source-lock.json"
    lock = decode(inputs.read(common.relative(common.ROOT, lock_path), contract["repository_inputs"][lock_path]))
    composition_raw = inputs.read(admission / "bool-composition/source-admission.json")
    composition = decode(composition_raw)
    need(composition["status"] == "PASS_COMPLETE_BOOL_ORDINARY57_COMPOSITION"
         and composition["source"] == common.SOURCE and composition["parent"] == contract["parent"]
         and composition["functions"] == 3435 and composition["unchanged_original_functions"] == 3432
         and composition["changed_original_functions"] == ["rankn_i64_unary_tensor", "backward_command"]
         and composition["added_functions"] == ["rankn_bool_bitwise_not_previous_unary_tensor"]
         and composition["complete_dependency_closure"] == lock["complete_dependency_closure"]
         and composition["original_validated_callers"] == ["rankn_i64_unary_command"]
         and composition["complete_parent_inverse"] is True
         and composition["complete_old_I64_declaration_inverse"] is True
         and composition["bool_parent"] == contract["bool_parent"]
         and composition["complete_Bool_parent_inverse"] is True
         and composition["complete_original_ABIs_preserved"] is True
         and composition["disjoint_feature_order_commutes"] is True
         and composition["ordinary57_original"] == lock["ordinary57_original"]
         and composition["ordinary57_candidate"] == lock["ordinary57_candidate"]
         and composition["retained3438_combined"] is False
         and composition["all22_qualified"] is False
         and all(composition[key] is False for key in (
             "original3434_source_modified", "native_executed", "Torch_executed", "runtime_qualified",
             "other_image_qualification_transferred", "full_pytorch_rewrite_complete")),
         "whole original3434 inverse and exact Bool/I64 dispatch composition")
    partition_raw = inputs.read(admission / "affinity62/partition.json")
    partition = decode(partition_raw)
    source_fields = {key: partition[key] for key in SOURCE_FIELDS}
    independent_raw = inputs.read(admission / "affinity-independent/build.json")
    independent = decode(independent_raw)
    need(independent["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and independent["limits"] == contract["source_partition_limits"]
         and independent["profile"] == contract["partition_name"]
         and independent["processes"] == [] and independent["units"] == []
         and independent["all_inputs_unchanged"] is True
         and independent["result_executable_executed"] is False and independent["torch_executed"] is False
         and {key: independent[key] for key in SOURCE_FIELDS} == source_fields,
         "whole unchanged independent source builder agrees on all emitted3435 fields")
    proof = dict(source=common.SOURCE, parent=contract["parent"],
        actual_source_result=dict(identity=identity(composition_raw), complete_result=composition),
        complete_original3434_source_proof=original_proof,
        complete_partition=dict(current=dict(complete_original_source_check=source_fields)),
        complete_frozen_plan=partition["frozen_complete_plan"],
        complete_affinity_partition_report=identity(partition_raw),
        complete_affinity_independent_report=identity(independent_raw),
        source_call_sites=38629, predicted_external_source_call_sites=32060, actual_ELF_relocations_received=False)
    packed = check_partition(admission / "affinity62", contract, proof, admission / "complete-source/composed.hepta")
    binding = dict(complete_original3434_source_result=identity(parent_raw),
        complete_original3434_source_binding=original_binding,
        complete_bool_composition=identity(composition_raw), complete_affinity_partition=packed,
        complete_affinity_independent_report=identity(independent_raw),
        complete_source_proof_files=inputs.finish(), fixed_inputs_unchanged=True)
    return proof, binding


def admit(output, base, contract):
    inputs = common.bind_inputs(base, contract)
    parent, parent_contract = original_parent(inputs, contract)
    parent_output = output / "original3434"
    parent_output.mkdir(parents=True, exist_ok=False)
    original_result = parent.admit(parent_output, base, parent_contract)
    save(parent_output / "result.json", original_result)
    old, supervisor = originals(inputs, base, contract)
    commands = (
        ("bool-compose", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["composer_namespace"] + "/compose.py")),
            "--parent", str(parent_output / "complete-source/composed.hepta"),
            "--expected-parent-sha256", contract["parent"]["sha256"],
            "--output", str(output / "bool-composition")]),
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
             "exact fixed source invocation and unchanged supervisor budget")
        receipts.append(receipt)
        if phase == "bool-compose":
            raw = inputs.read(output / "bool-composition/aggregate.hepta", common.SOURCE)
            common.write_new(output / "complete-source/composed.hepta", raw)
    proof, binding = bind(output, base, contract)
    return dict(schema="heptatorch.boolordinary57_3435_affinity.actual-source-admission.v1",
        status="PASS_BOOL_ORDINARY57_3435_AFFINITY_SOURCE_ADMISSION_ONLY", source=common.SOURCE,
        functions=3435, units=62, complete_source_proof=proof, complete_source_binding=binding,
        supervised_processes=receipts, complete_fixed_inputs=inputs.finish(),
        all_fixed_inputs_unchanged=True, original_Python_executed=True,
        frozen_mapping_emitted_and_reparsed=True, compiler_executed=False, linker_executed=False,
        application_executed=False, Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, qualification="HOLD")
