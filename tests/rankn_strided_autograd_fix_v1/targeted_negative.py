#!/usr/bin/env python3
"""Reject isolated changed targeted observations and counters in independent copies."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
_spec=importlib.util.spec_from_file_location("strided2398_targeted_complete_reader",HERE/"targeted_replay.py")
replay=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(replay)
target,native,need=replay.target,replay.native,replay.need


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    target.arguments(parser)
    parser.add_argument("--native",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated no-site no-bytecode evidence controls")
    root=args.native.resolve(strict=True)
    original=replay.inventory(root)
    source_paths=(Path(__file__),HERE/"targeted_replay.py",HERE/"targeted.py",HERE/"version.py",replay.ORIGINAL)
    source_pins={str(path):target.identity(path) for path in source_paths}
    report=json.loads((root/"report.json").read_bytes())
    need(report["status"]=="PASS_NATIVE_ACTUAL_STRIDED2398_TARGETED"
         and report["population"]==args.population,"whole successful targeted native run")
    binary,build_path=args.runtime.resolve(strict=True),args.build_report.resolve(strict=True)
    build=native.bind(binary,build_path,args.source_sha256,args.native_sha256)
    need(build==report["build"]==report["post_execution_build"],"all original sources and cold products")
    cases,reader,recipes,digest=target.population(args.population)
    reference=reader.read(args.reference,recipes)[1]
    need(reference==report["reference"] and digest==report["population_sha256"],"entire actual targeted reference")
    args.output.mkdir(parents=True,exist_ok=False)
    controls=[]
    for label in ("changed-case-observation","changed-report-count"):
        directory=args.output/label
        directory.mkdir()
        copied=directory/"private-native-copy"
        copied.mkdir()
        for relative,pin in original.items():
            raw=(root/relative).read_bytes()
            need(dict(bytes=len(raw),sha256=native.s.sha(raw))==pin,"whole original byte source for independent copy")
            destination=copied/relative
            destination.parent.mkdir(parents=True,exist_ok=True)
            with destination.open("xb") as stream:
                stream.write(raw)
            need(target.identity(destination)==pin,"complete independent file verified before deliberate change")
        changed=json.loads((copied/"report.json").read_bytes())
        if label=="changed-case-observation":
            path=copied/"cases.jsonl.gz"
            with gzip.open(path,"rb") as stream:
                first=json.loads(stream.readline())
                rest=stream.read()
            gradient=first["outcome"]["backward"][0]["after"]["leaf_gradient"]
            old=gradient["physical_hex"]
            need(len(old)>=2,"original gradient contains literal raw bytes")
            gradient["physical_hex"]=("01" if old[:2]!="01" else "00")+old[2:]
            path.write_bytes(gzip.compress(cases.canonical(first)+b"\n"+rest,compresslevel=3,mtime=0))
            changed["complete_cases"]=target.identity(path)
            expected_changes={"cases.jsonl.gz","report.json"}
            reason="every complete original numerical and Owner observation replays exactly"
        else:
            need(changed["counts"]["backward_success"]==len(recipes)*4,"original fixed backward counter")
            changed["counts"]["backward_success"]-=1
            expected_changes={"report.json"}
            reason="all fixed report counters before raw replay"
        (copied/"report.json").write_text(json.dumps(changed,sort_keys=True,indent=2)+"\n")
        modified=replay.inventory(copied)
        need(set(modified)==set(original),"same entire independent evidence census")
        changed_names={name for name in original if original[name]!=modified[name]}
        need(changed_names==expected_changes,"only the predefined observation or counter files changed")
        argv=[sys.executable,"-I","-S","-B",str(HERE/"targeted_replay.py"),"--population",args.population,
              "--native",str(copied),"--runtime",str(binary),"--build-report",str(build_path),
              "--reference",str(args.reference.resolve(strict=True)),"--source-sha256",args.source_sha256,
              "--native-sha256",args.native_sha256,"--output",str(directory/"rejected-reader-output")]
        process=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                               timeout=1800,check=False)
        (directory/"stdout.bin").write_bytes(process.stdout)
        (directory/"stderr.bin").write_bytes(process.stderr)
        need(process.returncode==1 and reason in process.stderr.decode()
             and not (directory/"rejected-reader-output/report.json").exists(),
             ("actual unmodified reader rejects at the exact original predicate",label,process.stderr.decode()))
        need(replay.inventory(copied)==modified and replay.inventory(root)==original,
             "every original and controlled byte unchanged by pure reader")
        controls.append(dict(control=label,status="PASS_CHANGED_TARGETED_EVIDENCE_REJECTED",
            changed_files=sorted(changed_names),unchanged_files=len(original)-len(changed_names),
            private_inventory=modified,argv=argv,exit_code=process.returncode,
            stdout_EOF=True,stderr_EOF=True,expected_reason=reason,
            stdout=target.identity(directory/"stdout.bin"),stderr=target.identity(directory/"stderr.bin")))
    need(native.bind(binary,build_path,args.source_sha256,args.native_sha256)==build,
         "complete source inverse and paired products remain identical")
    need(reader.read(args.reference,recipes)[1]==reference and replay.inventory(root)==original,
         "entire original actual oracle and native evidence unchanged")
    need(all(target.identity(path)==pin for path,pin in source_pins.items()),"every reader producer unchanged")
    result=dict(schema="heptatorch.strided2398.targeted-negative.v1",
        status="PASS_STRIDED2398_TARGETED_CHANGED_CASE_AND_COUNT_REJECTED",population=args.population,
        population_sha256=digest,controls=controls,build=build,reference=reference,
        original_inventory=original,original_native_report=target.identity(root/"report.json"),
        original_evidence_unchanged=True,comparator_source_changed=False,reader_sources=source_pins,
        native_executed=False,torch_executed=False,full_pytorch_rewrite_complete=False)
    (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],population=args.population,controls=len(controls),
                         original_files=len(original))),flush=True)


if __name__=="__main__":
    main()
