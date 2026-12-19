#!/usr/bin/env python3
"""Read both immutable failed combined22 archives; execute no archived program."""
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
NAMESPACE = "tools/bool_ordinary57_native22_actual50419639592_receipt_v1"
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, reason):
    if not ok:
        raise AssertionError("fixed original combined22 archive receipt: " + reason)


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
    need(lock["schema"] == "heptatorch.combined22.original-archives.source-lock.v1"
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
         and contract["run_id"] == 50419639592 and contract["job_id"] == 155566441972
         and contract["head"] == "665af54df3d146bd48b41fa6cb0774b9f5b0d05e"
         and contract["source"] == dict(bytes=11275912,
             sha256="598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"),
         "one fixed combined Bool and ordinary57 source and failed application")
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
        module = types.ModuleType("combined22_original_receipt_" + leaf.replace(".", "_"))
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
    report = dict(schema="heptatorch.combined22.original-archives.source-admission.v1",
        status="PASS_FIXED_ORIGINAL_COMBINED22_ARCHIVE_RECEIVER_SOURCE_ONLY",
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
         "entire fixed original62983-member application manifest and3120968122 payload bytes")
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


def complete_report_links(contract, rows, values):
    root = contract["artifacts"]["application"]["root"]
    reports = {
        "application": ("application/report.json", "captured_input_reads"),
        "reference": ("application/reference/report.json", "captured_inputs"),
        "native": ("application/native/report.json", "captured_input_reads"),
        "pure": ("application/pure/report.json", "captured_input_reads"),
        "qualification": ("application/qualification/report.json", "captured_inputs"),
    }
    links, external_native = {}, []
    native_root = contract["artifacts"]["native"]["root"] + "/"
    for role, (name, field) in reports.items():
        captured = values[name][field]
        links[role] = captured_inputs_match(rows, root, captured, role == "reference")
        for path, fact in captured.items():
            if path.startswith(native_root):
                external_native.append(dict(report=role, path=path, complete_original_record=fact))
    qualification = values["application/qualification/report.json"]
    for name in ("application/native/report.json", "application/pure/report.json",
                 "application/reference/report.json", "application/cold-binding/binding.json"):
        fact = qualification["captured_inputs"][root + "/" + name]
        need(fact == dict(identity=rows[name]["identity"], physical=rows[name]["physical"]),
             "whole original qualification captured the exact complete archived report: " + name)
    native, pure = values["application/native/report.json"], values["application/pure/report.json"]
    need(native["binding_identity"] == rows["application/cold-binding/binding.json"]["identity"]
         and len(native["cases"]) == 44 and len(pure["trajectories"]) == 44,
         "all44 native process records and full pure trajectories use original bound images")
    trajectory_links = []
    for ordinal, (record, row) in enumerate(zip(native["cases"], pure["trajectories"])):
        side, index = ("a", ordinal) if ordinal < 22 else ("b", ordinal - 22)
        name = "application/native/" + side + "/" + ("%02d" % index) + "/trajectory.json"
        need(record["variant"] == row["variant"] == side
             and record["index"] == row["index"] == index
             and record["status"] == "PASS_NATIVE_TRAJECTORY", "all original side/index and status")
        canonical = (json.dumps(row["trajectory"], sort_keys=True, indent=2,
                                allow_nan=False) + "\n").encode("ascii")
        need(identity(canonical) == record["trajectory_identity"] == rows[name]["identity"],
             "every complete pure trajectory reconstructs its original whole native JSON bytes")
        trajectory_links.append(dict(ordinal=ordinal, side=side, case_index=index,
                                     original_member=name, identity=identity(canonical)))
    return dict(complete_captured_inputs=links,
                all44_complete_original_trajectory_bindings=trajectory_links), external_native


def prepare_complete_parts(contract, rows, target, members):
    directory = target / "complete-original-parts"
    directory.mkdir(exist_ok=False)
    part_bytes, total, part_count, files = 2000000, 0, 0, []
    for ordinal, name in enumerate(members):
        raw = read_stable(target / "selected" / name, rows[name]["identity"])[0]
        pieces, reconstructed = [], hashlib.sha256()
        for index, offset in enumerate(range(0, len(raw), part_bytes)):
            data = raw[offset:offset + part_bytes]
            relative = ("%02d" % ordinal) + "/part-" + ("%04d" % index) + ".bin"
            fact = write_new(directory / relative, data)
            saved = read_stable(directory / relative, fact)[0]
            reconstructed.update(saved)
            pieces.append(dict(index=index, offset=offset, path=relative, identity=fact))
            part_count += 1
        need(dict(bytes=sum(p["identity"]["bytes"] for p in pieces),
                  sha256=reconstructed.hexdigest()) == rows[name]["identity"],
             "all ordered intervals reconstruct the entire original report")
        total += len(raw)
        need(total <= contract["limits"]["maximum_selected_total_bytes"],
             "complete report parts remain within the unchanged selected-byte budget")
        files.append(dict(ordinal=ordinal, original_member=name, identity=rows[name]["identity"],
                          original_physical=rows[name]["physical"], ordered_parts=pieces))
    need(part_count <= 128, "bounded exact original report interval census")
    result = dict(schema="heptatorch.combined22.original-archives.complete-report-parts.v1",
        original_run_id=contract["run_id"], original_head=contract["head"], original_attempt=1,
        bytes_per_part=part_bytes, complete_files=files, complete_original_bytes=total,
        original_file_count=len(files), exact_part_count=part_count,
        every_original_byte_retained=True, complete_independent_ordered_readback=True,
        original_failure_reclassified=False, qualification="HOLD")
    pin = save(directory / "index.json", result)
    return result, pin


def emit_complete_diagnostic(contract, diagnostic, diagnostic_pin, parts, parts_pin):
    raw = (json.dumps(diagnostic, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    need(identity(raw) == diagnostic_pin
         and len(raw) <= contract["limits"]["maximum_selected_member_bytes"],
         "complete diagnostic bytes use the unchanged whole-file bound")
    compressed = zlib.compress(raw, 9)
    need(zlib.decompress(compressed) == raw, "complete diagnostic compression byte roundtrip")
    encoded = base64.b64encode(compressed).decode("ascii")
    count = (len(encoded) + 16383) // 16384
    lines = []
    for index in range(count):
        text = encoded[index * 16384:(index + 1) * 16384]
        value = dict(schema="heptatorch.combined22.original-archive.diagnostic-chunk.v1",
            status="COMPLETE_ORIGINAL_NEGATIVE_DIAGNOSTIC_CHUNK",
            complete_identity=diagnostic_pin, compressed_identity=identity(compressed),
            encoding="base64-zlib", chunk_index=index, chunk_count=count,
            text_offset=index * 16384, encoded=text,
            chunk_text_sha256=hashlib.sha256(text.encode("ascii")).hexdigest(),
            complete_zlib_EOF_and_byte_roundtrip=True)
        lines.append(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False))
    summary = dict(schema="heptatorch.combined22.original-archive.diagnostic-stdout.v1",
        status="COMPLETE_ORIGINAL_NEGATIVE_DIAGNOSTIC_AND_REPORT_PART_INDEX",
        original_run_id=contract["run_id"], original_head=contract["head"], original_attempt=1,
        diagnostic_identity=diagnostic_pin, compressed_identity=identity(compressed),
        complete_encoded_characters=len(encoded), chunk_count=count,
        complete_original_parts_index_identity=parts_pin, complete_original_parts_index=parts,
        diagnostic_status=diagnostic["status"],
        first_source_order_comparison_failure=diagnostic["first_source_order_comparison_failure"],
        actual_semantic_negative_count=diagnostic["actual_semantic_negative_count"],
        native_executed=False, Torch_executed=False,
        original_failure_reclassified=False, qualification="HOLD")
    lines.append(json.dumps(summary, sort_keys=True, separators=(",", ":"), allow_nan=False))
    total = sum(len((line + "\n").encode("utf-8")) for line in lines)
    need(total <= contract["limits"]["maximum_diagnostic_stdout_bytes"],
         "all complete diagnostic chunks plus whole parts index within original1MiB stdout budget")
    for line in lines:
        print(line, flush=True)
    return dict(complete_stdout_bytes=total, complete_diagnostic_identity=diagnostic_pin,
                compressed_identity=identity(compressed), chunk_count=count,
                complete_original_parts_index_identity=parts_pin)


def receive_application(P, R, Q, D, contract, evidence, token, cache, output, provided):
    target = output / "application"
    target.mkdir(parents=True, exist_ok=False)
    directory, zip_report = original_zip(R, Q, contract, "application", token, cache, provided)
    save(target / "complete-ZIP-readback.json", zip_report)
    manifest, metadata, xz = app_manifest(Q, contract, directory, zip_report, target)
    rows = manifest["files"]
    selected, selected_bytes = bounded_selection(contract, rows, contract["application_members"])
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
    need(raw["staged-repository/stage-custody.json"] == stage_raw,
         "same whole selected original staging bytes")
    app, qualification = values["application/report.json"], values["application/qualification/report.json"]
    reference = values["application/reference/report.json"]
    native, pure = values["application/native/report.json"], values["application/pure/report.json"]
    need(app["schema"] == contract["original_report_schemas"]["application"]
         and app["status"] == "FAIL_BOUNDED_ACTUAL_APPLICATION"
         and app["native_executed"] is True and app["Torch_executed"] is True
         and app["failure"]["message"] == "complete successful original supervised process qualify",
         "original failed application, both real executions and exact stopping phase")
    need(qualification["schema"] == contract["original_report_schemas"]["qualification"]
         and qualification["status"] == "FAIL_BOUNDED_ACTUAL_QUALIFICATION"
         and qualification["failure"] == dict(type="AssertionError", message=D.NEGATIVE_MESSAGE),
         "original qualification failure preserved; no false actual success")
    stage = values["staged-repository/stage-custody.json"]
    need(stage["status"] == "PASS_EXACT_INDEPENDENT_STAGE"
         and stage["baseline_commit"] == contract["original_application_baseline"],
         "original complete independent stage ancestry")
    for name, pin in contract["complete_staged_input_pins"].items():
        relative = name[len("staged-repository/"):]
        need(relative in stage["files"] and stage["files"][relative]["identity"] == pin
             and stage["files"][relative]["current_physical"] == rows[name]["physical"],
             "original staged source identity and every physical field")
    process = values["application/processes/qualify/terminal.json"]
    runner = values["application/processes/qualify/runner.json"]
    need(process == runner == app["actual_process_receipts"]["qualify"],
         "same entire original failed qualifier supervisor receipt")
    for role, timeout, success in (("reference", 300, True), ("native", 1800, True),
                                  ("pure", 900, True), ("qualify", 900, False)):
        receipt = app["actual_process_receipts"][role]
        need(receipt["started"] is True and (receipt["exit_code"] == 0) is success
             and receipt["timeout_seconds"] == timeout
             and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
             and receipt["forced_cleanup"] is False
             and not any(receipt.get(key) for key in ("timed_out", "execution_error", "cleanup_errors",
                       "running_descendants_after_cleanup", "terminated_process_groups")),
             "each original phase completed with original budget and actual exit outcome: " + role)
        for channel in ("stdout", "stderr"):
            name = "application/processes/" + role + "/runner." + channel
            need(rows[name]["identity"] == dict(bytes=receipt[channel + "_bytes"],
                                                sha256=receipt[channel + "_sha256"]),
                 "every complete phase output is manifest-bound and whole-TAR-rehashed")
            if name in raw:
                need(identity(raw[name]) == rows[name]["identity"], "entire selected failure child output")
        if success:
            need(receipt["stderr_bytes"] == 0, "unchanged successful-child empty stderr")
    root = manifest["root"]
    expected_tail = ["-I", "-S", "-B",
        root + "/staged-repository/" + contract["original_application_namespace"] + "/qualify.py",
        "--binding", root + "/application/cold-binding/binding.json",
        "--native", root + "/application/native", "--pure", root + "/application/pure",
        "--reference", root + "/application/reference",
        "--reference-process", root + "/application/processes/reference",
        "--output", root + "/application/qualification"]
    need(type(process["argv"]) is list and len(process["argv"]) == len(expected_tail) + 1
         and Path(process["argv"][0]).is_absolute() and process["argv"][1:] == expected_tail,
         "complete original qualifier CLI and exact saved output path")
    capture, native_external = complete_report_links(contract, rows, values)
    originals = ["application/report.json", "application/reference/report.json",
                 "application/native/report.json", "application/pure/report.json",
                 "application/qualification/report.json", "application/cold-binding/binding.json"]
    parts, parts_pin = prepare_complete_parts(contract, rows, target, originals)
    fixture = parse_json(evidence["originals"]["fixtures.json"]["content"].encode("utf-8"))
    origins = {name: dict(original_member=name, identity=rows[name]["identity"], physical=rows[name]["physical"])
               for name in originals}
    origins["manifest"] = metadata["manifest.json"]["identity"]
    diagnostic = D.diagnose(app, qualification, native, pure, reference, fixture, origins)
    diagnostic_pin = save(target / "complete-original-diagnostic.json", diagnostic)
    emission = emit_complete_diagnostic(contract, diagnostic, diagnostic_pin, parts, parts_pin)
    proof = dict(schema="heptatorch.combined22.original-archive.application-receipt.v1",
        status="PASS_COMPLETE_ORIGINAL_APPLICATION_BYTES_ONLY",
        original_artifact=contract["artifacts"]["application"],
        complete_manifest=metadata["manifest.json"]["identity"],
        original_file_count=manifest["file_count"], original_file_bytes=manifest["file_bytes"],
        complete_selected_file_pins={name: rows[name] for name in selected},
        selected_original_bytes=selected_bytes, complete_original_report_binding=capture,
        complete_original_diagnostic=diagnostic_pin,
        complete_original_parts_index=parts_pin, complete_diagnostic_stdout=emission,
        original_application_status=app["status"], original_qualification_status=qualification["status"],
        original_reference_status=reference["status"], original_native_status=native["status"],
        original_pure_status=pure["status"], original_native_executed=app["native_executed"],
        original_Torch_executed=app["Torch_executed"],
        original_reference_process_reported_success=True, original_native_process_reported_success=True,
        original_pure_process_reported_success=True, original_qualification_process_reported_failure=True,
        original_qualifier_reexecuted=False, compiler_executed=False, native_executed=False,
        Torch_executed=False, original_failure_reclassified=False, qualification="HOLD")
    save(target / "complete-original-receipt.json", proof)
    return proof, values["application/cold-binding/binding.json"], diagnostic_pin, native_external


def receive_native(P, R, Q, A, contract, token, cache, output, provided, binding, native_external):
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
    need(binding["schema"] == "heptatorch.rankn-f32-dag22-bool-ordinary57-affinity3435.actual-cold-binding.v1"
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
    original_root = contract["artifacts"]["native"]["root"]
    cross_archive = []
    for fact in native_external:
        prefix = original_root + "/"
        need(fact["path"].startswith(prefix), "one exact original native root")
        name = fact["path"][len(prefix):]
        Q.canonical_member(name)
        need(name in rows and fact["complete_original_record"] ==
             dict(identity=rows[name]["identity"], physical=rows[name]["physical"]),
             "every report-captured native source/image/phase matches the other complete archive")
        cross_archive.append(fact)
    images = {}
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
    result = dict(schema="heptatorch.combined22.original-archive.two-image-binding.v1",
        status="PASS_COMPLETE_ORIGINAL_BUILD_BYTES_AND_CROSS_ARCHIVE_IDENTITIES_ONLY",
        original_artifact=spec, complete_manifest=archive_pin, complete_images=images,
        complete_original_phase_bindings=phase_bindings,
        complete_cross_archive_report_records=cross_archive, selected_original_bytes=total,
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
    result = dict(schema="heptatorch.combined22.original-archives.receipt.v1",
        status="FAIL_COMPLETE_ORIGINAL_ARCHIVE_RECEIPT", original_run_id=50419639592,
        original_head="665af54df3d146bd48b41fa6cb0774b9f5b0d05e", original_attempt=1,
        application=None, native_build=None, complete_original_diagnostic=None,
        original_archives_fully_received=False, native_executed=False, Torch_executed=False,
        compiler_executed=False, original_failure_reclassified=False, qualification="HOLD")
    try:
        modules, contract, evidence, source = source_proof(args.source_lock_sha256, output)
        result["source_proof"] = identity(read_stable(output / "source-proof.json")[0])
        if args.check_only:
            result["status"] = "PASS_FIXED_COMBINED22_ARCHIVE_RECEIVER_SOURCE_ONLY"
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
        app, binding, diagnostic, native_external = receive_application(P, R, Q, D, contract, evidence, token,
            cache, output, args.application_zip)
        result["application"] = app
        result["complete_original_diagnostic"] = diagnostic
        native = receive_native(P, R, Q, A, contract, token, cache, output, args.native_zip, binding, native_external)
        result["native_build"] = native
        after = official(R, contract, token, output / "official/after")
        need(before == after, "both entire finalized original artifact objects unchanged")
        result.update(status="PASS_WHOLE_ORIGINAL_COMBINED22_FAILURE_AND_TWO_BUILD_IMAGES_RECEIVED_ONLY",
                      original_archives_fully_received=True,
                      complete_original_artifact_objects=after,
                      original_application_status=app["original_application_status"],
                      original_reference_status=app["original_reference_status"],
                      original_native_executed=app["original_native_executed"],
                      original_Torch_executed=app["original_Torch_executed"],
                      original_qualification_status=app["original_qualification_status"])
        return 0
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        pin = save(output / "report.json", result)
        print(json.dumps(dict(schema="heptatorch.combined22.original-archives.receipt-stdout.v1",
            status=result["status"], complete_report=pin,
            complete_original_diagnostic=result["complete_original_diagnostic"],
            original_archives_fully_received=result["original_archives_fully_received"],
            original_qualification_status=result.get("original_qualification_status"),
            original_reference_status=result.get("original_reference_status"),
            original_application_status=result.get("original_application_status"),
            original_native_executed=result.get("original_native_executed"),
            original_Torch_executed=result.get("original_Torch_executed"),
            receipt_native_executed=False, receipt_Torch_executed=False,
            original_failure_reclassified=False, qualification="HOLD"), sort_keys=True), flush=True)


if __name__ == "__main__":
    sys.exit(main())
