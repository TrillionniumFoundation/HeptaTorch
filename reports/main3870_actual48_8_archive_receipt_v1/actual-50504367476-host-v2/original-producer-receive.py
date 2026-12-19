#!/usr/bin/env python3
"""Receive fixed original3870 application evidence. Never compile, link or run an archived program."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve(strict=True).parent
NAMESPACE = "tools/main3870_actual48_8_archive_receipt_v1"

def need(ok, reason):
    if not ok:
        raise AssertionError("fixed main3870 original application receipt: " + reason)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read_stable(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical actual input path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "independent ordinary complete input")
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    physical = {key: getattr(before, key) for key in fields}
    with path.open("rb") as stream:
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "opened input is the observed complete physical file")
        raw = stream.read()
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "complete input remains physically unchanged through EOF")
    after = path.lstat()
    need(physical == {key: getattr(after, key) for key in fields} and len(raw) == before.st_size,
         "all complete input bytes and physical fields remain unchanged")
    if expected is not None:
        need(identity(raw) == expected, "complete fixed input identity: " + str(path))
    return raw, physical

def require(ok, reason):
    if not ok:
        raise AssertionError("fixed main3870 original application receipt: " + reason)

def emit(value):
    print(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)

def write_new(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    require(path.is_absolute() and path.parent.resolve(strict=True) == path.parent
            and not path.exists() and not path.is_symlink(), "fresh canonical complete output")
    with path.open("xb") as stream:
        stream.write(raw)
    require(read_stable(path)[0] == raw, "complete output independently reread through EOF")
    return identity(raw)

def validate_metadata(contract, run, jobs, artifacts, artifact=None):
    require(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
            and run["repository"]["full_name"] == contract["repository"]
            and run["head_repository"]["full_name"] == contract["repository"]
            and run["repository"]["id"] == contract["repository_id"]
            and run["head_repository"]["id"] == contract["repository_id"]
            and run["workflow_id"] == contract["workflow_id"] and run["run_attempt"] == 1
            and run["event"] == "push" and run["head_branch"] == contract["branch"]
            and run["path"] == contract["original_workflow"]
            and (run["status"], run["conclusion"]) == ("completed", "success"),
            "exact original successful terminal run and attempt")
    require(type(jobs["total_count"]) is int and jobs["total_count"] == len(jobs["jobs"]) == 1,
            "complete original single-job metadata page")
    job = jobs["jobs"][0]
    require(job["id"] == contract["job_id"] and job["run_id"] == run["id"]
            and job["head_sha"] == contract["run_head"] and job["run_attempt"] == 1
            and job["name"] == "native" and job["head_branch"] == contract["branch"]
            and (job["status"], job["conclusion"]) == ("completed", "success"),
            "exact original successful producing job")
    require(job["steps"] == contract["complete_original_steps"],
            "all original completed step records, numbers, timestamps and conclusions preserved")
    require(type(artifacts["total_count"]) is int
            and artifacts["total_count"] == len(artifacts["artifacts"]) == 1
            and artifacts["artifacts"] == [contract["complete_fixed_artifact"]],
            "whole original single-artifact metadata page and exact finalized artifact")
    fixed = contract["complete_fixed_artifact"]
    require(fixed["id"] == contract["artifact_id"] and fixed["expired"] is False
            and fixed["size_in_bytes"] == contract["zip"]["bytes"]
            and fixed["digest"] == "sha256:" + contract["zip"]["sha256"]
            and fixed["workflow_run"]["id"] == contract["run_id"]
            and fixed["workflow_run"]["head_sha"] == contract["run_head"]
            and fixed["workflow_run"]["repository_id"] == contract["repository_id"]
            and fixed["workflow_run"]["head_repository_id"] == contract["repository_id"]
            and fixed["workflow_run"]["head_branch"] == contract["branch"],
            "fixed artifact whole ZIP identity and complete original run association")
    if artifact is not None:
        require(artifact == contract["complete_fixed_artifact"],
                "complete direct artifact endpoint equals its fixed original list record")
    return dict(original_run=run["id"], original_job=job["id"], run_attempt=1,
                head=run["head_sha"], original_run_conclusion="success",
                original_job_conclusion="success", complete_original_steps=job["steps"],
                complete_fixed_artifact=artifacts["artifacts"][0],
                metadata_substituted_for_inner_reports=False)


def official(R, contract, token, directory):
    directory.mkdir(parents=True, exist_ok=False)
    base = "/actions/runs/" + str(contract["run_id"])
    values = {}
    for name, suffix in (
        ("run", base + "/attempts/1"),
        ("jobs", base + "/attempts/1/jobs?per_page=100"),
        ("artifacts", base + "/artifacts?per_page=100"),
        ("artifact", "/actions/artifacts/" + str(contract["artifact_id"]))):
        values[name] = R.api_json(contract, suffix, token, directory / (name + ".json"))
    return values, validate_metadata(contract, values["run"], values["jobs"],
                                     values["artifacts"], values["artifact"])


def bind_original_inputs(archive, contract, gate, gate_raw):
    inputs = archive["complete_fixed_inputs"]
    require(type(inputs) is dict and inputs, "complete original archive input custody")
    suffix = "/" + contract["original_namespace"] + "/contract.json"
    matches = [key for key in inputs if key.endswith(suffix)]
    require(len(matches) == 1, "one original native controller contract record")
    root = matches[0][:-len(suffix)]
    require(root.startswith("/") and str(PurePosixPath(root)) == root
            and ".." not in PurePosixPath(root).parts, "canonical original workspace path")
    expected = {}
    for prefix, field in ((root + "/" + contract["original_base_relative_path"], "base_inputs"),
                          (root + "/" + contract["original_namespace"], "local_inputs"),
                          (root, "repository_inputs")):
        for name, wanted in gate[field].items():
            path = prefix + "/" + name
            require(path not in expected or expected[path] == wanted,
                    "same original path cannot acquire conflicting identities")
            expected[path] = wanted
    expected[matches[0]] = identity(gate_raw)
    require(set(inputs) == set(expected), "all and only original215/local/repository/contract input records")
    fields = {"st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink"}
    for name, wanted in expected.items():
        row = inputs[name]
        require(type(row) is dict and set(row) == {"bytes", "sha256", "mode", "stat"}
                and dict(bytes=row["bytes"], sha256=row["sha256"]) == wanted,
                "complete original input identity: " + name)
        physical = row["stat"]
        require(type(physical) is dict and set(physical) == fields
                and all(type(value) is int for value in physical.values())
                and stat.S_ISREG(physical["st_mode"]) and physical["st_size"] == wanted["bytes"]
                and type(row["mode"]) is int and stat.S_IMODE(physical["st_mode"]) == row["mode"],
                "whole original input mode and physical metadata")
    return dict(complete_original_input_count=len(expected), original_workspace=root,
                original_base_input_count=len(gate["base_inputs"]),
                original_local_input_count=len(gate["local_inputs"]),
                original_repository_input_count=len(gate["repository_inputs"]),
                every_original_input_identity_matches_fixed_contract=True,
                original_physical_records_preserved=True,
                extracted_files_claimed_as_original_physical_files=False)



def context(contract):
    names = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
             "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")
    value = {name: os.environ[name] for name in names}
    require(value["GITHUB_REPOSITORY"] == contract["repository"]
            and re.fullmatch("[0-9a-f]{40}", value["GITHUB_SHA"])
            and re.fullmatch("[1-9][0-9]*", value["GITHUB_RUN_ID"])
            and re.fullmatch("[1-9][0-9]*", value["GITHUB_RUN_ATTEMPT"])
            and value["GITHUB_WORKFLOW_REF"] == contract["repository"] + "/"
                + contract["current_workflow"] + "@" + value["GITHUB_REF"],
            "complete current exact workflow identity, without fabricating a job number")
    return value

def source_proof(lock_sha, output):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "isolated unoptimized original Python source environment")
    lock_raw = read_stable(HERE / "source-lock.json")[0]
    require(identity(lock_raw)["sha256"] == lock_sha, "workflow-pinned complete source lock")
    lock = json.loads(lock_raw)
    require(lock["schema"] == "heptatorch.main3870.original-application-receipt-source-lock.v1"
            and lock["namespace"] == NAMESPACE, "fixed independent receipt namespace")
    actual, raw_sources = {}, {}
    for name, expected in sorted(lock["files"].items()):
        path = PurePosixPath(name)
        require(not path.is_absolute() and str(path) == name and ".." not in path.parts,
                "contained exact full source-lock member")
        raw, physical = read_stable(HERE.joinpath(*path.parts), expected)
        actual[name] = dict(identity=identity(raw), physical=physical)
        raw_sources[name] = raw
        if name.endswith(".py"):
            compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    require(set(path.name for path in HERE.iterdir()) == set(lock["files"]) | {"source-lock.json"},
            "all and only complete frozen receipt files")
    modules = {}
    for name, role in (("original_zip_receiver.py", "P"), ("original_download_codec.py", "R"),
                       ("archive_reader.py", "A"), ("selection.py", "S"), ("transport.py", "T")):
        module = types.ModuleType("main3870_exact_receipt_" + role)
        module.__file__ = str(HERE / name)
        exec(compile(raw_sources[name], str(HERE / name), "exec", dont_inherit=True, optimize=0), module.__dict__)
        require(read_stable(HERE / name)[0] == raw_sources[name], "complete source unchanged through import")
        modules[role] = module
    P, R, A, S, T = (modules[key] for key in ("P", "R", "A", "S", "T"))
    contract_raw = raw_sources["source-contract.json"]
    c = P.parse_json(contract_raw)
    require(c["schema"] == "heptatorch.main3870.actual50485801261.application-archive-receipt-contract.v1"
            and c["namespace"] == NAMESPACE and c["run_id"] == 50485801261
            and c["job_id"] == 155777459816 and c["artifact_id"] == 17311350463
            and c["run_head"] == "c6da90ef5a264c324a63b80be136e3e5e0e9a58c",
            "one exact original application execution and finalized artifact")
    snapshots = {name: P.parse_json(raw_sources["original-" + name + ".json"])
                 for name in ("run", "jobs", "artifacts")}
    observed = validate_metadata(c, snapshots["run"], snapshots["jobs"], snapshots["artifacts"])
    gate = P.parse_json(raw_sources["original_gate_contract.json"])
    app = P.parse_json(raw_sources["original_application_contract.json"])
    require(gate["candidate"] == app["source"] == c["source"]
            and gate["Owner_source"] == app["Owner_source"] == c["Owner_source"]
            and gate["native_execution_enabled"] is True and app["execution_enabled"] is True
            and app["native_producer"]["contract"] == identity(raw_sources["original_gate_contract.json"])
            and gate["local_inputs"]["archive.py"] == identity(raw_sources["original_archive.py"]),
            "full original producer, application and archive sources are one actual lineage")
    require(app["profiles"]["public48"]["case_count"] == 48
            and app["profiles"]["wide8"]["case_count"] == 8
            and app["expected_populations"]["independent_native_case_processes"] == 112
            and len(app["public_fields"]) == 12 and len(app["archived_reference_fields"]) == 14,
            "all original48/8 cases and exact public/archived comparison scope retained")
    require(S.exact_windows() == c["logical_selection_groups"],
            "all840 complete selected original paths independently derived from the original consumers")
    ledger = P.parse_json(raw_sources["archive-derivation.json"])
    raw = ledger["complete_original_source"].encode("utf-8")
    require(identity(raw) == ledger["input"], "whole original gzip/TAR reader")
    for edit in ledger["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        require(identity(raw) == edit["input"] and raw.count(before) == edit["count"],
                "whole original archive source edit input")
        transformed = raw.replace(before, after)
        require(identity(transformed) == edit["output"] and transformed.replace(after, before) == raw,
                "whole archive source forward and reverse")
        inverse = transformed
        for row in reversed(edit["positions"]):
            at = row["after_byte_offset"]
            require(inverse[at:at + len(after)] == after, "complete archive coordinate inverse")
            inverse = inverse[:at] + before + inverse[at + len(after):]
        require(inverse == raw, "all archive original bytes recovered")
        raw = transformed
    require(raw == raw_sources["archive_reader.py"] and ledger["only_schema_literals_changed"] is True,
            "original gzip EOF/TAR header/mode/payload and all bounds unchanged")
    for name, expected in lock["files"].items():
        require(read_stable(HERE / name, expected)[0] == raw_sources[name], "all full source bytes remain unchanged")
    report = dict(schema="heptatorch.main3870.complete-application-receipt-source-admission.v1",
        status="PASS_COMPLETE_MAIN3870_ARCHIVE_RECEIVER_SOURCE_ONLY",
        source_lock=identity(lock_raw), source_contract=identity(contract_raw), complete_inputs=actual,
        complete_original_metadata=observed, exact_case_files=784, exact_context_files=56,
        original_download_and_ZIP_code_unchanged=True, original_gzip_TAR_only_schema_edits=True,
        original_generic_controls_reexecuted=False, archive_received=False,
        native_reexecuted=False, Torch_reexecuted=False, qualifier_reexecuted=False, qualification="SOURCE_ONLY")
    P.save(output / "source-proof.json", report)
    return P, R, A, S, T, c, gate, app, identity(contract_raw), report

def bind_inline(P, contract, archive, plan_raw, export_raw):
    require(identity(plan_raw) == contract["original_export_plan"], "entire original inline plan equals received original log")
    plan, export = P.parse_json(plan_raw), P.parse_json(export_raw)
    require(export == contract["original_export_result"], "entire original export result equals the actual complete stdout record")
    require(plan["schema"] == "heptatorch.main3870.streamed-linker.complete-report-export-plan.v1"
            and len(plan["complete_files"]) == 79, "original complete79 native inline manifest")
    table = {row["path"]: row for row in archive["complete_files"]}
    for f in plan["complete_files"]:
        row = table[f["path"]]
        require(row["identity"] == f["complete_identity"]
                and row["physical"] == f["complete_original_physical"],
                "complete native inline whole identity and physical record equal the original full archive")
    for side in ("a", "b"):
        path = "cold/" + side + "/native/build.json"
        require(table[path]["identity"] == contract["complete_original_build_report_identities"][side],
                "both independently received original complete build reports keep their exact identity")
    return dict(status="PASS_ORIGINAL79_INLINE_TO_COMPLETE_ARCHIVE_IDENTITY",
        original_plan=identity(plan_raw), original_export_result=identity(export_raw),
        complete_matched_original_files=79, original_full_reports_truncated=False,
        native_reexecuted=False, qualification="TRANSPORT_ONLY")

def actual_report_summary(P, T, contract, app, original_root, output):
    prefix = "applications/wide48-8/"
    def document(relative):
        raw, _ = P.read_stable(original_root / (prefix + relative))
        return raw, P.parse_json(raw)
    master_raw, master = document("report.json")
    binding_raw, binding = document("image-admission/report.json")
    reference_raw, reference = document("historical-reference/report.json")
    result = dict(schema="heptatorch.main3870.original-application-full-report-links.v1",
        original_master=identity(master_raw), original_binding=identity(binding_raw),
        original_reference_restoration=identity(reference_raw),
        original_master_status=master.get("status"), actual_profiles=[],
        original_images=binding.get("images"), full_case_wire_semantics_replayed=False,
        native_reexecuted=False, Torch_reexecuted=False, qualifier_reexecuted=False,
        qualification="ORIGINAL_REPORT_RELATIONSHIPS_ONLY")
    require(master["source"] == binding["source"] == app["source"]
            and master["complete_image_binding"] == identity(binding_raw)
            and master["complete_reference_restoration"] == identity(reference_raw),
            "complete original master binds its full source/image/reference reports")
    require(set(binding["images"]) == {"a", "b"}
            and all(binding["images"][side]["identity"] == contract["original_native_images_from_complete_build_reports"]
                    for side in ("a", "b"))
            and binding["Owner_source"] == contract["Owner_source"]
            and binding["native_producer_contract"] == app["native_producer"]["contract"],
            "both whole actual3870 images and exact Owner match the separately received complete original builds")
    totals = {key: 0 for key in ("cases", "cycles", "snapshots", "fields", "frames")}
    for side in ("a", "b"):
        for profile in ("public48", "wide8"):
            base = side + "/" + profile + "/"
            small_raw, small = document(base + "result.json")
            resource_raw, resource = document(base + "observed/report.json")
            native_raw, native = document(base + "observed/native/report.json")
            qraw, q = document(base + "qualification/report.json")
            wanted = app["profiles"][profile]
            require(master["profiles"][side][profile] == small
                    and small["native_resource_report"] == identity(resource_raw)
                    and small["complete_native_report"] == identity(native_raw)
                    and small["complete_comparison"] == identity(qraw),
                    "complete original per-image profile reports and every raw pin agree")
            require(q["native"] == identity(native_raw) and q["reference"] == wanted["reference"]
                    and native["native"] == binding["images"][side]["identity"]
                    and native["binding"] == identity(binding_raw),
                    "whole original actual comparison uses this original native and reference identity")
            actual_counts = small["actual_counts"]
            require(actual_counts == {key: q[key] for key in totals},
                    "actual counts come from the original complete successful comparison")
            require(master["status"] == "PASS_CURRENT3870_ORIGINAL48_AND8_ON_BOTH_COLD_IMAGES"
                    and small["status"] == "PASS_COMPLETE_CURRENT_IMAGE_PUBLIC_SCOPE"
                    and resource["status"] == "PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY"
                    and native["status"] == wanted["native_success_status"]
                    and native["native_case_processes_actual"] == wanted["case_count"]
                    and len(native["rows"]) == wanted["case_count"]
                    and native["failed_cases"] == [] and native["all_inputs_unchanged"] is True,
                    "all actual complete source-bound native/resource outcomes retained")
            require(q["all_inputs_unchanged"] is True
                    and q["audit"] == dict(process_attempts=0, Torch_import_attempts=0)
                    and q["difference_count"] == len(q["differences"]) == 0
                    and q["status"] == "PASS_EXACT_FROZEN_PUBLIC12_FIELDS"
                    and q["negative_controls"] == app["original_comparator_negative_controls"]
                    and q["is_view_and_storage_hex_qualification"] is False
                    and q["original14_qualified"] is False,
                    "original exact12-fields/archived14 boundary and all original controls retained")
            for key in totals:
                totals[key] += actual_counts[key]
            result["actual_profiles"].append(dict(side=side, profile=profile,
                original_result=identity(small_raw), original_native=identity(native_raw),
                original_resource=identity(resource_raw), original_qualification=identity(qraw),
                complete_actual_counts=actual_counts, original_native_status=native["status"],
                original_resource_status=resource["status"], original_comparison_status=q["status"],
                complete_original_differences=q["differences"], actual_image=native["native"]))
    require(totals == app["expected_populations"]["both_images"]
            and master["actual_total_native_case_processes"] == totals["cases"]
            and master["actual_cycles"] == totals["cycles"]
            and master["actual_snapshots"] == totals["snapshots"]
            and master["actual_public_fields"] == totals["fields"]
            and master["actual_frames"] == totals["frames"],
            "complete actual source-bound original counts agree across all full reports")
    result["complete_actual_counts"] = totals
    T.save_new(P, output / "actual-full-report-links.json", T.encoded(result))
    return result

def github_output(values):
    path = Path(os.environ["GITHUB_OUTPUT"])
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
            "ordinary current GitHub output file")
    with path.open("a", encoding="utf-8") as stream:
        for name, value in values.items():
            require(re.fullmatch("[a-z_][a-z0-9_]*", name) and "\n" not in str(value) and "\r" not in str(value),
                    "bounded exact current workflow output")
            stream.write(name + "=" + str(value) + "\n")

def prepare(args, output, source):
    P, R, A, S, T, contract, gate, app, source_pin, _ = source
    require(args.cache is not None, "separate exact original archive cache")
    cache = args.cache.absolute(); cache.mkdir(parents=True, exist_ok=False)
    require(cache.resolve(strict=True) == cache and not cache.is_relative_to(output)
            and not output.is_relative_to(cache), "cache and retained output distinct")
    current = context(contract)
    require(current["GITHUB_JOB"] == "prepare", "one current original-archive prepare job")
    handoff = output / "handoff"; handoff.mkdir()
    token = os.environ.pop("GITHUB_TOKEN")
    try:
        before, before_observed = official(R, contract, token, output / "official/before")
        if args.zip is None:
            zip_path = cache / "original-artifact.zip"
            R.download(contract, token, zip_path)
        else:
            zip_path = args.zip.absolute()
            require(not zip_path.is_relative_to(cache) and not zip_path.is_relative_to(output),
                    "external supplied ZIP remains a separate read-only input")
            read_stable(zip_path, contract["zip"])
        raw = read_stable(zip_path, contract["zip"])[0]
        z = P.whole_zip(raw, contract["zip_members"], {
            "complete-evidence.tar.gz": contract["gzip"],
            "complete-export-plan.json": contract["original_export_plan"]},
            contract["limits"]["maximum_outer_member_bytes"], cache / "ZIP")
        del raw
        P.save(output / "complete-ZIP-readback.json", z)
        members = z["complete_members"]
        archive_raw = read_stable(cache / "ZIP/complete-members/complete-archive.json",
                                 members["complete-archive.json"]["identity"])[0]
        require(len(archive_raw) <= contract["limits"]["maximum_manifest_bytes"],
                "unchanged bounded complete original manifest")
        archive = P.parse_json(archive_raw)
        require(archive["archive"] == contract["gzip"]
                and len(archive["complete_files"]) == contract["complete_original_file_count"]
                <= contract["limits"]["maximum_original_file_count"], "exact original4385-member gzip/TAR identity")
        T.save_new(P, output / "complete-original-archive.json", archive_raw)
        A.rows_and_extent(archive, contract["complete_original_file_count"])
        P.save(output / "selection-diagnostic.json", S.inspect_manifest(archive, contract["limits"]))
        selection = S.bind_manifest(archive, contract["limits"])
        P.save(output / "complete-selection.json", selection)
        selected = sorted(row["path"] for group in selection["complete_windows"]
                          for row in group["complete_original_rows"])
        proof = A.materialize_and_receive(P, archive,
            cache / "ZIP/complete-members/complete-evidence.tar.gz", contract["gzip"], 4385,
            selected, cache, handoff / "originals")
        P.save(output / "complete-TAR-readback.json", proof)
        native_inputs = bind_original_inputs(archive, contract, gate,
            read_stable(HERE / "original_gate_contract.json")[0])
        P.save(output / "complete-original-input-binding.json", native_inputs)
        plan_raw = read_stable(cache / "ZIP/complete-members/complete-export-plan.json",
                              contract["original_export_plan"])[0]
        export_raw = read_stable(cache / "ZIP/complete-members/export-result.json",
                                members["export-result.json"]["identity"])[0]
        T.save_new(P, output / "original-inline-plan.json", plan_raw)
        T.save_new(P, output / "original-inline-export-result.json", export_raw)
        inline = bind_inline(P, contract, archive, plan_raw, export_raw)
        P.save(output / "complete-inline-archive-binding.json", inline)
        try:
            summary = actual_report_summary(P, T, contract, app, handoff / "originals", output)
        except BaseException:
            summary = dict(schema="heptatorch.main3870.original-application-full-report-links.v1",
                status="UNKNOWN_ORIGINAL_REPORT_RELATIONSHIPS", complete_failure=traceback.format_exc(),
                complete_actual_counts=None, all_complete_original_reports_preserved=True,
                full_case_wire_semantics_replayed=False, native_reexecuted=False,
                Torch_reexecuted=False, qualifier_reexecuted=False, qualification="HOLD")
            T.save_new(P, output / "actual-full-report-links.json", T.encoded(summary))
        after, after_observed = official(R, contract, token, output / "official/after")
    finally:
        del token
    require(before == after and before_observed == after_observed,
            "all complete original official terminal records unchanged through full archive receipt")
    custody = dict(schema="heptatorch.main3870.original-archive-receipt-official-custody.v1",
        before=before, after=after, before_observation=before_observed, after_observation=after_observed,
        whole_terminal_metadata_unchanged=True, original_outcomes_unchanged=True,
        current_receiving_context=current, native_reexecuted=False, qualification="TRANSPORT_ONLY")
    P.save(output / "complete-official-custody.json", custody)
    plan, pin = T.prepare(P, R, contract, source_pin, selection, handoff / "originals", handoff, current)
    P.save(output / "complete-transport-plan.json", plan)
    result = dict(schema="heptatorch.main3870.complete-original-application-archive-receipt.v1",
        status="PASS_COMPLETE_ORIGINAL3870_ARCHIVE_AND_APPLICATION_BYTES_PREPARED",
        original_run=contract["run_id"], original_job=contract["job_id"], original_head=contract["run_head"],
        original_artifact=contract["artifact_id"], original_ZIP=contract["zip"],
        original_gzip=contract["gzip"], complete_original_TAR=proof["complete_materialized_TAR_identity"],
        complete_original_file_count=4385, complete_selected_original_file_count=840,
        complete_case_wire_original_files=784, complete_context_original_files=56,
        complete_original_selected_bytes=selection["cumulative_whole_original_bytes"],
        complete_window_plan=pin, actual_window_count=len(plan["complete_windows"]),
        whole_ZIP_and_every_TAR_payload_received_by_producer=True,
        host_received_entire_ZIP=False, host_received_application_payloads=False,
        original_full_report_links=identity(read_stable(output / "actual-full-report-links.json")[0]),
        original_report_relationships_state=summary.get("status", "COMPLETE_ORIGINAL_REPORT_RELATIONSHIPS_ONLY"),
        original_report_actual_counts=summary.get("complete_actual_counts"),
        all_original_files_unchanged=True, current_context=current,
        archived_code_executed=False, original_qualifier_reexecuted=False,
        compiler_reexecuted=False, linker_reexecuted=False, native_reexecuted=False,
        Torch_reexecuted=False, application_qualification_recomputed=False,
        qualification="TRANSPORT_ONLY")
    P.save(output / "result.json", result)
    paths = ["source-admission/source-proof.json", "complete-ZIP-readback.json",
        "complete-original-archive.json", "selection-diagnostic.json", "complete-selection.json", "complete-TAR-readback.json",
        "complete-original-input-binding.json", "original-inline-plan.json",
        "original-inline-export-result.json", "complete-inline-archive-binding.json",
        "actual-full-report-links.json", "complete-official-custody.json",
        "complete-transport-plan.json", "result.json"]
    paths += ["official/" + phase + "/" + name + ".json"
              for phase in ("before", "after") for name in ("run", "jobs", "artifacts", "artifact")]
    exported = T.metadata_export(P, R, contract, output, paths)
    github_output(dict(plan_sha256=pin["sha256"], plan_bytes=pin["bytes"],
        windows=json.dumps([row["index"] for row in plan["complete_windows"]], separators=(",", ":"))))
    emit(dict(status=result["status"], complete_original_TAR=result["complete_original_TAR"],
        complete_original_files=4385, complete_selected_original_files=840,
        complete_original_bytes=result["complete_original_selected_bytes"],
        actual_windows=result["actual_window_count"], complete_plan=pin,
        complete_metadata_export=exported, native_reexecuted=False, qualification="TRANSPORT_ONLY"))

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mode", choices=("source", "prepare", "window"), required=True)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--zip", type=Path)
    parser.add_argument("--handoff-root", type=Path)
    parser.add_argument("--plan-sha256")
    parser.add_argument("--plan-bytes", type=int)
    parser.add_argument("--window", type=int)
    args = parser.parse_args()
    output = args.output.absolute(); output.mkdir(parents=True, exist_ok=False)
    require(output.resolve(strict=True) == output, "fresh canonical complete receiver output")
    source_output = output / "source-admission"; source_output.mkdir()
    source = None
    try:
        source = source_proof(args.source_lock_sha256, source_output)
        P, R, A, S, T, contract, gate, app, source_pin, report = source
        if args.mode == "source":
            emit(report); return 0
        if args.mode == "prepare":
            prepare(args, output, source); return 0
        require(args.handoff_root is not None and args.plan_bytes is not None and args.plan_bytes > 0
                and type(args.plan_sha256) is str and re.fullmatch("[0-9a-f]{64}", args.plan_sha256),
                "actual prepare-produced exact whole handoff plan identity")
        handoff = args.handoff_root.absolute()
        require(handoff.resolve(strict=True) == handoff and handoff.is_dir()
                and not output.is_relative_to(handoff) and not handoff.is_relative_to(output),
                "separate fixed downloaded handoff and new receipt output")
        expected = dict(bytes=args.plan_bytes, sha256=args.plan_sha256)
        T.emit_window(P, R, contract, source_pin, handoff, expected, args.window, context(contract), output)
        return 0
    except BaseException:
        write_new(output / "failure.txt", traceback.format_exc().encode("utf-8"))
        if source is not None and args.mode == "prepare" and not (output / "metadata-index.json").exists():
            P, R, A, S, T, contract, gate, app, source_pin, report = source
            available = [name for name in ("source-admission/source-proof.json",
                "complete-ZIP-readback.json", "complete-original-archive.json",
                "selection-diagnostic.json", "complete-selection.json", "failure.txt")
                if (output / name).is_file()]
            try:
                T.metadata_export(P, R, contract, output, available)
            except BaseException:
                write_new(output / "failure-metadata-export.txt", traceback.format_exc().encode("utf-8"))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
