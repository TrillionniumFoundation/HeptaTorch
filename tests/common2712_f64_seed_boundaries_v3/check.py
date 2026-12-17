#!/usr/bin/env python3
"""Pure whole-source admission; this command executes no native image or Torch."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def need(value,message):
    if not value:raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw),sha256=sha(raw))


def load(path,name):
    raw=path.read_bytes()
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(path.read_bytes()==raw,"complete source unchanged during import: "+str(path))
    return module


def source_check():
    derivation_path,lock_path=HERE/"source-derivation.json",HERE/"inputs-lock.json"
    derivation_raw,lock_raw=derivation_path.read_bytes(),lock_path.read_bytes()
    derivation,lock=json.loads(derivation_raw),json.loads(lock_raw)
    need(derivation["schema"]=="heptatorch.common2712.f64-direct-layout-boundaries.source-derivation.v3"
         and lock["schema"]=="heptatorch.common2712.f64-direct-layout-boundaries.inputs-lock.v3",
         "complete explicit source and input profiles")
    need(set(derivation["files"])=={"model.py","engine.py","reference_read.py","run.py"},
         "complete four-file original boundary derivation")
    captured={str(derivation_path):derivation_raw,str(lock_path):lock_raw}
    checked,inverses={},{}
    for relative,pin in sorted(lock["fixed_sources"].items()):
        path=ROOT/relative;raw=path.read_bytes()
        need(identity(raw)==pin,"whole frozen dependency: "+relative)
        captured[str(path)]=raw;checked[relative]=identity(raw)
        if path.suffix==".py":compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
    for name,record in sorted(derivation["files"].items()):
        original_path=ROOT/record["original_path"];original=original_path.read_bytes()
        need(identity(original)==dict(bytes=record["original_bytes"],sha256=record["original_sha256"]),
             "entire original boundary source: "+name)
        derived=original.decode()
        for edit in record["edits"]:
            before,after,count=edit["before"],edit["after"],edit["occurrences"]
            need(before and after and derived.count(before)==count and after not in derived,
                 "whole-source forward substitution: "+name)
            derived=derived.replace(before,after)
        current=(HERE/name).read_bytes()
        need(current==derived.encode() and identity(current)==dict(
             bytes=record["derived_bytes"],sha256=record["derived_sha256"]),
             "complete current source equals whole derivation: "+name)
        inverse=derived
        for edit in reversed(record["edits"]):
            need(inverse.count(edit["after"])==edit["occurrences"],"whole-source inverse cardinality")
            inverse=inverse.replace(edit["after"],edit["before"])
        need(inverse.encode()==original,"every original boundary byte restores")
        if name in ("model.py","engine.py"):
            need(not record["edits"] and current==original,"unchanged complete Owner and execution bodies")
        compile(current,str(HERE/name),"exec",dont_inherit=True,optimize=0)
        captured[str(original_path)]=original;captured[str(HERE/name)]=current
        inverses[name]=dict(original=identity(original),effective=identity(current),
                           whole_original_inverse=True,edits=record["edits"])
    cases=load(ROOT/"tests/common2712_f64_seed_reference_v3/cases.py","boundary_source_fixed_cases")
    rows=cases.cases();direct=[row for row in rows if row["target"]=="direct"]
    need(len(rows)==24 and sum(len(row["actions"]) for row in rows)==96
         and cases.digest(rows)=="b27a35f3f2cd0f30cf2dd6623ae6e787be4baf8145e3d4cc3a23a23a78b6307d"
         and len(direct)==len({row["id"] for row in direct})==10,
         "whole original24 population and every selected direct case")
    model,model_inverse=load(HERE/"model.py","boundary_source_complete_model").derive(
        types.SimpleNamespace(need=need,sha=sha))
    need(model_inverse["complete_original_file_inverse"]
         and model_inverse["every84_descriptor_word_and_every8_live_table_predicate_preserved"]
         and model_inverse["no_nonleaf_view_or_saved_graph_state_admitted_or_projected"],
         "complete original Owner source predicates")
    reader=load(HERE/"reference_read.py","boundary_source_complete_reference_reader")
    engine=load(HERE/"engine.py","boundary_source_complete_engine")
    need(reader.REFERENCE_PACKAGE==ROOT/"tests/common2712_f64_seed_reference_v3"
         and callable(reader.read_reference) and callable(engine.execute)
         and callable(model.Model.observe) and callable(model.Model.finish),
         "complete actual reader, execution and Owner entrypoints")
    for path,raw in captured.items():need(Path(path).read_bytes()==raw,"all sources unchanged before/after")
    return dict(schema="heptatorch.common2712.f64-direct-layout-boundaries.source-check.v3",
        status="PASS_COMPLETE_SOURCE_INVERSES_FIXED24_AND_ALL10_DIRECT_SELECTION",
        fixed_sources=checked,whole_file_inverses=inverses,whole_original_owner_model_inverse=model_inverse,
        own_sources={name:identity((HERE/name).read_bytes()) for name in (
            "model.py","engine.py","reference_read.py","run.py","inputs-lock.json","check.py","source-derivation.json")},
        original_cases=24,original_events=96,selected_direct_cases=10,direct_case_ids=[row["id"] for row in direct],
        original_84_word_8_table_model_and_complete_engine_unchanged=True,
        original_failures_reclassified=False,native_executed=False,Torch_executed=False,numerical_qualification=False)


def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "run Python -I -S -B")
    report=source_check();raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
    if a.output:
        need(not a.output.exists() and a.output.parent.is_dir(),"fresh source-only report path")
        a.output.write_bytes(raw)
    print(raw.decode(),end="")


if __name__=="__main__":main()
