#!/usr/bin/env python3
"""Execute the complete original live32 and raw readback under private custody."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
sys.path.insert(0,str(ROOT/"tests/common2019_original35_v1"))
from current_runtime_process import execute
from binding import Inputs,SOURCE,IMAGE,dump,require,sha
from common2019_live32_v1.verify_migration import verify
REFERENCE=ROOT/"tests/common2019_base270_v1/reference.py"
REFERENCE_SHA="3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954"

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build-directory",type=Path,required=True)
    p.add_argument("--expected-build-sha256",required=True)
    p.add_argument("--reference-prefix",type=Path,required=True)
    p.add_argument("--reference-manifest",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args(argv)
    require(not sys.flags.optimize,"all original assertions remain enabled")
    output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)
    build=a.build_directory.resolve();prefix=a.reference_prefix.resolve()
    python=prefix/"bin/python3.12"
    inputs=Inputs();executions={};failures=[]
    report=dict(schema="heptatorch.common2019.live32.supervised.v1",status="RUNNING",
                source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=a.expected_build_sha256,
                cases=0,frames=0,native_sessions=0,executions=executions,failures=failures,
                full_original35_group_corpus_qualified=False,full_pytorch_rewrite_complete=False)
    before_ok=False
    def phase(name,command,budget):
        directory=output/(name+"-execution");directory.mkdir()
        try:
            receipt=execute(command,directory,budget,cwd=ROOT,mirror_stderr=False)
        finally:
            receipt_path=directory/"runner.json"
            if receipt_path.is_file():
                executions[name]=json.loads(inputs.bind(receipt_path))
        require(executions.get(name)==receipt,"complete persisted process receipt")
        require(receipt["started"] is True and receipt["exit_code"]==0
                and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                and receipt["stderr_bytes"]==0 and not receipt.get("timed_out")
                and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors"),
                "complete actual "+name+" process and empty stderr")
        for channel in ("stdout","stderr"):
            raw=inputs.bind(directory/("runner."+channel))
            require(len(raw)==receipt[channel+"_bytes"] and sha(raw)==receipt[channel+"_sha256"],
                    "complete actual "+name+" "+channel+" stream")
        return receipt
    def custody(name):
        phase(name,[str(python),"-I","-B",str(REFERENCE),
                    "--prefix",str(prefix),"--manifest",str(a.reference_manifest.resolve()),
                    "--output",str(output/(name+".json"))],900)
        value=json.loads(inputs.bind(output/(name+".json")))
        require(value["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
                and value["wheel_members"]==12567,"complete unchanged reference custody")
        return value
    try:
        report["source_inverse"]=verify()
        for path in sorted(HERE.iterdir()):
            if path.suffix in (".py",".json"):inputs.bind(path)
        inputs.bind(ROOT/"tests/current_runtime_process.py",
                    "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
        inputs.bind(ROOT/"tests/current_runtime_torch.py")
        inputs.bind(REFERENCE,REFERENCE_SHA)
        inputs.bind(python)
        inputs.bind(a.reference_manifest.resolve())
        inputs.bind(build/"build.json",a.expected_build_sha256)
        inputs.bind(build/"runtime.hepta",SOURCE)
        inputs.bind(build/"heptatorch",IMAGE)
        report["reference_before"]=custody("reference-before");before_ok=True
        common=["--build-directory",str(build),"--expected-build-sha256",a.expected_build_sha256]
        phase("native",[sys.executable,"-I","-S","-B",str(HERE/"run.py"),*common,
            "--torch-python",str(python),"--output",str(output/"native")],7200)
        phase("strict",[sys.executable,"-I","-S","-B",str(HERE/"qualify.py"),*common,
            "--directory",str(output/"native"),"--output",str(output/"strict")],3600)
        strict=json.loads(inputs.bind(output/"strict/report.json"))
        require(strict["status"]=="PASS_COMPLETE_ORIGINAL_LIVE32_READBACK"
                and strict["changed_inputs"]==[],"complete original live32 raw reader")
        counts=strict["counts"]
        expected=dict(cases=32,native_sessions=32,frames=2132,exact_binary32_words=17455,
            serialized_state_bytes=1137600,original_partial_backward_prefixes=4,
            original_uniform_refusals=1,oracle_provenance_checks=11,owner_snapshots=4264,
            native_exit_zero_count=32,native_EOF_count=64,actual_Torch_reference=True)
        require(all(counts[k]==v for k,v in expected.items()),"entire original live32 denominator")
        require(counts["full_private_allocation_transition_ledger_claimed"] is False,
                "retain the exact original structural Owner scope")
        report.update(counts)
        report["status"]="PASS_SUPERVISED_ORIGINAL_LIVE32_AND_COMPLETE_REFERENCE_CUSTODY"
    except BaseException as error:
        failures.append(dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        if before_ok:
            try:
                report["reference_after"]=custody("reference-after")
                require(report["reference_after"]==report["reference_before"],
                        "same complete reference inventory before and after native execution")
            except BaseException as error:
                failures.append(dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        changed=inputs.recheck()
        report.update(changed_inputs=changed,inputs=inputs.records)
        if failures or changed:report["status"]="FAIL"
        dump(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases","frames","native_sessions","failures")},sort_keys=True))
    return 0 if report["status"]=="PASS_SUPERVISED_ORIGINAL_LIVE32_AND_COMPLETE_REFERENCE_CUSTODY" else 1

if __name__=="__main__":
    raise SystemExit(main())
