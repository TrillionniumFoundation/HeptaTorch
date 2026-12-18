#!/usr/bin/env python3
"""Prepare or restore one fixed portable3478 deployment; --execute is explicit."""
import argparse
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import traceback
import zlib

PACKAGE = "tools/ci/portable_training3478_cold_v1"
MAX_CAPSULE_BYTES = 32*(1<<20)
PROFILE = "SOURCE_DERIVED_FRESH_COLD_3478"

def need(value,message):
    if not value:raise AssertionError(message)

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def parse(raw):
    def pairs(items):
        result={}
        for name,value in items:
            need(name not in result,"duplicate JSON key")
            result[name]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(AssertionError("nonfinite JSON")))

def regular(path):
    path=Path(path)
    need(path.is_absolute()and path.resolve(strict=True)==path,"canonical deployment file")
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"independent deployment file")
    signature=lambda value:(value.st_dev,value.st_ino,value.st_mode,value.st_size,value.st_nlink,value.st_mtime_ns,value.st_ctime_ns)
    raw=path.read_bytes()
    need(signature(path.lstat())==signature(before)and len(raw)==before.st_size,"whole stable deployment file")
    return raw

def relative(name):
    path=PurePosixPath(name)
    need(type(name)is str and name and not path.is_absolute()and str(path)==name and ".."not in path.parts and "\\"not in name,"normalized bounded deployment path")
    return name

def write(path,raw,mode=0o644):
    path=Path(path)
    need(type(raw)is bytes and type(mode)is int,"explicit deployment bytes and mode")
    path.parent.mkdir(parents=True,exist_ok=True)
    need(path.parent.resolve(strict=True)==path.parent and not path.exists()and not path.is_symlink(),"fresh canonical deployment output")
    with path.open("xb")as stream:stream.write(raw)
    path.chmod(mode)
    need(regular(path)==raw,"complete deployment write/readback")

def bootstrap(repository,expected):
    raw=regular(repository/PACKAGE/"inputs.json")
    need(type(expected)is str and pin(raw)["sha256"]==expected,"whole caller-pinned deployment lock")
    lock=parse(raw)
    need(lock["profile"]==PROFILE,"explicit new deployment profile")
    path=repository/PACKAGE/"run.py"
    content=regular(path)
    need(pin(content)=={name:lock["files"][PACKAGE+"/run.py"][name]for name in("bytes","sha256")},"whole pipeline code before loading")
    module=importlib.util.module_from_spec(importlib.util.spec_from_file_location("portable3478_fixed_pipeline",path))
    exec(compile(content,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    module.verify_inputs(repository,expected)
    return module

def validate(capsule,expected_capsule,expected_inputs):
    packed=regular(capsule)
    need(len(packed)<=MAX_CAPSULE_BYTES and type(expected_capsule)is str and pin(packed)["sha256"]==expected_capsule,"entire fixed deployment capsule")
    decoder=zlib.decompressobj(31)
    raw=decoder.decompress(packed,MAX_CAPSULE_BYTES+1)
    need(len(raw)<=MAX_CAPSULE_BYTES and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"whole bounded gzip, CRC and exact EOF")
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:")as archive:
        members=archive.getmembers()
        names=[member.name for member in members]
        need(len(names)==len(set(names))and names.count("deployment-manifest.json")==1,"complete unique deployment member population")
        manifest_raw=archive.extractfile("deployment-manifest.json").read()
        manifest=parse(manifest_raw)
        need(manifest["schema"]=="heptatorch.portable3478.source-deployment-capsule.v1"and manifest["profile"]==PROFILE and manifest["controller_inputs_sha256"]==expected_inputs,"exact deployment profile and caller lock")
        need(set(names)==set(manifest["files"])|{"deployment-manifest.json"},"all and only fixed deployment members")
        values={};last=0
        for member in members:
            relative(member.name)
            need(member.isfile()and not member.linkname and not member.pax_headers and member.uid==0 and member.gid==0 and member.mtime==0,"ordinary canonical deployment members")
            body=archive.extractfile(member).read()
            need(len(body)==member.size,"whole deployment member extent")
            last=max(last,member.offset_data+(member.size+511)//512*512)
            if member.name=="deployment-manifest.json":
                need(member.mode==0o644,"fixed deployment manifest mode");continue
            expected=manifest["files"][member.name]
            need(type(expected["bytes"])is int and type(expected["mode"])is int and {**pin(body),"mode":member.mode}==expected,"whole deployment member bytes, mode and SHA")
            values[member.name]=body
        tail=raw[last:]
        need(len(tail)>=1024 and len(tail)%512==0 and not any(tail),"complete canonical TAR EOF")
    lock_name=PACKAGE+"/inputs.json"
    need(pin(values[lock_name])["sha256"]==expected_inputs,"whole embedded controller lock")
    lock=parse(values[lock_name])
    need(set(values)==set(lock["files"])|{lock_name},"exact embedded fixed-input population")
    for name,expected in lock["files"].items():
        need(manifest["files"][name]==expected,"every member equals its complete fixed input lock")
    return values,manifest,{"archive":pin(packed),"full_tar":pin(raw),"manifest":pin(manifest_raw),"files":len(values),"raw_bytes":sum(map(len,values.values())),"gzip_crc_and_exact_EOF":True,"historical_physical_identity_transferred":False,"compiler_or_native_or_Torch_executed":False}

def prepare(repository,output,expected):
    pipeline=bootstrap(repository,expected)
    _,before=pipeline.verify_inputs(repository,expected)
    need(output.is_absolute()and output.parent.resolve(strict=True)==output.parent and not output.exists(),"fresh capsule output directory")
    output.mkdir()
    files={name:{key:row[key]for key in("bytes","sha256","mode")}for name,row in before.items()}
    manifest={"schema":"heptatorch.portable3478.source-deployment-capsule.v1","profile":PROFILE,"controller_inputs_sha256":expected,"files":files,"historical_physical_identifiers_included":False,"native_cold_or_numeric_qualification_included":False}
    manifest_raw=encoded(manifest)
    capsule=output/"source-deployment.tar.gz"
    with capsule.open("xb")as target:
        with gzip.GzipFile(fileobj=target,mode="wb",compresslevel=6,mtime=0)as compressed:
            with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.USTAR_FORMAT)as archive:
                def add(name,raw,mode):
                    header=tarfile.TarInfo(name);header.size=len(raw);header.mode=mode
                    header.uid=header.gid=header.mtime=0;header.type=tarfile.REGTYPE
                    archive.addfile(header,io.BytesIO(raw))
                add("deployment-manifest.json",manifest_raw,0o644)
                for name,row in sorted(before.items()):
                    raw,current=pipeline.read(repository/name,row,row["mode"])
                    pipeline.need(pipeline.same(current,row),"whole original source input identity")
                    add(name,raw,row["mode"])
    capsule.chmod(0o644)
    raw=regular(capsule)
    values,checked,report=validate(capsule,pin(raw)["sha256"],expected)
    pipeline.need(pipeline.same(manifest,checked)and pipeline.same(before,pipeline.verify_inputs(repository,expected)[1]),"all input source bytes and physical identities unchanged")
    report.update(status="PASS_COMPLETE_DEPLOYMENT_CAPSULE_SOURCE_ONLY",profile=PROFILE,controller_inputs_sha256=expected,source_inputs=before)
    write(output/"deployment-manifest.json",manifest_raw)
    write(output/"report.json",encoded(report))
    print(json.dumps({key:report[key]for key in("status","archive","files","raw_bytes")},sort_keys=True),flush=True)
    return report

def restore(capsule,output,expected_capsule,expected_inputs,execute=False):
    need(output.is_absolute()and output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink(),"fresh independent deployment root")
    values,manifest,report=validate(capsule,expected_capsule,expected_inputs)
    output.mkdir()
    repository=output/"repository"
    for name,body in sorted(values.items()):
        write(repository/name,body,manifest["files"][name]["mode"])
    pipeline=bootstrap(repository,expected_inputs)
    _,actual=pipeline.verify_inputs(repository,expected_inputs)
    report.update(status="PASS_COMPLETE_NEW_SOURCE_DEPLOYMENT_ONLY",profile=PROFILE,actual_new_source_inputs=actual,historical_physical_identifiers_transferred=False,complete_double_cold_executed=False)
    write(output/"deployment-readback.json",encoded(report))
    if not execute:
        print(json.dumps({key:report[key]for key in("status","archive","files","raw_bytes")},sort_keys=True),flush=True)
        return report
    archive_dir=output.with_name(output.name+"-archive")
    need(not archive_dir.exists(),"fresh complete-attempt archive")
    archive_dir.mkdir()
    failure=None;result=None
    try:
        result=pipeline.stage(output/"processes/pipeline",[sys.executable,"-I","-S","-B",str(repository/PACKAGE/"run.py"),"--repository",str(repository),"--expected-inputs-sha256",expected_inputs,"--output",str(output/"attempt")],19800)
    except BaseException:
        failure=traceback.format_exc()
    preservation=None
    try:
        preservation=pipeline.stage(archive_dir/"packaging-process",[sys.executable,"-I","-S","-B",str(repository/"tools/ci/package_evidence_v1.py"),"--root",str(output),"--output",str(archive_dir/"complete-originals.tar.gz")],900)
    except BaseException:
        if failure is None:failure=traceback.format_exc()
        else:failure+="\nPACKAGING FAILURE:\n"+traceback.format_exc()
    final={"schema":"heptatorch.portable3478.desktop-deployment-execution.v1","profile":PROFILE,"status":"PASS_COMPLETE_DEPLOYED_SOURCE_DERIVED_DOUBLE_COLD_ONLY"if failure is None else"FAIL_DEPLOYED_SOURCE_DERIVED_DOUBLE_COLD","pipeline_terminal":result,"preservation_terminal":preservation,"traceback":failure,"runtime_qualified":False,"historical2962_physical_binding_transferred":False}
    write(archive_dir/"deployment-terminal.json",encoded(final))
    if failure is not None:raise RuntimeError(failure)
    print(final["status"],flush=True)
    return final

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--repository",type=Path)
    group.add_argument("--capsule",type=Path)
    parser.add_argument("--expected-inputs-sha256",required=True)
    parser.add_argument("--expected-capsule-sha256")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--execute",action="store_true",help="After full source restoration, execute exactly one new double-cold attempt.")
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
    if args.repository is not None:
        need(not args.execute and args.expected_capsule_sha256 is None,"preparing the source capsule never executes a cold build")
        prepare(args.repository,args.output,args.expected_inputs_sha256)
    else:
        need(args.expected_capsule_sha256 is not None,"complete fixed capsule SHA required")
        restore(args.capsule,args.output,args.expected_capsule_sha256,args.expected_inputs_sha256,args.execute)
if __name__=="__main__":main()



