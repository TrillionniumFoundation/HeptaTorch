#!/usr/bin/env python3
"""Run the unchanged original270 report/transport reader on the exact2662 build."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
sys.path.insert(0,str(ROOT / "tests"))
sys.path.insert(0,str(HERE))
from binding import Inputs, SOURCE, IMAGE, bind_build, dump, require, sha
from admission import qualify_current270
from verify_successor import verify

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build-directory",type=Path,required=True)
    p.add_argument("--expected-build-sha256",required=True)
    p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args(argv)
    require(not sys.flags.optimize,"all original assertions remain enabled")
    a.output.mkdir(parents=True,exist_ok=False)
    inputs=Inputs()
    result=dict(schema="heptatorch.unified2662.original270.complete-reader.v1",status="RUNNING",
                source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=a.expected_build_sha256,
                full_pytorch_rewrite_complete=False,full_original35_group_corpus_qualified=False)
    try:
        result["complete_source_inverse"]=verify()
        for path in sorted(HERE.iterdir()):
            if path.suffix in (".py",".json"):
                inputs.bind(path)
        build,_=bind_build(a.build_directory,a.expected_build_sha256,inputs)
        require(build["functions"]==2662 and build["units_planned"]==51,"exact2662 complete image")
        directory=a.directory.resolve()
        raw=inputs.bind(directory/"report.json")
        report=json.loads(raw)
        adapter_raw=inputs.bind(directory/"current-adapter.json")
        adapter=json.loads(adapter_raw)
        require(adapter["status"]=="PASS" and adapter["prepare_only"] is False
                and adapter["original_runner_exit"]==0 and adapter["error"] is None
                and adapter["changed_inputs"]==[],"successful original wrapper without changed inputs")
        require(adapter["complete_original_wrapper_inverse"]==result["complete_source_inverse"],
                "actual wrapper used this complete source inverse")
        before_raw=inputs.bind(directory/"report.before-current-binding.json")
        before=json.loads(before_raw)
        annotation=report["current_adapter"]
        require(annotation["path"]=="current-adapter.json" and annotation["sha256"]==sha(adapter_raw)
                and annotation["original_runner_report_sha256"]==sha(before_raw)
                and annotation["status"]=="PASS","exact additive wrapper record")
        before["current_adapter"]=annotation
        require(before==report,"every original runner report field remains unchanged")
        result["counts"]=qualify_current270(report,a.expected_build_sha256,directory,inputs)
        result["original_report_sha256"]=sha(raw)
        result["status"]="PASS_COMPLETE_ORIGINAL270_REPORT_AND_TRANSPORT_READER"
    except BaseException as error:
        result.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error),
                                               traceback=traceback.format_exc()))
    finally:
        changed=inputs.recheck()
        if changed:result["status"]="FAIL"
        result.update(changed_inputs=changed,inputs=inputs.records)
        dump(a.output/"report.json",result)
    print(json.dumps({k:v for k,v in result.items() if k not in ("inputs",)},sort_keys=True))
    return 0 if result["status"]=="PASS_COMPLETE_ORIGINAL270_REPORT_AND_TRANSPORT_READER" else 1

if __name__=="__main__":
    raise SystemExit(main())
