#!/usr/bin/env python3
"""Read every original live32 frame and Owner snapshot on the full2019 image."""
import argparse,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
sys.path.insert(0,str(ROOT/"tests/common2019_original35_v1"))
from binding import Inputs,SOURCE,IMAGE,dump,require,sha
from common2019_live32_v1.verify_migration import verify
from common2019_live32_v1.run import qualify_live32

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build-directory",type=Path,required=True)
    p.add_argument("--expected-build-sha256",required=True)
    p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args(argv)
    require(not sys.flags.optimize,"all original assertions remain enabled")
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    inputs=Inputs()
    result=dict(schema="heptatorch.common2019.live32.complete-readback.v1",status="RUNNING",
        source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=a.expected_build_sha256,
        full_pytorch_rewrite_complete=False,full_original35_group_corpus_qualified=False)
    try:
        result["complete_wrapper_source_inverse"]=verify()
        for path in sorted(HERE.iterdir()):
            if path.suffix in (".py",".json"):inputs.bind(path)
        directory=a.directory.resolve()
        raw=inputs.bind(directory/"report.json")
        report=json.loads(raw)
        require(Path(report["build_directory"]).resolve()==a.build_directory.resolve(),
                "the same full2019 build directory")
        result["counts"]=qualify_live32(report,a.expected_build_sha256,directory,inputs)
        result["original_wrapper_report"]=dict(bytes=len(raw),sha256=sha(raw))
        result["status"]="PASS_COMPLETE_ORIGINAL_LIVE32_READBACK"
    except BaseException as error:
        result.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error),
            traceback=traceback.format_exc()))
    finally:
        result["changed_inputs"]=inputs.recheck()
        if result["changed_inputs"]:result["status"]="FAIL"
        result["inputs"]=inputs.records
        dump(out/"report.json",result)
    print(json.dumps({k:v for k,v in result.items() if k!="inputs"},sort_keys=True))
    return 0 if result["status"]=="PASS_COMPLETE_ORIGINAL_LIVE32_READBACK" else 1

if __name__=="__main__":
    raise SystemExit(main())
