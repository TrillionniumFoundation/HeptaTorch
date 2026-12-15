#!/usr/bin/env python3
"""Download every published original public-F64 logical192 blob and decode its complete verified archive."""
import argparse
import concurrent.futures
import hashlib
import json
import lzma
from pathlib import Path
import re
import shutil
import sys
import urllib.error
import urllib.request

PREFIX = "reports/common2019_public_f64_logical192_v1/desktop-complete-raw-20261215"
PUBLICATION = Path("/home/qian-qi/heptatorch-1b03-public192-evidence-v1/raw-publication-v1")
TASK = Path("/home/qian-qi/heptatorch-1b03-public192-evidence-v1")
OUTPUT = TASK / "remote-readback-v1"
CHUNK = 512 * 1024

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def file_identity(path):
    before=path.stat();digest=hashlib.sha256();size=0
    with path.open("rb")as stream:
        for block in iter(lambda:stream.read(1024*1024),b""):digest.update(block);size+=len(block)
    after=path.stat()
    fields=lambda st:(st.st_dev,st.st_ino,st.st_mode,st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink)
    need(fields(before)==fields(after)and size==before.st_size,"every complete streamed assembled byte is stable")
    return dict(bytes=size,sha256=digest.hexdigest())

def blob_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def read(path):
    path = Path(path)
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = lambda st: (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
    need(fields(before) == fields(after) and len(raw) == before.st_size, "complete stable local input")
    return raw

def save(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "isolated assertion-enabled transport")
    need(re.fullmatch("[0-9a-f]{40}", args.commit), "fixed published commit")
    OUTPUT.mkdir(exist_ok=False)
    (OUTPUT / "files").mkdir()
    (OUTPUT / "requests").mkdir()
    publication_raw = read(PUBLICATION / "report.json")
    publication = json.loads(publication_raw)
    need(publication["status"] == "PASS_COMPLETE_ORIGINAL_PUBLIC192_RAW_OBJECTS_PUBLISHED"
         and publication["commit"] == publication["remote_readback"] == args.commit
         and publication["prefix"] == PREFIX and publication["all_archive_parts_published"] is True,
         "actual complete published source commit")
    staged = publication["staged"]
    expected = {}
    local_inputs = {}
    for item in staged:
        path = item["path"]
        need(path.startswith(PREFIX + "/") and ".." not in Path(path).parts and path not in expected,
             "all unique intended project evidence paths")
        raw = read(item["source"])
        need(identity(raw) == {k:item[k] for k in ("bytes","sha256")} and blob_sha(raw) == item["git_blob_sha1"],
             "complete original staged bytes")
        expected[path] = item
        local_inputs[item["source"]] = identity(raw)
    need(len(expected) == len(staged) and len(expected) > 10, "whole publication denominator")
    need(shutil.disk_usage(OUTPUT).free > sum(x["bytes"] for x in staged) * 3 + 256 * 1024 * 1024,
         "entire remote corpus and verification budget")
    save(OUTPUT / "input-publication.json", publication)
    report = dict(schema="heptatorch.original-public192.complete-remote-blob-readback.v1",
                  status="FAIL_REMOTE_READBACK_INCOMPLETE", commit=args.commit,
                  native_executed=False, qualification="transport-only",
                  full_pytorch_rewrite_complete=False, files=[])
    def fetch(index_item):
        index, item = index_item
        folder = OUTPUT / "requests" / ("%04d" % index)
        folder.mkdir()
        destination = OUTPUT / "files" / item["path"][len(PREFIX)+1:]
        destination.parent.mkdir(parents=True, exist_ok=True)
        chunks = []
        offset = 0
        whole = bytearray()
        empty_requested = False
        try:
            while offset < item["bytes"] or (item["bytes"] == 0 and not empty_requested):
                end = min(item["bytes"], offset + CHUNK) - 1
                completed = False
                for attempt in range(4):
                    stem = folder / ("%012d-attempt-%d" % (offset, attempt))
                    url = "https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/" + args.commit + "/" + item["path"]
                    request = dict(url=url, range=None if item["bytes"] == 0 else "bytes=%d-%d" % (offset, end),
                                   expected_total=item["bytes"], method="GET")
                    save(stem.with_suffix(".request.json"), request)
                    receipt = dict(request=request, success=False)
                    payload = b""
                    try:
                        headers = {"Accept-Encoding": "identity", "User-Agent": "HeptaTorch-complete-evidence-readback/1"}
                        if request["range"] is not None:
                            headers["Range"] = request["range"]
                        req = urllib.request.Request(url, headers=headers, method="GET")
                        with urllib.request.urlopen(req, timeout=60) as response:
                            status = response.status
                            receipt.update(status_code=status, headers=dict(response.headers.items()))
                            expected_length = end - offset + 1
                            need(item["bytes"] != 0 or status == 200, "a real complete HTTP200 response for an empty blob")
                            if status == 200:
                                need(offset == 0, "a full response may only replace the first range")
                                expected_length = item["bytes"]
                            else:
                                need(status == 206, "actual partial response required")
                                need(response.headers.get("Content-Range") ==
                                     "bytes %d-%d/%d" % (offset, end, item["bytes"]), "exact actual remote byte interval")
                            payload = response.read(expected_length + 1)
                            need(len(payload) == expected_length, "complete remote interval and EOF")
                            need(response.read(1) == b"", "no unrecorded remote response bytes")
                        receipt.update(success=True, body=identity(payload))
                    except BaseException as error:
                        if isinstance(getattr(error, "partial", None), bytes):
                            payload = error.partial
                        elif isinstance(error, urllib.error.HTTPError):
                            payload = error.read()
                        receipt.update(error_type=type(error).__name__, error=str(error), body=identity(payload))
                    stem.with_suffix(".body").write_bytes(payload)
                    save(stem.with_suffix(".receipt.json"), receipt)
                    chunks.append(dict(offset=offset, attempt=attempt, receipt=str(stem.with_suffix(".receipt.json")),
                                       success=receipt["success"], **identity(payload)))
                    if receipt["success"]:
                        whole.extend(payload)
                        offset += len(payload)
                        empty_requested = True
                        completed = True
                        break
                need(completed, "the exact remote interval remains incomplete")
            need(chunks and any(chunk["success"] for chunk in chunks), "every file has an actual successful HTTP request")
            raw = bytes(whole)
            need(identity(raw) == {k:item[k] for k in ("bytes","sha256")} and blob_sha(raw) == item["git_blob_sha1"],
                 "every complete downloaded SHA256 and Git blob")
            with destination.open("xb") as stream:
                stream.write(raw)
            need(read(destination) == raw, "every whole downloaded file reread")
            result = dict(path=item["path"], downloaded=str(destination), **identity(raw),
                          git_blob_sha1=blob_sha(raw), chunks=chunks, status="PASS_WHOLE_REMOTE_BLOB")
            save(folder / "report.json", result)
            return result
        except BaseException as error:
            save(folder / "report.json", dict(path=item["path"], status="FAIL_REMOTE_BLOB",
                 error_type=type(error).__name__, error=str(error), chunks=chunks))
            raise
    code = 1
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            report["files"] = list(pool.map(fetch, enumerate(staged)))
        need({x["path"] for x in report["files"]} == set(expected), "all and only every intended remote blob")
        parts = json.loads(read(OUTPUT / "files/archive-parts.json"))
        need(parts["schema"]=="heptatorch.original-public192.complete-archive-parts.v1" and parts["tensor_cases"]==192 and parts["native_sessions"]==196 and parts["packet_controls"]==18 and parts["allocation_controls"]==2 and parts["native_boundary_controls"]==2 and parts["original192_numerical_predicates_unchanged"] and parts["all196_original_physical_sessions_included"] and parts["extra_f64_noAD1124_counted_as_this_original_group"] is False,"complete original192/196 source scope")
        need(len({p["path"]for p in parts["parts"]})==len(parts["parts"])and {p["path"]for p in parts["parts"]}=={p for p in expected if p.startswith(PREFIX+"/archive/")},"all and only every unique published archive fragment")
        assembled = OUTPUT / "complete-original-public192-source-build-reference-and-raw-v1.tar.xz"
        cursor = 0
        with assembled.open("xb") as target:
            for part in parts["parts"]:
                need(part["offset"] == cursor and part["path"] in expected, "contiguous fixed archive population")
                piece = read(OUTPUT / "files" / part["path"][len(PREFIX)+1:])
                need(identity(piece) == {k:part[k] for k in ("bytes","sha256")}
                     and blob_sha(piece) == part["git_blob_sha1"], "complete actual downloaded fragment")
                target.write(piece)
                cursor += len(piece)
        need(file_identity(assembled) == parts["archive"] == publication["archive"],
             "every reconstructed remote compressed archive byte")
        archive_report = json.loads(read(OUTPUT / "files/archive-report.json"))
        decoded = hashlib.sha256()
        decoded_bytes = 0
        with lzma.open(assembled, "rb") as stream:
            for block in iter(lambda:stream.read(1024 * 1024), b""):
                decoded.update(block)
                decoded_bytes += len(block)
        decoded_identity = dict(bytes=decoded_bytes, sha256=decoded.hexdigest())
        need(decoded_identity == archive_report["uncompressed_archive"], "full remote archive decode and tar identity")
        need(read(PUBLICATION / "report.json") == publication_raw, "publication receipt unchanged")
        for path, pin in local_inputs.items():
            need(identity(read(path)) == pin, "every original publication input unchanged")
        report.update(status="PASS_EVERY_REMOTE_ORIGINAL_PUBLIC192_BLOB_AND_COMPLETE_ARCHIVE",
                      file_count=len(staged), archive=parts["archive"], decoded_archive=decoded_identity,
                      whole_remote_bytes=sum(x["bytes"] for x in staged),
                      every_staged_blob_downloaded=True, every_staged_file_requested=True,
                      zero_byte_files_verified_by_actual_HTTP=True,
                      zero_byte_file_count=sum(item["bytes"] == 0 for item in staged),
                      complete_downloaded_archive_decoded=True,
                      original192_numeric_qualification_transferred=False)
        code = 0
    except BaseException as error:
        import traceback
        report.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
    finally:
        save(OUTPUT / "report.json", report)
    print(json.dumps({k:v for k,v in report.items() if k != "files"}, sort_keys=True))
    return code

if __name__ == "__main__":
    raise SystemExit(main())
