"""Join complete actual group receipts and streams; execute no native process or numerical substitute."""
import collections
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE.parent / "typed_triangle_scoped_complete2487_v1"
_path = BASE / "qualify.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "ad923c319904f4753a0bb8364b19354844b354f8ed06a0e16c7f52b06fa50855":
    raise ValueError("whole original typed3104 final qualification predicates")
_spec = importlib.util.spec_from_file_location("typed3104_whole_original_final_predicates",_path)
original = importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(_path),"exec",dont_inherit=True,optimize=0),original.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("whole original final predicates changed during import")
program = original.program
admission = original.admission.load(HERE / "native_admission.py",
    "typed3104_join_complete_production2877_admission","4fabb42b5586bf5266d3ac14b5dedd66c694c72ffd83eda895f689d4341184fb")
need,identity,canonical = original.need,original.identity,original.canonical
plan = admission.load(HERE / "plan.py","typed3104_join_complete_session_plan","998b3b01eaf684b37de9fc69893f4af0ec2bf5fb7c9835668d2df04f1fde95e4")
binding = admission.load(HERE / "binding.py","typed3104_join_explicit_content_binding","49af2dea28bed88d41f0843a10642b976a9edccf2c395d75716f0a493e926184")
custody = admission.load(HERE / "custody.py","typed3104_join_whole_restored_private_custody","eec93ab5ec393f4f6e86158876189d2c5954da3b61837eb408a32d5ad590e19c")
launcher = admission.load(HERE / "launch.py","typed3104_join_actual_group_launch","47ad393be70bced3eb37c673d1c1fe39541fc8c388158001ac4541aa24f9c80b")
native_entry = admission.load(HERE / "native.py","typed3104_join_actual_group_native","d39999b9082974f1f940419ed44bf2aef8f23f5a38648f627f011ea18b608807")
GROUP_STATUSES = {
    "native":"PASS_COMPLETE_TYPED2877_NATIVE_SESSION_GROUP",
    "replay":"PASS_COMPLETE_TYPED2877_SESSION_GROUP_PHYSICAL_READBACK",
}
COMMON_KEYS = (
    "producer","source_roots","complete_artifact","official_artifact_metadata",
    "complete_archive","complete_manifest","complete_zip_member_inventory",
    "complete_original_member_inventory","original_native_member_readback",
    "original_requested_inputs","original_missing_inputs","complete_member_count",
)


def source_codes():
    values = dict(original=original,plan=plan,binding=binding,custody=custody,
                  launcher=launcher,native_entry=native_entry,admission=admission)
    return {name:program.predicates.assert_actual_module(value) for name,value in values.items()}


def archive_name(path, restoration):
    path = Path(path).resolve(strict=True)
    matches = [(label,Path(root)) for label,root in restoration["source_roots"].items()
               if path.is_relative_to(Path(root))]
    need(len(matches) == 1, "one original root for each complete selected artifact member")
    label,root = matches[0]
    return label + "/" + path.relative_to(root).as_posix()


def archive_file(path, restored, inputs):
    path = Path(path).resolve(strict=True)
    name = archive_name(path,restored)
    row = restored["complete_original_member_inventory"].get(name)
    need(row is not None and row["kind"] == "file" and "hardlink_to" not in row,
         "entire selected source or receipt is an ordinary full archived file")
    expected = dict(bytes=row["size"],sha256=row["sha256"])
    original.bind_stream(path,expected,inputs)
    need(path.stat().st_mode & 0o7777 == int(row["mode"],8),
         "complete selected original file mode retained")
    return expected


def outer_receipt(path,purpose,inputs):
    value,fact = custody.restoration(path,purpose)
    original.bind_stream(path,fact,inputs)
    producer = value["producer"]
    need(producer["repository"] == "TrillionniumFoundation/HeptaTorch"
         and producer["run_id"] == int(os.environ["GITHUB_RUN_ID"])
         and producer["head_sha"] == os.environ["GITHUB_SHA"]
         and type(producer["artifact_id"]) is int and producer["artifact_id"] > 0,
         "only complete artifacts from this exact current source and workflow run")
    return value


def common_archive(launch, outer, inputs):
    path = Path(launch["restoration_path"])
    archive_file(path,outer,inputs)
    saved = inputs.json(path)
    need(saved == launch["complete_restoration"]
         and identity(path) == launch["restoration_identity"]
         and saved["schema"] == "heptatorch.typed3104.session-groups.restoration.v1"
         and saved["status"] == "PASS_COMPLETE_TYPED3104_SESSION_GROUP_EVIDENCE_RESTORED"
         and saved["purpose"] == ("session-group-production" if launch["mode"] == "group" else "auxiliary-production")
         and saved["every_archive_member_verified"] is True
         and saved["whole_zip_and_tar_identity_verified"] is True
         and saved["all_file_bytes_modes_and_link_targets_preserved"] is True
         and saved["historical_physical_inodes_not_relabelled_as_restored"] is True,
         "whole original common-cold/reference restoration receipt retained exactly")
    need(saved["producer"]["run_id"] == outer["producer"]["run_id"]
         and saved["producer"]["head_sha"] == outer["producer"]["head_sha"]
         and saved["producer"]["artifact_id"] != outer["producer"]["artifact_id"],
         "current numerical artifact descends from a distinct common cold/reference artifact")
    return {key:saved[key] for key in COMMON_KEYS}


def private_receipt(launch, outer, inputs):
    before,after = launch["complete_restored_private_custody_before"],launch["complete_restored_private_custody_after"]
    need(before == after
         and before["schema"] == "heptatorch.typed3104.session-groups.restored-private-custody.v1"
         and before["complete_restoration_receipt"] == launch["restoration_identity"]
         and all(before[key] is True for key in (
             "actual_unchanged_environment_verify_reexecuted","all_private_bytes_and_modes_preserved",
             "all_current_private_inodes_distinct_and_publicly_independent"))
         and all(before[key] is False for key in (
             "historical_reports_modified","historical_inodes_relabelled_as_current",
             "numerical_reference_and_Owner_records_projected","native_executed","Torch_executed")),
         "complete local original and restored private custody retained, with exact before/after equality")
    prefix = Path(launch["private_prefix"])
    evidence = Path(launch["evidence_root"])
    current_manifest = Path(launch["current_private_manifest"])
    archive_file(current_manifest,outer,inputs)
    need(inputs.json(current_manifest) == before["complete_current_manifest"]
         and identity(current_manifest) == before["current_manifest_identity"]
         and inputs.json(evidence / "private-copy-manifest.json") == before["complete_historical_manifest"]
         and identity(evidence / "private-copy-manifest.json") == before["historical_manifest_identity"]
         and inputs.json(evidence / "private-environment-before.json") ==
             inputs.json(evidence / "private-environment-after.json") ==
             before["complete_historical_private_environment"],
         "full actual local and historical private manifests and original verification reports")
    actual = before["complete_current_environment"]
    historical = before["complete_historical_private_environment"]
    need(set(actual) == set(historical)
         and all(actual[key] == historical[key] for key in actual if key != "copied_manifest_sha256")
         and actual["copied_manifest_sha256"] == before["current_manifest_identity"]["sha256"]
         and len(before["complete_current_private_files"]) == before["exact_private_file_count"] ==
             actual["installation_files"],
         "all original live private verification fields and complete current file count")
    for relative,row in before["complete_current_private_files"].items():
        path = prefix / relative
        expected = archive_file(path,outer,inputs)
        name = archive_name(path,outer)
        need(expected == {key:row[key] for key in ("bytes","sha256")}
             and int(outer["complete_original_member_inventory"][name]["mode"],8) == row["mode"],
             "every retained historical local private byte and mode equals the complete numerical artifact")
    return before


def supervise_group(suite,launch,reports,inputs,binary,candidate,reference,domain_reference,group):
    planned = launcher.stages(binary,candidate,reference,suite,domain_reference,"group",group)
    need(len(planned) == len(launch["stages"]) == launch["planned_stages"] == 2,
         "exact native and full physical replay processes for one complete session group")
    results = {}
    for (name,file,args,timeout),saved in zip(planned,launch["stages"],strict=True):
        directory = suite / "processes" / name
        receipt = inputs.json(directory / "runner.json")
        argv = [sys.executable,"-I","-S","-B",str(file),*args]
        need(saved["name"] == name and saved["argv"] == receipt["argv"] == argv
             and saved["timeout_seconds"] == receipt["timeout_seconds"] == timeout == 7200
             and saved["actual_pid"] == receipt["pid"]
             and saved["actual_status"] == reports[name]["status"] == GROUP_STATUSES[name]
             and saved["result"] == identity(suite / name / "report.json")
             and admission.reference.completed(receipt,directory,inputs) == saved["receipt"],
             "actual physical group entry, full unchanged deadline, real PID and both complete EOF streams")
        results[name] = saved
    return results


def bind(group_suites,group_restorations,auxiliary_launch,auxiliary_outer,binary,candidate,
         reference,domain_reference,build,provenance,inputs,joined):
    need(len(group_suites) == len(group_restorations) == 4,
         "exactly four complete selected-session artifacts, not a shortened population")
    recipes = program.fixtures.cases()
    partition = plan.partition(recipes)
    codes = source_codes()
    census = program.predicate_census(program)
    expected_native = program.predicates.assert_actual_module(native_entry)
    expected_source = auxiliary_launch["complete_receiving_source"]
    expected_guard = auxiliary_launch["actual_receiving_guard_CodeTypes"]
    expected_modules = auxiliary_launch["actual_receiving_modules"]
    common = common_archive(auxiliary_launch,auxiliary_outer,inputs)
    auxiliary_private = private_receipt(auxiliary_launch,auxiliary_outer,inputs)
    artifact_ids = {auxiliary_outer["producer"]["artifact_id"]}
    retained, inventories, stage_receipts = [], {}, {}
    all_native_sessions, all_pure_sessions, total = [], [], collections.Counter()
    native_streams = []
    for group,(suite_arg,restore_arg) in enumerate(zip(group_suites,group_restorations,strict=True)):
        suite = Path(suite_arg).resolve(strict=True)
        outer = outer_receipt(restore_arg,"join-session-group",inputs)
        need(outer["producer"]["artifact_id"] not in artifact_ids,
             "all four group and auxiliary production archives are distinct actual artifacts")
        artifact_ids.add(outer["producer"]["artifact_id"])
        launch_path = suite / "report.json"
        archive_file(launch_path,outer,inputs)
        launch = inputs.json(launch_path)
        selection = plan.select(recipes,group)
        selected = selection["selected"]
        need(launch["schema"] == "heptatorch.scoped-main-typed-triangle.groups-supervised.v1"
             and launch["status"] == "PASS_SUPERVISED_COMPLETE_TYPED2877_SESSION_GROUP"
             and launch["mode"] == "group" and launch["group"] == group
             and launch["production_functions"] == 2877
             and launch["production_source"] == admission.SOURCE
             and launch["historical2492_prestate_identity_claimed"] is False
             and launch["frozen_first16_native_qualification_transferred"] is False
             and launch["frozen_auxiliary_native_qualification_transferred"] is False
             and launch["complete_session_partition"] == selection
             and launch["whole3104_execution_claimed_by_this_process"] is False
             and launch["complete_receiving_source"] == expected_source
             and launch["actual_receiving_guard_CodeTypes"] == expected_guard
             and launch["actual_receiving_modules"] == expected_modules
             and launch["actual_launcher_entry"] == codes["launcher"]
             and launch["all_inputs_unchanged"] is True,
             "complete exact group role, original membership, live entry and whole source gates")
        for path,fact in launch["complete_inputs"].items():
            original.bind_stream(path,fact,inputs)
        binding.require_local(launch["build"],launch["post_execution_build"])
        need(launch["complete_build_content"] == binding.require_same_content(launch["build"],build)
             and launch["build_content_projection_scope"] == binding.scope(),
             "full group physical receipts and explicitly validated same content/modes")
        need(common_archive(launch,outer,inputs) == common,
             "every actual group used the same entire common cold and fresh-reference artifact")
        local_private = private_receipt(launch,outer,inputs)
        need(local_private["historical_manifest_identity"] == auxiliary_private["historical_manifest_identity"]
             and local_private["complete_historical_manifest"] == auxiliary_private["complete_historical_manifest"]
             and local_private["complete_historical_private_environment"] ==
                 auxiliary_private["complete_historical_private_environment"],
             "all groups retain the same full historical private reference without equating host-specific current inodes")
        reports = {}
        for name in GROUP_STATUSES:
            report_path = suite / name / "report.json"
            archive_file(report_path,outer,inputs)
            reports[name] = inputs.json(report_path)
        native,pure = reports["native"],reports["replay"]
        stage_receipts[str(group)] = supervise_group(suite,launch,reports,inputs,binary,candidate,
                                                     reference,domain_reference,group)
        need(native["build"] == native["post_execution_build"] == pure["build"] ==
             pure["post_readback_build"] == launch["build"]
             and pure["complete_original_native_physical_build"] == native["build"]
             and pure["complete_original_native_post_physical_build"] == native["post_execution_build"]
             and pure["complete_build_content"] == binding.content_build(native["build"])
             and pure["build_content_projection_scope"] == binding.scope(),
             "all native/pure local physical admissions remain whole and identical on their actual host")
        need(native["schema"] == "heptatorch.scoped-main-typed-triangle.groups-native.v1"
             and pure["schema"] == "heptatorch.scoped-main-typed-triangle.groups-replay.v1"
             and native["production_functions"] == pure["production_functions"] == 2877
             and native["production_source_sha256"] == pure["production_source_sha256"] == admission.SOURCE["sha256"]
             and native["historical2492_prestate_identity_claimed"] is pure["historical2492_prestate_identity_claimed"] is False
             and native["frozen_first16_or_auxiliary_qualification_transferred"] is
                 pure["frozen_first16_or_auxiliary_qualification_transferred"] is False
             and native["group"] == pure["group"] == group
             and native["complete_session_partition"] == pure["complete_session_partition"] == selection
             and native["cases"] == pure["cases"] == native["planned_cases"] == selected["selected_cases"]
             and native["planned_sessions"] == pure["native_sessions"] == selected["selected_sessions"]
             and [row["directory"] for row in native["sessions"]] ==
                 [row["directory"] for row in pure["sessions"]] == selected["session_names"]
             and native["reference"] == pure["reference"] == provenance
             and native["population_sha256"] == pure["population_sha256"] == program.fixtures.digest(recipes)
             and native["coverage"] == pure["coverage"] == program.fixtures.coverage(recipes)
             and native["counts"] == pure["counts"],
             "all selected original complete sessions, full reference, global population and actual result counts")
        plan.require_counts(native["counts"],group,native["cases"],len(native["sessions"]))
        need(native["explicit_activation_frames"] == pure["explicit_activation_frames"] == selected["selected_sessions"]
             and native["activation_record"] == pure["activation_record"] == list(plan.ACTIVATION)
             and native["activation_frames_in_original_numerical_counters"] is
                 pure["activation_frames_in_original_numerical_counters"] is False
             and launch["main_session_activation_frames"] == selected["selected_sessions"]
             and launch["separate_resource_activation_frames"] == launch["noncontiguous_v2_activation_frames"] == 0,
             "exact independently retained main-session activations, separate from original numerical counters")
        for actual_session,pure_session in zip(native["sessions"],pure["sessions"],strict=True):
            need(actual_session["explicit_activation_frames"] == pure_session["explicit_activation_frames"] == 1
                 and actual_session["explicit_activation"] == pure_session["explicit_activation"],
                 "every complete activation response and before/after actual Owner receipt agrees with raw pure replay")
        need(native["actual_predicates_before"] == native["actual_predicates_after"] ==
                 pure["actual_predicates"] == census
             and native["actual_entry_predicates_before"] == native["actual_entry_predicates_after"] ==
                 pure["original_native_entry_predicates"] == expected_native,
             "whole original numerical program and every actual selected native CodeType")
        need(native["native_executed"] is True and native["actual_Torch_compared"] is True
             and pure["all_complete_original_frames_and_Owners_consumed"] is True
             and pure["all_raw16_values_layouts_Versions_lifetimes_and_controls_replayed"] is True
             and pure["native_executed_by_reader"] is pure["actual_Torch_executed_by_reader"] is False
             and pure["original_evidence_modified"] is False
             and native["all3104_reference_rows_read_in_original_order_through_EOF"] is
                 pure["all3104_reference_rows_read_in_original_order_through_EOF"] is True
             and native["complete_original_3104_execution_claimed_by_this_group"] is
                 pure["complete_original_3104_execution_claimed_by_this_group"] is False,
             "actual native and unchanged full physical replay remain distinct from complete reference reads")
        inventory = original.bind_inventory(suite / "native",pure["original_inventory"],inputs)
        need(pure["original_report"] == identity(suite / "native/report.json")
             and pure["complete_original_files"] == inventory["files"]
             and pure["complete_original_bytes"] == inventory["bytes"],
             "every complete original native file and full pure replay inventory")
        for key in ("frames","owner_observations","rollback_frames"):
            need(sum(row[key] for row in native["sessions"]) == native[key] == pure[key] ==
                 sum(row[key] for row in pure["sessions"]), "whole selected " + key + " population")
        total.update(native["counts"])
        all_native_sessions.extend(native["sessions"])
        all_pure_sessions.extend(pure["sessions"])
        inventories[str(group)] = inventory
        native_streams.append(suite / "native/cases.jsonl")
        retained.append(dict(group=group, complete_launch=launch, native=native, replay=pure,
                             complete_outer_restoration=outer))
    need(len(artifact_ids) == 5 and common["producer"]["artifact_id"] not in artifact_ids,
         "one distinct common reference artifact and exactly five distinct complete production artifacts")
    all_native_sessions.sort(key=lambda row:row["directory"])
    all_pure_sessions.sort(key=lambda row:row["directory"])
    need([row["directory"] for row in all_native_sessions] ==
         [row["directory"] for row in all_pure_sessions] == partition["ordered_session_names"]
         and len(all_native_sessions) == 194,
         "all194 original session names occur exactly once in the full original global order")
    joined = Path(joined)
    joined.mkdir(parents=True,exist_ok=False)
    before_streams = [identity(path) for path in native_streams]
    with contextlib.ExitStack() as stack:
        streams = [stack.enter_context(path.open("rb")) for path in native_streams]
        with (joined / "cases.jsonl").open("xb") as output:
            for index,recipe in enumerate(recipes):
                group = (index // 16) % 4
                raw = streams[group].readline()
                need(raw.endswith(b"\n") and raw.strip(), "one entire real group result for each original case")
                value = json.loads(raw)
                need(raw == (canonical(value)+"\n").encode() and value["id"] == recipe["id"]
                     and value["index"] == index and value["session"] == "batch-"+format(index//16,"04d"),
                     "join full raw native result lines in their original global order without projection")
                output.write(raw)
            need(all(stream.read() == b"" for stream in streams),
                 "all four actual native result streams reach EOF with no missing or extra line")
    need([identity(path) for path in native_streams] == before_streams
         and source_codes() == codes and program.predicate_census(program) == census,
         "all original native result bytes and actual complete source predicates remain unchanged")
    first_native,first_pure = retained[0]["native"],retained[0]["replay"]
    shared_native = ("reference","actual_predicates_before","actual_predicates_after",
                     "actual_entry_predicates_before","actual_entry_predicates_after",
                     "population_sha256","coverage","native_executed","actual_Torch_compared")
    shared_pure = ("reference","actual_predicates","original_native_entry_predicates",
                   "population_sha256","coverage","all_complete_original_frames_and_Owners_consumed",
                   "all_raw16_values_layouts_Versions_lifetimes_and_controls_replayed",
                   "native_executed_by_reader","actual_Torch_executed_by_reader","original_evidence_modified")
    native = {key:first_native[key] for key in shared_native}
    pure = {key:first_pure[key] for key in shared_pure}
    need(all(all(row["native"][key] == native[key] for key in shared_native)
             and all(row["replay"][key] == pure[key] for key in shared_pure) for row in retained),
         "only explicitly enumerated invariant whole predicates are shared by all four actual groups")
    native.update(cases=sum(row["native"]["cases"] for row in retained),
        planned_sessions=sum(row["native"]["planned_sessions"] for row in retained),
        sessions=all_native_sessions,counts=dict(sorted(total.items())))
    native["explicit_activation_frames"] = sum(row["native"]["explicit_activation_frames"] for row in retained)
    pure["explicit_activation_frames"] = sum(row["replay"]["explicit_activation_frames"] for row in retained)
    need(native["explicit_activation_frames"] == pure["explicit_activation_frames"] == 194,
         "all194 original complete sessions each record one explicit activation in both actual and pure execution")
    pure.update(cases=sum(row["replay"]["cases"] for row in retained),
        native_sessions=sum(row["replay"]["native_sessions"] for row in retained),
        sessions=all_pure_sessions,counts=dict(sorted(total.items())),
        complete_owner_bytes_read=sum(row["replay"]["complete_owner_bytes_read"] for row in retained))
    for key in ("frames","owner_observations","rollback_frames"):
        native[key] = sum(row["native"][key] for row in retained)
        pure[key] = sum(row["replay"][key] for row in retained)
    return dict(schema="heptatorch.scoped-main-typed-triangle.groups-join.v1",
        native=native,replay=pure,complete_actual_group_records=retained,
        complete_native_inventories=inventories,complete_group_processes=stage_receipts,
        complete_common_archive=common,complete_source_CodeTypes=codes,
        all_original_group_physical_builds_bound=True,
        every_original_session_preserved=True,session_count=194,case_count=3104,
        main_session_activation_frames=194,activation_record=list(plan.ACTIVATION),
        activation_frames_in_original_numerical_counters=False,production_functions=2877,
        production_source=admission.SOURCE,historical2492_prestate_identity_claimed=False,
        old_native_qualification_transferred=False,
        result_streams=before_streams,joined_actual_case_stream=identity(joined / "cases.jsonl"),
        aggregation_is_explicit_and_not_a_synthetic_single_native_process=True,
        native_executed=False,Torch_executed=False)
