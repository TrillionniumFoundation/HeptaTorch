#!/usr/bin/env python3
"""Receive the two immutable failed Bool25 archives; execute no archived program."""
import argparse
import ast
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types
import zlib

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
NAMESPACE = "tools/bool_not25_actual50411623228_receipt_v1"
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, reason):
    if not ok:
        raise AssertionError("fixed original Bool25 archive receipt: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def parse_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate-free complete JSON")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def read_stable(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical actual complete input")
    before = path.lstat()
    physical = {key: getattr(before, key) for key in PHYSICAL}
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "independent regular complete input")
    with path.open("rb") as stream:
        need(physical == {key: getattr(os.fstat(stream.fileno()), key) for key in PHYSICAL},
             "opened same physical input")
        raw = stream.read()
        need(physical == {key: getattr(os.fstat(stream.fileno()), key) for key in PHYSICAL},
             "unchanged input through complete EOF")
    need(physical == {key: getattr(path.lstat(), key) for key in PHYSICAL}
         and len(raw) == before.st_size, "all bytes and physical fields unchanged")
    if expected is not None:
        need(identity(raw) == expected, "entire expected input identity: " + str(path))
    return raw, physical


def write_new(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    need(path.parent.resolve(strict=True) == path.parent and not path.exists()
         and not path.is_symlink(), "fresh canonical result path")
    with path.open("xb") as stream:
        stream.write(raw)
    need(read_stable(path)[0] == raw, "whole independently reread result")
    return identity(raw)


def save(path, value):
    return write_new(path, (json.dumps(value, sort_keys=True, indent=2,
                                      allow_nan=False) + "\n").encode("utf-8"))


def artifact_expected(contract, value, role):
    spec = contract["artifacts"][role]
    need(value["id"] == spec["id"] and value["name"] == spec["name"]
         and value["size_in_bytes"] == spec["zip"]["bytes"]
         and value["digest"] == "sha256:" + spec["zip"]["sha256"]
         and value["expired"] is False
         and value["workflow_run"]["id"] == contract["run_id"]
         and value["workflow_run"]["repository_id"] == contract["repository_id"]
         and value["workflow_run"]["head_repository_id"] == contract["repository_id"]
         and value["workflow_run"]["head_sha"] == contract["head"]
         and value["workflow_run"]["head_branch"] == contract["branch"],
         "complete exact finalized original " + role + " artifact")
    return value


def validate_official(contract, run, jobs, artifacts, direct=None):
    need(run["id"] == contract["run_id"] and run["run_attempt"] == 1
         and run["head_sha"] == contract["head"] and run["head_branch"] == contract["branch"]
         and run["repository"]["id"] == contract["repository_id"]
         and run["repository"]["full_name"] == contract["repository"]
         and run["workflow_id"] == contract["workflow_id"]
         and run["path"] == contract["original_workflow_path"] and run["event"] == "push"
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "entire original failed attempt1 identity; never substitute a later attempt")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "one whole original job page")
    job = jobs["jobs"][0]
    need(job["id"] == contract["job_id"] and job["run_id"] == contract["run_id"]
         and job["run_attempt"] == 1 and job["head_sha"] == contract["head"]
         and job["status"] == "completed" and job["conclusion"] == "failure",
         "original failed job is terminal")
    actual = [{key: row[key] for key in ("number", "name", "status", "conclusion")}
              for row in job["steps"]]
    need(actual == contract["original_complete_step_outcomes"],
         "all original source/build/application/archive outcomes preserved")
    need(artifacts["total_count"] == len(artifacts["artifacts"]) == 2
         and {x["id"] for x in artifacts["artifacts"]}
             == {x["id"] for x in contract["artifacts"].values()},
         "both and only original finalized archive objects")
    selected = {}
    for role, spec in contract["artifacts"].items():
        rows = [x for x in artifacts["artifacts"] if x["id"] == spec["id"]]
        need(len(rows) == 1, "unique original archive object")
        selected[role] = artifact_expected(contract, rows[0], role)
        if direct is not None:
            need(artifact_expected(contract, direct[role], role) == rows[0],
                 "whole direct artifact object equals whole official list entry")
    return selected


def official(R, contract, token, target):
    target.mkdir(parents=True, exist_ok=False)
    values = {}
    for key, suffix in (
            ("run", "/actions/runs/" + str(contract["run_id"])),
            ("jobs", "/actions/runs/" + str(contract["run_id"]) + "/jobs?per_page=100"),
            ("artifacts", "/actions/runs/" + str(contract["run_id"]) + "/artifacts?per_page=100")):
        values[key] = R.api_json(contract, suffix, token, target / (key + ".json"))
    direct = {}
    for role, spec in contract["artifacts"].items():
        direct[role] = R.api_json(contract, "/actions/artifacts/" + str(spec["id"]),
                                  token, target / (role + "-artifact.json"))
    return validate_official(contract, values["run"], values["jobs"], values["artifacts"], direct)


def source_proof(lock_sha, output):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "original isolated CPython3.12 -I -S -B")
    lock_raw, lock_physical = read_stable(HERE / "source-lock.json")
    need(re.fullmatch("[0-9a-f]{64}", lock_sha) is not None
         and identity(lock_raw)["sha256"] == lock_sha, "workflow-pinned complete source lock")
    lock = parse_json(lock_raw)
    need(lock["schema"] == "heptatorch.bool25.original-archives.source-lock.v1"
         and type(lock["files"]) is dict and lock["files"], "complete exact source-lock shape")
    sources, facts = {}, {}
    for name, pin in sorted(lock["files"].items()):
        need(name.startswith(NAMESPACE + "/") and str(PurePosixPath(name)) == name
             and ".." not in PurePosixPath(name).parts, "all receiver source paths contained")
        raw, physical = read_stable(ROOT / name, pin)
        sources[name] = raw
        facts[name] = dict(identity=identity(raw), physical=physical)
        if name.endswith(".py"):
            compile(raw, str(ROOT / name), "exec", dont_inherit=True, optimize=0)
    contract = parse_json(sources[NAMESPACE + "/contract.json"])
    evidence = parse_json(sources[NAMESPACE + "/source-evidence.json"])
    need(contract["repository"] == "TrillionniumFoundation/HeptaTorch"
         and contract["run_id"] == 50411623228 and contract["job_id"] == 155539228339
         and contract["head"] == "3ae87b3da2f15b868b42129f029454540bf30716"
         and contract["source"] == dict(bytes=11275915,
             sha256="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72"),
         "one fixed original Bool3435 source and failed application")
    for name, row in evidence["originals"].items():
        need(identity(row["content"].encode("utf-8")) ==
             dict(bytes=row["bytes"], sha256=row["sha256"]), "every whole original source: " + name)
    original_contract = parse_json(evidence["originals"]["contract.json"]["content"].encode("utf-8"))
    need(original_contract["source"] == contract["source"]
         and original_contract["native_gate"]["image_paths"] == contract["native_images"]
         and original_contract["native_gate"]["units"] == 62
         and original_contract["native_gate"]["cold_builds"] == 2
         and original_contract["native_gate"]["compiler_linker_children"] == 126,
         "whole original source/cold contract; no changed execution budget")
    need(contract["original_local_source_pins"] == original_contract["local_inputs"]
         and contract["original_stage_pins"] == original_contract["original_stage_inputs"],
         "all original local and seventeen immutable stage inputs kept")
    need(original_contract["reference"] == contract["original_reference_contract"]
         and original_contract["native_gate"]["original_limits"] == contract["unchanged_original_native_limits"],
         "complete fixed reference custody and all native limits are original")
    for name, fact in evidence["helper_origins"].items():
        need(identity(sources[NAMESPACE + "/" + name]) == fact["identity"],
             "whole unchanged previously reviewed helper: " + name)
    ledger = evidence["gate_reader_derivation"]
    before, after = ledger["complete_before"], ledger["complete_after"]
    edit = ledger["edit"]
    need(identity(before.encode("utf-8")) == ledger["before"]
         and identity(after.encode("utf-8")) == ledger["after"]
         and before.count(edit["before"]) == after.count(edit["after"]) == 1
         and before.replace(edit["before"], edit["after"]) == after
         and after.replace(edit["after"], edit["before"]) == before
         and before[edit["offset"]:edit["offset"] + len(edit["before"])] == edit["before"]
         and after[:edit["offset"]] + edit["before"] + after[edit["offset"] + len(edit["after"]):] == before
         and after.encode("utf-8") == sources[NAMESPACE + "/archive_reader.py"],
         "one original gate schema literal edit, complete forward and both inverse forms")
    original_archive = evidence["originals"]["gate-archive.py"]["content"]
    need(edit["schema_after"] in original_archive and edit["schema_before"] not in original_archive,
         "new reader schema comes from complete original Bool archive producer")
    snapshot = parse_json(sources[NAMESPACE + "/original-official.json"])
    for name in ("run", "jobs", "artifacts"):
        need(identity(snapshot[name]["raw"].encode("utf-8")) == snapshot[name]["identity"],
             "entire original official raw snapshot")
    validate_official(contract, *[parse_json(snapshot[k]["raw"].encode("utf-8"))
                                 for k in ("run", "jobs", "artifacts")])
    modules = {}
    for leaf in ("original_zip_receiver.py", "original_download_codec.py",
                 "ordinary_archive_reader.py", "archive_reader.py", "diagnose.py"):
        module = types.ModuleType("bool_original_receipt_" + leaf.replace(".", "_"))
        module.__file__ = str(HERE / leaf)
        exec(compile(sources[NAMESPACE + "/" + leaf], module.__file__, "exec",
                     dont_inherit=True, optimize=0), module.__dict__)
        modules[leaf] = module
    qualifier = ast.parse(evidence["originals"]["qualify.py"]["content"])
    fields = [ast.literal_eval(node.value) for node in qualifier.body
              if isinstance(node, ast.Assign) and len(node.targets) == 1
              and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "TENSOR_FIELDS"]
    need(len(fields) == 1 and fields[0] == modules["diagnose.py"].TENSOR_FIELDS,
         "all original fourteen comparison fields, in original order")
    for name, raw in sources.items():
        need(read_stable(ROOT / name, identity(raw))[0] == raw, "source unchanged after complete admission")
    need(read_stable(HERE / "source-lock.json") == (lock_raw, lock_physical),
         "whole lock physically unchanged")
    report = dict(schema="heptatorch.bool25.original-archives.source-admission.v1",
        status="PASS_FIXED_ORIGINAL_BOOL_ARCHIVE_RECEIVER_SOURCE_ONLY",
        complete_source_lock=identity(lock_raw), complete_fixed_inputs=facts,
        complete_gate_reader_derivation=dict(before=ledger["before"], after=ledger["after"], edit=edit,
                                             whole_forward_and_both_inverses=True),
        original_source=contract["source"], Python_source_compiled=True,
        generic_controls_reexecuted=False, original_archives_received=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False,
        Torch_executed=False, original_failure_reclassified=False, qualification="HOLD")
    save(output / "source-proof.json", report)
    return modules, contract, evidence, report


def original_zip(R, Q, contract, role, token, cache, provided=None):
    spec = contract["artifacts"][role]
    destination = cache / role
    destination.mkdir(parents=True, exist_ok=False)
    path = destination / "original.zip"
    if provided is None:
        R.download(dict(repository=contract["repository"], artifact_id=spec["id"],
                        zip=spec["zip"]), token, path)
    else:
        raw = read_stable(provided, spec["zip"])[0]
        write_new(path, raw)
        del raw
    raw = read_stable(path, spec["zip"])[0]
    report = Q.whole_zip(raw, spec["zip_members"], spec["known_zip_member_pins"],
                         contract["limits"]["maximum_zip_member_bytes"], destination / "ZIP")
    del raw
    need(report["ZIP"] == spec["zip"], "entire original " + role + " ZIP identity")
    return destination / "ZIP/complete-members", report


def app_manifest(Q, contract, directory, zip_report, output):
    spec, limits = contract["artifacts"]["application"], contract["limits"]
    metadata = {}
    for name in ("manifest.json", "checksums.json", "readback.json"):
        pin = zip_report["complete_members"][name]["identity"]
        need(pin["bytes"] <= limits["maximum_manifest_bytes"], "whole original metadata bound")
        raw, physical = read_stable(directory / name, pin)
        write_new(output / "archive-metadata" / name, raw)
        metadata[name] = dict(identity=pin, physical=physical, value=parse_json(raw))
    manifest, checksums, readback = [metadata[n]["value"]
                                    for n in ("manifest.json", "checksums.json", "readback.json")]
    xz = zip_report["complete_members"]["evidence.tar.xz"]["identity"]
    need(set(manifest) == {"schema", "root", "files", "file_count", "file_bytes"}
         and manifest["schema"] == "heptatorch.current-f32-small-reduce.whole-native-evidence.v1"
         and manifest["root"] == spec["root"] and type(manifest["files"]) is dict
         and manifest["file_count"] == len(manifest["files"]) == spec["file_count"]
         and manifest["file_bytes"] == spec["file_bytes"],
         "entire fixed original58216-member application manifest and observed3GB payload")
    need(checksums == dict(archive=xz, manifest=metadata["manifest.json"]["identity"])
         and readback == spec["complete_original_archive_stdout"]
         and readback["checksums"] == metadata["checksums.json"]["identity"],
         "complete exact original archive metadata and independently captured official stdout")
    total = 0
    physical_fields = set(PHYSICAL)
    for name, row in manifest["files"].items():
        Q.canonical_member(name)
        need(set(row) == {"identity", "physical", "mode"}
             and set(row["identity"]) == {"bytes", "sha256"}
             and type(row["identity"]["bytes"]) is int and row["identity"]["bytes"] >= 0
             and re.fullmatch("[0-9a-f]{64}", row["identity"]["sha256"]) is not None
             and set(row["physical"]) == physical_fields
             and all(type(x) is int for x in row["physical"].values())
             and row["physical"]["st_size"] == row["identity"]["bytes"]
             and stat.S_ISREG(row["physical"]["st_mode"]) and row["physical"]["st_nlink"] == 1
             and row["mode"] == stat.S_IMODE(row["physical"]["st_mode"]),
             "every original application member identity, mode and all physical fields")
        total += row["identity"]["bytes"]
        need(total <= limits["maximum_tar_bytes"], "original uncompressed archive bound")
    need(total == spec["file_bytes"], "entire original payload census and exact total")
    for path, pin in contract["complete_staged_input_pins"].items():
        need(path in manifest["files"] and manifest["files"][path]["identity"] == pin,
             "original immutable staged input: " + path)
    return manifest, metadata, xz


def bounded_selection(contract, rows, names):
    selected = sorted(set(names))
    limits = contract["limits"]
    need(selected and len(selected) <= limits["maximum_selected_files"]
         and set(selected) <= set(rows), "all complete exact selected originals exist")
    total = 0
    for name in selected:
        pin = rows[name]["identity"]
        need(pin["bytes"] <= limits["maximum_selected_member_bytes"],
             "complete selected original member bound, never truncate: " + name)
        total += pin["bytes"]
    need(total <= limits["maximum_selected_total_bytes"], "complete selected original total bound")
    return selected, total


def captured_inputs_match(rows, root, captured, require_all):
    need(type(captured) is dict, "complete captured-input map")
    matched, external = [], []
    prefix = root + "/"
    for path, value in captured.items():
        need(type(path) is str and set(value) == {"identity", "physical"},
             "original full-read record shape")
        if path.startswith(prefix):
            name = path[len(prefix):]
            need(name in rows and rows[name]["identity"] == value["identity"]
                 and rows[name]["physical"] == value["physical"],
                 "whole captured original identity and physical record equals archive: " + name)
            matched.append(name)
        else:
            external.append(dict(path=path, complete_original_record=value))
    need(matched and (not require_all or not external), "all required original captured reads archived")
    return dict(complete_matching_members=matched, complete_external_original_records=external)


def receive_application(P, R, Q, D, contract, evidence, token, cache, output, provided):
    target = output / "application"
    target.mkdir(parents=True, exist_ok=False)
    directory, zip_report = original_zip(R, Q, contract, "application", token, cache, provided)
    save(target / "complete-ZIP-readback.json", zip_report)
    manifest, metadata, xz = app_manifest(Q, contract, directory, zip_report, target)
    rows = manifest["files"]
    selected, selected_bytes = bounded_selection(contract, rows, contract["application_members"])
    absent = ["application/native/report.json", "application/pure/report.json",
              "application/qualification/report.json"]
    need(all(name not in rows for name in absent),
         "full manifest confirms native/pure/qualification reports were not produced")
    reader_contract = dict(known_zip_member_pins={"evidence.tar.xz": xz},
        limits={key: contract["limits"][key] for key in
                ("maximum_tar_bytes", "xz_decoder_memory_bytes", "maximum_selected_member_bytes")})
    tar_report, stage_raw = Q.application_complete_tar(
        directory / "evidence.tar.xz", manifest, selected, reader_contract, target)
    need(stage_raw is not None, "complete original stage custody bytes received")
    save(target / "complete-TAR-readback.json", tar_report)
    raw = {name: read_stable(target / "selected" / name, rows[name]["identity"])[0]
           for name in selected}
    values = {name: parse_json(raw[name]) for name in selected if name.endswith(".json")}
    app = values["application/report.json"]
    reference = values["application/reference/report.json"]
    process = values["application/processes/reference/process.json"]
    runner = values["application/processes/reference/runner.json"]
    need(process == runner, "whole original returned supervisor receipt equals persisted runner receipt")
    for channel in ("stdout", "stderr"):
        name = "application/processes/reference/runner." + channel
        need(identity(raw[name]) == dict(bytes=process[channel + "_bytes"],
                                        sha256=process[channel + "_sha256"])
             and process[channel + "_EOF"] is True,
             "whole original child " + channel + " and original EOF")
    need(process["started"] is True and process["exit_code"] != 0
         and process["timeout_seconds"] == 300
         and process["forced_cleanup"] is False
         and not any(process.get(k) for k in ("timed_out", "execution_error", "cleanup_errors",
                     "running_descendants_after_cleanup", "terminated_process_groups")),
         "original completed failed reference child, not a timed-out or substituted execution")
    expected_argv = [contract["private_root"] + "/bin/python3.12", "-B",
        contract["artifacts"]["application"]["root"] + "/staged-repository/tests/bool_not25_native3435_v1/reference.py",
        "--output", contract["artifacts"]["application"]["root"] + "/application/reference"]
    intent = values["application/processes/reference/reference-intent.json"]
    need(process["argv"] == expected_argv and intent["argv"] == expected_argv
         and intent["schema"] == "heptatorch.pinned-reference.intent.v1"
         and intent["cwd"] == contract["artifacts"]["application"]["root"] + "/staged-repository"
         and intent["timeout_seconds"] == process["timeout_seconds"] == 300
         and app["actual_process_receipts"]["reference"] == process,
         "entire original fixed reference command, explicit intent cwd and saved supervisor receipt")
    capture = dict(reference=captured_inputs_match(rows, manifest["root"], reference["captured_inputs"], True),
                   application=captured_inputs_match(rows, manifest["root"], app["captured_input_reads"], False))
    diagnostic = D.diagnose(app, reference, process, raw["application/processes/reference/runner.stderr"],
        parse_json(evidence["originals"]["fixtures.json"]["content"].encode("utf-8")),
        dict(application=rows["application/report.json"]["identity"],
             reference=rows["application/reference/report.json"]["identity"],
             process=rows["application/processes/reference/process.json"]["identity"],
             stderr=rows["application/processes/reference/runner.stderr"]["identity"],
             original_manifest=metadata["manifest.json"]["identity"]),
        absent)
    diagnostic_pin = save(target / "complete-original-diagnostic.json", diagnostic)
    encoded = json.dumps(dict(schema="heptatorch.bool25.original-archive.diagnostic-stdout.v1",
                              diagnostic_identity=diagnostic_pin, complete_diagnostic=diagnostic),
                         sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    need(len(encoded) <= contract["limits"]["maximum_diagnostic_stdout_bytes"],
         "bounded entire first-failure diagnostic; never truncate")
    print(encoded.decode("utf-8"), flush=True)
    proof = dict(schema="heptatorch.bool25.original-archive.application-receipt.v1",
        status="PASS_COMPLETE_ORIGINAL_APPLICATION_BYTES_ONLY",
        original_artifact=contract["artifacts"]["application"], complete_manifest=metadata["manifest.json"]["identity"],
        original_file_count=manifest["file_count"], original_file_bytes=manifest["file_bytes"],
        complete_selected_file_pins={n: rows[n] for n in selected},
        selected_original_bytes=selected_bytes, complete_captured_input_binding=capture,
        absent_native_pure_qualification_reports=absent, complete_original_diagnostic=diagnostic_pin,
        original_application_status=app["status"], original_reference_status=reference["status"],
        original_native_executed=app["native_executed"], original_Torch_executed=app["Torch_executed"],
        compiler_executed=False, native_executed=False, Torch_executed=False,
        original_failure_reclassified=False, qualification="HOLD")
    save(target / "complete-original-receipt.json", proof)
    return proof, values["application/cold-binding/binding.json"], diagnostic_pin


def receive_native(P, R, Q, A, contract, token, cache, output, provided, binding):
    target = output / "native-build"
    target.mkdir(parents=True, exist_ok=False)
    directory, zip_report = original_zip(R, Q, contract, "native", token, cache, provided)
    save(target / "complete-ZIP-readback.json", zip_report)
    archive_pin = zip_report["complete_members"]["complete-archive.json"]["identity"]
    need(archive_pin["bytes"] <= contract["limits"]["maximum_manifest_bytes"], "whole native metadata bound")
    archive_raw = read_stable(directory / "complete-archive.json", archive_pin)[0]
    write_new(target / "complete-archive.json", archive_raw)
    archive = parse_json(archive_raw)
    spec = contract["artifacts"]["native"]
    need(archive["archive"] == spec["known_zip_member_pins"]["complete-evidence.tar.gz"]
         and len(archive["complete_files"]) == spec["file_count"],
         "exact original completed3175-member build archive and gzip")
    A.rows_and_extent(archive, spec["file_count"])
    rows = {row["path"]: row for row in archive["complete_files"]}
    phase_paths = [row["report_path"] for row in binding["complete_original_registry"]["phases"]]
    selected, total = bounded_selection(contract, rows, contract["native_members"] + phase_paths)
    proof = A.materialize_and_receive(P, archive, directory / "complete-evidence.tar.gz",
        archive["archive"], spec["file_count"], selected, cache / "native", target / "selected")
    for name in selected:
        path = target / "selected" / name
        path.chmod(rows[name]["mode"])
        raw, physical = read_stable(path, rows[name]["identity"])
        need(stat.S_IMODE(physical["st_mode"]) == rows[name]["mode"],
             "whole received build original mode retained")
    save(target / "complete-TAR-readback.json", proof)
    need(binding["schema"] == "heptatorch.bool-not25-affinity3435.actual-cold-binding.v1"
         and binding["status"] == "PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING"
         and binding["source"] == contract["source"] and binding["qualification"] == "HOLD"
         and binding["native_executed_by_reader"] is False
         and binding["Torch_executed_by_reader"] is False,
         "original successful complete cold/source binding remains build-only")
    phase_bindings = []
    for phase in binding["complete_original_registry"]["phases"]:
        name = phase["report_path"]
        raw = read_stable(target / "selected" / name, rows[name]["identity"])[0]
        expected = binding["complete_phase_reports"][phase["phase"]]
        need(identity(raw) == expected["identity"] == phase["complete_producer_report"]
             and parse_json(raw) == expected["complete_report"],
             "complete original pre-application phase report equals archived actual phase")
        phase_bindings.append(dict(phase=phase["phase"], path=name, identity=identity(raw)))
    cold_raw = read_stable(target / "selected/cold/result.json", rows["cold/result.json"]["identity"])[0]
    source_raw = read_stable(target / "selected/admission/result.json", rows["admission/result.json"]["identity"])[0]
    need(parse_json(cold_raw) == binding["complete_cold_admission"]
         and parse_json(source_raw) == binding["complete_source_admission"],
         "whole archived cold/source admissions equal original application binding")
    images = {}
    original_root = contract["artifacts"]["native"]["root"]
    custody = binding["application_source_custody"]
    for side in ("a", "b"):
        row = binding["images"][side]
        image, source = "cold/" + side + "/native/heptatorch", "cold/" + side + "/native/runtime.hepta"
        need(row["runtime_path"] == original_root + "/" + image
             and row["source_path"] == original_root + "/" + source
             and row["native"] == rows[image]["identity"]
             and row["source"] == rows[source]["identity"] == contract["source"]
             and rows[image]["identity"]["bytes"] <= contract["original_image_limit_bytes"],
             "same two original complete ELF images and literal source, no recompilation")
        for member in (image, source):
            record = custody[original_root + "/" + member]
            need(record["identity"] == rows[member]["identity"]
                 and record["physical"] == rows[member]["physical"],
                 "entire original image/source physical record agrees across both archives")
        images[side] = dict(original_image_path=row["runtime_path"], identity=row["native"],
            original_physical=rows[image]["physical"], original_mode=rows[image]["mode"],
            received_path=str(target / "selected" / image), source=row["source"],
            received_mode=stat.S_IMODE((target / "selected" / image).lstat().st_mode))
    result = dict(schema="heptatorch.bool25.original-archive.two-image-binding.v1",
        status="PASS_COMPLETE_ORIGINAL_BUILD_BYTES_AND_CROSS_ARCHIVE_IDENTITIES_ONLY",
        original_artifact=spec, complete_manifest=archive_pin, complete_images=images,
        complete_original_phase_bindings=phase_bindings, selected_original_bytes=total,
        original_build_files=spec["file_count"], actual_application_images_executed=False,
        native_executed=False, Torch_executed=False, compiler_executed=False,
        original_failure_reclassified=False, qualification="HOLD")
    save(target / "complete-original-image-binding.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--application-zip", type=Path)
    parser.add_argument("--native-zip", type=Path)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    output = args.output.absolute()
    need(not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent
         and not output.is_relative_to(ROOT) and not ROOT.is_relative_to(output),
         "fresh separate ordinary receipt destination")
    output.mkdir()
    result = dict(schema="heptatorch.bool25.original-archives.receipt.v1",
        status="FAIL_COMPLETE_ORIGINAL_ARCHIVE_RECEIPT", original_run_id=50411623228,
        original_head="3ae87b3da2f15b868b42129f029454540bf30716", original_attempt=1,
        application=None, native_build=None, complete_original_diagnostic=None,
        original_archives_fully_received=False, native_executed=False, Torch_executed=False,
        compiler_executed=False, original_failure_reclassified=False, qualification="HOLD")
    try:
        modules, contract, evidence, source = source_proof(args.source_lock_sha256, output)
        result["source_proof"] = identity(read_stable(output / "source-proof.json")[0])
        if args.check_only:
            result["status"] = "PASS_FIXED_BOOL_ARCHIVE_RECEIVER_SOURCE_ONLY"
            return 0
        need(args.cache is not None and bool(args.application_zip) == bool(args.native_zip),
             "separate cache and either two complete local ZIPs or two official downloads")
        cache = args.cache.absolute()
        need(not cache.exists() and not cache.is_symlink()
             and cache.parent.resolve(strict=True) == cache.parent
             and all(not cache.is_relative_to(x) and not x.is_relative_to(cache) for x in (ROOT, output)),
             "fresh distinct receipt cache; no existing input mutated")
        cache.mkdir()
        token = os.environ["GH_TOKEN"]
        P, R, Q, A, D = [modules[n] for n in ("original_zip_receiver.py", "original_download_codec.py",
            "ordinary_archive_reader.py", "archive_reader.py", "diagnose.py")]
        before = official(R, contract, token, output / "official/before")
        app, binding, diagnostic = receive_application(P, R, Q, D, contract, evidence, token,
            cache, output, args.application_zip)
        result["application"] = app
        result["complete_original_diagnostic"] = diagnostic
        native = receive_native(P, R, Q, A, contract, token, cache, output, args.native_zip, binding)
        result["native_build"] = native
        after = official(R, contract, token, output / "official/after")
        need(before == after, "both entire finalized original artifact objects unchanged")
        result.update(status="PASS_WHOLE_ORIGINAL_BOOL_FAILURE_AND_TWO_BUILD_IMAGES_RECEIVED_ONLY",
                      original_archives_fully_received=True,
                      complete_original_artifact_objects=after,
                      original_application_status=app["original_application_status"],
                      original_reference_status=app["original_reference_status"],
                      original_native_executed=False, original_Torch_executed=True)
        return 0
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        pin = save(output / "report.json", result)
        print(json.dumps(dict(schema="heptatorch.bool25.original-archives.receipt-stdout.v1",
            status=result["status"], complete_report=pin,
            complete_original_diagnostic=result["complete_original_diagnostic"],
            original_archives_fully_received=result["original_archives_fully_received"],
            original_reference_status=result.get("original_reference_status"),
            original_application_status=result.get("original_application_status"),
            original_native_executed=result.get("original_native_executed"),
            original_Torch_executed=result.get("original_Torch_executed"),
            receipt_native_executed=False, receipt_Torch_executed=False,
            original_failure_reclassified=False, qualification="HOLD"), sort_keys=True), flush=True)


if __name__ == "__main__":
    sys.exit(main())
