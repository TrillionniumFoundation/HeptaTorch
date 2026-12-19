"""Admit the exact one-body Int64 graft after the entire retained3439 source gate."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "4b16e5ef375d76e185e396a30e5fd189ed63c24e7a4f117f2d58bc76b4b7c2ff":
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
    prefix = contract["original3439_gate_namespace"]
    path = prefix + "/source.py"
    module = inputs.module(common.relative(common.ROOT, path), "Int643439_complete_original3439_source",
                           contract["repository_inputs"][path])
    contract_path = prefix + "/contract.json"
    raw = inputs.read(common.relative(common.ROOT, contract_path),
                      contract["repository_inputs"][contract_path])
    value = decode(raw)
    need(value["candidate"] == contract["parent"] and value["functions"] == 3439
         and value["units"] == 62 and value["cold_builds"] == 2
         and value["Owner_source"] == contract["Owner_source"],
         "unchanged complete original3439 source gate and same Owner, never new-image qualification")
    return module, value


def check_partition(directory, contract, proof, candidate):
    inputs = common.Inputs()
    plan_path = contract["source_plan_path"]
    plan = decode(inputs.read(common.relative(common.ROOT, plan_path), contract["repository_inputs"][plan_path]))
    need(plan["source"] == common.SOURCE and plan["complete_function_count"] == 3439
         and plan["units_planned"] == 62 and plan["total_native_defined_functions"] == 3467
         and plan["global_exports"] == 3450 and plan["all_core_bodies_matched"] is True,
         "fixed complete3439 sixty-two-unit plan")
    source = inputs.read(candidate, common.SOURCE)
    need(inputs.read(directory / "runtime.hepta", common.SOURCE) == source, "all candidate core bytes retained")
    manifest_raw = inputs.read(directory / "manifest.json", plan["manifest_identity"])
    need(manifest_raw == plan["manifest_raw"].encode("ascii") and decode(manifest_raw) == plan["manifest"],
         "complete emitted original-format manifest equals the frozen plan")
    partition_raw = inputs.read(directory / "partition.json")
    partition = decode(partition_raw)
    need(partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and partition["functions"] == partition["complete_core_bodies_matched"] == 3439
         and partition["units_planned"] == 62 and partition["global_exports"] == 3450
         and partition["source_sha256"] == common.SOURCE["sha256"]
         and partition["module_dependencies"] == plan["module_dependencies"]
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "all original complete body/import/provider/module-DAG predicates")
    need(partition["frozen_complete_plan"] == contract["repository_inputs"][plan_path]
         and partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and partition["complete_source_call_sites"] == 38701
         and partition["predicted_external_source_call_sites"] == 32129
         and partition["actual_ELF_relocation_rows_received"] is False,
         "complete actual3439 source emission and unchanged relocation prediction bound")
    wanted = proof["complete_partition"]["current"]["complete_original_source_check"]
    need({key: partition[key] for key in SOURCE_FIELDS} == wanted, "all admitted source acceptance fields")
    need(len(plan["unit_roster"]) == len(plan["manifest"]["units"]) == 62, "all complete original-budget units")
    for row in plan["unit_roster"]:
        inputs.read(common.relative(directory, row["path"]), row["source"])
    return dict(manifest=identity(manifest_raw), partition=identity(partition_raw), complete_files=inputs.finish())


def bind(admission, base, contract):
    inputs = common.bind_inputs(base, contract)
    parent, parent_contract = original_parent(inputs, contract)
    original_proof, original_binding = parent.bind(admission / "original3439", base, parent_contract)
    parent_raw = inputs.read(admission / "original3439/result.json")
    parent_result = decode(parent_raw)
    need(parent_result["status"] == "PASS_RETAINED_BOOL_ORDINARY57_3439_AFFINITY_SOURCE_ADMISSION_ONLY"
         and parent_result["source"] == contract["parent"]
         and parent_result["complete_source_proof"] == original_proof
         and parent_result["complete_source_binding"] == original_binding
         and all(parent_result[key] is False for key in (
             "compiler_executed", "linker_executed", "application_executed", "Torch_executed", "runtime_qualified")),
         "complete independent original3439 source-only parent admission")
    source = inputs.read(admission / "complete-source/composed.hepta", common.SOURCE)
    need(inputs.read(admission / "int64-composition/aggregate.hepta", common.SOURCE) == source,
         "entire strict composition is the actual native input")
    lock_raw = inputs.read(HERE / "retained-source-lock.json",
                           contract["local_inputs"]["retained-source-lock.json"])
    lock = decode(lock_raw)
    composition_raw = inputs.read(admission / "int64-composition/source-admission.json")
    composition = decode(composition_raw)
    need(composition["status"] == "PASS_COMPLETE_RETAINED_BOOL_ORDINARY57_INT64_3439_COMPOSITION"
         and composition["source"] == common.SOURCE and composition["parent"] == contract["parent"]
         and composition["functions"] == 3439 and composition["unchanged_original_functions"] == 3438
         and composition["added_functions"] == []
         and composition["changed_functions"] == [lock["target"]]
         and composition["target"] == lock["target"] == "ranknmm_restore_v1_previous_argument"
         and composition["target_before"] == lock["target_before"]
         and composition["target_after"] == lock["target_after"]
         and composition["preserved_retained_helper_names"] == lock["helper_names"]
         and composition["complete_helper_identities"] ==
             {name: lock["complete_retained_closure"][name] for name in lock["helper_names"]}
         and composition["complete_retained_dependency_closure"] == lock["complete_retained_closure"]
         and len(composition["complete_retained_dependency_closure"]) == 532
         and lock["target"] not in composition["complete_retained_dependency_closure"]
         and composition["retained_external_helpers"] == lock["retained_external_helpers"]
         and composition["complete_parent_inverse"] is True
         and composition["whole_parent_global_inverse"] is True
         and composition["whole_parent_coordinate_inverse"] is True
         and composition["all_original_function_order_preserved"] is True
         and composition["all_original_function_ABIs_preserved"] is True
         and composition["whole_published_candidate_parts_equal"] is True
         and composition["original_call_DAG_and_arity_checked"] is True
         and composition["original_block_checker_executed"] is True
         and composition["original_ssa_slot_checker_executed"] is True
         and composition["original_ssa_limit"] == 2047
         and composition["complete_core_functions_SSA_checked"] == 3439
         and composition["maximum_core_highest_ssa_slot"] <= 2047
         and set(composition["complete_retained_helper_ssa_slots"]) == set(lock["helper_names"])
         and all(value <= 2047 for value in composition["complete_retained_helper_ssa_slots"].values())
         and composition["complete_target_highest_ssa_slot"] <= 2047
         and composition["original_Owner_source"] == lock["original_Owner"]
         and composition["Owner_source"] == contract["Owner_source"] == lock["Owner"]
         and composition["whole_original_Owner_global_inverse"] is True
         and composition["whole_original_Owner_coordinate_inverse"] is True
         and composition["Owner_defined_functions"] == 10
         and composition["complete_Owner_import_ABIs"] == lock["Owner_imports"]
         and len(composition["complete_Owner_highest_ssa_slots"]) == 10
         and all(value <= 2047 for value in composition["complete_Owner_highest_ssa_slots"].values())
         and composition["Owner_declared_ABIs_preserved"] is True
         and composition["source_lock"] == identity(lock_raw)
         and composition["independent_Int64_argument_patch_included"] is True
         and all(composition[key] is False for key in (
             "HIA_VM_executed", "native_executed", "Torch_executed", "application_executed",
             "runtime_qualified", "other_image_qualification_transferred",
             "full_pytorch_rewrite_complete")),
         "whole3439 parent inverse, sole Int64 body,532 preserved dependencies and literal Owner")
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
         "whole unchanged independent source builder agrees on all emitted3439 fields")
    proof = dict(source=common.SOURCE, parent=contract["parent"], Owner_source=contract["Owner_source"],
        actual_source_result=dict(identity=identity(composition_raw), complete_result=composition),
        complete_original3439_source_proof=original_proof,
        complete_partition=dict(current=dict(complete_original_source_check=source_fields)),
        complete_frozen_plan=partition["frozen_complete_plan"],
        complete_affinity_partition_report=identity(partition_raw),
        complete_affinity_independent_report=identity(independent_raw),
        source_call_sites=38701, predicted_external_source_call_sites=32129, actual_ELF_relocations_received=False)
    packed = check_partition(admission / "affinity62", contract, proof, admission / "complete-source/composed.hepta")
    binding = dict(complete_original3439_source_result=identity(parent_raw),
        complete_original3439_source_binding=original_binding,
        complete_Int64_composition=identity(composition_raw), complete_affinity_partition=packed,
        complete_affinity_independent_report=identity(independent_raw),
        complete_source_proof_files=inputs.finish(), fixed_inputs_unchanged=True)
    return proof, binding


def admit(output, base, contract):
    inputs = common.bind_inputs(base, contract)
    parent, parent_contract = original_parent(inputs, contract)
    parent_output = output / "original3439"
    parent_output.mkdir(parents=True, exist_ok=False)
    original_result = parent.admit(parent_output, base, parent_contract)
    save(parent_output / "result.json", original_result)
    old, supervisor = originals(inputs, base, contract)
    commands = (
        ("int64-compose", [sys.executable, "-I", "-S", "-B", str(HERE / "compose.py"),
            "--parent", str(parent_output / "complete-source/composed.hepta"),
            "--base", str(base), "--output", str(output / "int64-composition")]),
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
        if phase == "int64-compose":
            raw = inputs.read(output / "int64-composition/aggregate.hepta", common.SOURCE)
            common.write_new(output / "complete-source/composed.hepta", raw)
    proof, binding = bind(output, base, contract)
    return dict(schema="heptatorch.retained_boolordinary57_int64_3439_affinity.actual-source-admission.v1",
        status="PASS_RETAINED_BOOL_ORDINARY57_INT64_3439_AFFINITY_SOURCE_ADMISSION_ONLY", source=common.SOURCE,
        functions=3439, units=62, Owner_source=contract["Owner_source"],
        complete_source_proof=proof, complete_source_binding=binding,
        supervised_processes=receipts, complete_fixed_inputs=inputs.finish(),
        all_fixed_inputs_unchanged=True, original_Python_executed=True,
        frozen_mapping_emitted_and_reparsed=True, compiler_executed=False, linker_executed=False,
        application_executed=False, Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, qualification="HOLD")
