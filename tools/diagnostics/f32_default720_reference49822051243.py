#!/usr/bin/env python3
"""Read every saved default720 archive byte and the original failed reference receipt.

Saved data only: retained Python, Torch, HIA, ELF and compilers never execute.
Diagnostic success cannot qualify an incomplete reference or native population.
"""
import argparse
import ast
import base64
import datetime
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import traceback
import zipfile

ROOT = Path(__file__).resolve().parents[2]
ARTIFACT = dict(id=17014828780, bytes=972542008,
    sha256="63929d2daee5b1b821828d6d0a801cbbb7d648d67e7aaf755cad08d5e83b4564",
    run_id=49822051243, job_id=153506808803,
    head_sha="f7b29ee62c43f3462381ad9b8c37ddcb6dec5920",
    name="f32-explicit-factory-default720-49822051243-1")
EXPECTED_TAR = dict(bytes=2600898560,
    sha256="b2c9f28c84b6866d4ba012f44b92ad5ce828592a2645158d7a9646103d1c9787")
EXPECTED_MEMBERS = 39026
ORIGINAL_ROOT = "/home/runner/work/_temp/hia-f32-explicit-factory-default720"
ORIGINAL_WORKSPACE = "/home/runner/work/HeptaTorch/HeptaTorch"
REFERENCE = "evidence/lifecycle-reference/"
REQUIRED = tuple(REFERENCE + name for name in
    ("execution/runner.json", "execution/runner.stdout", "execution/runner.stderr", "report.json"))
OPTIONAL = tuple(REFERENCE + name for name in ("observed/report.json", "readback.json"))
PINS = json.loads(r'''{"tests/f32_explicit_factory_modes_v1/collect.py":{"bytes":6954,"sha256":"b8755a4ea48bbe7a3b1c9049ca7b6d420f184c79c9eee576d90a0281fbcd3473"},"tests/f32_explicit_factory_modes_v1/admission.py":{"bytes":28127,"sha256":"8f8c20d1819aca13ee444a470e613e86fd27e45b5f37fbff43395ee57322bead"},"tests/f32_explicit_factory_modes_v1/reference.py":{"bytes":23229,"sha256":"bf288824e3ccf3b02ad96fdb30d1c61f47d377f99bfb21df65336875ca28abaa"},"tests/f32_explicit_factory_modes_v1/reference_rows.py":{"bytes":26700,"sha256":"2c33e8d83b23e2a0a777e35550659b78875b3d8ec0dac376daab6487c196d765"},"tests/capacity_f32_public_ad_interop_v2/admission.py":{"bytes":15553,"sha256":"f2517ca3b8681f1b56b27699964b4e77de0e16ad50b45fc5220be2880f4828ec"},"tests/current_runtime_process.py":{"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"tools/current_runtime/f32_factory_explicit_modes_v1/archive.py":{"bytes":5023,"sha256":"4f9385afd5254cc2bea60f23752b450a937f4d1736e94a30d7f8c33bda8fd9a5"},".github/workflows/hia-f32-explicit-factory-default720.yml":{"bytes":22600,"sha256":"dfb77eedd9d205cd26e044949040a352c4a9e744e253bb7b43397bd86c8fd57a"},"tests/public_dtype_sysv_v1/reference.py":{"bytes":25160,"sha256":"32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5"}}''')
DOWNLOAD_DERIVATION = json.loads(r'''{"path":"tests/public_dtype_sysv_v1/reference.py","original":{"bytes":25160,"sha256":"32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5"},"current":{"bytes":25160,"sha256":"b3c2a6bce943213c06f15a1a0b952ee30a6fba435e5578f080b608a74c24d6c2"},"edits":[{"before":"ARTIFACT = dict(id=16973302069, bytes=468822207,\n    sha256=\"09bcc3ba73a47434784130d48d1732ff9992569fab88b6ea505237a8be74ee17\",\n    run_id=49742353136, job_id=153233777252,\n    head_sha=\"d982558cb32dcbcfa798c309dfb609915857b70a\")\n","after":"ARTIFACT = dict(id=17014828780, bytes=972542008,\n    sha256=\"63929d2daee5b1b821828d6d0a801cbbb7d648d67e7aaf755cad08d5e83b4564\",\n    run_id=49822051243, job_id=153506808803,\n    head_sha=\"f7b29ee62c43f3462381ad9b8c37ddcb6dec5920\")\n","count":1,"position":667}],"scope":"Only the fixed saved artifact identity changes. Every complete original helper definition remains byte identical; only download() is called."}''')


def need(ok, reason):
    if not ok:
        raise ValueError("saved default720 reference diagnostic: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        stream.write(canonical(value) + "\n")


def note(phase, **fields):
    print(canonical(dict(phase=phase,
        UTC=datetime.datetime.now(datetime.timezone.utc).isoformat(), **fields)), flush=True)


def file_identity(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete file: " + str(path))
    state, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            state.update(block)
            size += len(block)
    after = path.lstat()
    need(size == before.st_size and all(getattr(before, key) == getattr(after, key)
         for key in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")),
         "full file stable through complete read: " + str(path))
    return dict(bytes=size, sha256=state.hexdigest())


def relative(name):
    need(type(name) is str and name and "\0" not in name, "ordinary archive member name")
    path = PurePosixPath(name)
    need(str(path) == name and not path.is_absolute()
         and all(part not in ("", ".", "..") for part in path.parts),
         "canonical complete archive member path: " + name)
    return path


def definitions(raw):
    result = {}
    lines = raw.splitlines(keepends=True)
    for node in ast.parse(raw).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in result, "unique whole trusted helper definition")
            result[node.name] = b"".join(lines[node.lineno - 1:node.end_lineno])
    return result


def fixed_sources():
    result = {}
    for relative_path, expected in PINS.items():
        path = ROOT / relative_path
        raw = path.read_bytes()
        need(stat.S_ISREG(path.lstat().st_mode) and identity(raw) == expected,
             "complete frozen source bytes and SHA: " + relative_path)
        if relative_path.endswith(".py"):
            ast.parse(raw, filename=str(path))
        result[relative_path] = raw
    return result


def downloader(sources):
    row = DOWNLOAD_DERIVATION
    original = sources[row["path"]]
    need(identity(original) == row["original"], "whole original trusted download module")
    current, positions = original, []
    for edit in row["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        need(edit["count"] == 1 and before != after and current.count(before) == 1,
             "one exact fixed-artifact edit")
        position = current.index(before)
        need(position == edit["position"], "whole helper edit position")
        positions.append(position)
        current = current[:position] + after + current[position + len(before):]
    need(identity(current) == row["current"], "entire derived download source")
    inverse = current
    for edit, position in reversed(list(zip(row["edits"], positions))):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(inverse[position:position + len(after)] == after, "whole positional download inverse")
        inverse = inverse[:position] + before + inverse[position + len(after):]
    global_inverse = current
    for edit in reversed(row["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(global_inverse.count(after) == edit["count"], "whole global download inverse count")
        global_inverse = global_inverse.replace(after, before)
    need(inverse == global_inverse == original and definitions(original) == definitions(current),
         "every original helper definition and every source byte recovered")
    path = ROOT / row["path"]
    spec = importlib.util.spec_from_file_location("fixed_default720_saved_artifact_download", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(current, str(path) + ":saved-default720-artifact", "exec",
                 dont_inherit=True, optimize=0), module.__dict__)
    need(module.ARTIFACT == {key: ARTIFACT[key] for key in
         ("id", "bytes", "sha256", "run_id", "job_id", "head_sha")},
         "download limited to the exact original failed artifact")
    return module


class HashReader:
    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()
        self.size = 0

    def read(self, count=-1):
        raw = self.stream.read(count)
        self.digest.update(raw)
        self.size += len(raw)
        return raw


def read_archive(directory, metadata):
    zip_path = directory / "artifact.zip"
    metadata_path = directory / "artifact-metadata.json"
    metadata_raw = metadata_path.read_bytes()
    need(json.loads(metadata_raw) == metadata and metadata["name"] == ARTIFACT["name"]
         and metadata["id"] == ARTIFACT["id"] and metadata["size_in_bytes"] == ARTIFACT["bytes"]
         and metadata["digest"] == "sha256:" + ARTIFACT["sha256"] and metadata["expired"] is False
         and metadata["workflow_run"]["id"] == ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "entire official artifact metadata identifies this failed run")
    need(file_identity(zip_path) == {key: ARTIFACT[key] for key in ("bytes", "sha256")},
         "every downloaded ZIP byte admitted before saved data")
    selected_root = directory / "selected"
    selected_root.mkdir()
    selected, zip_inventory, members_read = {}, {}, {}
    counts = dict(files=0, directories=0, symlinks=0, regular_file_bytes=0)
    with zipfile.ZipFile(zip_path, "r") as bundle:
        infos = bundle.infolist()
        need(len(infos) == 2 and {row.filename for row in infos} ==
             {"complete-build.tar", "manifest.json"},
             "entire original two-member ZIP without duplicates or omitted members")
        for row in infos:
            relative(row.filename)
            mode = (row.external_attr >> 16) & 0xffff
            need(not row.is_dir() and not row.flag_bits & 1 and not stat.S_ISLNK(mode),
                 "ordinary unencrypted ZIP member")
            zip_inventory[row.filename] = dict(bytes=row.file_size,
                compressed_bytes=row.compress_size, CRC=row.CRC, mode=mode)
        info = bundle.getinfo("manifest.json")
        need(0 < info.file_size <= 64 << 20, "complete bounded manifest extent")
        with bundle.open(info) as stream:
            manifest_raw = stream.read((64 << 20) + 1)
            need(len(manifest_raw) == info.file_size and stream.read(1) == b"",
                 "every manifest byte and original ZIP CRC consumed")
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch.f32-explicit-modes.complete-build-archive.v1"
             and manifest["status"] == "PASS_COMPLETE_BUILD_ARCHIVE_MEMBER_BYTES"
             and manifest["original_root"] == ORIGINAL_ROOT and manifest["archive"] == EXPECTED_TAR
             and manifest["original_files_unchanged"] is True
             and manifest["native_runtime_executed"] is False
             and manifest["numerical_qualification"] is False
             and type(manifest["members"]) is dict and len(manifest["members"]) == EXPECTED_MEMBERS,
             "entire original transport-only manifest and exact full population")
        members = manifest["members"]
        for name, row in members.items():
            relative(name)
            need(type(row) is dict and type(row.get("mode")) is int and 0 <= row["mode"] <= 0o7777,
                 "exact original member mode")
        need(set(REQUIRED) <= set(members), "all original collector and supervisor evidence exists")
        need(bundle.getinfo("complete-build.tar").file_size == EXPECTED_TAR["bytes"],
             "entire expected TAR extent in ZIP")
        with bundle.open("complete-build.tar") as stream:
            reader = HashReader(stream)
            with tarfile.open(fileobj=reader, mode="r|", encoding="utf-8", errors="surrogateescape") as tar:
                for member in tar:
                    name = member.name.rstrip("/") if member.isdir() else member.name
                    relative(name)
                    need(name in members and name not in members_read,
                         "each full original TAR member appears exactly once")
                    row = members[name]
                    need(member.mode == row["mode"], "complete original TAR mode: " + name)
                    if row["kind"] == "directory":
                        need(set(row) == {"kind", "mode"} and member.isdir() and member.size == 0,
                             "exact complete directory record")
                        counts["directories"] += 1
                    elif row["kind"] == "symlink":
                        need(set(row) == {"kind", "mode", "target"} and member.issym()
                             and member.linkname == row["target"] and member.size == 0,
                             "exact original symbolic link text, never followed")
                        counts["symlinks"] += 1
                    else:
                        need(set(row) == {"kind", "mode", "bytes", "sha256"}
                             and row["kind"] == "file" and member.isreg() and member.size == row["bytes"],
                             "complete original regular file record")
                        payload = tar.extractfile(member)
                        need(payload is not None, "entire file payload available")
                        output = target = None
                        if name in REQUIRED or name in OPTIONAL:
                            target = selected_root.joinpath(*relative(name).parts)
                            target.parent.mkdir(parents=True, exist_ok=True)
                            output = target.open("xb")
                        state, size = hashlib.sha256(), 0
                        try:
                            with payload:
                                for block in iter(lambda: payload.read(1 << 20), b""):
                                    state.update(block)
                                    size += len(block)
                                    if output is not None:
                                        output.write(block)
                        finally:
                            if output is not None:
                                output.close()
                        need(dict(bytes=size, sha256=state.hexdigest()) ==
                             {key: row[key] for key in ("bytes", "sha256")},
                             "every original regular file byte: " + name)
                        counts["files"] += 1
                        counts["regular_file_bytes"] += size
                        if target is not None:
                            need(file_identity(target) == {key: row[key] for key in ("bytes", "sha256")},
                                 "every selected saved-data copy matches the full archive")
                            selected[name] = dict(path=str(target), original_mode=row["mode"],
                                bytes=size, sha256=row["sha256"])
                    members_read[name] = row
            while reader.read(1 << 20):
                pass
            tar_identity = dict(bytes=reader.size, sha256=reader.digest.hexdigest())
        need(tar_identity == EXPECTED_TAR and set(members_read) == set(members)
             and len(members_read) == EXPECTED_MEMBERS,
             "all TAR data, headers, links, padding, trailing bytes and original members")
        zip_inventory["complete-build.tar"]["sha256"] = tar_identity["sha256"]
        zip_inventory["manifest.json"]["sha256"] = identity(manifest_raw)["sha256"]
    need(file_identity(zip_path) == {key: ARTIFACT[key] for key in ("bytes", "sha256")}
         and metadata_path.read_bytes() == metadata_raw,
         "complete ZIP and official metadata unchanged after full readback")
    (directory / "manifest.json").write_bytes(manifest_raw)
    inventory = {name: row for name, row in members.items()
                 if name.startswith(REFERENCE) or name.startswith("evidence/private-")}
    dump(directory / "reference-member-inventory.json", inventory)
    return dict(complete_zip={key: ARTIFACT[key] for key in ("bytes", "sha256")},
        complete_zip_inventory=zip_inventory, complete_tar=tar_identity,
        complete_manifest=identity(manifest_raw), complete_members=len(members_read),
        complete_member_census=counts, selected_saved_data=selected,
        complete_reference_inventory=identity(canonical(inventory).encode() + b"\n"),
        archive_restored_as_executable_input=False), selected, inventory


def bytes_evidence(raw):
    return dict(**identity(raw), base64=base64.b64encode(raw).decode("ascii"),
                text_utf8=raw.decode("utf-8", errors="replace"))


def receipt_diagnosis(selected, inventory):
    def raw(name):
        return Path(selected[REFERENCE + name]["path"]).read_bytes()

    receipt_raw = raw("execution/runner.json")
    receipt = json.loads(receipt_raw)
    stdout, stderr = raw("execution/runner.stdout"), raw("execution/runner.stderr")
    collector_raw = raw("report.json")
    collector = json.loads(collector_raw)
    for channel, stream in (("stdout", stdout), ("stderr", stderr)):
        need(identity(stream) == dict(bytes=receipt[channel + "_bytes"],
                                    sha256=receipt[channel + "_sha256"]),
             "complete child stream equals actual supervisor receipt: " + channel)
    argv = [ORIGINAL_ROOT + "/private-reference/bin/python3.12", "-I", "-B",
        ORIGINAL_WORKSPACE + "/tests/f32_explicit_factory_modes_v1/reference.py",
        "--wheel", ORIGINAL_ROOT + "/private-reference/pytorch-reference-wheel.whl",
        "--lock", ORIGINAL_ROOT + "/private-reference/strict-oracle.lock",
        "--output", ORIGINAL_ROOT + "/" + REFERENCE + "observed",
        "--deterministic-algorithms", "0", "--fill-uninitialized-memory", "1"]
    need(receipt["argv"] == argv and receipt["timeout_seconds"] == 900,
         "actual original complete reference producer and unchanged host budget")
    need(collector["schema"] == "heptatorch.f32-explicit-factory-modes.reference-collection.v1"
         and collector["status"] == "FAIL" and collector["native_executed"] is False
         and collector["torch_executed_by_collector"] is False
         and collector["factory_mode"] == dict(deterministic_algorithms=False,
               fill_uninitialized_memory=True, warn_only=False),
         "complete original collector failure and requested mode")
    need("actual supervised process completed with both EOFs and no cleanup" in collector["traceback"],
         "exact original failed completion predicate is retained")
    completed = dict(
        started=receipt.get("started") is True,
        exit_zero=receipt.get("exit_code") == 0,
        stdout_EOF=receipt.get("stdout_EOF") is True,
        stderr_EOF=receipt.get("stderr_EOF") is True,
        no_forced_cleanup=receipt.get("forced_cleanup") is False,
        no_timeout=not receipt.get("timed_out"),
        no_execution_error=not receipt.get("execution_error"),
        no_cleanup_errors=not receipt.get("cleanup_errors"),
        no_running_descendants=not receipt.get("running_descendants_after_cleanup"),
        no_terminated_groups=not receipt.get("terminated_process_groups"))
    need(not all(completed.values()), "original strict completed predicate still rejects")
    progress, other_stdout = [], []
    for line in stdout.splitlines():
        try:
            value = json.loads(line)
        except (ValueError, UnicodeDecodeError):
            other_stdout.append(bytes_evidence(line))
            continue
        if type(value) is dict and set(value) == {"completed", "planned"}:
            need(type(value["completed"]) is int and 0 < value["completed"] <= 720
                 and value["planned"] == 720
                 and (not progress or progress[-1]["completed"] < value["completed"]),
                 "actual monotonic full-reference progress records")
            progress.append(value)
        else:
            other_stdout.append(value)
    classifications = []
    if receipt.get("timed_out") is True:
        classifications.append("actual_supervisor_timeout")
    if receipt.get("execution_error"):
        classifications.append("supervisor_execution_error")
    if receipt.get("exit_code") != 0:
        classifications.append("actual_child_nonzero_exit")
    if receipt.get("forced_cleanup") is True:
        classifications.append("actual_supervisor_cleanup")
    if receipt.get("stdout_EOF") is not True or receipt.get("stderr_EOF") is not True:
        classifications.append("actual_stream_EOF_incomplete")
    if receipt.get("cleanup_errors") or receipt.get("running_descendants_after_cleanup"):
        classifications.append("actual_cleanup_incomplete")
    optional = {}
    for name in OPTIONAL:
        if name in selected:
            body = Path(selected[name]["path"]).read_bytes()
            optional[name] = dict(identity=identity(body), data=json.loads(body))
        else:
            optional[name] = dict(present_in_complete_archive=name in inventory)
    return dict(original_child_receipt=receipt,
        original_child_receipt_identity=identity(receipt_raw),
        complete_original_stdout=bytes_evidence(stdout),
        complete_original_stderr=bytes_evidence(stderr),
        original_collector_report=collector,
        original_collector_report_identity=identity(collector_raw),
        exact_failed_completion_predicate_terms=completed,
        actual_process_classifications=classifications,
        complete_progress_records=progress, other_complete_stdout_records=other_stdout,
        last_reported_completed_cases=progress[-1]["completed"] if progress else None,
        progress_is_not_a_complete_observed_case_count=True,
        retained_observation_members={name: row for name, row in inventory.items()
            if name.startswith(REFERENCE + "observed/")},
        optional_original_final_reports=optional,
        original_720_and_4320_predicates_unchanged=True,
        saved_prefix_not_numerically_qualified=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "trusted host Python -I -S -B")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh canonical diagnostic output")
    output.mkdir(parents=True)
    result = dict(schema="heptatorch.f32-default720.saved-reference-diagnostic.v1",
        status="FAIL_SAVED_REFERENCE_DIAGNOSTIC", original_artifact=ARTIFACT,
        original_qualification_status="failure",
        original_qualification_failure_preserved=True,
        retained_code_executed=False, torch_executed=False, native_executed=False,
        archived_receipt_does_not_mean_original_test_passed=True, numerical_qualification=False)
    try:
        sources = fixed_sources()
        note("complete-frozen-reader-sources", sources=PINS)
        module = downloader(sources)
        metadata = module.download(output)
        note("exact-original-artifact-downloaded", artifact=ARTIFACT)
        archive, selected, inventory = read_archive(output, metadata)
        dump(output / "archive-readback.json", archive)
        note("complete-ZIP-TAR-and-manifest-readback", **archive)
        diagnosis = receipt_diagnosis(selected, inventory)
        for path, raw in sources.items():
            need((ROOT / path).read_bytes() == raw, "all fixed reader sources unchanged: " + path)
        result.update(status="PASS_COMPLETE_SAVED_REFERENCE_PROCESS_DIAGNOSTIC",
            complete_frozen_source_identities=PINS,
            complete_download_helper_inverse=DOWNLOAD_DERIVATION,
            complete_archive_readback=archive, diagnosis=diagnosis,
            all_frozen_sources_unchanged=True)
        note("complete-original-reference-process-diagnosis", **diagnosis)
    except BaseException:
        result["diagnostic_traceback"] = traceback.format_exc()
        raise
    finally:
        dump(output / "diagnostic.json", result)
    note("saved-diagnostic-final", status=result["status"],
         diagnostic=file_identity(output / "diagnostic.json"),
         original_qualification_status=result["original_qualification_status"],
         numerical_qualification=False)


if __name__ == "__main__":
    main()
