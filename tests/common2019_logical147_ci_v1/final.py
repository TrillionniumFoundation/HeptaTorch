#!/usr/bin/env python3
"""Re-admit both complete cold images and reread every logical147 recorded case."""
import argparse,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from common2019_original35_v1.binding import Inputs,SOURCE,IMAGE,bind_build,dump,require,sha
from common2019_logical147_v1.qualify import readback
from common2019_logical147_v1.verify_migration import verify

def complete_phase(receipt,directory,inputs):
    require(receipt["started"] is True and receipt["exit_code"]==0
            and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
            and receipt["stderr_bytes"]==0 and not receipt.get("timed_out")
            and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors"),
            "complete original native or raw-reader terminal phase")
    persisted=json.loads(inputs.bind(directory/"runner.json"))
    require(persisted==receipt,"actual complete persisted process receipt")
    for channel in ("stdout","stderr"):
        raw=inputs.bind(directory/("runner."+channel),receipt[channel+"_sha256"])
        require(len(raw)==receipt[channel+"_bytes"],"every actual phase stream byte")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--directory",type=Path,required=True)
    a=p.parse_args();require(not sys.flags.optimize,"all original assertions remain enabled")
    directory=a.directory.resolve();inputs=Inputs()
    result=dict(schema="heptatorch.common2019.logical147.independent-ci.v1",status="RUNNING",
                source_sha256=SOURCE,native_sha256=IMAGE,canonical_runtime_changed=False,
                live_Torch_reference_executed_here=False,independent_full_Owner_semantic_replay=False,
                full_original35_group_corpus_qualified=False,full_pytorch_rewrite_complete=False)
    try:
        result["source_inverse"]=verify()
        for path in sorted(HERE.glob("*.py")):inputs.bind(path)
        actual_source_checks=json.loads(inputs.bind(directory/"source-validation.json"))
        require(actual_source_checks["status"]=="PASS_SOURCE_ONLY_COMPLETE_LOGICAL147_PRESERVATION"
                and actual_source_checks["cases"]==147
                and actual_source_checks["native_children"]==150 and actual_source_checks["packet_controls"]==18
                and actual_source_checks["real_allocation_failure_and_retry_controls"]==2
                and actual_source_checks["native_executed"] is False,"actual unchanged source preflight")
        builds={}
        for name in ("cold1","cold2"):
            target=directory/("combined-"+name)/"native"
            raw=inputs.bind(target/"build.json");admitted,bodies=bind_build(target,sha(raw),inputs)
            require(admitted["functions"]==len(bodies)==2019 and admitted["units"]==37,
                    "exact complete common2019 cold image")
            records=admitted["complete_native_artifacts"]["artifacts"]
            require(len(records)==117,"every native artifact of each independent cold build")
            builds[name]=dict(build_sha256=sha(raw),artifacts={k:dict(bytes=v["bytes"],sha256=v["sha256"]) for k,v in records.items()})
        require(builds["cold1"]["artifacts"]==builds["cold2"]["artifacts"],"all117 cold artifacts byte-identical")
        result["cold_builds"]=builds;selected=builds["cold2"]["build_sha256"]
        base=directory/"logical147";suite=json.loads(inputs.bind(base/"report.json"))
        require(suite["status"]=="PASS_SUPERVISED_ORIGINAL_LOGICAL147_AND_FULL_RETAINED_RAW_CUSTODY"
                and suite["actual_build_sha256"]==selected and suite["source_sha256"]==SOURCE
                and suite["native_sha256"]==IMAGE and suite["failures"]==[] and suite["changed_inputs"]==[],
                "fresh supervised logical147 on the actual selected complete cold image")
        require(set(suite["executions"])=={"native","strict"},"both original execution and complete raw readback")
        for name,receipt in suite["executions"].items():complete_phase(receipt,base/(name+"-execution"),inputs)
        prior=json.loads(inputs.bind(base/"strict/report.json"))
        require(prior["status"]=="PASS_COMPLETE_ORIGINAL_LOGICAL147_AND_RAW_CUSTODY"
                and prior["changed_inputs"]==[],"the entire initial raw reader passed")
        again=readback(base/"native",directory/"combined-cold2/native",selected,inputs)
        require(again["status"]=="PASS_COMPLETE_ORIGINAL_LOGICAL147_AND_RAW_CUSTODY"
                and again["counts"]==prior["counts"]
                and all(suite[k]==v for k,v in again["counts"].items()),"independent complete final retained-byte readback")
        result["counts"]=again["counts"];result["logical147"]=again
        result["status"]="PASS_CURRENT2019_COMPLETE_ORIGINAL_LOGICAL147_INDEPENDENT_CI"
    except BaseException as error:
        result.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        changed=inputs.recheck();result.update(changed_inputs=changed,inputs=inputs.records)
        if changed:result["status"]="FAIL"
        dump(directory/"complete-logical147-report.json",result)
    print(json.dumps({k:v for k,v in result.items() if k in ("status","counts","changed_inputs","error")},sort_keys=True))
    return 0 if result["status"]=="PASS_CURRENT2019_COMPLETE_ORIGINAL_LOGICAL147_INDEPENDENT_CI" else 1
if __name__=="__main__":raise SystemExit(main())
