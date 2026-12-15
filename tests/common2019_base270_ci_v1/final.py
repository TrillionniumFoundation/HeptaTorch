#!/usr/bin/env python3
"""Read the complete original35 and original270 gates on one exact common2019 build."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
sys.path.insert(0,str(ROOT/"tests/common2019_original35_v1"))
from binding import Inputs,SOURCE,IMAGE,bind_build,dump,require,sha
from admission import qualify_current35,qualify_current270,complete_runner
from common2019_base270_v1.verify_migration import verify

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,required=True)
    a=p.parse_args()
    require(not sys.flags.optimize,"original assertions enabled")
    directory=a.directory.resolve()
    inputs=Inputs()
    report=dict(schema="heptatorch.common2019.original-base-ci.v1",status="RUNNING",
                source_sha256=SOURCE,native_sha256=IMAGE,
                full_original35_group_corpus_qualified=False,canonical_runtime_changed=False,
                full_pytorch_rewrite_complete=False,previous_qualification_reused=False)
    try:
        report["complete_original270_source_inverse"]=verify()
        for path in sorted(HERE.glob("*.py")):inputs.bind(path)
        first=directory/"combined-cold1/native"
        build=directory/"combined-cold2/native"
        for name,target in (("first",first),("second",build)):
            raw=inputs.bind(target/"build.json")
            admitted,_=bind_build(target,sha(raw),inputs)
            require(admitted["functions"]==2019 and admitted["units"]==37,"exact common2019 image")
            report[name+"_build_sha256"]=sha(raw)
        before=json.loads(inputs.bind(directory/"reference-before.json"))
        after=json.loads(inputs.bind(directory/"reference-after.json"))
        require(before==after and before["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
                and before["wheel_members"]==12567,"entire independent reference unchanged")
        report["reference"]=before
        selected=report["second_build_sha256"]
        old35=directory/"original35"
        value35=json.loads(inputs.bind(old35/"report.json"))
        report["original35"]=qualify_current35(value35,selected,old35,inputs)
        target270=directory/"original270"
        supervised=json.loads(inputs.bind(target270/"report.json"))
        require(supervised["status"]=="PASS_SUPERVISED_ORIGINAL270_AND_COMPLETE_REFERENCE_CUSTODY"
                and supervised["failures"]==[] and supervised["changed_inputs"]==[]
                and supervised["actual_build_sha256"]==selected
                and supervised["source_sha256"]==SOURCE and supervised["native_sha256"]==IMAGE,
                "actual supervised original270 gate on selected build")
        require(supervised["reference_before"]==supervised["reference_after"]==before,
                "same complete private installation through both original gates")
        require(set(supervised["executions"])=={"reference-before","native","strict","reference-after"},
                "all four original270 supervised phases")
        for name,receipt in supervised["executions"].items():
            complete_runner(receipt)
            for channel in ("stdout","stderr"):
                raw=inputs.bind(target270/(name+"-execution")/("runner."+channel),
                                receipt[channel+"_sha256"])
                require(len(raw)==receipt[channel+"_bytes"],"complete actual phase stream")
        native270=target270/"native"
        value270=json.loads(inputs.bind(native270/"report.json"))
        report["original270"]=qualify_current270(value270,selected,native270,inputs)
        strict=json.loads(inputs.bind(target270/"strict/report.json"))
        require(strict["status"]=="PASS_COMPLETE_ORIGINAL270_REPORT_AND_TRANSPORT_READER"
                and strict["counts"]==report["original270"] and strict["changed_inputs"]==[],
                "same complete original270 reader result")
        report["actual_build_rebound_before_and_after_both_gates"]=True
        for target in (first,build):
            bind_build(target,sha(inputs.bind(target/"build.json")),inputs)
        report["status"]="PASS_CURRENT2019_ORIGINAL35_AND_ORIGINAL270"
    except BaseException as error:
        report.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error),
                                               traceback=traceback.format_exc()))
    finally:
        changed=inputs.recheck()
        report.update(changed_inputs=changed,inputs=inputs.records)
        if changed:report["status"]="FAIL"
        dump(directory/"complete-original-base-report.json",report)
    print(json.dumps({key:value for key,value in report.items() if key!="inputs"},sort_keys=True))
    return 0 if report["status"]=="PASS_CURRENT2019_ORIGINAL35_AND_ORIGINAL270" else 1

if __name__=="__main__":
    raise SystemExit(main())
