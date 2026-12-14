#!/usr/bin/env python3
"""Read every retained flip wire frame and whole Owner without executing HIA."""
import argparse
import json
from pathlib import Path
import struct
from types import SimpleNamespace

import importlib.util
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path,name):
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


native = module(HERE/"native.py","flip_replay_predicates")
s = native.s
wire = module(HERE.parent/"rankn_shape_views/native_replay.py","flip_independent_wire")
observer = module(HERE.parent/"rankn_views/observer.py","flip_replay_owner")
storage = module(HERE.parent/"rankn_views/owner_cas.py","flip_replay_cas")


class Session(wire.Session):
    def __init__(self,*args):
        super().__init__(*args)
        self.readonly_bytes = 0

    def call(self,commands,label,error=0,readonly=False):
        if not readonly:
            return super().call(commands,label,error)
        s.need(error == 0,"read-only successful transaction")
        before = self.owner(label+"-before")
        result = super().call(commands,label,0)
        after = self.owner(label+"-after")
        old,new = before[0],after[0]
        frame = self.frames[self.at-1]
        s.need(before[1] == after[1] and old["length"] == new["length"],"complete successful query leaves Owner bytes unchanged")
        s.need(frame["owner_before_sha256"] == old["sha256"] == frame["owner_after_sha256"] == new["sha256"]
               and frame["owner_length"] == old["length"] and frame["owner_before_pointer"] == old["pointer"]
               and frame["owner_after_pointer"] == new["pointer"] and frame["readonly"] is True
               and frame["rollback"] is False and frame["complete_owner_unchanged"] is True,
               "complete read-only observation binding")
        self.readonly_bytes += old["length"]
        return result

    def finish(self):
        s.need(self.at == len(self.frames) and self.owner_at == len(self.owners),"every original wire frame and Owner consumed")
        s.need(self.rollback_bytes == self.terminal["rollback_bytes"]
               and self.readonly_bytes == self.terminal["readonly_bytes"],"whole rollback/read-only census")


def tensor(shape,values,requires=0):
    raw = struct.pack("<"+"f"*len(values),*values)
    return (1,len(shape),requires,*shape,*([0]*(4-len(shape))),wire.Payload(raw))


class Retained:
    def __init__(self,session):
        self.recorded = session
        self.wire = SimpleNamespace(Payload=wire.Payload,reference=wire.ref,tensor=tensor)
        self.observer = observer
        self.session = self

    @property
    def frames(self):
        return self.recorded.at

    def call(self,commands,*,label,error=0,readonly=False):
        return self.recorded.call(commands,label,error,readonly)

    def owner(self,label):
        row,raw = self.recorded.owner(label)
        return dict(bytes=raw,pointer=row["pointer"],length=row["length"],live=row["live"])


def verified_inputs(execution,build_report):
    report = json.loads((execution/"report.json").read_text())
    inputs = json.loads((execution/"inputs.json").read_text())
    bound = native.bind_build(build_report,build_report.parent/"heptatorch")
    s.need(report["build"] == inputs["build"] == bound,"exact selected source/object image identity")
    s.need(inputs["sources"] == native.producer_sources(),"exact full producer and reader inventory")
    for path,digest in inputs["sources"].items():
        s.need(s.sha((ROOT/path).read_bytes()) == digest
               == s.sha((execution/"producer"/path).read_bytes()),"whole original producer retained and unchanged: "+path)
    return report,inputs,bound


def complete_cas(execution,cas):
    s.need({p.stem for p in (execution/"owner-cas/owners").iterdir()} == cas.used_owners
           and {p.stem for p in (execution/"owner-cas/blocks").iterdir()} == cas.used_blocks,
           "every retained complete Owner and compressed block consumed")


def replay_matrix(execution,reference,report,inputs,bound,cas):
    s.need(report["status"] == "PASS_NATIVE_FLIP_RAWBOOL_FINITE_DIFFERENTIAL" and report["smoke"] is False
           and report["native_executed"] is True and report["actual_torch_comparison"] is True
           and report["torch_executed_in_native_process"] is False and inputs["limit"] is None,
           "whole finite native differential provenance")
    samples,rows,reference_report = native.reference_rows(reference)
    s.need(inputs["reference_sha256"] == s.sha((reference/"observations.jsonl.gz").read_bytes()),
           "entire exact original reference population")
    records = [json.loads(line) for line in (execution/"cases.jsonl").read_text().splitlines()]
    s.need(len(records) == len(samples) == report["cases"],"complete case observation population")
    s.need(report["coverage"] == native.fixtures.coverage(samples)
           and report["reference_torch_version"] == reference_report["torch_version"],"literal reference coverage")
    sessions = []
    active = None
    for number,(sample,row,record) in enumerate(zip(samples,rows,records)):
        if active is None:
            name = f"batch-{len(sessions):04d}"
            s.need(len(sessions) < len(report["sessions"]),"original session exists")
            active = Session(execution/name,bound,cas,observer,report["sessions"][len(sessions)])
            run = Retained(active)
            run.call([],label="initialize")
        result = native.execute(run,sample,row,number)
        s.need(dict(result,session=active.path.name) == record,"case results derived from exact retained bytes")
        if (number+1) % 16 == 0 or number+1 == len(samples):
            active.finish()
            sessions.append(active)
            active = None
    s.need(len(sessions) == len(report["sessions"]),"every original native session consumed")
    return sessions,dict(cases=len(samples),successes=sum(x["status"] == "success" for x in rows),
                        refusals=sum(x["status"] == "error" for x in rows))


def replay_controls(execution,report,inputs,bound,cas):
    s.need(report["status"] == "PASS_NATIVE_FLIP_RAWBOOL_CONTROLS" and report["native_executed"] is True,
           "complete native control provenance")
    controls = module(HERE/"controls.py","flip_replay_controls")
    sessions,results = [],{}
    for dtype in native.fixtures.DTYPES:
        name = f"d{dtype}-controls"
        active = Session(execution/name,bound,cas,observer,report["sessions"][len(sessions)])
        run = Retained(active)
        run.call([],label="initialize")
        result = dict(refusal_transactions=controls.refusals(run,dtype))
        if dtype == 1:
            result["bool"] = controls.bool_controls(run)
        if dtype == 0:
            result["autograd_refusals"] = controls.autograd_refusal(run)
        active.finish()
        sessions.append(active)
        name = f"d{dtype}-resources"
        active = Session(execution/name,bound,cas,observer,report["sessions"][len(sessions)])
        run = Retained(active)
        run.call([],label="initialize")
        limits = (execution/name/"child-limits.txt").read_bytes()
        line = next(x for x in limits.decode().splitlines() if x.startswith("Max address space"))
        s.need(line.split()[-3:-1] == [str(20<<20)]*2,"retained actual process resource limits")
        result["resources"] = controls.allocation_failure(run,dtype)
        result["limits_sha256"] = s.sha(limits)
        active.finish()
        sessions.append(active)
        results[str(dtype)] = result
    s.need(results == report["results"] and len(sessions) == len(report["sessions"]),
           "all control outcomes independently read from exact bytes")
    return sessions,dict(results=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution","build-report","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reference",type=Path)
    mode.add_argument("--controls",action="store_true")
    args = parser.parse_args()
    s.need(__debug__,"assertions enabled")
    s.pin_helpers()
    execution,build = args.execution.resolve(),args.build_report.resolve()
    report,inputs,bound = verified_inputs(execution,build)
    s.need(report["whole_pytorch_contract_qualified"] is False
           and report["full_pytorch_rewrite_complete"] is False,"bounded finite qualification")
    args.output.mkdir(parents=True,exist_ok=False)
    cas = storage.Reader(execution/"owner-cas")
    if args.controls:
        sessions,outcomes = replay_controls(execution,report,inputs,bound,cas)
    else:
        sessions,outcomes = replay_matrix(execution,args.reference.resolve(),report,inputs,bound,cas)
    complete_cas(execution,cas)
    frames = sum(x.at for x in sessions)
    observations = sum(x.owner_at for x in sessions)
    s.need(frames == report["frames"] and observations == report["owner_observations"],"complete replay census")
    s.need(len(cas.used_owners) == report["owner_cas"]["unique_owners"]
           and len(cas.used_blocks) == report["owner_cas"]["unique_blocks"],"entire retained CAS census")
    s.need(verified_inputs(execution,build) == (report,inputs,bound),"all sources and evidence unchanged")
    result = dict(schema="heptatorch.rankn-flip-rawbool.physical-replay.v2",status="PASS_COMPLETE_PHYSICAL_REPLAY",
        mode="controls" if args.controls else "differential",build=bound,outcomes=outcomes,
        frames=frames,owner_observations=observations,sessions=len(sessions),
        rollback_bytes=sum(x.rollback_bytes for x in sessions),readonly_bytes=sum(x.readonly_bytes for x in sessions),
        unique_owners=len(cas.used_owners),unique_blocks=len(cas.used_blocks),
        original_inputs_sha256=s.sha((execution/"inputs.json").read_bytes()),
        original_report_sha256=s.sha((execution/"report.json").read_bytes()),
        reader_sha256=s.sha(Path(__file__).read_bytes()),
        native_executed=False,torch_executed=False,all_original_frames_consumed=True,
        full_owner_bytes_read=True,wire_encoder_and_parser_independent_of_producer=True,
        numerical_predicates_shared_with_producer=True,whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)
    s.save(args.output/"report.json",result)
    print(json.dumps(result,sort_keys=True))


if __name__ == "__main__":
    main()
