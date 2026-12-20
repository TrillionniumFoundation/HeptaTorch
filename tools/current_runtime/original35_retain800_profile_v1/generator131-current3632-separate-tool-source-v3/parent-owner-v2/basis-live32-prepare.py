#!/usr/bin/env python3
"""Restore one original live32 dependency and three exact actual cold identities."""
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
        raise ValueError("Live32 complete original preparation: " + message)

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
    import types
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--basis",type=Path,required=True)
    ap.add_argument("--build",type=Path,required=True)
    ap.add_argument("--original-package",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:3]==(3,12,16),"all original assertions and exact isolated Python3.12.16")
    basis=args.basis.resolve(strict=True)
    build=args.build.resolve(strict=True)
    source=args.original_package.resolve(strict=True)
    package=Path(__file__).resolve().parent
    output=args.output.absolute()
    need(output.resolve()==output and not output.exists(),"fresh independent physical root")
    output.mkdir(parents=True)
    destination=output/"candidate"
    destination.mkdir()
    records=[]
    installed=[]
    result=dict(schema="heptatorch.original-live32.complete-oracle-assembly.v1",
                status="RUNNING",basis=str(basis),candidate=str(destination),build=str(build),
                original_source_package=str(source),native_or_Torch_executed=False,
                original_candidate_modified=False,full_pytorch_rewrite_complete=False)
    try:
        checker=types.ModuleType("live32_whole_source_verification")
        checker.__file__=str(package/"verify_source.py")
        exec(compile((package/"verify_source.py").read_bytes(),checker.__file__,"exec",
                     dont_inherit=True,optimize=0),checker.__dict__)
        source_proof=checker.verify(basis,build,source)
        dump(output/"source-check.json",source_proof)
        result["source_check"]=digest(output/"source-check.json")
        need(not(basis/".git").exists(),"prepared physical candidate without unrelated Git object storage")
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
        need(len(records)==18842 and sum(r["bytes"]for r in records)==1750264671,
             "all original18842 physical candidate files and1750264671 bytes")
        relative="tests/pytorch_tensor_rng_backward_oracle.py"
        target=destination/relative
        need(not target.exists(),"restore only the one originally missing dependency")
        raw=(package/"recovered/pytorch_tensor_rng_backward_oracle.py").read_bytes()
        need(raw==(source/"frozen/oracle32.py").read_bytes()and len(raw)==22577 and
             hashlib.sha256(raw).hexdigest()=="554671168c7a4a408dc1e1df89a19db15c3efcefcf4ae1a300af1b6dcae40160",
             "whole exact original32 observer and fixed mathematical comparisons")
        with target.open("xb")as stream:stream.write(raw)
        target.chmod(0o644)
        installed.append(dict(path=relative,operation="restore-exact-missing-original",
                              **digest(target),mode=identity(target)[3]))
        relative="tests/current_runtime_live32.py"
        target=destination/relative
        old=(package/"basis/current_runtime_live32.py").read_bytes()
        new=(package/"derived/current_runtime_live32.py").read_bytes()
        need(target.read_bytes()==old,"the entire original wrapper was independently copied first")
        mode=identity(target)[3]
        with target.open("wb")as stream:stream.write(new)
        target.chmod(mode)
        need(target.read_bytes()==new and identity(target)[3]==mode,"exact complete frozen three-identity successor")
        installed.append(dict(path=relative,operation="three-exact-cold-identities",
                              **digest(target),mode=mode,original=dict(bytes=len(old),sha256=hashlib.sha256(old).hexdigest())))
        seen=[]
        by_relative={r["path"]:r for r in records}
        additions={r["path"]:r for r in installed}
        for parent,dirs,names in os.walk(destination,followlinks=False):
            dirs.sort();names.sort()
            for name in names:
                path=Path(parent)/name
                relative=path.relative_to(destination).as_posix()
                expected=additions.get(relative,by_relative.get(relative))
                need(expected is not None and digest(path)=={key:expected[key]for key in("bytes","sha256")}
                     and identity(path)[3]==expected["mode"],"all final copied or explicitly installed bytes and modes")
                seen.append(relative)
        need(len(seen)==len(set(seen))==18843 and set(seen)==set(by_relative)|set(additions),
             "complete final18843 candidate population; no omitted original inputs")
        for row in records:
            original=Path(row["original_path"])
            need(identity(original)==tuple(row["original_identity"])and
                 digest(original)=={key:row[key]for key in("bytes","sha256")},
                 "every original physical input remains unchanged")
        result.update(status="PASS_COMPLETE_PHYSICAL_ASSEMBLY_ONLY",
            original_files=len(records),original_bytes=sum(r["bytes"]for r in records),
            installed_new_files=1,explicitly_replaced_original_files=1,final_files=len(seen),
            final_bytes=sum(r["bytes"]for r in records)+22577,whole_original_inverse=True,
            original32_oracle_changed=False,original32_comparisons_changed=False,
            original_reader_owner_and_process_bodies_changed=False,
            full_original_candidate_unchanged=True)
    except BaseException:
        result.update(status="FAIL",error=traceback.format_exc())
    finally:
        dump(output/"copy-index.json",dict(records=records,installed=installed))
        result["copy_index"]=digest(output/"copy-index.json")
        dump(output/"report.json",result)
        print(json.dumps({key:result.get(key)for key in("status","original_files","original_bytes",
             "final_files","final_bytes","error")}),flush=True)
    return 0 if result["status"]=="PASS_COMPLETE_PHYSICAL_ASSEMBLY_ONLY"else 1

if __name__=="__main__":
    raise SystemExit(main())
