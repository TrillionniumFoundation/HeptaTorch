#!/usr/bin/env python3
"""Bind one complete720 explicit-wire mode, whole physical replay and fresh private Torch custody."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "546f9b51c28f46130ac993ecf01ea33adfe5d677b3182f97f4bdb98d6632998b"
_admission_spec = importlib.util.spec_from_file_location("union2483_f32_modes_complete_final_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw
native_module = admission.load(HERE / "native.py", "f32_modes_complete_final_native",
    "2b8c02f3adb3e2865798d8b5837959b76caf177176573401294fa47cdb893c1b")
replay_module = admission.load(HERE / "replay.py", "f32_modes_complete_final_replay",
    "10dc2854853158c4004cf94655d28b868cfa0313688691ab509234b19a864400")
launch = admission.load(HERE / "launch.py", "f32_modes_complete_final_plan",
    "83e65848614668557c7e242f37874b0c9678d1939624c48701b97158132166b1")
custody_module = admission.load(ROOT / "tests/f32_explicit_factory_modes_v1/reference_custody.py", "f32_modes_complete_final_custody",
    "b4353a5df4832b8accaa9623fca7c29e6e8d19846e1d9e22420bad9f2ebe6bdd")
lifecycle, fixtures, reader, derive = native_module.lifecycle, native_module.cases, native_module.reader, native_module.derive
adapter = native_module.adapter
REFERENCE_HERE = ROOT / "tests/f32_explicit_factory_modes_v1"


def complete_inventory(inputs, root, rows, count, byte_count):
    root = Path(root).resolve(strict=True)
    present = []
    for path in sorted(root.rglob("*")):
        admission.need(not path.is_symlink(), "no complete evidence symlink redirection")
        if path.is_file():
            present.append(path.relative_to(root).as_posix())
    admission.need(sorted(rows) == present and len(rows) == count
                   and sum(row["bytes"] for row in rows.values()) == byte_count,
                   "every physical evidence file and exact complete byte census")
    for relative, fact in rows.items():
        admission.need(set(fact) == {"bytes", "sha256"}, "complete original file identity")
        path = (root / relative).resolve(strict=True)
        admission.need(path.is_relative_to(root), "bounded complete physical evidence")
        inputs.read(path, fact)
    return rows


def workspace_phase_census(lines, recipes):
    """Read every retained workspace byte and its complete reverse owners after full physical replay."""
    counter = __import__("collections").Counter
    phases, allocations, physical_bytes = 0, 0, 0
    admission.need(len(lines) == len(recipes) == 720, "all complete retained native720 case rows")
    for raw, recipe in zip(lines, recipes):
        value = json.loads(raw)
        admission.need(value["id"] == recipe["id"]
                       and [phase["label"] for phase in value["phases"]] == fixtures.phase_names(recipe),
                       "all exact native case identities and all eighteen lifetime phases")
        for phase in value["phases"]:
            resources = phase["complete_resource_ownership"]
            nodes = {int(index): tuple(words) for index, words in phase["complete_nodes"].items()}
            tables = {int(kind): {int(token): tuple(words) for token, words in rows.items()}
                      for kind, rows in phase["complete_tables"].items()}
            admission.need(set(tables) == set(range(1, 9))
                           and resources["schema"] == "heptatorch.f32-lifecycle-complete-workspace-ownership.v3"
                           and all(resources[key] is True for key in (
                               "all_complete_resource_sets_equal", "all_complete_reference_counts_equal",
                               "every_private_workspace_has_exact_reverse_owner",
                               "original_Version_and_other_table_and_geometry_predicates_preserved")),
                           "complete v3 resource record and all eight retained Owner tables")
            expected_nodes = {str(index) for index, node in nodes.items() if node[20] or node[32]}
            admission.need(set(resources["workspaces"]) == expected_nodes,
                           "every and only actual descriptor workspace has its retained ownership observation")
            buffer_owners, storage_owners, workspace_refs = {}, {}, counter()
            for key, workspace in resources["workspaces"].items():
                index, node = int(key), nodes[int(key)]
                handle, token = workspace["buffer_handle"], workspace["storage_handle"]
                hold, storage = tables[6][handle], tables[2][token]
                payload = bytes.fromhex(workspace["physical_hex"])
                admission.need(node[38] == node[4] == 1 and node[72] == 0
                               and workspace["descriptor"] == index
                               and workspace["incarnation"] == node[40]
                               and workspace["pointer"] == node[20] == (1 << 63) + storage[2]
                               and handle == node[32] and hold[2] == token
                               and list(hold) == workspace["complete_buffer_row"]
                               and list(storage) == workspace["complete_storage_row"]
                               and hold[3:] == (1, 0, 0, 0, 0)
                               and storage[3] == len(payload) == workspace["physical_bytes"] == 4 * node[1]
                               and storage[4] == (len(payload) + 15) // 16 * 16
                               and storage[2] % 16 == 0 and storage[6:] == (1, 0)
                               and admission.sha(payload) == workspace["physical_sha256"]
                               and str(handle) not in buffer_owners and str(token) not in storage_owners,
                               "all retained descriptor/Buffer/Storage fields, exact pointer, bytes and unique reverse owners")
                buffer_owners[str(handle)], storage_owners[str(token)] = index, index
                workspace_refs[token] += 1
                allocations += 1
                physical_bytes += len(payload)
            data_refs = counter(row[2] for row in tables[1].values())
            version_refs = counter(row[3] for row in tables[1].values())
            complete_refs = data_refs + workspace_refs
            pages = set(resources["descriptor_page_Storages"])
            buffers = set(resources["descriptor_page_Buffers"])
            admission.need(len(pages) == len(resources["descriptor_page_Storages"])
                           and len(buffers) == len(resources["descriptor_page_Buffers"]) == len(pages)
                           and not pages.intersection(complete_refs)
                           and not buffers.intersection(map(int, buffer_owners))
                           and {tables[6][token][2] for token in buffers} == pages
                           and all(tables[6][token][3:] == (1, 0, 0, 0, 0) for token in buffers)
                           and all(tables[2][token][3:] == (172032, 172032, 1, 1, 0) for token in pages),
                           "all complete permanent descriptor-page resource pairs remain distinct")
            admission.need(resources["Buffer_to_descriptor"] == buffer_owners
                           and resources["Storage_to_workspace_descriptor"] == storage_owners
                           and resources["data_Storage_references"] == {str(t): c for t, c in data_refs.items()}
                           and resources["workspace_Storage_references"] == {str(t): c for t, c in workspace_refs.items()}
                           and resources["complete_Storage_references"] == {str(t): c for t, c in complete_refs.items()}
                           and resources["complete_Version_references"] == {str(t): c for t, c in version_refs.items()}
                           and set(tables[2]) == set(complete_refs) | pages
                           and set(tables[3]) == set(version_refs)
                           and set(tables[6]) == set(map(int, buffer_owners)) | buffers
                           and all(tables[2][token][5:] == (count, 1, 0) for token, count in complete_refs.items())
                           and all(tables[3][token][3:] == (count, 0, 0, 0, 0) for token, count in version_refs.items())
                           and all(not tables[kind] for kind in (4, 5, 7, 8)),
                           "complete retained Storage/Version/Buffer populations and every strong owner equal exactly")
            phases += 1
    admission.need(phases == 12960, "all12960 native lifecycle phases have the full workspace-aware resource census")
    return dict(complete_phases=phases, actual_workspace_observations=allocations,
        complete_workspace_payload_bytes=physical_bytes,
        every_actual_descriptor_Buffer_Storage_reverse_owner_checked=True,
        all_complete_resource_sets_and_reference_counts_equal=True,
        all_retained_workspace_bytes_hashed=True, original_Version_and_reclamation_predicates_preserved=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    adapter.add_mode_arguments(parser)
    args = parser.parse_args()
    factory_mode = adapter.mode_from_values(args.deterministic_algorithms, args.fill_uninitialized_memory)
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                   "host unoptimized Python -I -S -B")
    application, evidence = args.application.resolve(strict=True), args.evidence.resolve(strict=True)
    output = args.output.absolute()
    admission.need(output == output.resolve() and not output.exists(), "fresh independent final report")
    output.mkdir(parents=True)
    binary, candidate = application / "cold-a/heptatorch", application / "candidate.json"
    reference = evidence / "lifecycle-reference/observed"
    execution = evidence / "lifecycle-qualification"
    gate = admission.current_binding()
    inputs = gate.Inputs()
    build = admission.admit(binary, candidate)
    proof, predicates = admission.frozen_source_inverses(), native_module.predicates()
    query = admission.query_abi(build)
    recipes = fixtures.cases()
    observed, reference_proof = reader.read(reference, recipes, factory_mode)
    producers = {path.relative_to(ROOT).as_posix(): gate.identity(inputs.read(path))
                 for path in admission.producer_paths()}
    launched = inputs.json(execution / "report.json")
    admission.need(launched["schema"] == "heptatorch.f32-union2483-wire-modes.supervision720.v1"
         and launched["status"] == "PASS_UNION2483_EXPLICIT_WIRE_MODE720_THREE_COMPLETE_STAGES"
         and launched["stages_completed"] == len(launched["stages"]) == 3
         and launched["build"] == build and launched["recipe_coverage"] == fixtures.coverage(recipes)
         and launched["factory_mode"] == factory_mode
         and launched["actual_backward_interface"] == adapter.INTERFACE
         and launched["all_inputs_unchanged"] is True
         and launched["complete720_actual_lifecycle_cases_executed"] is True
         and launched["complete_physical_reader_executed"] is True
         and launched["unchanged_original_gradient_corruption_control_executed"] is True,
         "all three complete original stages on the exact newly admitted2483 image")
    planned = launch.plan(binary, candidate, reference, execution, factory_mode)
    admission.need(tuple(row[4] for row in planned) == (10800,10800,2400)
         and [row["name"] for row in launched["stages"]] == [row[0] for row in planned],
         "whole unchanged native, replay and corruption-reader supervision budgets")
    reports, processes = {}, {}
    for (name, script, arguments, status, timeout), stage in zip(planned, launched["stages"]):
        directory = execution / "processes" / name
        receipt = inputs.json(directory / "runner.json")
        argv = [sys.executable, "-I", "-S", "-B", str(HERE / script), *arguments]
        admission.need(receipt["argv"] == stage["argv"] == argv
             and stage["script"] == script and stage["status"] == status
             and receipt["pid"] == stage["process_pid"]
             and receipt["timeout_seconds"] == stage["timeout_seconds"] == timeout,
             "each complete literal stage argv, PID and deadline")
        processes[name] = admission.completed(receipt, directory, inputs)
        admission.need(processes[name] == stage["process"], "whole original process receipt")
        path = execution / name / "report.json"
        inputs.read(path, stage["report"])
        reports[name] = inputs.json(path)
        admission.need(reports[name]["status"] == status
             and reports[name]["factory_mode"] == factory_mode
             and reports[name]["actual_backward_interface"] == adapter.INTERFACE,
             "actual complete stage success, explicit flags and wire interface")
    for path, fact in launched["complete_inputs"].items():
        inputs.read(path, fact)
    native, replay, negative = (reports[name] for name in ("native", "replay", "gradient-control"))
    admission.need(native["status"] == native_module.SUCCESS and replay["status"] == replay_module.SUCCESS
         and native["native_executed"] is True and native["actual_torch_comparison"] is True
         and native["all_inputs_unchanged"] is True
         and replay["native_executed_by_reader"] is replay["torch_executed_by_reader"] is False
         and replay["original_evidence_modified"] is False,
         "actual native execution followed by independent data-only full replay")
    for report in (native,replay):
        admission.need(report["build"] == report["post_execution_build"] == build
             and report["complete_build_equal_after_execution"] is True
             and report["source_inverses"] == report["post_execution_source_inverses"] == proof
             and report["actual_predicates"] == report["post_execution_actual_predicates"] == predicates
             and report["complete_predicate_code_equal_after_execution"] is True
             and report["native_query_abi"] == query and report["reference"] == reference_proof
             and report["factory_mode"] == factory_mode
             and report["actual_backward_interface"] == adapter.INTERFACE
             and report["recipe_coverage"] == fixtures.coverage(recipes)
             and report["actual_legacy_backward_forms_qualified"] is False
             and report["original_entry_fields_describe_recipe_schedule_only"] is True
             and report["all_current_protocol_legacy_controls_executed"] is True
             and report["raw_response_opcode_relabelled"] is False,
             "entire current source, full cold pair, original callables, actual references and mode agree")
        admission.need(report["cases"] == 720 and report["backward_successes"] == 4320
             and report["rolled_back_backward_requests"] == 2160
             and report["total_native_backward_requests"] == 6480
             and report["full_lifetime_phases"] == 12960 and report["rollback_frames"] == 5801,
             "the full unchanged720 lifecycle and6480 backwards, with5801 current-protocol rollback frames")
    admission.need(native["private_leaf_backward_successes"] == 1440
         and native["private_intermediate_backward_successes"] == 720
         and native["population_sha256"] == fixtures.digest(recipes)
         and native["actual_entry_code"] == native["post_execution_actual_entry_code"]
             == derive.assert_actual_module(native_module)
         and replay["actual_reader_code"] == replay["post_execution_actual_reader_code"]
             == derive.assert_actual_module(replay_module),
         "all complete actual physical native/replay entry CodeTypes and private-lifetime counts")
    for report in (native,replay):
        admission.need(report["complete_CodeType_reference_stability"] == derive.code_reference_stability()
             and report["complete_typed_constant_controls"] == derive.code_constant_controls(),
             "all original CodeType reference and typed-constant controls")
    admission.need(set(native["sources"]) == set(producers)
         and all(native["sources"][name] == fact["sha256"] for name,fact in producers.items()),
         "the entire original and current producer census without omissions")
    for name,fact in producers.items():
        admission.need(inputs.read(execution / "native/producer" / name, fact)
             == inputs.read(ROOT / name, fact), "every copied numerical producer is the whole current source")
    original_inventory = complete_inventory(inputs, execution / "native", replay["original_inventory"],
        replay["complete_original_files"], replay["complete_original_bytes"])
    admission.need(reader.identity(execution / "native/report.json") == replay["original_report"],
         "whole actual native report bound by the complete pure replay")
    admission.need(len(native["sessions"]) == len(replay["sessions"]) == 24
         and [row["directory"] for row in native["sessions"]] ==
             [f"batch-{index:04d}" for index in range(23)] + ["controls"],
         "all twenty-four original native sessions")
    for field in ("frames","owner_observations","rollback_frames"):
        admission.need(sum(row[field] for row in native["sessions"])
             == sum(row[field] for row in replay["sessions"]) == native[field] == replay[field],
             "every complete original physical frame and observation count")
    for produced, restored in zip(native["sessions"][:-1], replay["sessions"][:-1]):
        admission.need(produced["actual_wire_coverage"] == restored["actual_wire_coverage"],
                       "complete per-session60012 counts and explicit mode match")
    admission.need(all(report["sessions"][-1]["actual_backward_transport"] == "current-protocol-legacy-controls"
                       and report["sessions"][-1]["wire_translated_backward_requests"] == 0
                       for report in (native, replay)),
                   "both controls use the unchanged original legacy classes")
    expected_controls = dict(
        current_protocol_triangle_controls=dict(protocol_refusals=9,
            successful_prefix_rollbacks=1,unsupported_dtype_or_rank_refusals=9),
        selected_version2_protocol_refusals=21,
        selected_version2_successful_view_prefix_rollbacks=1,
        original_refusal_expectations_changed=True,
        previous_version2_request_retained=True,
        previous_version2_request_expected_status=1,
        unsupported_version3_expected_status=7,
        actual_legacy_wire_requests_untranslated=True,
        complete_control_source_derivation=native_module.current_controls.source_proof(lifecycle))
    admission.need(native["controls"] == expected_controls
         and replay["complete_JSON_ABI_normalized_without_projection"] is True
         and native["post_execution_native_query_abi"] == query
         and [row["directory"] for row in native["sessions"]] ==
             [row["directory"] for row in replay["sessions"]]
         and replay["complete_owner_bytes_read"] ==
             sum(row["complete_owner_bytes_read"] for row in replay["sessions"]),
         "all current protocol controls, complete JSON observations and retained physical byte totals")
    control, native_files = negative, original_inventory
    negative = execution / "gradient-control"
    reason = "all raw-owner, graph, gradient and numerical observations replay exactly"
    negative_argv = [sys.executable, "-I", "-S", "-B", str(HERE / "replay.py"),
        "--native", str(negative / "changed-evidence"), "--runtime", str(binary),
        "--build-report", str(candidate), "--output", str(negative / "refused-reader-output"),
        "--reference", str(reference), *adapter.mode_arguments(factory_mode)]
    admission.need(control["changed_file"] == "cases.jsonl"
                   and control["reader_exit_code"] == 1
                   and control["expected_stderr_fragment"] == reason
                   and control["reader_argv"] == negative_argv
                   and control["original_evidence_unchanged"] is True
                   and control["other_private_files_unchanged"] is True
                   and control["native_executed"] is False and control["torch_executed"] is False
                   and control["complete_original_files"] == len(native_files)
                   and control["unchanged_private_files"] == len(native_files) - 1
                   and control["original_inventory"] == native_files
                   and control["changed_file_before"] == native_files["cases.jsonl"],
                   "entire unchanged original saved-gradient corruption gate on this physical matrix")
    inputs.read(negative / "reader.stdout.bin", control["stdout"])
    admission.need(reason.encode() in inputs.read(negative / "reader.stderr.bin", control["stderr"]),
                   "negative reader reached the actual full gradient and Owner comparison")
    original_lines = inputs.read(execution / "native/cases.jsonl").splitlines()
    complete_cases = [json.loads(line) for line in original_lines]
    admission.need(len(complete_cases) == len(recipes) == 720, "all complete wire case envelopes")
    wire_records, original_lifecycle_lines = [], []
    for index, (value, recipe) in enumerate(zip(complete_cases, recipes)):
        expected_case = adapter.case_result(value["complete_original_lifecycle_result"], recipe,
                                            value["complete_wire_backward_receipts"], factory_mode)
        expected_case["session"] = f"batch-{index // 32:04d}"
        admission.need(value == expected_case, "entire per-case original result and exact nine-wire receipt")
        wire_records.extend(value["complete_wire_backward_receipts"])
        original_lifecycle_lines.append(reader.canonical(value["complete_original_lifecycle_result"]).encode())
    actual_wire_coverage = adapter.coverage(wire_records, 720, factory_mode)
    admission.need(actual_wire_coverage == native["actual_wire_coverage"] == replay["actual_wire_coverage"],
                   "complete6480 requests,4320 opcode60012 replies and2160 rolled-back requests")
    workspace_readback = workspace_phase_census(original_lifecycle_lines, recipes)
    first = json.loads(original_lines[0])
    gradient = first["complete_original_lifecycle_result"]["backward"][0]["gradients"]["root"]
    admission.need(gradient is not None and gradient["numel"] > 0,
                   "first original observed gradient has actual bytes")
    raw = bytearray.fromhex(gradient["logical_hex"])
    raw[0] ^= 1
    gradient["logical_hex"] = raw.hex()
    expected_changed = list(original_lines)
    expected_changed[0] = reader.canonical(first).encode()
    admission.need(inputs.read(negative / "changed-evidence/cases.jsonl", control["changed_file_after"])
                   == b"\n".join(expected_changed) + b"\n",
                   "exactly the original single saved-gradient byte mutation")
    copied = copy.deepcopy(native_files)
    copied["cases.jsonl"] = control["changed_file_after"]
    complete_inventory(inputs, negative / "changed-evidence", copied, len(copied),
                       sum(row["bytes"] for row in copied.values()))

    coverage = fixtures.coverage(recipes)
    collection_root = evidence / "lifecycle-reference"
    collection = inputs.json(collection_root / "report.json")
    reference_receipt = inputs.json(collection_root / "execution/runner.json")
    python = Path(collection["selected_private_python"]).resolve(strict=True)
    prefix = Path(collection["selected_private_prefix"]).resolve(strict=True)
    wheel = prefix / "pytorch-reference-wheel.whl"
    lock = prefix / "strict-oracle.lock"
    reference_argv = [str(python), "-I", "-B",
        str(REFERENCE_HERE / "reference.py"),
        "--wheel", str(wheel), "--lock", str(lock), "--output", str(reference),
        *adapter.mode_arguments(factory_mode)]
    admission.need(collection["status"] == "PASS_FRESH_PRIVATE_ACTUAL_EXPLICIT_FACTORY_MODE_LIFECYCLE720_REFERENCE"
                   and collection["factory_mode"] == factory_mode
                   and collection["cases"] == 720
                   and collection["counts"] == reference_proof["counts"]
                   and collection["population_sha256"] == fixtures.POPULATION
                   and collection["actual_torch_executed_by_full_derived_producer"] is True
                   and collection["complete_original_reference_custody_predicates_preserved"] is True
                   and collection["complete_lifecycle_reference_reader_executed"] is True
                   and collection["all_inputs_unchanged"] is True
                   and python == prefix / "bin/python3.12"
                   and collection["argv"] == reference_receipt["argv"] == reference_argv
                   and collection["actual_process_pid"] == reference_receipt["pid"],
                   "one fresh complete actual720 lifecycle producer in the actual supervised private interpreter")
    admission.need(admission.completed(reference_receipt, collection_root / "execution", inputs)
                       == collection["process"],
                   "entire fresh actual reference process and both complete EOF streams")
    inputs.read(reference / "report.json", collection["reference_report"])
    inputs.read(collection_root / "readback.json", collection["reference_readback"])
    admission.need(inputs.json(collection_root / "readback.json") == reference_proof,
                   "complete original reference reader provenance")
    for path, fact in collection["complete_inputs"].items():
        inputs.read(path, fact)
    custody = inputs.json(evidence / "lifecycle-reference-custody.json")
    admission.need(custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_F32_EXPLICIT_FACTORY_MODE_LIFECYCLE720_REFERENCE"
                   and custody["factory_mode"] == factory_mode
                   and custody["cases"] == 720
                   and custody["counts"] == reference_proof["counts"]
                   and custody["reference"] == reference_proof
                   and custody["lifecycle"] == coverage
                   and custody["all_complete_inputs_unchanged"] is True
                   and custody["original_reports_modified"] is False
                   and custody["actual_torch_executed_by_reader"] is False
                   and custody["native_executed_by_reader"] is False,
                   "entire private Python, installed support, official wheel and actual reference custody")
    for path, fact in custody["inputs"].items():
        inputs.read(path, fact)
    admission.need(admission.admit(binary, candidate) == build
         and admission.frozen_source_inverses() == proof
         and native_module.predicates() == predicates and admission.query_abi(build) == query
         and reader.read(reference, recipes, factory_mode)[1] == reference_proof
         and {path.relative_to(ROOT).as_posix(): gate.identity(inputs.read(path))
              for path in admission.producer_paths()} == producers,
         "complete source, both cold images, actual callables, reference and producer bytes remain unchanged")
    result = dict(schema="heptatorch.f32-union2483-wire-modes.complete-qualification720.v1",
        status="PASS_COMPLETE_UNION2483_EXPLICIT_WIRE_MODE720_NUMERICAL_AND_PHYSICAL_LIFECYCLES",
        qualification_scope="complete_original720_one_explicit_factory_mode_on_exact2483_image",
        factory_mode=factory_mode, actual_backward_interface=adapter.INTERFACE,
        actual_wire_coverage=actual_wire_coverage, actual_legacy_backward_forms_qualified=False,
        original_entry_fields_describe_recipe_schedule_only=True,
        raw_response_opcode_relabelled=False,
        build=build, complete_source_inverses=proof, actual_predicates=predicates,
        native_query_abi=query, actual_final_code=derive.assert_actual_module(sys.modules[__name__]),
        original_inventory=native_files, complete_native_files=len(native_files),
        complete_native_bytes=replay["complete_original_bytes"],
        complete_owner_bytes_read=replay["complete_owner_bytes_read"],
        complete_workspace_phase_readback=workspace_readback,
        complete_private_actual_reference=custody, fresh_reference=reference_proof,
        actual_stage_processes=processes, actual_reference_process=collection["process"],
        entire_current_protocol_controls=expected_controls, source_producers=producers,
        actual_reference_graphs=720, actual_reference_backwards=4320,
        actual_native_graphs=720, actual_native_backward_commits=4320,
        rolled_back_native_backward_requests=2160, total_actual_native_backward_requests=6480,
        actual_native_sessions=24, full_actual_lifetime_phases=12960,
        actual_private_leaf_backward_commits=1440, actual_private_intermediate_backward_commits=720,
        actual_rollback_frames=5801, recipe_coverage=coverage,
        complete_raw_response_and_physical_Owner_replay_required=True,
        complete_original_gradient_corruption_gate_rechecked=True,
        all_complete_inputs=inputs.recheck(), all_complete_inputs_unchanged=True,
        native_executed_by_final_reader=False, Torch_executed_by_final_reader=False,
        original_failed2440_run_reclassified=False, other_mode_pairs_qualified=False,
        explicit60012_wire_entry_qualified_for_selected_mode_and_population=True,
        default01_legacy_route_result_transferred=False, all_PyTorch_operators_qualified=False,
        public_qualification="HOLD", full_pytorch_rewrite_complete=False)
    with (output / "report.json").open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key:result[key] for key in ("status","qualification_scope","factory_mode",
        "actual_native_graphs","actual_native_backward_commits","actual_rollback_frames",
        "complete_owner_bytes_read","public_qualification")},sort_keys=True))


if __name__ == "__main__":
    main()
