#!/usr/bin/env python3
"""Archive the complete new original35 output tree, including every failed attempt."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import traceback
import types

HERE = Path(__file__).resolve().parent
COMMON = {"bytes":7217,"sha256":"cb8a8eab33b37107eda83df2aec06c0d250570174abb84e6accf5cfc6a3028e9"}
common_raw = (HERE / "common.py").read_bytes()
if {"bytes":len(common_raw),"sha256":hashlib.sha256(common_raw).hexdigest()} != COMMON:
    raise ValueError("complete execution archive common")
C = types.ModuleType("original35_archive_common")
C.__file__ = str(HERE / "common.py")
exec(compile(common_raw,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)


def physical(path):
    path = Path(path)
    C.need(path.is_absolute() and path.resolve(strict=True) == path
           and not path.is_symlink(), "complete canonical archive input")
    before = path.lstat()
    C.need(stat.S_ISREG(before.st_mode) and before.st_nlink >= 1,
           "complete regular output; its original physical link count is retained")
    digest, count = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while True:
            chunk = stream.read(1048576)
            if not chunk:
                break
            digest.update(chunk)
            count += len(chunk)
    after = path.lstat()
    old,new = ({key:getattr(item,key) for key in C.FIELDS} for item in (before,after))
    C.need(old == new and count == before.st_size, "entire unchanged archive member bytes")
    return {"identity":{"bytes":count,"sha256":digest.hexdigest()},
            "physical":old,"mode":stat.S_IMODE(before.st_mode)}


def inventory(root):
    result = {}
    for path in sorted(root.rglob("*")):
        C.need(not path.is_symlink() and (path.is_dir() or path.is_file()),
               "ordinary output tree without skipped links or special entries")
        if path.is_file():
            name = path.relative_to(root).as_posix()
            part = PurePosixPath(name)
            C.need(str(part) == name and not part.is_absolute()
                   and all(value not in ("",".","..") for value in part.parts),
                   "complete canonical archive member name")
            result[name] = physical(path)
    return result


def package(args, spec, inputs):
    before = inventory(args.output)
    archive = args.destination / "complete-evidence.tar.gz"
    with archive.open("xb") as target:
        with gzip.GzipFile(filename="",mode="wb",fileobj=target,mtime=0) as compressed:
            with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
                for name,row in before.items():
                    path = args.output / name
                    C.need(physical(path) == row, "full pre-TAR member identity and custody")
                    member = tarfile.TarInfo("evidence/" + name)
                    member.size = row["identity"]["bytes"]
                    member.mode = row["mode"]
                    member.uid = member.gid = member.mtime = 0
                    member.uname = member.gname = ""
                    with path.open("rb") as content:
                        tar.addfile(member,content)
                    C.need(physical(path) == row, "full post-TAR member identity and custody")
    verified = []
    with gzip.open(archive,"rb") as expanded:
        with tarfile.open(fileobj=expanded,mode="r|") as tar:
            names = iter(before)
            for member in tar:
                name = next(names,None)
                C.need(name is not None and member.name == "evidence/" + name
                       and member.isfile() and member.uid == member.gid == member.mtime == 0
                       and member.uname == member.gname == ""
                       and member.size == before[name]["identity"]["bytes"]
                       and member.mode == before[name]["mode"],
                       "complete ordered regular TAR member and original mode")
                C.need(set(member.pax_headers).issubset({"path"})
                       and ("path" not in member.pax_headers or member.pax_headers["path"] == member.name),
                       "only exact PAX pathname extension")
                source = tar.extractfile(member)
                C.need(source is not None, "full archive member body")
                digest,count = hashlib.sha256(),0
                while True:
                    chunk = source.read(1048576)
                    if not chunk:
                        break
                    digest.update(chunk)
                    count += len(chunk)
                C.need({"bytes":count,"sha256":digest.hexdigest()} == before[name]["identity"],
                       "every entire archived payload independently read back")
                verified.append(name)
            C.need(next(names,None) is None, "no output member is omitted from TAR")
        while True:
            tail = expanded.read(1048576)
            if not tail:
                break
            C.need(not any(tail), "only normal TAR end padding after the full member census")
    C.need(inventory(args.output) == before and verified == list(before),
           "complete physical tree unchanged after gzip EOF and TAR readback")
    whole = physical(archive)
    terminal = args.output / "complete-execution.json"
    terminal_raw = inputs.bind(terminal) if terminal.is_file() else None
    terminal_value = None if terminal_raw is None else C.decode(terminal_raw)
    manifest = {"schema":"heptatorch.main3908.original35.complete-archive.v1",
        "status":"PASS_COMPLETE_ARCHIVE_STORAGE_ONLY","complete_output_root":str(args.output),
        "execution_contract_sha256":args.contract_sha256,"source_profile":"main3908",
        "candidate_source":spec["candidate_source"],"candidate_image":spec["candidate_image"],
        "complete_files":before,"file_count":len(before),
        "uncompressed_payload_bytes":sum(row["identity"]["bytes"] for row in before.values()),
        "archive":whole,"gzip_EOF_and_full_TAR_payload_readback":True,
        "all_output_files_including_failures_preserved":True,
        "private_reference_environment_is_external_input":True,
        "complete_external_installed_wheel_tree_claimed_archived":False,
        "actual_numeric_terminal":terminal_value,
        "terminal_identity":None if terminal_raw is None else C.identity(terminal_raw),
        "archive_success_transfers_no_numerical_qualification":True}
    manifest_raw = (json.dumps(manifest,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode("ascii")
    C.write(args.destination / "complete-archive.json",manifest_raw)
    summary = {"schema":"heptatorch.main3908.original35.archive-summary.v1",
        "archive":whole["identity"],"manifest":C.identity(manifest_raw),
        "members":len(before),"complete_payload_bytes":manifest["uncompressed_payload_bytes"],
        "complete_actual_outputs_are_in_TAR":True,"full_TAR_download_and_member_admission_required":True,
        "inline_complete_case_reports_claimed":False,
        "actual_execution_status":None if terminal_value is None else terminal_value["status"],
        "original_failure_status_preserved":True,"source_profile":"main3908",
        "candidate_source":spec["candidate_source"],"candidate_image":spec["candidate_image"],
        "workflow_context":{key:os.environ.get(key) for key in
          ("GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB")}}
    summary_raw = (json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
    C.need(len(summary_raw) <= 16384, "bounded complete pointer; no report is truncated")
    C.write(args.destination / "archive-summary.json",summary_raw)
    print("MAIN3908_ORIGINAL35_COMPLETE_ARCHIVE " + json.dumps(summary,sort_keys=True,allow_nan=False),flush=True)
    return manifest


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","output","destination"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--contract-sha256",required=True)
    args = parser.parse_args()
    C.isolated()
    for name in ("repository","output"):
        path = getattr(args,name)
        C.need(path.is_absolute() and path.resolve(strict=True) == path and path.is_dir(),
               "canonical complete existing archive input root")
    C.need(args.destination.is_absolute() and args.destination.resolve() == args.destination
           and not args.destination.exists()
           and all(not args.destination.is_relative_to(path) and not path.is_relative_to(args.destination)
                   for path in (args.repository,args.output)), "new independent archive destination")
    args.destination.mkdir(parents=True)
    inputs = C.Inputs()
    try:
        unused,spec = C.contract(args.repository,args.contract_sha256,inputs)
        package(args,spec,inputs)
        inputs.recheck()
        return 0
    except BaseException:
        error = {"schema":"heptatorch.main3908.original35.archive-failure.v1",
                 "status":"FAIL","complete_original_error":traceback.format_exc(),
                 "preserved_output_root":str(args.output),"original_outputs_removed":False}
        C.report(args.destination / "archive-failure.json",error)
        print(error["complete_original_error"],flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
