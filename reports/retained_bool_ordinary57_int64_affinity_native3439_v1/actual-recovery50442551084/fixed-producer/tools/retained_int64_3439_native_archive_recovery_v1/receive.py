#!/usr/bin/env python3
"""Read the fixed failedInt643439 archive completely and forward its original reports in bounded byte ranges.
No archived code, native compiler, linker, HIA application or Torch process is executed.
"""
import argparse
import ast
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
ROOT = HERE.parents[1]
NAMESPACE = "tools/retained_int64_3439_native_archive_recovery_v1"
SOURCE = {"bytes":11299969,"sha256":"9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"}
PREFIX = "retained-int64-3439-native-archive-recovery/"

def need(ok, reason):
    if not ok:
        raise AssertionError("fixed guarded2487 pure join: " + reason)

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
        raise AssertionError("fixed retained-int64-3439 archive receipt: " + reason)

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

def apply_archive_derivation(P, ledger, actual):
    raw = ledger["complete_original_source"].encode("utf-8")
    require(identity(raw) == ledger["input"], "whole original archive-reader body")
    for edit in ledger["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        require(identity(raw) == edit["input"] and raw.count(before) == edit["count"],
                "complete archive-reader edit input and exact multiplicity")
        transformed = raw.replace(before, after)
        require(identity(transformed) == edit["output"] and transformed.count(after) == edit["count"]
                and transformed.replace(after, before) == raw, "whole forward and global inverse")
        cursor, shifts, positions = 0, 0, []
        while True:
            at = raw.find(before, cursor)
            if at < 0:
                break
            positions.append(dict(before_byte_offset=at, after_byte_offset=at + shifts))
            shifts += len(after) - len(before)
            cursor = at + len(before)
        require(positions == edit["positions"], "all exact whole-source edit positions")
        inverse = transformed
        for position in reversed(positions):
            at = position["after_byte_offset"]
            require(inverse[at:at + len(after)] == after, "complete coordinate inverse interval")
            inverse = inverse[:at] + before + inverse[at + len(after):]
        require(inverse == raw, "whole coordinate inverse restores every original byte")
        raw = transformed
    require(raw == actual and identity(raw) == ledger["output"]
            and ledger["only_schema_literals_changed"] is True, "only two complete schema literal edits")
    return dict(original=ledger["input"], received=identity(actual),
                edits=len(ledger["edits"]), complete_forward_and_both_inverses=True)

def original_member_names():
    names = ["run.json", "admission/result.json", "cold/result.json", "custody/result.json"]
    for phase in ("source", "toolchain", "linker32", "linker16", "cold", "custody"):
        names.extend("processes/" + phase + "/" + name
                     for name in ("runner.json", "runner.stdout", "runner.stderr", "controller-failure.txt"))
    names.extend(stage + "/build.json" for stage in ("toolchain", "linker32", "linker16"))
    names.extend("cold/" + side + "/native/" + name for side in ("a", "b")
                 for name in ("build.json", "complete-native-argument-derivation.json"))
    names.extend("cold/" + side + "/source/partition.json" for side in ("a", "b"))
    names.extend("admission/complete-source/" + name for name in (
        "result.json", "failure.json", "literal-composition.json", "original-source-gates.json",
        "complete-input-identities.json", "original65/manifest.json", "packed62/manifest.json",
        "packed62/partition.json", "independent-source-check/build.json"))
    for phase in ("compose", "original65", "packed62", "independent-source-check"):
        names.extend("admission/complete-source/process-" + phase + "/" + name
                     for name in ("process.json", "stdout.bin", "stderr.bin"))
    names.extend("admission/" + name for name in (
        "baseline-first-fit-result.json", "affinity62/manifest.json", "affinity62/partition.json",
        "affinity-independent/build.json"))
    for phase in ("affinity-partition", "affinity-independent"):
        names.extend("admission/processes/" + phase + "/" + name
                     for name in ("runner.json", "runner.stdout", "runner.stderr"))
    names.append("admission/int64-composition/source-admission.json")
    names.extend("admission/processes/int64-compose/" + name
                 for name in ("runner.json", "runner.stdout", "runner.stderr"))
    return names

def validate_metadata(contract, run, jobs, artifacts, artifact=None):
    require(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
            and run["repository"]["full_name"] == contract["repository"]
            and run["head_repository"]["full_name"] == contract["repository"]
            and run["repository"]["id"] == contract["repository_id"]
            and run["head_repository"]["id"] == contract["repository_id"]
            and run["workflow_id"] == contract["workflow_id"] and run["run_attempt"] == 1
            and run["event"] == "push" and run["head_branch"] == contract["branch"]
            and run["path"] == contract["original_workflow"]
            and (run["status"], run["conclusion"]) == ("completed", "failure"),
            "exact original failed terminal run and attempt")
    require(type(jobs["total_count"]) is int and jobs["total_count"] == len(jobs["jobs"]) == 1,
            "complete original single-job metadata page")
    job = jobs["jobs"][0]
    require(job["id"] == contract["job_id"] and job["run_id"] == run["id"]
            and job["head_sha"] == contract["run_head"] and job["run_attempt"] == 1
            and job["name"] == "native" and job["head_branch"] == contract["branch"]
            and (job["status"], job["conclusion"]) == ("completed", "failure"),
            "exact original failed producing job")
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
                head=run["head_sha"], original_run_conclusion="failure",
                original_job_conclusion="failure", complete_original_steps=job["steps"],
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


def source_proof(lock_sha, output):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "isolated CPython3.12 -I -S -B")
    require(re.fullmatch("[0-9a-f]{64}", lock_sha) is not None, "complete source-lock pin")
    lock_raw, lock_physical = read_stable(HERE / "source-lock.json")
    require(len(lock_raw) <= 2 << 20 and identity(lock_raw)["sha256"] == lock_sha,
            "workflow-pinned whole source lock")
    lock = json.loads(lock_raw)
    require(lock["schema"] == "heptatorch.retained-int64-3439.native-archive-recovery.source-lock.v1"
            and type(lock["files"]) is dict and lock["files"], "fixed full source-lock schema")
    sources, facts = {}, {}
    for name, expected in sorted(lock["files"].items()):
        require(type(name) is str and str(PurePosixPath(name)) == name
                and name.startswith(NAMESPACE + "/") and ".." not in PurePosixPath(name).parts,
                "contained fixed recovery source")
        raw, physical = read_stable(ROOT / name, expected)
        sources[name] = raw
        facts[name] = dict(identity=identity(raw), physical={k: str(v) for k, v in physical.items()})
        if name.endswith(".py"):
            compile(raw, str(ROOT / name), "exec", dont_inherit=True, optimize=0)
    modules = []
    for leaf, module_name in (("original_zip_receiver.py", "fixed_complete_ZIP_reader"),
                             ("original_download_codec.py", "fixed_download_and_byte_codec"),
                             ("archive_reader.py", "fixed_complete_gzip_TAR_reader")):
        path = NAMESPACE + "/" + leaf
        module = types.ModuleType(module_name)
        module.__file__ = str(ROOT / path)
        exec(compile(sources[path], module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
        modules.append(module)
    P, R, A = modules
    require(P.parse_json(lock_raw) == lock, "duplicate-free whole source-lock JSON")
    contract = P.parse_json(sources[NAMESPACE + "/source-contract.json"])
    require(contract["schema"] == "heptatorch.retained-int64-3439.native-archive-recovery.source-contract.v1"
            and contract["repository"] == "TrillionniumFoundation/HeptaTorch"
            and contract["run_id"] == 50430604148 and contract["job_id"] == 155602844386
            and contract["run_head"] == "7b105ca0e37a90bafe07d4a4aff632b30b747455"
            and contract["artifact_id"] == 17290490473
            and contract["zip"] == dict(bytes=165782401,
                sha256="6e21f63eb3ad697429720ff7c587396609ad0f879aecc3800181bc9a736b9ed9"),
            "one exact already finalized original native evidence artifact")
    require(contract["zip_members"] == ["complete-evidence.tar.gz", "complete-archive.json"]
            and contract["source"] == SOURCE and contract["original_native_reexecuted"] is False
            and contract["Torch_reexecuted"] is False and contract["qualification"] == "HOLD",
            "fixed two-member archive and unchanged originalInt643439 candidate")
    require(contract["limits"] == dict(
        maximum_outer_member_bytes=536870912, maximum_manifest_bytes=16777216,
        maximum_original_file_count=32768, maximum_tar_bytes=8589934592,
        maximum_selected_file_count=128, maximum_member_bytes=16777216,
        maximum_selected_original_bytes=67108864, maximum_total_export_bytes=100663296,
        maximum_new_proof_bytes=16777216, maximum_encoded_characters=4194304,
        maximum_part_bytes=900000, maximum_original_stream_bytes=1048576,
        chunk_characters=16384), "all fixed original recovery and original inline transport bounds")
    copied = P.definitions(sources[NAMESPACE + "/receive.py"])
    original = P.definitions(sources[NAMESPACE + "/original_zip_receiver.py"])
    for name in ("need", "identity", "read_stable"):
        require(copied[name] == original[name], "complete original bootstrap body unchanged: " + name)
    archive_derivation = apply_archive_derivation(P,
        P.parse_json(sources[NAMESPACE + "/archive-derivation.json"]),
        sources[NAMESPACE + "/archive_reader.py"])
    archive_source = sources[NAMESPACE + "/original_archive.py"]
    start = archive_source.index(b"def emit(root):\n")
    end = archive_source.index(b"    rows, total = [], 0", start)
    selector = archive_source[start:end].replace(b"def emit(root):", b"def original_member_names():", 1)
    selector += b"    return names\n"
    require(copied["original_member_names"] == selector,
            "every original selected report name and its exact original generation order")
    require(original_member_names() == contract["original_selected_members"],
            "original complete selection recipe preserved")
    require(b'need(len(raw) <= 1048576, "bounded whole native proof payload")' in archive_source
            and b'need(total <= 4194304, "complete native proof inline budget")' in archive_source,
            "original failed member gate and original total inline gate retained as evidence")
    snapshot = {name: P.parse_json(sources[NAMESPACE + "/original-" + name + ".json"])
                for name in ("run", "jobs", "artifacts")}
    observed = validate_metadata(contract, snapshot["run"], snapshot["jobs"], snapshot["artifacts"])
    old_workflow = P.parse_json(sources[NAMESPACE + "/original_workflow.json"])
    require([r["name"] for r in contract["complete_original_steps"] if r["number"] <= 14]
            == ["Set up job"] + [row["name"] for row in old_workflow["jobs"]["native"]["steps"]],
            "all original core workflow step names from its complete fixed source")
    gate = P.parse_json(sources[NAMESPACE + "/original_gate_contract.json"])
    require(gate["candidate"] == SOURCE and gate["functions"] == 3439 and gate["units"] == 62
            and gate["cold_builds"] == 2 and gate["expected_application_compiler_linker_children"] == 126
            and identity(sources[NAMESPACE + "/original_archive.py"]) == gate["local_inputs"]["archive.py"]
            and identity(sources[NAMESPACE + "/original_archive_common.py"]) == gate["local_inputs"]["common.py"],
            "complete original native contract, original writer and original custody source")
    require(old_workflow["jobs"]["native"]["steps"][1]["with"]["path"] == contract["original_base_relative_path"],
            "original separate215-input checkout path")
    workflow_raw, workflow_physical = read_stable(ROOT / contract["current_workflow"])
    workflow = P.parse_json(workflow_raw)
    job = workflow["jobs"]["receive"]
    require(workflow["permissions"] == dict(contents="read", actions="read")
            and job["runs-on"] == "ubuntu-24.04" and job["timeout-minutes"] == 30
            and "env" not in job and len(job["steps"]) == 5
            and lock_sha in job["steps"][1]["run"] and lock_sha in job["steps"][2]["run"],
            "fixed independent read-only workflow and complete source lock")
    for name, raw in sources.items():
        require(read_stable(ROOT / name, identity(raw))[0] == raw,
                "all complete fixed source bytes unchanged")
    require(read_stable(HERE / "source-lock.json") == (lock_raw, lock_physical)
            and read_stable(ROOT / contract["current_workflow"]) == (workflow_raw, workflow_physical),
            "whole source lock and workflow physically unchanged")
    report = dict(schema="heptatorch.retained-int64-3439.native-archive-recovery.source-admission.v1",
        status="PASS_COMPLETE_FIXED_NATIVE_ARCHIVE_RECOVERY_SOURCE_ONLY",
        source_lock=identity(lock_raw), complete_fixed_inputs=facts, complete_workflow=identity(workflow_raw),
        archive_reader_complete_derivation=archive_derivation, original_snapshot_observation=observed,
        original_native_contract=identity(sources[NAMESPACE + "/original_gate_contract.json"]),
        complete_original_selection=original_member_names(),
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        original_ZIP_received=False, generic_controls_reexecuted=False, Python_source_compiled=True,
        archived_code_executed=False, compiler_executed=False, native_executed=False,
        Torch_executed=False, original_qualifiers_reexecuted=False,
        original_failure_reclassified=False, runtime_qualified=False, qualification="HOLD")
    P.save(output / "source-proof.json", report)
    return P, R, A, contract, gate, report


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


def receive_archive(P, A, contract, gate, zip_path, cache, output):
    zip_raw = read_stable(zip_path, contract["zip"])[0]
    zip_report = P.whole_zip(zip_raw, contract["zip_members"], {},
        contract["limits"]["maximum_outer_member_bytes"], cache / "ZIP")
    del zip_raw
    P.save(output / "complete-ZIP-readback.json", zip_report)
    members = zip_report["complete_members"]
    archive_raw = read_stable(cache / "ZIP/complete-members/complete-archive.json",
                             members["complete-archive.json"]["identity"])[0]
    require(len(archive_raw) <= contract["limits"]["maximum_manifest_bytes"],
            "bounded complete original archive manifest")
    archive = P.parse_json(archive_raw)
    write_new(output / "complete-archive.json", archive_raw)
    require(archive["archive"] == members["complete-evidence.tar.gz"]["identity"],
            "entire original gzip member equals its complete manifest identity")
    rows = archive["complete_files"]
    require(type(rows) is list and 0 < len(rows) <= contract["limits"]["maximum_original_file_count"],
            "bounded original complete archive census from actual bytes")
    A.rows_and_extent(archive, len(rows))
    pins = {row["path"]: row["identity"] for row in rows}
    names = original_member_names()
    require(len(names) == len(set(names)), "original selection recipe has no duplicate member")
    selected = sorted(set(names) & set(pins))
    require(set(contract["required_original_members"]) <= set(selected),
            "complete original run, cold builds and custody reports are present")
    require(0 < len(selected) <= contract["limits"]["maximum_selected_file_count"]
            and all(pins[name]["bytes"] <= contract["limits"]["maximum_member_bytes"] for name in selected)
            and sum(pins[name]["bytes"] for name in selected)
                <= contract["limits"]["maximum_selected_original_bytes"],
            "whole selected report count and original byte bounds; no field removal")
    proof = A.materialize_and_receive(P, archive,
        cache / "ZIP/complete-members/complete-evidence.tar.gz", archive["archive"],
        len(rows), selected, cache, output / "selected")
    P.save(output / "complete-TAR-readback.json", proof)
    gate_raw = read_stable(HERE / "original_gate_contract.json", contract["original_gate_contract"])[0]
    binding = bind_original_inputs(archive, contract, gate, gate_raw)
    P.save(output / "complete-original-input-binding.json", binding)
    return archive, pins, selected, zip_report, proof, binding


def utf8_ranges(raw, limit):
    require(type(raw) is bytes and type(limit) is int and 4 <= limit <= 900000,
            "bounded complete UTF-8 byte-range input")
    require(raw.decode("utf-8").encode("utf-8") == raw,
            "whole original report is exact strict UTF-8 without normalization")
    if not raw:
        yield 0, 0, b""
        return
    start = 0
    while start < len(raw):
        end = min(start + limit, len(raw))
        while end < len(raw) and raw[end] & 192 == 128:
            end -= 1
        require(start < end <= len(raw) and end - start <= limit,
                "positive complete bounded byte range")
        part = raw[start:end]
        require(part.decode("utf-8").encode("utf-8") == part,
                "each range ends at a complete UTF-8 scalar")
        yield start, end, part
        start = end


def export_complete(P, R, contract, selected, output):
    paths = ["source-admission/source-proof.json", "complete-archive.json",
             "complete-ZIP-readback.json", "complete-TAR-readback.json",
             "complete-original-input-binding.json", "complete-official-custody.json"]
    paths += ["official/" + phase + "/" + name + ".json"
              for phase in ("before", "after") for name in ("run", "jobs", "artifacts", "artifact")]
    paths += ["selected/" + name for name in selected]
    require(len(paths) == len(set(paths)), "every complete original or new receiver report selected once")
    records, total, encoded = [], 0, 0
    for ordinal, name in enumerate(paths):
        raw, physical = read_stable(output / name)
        maximum = (contract["limits"]["maximum_member_bytes"] if name.startswith("selected/")
                   else contract["limits"]["maximum_new_proof_bytes"])
        require(len(raw) <= maximum, "whole report respects the unchanged recovery member bound")
        parts, cursor, digest = [], 0, hashlib.sha256()
        for index, (start, end, part) in enumerate(utf8_ranges(raw, contract["limits"]["maximum_part_bytes"])):
            require(start == cursor and len(part) <= contract["limits"]["maximum_original_stream_bytes"],
                    "contiguous complete ranges preserve the original per-stream byte cap")
            member = PREFIX + "files/" + ("%04d" % ordinal) + "/part-" + ("%04d" % index) + ".utf8"
            chunks = R.binary_chunks(member, part, "retained-int64-3439-native-complete-report-part")
            chars = sum(len(row["encoded"]) for row in chunks)
            require(chunks and all(len(row["encoded"]) <= contract["limits"]["chunk_characters"]
                                   for row in chunks), "original16KiB complete zlib chunk codec")
            parts.append(dict(index=index, start=start, end=end, member=member,
                identity=identity(part), compressed_identity=chunks[0]["compressed_identity"],
                chunk_count=len(chunks), encoded_characters=chars))
            digest.update(part)
            cursor = end
            encoded += chars
        require(cursor == len(raw) and digest.hexdigest() == identity(raw)["sha256"],
                "all ranges cover every original byte exactly and recover its whole SHA-256")
        total += len(raw)
        records.append(dict(ordinal=ordinal, path=name, identity=identity(raw),
                            physical={key: str(value) for key, value in physical.items()},
                            part_count=len(parts), parts=parts,
                            entire_original_byte_range_covered_once=True))
    require(total <= contract["limits"]["maximum_total_export_bytes"], "unchanged whole export byte budget")
    inventory = dict(schema="heptatorch.retained-int64-3439.native-archive-recovery.complete-export.v1",
        status="COMPLETE_NATIVEINT643439_REPORT_RANGE_EXPORT_PLAN",
        original_run=contract["run_id"], original_job=contract["job_id"], original_attempt=1,
        original_head=contract["run_head"], original_artifact=contract["artifact_id"],
        whole_original_ZIP=contract["zip"], maximum_part_bytes=contract["limits"]["maximum_part_bytes"],
        original_stream_cap=contract["limits"]["maximum_original_stream_bytes"],
        original_encoded_cap=contract["limits"]["maximum_encoded_characters"],
        original_chunk_characters=contract["limits"]["chunk_characters"],
        files=records, file_count=len(records), complete_bytes=total,
        selected_original_members=selected,
        original_report_bytes_changed=False, original_report_bytes_truncated=False,
        original_qualifiers_reexecuted=False, native_executed=False, Torch_executed=False,
        native_qualification_recomputed=False, qualification="HOLD")
    P.save(output / "export-inventory.json", inventory)
    inventory_raw = read_stable(output / "export-inventory.json")[0]
    require(len(inventory_raw) <= contract["limits"]["maximum_part_bytes"],
            "complete range inventory fits one bounded original codec stream")
    initial = R.binary_chunks(PREFIX + "export-inventory.json", inventory_raw,
                              "retained-int64-3439-native-complete-export-inventory")
    all_encoded = encoded + sum(len(row["encoded"]) for row in initial)
    require(total + len(inventory_raw) <= contract["limits"]["maximum_total_export_bytes"]
            and all_encoded <= contract["limits"]["maximum_encoded_characters"],
            "unchanged full raw and4MiB encoded export limits; fail before any partial stdout export")
    for row in initial:
        emit(row)
    observed_encoded = sum(len(row["encoded"]) for row in initial)
    for record in records:
        raw, physical = read_stable(output / record["path"], record["identity"])
        require({key: str(value) for key, value in physical.items()} == record["physical"],
                "same complete newly received physical report before export")
        observed_parts = 0
        for index, (start, end, part) in enumerate(utf8_ranges(raw, contract["limits"]["maximum_part_bytes"])):
            expected = record["parts"][index]
            require((index, start, end, identity(part)) ==
                    (expected["index"], expected["start"], expected["end"], expected["identity"]),
                    "each actual export part is the exact planned original byte range")
            chunks = R.binary_chunks(expected["member"], part, "retained-int64-3439-native-complete-report-part")
            require(len(chunks) == expected["chunk_count"]
                    and sum(len(row["encoded"]) for row in chunks) == expected["encoded_characters"]
                    and chunks[0]["compressed_identity"] == expected["compressed_identity"],
                    "complete compressed bytes and all original chunk metadata remain identical")
            for row in chunks:
                emit(row)
                observed_encoded += len(row["encoded"])
            observed_parts += 1
        require(observed_parts == record["part_count"],
                "no missing or duplicate part in the complete original file")
        require(read_stable(output / record["path"], record["identity"]) == (raw, physical),
                "complete original report bytes and physical metadata unchanged after export")
    require(observed_encoded == all_encoded, "entire emitted encoded byte count matches complete plan")
    return dict(inventory=identity(inventory_raw), file_count=len(records),
                complete_bytes=total, part_count=sum(row["part_count"] for row in records),
                encoded_characters=all_encoded, complete_original_report_export=True,
                original_report_bytes_truncated=False, original_failure_reclassified=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--zip", type=Path)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    require(output.resolve(strict=True) == output, "fresh canonical recovery output")
    source_output = output if args.check_only else output / "source-admission"
    source_output.mkdir(parents=True, exist_ok=True)
    try:
        P, R, A, contract, gate, source_report = source_proof(args.source_lock_sha256, source_output)
        if args.check_only:
            emit(source_report)
            return
        require(args.cache is not None, "separate bounded archive cache is explicit")
        cache = args.cache.absolute()
        cache.mkdir(parents=True, exist_ok=False)
        require(cache.resolve(strict=True) == cache and not cache.is_relative_to(output)
                and not output.is_relative_to(cache), "cache and retained reports are distinct")
        token = os.environ.pop("GITHUB_TOKEN")
        try:
            before, before_observed = official(R, contract, token, output / "official/before")
            if args.zip is None:
                zip_path = cache / "original-native-artifact.zip"
                R.download(contract, token, zip_path)
            else:
                zip_path = args.zip.absolute()
                require(not zip_path.is_relative_to(output) and not zip_path.is_relative_to(cache),
                        "supplied exact ZIP is a separate read-only input")
                read_stable(zip_path, contract["zip"])
            archive, pins, selected, zip_report, tar_report, binding = receive_archive(
                P, A, contract, gate, zip_path, cache, output)
            after, after_observed = official(R, contract, token, output / "official/after")
        finally:
            del token
        require(before == after and before_observed == after_observed,
                "all complete official terminal run/job/artifact records remain unchanged")
        custody = dict(schema="heptatorch.retained-int64-3439.native-archive-recovery.official-custody.v1",
            before=before, after=after, before_observation=before_observed, after_observation=after_observed,
            whole_terminal_metadata_unchanged=True, original_run_failure_preserved=True,
            original_source_run=contract["run_id"], original_source_head=contract["run_head"],
            original_application_outcomes_changed=False, compiler_executed=False,
            native_executed=False, Torch_executed=False, qualification="HOLD")
        P.save(output / "complete-official-custody.json", custody)
        exported = export_complete(P, R, contract, selected, output)
        result = dict(schema="heptatorch.retained-int64-3439.native-archive-recovery.result.v1",
            status="PASS_COMPLETE_NATIVEINT643439_ORIGINAL_ARCHIVE_REPORT_BYTES_ONLY",
            current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
            current_run_attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),
            original_run=contract["run_id"], original_job=contract["job_id"], original_attempt=1,
            original_head=contract["run_head"], original_artifact=contract["artifact_id"],
            whole_original_ZIP=contract["zip"], whole_original_gzip=archive["archive"],
            whole_original_TAR=tar_report["complete_materialized_TAR_identity"],
            complete_original_file_count=tar_report["original_file_count"],
            complete_selected_original_file_count=len(selected),
            complete_original_input_count=binding["complete_original_input_count"],
            complete_export=exported,
            all_original_archive_members_received=True, original_failures_preserved=True,
            original_report_bytes_changed=False, original_report_bytes_truncated=False,
            archived_code_executed=False, original_qualifiers_reexecuted=False,
            compiler_executed=False, native_executed=False, Torch_executed=False,
            original_source_gate_reexecuted=False, native_qualification_recomputed=False,
            runtime_qualified=False, full_pytorch_rewrite_complete=False, qualification="HOLD")
        P.save(output / "result.json", result)
        emit(result)
    except BaseException:
        write_new(output / "failure.txt", traceback.format_exc().encode("utf-8"))
        raise


if __name__ == "__main__":
    main()
