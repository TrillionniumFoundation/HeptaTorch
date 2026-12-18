"""Pure-source admission for the new fixed215 add/sub single-gradient160 capsule."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
ROOT=Path("/dev/shm/heptatorch-owner-singlelinear160-reference-r156-v1")
SOURCE=ROOT/"source"
ATTEMPTS={}
def audit(event,args):
    if event.startswith(("socket.","subprocess.","os.exec","os.spawn")) or event in ("os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","pty.spawn") or (event=="import" and str(args[0]).split(".")[0]=="torch"):
        ATTEMPTS[event]=ATTEMPTS.get(event,0)+1
        raise RuntimeError("source-only admission forbids process, network, native and Torch execution")
sys.addaudithook(audit)
def need(ok,why):
    if not ok:raise ValueError(why)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
def write(name,value):
    p=ROOT/"actual"/name;raw=encode(value)
    with p.open("xb") as f:f.write(raw)
    need(p.read_bytes()==raw,"whole admission output reread")
    return pin(raw)
def main():
    index_raw=(SOURCE/"source-index.json").read_bytes()
    need(pin(index_raw)==dict(bytes=6624,sha256="f261d98c8f82388228787b7792efc543c129d8508380e33c6961c16bc7163a3b"),"complete original frozen source index")
    index=json.loads(index_raw)
    need(set(p.name for p in SOURCE.iterdir())==set(index["files"])|{"source-index.json"},"closed46 source files")
    inputs={};asts=0
    for name,want in index["files"].items():
        p=SOURCE/name;need(p.is_file() and not p.is_symlink(),"regular full input")
        raw=p.read_bytes();need(pin(raw)==want,"whole frozen source "+name);inputs[name]=want
        if name.endswith(".py"):ast.parse(raw);asts+=1
    histories=[
      ("whole-source-inverses.json",""),
      ("source-parent-inverses.json",""),
      ("basis-singlediv80-source-parent-inverses.json","basis-singlediv80-"),
      ("basis-div48-source-parent-inverses.json","basis-div48-"),
    ]
    inverses=[]
    for ledger_name,prefix in histories:
        ledger=json.loads((SOURCE/ledger_name).read_bytes())
        for name,row in ledger["files"].items():
            old=(SOURCE/row["basis"]).read_bytes();current=(SOURCE/(prefix+name)).read_bytes()
            need(pin(old)==row["original"] and pin(current)==row["effective"],"whole lineage endpoints")
            forward=old.decode()
            for edit in row["edits"]:
                need(forward.count(edit["before"])==edit["count"],"whole forward edit cardinality")
                forward=forward.replace(edit["before"],edit["after"])
            need(forward.encode()==current,"whole forward source roundtrip")
            reverse=current.decode()
            for edit in reversed(row["edits"]):
                need(reverse.count(edit["after"])==edit["count"],"whole inverse edit cardinality")
                reverse=reverse.replace(edit["after"],edit["before"])
            need(reverse.encode()==old,"whole inverse source roundtrip")
            inverses.append(dict(ledger=ledger_name,name=name,original=pin(old),effective=pin(current),whole_forward_exact=True,whole_inverse_exact=True))
    need(len(inverses)==18,"all3 historical root plus5+5+5 direct source inverse chains")
    spec=importlib.util.spec_from_file_location("singlelinear160_actual_source_proof",SOURCE/"source-proof.py")
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    proof=module.verify(SOURCE)
    need(proof["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL160_LITERAL_CASES"
         and [proof[k] for k in ("cases","events","backwards","errors","mutations","releases")]==[160,480,408,0,48,24]
         and proof["Torch_executed_here"] is False and proof["native_executed_here"] is False
         and proof["numerically_qualified"] is False,"full actual source-only admission")
    proof_pin=write("source-admission.json",proof)
    for name,want in inputs.items():need(pin((SOURCE/name).read_bytes())==want,"every source reread")
    need((SOURCE/"source-index.json").read_bytes()==index_raw and not ATTEMPTS,"all sources and no execution/network attempts")
    report=dict(status="PASS_COMPLETE_SINGLE_LINEAR160_REFERENCE_SOURCE_ONLY_PREPARATION",
       source_manifest=pin(index_raw),source_files=len(inputs)+1,python_asts=asts,whole_source_inverses=inverses,
       full_source_admission=proof_pin,inputs=inputs,original_parent_source_files=34,
       cases=160,events=480,backwards=408,errors=0,mutations=48,releases=24,
       complete_producer_source=pin(Path(__file__).read_bytes()),attempts=ATTEMPTS,
       original_worker_run_or_collector_executed=False,Torch_executed=False,native_executed=False,numerically_qualified=False)
    final=write("report.json",report)
    print(json.dumps(dict(status=report["status"],source_files=report["source_files"],python_asts=asts,whole_source_inverse_chains=len(inverses),source_admission=proof_pin,report=final),sort_keys=True))
if __name__=="__main__":
    try:main()
    except BaseException as exc:
        write("failure.json",dict(status="FAIL_PRESERVED",error=repr(exc),traceback=traceback.format_exc(),attempts=ATTEMPTS,Torch_executed=False,native_executed=False))
        raise
