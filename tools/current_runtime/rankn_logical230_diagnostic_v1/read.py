#!/usr/bin/env python3
"""Read the exact failed logical230 CI archive without executing retained code."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tarfile
import zipfile

ARTIFACT = dict(id=16896680600,run_id=49570087197,job_id=152632943172,
    head_sha="545fd842f4f39e830bb14cf9bbcc9ea363a1ebd2",bytes=151195859,
    sha256="71221e17f42fbccb387e82b9e2431466e3f0af0b617697586adb8acee5566d05")
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
SELECTED = (
    "logical2322/report.json","logical2322/compose.stdout","logical2322/compose.stderr",
    "options2317/aggregate.hepta","options2317/source-admission.json",
    "source/tools/current_runtime/rankn_logical_reduce230_v1/profile.json",
    "source/tools/current_runtime/rankn_logical_reduce230_v1/compose.py",
    "source/tools/current_runtime/rankn_logical_reduce230_v1/archive.py",
)


def need(ok,message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def dump(path,value):
    with path.open("x") as stream:
        json.dump(value,stream,indent=2,sort_keys=True)
        stream.write("\n")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    need(not args.output.exists(),"fresh diagnostic output")
    before = args.zip.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_size==ARTIFACT["bytes"],"exact original artifact extent")
    digest = hashlib.sha256()
    with args.zip.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1<<20),b""):
            digest.update(chunk)
    need(digest.hexdigest()==ARTIFACT["sha256"],"exact complete original artifact ZIP digest")
    selected,members = {},[]
    with zipfile.ZipFile(args.zip) as zipped:
        entries = zipped.infolist()
        need([entry.filename for entry in entries]==["evidence.tar.gz"] and not entries[0].is_dir(),
             "exact original archive member population")
        with zipped.open(entries[0]) as packed:
            with tarfile.open(fileobj=packed,mode="r|gz") as archive:
                seen = set()
                for info in archive:
                    path = PurePosixPath(info.name)
                    need(not path.is_absolute() and ".." not in path.parts and info.name not in seen,
                         "unique relative retained member path")
                    seen.add(info.name)
                    members.append(dict(name=info.name,bytes=info.size,mode=info.mode,
                                        type=info.type.decode("ascii"),linkname=info.linkname))
                    if info.name in SELECTED:
                        need(info.isfile() and info.size<=9<<20,"bounded regular selected data member")
                        payload = archive.extractfile(info)
                        need(payload is not None,"selected member has complete payload")
                        raw = payload.read()
                        need(len(raw)==info.size,"whole selected member extent")
                        selected[info.name]=raw
            # Complete ZIP-member consumption also checks its original CRC.
            for chunk in iter(lambda:packed.read(1<<20),b""):
                pass
    key = lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(key(before)==key(args.zip.stat()),"original artifact remained unchanged")
    need(set(selected)==set(SELECTED),"every original source and failure receipt found")
    build = json.loads(selected["logical2322/report.json"])
    need(build["status"]=="FAIL" and len(build["processes"])==1
         and build["processes"][0]["label"]=="compose" and build["processes"][0]["exit_code"]!=0,
         "original failed composer receipt, without any candidate compiler launch")
    process = build["processes"][0]
    for name in ("stdout","stderr"):
        raw = selected["logical2322/compose."+name]
        need(identity(raw)==process[name],"complete original child stream receipt "+name)
    source = selected["options2317/aggregate.hepta"]
    parent = json.loads(selected["options2317/source-admission.json"])
    need(identity(source)==dict(bytes=7205603,sha256="1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820")
         and parent["source"]==identity(source),"complete fixed options2317 source data")
    matches = list(FUNCTION.finditer(source))
    functions = {match[1].decode():match[0] for match in matches}
    profile = json.loads(selected["source/tools/current_runtime/rankn_logical_reduce230_v1/profile.json"])
    helpers = {}
    for name,pin in profile["helpers"].items():
        raw = functions.get(name,b"")
        helpers[name]=dict(expected=pin,actual=identity(raw),matches=identity(raw)==pin,
                           changed_body=raw.decode() if identity(raw)!=pin and len(raw)<=65536 else None)
    collisions = [name for name,raw in functions.items()
                  if ("command" in name or name=="entry") and
                  re.search(rb'\{\s*"value"\s*:\s*230\s*\}',raw)]
    args.output.mkdir(parents=True)
    dump(args.output/"members.json",members)
    for name in ("compose.stdout","compose.stderr"):
        (args.output/name).write_bytes(selected["logical2322/"+name])
    stderr = selected["logical2322/compose.stderr"]
    report = dict(schema="heptatorch.logical230.original-failure-diagnostic.v1",
        status="READ_COMPLETE_RETAINED_FAILURE",original_conclusion="failure",artifact=ARTIFACT,
        complete_zip_digest_verified=True,archive_members=len(members),
        member_manifest=identity((args.output/"members.json").read_bytes()),
        selected_members={name:identity(raw) for name,raw in selected.items()},
        original_compose_process=process,stderr_prefix=stderr[:32768].decode("utf-8",errors="backslashreplace"),
        stderr_truncated=len(stderr)>32768,parent_source=identity(source),parent_functions=len(functions),
        unique_parent_functions=len(matches)==len(functions),
        complete_parent_source_extent=HEADER+b"".join(functions.values())==source,
        parent_helper_comparisons=helpers,inherited_opcode230_collisions=collisions,
        compiler_or_native_executed=False,retained_source_executed=False,
        old_conclusion_modified=False,runtime_qualified=False,full_pytorch_rewrite_complete=False,
        producer=identity(Path(__file__).read_bytes()))
    dump(args.output/"report.json",report)
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
