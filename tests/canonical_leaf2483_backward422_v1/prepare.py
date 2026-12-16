#!/usr/bin/env python3
"""Recover every fixed original backward422 input and its complete historical actual references."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARTIFACT = dict(id=16884272788, bytes=190119731,
    sha256="5be2bac404ba13ca3f8286de5f4a983fa6044ee051a64745aa753af946baf3bd",
    run_id=49540029378, job_id=152526468173,
    head_sha="c625fee1e6071b17a0b46ad3dc3b7103f256063e")
LOCKS = ("finite284", "family94", "native44")


def need(ok, message):
    if not ok:
        raise AssertionError("complete original backward422 preparation: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def file_identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete retained file")
    state, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            state.update(block)
            size += len(block)
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(size == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "complete file remains stable through EOF")
    return dict(bytes=size, sha256=state.hexdigest())


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def source_module(path, raw, label):
    value = types.ModuleType(label)
    value.__file__ = str(Path(path).resolve(strict=True))
    sys.modules[label] = value
    exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def inventories():
    originals, references, locks = {}, {}, {}
    for name in LOCKS:
        path = HERE / (name + "-inputs.json")
        raw = path.read_bytes()
        row = json.loads(raw)
        locks[name] = identity(raw)
        for relative, fact in row["original_sources"].items():
            need(originals.setdefault(relative, fact) == fact, "all complete original source pins agree")
        for relative, fact in row.get("actual_reference_files", {}).items():
            relative = ("fresh30/" if name == "native44" else "") + relative
            need(references.setdefault(relative, fact) == fact, "all complete historical actual-reference pins agree")
        need(row["original_reference_archive"]["bytes"] == ARTIFACT["bytes"]
             and row["original_reference_archive"]["sha256"] == ARTIFACT["sha256"]
             and row["original_reference_archive"]["official_run"] == ARTIFACT["run_id"]
             if "original_reference_archive" in row else name == "finite284",
             "the unchanged original reference archive contract")
    need(len(originals) == 79 and len(references) == 23, "every original source and reference file")
    return originals, references, locks


def historical_origin():
    raw = (HERE / "reference-origin.json").read_bytes()
    origin = json.loads(raw)
    need(origin["schema"] == "heptatorch.canonical2483.backward422.historical-reference-origin.v1"
         and origin["original_run"] == ARTIFACT["run_id"]
         and origin["original_job"] == ARTIFACT["job_id"], "whole recorded original capture identity")
    api = {}
    for name, row in origin["official_complete_responses"].items():
        need(identity(row["raw"].encode()) == {key: row[key] for key in ("bytes", "sha256")},
             "entire original official response bytes")
        api[name] = json.loads(row["raw"])
    need(set(api) == {"run", "jobs", "artifacts"}
         and api["run"]["id"] == ARTIFACT["run_id"] and api["run"]["status"] == "completed"
         and api["run"]["conclusion"] == "success" and api["run"]["head_sha"] == ARTIFACT["head_sha"]
         and api["jobs"]["total_count"] == len(api["jobs"]["jobs"]) == 1
         and api["jobs"]["jobs"][0]["id"] == ARTIFACT["job_id"]
         and api["jobs"]["jobs"][0]["conclusion"] == "success"
         and api["artifacts"]["total_count"] == len(api["artifacts"]["artifacts"]) == 1,
         "complete official original successful capture and artifact response")
    artifact = api["artifacts"]["artifacts"][0]
    need(artifact["id"] == ARTIFACT["id"] and artifact["size_in_bytes"] == ARTIFACT["bytes"]
         and artifact["digest"] == "sha256:" + ARTIFACT["sha256"]
         and artifact["workflow_run"]["id"] == ARTIFACT["run_id"]
         and artifact["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "the fixed historical ZIP is the complete official artifact")
    log = origin["official_complete_job_log"]
    need(identity(log["raw"].encode()) == {key: log[key] for key in ("bytes", "sha256")},
         "entire original official job log retained")
    return dict(source=identity(raw), run=ARTIFACT["run_id"], job=ARTIFACT["job_id"],
        artifact=ARTIFACT, original_capture_success=True,
        old_native_qualification_transferred=False, current_private_reference_qualification_claimed=False)


def downloader():
    path = HERE / "download-source.json"
    row = json.loads(path.read_bytes())
    original_path = ROOT / row["path"]
    raw = original_path.read_bytes()
    need(identity(raw) == row["original"], "whole pinned original download module")
    source_path = HERE / "sources.py"
    guard = source_module(source_path, source_path.read_bytes(), "backward422_download_source_inverse")
    derived, positions = guard.transform(raw, row["edits"])
    need(identity(derived) == row["derived"] and positions == row["positions"]
         and len(row["edits"]) == 1, "one whole explicit artifact-constant edit and both source inverses")
    for name, pin in row["protected_definitions"].items():
        need(guard.definition(raw, name) == guard.definition(derived, name)
             and identity(guard.definition(raw, name)) == pin, "every whole original download-module definition")
    module = source_module(original_path, derived, "backward422_original_complete_download_only")
    need(module.ARTIFACT == ARTIFACT, "exact fixed original reference artifact")
    return module, derived, dict(ledger=identity(path.read_bytes()), original=row["original"],
        derived=row["derived"], complete_original_source_inverse=True,
        only_artifact_constant_changed=True, only_download_function_invoked=True)


def complete_zip(directory, references, restore=False):
    directory = Path(directory).resolve(strict=True)
    archive = directory / "artifact.zip"
    need(file_identity(archive) == {key: ARTIFACT[key] for key in ("bytes", "sha256")},
         "complete original ZIP length and digest")
    metadata = json.loads((directory / "artifact-metadata.json").read_bytes())
    need(metadata["id"] == ARTIFACT["id"] and metadata["size_in_bytes"] == ARTIFACT["bytes"]
         and metadata["digest"] == "sha256:" + ARTIFACT["sha256"]
         and metadata["workflow_run"]["id"] == ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "complete retained official archive metadata")
    wanted = {"evidence/" + relative: relative for relative in references}
    rows, selected, seen = [], {}, set()
    with zipfile.ZipFile(archive, "r") as source:
        infos = source.infolist()
        need(infos and len({row.filename for row in infos}) == len(infos), "complete unique ZIP central directory")
        for info in infos:
            name = info.filename
            path = PurePosixPath(name.rstrip("/") if info.is_dir() else name)
            need(str(path) == (name.rstrip("/") if info.is_dir() else name)
                 and not path.is_absolute() and path.parts
                 and all(part not in ("", ".", "..") for part in path.parts)
                 and "\0" not in name and "\\" not in name and not info.flag_bits & 1,
                 "ordinary canonical original archive member")
            kind = stat.S_IFMT(info.external_attr >> 16)
            need(kind in ((0, stat.S_IFDIR) if info.is_dir() else (0, stat.S_IFREG)),
                 "every original ZIP member is an ordinary file or directory")
            need(name not in seen, "all original archive member names unique")
            seen.add(name)
            if info.is_dir():
                need(info.file_size == 0, "empty explicit archive directory")
                rows.append(dict(name=name, directory=True, bytes=0))
                continue
            matches = [relative for key, relative in wanted.items()
                       if name == key or name.endswith("/" + key)]
            need(len(matches) <= 1, "one exact historical-reference target per member")
            selected_name = matches[0] if matches else None
            target = directory / "references" / selected_name if selected_name is not None else None
            target_stream = None
            if target is not None:
                need(selected_name not in selected, "every fixed historical reference appears exactly once")
                if restore:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target_stream = target.open("xb")
            state, length = hashlib.sha256(), 0
            try:
                with source.open(info, "r") as stream:
                    for block in iter(lambda: stream.read(1 << 20), b""):
                        state.update(block)
                        length += len(block)
                        need(length <= info.file_size, "complete bounded original ZIP member extent")
                        if target_stream is not None:
                            target_stream.write(block)
                need(length == info.file_size, "entire original ZIP member and CRC through EOF")
            finally:
                if target_stream is not None:
                    target_stream.close()
            fact = dict(bytes=length, sha256=state.hexdigest())
            rows.append(dict(name=name, **fact, compressed_bytes=info.compress_size, crc32=info.CRC))
            if target is not None:
                need(fact == references[selected_name] == file_identity(target),
                     "every historical reference byte equals its complete original frozen lock")
                selected[selected_name] = dict(member=name, **fact)
    need(set(selected) == set(references), "all twenty-three complete actual-reference files recovered")
    need(file_identity(archive) == {key: ARTIFACT[key] for key in ("bytes", "sha256")},
         "whole original ZIP remains unchanged after all CRC and reference checks")
    encoded = (json.dumps(rows, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()
    return dict(status="PASS_COMPLETE_ORIGINAL_REFERENCE_ZIP_AND_ALL23_FIXED_FILES",
        archive={key: ARTIFACT[key] for key in ("bytes", "sha256")},
        metadata=file_identity(directory / "artifact-metadata.json"),
        archive_members=len(rows), archive_payload_bytes=sum(row["bytes"] for row in rows),
        complete_member_inventory=identity(encoded), selected=selected,
        every_archive_member_read_through_EOF=True, all_member_CRCs_checked=True), rows


def prepared(directory):
    directory = Path(directory).resolve(strict=True)
    report = json.loads((directory / "report.json").read_bytes())
    originals, references, locks = inventories()
    need(report["status"] == "PASS_COMPLETE_ORIGINAL_BACKWARD422_INPUT_PREPARATION"
         and report["locks"] == locks and report["historical_origin"] == historical_origin(),
         "entire successful historical-input preparation")
    source_path = HERE / "sources.py"
    guard = source_module(source_path, source_path.read_bytes(), "backward422_prepared_complete_source_guard")
    current_source_proof = guard.check()
    source_preflight_path = directory / "source-preflight.json"
    source_preflight_raw = source_preflight_path.read_bytes()
    need(file_identity(source_preflight_path) == identity(source_preflight_raw)
         and json.loads(source_preflight_raw) == report["source_proof"] == current_source_proof,
         "the complete saved source preflight equals every current source predicate")
    _, complete_downloader, download_inverse = downloader()
    producer = directory / "producer"
    need({path.relative_to(producer).as_posix() for path in producer.rglob("*")
          if path.is_file() or path.is_symlink()} ==
         {"complete-download-module.py", "complete-download-module-inverse.json"},
         "exact full preparation producer source and inverse census")
    need(file_identity(producer / "complete-download-module.py") == identity(complete_downloader),
         "every byte of the saved original download-only producer")
    inverse_path = producer / "complete-download-module-inverse.json"
    inverse_raw = inverse_path.read_bytes()
    need(file_identity(inverse_path) == identity(inverse_raw)
         and json.loads(inverse_raw) == report["download_source_inverse"] == download_inverse,
         "complete saved original download-source inverse independently rechecked")
    producer_sources = {name: file_identity(producer / name) for name in
                        ("complete-download-module.py", "complete-download-module-inverse.json")}
    for root, pins in ((directory / "original-repository", originals), (directory / "references", references)):
        found = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() or p.is_symlink()}
        need(found == set(pins), "every complete retained original input, with no extra or missing paths")
        for relative, pin in pins.items():
            need(file_identity(root / relative) == pin, "complete retained original source or actual reference")
    proof, rows = complete_zip(directory, references)
    need(proof == report["complete_archive"]
         and json.loads((directory / "zip-members.json").read_bytes()) == rows,
         "complete original archive census and actual-reference custody reexecuted")
    return dict(schema="heptatorch.canonical2483.backward422.prepared-input-readback.v1",
        status="PASS_COMPLETE_ORIGINAL_BACKWARD422_PREPARED_INPUT_READBACK",
        original_sources=originals, historical_actual_reference_files=references,
        source_count=79, actual_reference_files=23, complete_archive=proof,
        historical_origin=report["historical_origin"], locks=locks,
        complete_preparation_producer_sources=producer_sources,
        complete_original_download_source_inverse=download_inverse,
        complete_current_source_proof=current_source_proof,
        complete_saved_source_preflight=file_identity(source_preflight_path),
        native_executed=False, actual_Torch_executed=False,
        historical_process_identity_revalidated_on_current_runner=False,
        original_numerical_expectations_changed=False, old_pass_transferred=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated original source and input preparation")
    if args.verify_only:
        result = prepared(args.output)
        print(json.dumps({key: result[key] for key in ("status", "source_count", "actual_reference_files")}, sort_keys=True))
        return
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.canonical2483.backward422.original-input-preparation.v1",
        status="RUNNING", native_executed=False, actual_Torch_executed=False,
        original_source_edits=0, old_native_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    try:
        source_path = HERE / "sources.py"
        guard = source_module(source_path, source_path.read_bytes(), "backward422_complete_preparation_source_guard")
        source_proof = guard.check()
        dump(output / "source-preflight.json", source_proof)
        originals, references, locks = inventories()
        report["locks"] = locks
        report["historical_origin"] = historical_origin()
        module, derived, inverse = downloader()
        producer = output / "producer"
        producer.mkdir()
        (producer / "complete-download-module.py").write_bytes(derived)
        dump(producer / "complete-download-module-inverse.json", inverse)
        module.download(output)
        archive, members = complete_zip(output, references, restore=True)
        dump(output / "zip-members.json", members)
        for relative, pin in originals.items():
            source = ROOT / relative
            need(file_identity(source) == pin, "all seventy-nine immutable original numerical and fixture inputs")
            target = output / "original-repository" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
            need(file_identity(target) == pin == file_identity(source), "whole original source copy unchanged")
        need(guard.check() == source_proof, "complete source admission unchanged after historical recovery")
        report.update(status="PASS_COMPLETE_ORIGINAL_BACKWARD422_INPUT_PREPARATION",
            original_sources=originals, historical_actual_reference_files=references,
            source_count=79, actual_reference_files=23, complete_archive=archive,
            download_source_inverse=inverse, source_proof=source_proof,
            every_complete_original_input_retained=True)
    except BaseException as error:
        report.update(status="FAIL_ORIGINAL_BACKWARD422_INPUT_PREPARATION",
            error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    complete = prepared(output)
    dump(output / "complete-input-readback.json", complete)
    print(json.dumps({key: complete[key] for key in ("status", "source_count", "actual_reference_files")}, sort_keys=True))


if __name__ == "__main__":
    main()
