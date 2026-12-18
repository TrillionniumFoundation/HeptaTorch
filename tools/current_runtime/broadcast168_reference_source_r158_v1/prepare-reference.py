#!/usr/bin/env python3
"""Prepare one complete broadcast168 reference capsule and execute source proofs only."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

def need(value,message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()

def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"ordinary regular input "+str(path))
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in
             ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),
         "input unchanged while read "+str(path))
    need(len(raw)==a.st_size,"complete input size")
    return raw

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def write(path,raw):
    with path.open("xb") as f:
        f.write(raw)
    need(read(path)==raw,"complete create-only output readback "+str(path))
    return pin(raw)

def derive(old,row,label):
    need(pin(old)==row["original"],"whole original source "+label)
    text=old.decode()
    for edit in row["edits"]:
        need(type(edit["count"]) is int and edit["count"]>0
             and type(edit["before"]) is str and type(edit["after"]) is str
             and edit["before"] and edit["after"] and edit["before"]!=edit["after"],
             "explicit nonempty source edit "+label)
        need(text.count(edit["before"])==edit["count"] and edit["after"] not in text,
             "exact whole forward occurrence and absent replacement "+label)
        text=text.replace(edit["before"],edit["after"])
    current=text.encode();need(pin(current)==row["effective"],"whole derived source "+label)
    for edit in reversed(row["edits"]):
        need(text.count(edit["after"])==edit["count"],"exact whole backward occurrence "+label)
        text=text.replace(edit["after"],edit["before"])
    need(text.encode()==old,"entire original source restored "+label)
    return current

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--request",type=Path,required=True)
    args=parser.parse_args()
    request_raw=read(args.request);request=json.loads(request_raw)
    need(request["schema"]=="heptatorch.broadcast168.reference-preparation-request.r158.v1",
         "explicit preparation request")
    need(sys.dont_write_bytecode and sys.flags.isolated and sys.flags.no_site and __debug__,
         "source-only isolated interpreter without bytecode writes or optimized assertions")
    need("torch" not in sys.modules,"Torch is not imported")
    expected={"self","parent","population_builder","cases","origin","immediate",
              "proof_template","readme"}
    need(set(request["inputs"])==expected,"closed complete preparation input census")
    raw={}
    for name,row in request["inputs"].items():
        raw[name]=read(row["path"])
        need(pin(raw[name])==row["pin"],"whole pinned preparation input "+name)
    need(Path(request["inputs"]["self"]["path"]).resolve()==Path(__file__).resolve(),
         "the actual executed preparation source is frozen")
    need(request["source_only"] is True and request["native_execution_authorized_here"] is False
         and request["Torch_execution_authorized_here"] is False
         and request["observer_execution_authorized_here"] is False,"source-only execution scope")
    attempts=dict(process_attempts=0,network_attempts=0)
    def audit(event,args):
        if event in ("subprocess.Popen","os.system","os.posix_spawn","os.fork","os.forkpty","os.exec"):
            attempts["process_attempts"]+=1
            raise RuntimeError("process execution is outside this source-only request")
        if event in ("socket.__new__","socket.connect","socket.connect_ex","socket.getaddrinfo",
                     "socket.gethostbyname","socket.gethostbyaddr","socket.bind"):
            attempts["network_attempts"]+=1
            raise RuntimeError("network access is outside this source-only request")
    sys.addaudithook(audit)
    parent=json.loads(raw["parent"]);members=parent["files"]
    need(parent["schema"]=="heptatorch.singlemul80.fixed215-complete-reference-packet.r157.v1"
         and len(members)==46,"complete fixed original46 source capsule")
    for name,row in members.items():
        need(Path(name).name==name and pin(row["text"].encode())==row["pin"],
             "whole original parent member "+name)
    old_index=json.loads(members["source-index.json"]["text"])
    need(set(members)==set(old_index["files"])|{"source-index.json"}
         and parent["source_manifest"]==members["source-index.json"]["pin"],
         "complete parent source manifest and closed census")
    for name,wanted in old_index["files"].items():
        need(wanted==members[name]["pin"],"original indexed member "+name)
    immediate=json.loads(raw["immediate"])
    need(immediate["schema"]=="heptatorch.broadcast168.complete-immediate-parent-inverses.r158.v1"
         and immediate["parent_packet"]==dict(blob=request["parent_blob"],**pin(raw["parent"]))
         and immediate["whole_parent_inverse"] is True
         and immediate["not_a_numeric_execution"] is True
         and immediate["current_source_files"]==48 and immediate["parent_source_files"]==46,
         "complete current inverse and source population")
    code_files={"cases.py","driver.py","worker.py","run.py","source-proof.py"}
    need(set(immediate["files"])==code_files,"exact five current complete module inverses")
    files={name:row["text"].encode() for name,row in members.items()}
    for name,row in immediate["files"].items():
        need(row["basis"]==dict(packet="basis-singlemul80-packet.json",member=name)
             and row["whole_parent_inverse"] is True,"whole parent member basis "+name)
        files[name]=derive(files[name],row,name)
    need(files["source-proof.py"]==raw["proof_template"],"complete frozen new source proof")
    files["README.md"]=raw["readme"]
    files["cases.json"]=raw["cases"]
    files["population-origin.json"]=raw["origin"]
    files["source-parent-inverses.json"]=raw["immediate"]
    files["basis-singlemul80-packet.json"]=raw["parent"]
    files["population-builder.py"]=raw["population_builder"]
    changed={"README.md","cases.json","cases.py","driver.py","worker.py","run.py",
             "source-proof.py","population-origin.json","parent-source-census.json",
             "source-parent-inverses.json","whole-source-inverses.json","source-index.json"}
    census=dict(schema="heptatorch.broadcast168.complete-original46-source-census.r158.v1",
        parent_packet=dict(blob=request["parent_blob"],**pin(raw["parent"])),
        files={n:r["pin"] for n,r in members.items()},
        changed_parent_files=sorted(changed),
        added_current_files=["basis-singlemul80-packet.json","population-builder.py"])
    files["parent-source-census.json"]=encoded(census)
    direct=copy.deepcopy(json.loads(members["whole-source-inverses.json"]["text"]))
    need(direct["original_fixed215_eleven_observer_unchanged"] is True
         and direct["original_full_private_custody_lock_process_PID_argv_and_EOF_predicates_preserved"] is True
         and set(direct["files"])=={"cases.py","run.py","worker.py"},
         "all three original direct chains and all original process predicates")
    direct.update(schema="heptatorch.broadcast168.complete-original-reference-source-inverses.r158.v1",
        new_application_population=168,new_application_events=480,new_application_backwards=444)
    for name,row in direct["files"].items():
        need(row["effective"]==immediate["files"][name]["original"]
             and row["complete_original_inverse"] is True,"whole adjacent direct source inverse "+name)
        row["edits"]+=copy.deepcopy(immediate["files"][name]["edits"])
        row["effective"]=pin(files[name])
    files["whole-source-inverses.json"]=encoded(direct)
    actual_changes={n for n,row in members.items() if files[n]!=row["text"].encode()}
    # The source index is generated last and is necessarily part of the complete current derivation.
    need(actual_changes==changed-{"source-index.json"},"exact eleven pre-index parent source changes")
    files["source-index.json"]=encoded(dict(
        schema="heptatorch.f64-broadcast168-r158.reference-source.v1",
        files={n:pin(value) for n,value in files.items() if n!="source-index.json"}))
    need(len(files)==48 and len(json.loads(files["source-index.json"])["files"])==47,
         "exact48 complete source files")
    need({n for n,row in members.items() if files[n]!=row["text"].encode()}==changed,
         "exact twelve current parent changes")
    unchanged={n:row["pin"] for n,row in members.items() if n not in changed}
    need(len(unchanged)==34 and all(files[n]==members[n]["text"].encode() for n in unchanged),
         "entire other34 current parent files unchanged")
    out=Path(request["output"])
    need(not out.exists(),"independent create-only preparation root")
    out.mkdir(parents=True);source=out/"source";source.mkdir()
    ast_records={}
    for name,value in sorted(files.items()):
        write(source/name,value)
        if name.endswith(".py"):
            tree=ast.parse(value,filename=name)
            compile(tree,str(source/name),"exec",dont_inherit=True,optimize=0)
            ast_records[name]=dict(pin=pin(value),module_parsed_and_compiled_only=True)
    proof=load(source/"source-proof.py","broadcast168_actual_complete_source_admission")
    admission=proof.verify(source)
    need(admission["status"]=="PASS_COMPLETE_ORIGINAL46_SOURCES_AND_ALL168_LITERAL_CASES"
         and [admission[k] for k in ("cases","events","backwards","errors","mutations","releases")]
             ==[168,480,444,15,24,12]
         and admission["Torch_executed_here"] is False
         and admission["native_executed_here"] is False
         and admission["worker_or_COLLECT_or_observer_value_functions_executed"] is False
         and admission["numerically_qualified"] is False,"complete source-only admission actually returned")
    packet=dict(schema="heptatorch.broadcast168.fixed215-complete-reference-packet.r158.v1",
        root=request["logical_reference_root"],
        files={n:dict(text=value.decode(),pin=pin(value)) for n,value in sorted(files.items())},
        source_manifest=pin(files["source-index.json"]))
    packet_raw=encoded(packet)
    decoded=json.loads(packet_raw)
    need(set(decoded["files"])==set(files)
         and all(decoded["files"][n]["text"].encode()==value
                 and decoded["files"][n]["pin"]==pin(value) for n,value in files.items()),
         "all48 packet members recover complete exact bytes")
    for name,row in request["inputs"].items():
        need(read(row["path"])==raw[name],"all original preparation inputs unchanged "+name)
    need(read(args.request)==request_raw,"entire preparation request unchanged")
    need(set(p.name for p in source.iterdir())==set(files)
         and all(read(source/n)==value for n,value in files.items()),"complete current source tree unchanged")
    need(attempts==dict(process_attempts=0,network_attempts=0)
         and "torch" not in sys.modules,"no process, network or Torch execution")
    admission_raw=encoded(admission)
    admission_pin=write(out/"source-admission.json",admission_raw)
    packet_pin=write(out/"package.json",packet_raw)
    report=dict(schema="heptatorch.broadcast168.complete-reference-preparation.r158.v1",
        status="PASS_COMPLETE_SOURCE_ONLY_BROADCAST168_REFERENCE_CAPSULE",
        request=pin(request_raw),preparer=pin(raw["self"]),
        inputs={n:pin(value) for n,value in raw.items()},
        source_files=len(files),source_manifest=pin(files["source-index.json"]),
        parsed_python_modules=ast_records,complete_source_admission=admission_pin,
        complete_packet=packet_pin,logical_reference_root=request["logical_reference_root"],
        changed_parent_files=sorted(changed),unchanged_parent_files=unchanged,
        historical_source_inverse_chains=18,immediate_current_source_inverse_chains=5,
        extended_direct_original_source_inverse_chains=3,
        cases=168,events=480,backwards=444,errors=15,mutations=24,releases=12,
        audit=attempts,all_inputs_unchanged=True,whole_packet_and_source_readback=True,
        worker_or_COLLECT_or_observer_value_functions_executed=False,
        Torch_executed_here=False,native_executed_here=False,numerically_qualified=False,
        full_pytorch_rewrite_complete=False)
    report_pin=write(out/"preparation-report.json",encoded(report))
    print(json.dumps(dict(status=report["status"],source_files=len(files),
          python_modules=len(ast_records),packet=packet_pin,source_admission=admission_pin,
          report=report_pin,cases=168,events=480,backwards=444,errors=15,mutations=24,releases=12),
          sort_keys=True,allow_nan=False))

if __name__=="__main__":
    main()
