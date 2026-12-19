"""Admit fixed main3722 composition and its complete original-budget partition independently."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "926f7291dc25ab101ccda7003ccfa5ec9effcedcfa3f2e2363da9f1ba3a6a9b8":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("main3722_complete_common")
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


def check_partition(directory, contract, proof, candidate):
    inputs = common.Inputs()
    plan_path = contract["source_plan_path"]
    plan_pin = contract["repository_inputs"][plan_path]
    plan = decode(inputs.read(common.relative(common.ROOT, plan_path), plan_pin))
    need(plan["schema"] == "heptatorch.main-ordinary.complete-grouping-emission.v1"
         and plan["status"] == "PASS_COMPLETE_EMISSION_AND_STRICT_REPARSE_ONLY"
         and plan["source"] == common.SOURCE
         and plan["manifest"]["runtime"]["functions"] == 3722
         and len(plan["unit_roster"]) == len(plan["manifest"]["units"]) == contract["units"]
         and 3 <= contract["units"] <= 64
         and plan["all_core_bodies_matched"] is True
         and plan["all_original_core_function_ABIs_preserved"] is True
         and plan["whole_original_support_units_unchanged"] is True
         and plan["actual_units_emitted_and_reparsed"] is True
         and plan["original_Python_builder_check_sources_executed"] is False
         and plan["actual_ELF_relocation_rows_received"] is False
         and all(plan[key] is False for key in ("compiler_executed", "linker_executed", "native_executed", "Torch_executed")),
         "fixed complete main3722 emitted-source plan without inherited execution")
    source = inputs.read(candidate, common.SOURCE)
    need(inputs.read(directory / "runtime.hepta", common.SOURCE) == source,
         "all candidate core bytes retained in the actual partition")
    expected_manifest = plan["manifest_raw"].encode("ascii")
    manifest_raw = inputs.read(directory / "manifest.json", identity(expected_manifest))
    manifest = decode(manifest_raw)
    need(manifest_raw == expected_manifest and manifest == plan["manifest"]
         and identity(manifest_raw) == plan["manifest_identity"],
         "entire original-format emitted manifest equals the frozen full plan")
    builder_path = contract["affinity_builder_path"]
    builder = inputs.module(common.relative(common.ROOT, builder_path), "main3722_original_check_sources",
                            contract["repository_inputs"][builder_path])
    need(builder.LIMITS == contract["source_partition_limits"]
         and builder.SUPPORT["owners"] == contract["Owner_source"]["sha256"]
         and builder.SUPPORT["rng03"] == contract["repository_inputs"][contract["rng_path"]]["sha256"],
         "all original Python source budgets and fixed support identities")

    def bind_file(path, expected_sha256=None):
        raw = inputs.read(path)
        if expected_sha256 is not None:
            need(identity(raw)["sha256"] == expected_sha256, "whole original checker input digest")
        return raw

    checked_source, units, checked = builder.check_sources(manifest, directory, bind_file)
    need(checked_source == source and checked["functions"] == checked["complete_core_bodies_matched"] == 3722
         and checked["units_planned"] == contract["units"]
         and checked["global_exports"] == plan["global_exports"]
         and checked["module_dependencies"] == plan["module_dependencies"]
         and checked["source_sha256"] == common.SOURCE["sha256"],
         "complete original Python body/provider/ABI/module-DAG source checker")
    expected_names = [row["name"] for row in plan["unit_roster"]]
    need([entry["name"] for entry, _, _ in units] == expected_names,
         "all complete actual units in frozen manifest order")
    total_definitions = total_calls = external_calls = 0
    for row, (entry, raw, parsed) in zip(plan["unit_roster"], units):
        need(entry["path"] == row["path"] and identity(raw) == row["source"]
             and parsed["functions"] == row["functions"]
             and len(parsed["signatures"]) == row["signatures"]
             and parsed["blocks"] == row["blocks"] and parsed["instructions"] == row["instructions"]
             and parsed["exports"] == row["exports"]
             and list(parsed["definitions"]) == row["complete_defined_function_order"],
             "whole frozen unit source, envelope, counts and original function ordering")
        imports = {name: [[value.decode("ascii") for value in part] for part in sig]
                   for name, sig in parsed["imports"].items()}
        need(imports == row["imports"], "all actual imported ABIs match the frozen full plan")
        total_definitions += parsed["functions"]
        for body in parsed["definitions"].values():
            targets = builder.CALL.findall(body)
            need(len(targets) == body.count(b" = call("), "all actual whole call occurrences parsed")
            total_calls += len(targets)
            external_calls += sum(target.decode("ascii") not in parsed["definitions"] for target in targets)
    need(total_definitions == plan["total_native_defined_functions"]
         and total_calls == plan["total_call_sites"] == contract["source_call_prediction"]["all_calls"]
         and external_calls == plan["predicted_external_call_sites"]
             == contract["source_call_prediction"]["external_calls"]
         and external_calls < contract["source_call_prediction"]["linker_original_relocation_limit"] == 32768,
         "whole actual source call counts and original linker prediction bound")
    partition_raw = inputs.read(directory / "partition.json")
    partition = decode(partition_raw)
    need(partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and {key: partition[key] for key in SOURCE_FIELDS} == checked
         and partition["frozen_complete_plan"] == plan_pin
         and partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and partition["complete_source_call_sites"] == total_calls
         and partition["predicted_external_source_call_sites"] == external_calls
         and partition["actual_ELF_relocation_rows_received"] is False
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "every reported source acceptance field independently recomputed from all actual emitted units")
    wanted = proof["complete_partition"]["current"]["complete_original_source_check"]
    need(checked == wanted, "all source acceptance fields equal the exact admission proof")
    return dict(manifest=identity(manifest_raw), partition=identity(partition_raw),
                original_Python_check_sources_executed=True,
                complete_original_source_check=checked, actual_call_sites=total_calls,
                predicted_external_call_sites=external_calls, complete_files=inputs.finish())


def bind(admission, base, contract):
    inputs = common.bind_inputs(base, contract)
    composer = inputs.module(HERE / "compose.py", "main3722_complete_source_composer",
                             contract["local_inputs"]["compose.py"])
    lock_raw, lock, published = composer.declared_inputs(inputs, contract)
    parent = inputs.read(admission / "complete-main/aggregate.hepta", lock["parent"])
    need(composer.joined_parts(inputs, lock["parent_parts"], lock["parent"]) == parent,
         "all complete fixed main3692 input parts")
    source = inputs.read(admission / "complete-source/composed.hepta", common.SOURCE)
    need(inputs.read(admission / "main-composition/aggregate.hepta", common.SOURCE) == source
         and composer.joined_parts(inputs, lock["source_parts"], common.SOURCE) == source,
         "entire strict main3722 composition is the actual native input")
    composition_raw = inputs.read(admission / "main-composition/source-admission.json")
    composition = decode(composition_raw)
    report_parts = composer.verify_report_parts(inputs, admission / "main-composition", composition_raw)
    need(composition["schema"] == "heptatorch.main_ordinary3722.complete-Python-composition.v1"
         and composition["status"] == "PASS_COMPLETE_MAIN_ORDINARY3722_COMPOSITION"
         and composition["source"] == common.SOURCE and composition["parent"] == lock["parent"]
         and composition["functions"] == 3722 and composition["original_functions"] == 3692
         and composition["unchanged_original_functions"] == 3690
         and composition["changed_functions"] == lock["changed_functions"]
         and composition["added_functions"] == lock["added_functions"]
         and composition["source_lock"] == identity(lock_raw)
         and composition["published_composition"] == lock["composition"]
         and all(composition[key] is True for key in (
             "complete_parent_inverse", "whole_parent_global_inverse", "whole_parent_coordinate_inverse",
             "all_original_function_order_preserved", "all_original_function_ABIs_preserved",
             "whole_published_parent_parts_equal", "whole_published_candidate_parts_equal",
             "final_MSE_rank_guard_unchanged", "original_call_DAG_and_arity_checked",
             "original_block_checker_executed", "original_ssa_slot_checker_executed",
             "whole_original_Owner_bytes_preserved"))
         and composition["original_external_interfaces"] == lock["complete_external_interfaces"]
         and composition["complete_core_call_sites"] == lock["complete_core_call_sites"]
         and composition["complete_unique_internal_call_edges"] == published["whole_call_ABI_and_DAG"]["unique_internal_edges"]
         and composition["original_ssa_limit"] == 2047
         and composition["complete_core_functions_block_checked"] == composition["complete_core_functions_SSA_checked"] == 3722
         and len(composition["complete_core_highest_ssa_slots"]) == 3722
         and all(type(value) is int and 0 <= value <= 2047
                 for value in composition["complete_core_highest_ssa_slots"].values())
         and composition["maximum_core_highest_ssa_slot"] == max(composition["complete_core_highest_ssa_slots"].values())
         and composition["Owner_source"] == composition["original_Owner_source"] == lock["Owner"]
         and composition["Owner_defined_functions"] == 10
         and composition["complete_Owner_import_ABIs"] == lock["Owner_imports"]
         and composition["rng_source"] == lock["rng"]
         and set(composition["complete_support_highest_ssa_slots"]) == {"owners", "rng03"}
         and len(composition["complete_support_highest_ssa_slots"]["owners"]) == 10
         and len(composition["complete_support_highest_ssa_slots"]["rng03"]) == 18
         and all(type(value) is int and 0 <= value <= 2047
                 for rows in composition["complete_support_highest_ssa_slots"].values() for value in rows.values())
         and all(composition[key] is False for key in (
             "HIA_VM_executed", "native_executed", "Torch_executed", "application_executed",
             "runtime_qualified", "other_image_qualification_transferred",
             "latest_retained_layer_included", "full_pytorch_rewrite_complete")),
         "complete32-stage source result, all original source checks and unmodified original Owner")
    need(composition["qualification"] == "HOLD" and isinstance(composition["complete_inputs"], dict),
         "source-only qualification and complete physical input census")
    for path, expected in composition["complete_inputs"].items():
        inputs.read(Path(path), dict(bytes=expected["bytes"], sha256=expected["sha256"]))
        need(inputs.facts[str(Path(path).absolute())] == expected,
             "every complete composition input and original physical identity remains unchanged")
    stage_facts = []
    for ordinal, row in enumerate(lock["complete_derivation"]):
        stage_facts.append(dict(ordinal=ordinal, kind=row["kind"], name=row["name"],
            offset=row["offset_in_stage"], before_body=identity(row["before"].encode("ascii")),
            after_body=identity(row["after"].encode("ascii")), original=row["original"], derived=row["derived"]))
    need(composition["complete_source_stages"] == stage_facts, "every full source forward and inverse stage identity")
    builder_path = contract["affinity_builder_path"]
    builder = inputs.module(common.relative(common.ROOT, builder_path), "main3722_binding_original_parser",
                            contract["repository_inputs"][builder_path])
    parent_parsed, current_parsed = builder.parse_source(parent), builder.parse_source(source)
    need(len(parent_parsed["definitions"]) == 3692 and len(current_parsed["definitions"]) == 3722
         and list(current_parsed["definitions"]) == list(parent_parsed["definitions"]) + lock["added_functions"],
         "all original main definitions and exact appended order when binding")
    replacements = {row["name"]: row["after"].encode("ascii") for row in lock["complete_derivation"][:2]}
    body_checks = {}
    for name, body in parent_parsed["definitions"].items():
        current_body = current_parsed["definitions"][name]
        need(current_body == replacements.get(name, body)
             and current_parsed["signatures"][name] == parent_parsed["signatures"][name],
             "full original main body and ABI at source binding: " + name)
        body_checks[name] = dict(original=identity(body), current=identity(current_body),
                                 unchanged=name not in replacements, ABI_unchanged=True)
    need(composition["complete_original_body_checks"] == body_checks,
         "all3692 complete reported original-body facts equal the actual fixed source")
    for row in lock["complete_derivation"][2:]:
        need(current_parsed["definitions"][row["name"]] == row["after"].encode("ascii"),
             "full actual appended function at binding")
    need(set(composition["complete_core_highest_ssa_slots"]) == set(current_parsed["definitions"]),
         "every reported original SSA check names an actual current function")
    partition_raw = inputs.read(admission / "affinity/partition.json")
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
         "unchanged independent original Python source builder agrees on every emitted field")
    actual_result = dict(identity=identity(composition_raw),
                         complete_result_path="main-composition/source-admission.json",
                         complete_result_parts_index_path="main-composition/source-admission.parts/index.json",
                         complete_result_parts=report_parts, all_complete_report_fields_verified=True)
    proof = dict(source=common.SOURCE, parent=contract["parent"], Owner_source=contract["Owner_source"],
        actual_source_result=actual_result,
        complete_partition=dict(current=dict(complete_original_source_check=source_fields)),
        complete_frozen_plan=partition["frozen_complete_plan"],
        complete_affinity_partition_report=identity(partition_raw),
        complete_affinity_independent_report=identity(independent_raw),
        source_call_sites=partition["complete_source_call_sites"],
        predicted_external_source_call_sites=partition["predicted_external_source_call_sites"],
        actual_ELF_relocations_received=False, original_Python_check_sources_executed=True,
        latest_retained_layer_included=False, other_image_qualification_transferred=False)
    packed = check_partition(admission / "affinity", contract, proof, admission / "complete-source/composed.hepta")
    binding = dict(complete_main_composition=identity(composition_raw),
        complete_main_composition_parts=report_parts, complete_affinity_partition=packed,
        complete_affinity_independent_report=identity(independent_raw),
        complete_source_proof_files=inputs.finish(), fixed_inputs_unchanged=True)
    return proof, binding


def admit(output, base, contract):
    inputs = common.bind_inputs(base, contract)
    composer = inputs.module(HERE / "compose.py", "main3722_complete_composition_entry",
                             contract["local_inputs"]["compose.py"])
    _, lock, _ = composer.declared_inputs(inputs, contract)
    parent = composer.joined_parts(inputs, lock["parent_parts"], lock["parent"])
    common.write_new(output / "complete-main/aggregate.hepta", parent)
    old, supervisor = originals(inputs, base, contract)
    commands = (
        ("main-compose", [sys.executable, "-I", "-S", "-B", str(HERE / "compose.py"),
            "--parent", str(output / "complete-main/aggregate.hepta"),
            "--base", str(base), "--output", str(output / "main-composition")]),
        ("affinity-partition", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["partitioner_path"])),
            "--runtime", str(output / "complete-source/composed.hepta"),
            "--rng", str(common.relative(common.ROOT, contract["rng_path"])),
            "--owners", str(common.relative(common.ROOT, contract["owners_path"])),
            "--name", contract["partition_name"], "--prefix", contract["partition_prefix"],
            "--output", str(output / "affinity")]),
        ("affinity-independent", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["affinity_builder_path"])),
            "--manifest", str(output / "affinity/manifest.json"),
            "--source-root", str(output / "affinity"), "--check-only",
            "--output", str(output / "affinity-independent")]),
    )
    receipts = []
    for phase, argv in commands:
        directory = output / "processes" / phase
        directory.mkdir(parents=True, exist_ok=False)
        receipt = supervisor.execute(argv, directory, contract["outer_phase_timeout_seconds"], cwd=base)
        old.check_receipt(receipt, directory)
        need(receipt["argv"] == argv and receipt["timeout_seconds"] == 1800,
             "exact source invocation and unchanged complete-process supervisor budget")
        receipts.append(receipt)
        if phase == "main-compose":
            raw = inputs.read(output / "main-composition/aggregate.hepta", common.SOURCE)
            common.write_new(output / "complete-source/composed.hepta", raw)
    proof, binding = bind(output, base, contract)
    return dict(schema="heptatorch.main_ordinary3722_affinity.actual-source-admission.v1",
        status="PASS_MAIN_ORDINARY3722_AFFINITY_SOURCE_ADMISSION_ONLY", source=common.SOURCE,
        functions=3722, units=contract["units"], Owner_source=contract["Owner_source"],
        complete_source_proof=proof, complete_source_binding=binding,
        supervised_processes=receipts, complete_fixed_inputs=inputs.finish(),
        all_fixed_inputs_unchanged=True, original_Python_executed=True,
        frozen_mapping_emitted_and_reparsed=True, compiler_executed=False, linker_executed=False,
        application_executed=False, Torch_executed=False, runtime_qualified=False,
        latest_retained_layer_included=False, other_image_qualification_transferred=False,
        full_pytorch_rewrite_complete=False, qualification="HOLD")
