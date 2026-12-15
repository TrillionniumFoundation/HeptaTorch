#!/usr/bin/env python3
"""Repeat the entire base CI reader and the complete original live32 reader."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
sys.path.insert(0,str(ROOT/"tests/common2019_original35_v1"))
from binding import Inputs,SOURCE,IMAGE,dump,require,sha
from admission import complete_runner
from common2019_live32_v1.run import qualify_live32
from common2019_live32_v1.verify_migration import verify
BASE_FINAL=ROOT/"tests/common2019_base270_ci_v1/final.py"
BASE_FINAL_SHA="2f45506a9956243f385f27ad0ce56a33b42705a8d8d4a9e248f9772c3a94c4eb"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,required=True)
    a=p.parse_args()
    require(not sys.flags.optimize,"all original assertions remain enabled")
    directory=a.directory.resolve()
    inputs=Inputs()
    report=dict(schema="heptatorch.common2019.original-live32-ci.v1",status="RUNNING",
        source_sha256=SOURCE,native_sha256=IMAGE,full_pytorch_rewrite_complete=False,
        full_original35_group_corpus_qualified=False,canonical_runtime_changed=False,
        previous_runtime_qualification_reused=False)
    try:
        for path in sorted(HERE.glob("*.py")):inputs.bind(path)
        report["complete_live32_wrapper_inverse"]=verify()
        raw=inputs.bind(BASE_FINAL,BASE_FINAL_SHA)
        spec=importlib.util.spec_from_file_location("unchanged_complete_original_base_ci",BASE_FINAL)
        base=importlib.util.module_from_spec(spec)
        exec(compile(raw,str(BASE_FINAL),"exec",dont_inherit=True,optimize=0),base.__dict__)
        argv=sys.argv[:]
        try:
            sys.argv=[str(BASE_FINAL),"--directory",str(directory)]
            base_exit=base.main()
        finally:
            sys.argv=argv
        require(base_exit==0,"the complete unchanged original35/original270 final reader")
        base_raw=inputs.bind(directory/"complete-original-base-report.json")
        prior=json.loads(base_raw)
        require(prior["status"]=="PASS_CURRENT2019_ORIGINAL35_AND_ORIGINAL270"
                and prior["changed_inputs"]==[],"actual full base reader with unchanged inputs")
        for path,row in prior["inputs"].items():
            data=inputs.bind(Path(path),row["sha256"])
            require(len(data)==row["bytes"] and Path(path).stat().st_mode&511==row["mode"],
                    "every actual base reader input remains unchanged")
        report["base_report"]=dict(bytes=len(base_raw),sha256=sha(base_raw),reader_sha256=BASE_FINAL_SHA)
        report["original35"]=prior["original35"];report["original270"]=prior["original270"]
        selected=prior["second_build_sha256"]
        target=directory/"original-live32"
        supervised=json.loads(inputs.bind(target/"report.json"))
        require(supervised["status"]=="PASS_SUPERVISED_ORIGINAL_LIVE32_AND_COMPLETE_REFERENCE_CUSTODY"
                and supervised["failures"]==[] and supervised["changed_inputs"]==[]
                and supervised["actual_build_sha256"]==selected
                and supervised["source_sha256"]==SOURCE and supervised["native_sha256"]==IMAGE,
                "actual whole live32 suite on this exact same current2019 image")
        require(supervised["reference_before"]==supervised["reference_after"]==prior["reference"],
                "the entire same private reference through all three complete gates")
        require(supervised["source_inverse"]==report["complete_live32_wrapper_inverse"],
                "the actual suite used the complete pinned wrapper migration")
        require(set(supervised["executions"])=={"reference-before","native","strict","reference-after"},
                "all four actual live32 supervised phases")
        for name,receipt in supervised["executions"].items():
            complete_runner(receipt)
            for stream in ("stdout","stderr"):
                data=inputs.bind(target/(name+"-execution")/("runner."+stream),receipt[stream+"_sha256"])
                require(len(data)==receipt[stream+"_bytes"],"complete actual live32 process streams")
        native=target/"native"
        original=json.loads(inputs.bind(native/"report.json"))
        report["original_live32"]=qualify_live32(original,selected,native,inputs)
        strict=json.loads(inputs.bind(target/"strict/report.json"))
        require(strict["status"]=="PASS_COMPLETE_ORIGINAL_LIVE32_READBACK"
                and strict["counts"]==report["original_live32"] and strict["changed_inputs"]==[],
                "same original full live32 frame/Owner replay")
        require(all(supervised[k]==v for k,v in report["original_live32"].items()),
                "all actual live32 supervised counts are independently reproduced")
        report["actual_build_sha256"]=selected
        report["reference"]=prior["reference"]
        report["status"]="PASS_CURRENT2019_ORIGINAL35_ORIGINAL270_AND_ORIGINAL_LIVE32"
    except BaseException as error:
        report.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error),
            traceback=traceback.format_exc()))
    finally:
        report["changed_inputs"]=inputs.recheck();report["inputs"]=inputs.records
        if report["changed_inputs"]:report["status"]="FAIL"
        dump(directory/"complete-original-live32-report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k!="inputs"},sort_keys=True))
    return 0 if report["status"]=="PASS_CURRENT2019_ORIGINAL35_ORIGINAL270_AND_ORIGINAL_LIVE32" else 1

if __name__=="__main__":
    raise SystemExit(main())
