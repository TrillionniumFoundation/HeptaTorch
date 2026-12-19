#!/usr/bin/env python3
"""Copy the complete existing candidate into a fresh isolated reference root."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import traceback

def need(ok, message):
    if not ok:
        raise ValueError("Wide4 fresh reference preparation: " + message)

def digest(path):
    value=hashlib.sha256()
    total=0
    with path.open("rb") as stream:
        for raw in iter(lambda:stream.read(1048576),b""):
            value.update(raw)
            total+=len(raw)
    return dict(bytes=total,sha256=value.hexdigest())

def identity(path):
    value=path.lstat()
    need(stat.S_ISREG(value.st_mode) and not path.is_symlink(),"complete ordinary input "+str(path))
    return (value.st_dev,value.st_ino,value.st_size,stat.S_IMODE(value.st_mode),
            value.st_mtime_ns,value.st_ctime_ns,value.st_nlink)

def dump(path,value):
    with path.open("x") as stream:
        stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--basis",type=Path,required=True)
    ap.add_argument("--reference-package",type=Path,required=True)
    ap.add_argument("--expected-source-gate-sha256",required=True)
    ap.add_argument("--source-gate",type=Path,required=True)
    ap.add_argument("--actual-source",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "all source assertions and original -I -S -B")
    basis=args.basis.resolve(strict=True)
    source=args.reference_package.resolve(strict=True)
    gate_raw=args.source_gate.read_bytes()
    need(len(args.expected_source_gate_sha256)==64 and hashlib.sha256(gate_raw).hexdigest()==args.expected_source_gate_sha256
         and json.loads(gate_raw)["status"]=="PASS_COMPLETE_SOURCE_AND_LITERAL_MAPPING_ONLY"
         and json.loads(gate_raw)["schema"]=="heptatorch.original35.wide4-source-admission.v1"
         and json.loads(gate_raw)["cases"]==4 and json.loads(gate_raw)["original_cases"]==405
         and json.loads(gate_raw)["source_sha256"]=="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
         and json.loads(gate_raw)["native_executed"]is json.loads(gate_raw)["Torch_executed"]is False,
         "actual completed complete source gate")
    need(digest(basis/"tests/pinned_reference_custody.py")==
         dict(bytes=52536,sha256="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"),
         "entire original pinned custody")
    output=args.output.absolute()
    need(output.resolve()==output and not output.exists(),"fresh independent physical root")
    output.mkdir(parents=True)
    destination=output/"candidate"
    destination.mkdir()
    records=[]
    package_records=[]
    result=dict(schema="heptatorch.original35.wide4-complete-reference-preparation.v1",
                status="RUNNING",basis=str(basis),candidate=str(destination),
                source_package_commit="7ffb239c6de5f68c3018be82a7099c12a5bc5cc1",
                native_or_Torch_executed=False,original_candidate_modified=False,
                full_pytorch_rewrite_complete=False)
    try:
        need(not (basis/".git").exists(),"prepared physical candidate without unrelated Git object storage")
        for parent,dirs,files in os.walk(basis,followlinks=False):
            dirs.sort();files.sort()
            for name in dirs:
                p=Path(parent)/name
                need(not p.is_symlink(),"no implicit directory alias")
            for name in files:
                original=Path(parent)/name
                relative=original.relative_to(basis)
                before=identity(original)
                pin=digest(original)
                target=destination/relative
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(original,target,follow_symlinks=False)
                need(identity(original)==before and digest(target)==pin
                     and identity(target)[3]==before[3],"whole independent source copy "+str(relative))
                records.append(dict(path=relative.as_posix(),original_path=str(original),
                                    bytes=pin["bytes"],sha256=pin["sha256"],mode=before[3],
                                    original_identity=before))
        need(len(records)==18842 and sum(row["bytes"]for row in records)==1750264671,
             "entire previously verified original C3 source/reference inventory")
        lockraw=(source/"source-lock.json").read_bytes()
        need(hashlib.sha256(lockraw).hexdigest()=="bf8d2fa94f54ab3ace76b6a0c3115537ef52baa8fb0d47dcae1ccb1820b48be5",
             "complete frozen new36 source-lock")
        lock=json.loads(lockraw)
        expected={row["path"]:{key:row[key]for key in("bytes","sha256","mode")}for row in lock["files"]}
        lock_pin=digest(source/"source-lock.json")
        expected["source-lock.json"]=dict(lock_pin,mode=0o644)
        package=destination/"tests/original35_wide_unary_controls4"
        need(not package.exists(),"new explicit companion namespace")
        for name,pin in sorted(expected.items()):
            original=source/name
            need(digest(original)=={key:pin[key] for key in ("bytes","sha256")}
                 and identity(original)[3]==pin["mode"],"entire frozen Wide4 package "+name)
            target=package/name
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(original,target,follow_symlinks=False)
            need(digest(target)=={key:pin[key] for key in ("bytes","sha256")}
                 and identity(target)[3]==pin["mode"],"whole installed Wide4 source "+name)
            package_records.append(dict(path=target.relative_to(destination).as_posix(),**pin))
        need(len(package_records)==36,"complete frozen reference, reader, source checker and all inverse sources")
        need({path.relative_to(source).as_posix()for path in source.rglob("*")if path.is_file()}==set(expected),
             "all and only complete original frozen package files")
        cmd=[sys.executable,"-I","-S","-B",str(package/"check_source.py"),
             "--actual-source",str(args.actual_source.resolve(strict=True)),
             "--output",str(output/"source-check.json")]
        with (output/"source-check.stdout").open("xb") as out,(output/"source-check.stderr").open("xb") as err:
            process=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=out,stderr=err,
                                   cwd=destination,timeout=1200)
        result["source_check"]=dict(argv=cmd,exit_code=process.returncode)
        need(process.returncode==0 and (output/"source-check.stderr").read_bytes()==b"",
             "complete actual installed source gate")
        for row in records:
            original=Path(row["original_path"])
            need(identity(original)==tuple(row["original_identity"])
                 and digest(original)=={key:row[key] for key in ("bytes","sha256")},
                 "every original source remains unchanged after complete preparation")
        result.update(status="PASS_COMPLETE_PHYSICAL_PREPARATION_ONLY",
                      original_files=len(records),original_bytes=sum(r["bytes"] for r in records),
                      installed_new_source_files=len(package_records))
    except BaseException:
        result.update(status="FAIL",error=traceback.format_exc())
    finally:
        dump(output/"copy-index.json",dict(records=records,new_package=package_records))
        result["copy_index"]=digest(output/"copy-index.json")
        dump(output/"report.json",result)
        print(json.dumps({key:result.get(key) for key in ("status","original_files","original_bytes",
                          "installed_new_source_files","error")}),flush=True)
    return 0 if result["status"]=="PASS_COMPLETE_PHYSICAL_PREPARATION_ONLY" else 1

if __name__=="__main__":
    raise SystemExit(main())
