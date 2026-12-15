#!/usr/bin/env python3
"""Reassemble and read every original member of the fixed actual4602 reference."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import tarfile

ARCHIVE_SHA = "2701dd861ec573f3f7fb1213774c0a2b32f039a31878a4bd4423a48bdc3a1d3e"
MANIFEST_SHA = "1fe26494c1f064ab365910b9015643b7848d131ffa99c412390b9bdf734588e3"


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transfer", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    transfer, output = args.transfer.resolve(strict=True), args.output.absolute()
    need(not output.exists(), "new exclusive restoration directory")
    receipt = json.loads((transfer / "receipt.json").read_bytes())
    need(receipt["status"] == "PASS_COMPLETE_ACTUAL_REFERENCE_ARCHIVE", "completed original archive")
    manifest_raw = (transfer / "files.json").read_bytes()
    need(identity(manifest_raw) == receipt["manifest"] and identity(manifest_raw)["sha256"] == MANIFEST_SHA,
         "entire fixed sidecar manifest")
    chunks = sorted((transfer / "chunks").glob("*.part"), key=lambda p: int(p.stem))
    need(len(chunks) == 64, "all original 65536-byte transfer ranges")
    version = "2067:19661168:4140962:1797331108198319771:1797331108198319771"
    offset = 0
    for chunk in chunks:
        raw = chunk.read_bytes()
        meta = json.loads((transfer / "transport/chunks" / (chunk.name + ".json")).read_bytes())
        next_offset = min(4140962, offset + 65536)
        need(int(chunk.stem) == meta["offset"] == offset and meta["version"] == version
             and meta["size"] == 4140962 and meta["next_offset"] == next_offset
             and meta["eof"] is (next_offset == 4140962)
             and meta["path"] == "/data/heptatorch-c5cb-roll-torch-archive-v1/complete.tar.gz"
             and len(raw) == next_offset - offset and identity(raw)["sha256"] == meta["chunk_sha256"],
             "every complete original chunk and immutable remote version")
        offset = next_offset
    need(offset == receipt["archive"]["bytes"] == 4140962, "complete original transport extent")
    output.parent.mkdir(parents=True, exist_ok=True)
    archive_path = output.with_name(output.name + ".tar.gz")
    if not archive_path.exists():
        chunks = sorted((transfer / "chunks").glob("*.part"), key=lambda p: int(p.stem))
        offset = 0
        with archive_path.open("xb") as destination:
            for chunk in chunks:
                need(chunk.is_file() and not chunk.is_symlink() and int(chunk.stem) == offset,
                     "ordinary ordered contiguous transfer chunk")
                raw = chunk.read_bytes()
                need(0 < len(raw) <= 65536, "valid chunk length")
                destination.write(raw)
                offset += len(raw)
        need(offset == receipt["archive"]["bytes"], "complete transferred length")
    need(archive_path.is_file() and not archive_path.is_symlink()
         and archive_path.stat().st_nlink == 1, "ordinary independent local archive carrier")
    archive_path.chmod(receipt["archive"]["mode"])
    need(stat.S_IMODE(archive_path.stat().st_mode) == receipt["archive"]["mode"],
         "original archive carrier mode preserved")
    archive_raw = archive_path.read_bytes()
    need(identity(archive_raw) == {k: receipt["archive"][k] for k in ("bytes", "sha256")}
         and identity(archive_raw)["sha256"] == ARCHIVE_SHA, "entire fixed archive")
    manifest = json.loads(manifest_raw)
    rows = manifest["files"]
    need(manifest["source_files"] == 19 and manifest["cases"] == 4602
         and manifest["source_commit"] == "84d98e03e57dc938c032dbac1d3ed57c9e85d48c",
         "all nineteen fixed collection sources and the complete original population")
    need(len(rows) == manifest["total_files"] == receipt["original_files"] == 48
         and sum(row["bytes"] for row in rows.values()) == manifest["total_bytes"] == 28257004,
         "complete original population")
    output.mkdir(parents=True, exist_ok=False)
    seen = set()
    with tarfile.open(archive_path, "r:gz") as archive:
        for member in archive:
            name = member.name
            path = PurePosixPath(name)
            need(member.isfile() and not path.is_absolute() and path.as_posix() == name
                 and all(part not in ("", ".", "..") for part in path.parts) and name not in seen,
                 "unique normalized ordinary member")
            seen.add(name)
            raw = archive.extractfile(member).read()
            if name == "FILES.json":
                need(raw == manifest_raw and member.mode == 0o644, "exact embedded manifest")
            else:
                need(name in rows, "declared original member")
                row = rows[name]
                need(identity(raw) == {k: row[k] for k in ("bytes", "sha256")}
                     and member.mode == row["mode"] and member.size == row["bytes"],
                     "complete original member identity and mode")
            destination = output / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as stream:
                stream.write(raw)
            destination.chmod(member.mode)
            need(destination.read_bytes() == raw and stat.S_IMODE(destination.stat().st_mode) == member.mode,
                 "whole restored member read back")
    need(seen == set(rows) | {"FILES.json"}, "complete exact original archive census")
    report = json.loads((output / "run/report.json").read_bytes())
    authority = json.loads((output / "authority/actual-collection-authority.json").read_bytes())
    need(report["status"] == "PASS_ACTUAL_PRIVATE_TORCH_ROLL4602" and not report["failures"]
         and report["fresh_Torch_execution"] and not report["native_executed"], "actual reference-only run")
    need(authority["job_id"] == receipt["collection_job_id"] and authority["state"] == "succeeded"
         and authority["exit_code"] == 0 and authority["output_complete"] and authority["output_durable"]
         and authority["terminal_publication_confirmed"] and not authority["timed_out"],
         "external terminal execution authority")
    def external(name):
        value = json.loads((transfer / name).read_bytes())
        need(value["isError"] is False, "successful external tool observation")
        rows = [row["text"] for row in value["content"] if row["type"] == "text"]
        need(len(rows) == 1, "one complete external structured tool response")
        return json.loads(rows[0])
    need(external("collection-status-tool.json") == authority,
         "embedded collection authority equals the actual process-status tool response")
    logs = external("collection-logs-tool.json")
    need(logs["job_id"] == authority["job_id"] and logs["stdout"]["eof"] and logs["stderr"]["eof"]
         and logs["stdout"]["offset"] == logs["stderr"]["offset"] == 0
         and logs["stdout"]["next_offset"] == logs["stdout"]["size"] == 144
         and logs["stderr"]["next_offset"] == logs["stderr"]["size"] == 0
         and bytes.fromhex(logs["stdout"]["bytes_hex"]) == logs["stdout"]["text"].encode()
         and logs["stderr"]["bytes_hex"] == logs["stderr"]["text"] == "",
         "all actual original collection stdout/stderr bytes and EOF")
    archived = external("archive-status-tool.json")
    need(archived["job_id"] == "1a279482967-10ced-1d1df" and archived["state"] == "succeeded"
         and archived["exit_code"] == 0 and archived["output_complete"] and archived["output_durable"]
         and archived["terminal_publication_confirmed"] and not archived["timed_out"],
         "archive process reached actual terminal success")
    archive_logs = external("archive-logs-tool.json")
    need(archive_logs["job_id"] == archived["job_id"] and archive_logs["stdout"]["eof"]
         and archive_logs["stderr"]["eof"] and archive_logs["stderr"]["size"] == 0
         and json.loads(archive_logs["stdout"]["text"]) == receipt,
         "original archive receipt equals its actual complete stdout")
    result = dict(schema="heptatorch.roll.actual-reference-restoration.v1",
        status="PASS_COMPLETE_ACTUAL4602_REFERENCE_RESTORED", archive=identity(archive_raw),
        manifest=identity(manifest_raw), original_files=48, original_bytes=28257004,
        tar_members=len(seen), collection_job_id=authority["job_id"], actual_Torch_cases=4602,
        original_chunk_count=64, immutable_original_transport_version=version,
        archive_carrier_mode_preserved=True, original_archive_mode=receipt["archive"]["mode"],
        external_job_authority_checked=True, native_executed=False, private_reference_binaries_transferred=False,
        full_pytorch_rewrite_complete=False)
    result_raw = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    result_path = transfer / "restoration.json"
    if result_path.exists():
        need(result_path.read_bytes() == result_raw, "previous identical restoration receipt unchanged")
    else:
        with result_path.open("xb") as stream:
            stream.write(result_raw)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
