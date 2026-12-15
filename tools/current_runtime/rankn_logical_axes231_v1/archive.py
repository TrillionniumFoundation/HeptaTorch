#!/usr/bin/env python3
"""Retain complete CI evidence in a tar.gz that preserves executable modes."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import tarfile

SELECTED = ("application","options2317","logical2322","axes2332","toolchain",
            "linker32","linker-image16","evidence")
SOURCE_PACKAGES = ("tools/current_runtime/rankn_logical_reduce230_v1",
                   "tests/rankn_logical_reduce230_v1",
                   "tools/current_runtime/rankn_logical_axes231_v1",
                   "tests/rankn_logical_axes231_v1")


def need(ok,message):
    if not ok:
        raise ValueError(message)


def identity(path):
    digest = hashlib.sha256()
    length = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1<<20),b""):
            digest.update(chunk)
            length += len(chunk)
    return dict(bytes=length,sha256=digest.hexdigest())


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    root,repository,output = args.root.absolute(),args.repository.absolute(),args.output.absolute()
    need(not output.exists() and not output.with_suffix(output.suffix+".json").exists(),"fresh archive paths")
    output.parent.mkdir(parents=True,exist_ok=True)
    sources = [(root/name,name) for name in SELECTED if (root/name).exists()]
    sources += [(repository/name,"source/"+name) for name in SOURCE_PACKAGES if (repository/name).is_dir()]
    workflow = repository/".github/workflows/hia-rankn-logical-axes231.yml"
    if workflow.is_file():
        sources.append((workflow,"source/.github/workflows/hia-rankn-logical-axes231.yml"))
    need(sources,"at least the checked-out candidate sources must be available")
    binary_names = ("axes2332/native/heptatorch","logical2322/native/heptatorch","application/native/heptatorch",
                    "toolchain/hepta-stack-budget/native/stack-module-compiler",
                    "linker-image16/generator-session-linker-image16")
    binary_paths = {name:root/name for name in binary_names
                    if (root/name).is_file() and not (root/name).is_symlink()}
    expected = {}
    def retain(info):
        # gettarinfo carries file-type bits; tar headers preserve permission bits.
        info.mode = stat.S_IMODE(info.mode)
        need(info.name not in expected and not info.name.startswith("/")
             and ".." not in Path(info.name).parts,"unique contained archive entry")
        if info.name in binary_paths and info.islnk():
            # Give each critical binary its own payload for sequential verification.
            info.type,info.linkname,info.size = tarfile.REGTYPE,"",binary_paths[info.name].stat().st_size
        expected[info.name] = dict(mode=info.mode,bytes=info.size,type=info.type.decode("ascii"),
                                   linkname=info.linkname)
        return info
    with tarfile.open(output,"w:gz",compresslevel=6,dereference=False) as archive:
        for source,name in sources:
            # Fixed paths exclude the private Torch environment and wheel cache.
            archive.add(source,arcname=name,recursive=True,filter=retain)
    # One sequential readback checks all headers and compares every byte of
    # each critical native member with its original file, without extraction.
    actual,binaries = {},{}
    with tarfile.open(output,"r|gz") as archive:
        for info in archive:
            need(info.name not in actual,"unique sequential archive member")
            actual[info.name] = dict(mode=info.mode,bytes=info.size,type=info.type.decode("ascii"),
                                     linkname=info.linkname)
            if info.name not in binary_paths:
                continue
            path = binary_paths[info.name]
            before = path.stat()
            need(info.isfile() and info.mode==stat.S_IMODE(before.st_mode)
                 and info.size==before.st_size,"native archive kind/mode/length match original")
            original_hash,archived_hash = hashlib.sha256(),hashlib.sha256()
            original_length=archived_length=0
            member = archive.extractfile(info)
            need(member is not None,"native member has a readable full payload")
            with path.open("rb") as original,member:
                while True:
                    source_chunk,archive_chunk = original.read(1<<20),member.read(1<<20)
                    need(source_chunk==archive_chunk,"every archived native byte matches: "+info.name)
                    if not source_chunk:
                        break
                    original_hash.update(source_chunk)
                    archived_hash.update(archive_chunk)
                    original_length += len(source_chunk)
                    archived_length += len(archive_chunk)
            after = path.stat()
            metadata = lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
            need(metadata(before)==metadata(after),"original native binary stable during readback")
            original_pin = dict(bytes=original_length,sha256=original_hash.hexdigest())
            archived_pin = dict(bytes=archived_length,sha256=archived_hash.hexdigest())
            need(original_pin==archived_pin and archived_length==info.size,
                 "full archived native hash/extent equals original")
            binaries[info.name] = dict(original=original_pin,archived=archived_pin,mode=info.mode,
                                        every_byte_equal=True)
    need(actual==expected,"all archived member modes, sizes, kinds and links preserved")
    need(set(binaries)==set(binary_paths),"every available critical binary verified in the sequential pass")
    executable = {name:entry["mode"] for name,entry in actual.items()
                  if entry["type"] in ("0","") and entry["mode"]&0o111}
    report = dict(schema="heptatorch.rankn-logical231.archive.v1",status="PASS_MODE_PRESERVING_EVIDENCE_ARCHIVE",
        archive=identity(output),member_count=len(actual),selected_paths=[name for _,name in sources],
        executable_modes=executable,native_binaries=binaries,
        all_recorded_member_modes_preserved=True,all_native_member_payloads_match_originals=True,
        sequential_native_member_readback=True,private_reference_environment_archived=False,
        native_executed=False,full_pytorch_rewrite_complete=False,
        producer=identity(Path(__file__).resolve()))
    with output.with_suffix(output.suffix+".json").open("x") as stream:
        json.dump(report,stream,indent=2,sort_keys=True)
        stream.write("\n")
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
