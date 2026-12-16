#!/usr/bin/env python3
"""Reconstruct every old2414 baseline frame and complete Owner without native execution."""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("layout1692_frozen_baseline",HERE/"baseline.py")
native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
s,need=native.s,native.need
ORIGINAL=HERE.parent/"rankn_triangle_autograd_v1/replay.py"
ORIGINAL_SHA="8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945"
raw=ORIGINAL.read_bytes()
need(hashlib.sha256(raw).hexdigest()==ORIGINAL_SHA,"entire unchanged original raw transport")
text=raw.decode()
selected={n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body
    if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ("Replay","inventory","json_lines")}
need(set(selected)=={"Replay","inventory","json_lines"},"all full transport definitions")
cas=native.load(HERE.parent/"rankn_views/owner_cas.py","layout1692_full_owner_cas")
scope=dict(native=native,s=s,cas=cas,struct=struct,json=json,Path=Path)
exec(compile("\n\n".join(selected.values())+"\n",str(HERE/"unchanged-whole-transport.py"),"exec"),scope)
OriginalReplay,inventory=scope["Replay"],scope["inventory"]
TRANSPORT=dict(original=native.identity(ORIGINAL),
    definitions={name:dict(bytes=len(body.encode()),sha256=s.sha(body.encode())) for name,body in selected.items()},
    complete_original_definitions_unchanged=True)
need(ORIGINAL.read_bytes()==raw,"entire original transport source stable")

class Replay(OriginalReplay):
    def attempt(self,commands,label):
        need(self.calls<len(self.frames),"required complete original attempted frame exists")
        before=self.owner(label+":before")
        request=s.wire.packet(commands)
        recorded=self.frame(self.request_stream,b"HTOWNR01")
        need(recorded==request,(label,"all original request bytes including geometry"))
        response=self.frame(self.response_stream,b"HTOWNS01")
        actual,replies=s.wire.parse(response)
        self.calls+=1
        expected=dict(label=label,frame=self.calls,expected_status=None,actual_status=actual,
            request_sha256=s.sha(request),response_sha256=s.sha(response))
        need(self.transport["rows"][self.calls-1]["response_bytes"]==len(response),"whole original response extent")
        if actual:
            after=self.owner(label+":after")
            need(before==after,"all original committed Owner bytes and pointer unchanged")
            expected["owner_unchanged"]=True
            self.rollbacks+=1
            need(replies==[],"no partial response on actual native refusal")
        else:
            need(len(replies)==len(commands) and [r["opcode"] for r in replies]==[c[0] for c in commands],
                 "all ordered original successful responses")
        need(self.frames[self.calls-1]==expected,(label,"entire original attempt receipt"))
        return actual,replies

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    native.arguments(p);p.add_argument("--native",type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete pure raw baseline reader")
    root=a.native.resolve(strict=True);originals=inventory(root)
    report=json.loads((root/"report.json").read_bytes())
    need(report["schema"]=="heptatorch.chained-layout1692.old2414-baseline.v1"
         and report["status"]=="OPEN_OLD2414_CHAINED_LAYOUT_DIFFERENTIAL"
         and report["complete_population_attempted"] is True and report["failures"]==[]
         and report["noncontiguous_intermediate_autograd_qualified"] is False
         and report["refusals_relabelled_as_success"] is False,"whole old2414 differential remains explicitly OPEN")
    binary,build_path=a.runtime.resolve(strict=True),a.build_report.resolve(strict=True)
    build=native.bind(binary,build_path)
    need(build==report["build"]==report["post_execution_build"],"all complete actual source and cold products")
    recipes=native.cases.cases();actual,reference=native.reader.read(a.reference.resolve(strict=True),recipes)
    need(len(recipes)==len(actual)==1692 and native.cases.digest(recipes)==native.POPULATION==report["population_sha256"]
         and native.cases.coverage(recipes)==report["population_coverage"]
         and reference==report["reference"],"entire frozen population and actual original oracle")
    need(report["step_derivation"]==native.STEP_DERIVATION and report["observer_derivation"]==native.observer.DERIVATION,
         "whole original backward and Owner predicates")
    required={p.relative_to(native.ROOT).as_posix() for p in native.producer_paths()}
    need(required==set(report["sources"]),"complete exact baseline producer census")
    for name,pin in report["sources"].items():
        need(native.identity(root/"producer"/name)==pin==native.identity(native.ROOT/name)
             and (root/"producer"/name).read_bytes()==(native.ROOT/name).read_bytes(),
             "every saved and current producer byte")
    reader_paths=set(native.producer_paths())|{Path(__file__),ORIGINAL,HERE.parent/"rankn_views/owner_cas.py"}
    reader_sources={str(p.resolve()):native.identity(p) for p in reader_paths}
    need(native.identity(root/"cases.jsonl.gz")==report["complete_cases"],"all compressed baseline bytes")
    names=["case-%04d"%i for i in range(1692)]
    need([item["directory"] for item in report["sessions"]]==names,"every original child process")
    counts=dict(cases_attempted=0,cases_completed=0,construction_refusals=0,full_chain_success=0,
        full_chain_agreements=0,view_constructions=0,construction_attempts=0,backward_success=0,
        gradient_clear=0,mutation_executed=0,frame_rollback_attempts=0,stale_refusals=0,
        actual_mismatches=0,capture_failures=0)
    sessions=[]
    with gzip.open(root/"cases.jsonl.gz","rb") as stream:
        for index,(row,observed,session) in enumerate(zip(recipes,actual,report["sessions"])):
            line=stream.readline();need(line.endswith(b"\n"),"whole original case row")
            saved=json.loads(line)
            need(saved["directory"]==names[index] and saved["session"]==session
                 and session["exit_code"]==0 and session["stdout_EOF"] is True and session["stderr_EOF"] is True,
                 "every original baseline process reached full terminal streams")
            run=Replay(root/names[index],build)
            value=native.execute(run,row,observed)
            need(value=={k:v for k,v in saved.items() if k not in ("directory","session")},
                 "all original Tensor, gradient, physical and logical bytes, metadata and refusal states")
            need(value["all_owners_reclaimed"] is True,"every actual child reclaimed all original Tensor owners")
            counts["cases_attempted"]+=1;counts["cases_completed"]+=1
            refused=value["construction_refusal"] is not None
            counts["construction_refusals"]+=int(refused);counts["full_chain_success"]+=int(not refused)
            counts["full_chain_agreements"]+=int(not refused and not value["actual_differences"])
            for target,source in (("view_constructions","view_constructions"),
                ("construction_attempts","construction_attempts"),("backward_success","backward_calls"),
                ("gradient_clear","gradient_clear_calls"),("mutation_executed","mutation_calls"),
                ("frame_rollback_attempts","complete_frame_rollback_attempts"),("stale_refusals","stale_refusals")):
                counts[target]+=value[source]
            counts["actual_mismatches"]+=len(value["actual_differences"])
            sessions.append(run.finish(session))
            if (index+1)%64==0 or index+1==1692:
                print(json.dumps(dict(completed=index+1,planned=1692)),flush=True)
        need(stream.read()==b"","complete original gzip trailer and EOF")
    need(counts==report["counts"] and counts["cases_attempted"]==counts["cases_completed"]==1692,
         "every complete original counter independently rebuilt")
    for key in ("frames","owner_observations","rollback_frames"):
        need(sum(x[key] for x in sessions)==report[key],"all original "+key+" independently rebuilt")
    need(native.bind(binary,build_path)==build and native.reader.read(a.reference,recipes)[1]==reference,
         "all full source/products and actual reference unchanged after complete read")
    need(inventory(root)==originals,"every original evidence file and byte unchanged")
    need(all(native.identity(p)==pin for p,pin in reader_sources.items()),"every complete reader producer unchanged")
    result=dict(schema="heptatorch.chained-layout1692.old2414-baseline-readback.v1",
        status="PASS_COMPLETE_OLD2414_CHAIN_LAYOUT_BASELINE_RAW_READBACK",counts=counts,build=build,reference=reference,
        population_sha256=native.POPULATION,original_inventory=originals,original_report=native.identity(root/"report.json"),
        complete_original_files=len(originals),complete_original_bytes=sum(v["bytes"] for v in originals.values()),
        sessions=sessions,complete_owner_bytes_read=sum(x["complete_owner_bytes_read"] for x in sessions),
        frames=sum(x["frames"] for x in sessions),owner_observations=sum(x["owner_observations"] for x in sessions),
        rollback_frames=sum(x["rollback_frames"] for x in sessions),transport_derivation=TRANSPORT,
        reader_sources=reader_sources,native_executed_by_reader=False,torch_executed_by_reader=False,
        old2414_layout_and_version_gaps_remain_open=True,original_evidence_modified=False,
        failure_relabelled_as_success=False,full_pytorch_rewrite_complete=False)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("status","counts","complete_original_files",
        "complete_owner_bytes_read","frames","owner_observations","rollback_frames")}),flush=True)
if __name__=="__main__":main()
