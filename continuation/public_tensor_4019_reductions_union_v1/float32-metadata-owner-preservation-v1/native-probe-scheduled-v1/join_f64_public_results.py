"""Re-read both independently bounded actual public call forms and join strict rows."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types


def verify_owner_successor_provenance(base, terminal, proof, profile):
    expected = {"owner_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta","blob_sha":"00ea4f1eae4724c56de25c64774f6ed63fc43bb0","bytes":49592,"sha256":"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f"},"owner_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"737e48f1449c8499f2ccc926f09e4f25c0234c32","bytes":62485,"sha256":"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984"},"complete_unit_inputs":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"746b217187595d54a2db4aa83a940e3bdd0d7f5b","bytes":153001,"sha256":"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8"}}
    profiles = {"public4019-float32-metadata-owner-candidate-v1":"heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1","float32-metadata-owner-original-core-suites-v1":"heptatorch.float32-metadata-owner-preservation.complete-core-candidate-native-admission.v1"}
    base.need(type(profile) is str and profile in profiles,
              "one explicitly fixed current Owner successor profile")
    base.need(type(terminal) is dict and type(proof) is dict,
              "complete terminal and independently admitted build proof")
    base.need(terminal.get("owner_successor_profile") == profile
              and proof.get("schema") == profiles[profile]
              and proof.get("status") == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
              and terminal.get("original_Owner_source_unchanged") is False
              and proof.get("original_Owner_source_unchanged") is False
              and proof.get("exact_owner_successor_verified") is True
              and proof.get("all63_predecessor_non_owner_units_unchanged") is True
              and terminal.get("complete_original_build_readback") == proof,
              "exact current profile and full terminal/build Owner provenance join")
    for field, terminal_field in (("owner_source", "owner_successor_source"),
                                  ("owner_component", "owner_successor_component"),
                                  ("complete_unit_inputs", "owner_successor_complete_units")):
        base.need(proof.get(field) == terminal.get(terminal_field) == expected[field],
                  "full path/blob/bytes/SHA Owner successor provenance " + field)
    return True

def need(ok, message):
    if not ok:
        raise ValueError("public mean actual join: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__,
                message=str(error), traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error, "__notes__", ())))


def verify_collection(base, driver, root, F, fixture, form, path):
    raw, fact = base.whole(path)
    report = driver.decode(raw)
    need(report["schema"] == "heptatorch.f64.mean-ad.actual-public-collection.v1"
         and report["status"] == "PASS_ISOLATED_PUBLIC_MEAN_COMPLETE75X2_STRICT_COMPARISON"
         and report["fixture"] == fixture and report["public_call_form"] == form
         and report["public_plan"] == F["public_plan"]
         and report["public_suite"] == F["programs"]["public_suite"]
         and report["common_build_fixture"] == F["common_build_fixture"]
         and report["candidate"] == F["candidate"] and report["component"] == F["component"]
         and report["complete_driver_identity"] ==
             {key: F["programs"]["driver"][key] for key in ("bytes", "sha256", "blob_sha")},
         "whole exact actual public collector and fixed input identities")
    need(report["actual_Torch_reference_processes"] == 1
         and report["actual_native_Runtime_processes"] == 2
         and report["actual_native_paired_cases"] == 150
         and report["actual_native_only_controls"] == 48
         and report["complete_original_empty_Owner_proofs"] == 2
         and report["actual_cold_paired_observations_equal"] is True
         and report["complete_retention_errors"] == [] and report["primary_present"] is False
         and report["actual_CPython"] is True and report["actual_Torch_in_collector"] is False
         and report["canonical_installation_modified"] is False
         and report["candidate_installation_admitted"] is False
         and report["Runtime_loading_layer_derived"] is True
         and report["Tensor_operations_unchanged"] is False
         and report["complete_package_before_and_after_rechecked"] is True
         and report["original_private_eleven_checks_unchanged"] is True
         and report["old_image_qualification_transferred"] is False
         and report["mean_application_qualified"] is False
         and report["full_PyTorch_qualification"] is False
         and report["Tensor_methods_simulated"] is False,
         "actual two-cold75/24/1 finite public scope and all original terminal flags")
    processes = report["complete_processes"]
    need(len(processes) == 3 and [row["name"] for row in processes] ==
         ["torch", "native-a", "native-b"],
         "exact one original Torch and two original native child processes")
    children = {}
    for row in processes:
        need(row["status"] == "PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK"
             and row["complete_original_supervisor"]["timeout_seconds"] == 600
             and row["argv"].count("--call-form") == 1
             and row["argv"][row["argv"].index("--call-form") + 1] == form,
             "one actual explicit public form under each unchanged600-second child deadline")
        child_fact = row["complete_child_report"]
        child_path = Path(child_fact["path"])
        child_path.relative_to(path.parent / "children")
        child_raw, child_again = base.whole(child_path, child_fact["identity"])
        need(child_again == child_fact, "whole original physical child record unchanged")
        child = driver.decode(child_raw)
        need(child["status"] == "PASS_ACTUAL_FINITE_CANDIDATE_CHILD"
             and child["public_call_form"] == form
             and child["actual_CPython"] is True and child["primary_present"] is False
             and child["complete_retention_errors"] == [],
             "complete public child terminal")
        suite_fact = child["complete_suite_report"]["fact"]
        suite_raw, suite_again = base.whole(suite_fact["path"], suite_fact["identity"])
        suite = driver.decode(suite_raw)
        need(suite_again == suite_fact and suite == child["complete_suite_report"]["value"],
             "complete independently re-read actual public suite")
        children[row["name"]] = suite
        if row["backend"] == "native":
            bound = child["complete_public_binding"]
            need(bound["complete_initializer_executed"] is True
                 and bound["manual_export_alias_assigned"] is False
                 and bound["original_absolute_imports_executed"] is True
                 and bound["sys_path_restored"] is True
                 and child["isolated_candidate_modules_removed"] is True
                 and set(child["complete_removed_candidate_modules"]) ==
                     set(bound["complete_import_namespace_names"]),
                 "both public files actually loaded and every original import namespace removed")
    comparisons = report["complete_comparison_reports"]
    need(len(comparisons) == 2 and [row["side"] for row in comparisons] == ["a", "b"],
         "both independent cold comparison files")
    flattened = []
    for row in comparisons:
        comparison_path = Path(row["fact"]["path"])
        comparison_path.relative_to(path.parent)
        raw, actual = base.whole(comparison_path, row["fact"]["identity"])
        compared = driver.decode(raw)
        need(actual == row["fact"] and compared == row["value"],
             "whole comparison file and collector return agree")
        need(compared["schema"] == "heptatorch.f64.mean-ad.public-entry-comparison.v1"
             and compared["status"] == "PASS_COMPLETE_EXACT_PUBLIC_MEAN_CASES"
             and compared["public_call_form"] == form
             and compared["original_71_case_comparator_unchanged"] is True
             and compared["tolerance_used"] is False
             and compared["source_predictions_used_as_oracle"] is False
             and compared["NaN_class_only_original_payloads_retained"] is True
             and compared["full_F64_mean_equivalence_claimed"] is False,
             "strict actual public comparison with all original bits and payload custody")
        original = compared["complete_original_AD_comparison"]
        need(original["schema"] == "heptatorch.f64.mean-ad.strict-paired-comparison.v1"
             and original["status"] == "PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES"
             and original["finite_infinity_signed_zero_original_bits_compared"] is True
             and original["NaN_class_only_in_comparison_original_payloads_retained_in_reports"] is True
             and original["tolerance_used"] is False
             and original["source_predictions_used_as_oracle"] is False
             and len(original["complete_comparisons"]) == 71,
             "the unchanged original complete71 comparator result is retained")
        rows = compared["complete_comparisons"]
        need(len(rows) == 75 and [item["ordinal"] for item in rows] == list(range(75))
             and all(item["equal"] is True for item in rows),
             "all75 complete strict comparisons for this cold execution")
        native = children["native-" + row["side"]]
        torch = children["torch"]
        left = native["public_paired"] + native["complete_original_AD_suite_report"]["paired"]
        right = torch["public_paired"] + torch["complete_original_AD_suite_report"]["paired"]
        need(len(left) == len(right) == 75, "both complete original populations")
        for index, item in enumerate(rows):
            need(item["complete_native"] == left[index]
                 and item["complete_Torch"] == right[index] and left[index] == right[index],
                 "exact complete actual rows independent of declared equal flags")
            flattened.append(dict(side=row["side"], **item))
    need(flattened == report["complete_comparisons"] and len(flattened) == 150,
         "all complete two-cold comparison rows equal the physical collector")
    need(base.whole(path, fact["identity"])[1] == fact,
         "whole collection remains unchanged after independent join")
    return dict(form=form, collection_file=fact, actual_source=report["actual_native_source"],
                actual_image=report["actual_native_image"],
                common_build_fixture=report["common_build_fixture"],
                complete_comparisons=flattened,
                complete_original_empty_Owner_proofs=2, actual_native_only_controls=48,
                actual_native_Runtime_processes=2, actual_Torch_reference_processes=1)


FIXED = json.loads("{\"original_mean_join\":{\"path\":\"continuation/f64_mean_ad_v1/public-qualification-v1/join_public_results.py\",\"blob_sha\":\"ebd5e1a9873a39213019f39f1b7dcf2aff98cd63\",\"bytes\":14122,\"sha256\":\"5acfdbd493a10410c98178f7e77cf26b82c6b13362ef17b0d1ba3f69c9880cca\"},\"mean\":{\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_public_mean.py\",\"blob_sha\":\"2641d808e272ed45804feb49e6c6c1706a518537\",\"bytes\":111168,\"sha256\":\"94b6f66dd9da283991608f1754b8bd5b5b95ac92f7f651641f8741594ac6a091\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/mean-fixture-input.json\",\"blob_sha\":\"4f579fef9e53f06af5d5da947975315d95ad5c12\",\"bytes\":262147,\"sha256\":\"3b2f35c6041e8c8d5d027e9aaf2dc12f5f57ea2b2ea923a77da4de167b1618a2\"}},\"interfaces\":{\"driver\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_public_interfaces.py\",\"blob_sha\":\"95b280041740e37dcedff402f23f1ded12673971\",\"bytes\":100534,\"sha256\":\"eaf6524e7b84b391691ad4b135a5429a2b30f064b222ef7b230b95a0833497a0\"},\"fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/interfaces-fixture-input.json\",\"blob_sha\":\"e9488ac0081ae1fc718dad39f53196f9e80c0aef\",\"bytes\":248176,\"sha256\":\"d6d1e627f1e09936be3d87015b38a19d5b2aaef58d3f09dab45a119715e0b6e6\"}},\"terminal_provenance\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"b03668cbeb6cb5cb675ffe26a10b4b533e79ff17\",\"bytes\":9817,\"sha256\":\"52a31956beac5942903a4171bc325e980585d63719ab8a3043613e8268092c7c\"}}")


def fixed_source(root, pin):
    part = Path(pin["path"])
    need(not part.is_absolute() and ".." not in part.parts, "fixed relative SOURCE path")
    path = root / part
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical complete fixed source")
    raw = path.read_bytes()
    need(identity(raw) == {key:pin[key] for key in ("bytes", "sha256", "blob_sha")}
         and path.read_bytes() == raw, "whole fixed SOURCE identity: " + pin["path"])
    return raw


def load_context(root, family):
    pins = FIXED[family]
    body = fixed_source(root, pins["driver"])
    driver = types.ModuleType("combined_public_join_" + family)
    driver.__file__ = str(root / pins["driver"]["path"])
    exec(compile(body, driver.__file__, "exec", dont_inherit=True, optimize=0), driver.__dict__)
    fixed_source(root, pins["fixture"])
    F, fixture = driver.load_fixture(root, types.SimpleNamespace(fixture_sha256=pins["fixture"]["sha256"]))
    need(fixture == pins["fixture"] and F["programs"]["driver"] == pins["driver"],
         "one exact numerical driver and fixture, without caller overrides")
    base, adapter, env, helper = driver.boundary_environment(root, F, fixture,
                                                            "combined_join_" + family, False)
    canonical = driver.public_source_inputs(root, F)
    return dict(driver=driver, F=F, fixture=fixture, base=base, adapter=adapter,
                env=env, helper=helper, canonical=canonical)


def physical_json(context, path, fact=None):
    base, driver = context["base"], context["driver"]
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical actual report path")
    raw, actual = base.whole(path, None if fact is None else fact["identity"])
    need(fact is None or actual == fact, "complete original physical record remains unchanged")
    context["env"]["inputs"].bind(path, actual["identity"])
    return driver.decode(raw), actual, raw


def contained_fact(context, fact, directory):
    path = Path(fact["path"])
    path.relative_to(directory)
    need(path.resolve(strict=True) == path, "complete original member remains inside its physical scope")
    raw, actual = context["base"].whole(path, fact["identity"])
    need(actual == fact, "whole original member and physical identity")
    context["env"]["inputs"].bind(path, fact["identity"])
    return raw


def verify_preflight(context, parent, report, family):
    source = report["complete_source_preflight"]
    path = parent / "source-preflight" / "source-report.json"
    need(Path(source["fact"]["path"]) == path, "same-execution sibling SOURCE preflight")
    value, fact, unused = physical_json(context, path, source["fact"])
    need(value == source["value"] and value["fixture"] == context["fixture"]
         and value["actual_CPython"] is True and value["actual_Torch"] is False
         and value["actual_native"] is False and value["actual_supervised_smoke_processes"] == 1
         and value["controlled_process_fixtures"] == 32
         and value["compiled"] == [pin for pin in context["F"]["files"] if pin["path"].endswith(".py")],
         "complete original SOURCE preflight and every generated Python source")
    if family == "mean":
        need(value["schema"] == "heptatorch.f64.mean-ad.actual-public-source-preflight.v1"
             and value["status"] == "PASS_COMPLETE_PUBLIC_MEAN_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
             and value["original_Prepared_SOURCE_controls"] == 13
             and value["primary_present"] is False and value["complete_retention_errors"] == [],
             "unchanged original mean SOURCE and process preflight")
    else:
        need(value["schema"] == "heptatorch.public-interfaces.actual-source-preflight.v1"
             and value["status"] == "PASS_COMPLETE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"
             and value["public_source_fixture"] == context["F"]["public_source_fixture"]
             and value["source_only_qualification_transferred"] is False,
             "unchanged public11 SOURCE and process preflight")
    boundary = value["complete_boundary_source_controls"]
    control, control_fact, unused = physical_json(
        context, path.parent / "boundary-source-controls" / "report.json", boundary["fact"])
    need(control == boundary["value"]
         and control["status"] == "PASS32_CONTROLLED_PROCESS_REAL_FILE_IO_SOURCE_ONLY"
         and control["successful_cases"] == 32 and control["retention_errors"] == [],
         "whole already executed original32 SOURCE controls; no controls rerun by join")
    receipt = value["complete_smoke_process"]
    context["driver"].verify_process(context["base"], context["adapter"], context["env"],
        path.parent / "process-writer-reader-smoke", receipt, receipt["argv"], context["env"]["producer"])
    context["adapter"].recorded_inputs(context["env"], value["complete_original_inputs_after"])
    return dict(source_report=fact, complete_boundary_controls=control_fact)


def verify_package_and_build(context, out, report):
    base, driver, F = context["base"], context["driver"], context["F"]
    saved = report["complete_candidate_copy"]
    path = out / "candidate-copy-manifest.json"
    need(Path(saved["fact"]["path"]) == path, "same collector's original staged manifest")
    copied, fact, unused = physical_json(context, path, saved["fact"])
    need(copied == saved["value"] and copied["numerical_fixture"] == context["fixture"]
         and copied["public_source_fixture"] == F["public_source_fixture"]
         and copied["common_build_fixture"] == F["common_build_fixture"]
         and copied["candidate"] == F["candidate"] and copied["component"] == F["component"]
         and copied["candidate_initializer"] == F["programs"]["initializer"]
         and copied["canonical_installation_modified"] is False
         and copied["candidate_installation_admitted"] is False
         and copied["actual_native"] is False,
         "complete original candidate manifest has both exact fixture roles and pending qualification")
    package = out / "candidate-package"
    need(Path(copied["candidate_package_root"]) == package,
         "separate original package for this collector")
    rows, added = copied["complete_files"], copied["added_files"]
    need(len(rows) == 26 and len({row["relative"] for row in rows}) == 26
         and {row["relative"] for row in rows if row["changed"]} ==
             {"heptatorch/tensors.py", "heptatorch/__init__.py"}
         and len(added) == 3, "original26 staged files, exact two changes and three admission files")
    for row in rows:
        relative = Path(row["relative"])
        need(not relative.is_absolute() and ".." not in relative.parts,
             "closed original package member path")
        before = row["complete_before"]
        old, again = base.whole(before["path"], before["identity"])
        need(again == before and driver.identity(old) == row["original_identity"],
             "complete original package source remains unchanged")
        context["env"]["inputs"].bind(before["path"], before["identity"])
        current = contained_fact(context, row["complete_after"], package)
        need(Path(row["complete_after"]["path"]) == package / relative
             and driver.identity(current) == row["candidate_identity"]
             and (old != current) == row["changed"],
             "every whole staged file and exact changed-body declaration")
    contract = F["profile_contract"]
    expected = {
        "heptatorch/" + contract["qualifier_filename"]: F["programs"]["qualifier"],
        "heptatorch/" + contract["verifier_filename"]: F["programs"]["package_verifier"],
        "heptatorch/" + contract["filename"]: None,
    }
    need({row["relative"]:row["source_pin"] for row in added} == expected,
         "only the canonical qualifier, verifier and current profile were added")
    profile = copied["candidate_profile"]
    for row in added:
        raw = contained_fact(context, row["complete_after"], package)
        need(Path(row["complete_after"]["path"]) == package / row["relative"],
             "exact staged admission file path")
        if row["source_pin"] is None:
            need(driver.decode(raw) == profile, "whole physical runtime profile equals manifest")
        else:
            need(raw == fixed_source(context["env"]["producer"], row["source_pin"]),
                 "whole installed admission program equals fixed SOURCE")
    construction = driver.decode(fixed_source(context["env"]["producer"], F["source_construction"]))
    need(profile["schema"] == contract["schema"] and profile["status"] == contract["status"]
         and profile["fixture"] == F["public_source_fixture"]
         and profile["source"] == contract["strict_native_union_source"] == construction["candidate_source"]
         and profile["old_image_qualification_transferred"] is False
         and F["common_build_fixture"] == F["build_fixture"],
         "canonical PUBLIC SOURCE, strict4019 source and common numerical build")
    build = Path(profile["build"])
    need(build.is_absolute() and build.resolve(strict=True) == build and build.is_dir(),
         "canonical common actual build directory")
    raw, build_fact = base.whole(build / "build/result.json", profile["complete_build_report"])
    built = driver.decode(raw)
    context["env"]["inputs"].bind(build / "build/result.json", build_fact["identity"])
    need(built["schema"] == "heptatorch.float32-metadata-owner-preservation.actual-build.v1"
         and built["status"] == "PASS_FLOAT32_METADATA_OWNER_SUCCESSOR_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION"
         and built["original_production_owners_unchanged"] is False
         and built["exact_owner_successor_verified"] is True
         and built["owner_component"] == F["owner_component"]
         and built["source_qualification"]["complete_unit_inputs"] == F["complete_unit_inputs"]
         and built["all63_predecessor_non_owner_units_unchanged"] is True
         and built["fixture_input"] == {key:F["common_build_fixture"][key] for key in ("bytes", "sha256")}
         and built["candidate_source"] == profile["source"]
         and built["actual_cold_processes"] == 130 and len(built["cold"]) == 2
         and built["cold"][0]["image"] == built["cold"][1]["image"] == built["image"] == profile["native"]
         and built["error"] is None and built["historical_native_qualification_transferred"] is False
         and built["native_application_executed"] is False,
         "same complete actual130-process two-cold build, with no numerical claim transferred")
    return dict(manifest=saved, profile=profile, build_report=build_fact, build=built)


def verify_progress_records(context, value, directory, label):
    records = value["complete_progress_records"]
    need(type(records) is list and bool(records), "complete original progress population")
    if records:
        need([row["sequence"] for row in records] == list(range(len(records))),
             "complete original progress sequence")
        for row in records:
            path = directory / "driver-progress" / ("%06d.json" % row["sequence"])
            need(Path(row["fact"]["path"]) == path, "original progress stays with its collector or child")
            progress, unused, raw = physical_json(context, path, row["fact"])
            need(progress["schema"] == "heptatorch.public11.progress-observation.v1"
                 and progress["sequence"] == row["sequence"] and progress["phase"] == row["phase"]
                 and progress["event"] == row["event"] and progress["label"] == label
                 and progress["context"]["fixture"] == context["fixture"]
                 and progress["observation_only"] is True and progress["qualification_granted"] is False
                 and progress["original_numerical_verdict_changed"] is False,
                 "complete retained original progress, never a numerical substitute")
    return len(records)


def verify_native_readback(context, child_out, child, suite, side, package, family, wire_pin):
    base, driver, F, adapter, env = (context[k] for k in ("base", "driver", "F", "adapter", "env"))
    profile = package["profile"]
    source = {key:profile["source"][key] for key in ("bytes", "sha256")}
    actual = child["complete_actual_binding"]
    need(child["actual_Torch"] is False and child["actual_native"] is True
         and child["original_Runtime_closed"] is True and child["original_dtype_closed"] is True
         and child["isolated_candidate_modules_removed"] is True
         and child["complete_candidate_copy"] == package["manifest"]
         and child["actual_native_image"] == profile["native"]
         and actual["source"] == source and actual["native"] == profile["native"]
         and actual["cold_side"] == side and actual["actual_Runtime_constructor_returned"] is True
         and actual["public_source_fixture"] == F["public_source_fixture"]
         and actual["build_fixture"] == F["common_build_fixture"]
         and actual["source_construction"] == F["source_construction"]
         and actual["union_source_inputs"] == F["union_source_inputs"]
         and actual["public_runtime_component"] == F["runtime_loading_component"]
         and actual["source_only_qualification_transferred"] is False
         and actual["numerical_qualification_granted_by_admission"] is False,
         "actual constructor and closed Runtime retain this exact canonical SOURCE and common build")
    public = child["complete_public_binding"]
    need(public["status"] == "PASS_COMPLETE_PUBLIC_PACKAGE_INITIALIZER"
         and public["complete_initializer_executed"] is True and public["Runtime_load_replaced"] is False
         and public["manual_export_alias_assigned"] is False
         and public["caller_cleanup_namespace_extended"] is True
         and public["errors"] == [] and public["namespace_cleanup_errors"] == []
         and public["complete_initializer"]["identity"] ==
             {key:F["programs"]["initializer"][key] for key in ("bytes", "sha256", "blob_sha")}
         and set(child["complete_removed_candidate_modules"]) == set(public["complete_import_namespace_names"])
         and public["original_absolute_imports_executed"] is True and public["sys_path_restored"] is True,
         "complete original initializer execution and namespace cleanup")
    readback = child["complete_original_native_readback"]
    need(readback["status"] == "PASS_COMPLETE_ORIGINAL_RUNTIME_AND_OWNER_READBACK"
         and readback["actual_original_runtime_terminal_checked"] is True
         and readback["original_Runtime_overridden"] is False and readback["original_Session_overridden"] is False
         and readback["Tensor_methods_simulated"] is False,
         "the complete original closed Runtime readback")
    files = {}
    for role in ("runtime_report", "runtime_state", "original_event_readback", "original_event_log",
                 "original_transport", "complete_requests", "complete_responses", "receipt_file"):
        files[role] = contained_fact(context, readback[role], child_out)
    need(driver.decode(files["receipt_file"]) == {key:value for key,value in readback.items() if key != "receipt_file"},
         "the original complete readback receipt equals the returned readback")
    for fact in readback["complete_Owner_CAS_files"]:
        contained_fact(context, fact, child_out / "native-adapter" / "owner-cas")
    journal = driver.module(env["producer"], F["original_journal"], "combined_join_original_journal_" + side)
    events = journal.read_event_log(Path(readback["original_event_log"]["path"]),
                                   readback["original_event_log"]["identity"], require_terminal=True)
    terminal, state = driver.decode(files["runtime_report"]), driver.decode(files["runtime_state"])
    saved, transport = driver.decode(files["original_event_readback"]), driver.decode(files["original_transport"])
    need(Path(readback["runtime_report"]["path"]) == child_out / "original-runtime/runtime.json"
         and events == saved and terminal["complete_request_events"] == events["complete_request_events"]
         and events["open_ordinal"] is None and events["started"] == events["finished"]
         and terminal["source"] == source and terminal["native"] == profile["native"]
         and terminal["side"] == side and terminal["native_exit_code"] == 0,
         "independent original complete journal and exact same child's terminal")
    wanted = "CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
    need(terminal["schema"] == "heptatorch.public.module-state-runtime.v1"
         and state["schema"] == "heptatorch.public.tensor-runtime-live-state.v1"
         and terminal["status"] == state["status"] == wanted
         and terminal["closed"] is True and state["closed"] is True
         and not terminal["broken_transport"] and not state["broken_transport"]
         and terminal["errors"] == state["errors"] == []
         and terminal["pending_release_count"] == state["pending_release_count"] == 0
         and terminal["tracked_public_handles"] == [] and state["tracked_public_handle_count"] == 0
         and terminal["native_exit_code"] == state["native_exit_code"] == 0,
         "all original physical terminal and live-state predicates")
    writer = readback["original_closed_writer_state"]
    need(writer["closed"] is True and not writer["failed"] and writer["open_ordinal"] is None
         and writer["started"] == writer["finished"] and writer["records"] == 2 * writer["finished"]
         and state["journal"] == writer and events["identity"] == writer["identity"]
         and events["all_complete_records_read"] is True and events["expected_identity_checked"] is True
         and terminal["child_pid"] == state["child_pid"] == transport["pid"]
         and terminal["native_frames"] == state["native_frames"] == transport["frames"]
             == writer["finished"] == len(events["complete_request_events"])
         and transport["frames"] > 0 and transport["exit_code"] == 0
         and transport["responses_before_stdin_eof"] is True
         and transport["executable_sha256"] == terminal["native"]["sha256"],
         "whole original closed journal, transport EOF, process and nonzero frame population")
    native_adapter = driver.module(env["producer"], F["programs"]["native_adapter"],
                                   "combined_join_original_native_adapter_" + side)
    wire = driver.module(env["producer"], wire_pin, "combined_join_original_wire_" + side)
    verifier = types.SimpleNamespace(base=base, runtime=types.SimpleNamespace(_wire=wire))
    frames = native_adapter.NativeAPI._verify_frames(
        verifier, files["complete_requests"], files["complete_responses"], events["complete_request_events"], transport)
    need(frames == readback["complete_actual_frame_checks"],
         "unchanged original pure frame validator on complete stored streams; no live process access")
    proof = terminal["complete_original_build_readback"]
    verify_owner_successor_provenance(base, terminal, proof,
        "public4019-float32-metadata-owner-candidate-v1")
    need(driver.identity(base.encode(proof)) == actual["complete_admission_identity"]
         and proof["schema"] == "heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1"
         and proof["status"] == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
         and proof["source"] == source and proof["native"] == profile["native"] and proof["cold_side"] == side
         and proof["fixture"] == F["public_source_fixture"] and proof["build_fixture"] == F["common_build_fixture"]
         and proof["source_construction"] == F["source_construction"]
         and proof["union_source_inputs"] == F["union_source_inputs"]
         and proof["public_runtime_component"] == F["runtime_loading_component"]
         and proof["complete_gate_report"] == package["build_report"]["identity"]
         and proof["complete_cold_audits"] == package["build"]["cold"]
         and proof["public_surface_exactly_composed"] is True
         and proof["public_parent_routes_replayed"] == ["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical","scalar_owner_canonical","f64_metadata_owner_canonical"]
         and proof["original_Owner_source_unchanged"] is False
         and proof["original_Session_source_unchanged"] is True
         and proof["original_EventJournal_source_unchanged"] is True
         and proof["Runtime_loading_layer_derived"] is True and proof["Tensor_operations_unchanged"] is False
         and proof["mean_application_qualified"] is False and proof["actual_native_application"] is False
         and proof["actual_Torch"] is False and proof["old_image_qualification_transferred"] is False,
         "the child's entire actual admission joins the same two physical cold build audits")
    observer, observer_inputs = driver.initialize_observer(env["producer"], F)
    native_common = driver.module(env["producer"], F["native_observer"]["common"],
                                  "combined_join_original_native_physical_" + side)
    for records in (child["complete_original_observer_inputs"], proof["complete_inputs_after"]):
        need(type(records) is dict and bool(records), "complete original observer/admission input custody")
        for path, fact in records.items():
            unused, again = native_common.regular(Path(path), fact["identity"])
            need(again == fact, "whole original native input physical identity")
            env["inputs"].read(Path(path), fact["identity"])
    if family == "mean":
        original = suite["complete_original_AD_suite_report"]
        empty = [original["empty_after_all_cases"]]
        checkpoints = [child["complete_initial_Owner"]]
        checkpoints += [row["complete_original_checkpoint"] for row in suite["checkpoints"]]
        checkpoints += [row["complete_original_checkpoint"] for row in original["checkpoints"]]
        checkpoints += [original["empty_after_all_cases"]["checkpoint"]]
    else:
        empty = [suite["empty_after_all_paired_cases"]]
        empty += [row["actual_original_empty_Owner"] for row in suite["native_only_controls"]]
        checkpoints = [row["receipt"] for row in suite["checkpoints"]]
        checkpoints += [row["checkpoint"] for row in empty]
        checkpoints.sort(key=lambda row: row["sequence"])
    need(readback["complete_empty_Owner_checks"] == empty
         and len(empty) == (1 if family == "mean" else 3),
         "every original empty Owner proof is the exact complete suite return")
    for row in empty:
        raw = contained_fact(context, row["receipt_file"], child_out / "native-adapter" / "empty-proofs")
        need(driver.decode(raw) == {key:value for key,value in row.items() if key != "receipt_file"}
             and row["status"] == "PASS_ORIGINAL_EMPTY_PUBLIC_AND_GRAPH"
             and row["complete_original_observer_proof"] == {"live_tensor_slots":0, "live_descriptors":[]},
             "whole physical empty Owner proof and original status")
        owner = row["checkpoint"]["owner_file"]
        need(owner in readback["complete_Owner_CAS_files"], "empty proof uses retained original Owner CAS")
        owner_raw = contained_fact(context, owner, child_out / "native-adapter" / "owner-cas")
        need(observer.Memory(owner_raw).empty_public_and_graph() == row["complete_original_observer_proof"],
             "unchanged original empty predicate on complete stored Owner bytes only")
    prefixes = readback["complete_checkpoint_prefix_checks"]
    need(readback["checkpoint_count"] == len(checkpoints) == len(prefixes),
         "complete suite checkpoints and physical readback population")
    for sequence, (row, prefix) in enumerate(zip(checkpoints, prefixes, strict=True)):
        need(row["sequence"] == prefix["sequence"] == sequence
             and row["label"] == prefix["label"] and prefix["complete_prefix_equal"] is True
             and row["journal_prefix"]["identity"] == prefix["identity"],
             "original complete checkpoint sequence and committed prefix")
        count = prefix["identity"]["bytes"]
        need(type(count) is int and 0 <= count <= len(files["original_event_log"])
             and base.identity(files["original_event_log"][:count]) == prefix["identity"],
             "whole original committed journal prefix remains unchanged")
        raw = contained_fact(context, row["receipt_file"], child_out / "native-adapter" / "checkpoints")
        need(driver.decode(raw) == {key:value for key,value in row.items() if key != "receipt_file"}
             and row["owner_file"] in readback["complete_Owner_CAS_files"]
             and row["owner_file"]["identity"] == row["owner"]["identity"]
             and row["original_Owner_read"] is True and row["native_request_sent"] is False,
             "complete original checkpoint receipt and whole Owner identity")
    observer_inputs.recheck()
    return dict(cold_side=side, binding=actual, runtime_report=readback["runtime_report"],
                complete_runtime_readback=readback["receipt_file"], empty_Owner_proofs=empty,
                original_frame_count=len(frames), original_checkpoint_count=len(checkpoints),
                actual_build_report=package["build_report"],
                complete_cold_audits_identity=base.identity(base.encode(proof["complete_cold_audits"])))


def verify_children(context, out, report, package, family, form, wire_pin):
    base, driver, F, adapter, env, helper = (
        context[key] for key in ("base", "driver", "F", "adapter", "env", "helper"))
    root = env["producer"]
    plan = driver.decode(fixed_source(root, F["plan"]))
    public_plan = driver.decode(fixed_source(root, F["public_plan"])) if family == "mean" else None
    processes = report["complete_processes"]
    need(len(processes) == 3 and [row["name"] for row in processes] == ["torch", "native-a", "native-b"],
         "one actual original reference and two actual original native children")
    physical_processes, evidence, controls, empties, native = [], [], [], [], []
    for row, (name, backend, side) in zip(processes,
            (("torch", "torch", None), ("native-a", "native", "a"), ("native-b", "native", "b")), strict=True):
        need(row["backend"] == backend and row["side"] == side
             and row["status"] == "PASS_COMPLETE_ACTUAL_CHILD_AND_ORIGINAL_READBACK",
             "complete original successful child row and explicit backend/side")
        directory, child_out = out / "processes" / name, out / "children" / name
        argv = row["argv"]
        executable = Path(argv[0])
        need(executable.is_absolute() and executable.resolve(strict=True) == executable
             and executable.is_file() and not executable.is_symlink(),
             "original canonical child interpreter")
        flags = ["-I", "-B"] if backend == "torch" else ["-I", "-S", "-B"]
        expected = [str(executable), *flags, str(root / F["programs"]["driver"]["path"]),
                    "child", "--repository", str(root), "--fixture-sha256", context["fixture"]["sha256"],
                    "--backend", backend]
        if family == "mean":
            expected += ["--call-form", form]
        expected += ["--output", str(child_out)]
        if side is not None:
            expected += ["--side", side, "--candidate-manifest", package["manifest"]["fact"]["path"],
                         "--candidate-sha256", package["manifest"]["fact"]["identity"]["sha256"]]
        need(argv == expected, "exact original child command and this same-execution output directory")
        receipt = row["complete_original_supervisor"]
        streams = driver.verify_process(base, adapter, env, directory, receipt, argv, root)
        need(streams == row["complete_streams"], "all actual original supervisor streams independently reread")
        stored = row["complete_child_report"]
        child_fact = stored if family == "mean" else stored["fact"]
        need(Path(child_fact["path"]) == child_out / "child-report.json",
             "exact original child report path")
        child, child_fact, unused = physical_json(context, child_out / "child-report.json", child_fact)
        if family == "interfaces":
            need(child == stored["value"], "complete original interface child physical bytes equal collector return")
        need(child["schema"] == ("heptatorch.f64.mean-ad.actual-public-child.v1" if family == "mean"
                                  else "heptatorch.public-interfaces.actual-child.v1")
             and child["status"] == "PASS_ACTUAL_FINITE_CANDIDATE_CHILD"
             and child["fixture"] == context["fixture"] and child["backend"] == backend and child["side"] == side
             and child["candidate"] == F["candidate"] and child["component"] == F["component"]
             and child["suite"] == F["programs"]["suite"] and child["plan"] == F["plan"]
             and child["complete_driver_identity"] == report["complete_driver_identity"]
             and child["actual_CPython"] is True and child["primary_present"] is False
             and child["complete_retention_errors"] == [] and child["suite_entered"] is True
             and child["suite_returned"] is True and child["Tensor_methods_simulated"] is False
             and child["canonical_installation_modified"] is False
             and child["candidate_installation_admitted"] is False and child["full_PyTorch_qualification"] is False,
             "complete original exact-source child terminal and unchanged qualification boundary")
        suite, suite_fact, unused = physical_json(context, child_out / "suite-report.json",
                                                 child["complete_suite_report"]["fact"])
        need(child["complete_suite_report"] == dict(fact=suite_fact, value=suite),
             "whole original complete suite return equals the physical suite")
        if family == "mean":
            need(child["public_call_form"] == form and child["public_plan"] == F["public_plan"]
                 and child["public_suite"] == F["programs"]["public_suite"]
                 and child["api_extension"] == F["programs"]["api_extension"]
                 and child["Runtime_loading_layer_derived"] is True and child["Tensor_operations_unchanged"] is False
                 and child["old_image_qualification_transferred"] is False and child["mean_application_qualified"] is False,
                 "all original public mean child bindings")
            driver.validate_suite(suite, plan, backend == "native", F, public_plan, form)
            progress_path = child_out / ("suite-progress.json" if backend == "torch"
                                         else "native-adapter/suite-progress.json")
            progress, progress_fact, unused = physical_json(context, progress_path)
            need(child["complete_suite_progress"] == dict(fact=progress_fact, observed_absent=False, value=suite)
                 and progress == suite
                 and row["complete_actual_suite_report"] == suite_fact
                 and row["complete_actual_progress"] == progress_fact,
                 "complete original mean atomic progress and returned suite agree")
            for saved in row["complete_available_outputs"].values():
                need(saved["state"] == "WHOLE_FILE_RETAINED" and "JSON_error" not in saved,
                     "all original child outputs were retained before process validation")
                contained_fact(context, saved["fact"], out)
        else:
            need(child["public_source_fixture"] == F["public_source_fixture"]
                 and child["common_build_fixture"] == F["common_build_fixture"]
                 and child["source_only_qualification_transferred"] is False
                 and child["numerical_qualification_granted_by_admission"] is False,
                 "canonical public11 SOURCE and separate numerical fixture")
            driver.validate_suite(suite, plan, backend == "native")
            partial = row["complete_existing_child_evidence"]
            need(partial["name"] == name and partial["backend"] == backend
                 and partial["complete_retention_errors"] == []
                 and partial["partial_progress_grants_qualification"] is False,
                 "unchanged original partial-evidence retention is complete")
            for saved in partial["complete_files"]:
                need(saved["status"] == "WHOLE_ORIGINAL_FILE_RETAINED",
                     "every successful original interface child's terminal file was retained")
                contained_fact(context, saved["complete_original_fact"], out)
            verify_progress_records(context, child, child_out, name)
        result = dict(name=name, backend=backend, side=side, child_report=child_fact,
                      suite_report=suite_fact, original_process=receipt, complete_streams=streams)
        if backend == "torch":
            need(child["actual_Torch"] is True and child["actual_native"] is False
                 and child["private_boundary"] == driver.BOUNDARY
                 and child["boundary_begin_returned"] is True and child["boundary_finish_returned"] is True
                 and child["original_eleven_predicates_recomputed"] is True,
                 "actual fixed Torch and every original boundary predicate")
            original = helper.read(env, child_out, directory, receipt, argv, 600)
            need(original["schema"] ==
                     "heptatorch.frontend.explicit-cache.complete-isolated-private-custody-readback.v2"
                 and original["status"] == "PASS" and original["original_eleven_checks_unchanged"] is True
                 and original["original_private_helper_unchanged"] is True
                 and original["derived_private_boundary_version"] == 2
                 and original["explicit_environment_updates"] ==
                     dict(driver.EXPECTED_UPDATES, TORCHINDUCTOR_CACHE_DIR=str(child_out / "torchinductor-cache"))
                 and original["torchinductor_cache_directory"] ==
                     child["complete_boundary_binding"]["torchinductor_cache_directory"],
                 "original complete private process and installed fixed wheel independently reread")
            reference_saved = row["complete_reference_readback"]
            reference_fact = reference_saved if family == "mean" else reference_saved["fact"]
            need(Path(reference_fact["path"]) == out / "original-reference-readback.json",
                 "same collector's complete original private custody receipt")
            retained, reference_fact, unused = physical_json(context, out / "original-reference-readback.json",
                                                             reference_fact)
            need(retained == original and (family == "mean" or reference_saved["value"] == original),
                 "entire original retained private readback equals unchanged original reader")
            result["complete_reference_readback"] = reference_fact
        else:
            proof = verify_native_readback(context, child_out, child, suite, side, package, family, wire_pin)
            result["native_readback"] = proof
            native.append(proof)
            local = (suite["public_native_only"] + suite["complete_original_AD_suite_report"]["native_only"]
                     if family == "mean" else suite["native_only_controls"])
            need(len(local) == (24 if family == "mean" else 2)
                 and all(control["status"] == "PASS" for control in local),
                 "native controls are counted only from complete validated actual suite rows")
            controls.extend(dict(side=side, complete_original_control=control) for control in local)
            empties.extend(dict(side=side, complete_original_proof=proof_row)
                           for proof_row in proof["empty_Owner_proofs"])
        adapter.recorded_inputs(env, child["complete_original_inputs_after"])
        physical_processes.append(dict(complete_child_report=dict(fact=child_fact, value=child)))
        evidence.append(result)
    return dict(children=evidence, physical_processes=physical_processes, native=native,
                complete_native_controls=controls, complete_empty_Owner_proofs=empties)


def verify_full_collection(context, scope, family, form, wire_pin, attempted):
    base, driver, F, fixture = (context[key] for key in ("base", "driver", "F", "fixture"))
    parent = scope / family
    out = parent / ("qualification-" + form if family == "mean" else "qualification")
    path = out / "collection-report.json"
    report, fact, unused = physical_json(context, path)
    attempted.update(collection_file=fact, complete_original_outcome={key:report[key] for key in
        ("schema", "status", "complete_primary", "primary_present", "complete_retention_errors",
         "complete_comparison_failures") if key in report})
    legacy = (verify_collection(base, driver, context["env"]["producer"], F, fixture, form, path)
              if family == "mean" else None)
    need(report["fixture"] == fixture and report["candidate"] == F["candidate"]
         and report["component"] == F["component"]
         and report["complete_driver_identity"] ==
             {key:F["programs"]["driver"][key] for key in ("bytes", "sha256", "blob_sha")}
         and report["actual_CPython"] is True and report["actual_Torch_in_collector"] is False
         and report["Tensor_methods_simulated"] is False
         and report["canonical_installation_modified"] is False
         and report["candidate_installation_admitted"] is False and report["full_PyTorch_qualification"] is False
         and report["original_supervisor"] == F["original_roles"]["process"]
         and report["per_child_timeout_seconds"] == 600
         and report["primary_present"] is False and report["complete_retention_errors"] == []
         and report["complete_package_before_and_after_rechecked"] is True,
         "complete exact-source collector with unchanged scope and original supervision")
    if family == "interfaces":
        need(report["schema"] == "heptatorch.public-interfaces.actual-collection.v1"
             and report["status"] == "PASS_ISOLATED_COMBINED11_NATIVE_AND_FIXED_TORCH_76X2"
             and report["public_source_fixture"] == F["public_source_fixture"]
             and report["common_build_fixture"] == F["common_build_fixture"]
             and report["source_only_qualification_transferred"] is False
             and report["numerical_qualification_granted_by_admission"] is False,
             "complete original public11 collector result")
    preflight = verify_preflight(context, parent, report, family)
    package = verify_package_and_build(context, out, report)
    evidence = verify_children(context, out, report, package, family, form, wire_pin)
    if family == "mean":
        comparisons = legacy["complete_comparisons"]
        need(len(evidence["complete_native_controls"]) == legacy["actual_native_only_controls"]
             and len(evidence["complete_empty_Owner_proofs"]) == legacy["complete_original_empty_Owner_proofs"],
             "old mean summary counts equal independently reread complete controls and Owner proofs")
    else:
        comparisons = verify_interfaces_rows(base, evidence["physical_processes"])
        need(comparisons == report["complete_comparisons"]
             and report["actual_Torch_reference_processes"] == 1
             and report["actual_native_Runtime_processes"] == 2
             and report["native_only_controls_passed"] == len(evidence["complete_native_controls"]) == 4
             and report["complete_original_empty_Owner_proofs"] == len(evidence["complete_empty_Owner_proofs"]) == 6,
             "all original152 encoded comparisons and independently recounted4/6 evidence")
        expected_binding = dict(source=evidence["native"][0]["binding"]["source"],
            native=evidence["native"][0]["binding"]["native"],
            public_source_fixture=F["public_source_fixture"], common_build_fixture=F["common_build_fixture"],
            cold=[row["binding"] for row in evidence["native"]])
        need(report["complete_actual_binding"] == expected_binding,
             "whole original interface collector binding equals both reread actual constructors")
        verify_progress_records(context, report, out, "collector")
    need(report["actual_native_source"] == evidence["native"][0]["binding"]["source"]
             == evidence["native"][1]["binding"]["source"]
         and report["actual_native_image"] == evidence["native"][0]["binding"]["native"]
             == evidence["native"][1]["binding"]["native"],
         "both independently reread actual cold bindings equal the physical collector")
    context["adapter"].recorded_inputs(context["env"], report["complete_original_inputs_after"])
    need(base.whole(path, fact["identity"])[1] == fact, "complete collector unchanged after all independent reads")
    return dict(family=family, public_call_form=form, collection_file=fact, original_mean_join=legacy,
                source_preflight=preflight, candidate_manifest=package["manifest"]["fact"],
                candidate_profile=package["profile"], common_build_report=package["build_report"],
                complete_comparisons=comparisons, complete_children=evidence["children"],
                complete_native_controls=evidence["complete_native_controls"],
                complete_empty_Owner_proofs=evidence["complete_empty_Owner_proofs"],
                complete_native_bindings=[row["binding"] for row in evidence["native"]],
                complete_cold_audits_identity=base.identity(base.encode(package["build"]["cold"])))


def verify_interfaces_rows(base, physical_processes):
    report = dict(complete_processes=physical_processes, complete_comparisons=[])
    # Preserve the original collector comparison block byte for byte.
    if True:
        reference,a,b=[row["complete_child_report"]["value"] for row in report["complete_processes"]]
        need(a["actual_native_image"]==b["actual_native_image"],
             "two independent actual cold images have the same complete native identity")
        expected=reference["complete_suite_report"]["value"]["paired_cases"]
        for native in (a,b):
            observed=native["complete_suite_report"]["value"]["paired_cases"]
            for target,actual in zip(expected,observed,strict=True):
                need(base.encode(target)==base.encode(actual),
                     "complete actual paired observation "+native["side"]+"/"+target["name"])
                report["complete_comparisons"].append(dict(side=native["side"],name=target["name"],
                    status="PASS",complete_reference=target,complete_native=actual))
        need(len(report["complete_comparisons"])==152,"all76 comparisons for each real cold image")
    return report["complete_comparisons"]



def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize,
         "actual isolated unoptimized CPython3.12 complete join")
    root, scope, output = args.repository.absolute(), args.scope.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root and scope.resolve(strict=True) == scope
         and Path.cwd().resolve(strict=True) == root,
         "canonical same-execution repository, current directory and output scope")
    output.relative_to(scope)
    need(output.parent.resolve(strict=True) == output.parent and not output.exists()
         and not output.is_symlink(), "fresh join output within the same actual scope")
    report = dict(schema="heptatorch.f64-mean-avx2-order-union.actual-public-join.v1", status="ENTERED",
        fixed_inputs=FIXED, complete_join_source_identity=identity(Path(__file__).read_bytes()),
        collections=[], complete_comparisons=[], complete_native_controls=[], complete_empty_Owner_proofs=[],
        complete_collection_attempts=[], errors=[], actual_CPython=True, actual_native_in_join=False, actual_Torch_in_join=False,
        original_collector_reexecuted=False, original_suite_reexecuted=False,
        live_process_or_memory_access=False, tolerance_used=False, source_predictions_used_as_oracle=False,
        full_PyTorch_qualification=False, mean_application_qualified=False,
        source_only_qualification_transferred=False, numerical_qualification_granted_by_admission=False)
    contexts, primary = {}, None
    try:
        fixed_source(root, FIXED["original_mean_join"])
        fixed_source(root, FIXED["terminal_provenance"])
        for family in ("mean", "interfaces"):
            contexts[family] = load_context(root, family)
        M, F = contexts["mean"]["F"], contexts["interfaces"]["F"]
        need(contexts["mean"]["canonical"] == contexts["interfaces"]["canonical"],
             "both complete numerical fixtures bind the same canonical PUBLIC SOURCE")
        for key in ("public_source_fixture", "common_build_fixture", "build_fixture", "source_construction",
                    "union_source_inputs", "candidate", "component", "runtime_loading_component", "profile_contract",
                    "original_roles", "private_boundary", "original_journal", "native_observer", "fixed_reference"):
            need(M[key] == F[key], "same complete shared public source/build role: " + key)
        for key in ("runtime_candidate", "qualifier", "package_verifier", "initializer", "bind_public_package"):
            need(M["programs"][key] == F["programs"][key], "same complete actual public program: " + key)
        for family, form in (("mean", "tensor"), ("mean", "functional"), ("interfaces", None)):
            attempted = dict(family=family, public_call_form=form, status="ENTERED")
            report["complete_collection_attempts"].append(attempted)
            try:
                result = verify_full_collection(contexts[family], scope, family, form, M["original_protocol"], attempted)
                attempted["status"] = "PASS_COMPLETE_INDEPENDENT_READBACK"
                report["collections"].append(result)
            except BaseException as error:
                attempted["status"] = "FAIL_COMPLETE_INDEPENDENT_READBACK"
                attempted["complete_error"] = error_record(error)
                report["errors"].append(dict(family=family, public_call_form=form,
                                             complete_error=error_record(error)))
        need(len(report["collections"]) == 3 and not report["errors"],
             "both real public mean forms and all11 real public interfaces fully reread")
        tensor, functional, interfaces = report["collections"]
        a, b = tensor["original_mean_join"], functional["original_mean_join"]
        need(a["actual_source"] == b["actual_source"] and a["actual_image"] == b["actual_image"]
             and a["common_build_fixture"] == b["common_build_fixture"] == M["common_build_fixture"],
             "both bounded public forms use the same complete4019 source and common two-cold HIA build")
        need(a["complete_comparisons"] == b["complete_comparisons"],
             "Tensor.mean and executed package.mean retain identical complete actual paired observations")
        mean_comparisons = []
        for result in (tensor, functional):
            mean_comparisons.extend(dict(public_call_form=result["public_call_form"], **row)
                                    for row in result["complete_comparisons"])
        mean_controls = tensor["complete_native_controls"] + functional["complete_native_controls"]
        mean_empty = tensor["complete_empty_Owner_proofs"] + functional["complete_empty_Owner_proofs"]
        need(len(mean_comparisons) == 300 and len(mean_controls) == 96 and len(mean_empty) == 4,
             "all original mean counts come from complete validated rows and physical Owner proofs")
        report["mean_join"] = dict(schema="heptatorch.f64.mean-ad.actual-public-join.v1",
            status="PASS_FINITE_PUBLIC_MEAN_BOTH_CALL_FORMS_300_STRICT_COMPARISONS",
            fixture=contexts["mean"]["fixture"], collections=[a, b], complete_comparisons=mean_comparisons,
            errors=[], primary_present=False, actual_CPython=True, actual_native_in_join=False,
            actual_Torch_in_join=False, tolerance_used=False, source_predictions_used_as_oracle=False,
            full_PyTorch_qualification=False, mean_application_qualified=False,
            actual_native_Runtime_processes=sum(child["backend"] == "native"
                for result in (tensor, functional) for child in result["complete_children"]),
            actual_Torch_reference_processes=sum(child["backend"] == "torch"
                for result in (tensor, functional) for child in result["complete_children"]),
            actual_native_paired_cases=len(mean_comparisons), actual_native_only_controls=len(mean_controls),
            complete_original_empty_Owner_proofs=len(mean_empty))
        common = tensor["candidate_profile"]
        common_build = tensor["common_build_report"]
        common_audits = tensor["complete_cold_audits_identity"]
        for result in report["collections"]:
            need(result["candidate_profile"] == common and result["common_build_report"] == common_build
                 and result["complete_cold_audits_identity"] == common_audits
                 and [row["cold_side"] for row in result["complete_native_bindings"]] == ["a", "b"]
                 and all(row["source"] == a["actual_source"] and row["native"] == a["actual_image"]
                         and row["public_source_fixture"] == M["public_source_fixture"]
                         and row["build_fixture"] == M["common_build_fixture"]
                         for row in result["complete_native_bindings"]),
                 "all three actual collectors share the same whole profile, physical two-cold build and actual image")
            tag = dict(family=result["family"], public_call_form=result["public_call_form"])
            report["complete_comparisons"].extend(dict(**tag, **row) for row in result["complete_comparisons"])
            report["complete_native_controls"].extend(dict(**tag, **row) for row in result["complete_native_controls"])
            report["complete_empty_Owner_proofs"].extend(dict(**tag, **row) for row in result["complete_empty_Owner_proofs"])
        native_count = sum(child["backend"] == "native"
                           for result in report["collections"] for child in result["complete_children"])
        reference_count = sum(child["backend"] == "torch"
                              for result in report["collections"] for child in result["complete_children"])
        need(len(report["complete_comparisons"]) == 452
             and len(report["complete_native_controls"]) == 100
             and len(report["complete_empty_Owner_proofs"]) == 10
             and native_count == 6 and reference_count == 3,
             "complete original300+152 comparisons,96+4 native controls,4+6 Owner proofs and all9 actual children")
        reference_interpreters = {child["original_process"]["argv"][0]
            for result in report["collections"] for child in result["complete_children"] if child["backend"] == "torch"}
        need(len(reference_interpreters) == 1, "all three original references used the same completely reread fixed interpreter")
        for context in contexts.values():
            context["env"]["inputs"].finish()
        report.update(common_public_source_fixture=M["public_source_fixture"],
            common_numerical_build_fixture=M["common_build_fixture"], common_build_report=common_build,
            common_candidate_profile=common, complete_cold_audits_identity=common_audits,
            actual_native_Runtime_processes=native_count, actual_Torch_reference_processes=reference_count,
            actual_native_paired_cases=len(report["complete_comparisons"]),
            actual_native_only_controls=len(report["complete_native_controls"]),
            complete_original_empty_Owner_proofs=len(report["complete_empty_Owner_proofs"]),
            all_read_inputs_unchanged_after_join=True,
            status="PASS_PUBLIC_MEAN_AND11_INTERFACES_452_STRICT_COMPARISONS_100_CONTROLS_10_EMPTY_OWNERS")
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMPLETE_ACTUAL_PUBLIC_MEAN_AND11_INTERFACES_JOIN"
        report["complete_primary"] = error_record(error)
    finally:
        report["primary_present"] = primary is not None
        raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
        with output.open("xb") as stream:
            stream.write(raw)
        need(output.read_bytes() == raw, "whole complete combined join report, including every retained failure")
        if "mean" in contexts:
            contexts["mean"]["driver"].emit_complete_json("public-mean-and11-complete-actual-join", raw)
        else:
            print(json.dumps(dict(status=report["status"], complete_report=identity(raw),
                                  path=str(output), console_is_index_only=True), sort_keys=True), flush=True)
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
