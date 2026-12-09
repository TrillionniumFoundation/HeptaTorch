#!/usr/bin/env python3
"""Independently read full1006 source ancestry and both physical native cold builds."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
COMMON="4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
ANCESTRY="7763070f7f0992e4fec0af6095b0378d51141aeacebe8d5230fd40ec3589b6fa"


def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise ValueError(message)
def identity(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)


class Inputs:
    def __init__(self):self.bytes={};self.identities={};self.records={}
    def bind(self,path,expected=None):
        path=Path(path)
        need(path.is_absolute() and path.resolve(strict=True)==path and not path.is_symlink(),"canonical physical input")
        before=path.stat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary single-link file")
        raw=path.read_bytes();after=path.stat();need(identity(before)==identity(after),"file changed during read")
        need(expected is None or sha(raw)==expected,"exact full input digest: "+str(path))
        if path in self.bytes:
            need(raw==self.bytes[path] and identity(after)==self.identities[path],"input changed after first bind")
        self.bytes[path]=raw;self.identities[path]=identity(after)
        self.records[str(path)]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode))
        return raw
    def recheck(self):
        for path,raw in list(self.bytes.items()):need(self.bind(path)==raw,"complete final original-byte recheck")
        return True


def load(path,name,inputs,expected=None):
    raw=inputs.bind(path,expected);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module


def run(args):
    need(sys.flags.isolated and not sys.flags.optimize,"isolated unoptimized physical reader")
    inputs=Inputs();inputs.bind(Path(__file__).resolve());inputs.bind(RUNTIME/"build.py",BUILDER)
    p=load(HERE/"project.py","canonical1006_readback_projection",inputs)
    locked=p.contract();inputs.bind(HERE/"source-contract.json")
    for path,raw in p.verify_inputs().items():need(inputs.bind(path,sha(raw))==raw,"all integration inputs bound")
    terminal=json.loads(inputs.bind(args.terminal.resolve(strict=True),args.expected_terminal_sha256))
    need(terminal["job_id"]==args.expected_job_id and terminal["state"]=="succeeded" and terminal["exit_code"]==0
         and terminal["output_complete"] is True and terminal["output_durable"] is True
         and terminal["timed_out"] is False and terminal["cancelled"] is False
         and terminal["log_bytes"]["stderr"]["seen"]==terminal["log_bytes"]["stderr"]["stored"]==0,
         "authoritative successful original cold-pair process")
    first,second=[path.resolve(strict=True) for path in (args.first,args.second)]
    need(first!=second and not first.is_relative_to(second) and not second.is_relative_to(first),"independent cold directories")
    common=load(RUNTIME/"unified_cpu/qualify.py","canonical1006_original_generic_reader",inputs,COMMON)
    built=[]
    for directory,digest in ((first,args.expected_first_build_sha256),(second,args.expected_second_build_sha256)):
        raw=inputs.bind(directory/"build.json",digest)
        report,physical=common.admit_build(ROOT,directory)
        need(report==json.loads(raw),"unmodified original generic build admission")
        for path,content in physical.items():need(inputs.bind(path,sha(content))==content,"all original generic physical inputs")
        for path,row in report["inputs"].items():
            content=inputs.bind(Path(path),row["sha256"]);need(len(content)==row["bytes"],"all builder input bytes")
        need(report["status"]=="PASS_NATIVE_BUILD_ONLY" and report["source_sha256"]==locked["source_sha256"]
             and report["native_sha256"]==args.expected_native_sha256
             and report["functions"]==report["complete_core_bodies_matched"]==1006
             and report["units_planned"]==len(report["units"])
             and len(report["processes"])==len(report["units"])+1
             and report["objects_reused"] is False and report["all_inputs_unchanged"] is True
             and report["result_executable_executed"] is False and report["torch_executed"] is False,
             "each complete source partition was actually independently compiled and linked")
        built.append(report)
    need(built[0]["units"]==built[1]["units"],"complete ordered unit records equal")
    names=["runtime.hepta","heptatorch"]
    for unit in built[0]["units"]:names.extend((unit["name"]+".hepta",unit["name"]+".o"))
    need(len(names)==len(set(names))==2+2*len(built[0]["units"]),"complete physical source/object/ELF census")
    comparisons=[]
    for name in names:
        a,b=first/name,second/name;left,right=inputs.bind(a),inputs.bind(b)
        need(left==right,"complete byte identity: "+name)
        sa,sb=a.stat(),b.stat();need((sa.st_dev,sa.st_ino)!=(sb.st_dev,sb.st_ino),"independent physical output identities")
        comparisons.append(dict(name=name,bytes=len(left),sha256=sha(left),complete_bytes_equal=True,
            independent_file_identity=True))
    parent=inputs.bind(args.parent_source.resolve(strict=True),p.PARENT)
    fixed=inputs.bind(args.fixed858_source.resolve(strict=True),p.FIXED858)
    actual=inputs.bind(first/"runtime.hepta",locked["source_sha256"])
    projection=p.verify_complete(fixed,actual)
    need(p.recover_parent(actual)==parent and projection["unchanged_parent_functions"]==965
         and projection["exact_original_added_count"]==32
         and projection["complete_source_inverse_chain_verified"]
         and all(x["whole_file_exact"] for x in projection["component_full_source_reconstructions"].values()),
         "full1006-to972 inverse and all three original complete component projections")
    rt=load(RUNTIME/"canonical972_admission/runtime.py","canonical1006_original_parent_ancestry",inputs,ANCESTRY)
    _,ancestry=rt.source_ancestry(parent,inputs)
    need(ancestry["whole_actual972_to_original800_source_chain_verified"] is True
         and ancestry["numerical_qualification_transferred"] is False,"complete historical parent source ancestry only")
    inputs.recheck()
    result=dict(schema="heptatorch.canonical1006-activations.two-cold-physical-readback.v1",
        status="PASS_TWO_INDEPENDENT_1006_COLD_BUILDS",source_sha256=locked["source_sha256"],
        native_sha256=args.expected_native_sha256,functions=1006,units=len(built[0]["units"]),
        native_tool_processes=sum(len(x["processes"]) for x in built),terminal=terminal,
        first_build_sha256=args.expected_first_build_sha256,second_build_sha256=args.expected_second_build_sha256,
        first_directory=str(first),second_directory=str(second),full_byte_comparisons=comparisons,
        original_generic_admission_sha256=COMMON,original_generic_admission_modified=False,
        all_unit_records_identical=True,objects_reused=False,complete_extension_projection=projection,
        complete_parent_source_ancestry=ancestry,inputs=inputs.records,all_inputs_unchanged=True,
        native_runtime_executed_by_this_reader=False,Torch_executed=False,compiler_executed_by_this_reader=False,
        numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as out:out.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:result[key] for key in ("status","source_sha256","native_sha256","functions","units",
        "native_tool_processes")},sort_keys=True),flush=True)
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("first","second","parent-source","fixed858-source","terminal","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("expected-first-build-sha256","expected-second-build-sha256","expected-native-sha256",
                 "expected-terminal-sha256","expected-job-id"):
        parser.add_argument("--"+name,required=True)
    run(parser.parse_args())


if __name__=="__main__":main()
