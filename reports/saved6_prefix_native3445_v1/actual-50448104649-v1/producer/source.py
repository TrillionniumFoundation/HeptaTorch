"""Admit the exact Saved6 source after the complete unchanged latest3439 source gate."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "45ff9c9aa87c0923528c2416be4f65dd6715658cf220ba0262322ceacf29f8a2":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("saved6_complete_common")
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
    old = inputs.module(base / ORIGINAL_COLD, "saved6_unchanged_original_cold_checks",
                        contract["base_inputs"][ORIGINAL_COLD])
    supervisor = inputs.module(base / SUPERVISOR, "saved6_unchanged_process_supervisor",
                               contract["base_inputs"][SUPERVISOR])
    return old, supervisor


def original_parent(inputs, contract):
    prefix = contract["original3439_gate_namespace"]
    path = prefix + "/source.py"
    module = inputs.module(common.relative(common.ROOT, path), "saved6_complete_original_Int643439_source",
                           contract["repository_inputs"][path])
    contract_path = prefix + "/contract.json"
    raw = inputs.read(common.relative(common.ROOT, contract_path),
                      contract["repository_inputs"][contract_path])
    value = decode(raw)
    need(value["candidate"] == contract["parent"] and value["functions"] == 3439
         and value["units"] == 62 and value["cold_builds"] == 2
         and value["Owner_source"] == contract["parent_Owner_source"],
         "unchanged complete original Int643439 source gate and original Owner")
    return module, value


def strict_source(admission, contract, inputs, create=False):
    prefix = contract["composer_namespace"]
    composer_path = prefix + "/compose.py"
    composer = inputs.module(common.relative(common.ROOT, composer_path), "saved6_exact_literal_composer",
                             contract["repository_inputs"][composer_path])
    lock_path = prefix + "/source-lock.json"
    lock_raw = inputs.read(common.relative(common.ROOT, lock_path),
                           contract["repository_inputs"][lock_path])
    lock = decode(lock_raw)
    parent = inputs.read(admission / "original3439/complete-source/composed.hepta", contract["parent"])
    original_owner = inputs.read(common.relative(common.ROOT, contract["parent_owners_path"]),
                                 contract["parent_Owner_source"])
    source = inputs.read(admission / "complete-source/composed.hepta", common.SOURCE)
    need(inputs.read(admission / "saved6-composition/aggregate.hepta", common.SOURCE) == source,
         "entire actual literal composition is the candidate native input")
    owner = inputs.read(common.relative(common.ROOT, contract["owners_path"]), contract["Owner_source"])
    need(inputs.read(admission / "saved6-composition/owners.hepta", contract["Owner_source"]) == owner,
         "entire actual literal Owner is the candidate native support")
    composition_raw = inputs.read(admission / "saved6-composition/source-admission.json")
    composition = decode(composition_raw)
    regenerated = composer.compose(parent.decode("ascii"), original_owner.decode("ascii"),
                                    common.relative(common.ROOT, prefix))
    need(regenerated["aggregate"].encode("ascii") == source
         and regenerated["Owner"].encode("ascii") == owner
         and regenerated["report"] == composition,
         "complete literal composition, all old bodies and exact Owner edits independently regenerated")
    need(composition["status"] == "PASS_EXACT_SAVED6_PREFIX_LITERAL_SOURCE_COMPOSITION_ONLY"
         and composition["parent"] == contract["parent"] and composition["candidate"] == common.SOURCE
         and composition["parent_functions"] == 3439 and composition["candidate_functions"] == 3445
         and composition["candidate_Owner"] == contract["Owner_source"]
         and composition["whole_global_and_coordinate_source_inverses"] is True
         and len(composition["complete_original_body_checks"]) == 3439
         and len(composition["complete_unchanged_other_Owner_definitions"]) == 9
         and composition["complete_Owner_edits"] == lock["complete_Owner_source_edits"]
         and composition["original_full_parent_and_all_bodies_preserved"] is True
         and all(composition[key] is False for key in (
             "original_Owner_compiler_executed", "HIA_VM_executed", "native_executed", "Torch_executed")),
         "exact complete Saved6 source-only composer outcome")
    index_path = contract["source_index_path"]
    index = decode(inputs.read(common.relative(common.ROOT, index_path),
                               contract["repository_inputs"][index_path]))
    need(index["source"] == common.SOURCE and index["functions"] == 3445
         and index["parent"] == contract["parent"] and index["parts"] == contract["source_parts"],
         "whole published source index and ordered literal parts")
    literal = b"".join(inputs.read(common.relative(common.ROOT, row["path"]),
                                   dict(bytes=row["bytes"], sha256=row["sha256"]))
                       for row in contract["source_parts"])
    need(literal == source, "whole composed source equals every published candidate byte")
    builder_path = contract["affinity_builder_path"]
    builder = inputs.module(common.relative(common.ROOT, builder_path), "saved6_original_budget_parser",
                            contract["repository_inputs"][builder_path])
    need(builder.LIMITS == contract["source_partition_limits"]
         and builder.SUPPORT["owners"] == contract["Owner_source"]["sha256"],
         "all original parser limits and exact candidate Owner pin")
    previous, current = builder.parse_source(parent), builder.parse_source(source)
    need(len(previous["definitions"]) == 3439 and len(current["definitions"]) == 3445
         and list(current["definitions"])[:3439] == list(previous["definitions"]),
         "whole original function order followed by six unique helpers")
    for name, body in previous["definitions"].items():
        need(current["definitions"][name] == body
             and current["signatures"][name] == previous["signatures"][name],
             "whole original body and ABI preserved: " + name)
    helpers = list(lock["helpers"])
    need(list(current["definitions"])[3439:] == helpers and len(helpers) == 6,
         "exact six helper suffix and order")
    checker_paths = contract["basis_checker_paths"]
    checkers = {name: inputs.module(common.relative(common.ROOT, path),
                                    "saved6_original_" + name + "_checker",
                                    contract["repository_inputs"][path])
                for name, path in checker_paths.items()}
    structure, calls, ssa = (checkers[name] for name in ("structure", "calls", "ssa"))
    need(ssa.LIMIT == 2047, "unchanged original per-function SSA slot capacity")
    for name in helpers:
        structure.check_function(name, current["definitions"][name])
        need(identity(current["definitions"][name]) ==
             {key: lock["helpers"][name][key] for key in ("bytes", "sha256")},
             "exact new helper body under the original structural checker: " + name)
    external = calls.check_calls(
        {name: body.decode("ascii") for name, body in previous["definitions"].items()},
        {name: body.decode("ascii") for name, body in current["definitions"].items()})
    core_slots = {name: ssa.highest_slot(body) for name, body in current["definitions"].items()}
    need(all(value <= ssa.LIMIT for value in core_slots.values()),
         "all3445 current functions fit the original SSA capacity")
    parsed_owner = builder.parse_source(owner, unit=True)
    parsed_original_owner = builder.parse_source(original_owner, unit=True)
    need(list(parsed_owner["definitions"]) == list(parsed_original_owner["definitions"])
         and len(parsed_owner["definitions"]) == 10
         and parsed_owner["exports"] == parsed_original_owner["exports"] == ["step", "close"],
         "ten unchanged Owner definition ABIs and two exact public exports")
    owner_slots = {}
    for name, body in parsed_owner["definitions"].items():
        need(parsed_owner["signatures"][name] == parsed_original_owner["signatures"][name],
             "unchanged complete Owner definition signature: " + name)
        structure.check_function(name, body)
        owner_slots[name] = ssa.highest_slot(body)
        need(owner_slots[name] <= ssa.LIMIT, "all Owner definitions fit the original SSA capacity")
    need(len(parsed_original_owner["imports"]) == 20 and len(parsed_owner["imports"]) == 21
         and set(parsed_owner["imports"]) - set(parsed_original_owner["imports"]) == {"saved6prefix_v1_prepare"},
         "all original Owner imports and one exact new helper")
    for name, signature in parsed_owner["imports"].items():
        need(name in current["signatures"] and current["signatures"][name] == signature,
             "entire candidate Owner import matches the actual whole core ABI: " + name)
    for name, signature in parsed_original_owner["imports"].items():
        need(parsed_owner["imports"][name] == signature, "unchanged original Owner import ABI: " + name)
    strict = dict(schema="heptatorch.saved6_prefix3445.original-source-checkers.v1",
        status="PASS_COMPLETE_SAVED6_SOURCE_ORIGINAL_STRUCTURE_CALL_DAG_AND_SSA_ONLY",
        parent=identity(parent), source=identity(source), Owner_source=identity(owner),
        source_lock=identity(lock_raw), literal_composition=identity(composition_raw),
        functions=3445, original_unchanged_functions=3439, added_functions=helpers,
        original_block_checker_executed=True, original_call_DAG_and_arity_checked=True,
        original_ssa_slot_checker_executed=True, original_ssa_limit=2047,
        complete_core_highest_ssa_slots=core_slots, complete_Owner_highest_ssa_slots=owner_slots,
        maximum_core_highest_ssa_slot=max(core_slots.values()), complete_external_calls=external,
        all_original_function_bodies_and_ABIs_preserved=True, whole_published_candidate_parts_equal=True,
        all_original_Owner_definition_ABIs_preserved=True, complete_Owner_import_ABIs=
            {name: [[value.decode("ascii") for value in part] for part in signature]
             for name, signature in parsed_owner["imports"].items()},
        Python_source_composer_executed=True, HIA_VM_executed=False, native_executed=False,
        Torch_executed=False, application_executed=False, runtime_qualified=False,
        qualification="HOLD_PENDING_NEW_NATIVE_AND_PUBLIC_EXECUTION")
    target = admission / "complete-source/strict-source.json"
    if create:
        need(not target.exists(), "new complete strict source report")
        save(target, strict)
    actual = decode(inputs.read(target))
    need(actual == strict, "whole strict source report freshly reproduced")
    return strict, identity(composition_raw)


def check_partition(directory, contract, proof, candidate):
    inputs = common.Inputs()
    plan_path = contract["source_plan_path"]
    plan_raw = inputs.read(common.relative(common.ROOT, plan_path), contract["repository_inputs"][plan_path])
    plan = decode(plan_raw)
    need(plan["source"] == common.SOURCE and plan["complete_function_count"] == 3445
         and plan["units_planned"] == 63 and plan["total_native_defined_functions"] == 3473
         and plan["global_exports"] == 3456 and plan["all_core_bodies_matched"] is True,
         "fixed complete3445 sixty-three-unit plan")
    source = inputs.read(candidate, common.SOURCE)
    need(inputs.read(directory / "runtime.hepta", common.SOURCE) == source, "all candidate core bytes retained")
    manifest_raw = inputs.read(directory / "manifest.json", plan["manifest_identity"])
    need(manifest_raw == plan["manifest_raw"].encode("ascii") and decode(manifest_raw) == plan["manifest"],
         "complete emitted original-format manifest equals the frozen plan")
    partition_raw = inputs.read(directory / "partition.json")
    partition = decode(partition_raw)
    need(partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and partition["functions"] == partition["complete_core_bodies_matched"] == 3445
         and partition["units_planned"] == 63 and partition["global_exports"] == 3456
         and partition["source_sha256"] == common.SOURCE["sha256"]
         and partition["module_dependencies"] == plan["module_dependencies"]
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "all original complete body/import/provider/module-DAG predicates")
    prediction = contract["source_call_prediction"]
    need(plan["source_call_prediction"] == prediction
         and prediction["linker_original_relocation_limit"] == 32768
         and prediction["actual_ELF_rows_received"] is False
         and partition["frozen_complete_plan"] == identity(plan_raw)
         and partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and partition["complete_source_call_sites"] == prediction["all_calls"]
         and partition["predicted_external_source_call_sites"] == prediction["external_calls"]
         and partition["predicted_external_source_call_sites"] < 32768
         and partition["actual_ELF_relocation_rows_received"] is False,
         "complete actual3445 source census and unchanged original linker prediction bound")
    wanted = proof["complete_partition"]["current"]["complete_original_source_check"]
    need({key: partition[key] for key in SOURCE_FIELDS} == wanted, "all admitted source acceptance fields")
    need(len(plan["unit_roster"]) == len(plan["manifest"]["units"]) == 63, "all original-budget units")
    for row in plan["unit_roster"]:
        inputs.read(common.relative(directory, row["path"]), row["source"])
    return dict(manifest=identity(manifest_raw), partition=identity(partition_raw), complete_files=inputs.finish())


def bind(admission, base, contract):
    inputs = common.bind_inputs(base, contract)
    parent, parent_contract = original_parent(inputs, contract)
    original_proof, original_binding = parent.bind(admission / "original3439", base, parent_contract)
    parent_raw = inputs.read(admission / "original3439/result.json")
    parent_result = decode(parent_raw)
    need(parent_result["status"] == "PASS_RETAINED_BOOL_ORDINARY57_INT64_3439_AFFINITY_SOURCE_ADMISSION_ONLY"
         and parent_result["source"] == contract["parent"]
         and parent_result["complete_source_proof"] == original_proof
         and parent_result["complete_source_binding"] == original_binding
         and all(parent_result[key] is False for key in (
             "compiler_executed", "linker_executed", "application_executed", "Torch_executed", "runtime_qualified")),
         "complete unchanged original latest3439 source-only parent admission")
    strict, composition_identity = strict_source(admission, contract, inputs)
    partition_raw = inputs.read(admission / "affinity63/partition.json")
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
         "whole independent original source builder agrees on all emitted3445 fields")
    prediction = contract["source_call_prediction"]
    proof = dict(source=common.SOURCE, parent=contract["parent"], Owner_source=contract["Owner_source"],
        complete_original_Int643439_source_proof=original_proof,
        complete_strict_source_result=strict, literal_composition=composition_identity,
        complete_partition=dict(current=dict(complete_original_source_check=source_fields)),
        complete_frozen_plan=partition["frozen_complete_plan"],
        complete_affinity_partition_report=identity(partition_raw),
        complete_affinity_independent_report=identity(independent_raw),
        source_call_sites=prediction["all_calls"],
        predicted_external_source_call_sites=prediction["external_calls"], actual_ELF_relocations_received=False)
    packed = check_partition(admission / "affinity63", contract, proof, admission / "complete-source/composed.hepta")
    binding = dict(complete_original3439_source_result=identity(parent_raw),
        complete_original3439_source_binding=original_binding,
        complete_Saved6_composition=composition_identity,
        complete_strict_source_report=identity(inputs.read(admission / "complete-source/strict-source.json")),
        complete_affinity_partition=packed, complete_affinity_independent_report=identity(independent_raw),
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
        ("saved6-compose", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["composer_namespace"] + "/compose.py")),
            "--parent", str(parent_output / "complete-source/composed.hepta"),
            "--owner", str(common.relative(common.ROOT, contract["parent_owners_path"])),
            "--output", str(output / "saved6-composition")]),
        ("affinity-partition", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["partitioner_path"])),
            "--runtime", str(output / "complete-source/composed.hepta"),
            "--rng", str(common.relative(common.ROOT, contract["rng_path"])),
            "--owners", str(common.relative(common.ROOT, contract["owners_path"])),
            "--name", contract["partition_name"], "--prefix", contract["partition_prefix"],
            "--output", str(output / "affinity63")]),
        ("affinity-independent", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["affinity_builder_path"])),
            "--manifest", str(output / "affinity63/manifest.json"),
            "--source-root", str(output / "affinity63"), "--check-only",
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
        if phase == "saved6-compose":
            raw = inputs.read(output / "saved6-composition/aggregate.hepta", common.SOURCE)
            common.write_new(output / "complete-source/composed.hepta", raw)
            strict_source(output, contract, inputs, create=True)
    proof, binding = bind(output, base, contract)
    return dict(schema="heptatorch.saved6_prefix3445.actual-source-admission.v1",
        status="PASS_SAVED6_PREFIX3445_SOURCE_ADMISSION_ONLY", source=common.SOURCE,
        functions=3445, units=63, Owner_source=contract["Owner_source"],
        complete_source_proof=proof, complete_source_binding=binding,
        supervised_processes=receipts, complete_fixed_inputs=inputs.finish(),
        all_fixed_inputs_unchanged=True, original_Python_executed=True,
        frozen_mapping_emitted_and_reparsed=True, compiler_executed=False, linker_executed=False,
        application_executed=False, Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, qualification="HOLD")
