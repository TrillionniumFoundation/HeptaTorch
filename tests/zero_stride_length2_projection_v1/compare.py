#!/usr/bin/env python3
"""Compare every captured length-two VJP word with the independent integer model."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import stat
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from model import decode,pair_sum

CASES_SHA="9353465725a3e46ef0327d22859aa033ba47197997e62b92718aa8b804d2c52b"
OBSERVATIONS_SHA="208dfcdb9c87cd149151846b10c8fd3c57942334d20f2b99c1a1b44cb7806bff"


def need(value,message):
    if not value:
        raise AssertionError(message)


def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary whole record input")
    raw=path.read_bytes()
    after=path.lstat()
    need(all(getattr(before,k)==getattr(after,k) for k in
        ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete record")
    return raw


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    raw=read(path)
    return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))


def document(raw):
    def unique(items):
        result={}
        for key,value in items:
            need(key not in result,"unique JSON keys")
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=unique)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collection",type=Path,required=True)
    parser.add_argument("--custody-analysis",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated no-site integer model")
    root=args.collection.resolve(strict=True)
    sources={name:identity(HERE/name) for name in ("README.md","compare.py","model.py")}
    reference=document(read(root/"reference/report.json"))
    receipt=document(read(root/"processes/reference/runner.json"))
    need(reference["status"]=="PASS_FRESH_LENGTH2_BOUNDARY_REFERENCE_ONLY"
         and reference["observations_count"]==29920 and reference["pid"]==receipt["pid"]
         and receipt["started"] is True and receipt["exit_code"]==0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error") and not receipt["cleanup_errors"]
         and not receipt["running_descendants_after_cleanup"],"complete actual reference child")
    for name in ("stdout","stderr"):
        actual=identity(root/("processes/reference/runner."+name))
        need(actual["bytes"]==receipt[name+"_bytes"] and actual["sha256"]==receipt[name+"_sha256"],"complete reference streams")
    need(receipt["stderr_bytes"]==0,"empty actual reference stderr")
    raw=read(root/"reference/observations.jsonl")
    cases_raw=read(root/"producer/cases.json")
    need(sha(raw)==OBSERVATIONS_SHA==reference["observations"]["sha256"] and len(raw)==reference["observations"]["bytes"]
         and sha(cases_raw)==CASES_SHA==reference["cases"]["sha256"],"entire fixed actual observations and inputs")
    cases=document(cases_raw)
    lines=raw.splitlines()
    need(len(lines)==29920 and raw.endswith(b"\n"),"all complete observation lines")
    private_custody=False
    custody_identity=None
    if args.custody_analysis is not None:
        full=document(read(args.custody_analysis))
        need(full["status"]=="PASS_COMPLETE_PRIVATE_BOUNDARY_RECORD_AND_ANALYSIS"
             and full["all_rows_consumed"] is True and full["observations_count"]==29920
             and full["reference"]==reference and Path(full["collection"])==root
             and full["collection_report"]==identity(root/"report.json"),"complete private custody and full raw reader result")
        private_custody=True
        custody_identity=identity(args.custody_analysis)
    counts=Counter()
    per_layout={}
    mismatches=[]
    index=0
    lanes=0
    for dtype_spec in cases["dtypes"]:
        dtype=dtype_spec["dtype"]
        for layout in cases["layouts"]:
            group=layout["groups"]
            offset=layout["offset"]
            stats=Counter()
            for pair in dtype_spec["pairs"]:
                row=document(lines[index])
                need(row["index"]==index and row["dtype"]==dtype and row["layout"]==layout
                     and row["pair"]==pair and row["inputs_before"]==row["inputs_after"],"whole ordered actual boundary row")
                a,b=int(pair["a"],16),int(pair["b"],16)
                result=pair_sum(a,b,dtype)
                predicted=[0]*offset+[result]*group+[0]*group
                expected=b"".join(value.to_bytes(2,"little") for value in predicted).hex()
                actual=row["outputs"]["gradient"]["logical_raw"]
                need(len(actual)==len(expected),"entire candidate gradient word count")
                if actual!=expected:
                    mismatches.append(dict(index=index,dtype=dtype,pair=pair,layout=layout,
                        predicted_word=f"{result:04x}",predicted_gradient=expected,actual_gradient=actual))
                    stats["mismatches"]+=1
                else:
                    stats["matches"]+=1
                ka=decode(a,dtype)[0]; kb=decode(b,dtype)[0]
                category=("two_nan" if ka==kb=="nan" else "one_nan" if "nan" in (ka,kb)
                    else "infinity" if "infinity" in (ka,kb) else "finite")
                counts[dtype+"/"+category]+=1
                stats["rows"]+=1
                stats["gradient_words"]+=len(predicted)
                lanes+=group
                index+=1
            per_layout[dtype+"/"+layout["id"]]=dict(stats)
    need(index==29920 and all(identity(HERE/name)==pin for name,pin in sources.items()),"complete immutable model execution")
    report=dict(schema="heptatorch.zero-stride-length2.integer-model-comparison.v1",
        status=("MATCH_CANDIDATE_MODEL_ALL_29920_OBSERVATIONS" if not mismatches else "FAIL_CANDIDATE_MODEL_MISMATCH"),
        collection=str(root),reference_report=identity(root/"reference/report.json"),
        observations=reference["observations"],cases=reference["cases"],source_files=sources,
        observations_count=index,reduced_lanes=lanes,counts=dict(counts),per_layout=per_layout,
        mismatch_count=len(mismatches),mismatches=mismatches,all_observations_consumed=True,
        integer_only_f32_and_destination_rounding=True,original_reference_modified=False,
        complete_private_custody=private_custody,custody_analysis=custody_identity,
        native_executed=False,torch_executed=False,full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        json.dump(report,stream,sort_keys=True,indent=2,allow_nan=False)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"],observations=index,reduced_lanes=lanes,
        mismatch_count=len(mismatches),first_mismatches=mismatches[:4],complete_private_custody=private_custody),sort_keys=True),flush=True)
    return 0 if not mismatches else 1


if __name__=="__main__":
    raise SystemExit(main())
