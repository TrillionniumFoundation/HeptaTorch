#!/usr/bin/env python3
"""Execute the entire original46-file source proof, then check the new literal168 source."""
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import tempfile

PARENT = {"bytes":816121,"sha256":"4fdfd2ee008014525414472d6f43958475af6abc7dee9529368f7c4a20b61397"}
PARENT_BLOB = "472619b2ffe90e8642bf14fbb3611cc2b5d0abde"
BUILDER = {"bytes":12662,"sha256":"def555e0b26c2066916de224615379e6cc2cfb3697635c37f0331e873e12156f"}
FIXTURE = {"bytes":169080,"sha256":"b5a924393ba863d07de20c90ba493384e9456212e4eb66e1235d0c17473f73ee"}
ORIGIN = {"bytes":112838,"sha256":"49045c82339b006efdca6f0603de896c6226b58a1ad8258d9a1c4129404fe4c7"}
POPULATION = "93799b28d56ae5c667c1ca1d123ac019bae9db4762834b82759122c14c20fdc5"
CHANGED_PARENT = {"README.md","cases.json","cases.py","driver.py","worker.py","run.py",
                  "source-proof.py","population-origin.json","parent-source-census.json",
                  "source-parent-inverses.json","whole-source-inverses.json","source-index.json"}
CODE_FILES = {"cases.py","driver.py","worker.py","run.py","source-proof.py"}

def need(value,message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),"ordinary complete source")
    raw=path.read_bytes();after=path.lstat()
    need(all(getattr(before,k)==getattr(after,k) for k in
             ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),
         "source unchanged while read")
    return raw

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def restore(before,after,row,label):
    need(pin(before)==row["original"] and pin(after)==row["effective"],"whole inverse endpoints "+label)
    text=after.decode()
    for edit in reversed(row["edits"]):
        need(type(edit["count"]) is int and edit["count"]>0 and
             text.count(edit["after"])==edit["count"],"whole reverse occurrence "+label)
        text=text.replace(edit["after"],edit["before"])
    need(text.encode()==before,"entire original bytes restored "+label)
    text=before.decode()
    for edit in row["edits"]:
        need(text.count(edit["before"])==edit["count"],"whole forward occurrence "+label)
        text=text.replace(edit["before"],edit["after"])
    need(text.encode()==after,"entire current bytes replayed "+label)
    return dict(original=pin(before),effective=pin(after),edits=len(row["edits"]),
                whole_backward_and_forward_bytes_equal=True)

def driver_proof(raw,here):
    tree=ast.parse(raw)
    names={"need","pin","verify"};nodes=[]
    for node in tree.body:
        if isinstance(node,ast.FunctionDef) and node.name in names:
            nodes.append(node)
        elif isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="EDITS" for t in node.targets):
            nodes.append(node)
    need(len(nodes)==4 and {n.name for n in nodes if isinstance(n,ast.FunctionDef)}==names,
         "all three complete original driver proof functions and complete edit list")
    segments=[ast.get_source_segment(raw.decode(),n) for n in nodes]
    need(all(type(s) is str and s for s in segments),"whole AST source segments")
    namespace={"ast":ast,"hashlib":hashlib,"Path":Path,"HERE":here}
    exec(compile("\n\n".join(segments),str(here/"driver.py")+":whole-source-proof-only",
                 "exec",dont_inherit=True,optimize=0),namespace)
    collect,proof=namespace["verify"]()
    need(callable(collect),"compiled original collector is retained but never called here")
    return proof,dict(zip(("segment-%d"%i for i in range(len(segments))),
                          (pin(s.encode()) for s in segments)))

def verify(here):
    here=Path(here)
    need(sys.dont_write_bytecode and __debug__,"source proof requires ordinary assertions and no bytecode writes")
    torch_before="torch" in sys.modules
    index_raw=read(here/"source-index.json");index=json.loads(index_raw)
    need(index["schema"]=="heptatorch.f64-broadcast168-r158.reference-source.v1","current explicit source schema")
    need(set(p.name for p in here.iterdir())==set(index["files"])|{"source-index.json"},
         "complete closed current source package")
    raws={}
    for name,wanted in index["files"].items():
        need(Path(name).name==name,"one flat source path")
        raw=read(here/name);need(pin(raw)==wanted,"complete current source "+name);raws[name]=raw
    need(len(raws)==47,"all47 files plus the complete source index")
    parent_raw=raws["basis-singlemul80-packet.json"]
    need(pin(parent_raw)==PARENT,"entire immutable original46 source packet")
    parent=json.loads(parent_raw);members=parent["files"]
    need(len(members)==46 and set(members)==set(json.loads(members["source-index.json"]["text"])["files"])|{"source-index.json"},
         "entire original46 closed source census")
    for name,row in members.items():
        need(Path(name).name==name and pin(row["text"].encode())==row["pin"],"whole parent member "+name)
    parent_index_raw=members["source-index.json"]["text"].encode()
    need(parent["source_manifest"]==pin(parent_index_raw),"whole original source manifest")
    census_raw=raws["parent-source-census.json"];census=json.loads(census_raw)
    need(census["schema"]=="heptatorch.broadcast168.complete-original46-source-census.r158.v1"
         and census["parent_packet"]==dict(blob=PARENT_BLOB,**PARENT)
         and census["files"]=={n:r["pin"] for n,r in members.items()}
         and census["changed_parent_files"]==sorted(CHANGED_PARENT)
         and census["added_current_files"]==["basis-singlemul80-packet.json","population-builder.py"],
         "all original bytes remain explicitly recoverable")
    unchanged={}
    for name,row in members.items():
        if name not in CHANGED_PARENT:
            need(raws[name]==row["text"].encode(),"whole unchanged current basis "+name)
            unchanged[name]=row["pin"]
    need(len(unchanged)==34,"all34 other parent files unchanged")
    # The original proof is imported from actual materialized whole original files.
    # No worker, run.main, driver.execute, COLLECT, Torch or native program is called.
    with tempfile.TemporaryDirectory(prefix="heptatorch-broadcast168-parent-source-") as directory:
        old_root=Path(directory)
        for name,row in members.items():
            (old_root/name).write_bytes(row["text"].encode())
        old_proof=load(old_root/"source-proof.py","broadcast168_whole_unchanged_parent_source_proof")
        inherited=old_proof.verify(old_root)
        need(inherited["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL80_LITERAL_CASES"
             and [inherited[k] for k in ("cases","events","backwards","errors","mutations","releases")]==[80,240,204,16,24,12]
             and inherited["Torch_executed_here"] is False and inherited["native_executed_here"] is False
             and inherited["numerically_qualified"] is False,"entire original source-only proof actually passed")
        for name,row in members.items():
            need(read(old_root/name)==row["text"].encode(),"all reconstructed parent inputs unchanged")
    historical={}
    groups=[("direct", "whole-source-inverses.json",3),
            ("div48", "basis-div48-source-parent-inverses.json",5),
            ("singlediv80", "basis-singlediv80-source-parent-inverses.json",5),
            ("singlemul80", "source-parent-inverses.json",5)]
    for label,name,count in groups:
        ledger=json.loads(members[name]["text"])
        need(len(ledger["files"])==count,"complete original inverse population "+label)
        historical[label]=dict(ledger=members[name]["pin"],count=count,
                               full_original_proof_executed=True)
    need(sum(row["count"] for row in historical.values())==18,"all original18 whole source inverse chains")
    immediate=json.loads(raws["source-parent-inverses.json"])
    need(immediate["schema"]=="heptatorch.broadcast168.complete-immediate-parent-inverses.r158.v1"
         and set(immediate["files"])==CODE_FILES and immediate["parent_packet"]==dict(blob=PARENT_BLOB,**PARENT),
         "all five new complete source inverses")
    current_inverses={}
    for name,row in immediate["files"].items():
        need(row["basis"]==dict(packet="basis-singlemul80-packet.json",member=name)
             and row["whole_parent_inverse"] is True,"explicit whole parent source location")
        current_inverses[name]=restore(members[name]["text"].encode(),raws[name],row,name)
    direct=json.loads(raws["whole-source-inverses.json"])
    need(set(direct["files"])=={"cases.py","worker.py","run.py"},"all original three direct source chains")
    direct_inverses={}
    old_direct=json.loads(members["whole-source-inverses.json"]["text"])
    for name,row in direct["files"].items():
        original=old_direct["files"][name]
        need(row["basis"]==original["basis"] and row["original"]==original["original"]
             and row["edits"]==original["edits"]+immediate["files"][name]["edits"]
             and row["complete_original_inverse"] is True,"entire original direct edit sequence retained")
        direct_inverses[name]=restore(raws[row["basis"]],raws[name],row,"direct:"+name)
    builder_raw=raws["population-builder.py"]
    need(pin(builder_raw)==BUILDER,"complete fixed literal input builder")
    builder=load(here/"population-builder.py","broadcast168_literal_input_builder")
    expected,origin=builder.build(parent_raw)
    need(pin(raws["cases.json"])==FIXTURE and raws["cases.json"]==builder.encoded(expected),
         "every literal input byte regenerated from full pinned sources")
    need(pin(raws["population-origin.json"])==ORIGIN and raws["population-origin.json"]==builder.encoded(origin),
         "every original input and action provenance record unchanged")
    need(origin["census"]==dict(cases=168,events=480,backwards=444,errors=15,mutations=24,releases=12)
         and origin["population_sha256"]==POPULATION and origin["numeric_expected_values_generated"] is False,
         "complete literal and action census")
    need(origin["geometry_cases"]==120 and origin["lifecycle_cases"]==48 and len(origin["geometry_classes"])==10,
         "all ten geometries and48 lifecycle cases")
    need([sum(r["operation"]==op for r in expected) for op in builder.OPS]==[42]*4
         and [sum(r["requires_grad"]==list(flags) for r in expected) for flags in builder.FLAGS]==[56]*3,
         "full four-operation by three-gradient-flag product")
    need(sum(r["retained"] for r in expected)==60 and
         sum(a=="backward_saved_error" for r in expected for a in r["actions"])==9 and
         sum(a=="backward_freed_error" for r in expected for a in r["actions"])==6 and
         sum(a=="backward_without_saved" for r in expected for a in r["actions"])==6 and
         sum(a=="backward_after_unsaved_mutation" for r in expected for a in r["actions"])==15,
         "every original retained/Saved/freed/unsaved action count")
    original96=json.loads(members["basis-cases96.json"]["text"])
    four={84:2,85:14,90:8,91:20}
    for old_id,new_id in four.items():
        row=copy.deepcopy(expected[new_id]);row["id"]=old_id;row["scope"]=original96[old_id]["scope"]
        need(row==original96[old_id],"complete original broadcast row restored "+str(old_id))
    cases=load(here/"cases.py","broadcast168_complete_literal_source_checks")
    need(cases.cases()==expected and cases.POPULATION_SHA256==POPULATION
         and [cases.CASES,cases.EVENTS,cases.BACKWARDS,cases.ERRORS]==[168,480,444,15],
         "all original bounded geometry checks and new explicit broadcast domain")
    collector,segments=driver_proof(raws["driver.py"],here)
    need(collector["complete_original_collect_inverse"] is True
         and collector["original_values_Versions_layouts_and_lifetime_observers_unchanged"] is True
         and collector["host_numeric_expected_values_computed"] is False
         and len(collector["edits"])==3,"entire original collector remains invertible")
    need(collector["edits"][2]==dict(
        before='if action in ("backward_saved_error","backward_freed_error"):',
        after='if action in ("backward_saved_error","backward_freed_error","backward_after_unsaved_mutation","backward_without_saved"):',
        count=1),"only explicit seed1/retainFalse success labels added to the same original branch")
    for name,raw in raws.items():
        need(read(here/name)==raw,"all current source inputs unchanged")
    need(read(here/"source-index.json")==index_raw,"entire current source index unchanged")
    need(("torch" in sys.modules)==torch_before,"source proof did not import Torch")
    return dict(schema="heptatorch.f64-broadcast168.reference-source-admission.r158.v1",
        status="PASS_COMPLETE_ORIGINAL46_SOURCES_AND_ALL168_LITERAL_CASES",
        source_manifest=pin(index_raw),parent_packet=PARENT,complete_parent_source_census=pin(census_raw),
        original_parent_source_files=46,unchanged_active_parent_files=unchanged,
        inherited_complete_source_report=inherited,historical18=historical,
        immediate_source_inverses=current_inverses,direct_original_source_inverses=direct_inverses,
        population=FIXTURE,population_origin=ORIGIN,population_sha256=POPULATION,
        cases=168,events=480,backwards=444,errors=15,mutations=24,releases=12,
        original_four_rows_restored=four,collector=collector,complete_driver_proof_AST_segments=segments,
        original_fixed215_full_custody_and_eleven_PIDs_argv_checks_preserved=True,
        expected_numeric_values_Versions_or_layouts_generated=False,
        worker_or_COLLECT_or_observer_value_functions_executed=False,
        Torch_executed_here=False,native_executed_here=False,numerically_qualified=False)
