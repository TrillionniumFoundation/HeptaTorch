#!/usr/bin/env python3
"""Read every cross-endpoint/private-branch Owner and original transport without native execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("layout2436_shared_complete_raw_reader",HERE/"replay.py")
replay=importlib.util.module_from_spec(spec);spec.loader.exec_module(replay)
native=replay.native;need=native.need
CROSS=HERE/"cross_endpoints.py"
CROSS_SHA="2c240ce394e90836b96f6533a733beea6579e184eb7fdaf3ae3c0511edfdea58"
raw=CROSS.read_bytes()
need(hashlib.sha256(raw).hexdigest()==CROSS_SHA,"whole original cross-endpoint producer")
before='spec=importlib.util.spec_from_file_location("layout2436_cross_endpoint_native",HERE/"native.py")\nnative=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)\n'
after='# The complete control functions share the original raw reader native module.\n'
need(raw.count(before.encode())==1 and after.encode() not in raw,"one exact native import bootstrap")
derived=raw.replace(before.encode(),after.encode())
need(derived.count(after.encode())==1 and derived.replace(after.encode(),before.encode())==raw,
     "every original control byte restored")
scope={"__name__":"layout2436_unchanged_cross_endpoint_functions","__file__":str(CROSS),"native":native}
exec(compile(derived,str(HERE/"shared-original-cross-endpoints.py"),"exec"),scope)
DERIVATION=dict(original=dict(bytes=len(raw),sha256=CROSS_SHA),
    derived=dict(bytes=len(derived),sha256=hashlib.sha256(derived).hexdigest()),
    edits=[dict(before=before,after=after,count=1)],complete_original_inverse=True,
    all_control_functions_unchanged=True,shared_literal_payload_class=True)

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    native.arguments(p);p.add_argument("--native",type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete original cross-endpoint reader")
    root=a.native.resolve(strict=True);originals=replay.inventory(root)
    report=json.loads((root/"report.json").read_bytes())
    need(report["status"]=="PASS_NATIVE2436_OLD_ENDPOINTS_AND_PRIVATE_BRANCHES"
         and report["failures"]==[] and report["counts"]==report["required_counts"],
         "all original native control outcomes passed")
    binary,build_path,reference_path=(x.resolve(strict=True) for x in (a.runtime,a.build_report,a.reference))
    build=native.bind(binary,build_path)
    need(build==report["build"]==report["post_execution_build"],"all complete source and native products")
    recipes=native.cases.cases();actual,reference=native.reader.read(reference_path,recipes)
    need(reference==report["reference"] and native.cases.digest(recipes)==report["population_sha256"]==native.POPULATION,
         "entire frozen actual1692 oracle")
    producer_paths=scope["producer_paths"]()
    expected_sources={p.relative_to(native.ROOT).as_posix() for p in producer_paths}
    need(expected_sources==set(report["sources"]),"every original producer enumerated")
    for name,pin in report["sources"].items():
        need(native.identity(root/"producer"/name)==pin==native.identity(native.ROOT/name)
             and (root/"producer"/name).read_bytes()==(native.ROOT/name).read_bytes(),
             "all saved and current producer bytes")
    sources={str(p.resolve()):native.identity(p) for p in
        set(producer_paths)|{Path(__file__),HERE/"replay.py",HERE/"replay-edits.json",HERE/"baseline_replay.py",replay.ORIGINAL}}
    plan=[("cross-%02d"%i,scope["cross_case"],i) for i in range(24)]
    plan.extend([("private-branch-v0",scope["private_branch"],10),("private-branch-v1",scope["private_branch"],11)])
    need(len(report["results"])==len(plan)==26,"all original complete cases")
    sessions=[];outcomes=[]
    for saved,(name,execute,index) in zip(report["results"],plan):
        need(saved["session"]["directory"]==name and saved["case_index"]==index
             and saved["status"]=="PASS_REAL_NATIVE_CROSS_ENDPOINT_OR_PRIVATE_BRANCH",
             "original case identity and success")
        need(json.loads((root/name/"result.json").read_bytes())==saved,"whole original detailed case")
        run=replay.Replay(root/name,build)
        value=execute(run,recipes[index],actual[index])
        value.update(status="PASS_REAL_NATIVE_CROSS_ENDPOINT_OR_PRIVATE_BRANCH",case_index=index)
        need(value=={k:v for k,v in saved.items() if k!="session"},
             "every original control output and actual gradient comparison unchanged")
        need(value["all_owners_reclaimed"] is True,"entire original owner population reclaimed")
        sessions.append(run.finish(saved["session"]));outcomes.append(value)
        print(json.dumps(dict(completed=name,original_raw_replayed=True)),flush=True)
    counts=dict(cross_endpoint_cases=24,private_branch_cases=2,
        old_backward_refusal_frames=sum(x.get("complete_old_refusal_frames",0) for x in outcomes),
        branch_prefix_refusals=sum(x.get("complete_branch_prefixes",0) for x in outcomes),
        private_branch_backward_calls=sum(x.get("real_branch_backward_calls",0) for x in outcomes),
        all_reclaimed=sum(x.get("all_owners_reclaimed",False) for x in outcomes),failures=0)
    expected=dict(cross_endpoint_cases=24,private_branch_cases=2,old_backward_refusal_frames=184,
        branch_prefix_refusals=92,private_branch_backward_calls=4,all_reclaimed=26,failures=0)
    need(counts==report["counts"]==report["required_counts"]==expected,"all literal control counters independently rebuilt")
    for name in ("frames","owner_observations","rollback_frames"):
        need(sum(x[name] for x in sessions)==report[name],"all original "+name+" rebuilt")
    need(native.bind(binary,build_path)==build and native.reader.read(reference_path,recipes)[1]==reference,
         "all complete source/products and actual oracle unchanged")
    need(replay.inventory(root)==originals,"every original evidence byte unchanged")
    need(all(native.identity(p)==pin for p,pin in sources.items()) and CROSS.read_bytes()==raw,
         "every complete raw reader and control producer unchanged")
    result=dict(status="PASS_COMPLETE_NATIVE2436_CROSS_ENDPOINT_PRIVATE_BRANCH_RAW_READBACK",
        schema="heptatorch.chained-layout2436.cross-endpoints-private-lifetimes-readback.v1",
        counts=counts,build=build,reference=reference,original_inventory=originals,
        original_report=native.identity(root/"report.json"),complete_original_files=len(originals),
        complete_original_bytes=sum(x["bytes"] for x in originals.values()),sessions=sessions,
        complete_owner_bytes_read=sum(x["complete_owner_bytes_read"] for x in sessions),
        frames=sum(x["frames"] for x in sessions),owner_observations=sum(x["owner_observations"] for x in sessions),
        rollback_frames=sum(x["rollback_frames"] for x in sessions),reader_sources=sources,
        whole_control_derivation=DERIVATION,native_executed_by_reader=False,torch_executed_by_reader=False,
        original_evidence_modified=False,all_original_comparisons_unchanged=True)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("status","counts","complete_original_files","complete_owner_bytes_read",
        "frames","owner_observations","rollback_frames")}),flush=True)
if __name__=="__main__":
    main()
