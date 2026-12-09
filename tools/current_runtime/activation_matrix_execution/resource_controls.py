#!/usr/bin/env python3
"""Synthetic refusal controls for production resource replay session boundaries."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import sys

HERE=Path(__file__).resolve().parent
PIN="deb1579674d861719d7f0e6e2e6420817b612386b2d3f2306c5d1ca7483b2073"


def need(value,message):
    if not value:raise AssertionError(message)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"isolated unoptimized source controls")
    source=(HERE/"resource_record.py").read_bytes()
    need(hashlib.sha256(source).hexdigest()==PIN,"complete production resource library")
    spec=importlib.util.spec_from_file_location("resource_record_production_controls",HERE/"resource_record.py")
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
    exec(compile(source,str(HERE/"resource_record.py"),"exec",dont_inherit=True,optimize=0),module.__dict__)
    common,common_path,common_raw=module._common()
    need(common.sha(common_raw)==module.COMMON,"frozen complete common physical library")
    tree=ast.parse(source)
    functions={node.name:node for node in tree.body if isinstance(node,ast.FunctionDef)}
    calls={}
    for name in ("open_record","finish_record"):
        calls[name]=[node.func.attr for node in ast.walk(functions[name])
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
            and isinstance(node.func.value,ast.Name) and node.func.value.id=="common"]
    need(all(name in calls["open_record"] for name in
         ("outer_terminal","complete_census","frozen_inputs")) and
         all(name in calls["finish_record"] for name in
         ("process_admission","complete_census","frozen_inputs","outer_census")),
         "all original physical envelope gates remain delegated at both required boundaries")
    args.output.mkdir(parents=True,exist_ok=False)
    class Life:
        @staticmethod
        def counts(owner,memory):return owner
        @staticmethod
        def assert_results(before,after,expected):
            need(before==after=={"owned":0} and expected==0,"exact synthetic lifetime baseline")
    class Replay:
        def __init__(self,frames=6,audit=1,finish_delta=0):
            self.frames=frames;self.audit=audit;self.finish_delta=finish_delta;self.refusals=2
        def owner(self):return {"owned":0}
        def run(self,commands):
            need(commands==[(53,)],"exact terminal public audit command")
            self.frames+=1;return [dict(value=self.audit)]
        def finish(self):self.frames+=self.finish_delta
    process=dict(path="native-synthetic-control",pid=12345,frames=7,family="synthetic-control",
                 first_case=0,cases=1,exit_code=0,stdout_EOF=True,stderr_EOF=True)
    def record(replay=None):
        replay=replay or Replay()
        r=dict(common=common,ctx=dict(life=Life,Memory=None),processes=[dict(process)],
               replays=[dict(replay=replay,process=dict(process),baseline={"owned":0},closed=False)],
               closed=[],owners=SimpleNamespace(cache={},observed={"owner"},rows={"owner":dict(bytes=8)}),
               lib=SimpleNamespace(FILES={}),args=SimpleNamespace(),root=args.output,output=args.output,
               spec={},runner=SimpleNamespace())
        return r,replay
    positive,trace=record()
    row=module.close_session(positive,trace,details={"synthetic_only":True})
    need(row["frames"]==7 and len(positive["closed"])==1 and positive["replays"][0]["closed"] is True,
         "positive synthetic terminal bookkeeping only")
    tests=[]
    def reject(name,operation):
        try:operation()
        except (AssertionError,ValueError):
            tests.append(dict(control=name,rejected=True))
        else:raise AssertionError("production control accepted: "+name)
    r,t=record();r["replays"]=[]
    reject("unopened-session",lambda:module.close_session(r,t))
    r,t=record()
    reject("different-session-identity",lambda:module.close_session(r,Replay()))
    r,t=record();r["replays"][0]["closed"]=True
    reject("session-already-closed",lambda:module.close_session(r,t))
    r,t=record(Replay(frames=5))
    reject("missing-case-frame",lambda:module.close_session(r,t))
    r,t=record(Replay(frames=7))
    reject("terminal-frame-prematurely-consumed",lambda:module.close_session(r,t))
    r,t=record();r["replays"][0]["baseline"]={"owned":1}
    reject("unrestored-owner-baseline",lambda:module.close_session(r,t))
    r,t=record(Replay(audit=0))
    reject("failed-terminal-owner-audit",lambda:module.close_session(r,t))
    r,t=record(Replay(finish_delta=1))
    reject("extra-frame-after-terminal",lambda:module.close_session(r,t))
    for name,mutate in (
        ("missing-closed-process",lambda r:r["closed"].clear()),
        ("missing-original-process",lambda r:r["processes"].clear()),
        ("unclosed-original-process",lambda r:r["replays"][0].update(closed=False)),
        ("unconsumed-owner-file",lambda r:r["owners"].observed.clear()),
    ):
        r,t=record();module.close_session(r,t);mutate(r)
        reject(name,lambda r=r:module.finish_record(r,dict(saved_reference_only=True,
            all_original_numerical_predicates_replayed=False,cases=1)))
    for name,scope in (
        ("fresh-reference-claim",dict(saved_reference_only=False,all_original_numerical_predicates_replayed=False,cases=1)),
        ("nonboolean-numerical-scope",dict(saved_reference_only=True,all_original_numerical_predicates_replayed=1,cases=1)),
        ("wrong-original-case-count",dict(saved_reference_only=True,all_original_numerical_predicates_replayed=False,cases=2)),
        ("boolean-case-count",dict(saved_reference_only=True,all_original_numerical_predicates_replayed=False,cases=True)),
    ):
        r,t=record();module.close_session(r,t)
        reject(name,lambda r=r,scope=scope:module.finish_record(r,scope))
    need(len(tests)==16,"all16 production terminal/scope refusal controls")
    need((HERE/"resource_record.py").read_bytes()==source and common_path.read_bytes()==common_raw,
         "both complete source entities unchanged")
    result=dict(schema="heptatorch.activation-resource.record-controls.v1",
        status="PASS_SOURCE_AND_SYNTHETIC_REFUSAL_CONTROLS_ONLY",library_sha256=PIN,
        frozen_common_reader_sha256=module.COMMON,source_boundary_delegation=calls,
        synthetic_refusal_controls=tests,synthetic_controls_rejected=16,
        positive_synthetic_terminal_bookkeeping=True,complete_positive_resource_readback_performed=False,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("status","library_sha256","synthetic_controls_rejected")}),
          flush=True)


if __name__=="__main__":main()
