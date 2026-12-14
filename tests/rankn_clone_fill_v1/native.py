#!/usr/bin/env python3
"""Run and independently replay every implemented original fill48 case on clone1888."""
import argparse
import importlib.util
from pathlib import Path
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("fill_common1888_adapter",HERE/"adapter.py")
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
q=a.q


def census(cases,sessions):
    value=dict(cases=len(cases),fill_calls=sum(x["fill_calls"] for x in cases),
        successful_fills=sum(x["successful_fills"] for x in cases),
        strict_leaf_refusals=sum(x["strict_leaf_refusals"] for x in cases),
        full17_snapshots=sum(x["full17_snapshots"] for x in cases),
        stale_handle_refusals=sum(x["stale_handle_refusals"] for x in cases),
        frames=sum(x["frames"] for x in sessions),owner_observations=sum(x["owner_observations"] for x in sessions))
    q.need(value==dict(cases=43,fill_calls=107,successful_fills=105,strict_leaf_refusals=2,
        full17_snapshots=1458,stale_handle_refusals=172,frames=1099,owner_observations=1489),
        ("complete physical implemented population",value))
    leaf=[x for x in cases if x["strict_leaf_case"]]
    q.need([x["index"] for x in leaf]==[32,33,34,35]
           and sum(x["successful_fills"] for x in leaf)==2
           and sum(x["strict_leaf_refusals"] for x in leaf)==2
           and sum(x["full17_snapshots"] for x in leaf)==88,
           "entire strict floating leaf four-case original population")
    value["strict_leaf"]=dict(cases=4,fill_calls=4,successful_fills=2,refusals=2,full17_snapshots=88)
    return value


def execute(args):
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    sources=a.retain(output)
    reference,rows=a.reference.verify(args.reference);samples,ledger=a.scope(rows)
    bound=a.bind(args.build_report,args.binary)
    wire,cas_module,observer,replay=a.environment()
    framing=a.framing_preflight(rows,wire,replay)
    entry=dict(schema="heptatorch.clone-fill.native-inputs.v1",
        binary=str(args.binary.resolve(strict=True)),build_report=str(args.build_report.resolve(strict=True)),
        reference=str(args.reference.resolve(strict=True)),reference_report=a.reference.identity(args.reference/"report.json"),
        source_files=sources,build=bound,physical_reader=observer.admission,protocol_preflight=framing,
        complete_original_population=48,implemented_native_population=43,complete_scope_ledger=ledger)
    q.save(output/"inputs.json",entry)
    cas=cas_module.Writer(output/"owner-cas");active=None;cases=[];sessions=[]
    try:
        with (output/"cases.jsonl").open("x") as stream:
            for row in samples:
                index=row["spec"]["index"]
                active=a.s.Run(args.binary.resolve(strict=True),output/f"case-{index:02d}",cas,wire,observer)
                active.call([],label="initialize")
                result=a.execute(active,row)
                result["session"]=active.path.name
                sessions.append(dict(active.finish(),name=active.path.name));active=None
                cases.append(result);stream.write(q.json.dumps(result,sort_keys=True,separators=(",",":"))+"\n");stream.flush()
                print(q.json.dumps(dict(stage="fill1888-native",index=index,completed=len(cases))),flush=True)
        counts=census(cases,sessions)
        q.need(a.bind(args.build_report,args.binary)==bound,"entire selected build unchanged after all native processes")
        a.retain(output,sources)
        q.need(a.reference.verify(args.reference)[0]==reference,"all complete original reference bytes unchanged")
        report=dict(schema="heptatorch.clone-fill.native.v1",status="PASS_FULL_IMPLEMENTED_FILL43_AND_STRICT_LEAF4_NATIVE",
            **counts,sessions=sessions,owner_cas=cas.report(),build=bound,physical_reader=observer.admission,protocol_contract=framing["contract"],
            inputs=a.reference.identity(output/"inputs.json"),cases_file=a.reference.identity(output/"cases.jsonl"),
            complete_original_population=48,original_fill_calls=112,original_full17_snapshots=1568,
            complete_scope_ledger=ledger,held_original_cases=sorted(a.HOLDS),
            complete_implemented_native_population=True,complete_original48_native_qualification=False,
            original_reference_recollected=False,original_reference_complete_custody_replayed=True,
            native_executed=True,torch_executed=False,native_python_scalar_conversion_claimed=False,
            native_python_weakref_objects_claimed=False,full_autograd_or_autograd_view_support=False,
            prior_native_acceptance_transferred=False,full_pytorch_rewrite_complete=False)
        q.save(output/"report.json",report)
        return report
    except BaseException:
        if active is not None:active.failure()
        q.save(output/"failure.json",dict(status="FAIL_FILL1888_NATIVE",cases_completed=len(cases),
            traceback=traceback.format_exc(),owner_cas=cas.report()))
        raise


class ReplayRun:
    def __init__(self,replay,path,bound,cas,observer,expected):
        self.original=replay.Session(path,bound,cas,observer,expected)
        self.path,self.observer=path,observer
        self.wire=types.SimpleNamespace(Payload=replay.Payload)
        self.session=self

    @property
    def frames(self):return self.original.at

    def owner(self,label):
        metadata,raw=self.original.owner(label)
        return dict(metadata,bytes=raw)

    def call(self,commands,*,label,error=0):
        return self.original.call(commands,label,error)

    def finish(self):self.original.finish()


def verify(args):
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    own_sources=a.retain(output)
    evidence=args.evidence.resolve(strict=True)
    report=q.document(q.read(evidence/"report.json"))
    q.need(report["schema"]=="heptatorch.clone-fill.native.v1"
           and report["status"]=="PASS_FULL_IMPLEMENTED_FILL43_AND_STRICT_LEAF4_NATIVE"
           and report["native_executed"] is True and report["complete_original48_native_qualification"] is False,
           "actual new native gate with explicit incomplete full48 domain")
    q.need(a.reference.identity(evidence/"inputs.json")==report["inputs"]
           and a.reference.identity(evidence/"cases.jsonl")==report["cases_file"],"whole original raw native inputs and cases")
    entry=q.document(q.read(evidence/"inputs.json"))
    a.retain(evidence,entry["source_files"])
    reference,rows=a.reference.verify(Path(entry["reference"]));samples,ledger=a.scope(rows)
    q.need(a.reference.identity(Path(entry["reference"])/"report.json")==entry["reference_report"]
           and ledger==entry["complete_scope_ledger"]==report["complete_scope_ledger"],"full48 unchanged original reference denominator and holds")
    bound=a.bind(Path(entry["build_report"]),Path(entry["binary"]))
    q.need(bound==entry["build"]==report["build"],"full actual image and complete cold-build records")
    wire,cas_module,observer,replay=a.environment()
    q.need(a.framing_preflight(rows,wire,replay)==entry["protocol_preflight"]
           and entry["protocol_preflight"]["contract"]==report["protocol_contract"],"entire explicit protocol and request framing")
    q.need(observer.admission==entry["physical_reader"]==report["physical_reader"],"entire physical reader and declared strict-leaf extension")
    records=[q.document(line) for line in q.read(evidence/"cases.jsonl").splitlines()]
    q.need(len(records)==len(samples)==len(report["sessions"])==43,"all forty-three actual child executions")
    cas=cas_module.Reader(evidence/"owner-cas")
    results=[]
    for sample,record,session in zip(samples,records,report["sessions"]):
        name=f'case-{sample["spec"]["index"]:02d}'
        q.need(record["session"]==session["name"]==name,"ordered original native case and child identity")
        run=ReplayRun(replay,evidence/name,bound,cas,observer,session)
        run.call([],label="initialize")
        result=a.execute(run,sample);result["session"]=name
        run.finish()
        q.need(result==record,"every complete original case predicate reproduced from raw wire and full Owner bytes")
        results.append(result)
    counts=census(results,report["sessions"])
    q.need(all(report[k]==v for k,v in counts.items()),"all original report census values")
    root=evidence/"owner-cas"
    q.need(cas.used_owners=={p.stem for p in (root/"owners").glob("*.json")}
           and cas.used_blocks=={p.stem for p in (root/"blocks").glob("*.gz")},
           "all and only original complete Owner manifests and compressed blocks consumed")
    q.need(len(cas.used_owners)==report["owner_cas"]["unique_owners"]
           and len(cas.used_blocks)==report["owner_cas"]["unique_blocks"]
           and report["owner_cas"]["actual_observations"]==counts["owner_observations"],
           "whole raw Owner store population")
    a.retain(output,own_sources);a.retain(evidence,entry["source_files"])
    receipt=dict(schema="heptatorch.clone-fill.complete-physical-replay.v1",
        status="PASS_ALL_IMPLEMENTED_FILL43_AND_STRICT_LEAF4_PHYSICAL_RECORDS",
        **counts,native_report=a.reference.identity(evidence/"report.json"),
        complete_original_population=48,held_original_cases=sorted(a.HOLDS),
        original_independent_transport_replay_source_sha256=a.REPLAY_SHA,
        original_all_raw_wire_frames_and_owner_predicates_preserved=True,
        complete_owner_manifests=len(cas.used_owners),complete_owner_blocks=len(cas.used_blocks),
        build=bound,physical_reader=observer.admission,protocol_contract=report["protocol_contract"],all_original_evidence_consumed=True,
        new_native_or_torch_execution=False,complete_original48_native_qualification=False,
        full_pytorch_rewrite_complete=False)
    q.save(output/"report.json",receipt)
    return receipt


def main():
    q.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "isolated complete native gate and replay with assertions enabled")
    parser=argparse.ArgumentParser();sub=parser.add_subparsers(dest="mode",required=True)
    p=sub.add_parser("run")
    for name in ("binary","build-report","reference","output"):p.add_argument("--"+name,type=Path,required=True)
    p=sub.add_parser("replay")
    for name in ("evidence","output"):p.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args();result=execute(args) if args.mode=="run" else verify(args)
    print(q.json.dumps(result,sort_keys=True),flush=True)


if __name__=="__main__":main()
