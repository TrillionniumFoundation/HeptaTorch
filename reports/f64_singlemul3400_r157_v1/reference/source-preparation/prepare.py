#!/usr/bin/env python3
"""Pure full-source preparation of a new reference capsule; never execute its worker."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
AUDIT=dict(process_attempts=0,network_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("source preparation cannot start another process")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("source preparation cannot use a network")
 if event=="import" and (args[0]=="torch" or args[0].startswith("torch.")):
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("source preparation cannot import Torch")
sys.addaudithook(audit)
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1,"ordinary complete source")
 raw=path.read_bytes();t=path.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns) and len(raw)==s.st_size,"whole stable input");return raw
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--package",type=Path,required=True);p.add_argument("--sha256",required=True);p.add_argument("--source",type=Path,required=True);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated source-only preparation")
 packet_raw=read(a.package);need(pin(packet_raw)["sha256"]==a.sha256,"entire frozen new source capsule")
 packet=json.loads(packet_raw);parent_raw=read(a.parent)
 need(pin(parent_raw)==dict(bytes=532286,sha256="647cf8da96dddbd4ea1f3f94803889024f4d6840f1003e81b234f1ec389e6ea0"),"whole original34 source capsule")
 parent=json.loads(parent_raw);need(packet["root"]=="/data/heptatorch-ng6-singlemul80-fixed-reference-r157-v1" and len(packet["files"])==46 and len(parent["files"])==34,"exact separate operation capsule")
 snapshots={};asts={}
 need(set(x.name for x in a.source.iterdir())==set(packet["files"]),"closed46 physical source files")
 for name,row in packet["files"].items():
  raw=read(a.source/name);need(raw==row["text"].encode() and pin(raw)==row["pin"],"whole exact frozen source "+name);snapshots[name]=raw
  if name.endswith(".py"):ast.parse(raw,filename=name);asts[name]=pin(raw)
 need(pin(snapshots["source-index.json"])==packet["source_manifest"],"whole new source index")
 for name,row in parent["files"].items():need(pin(row["text"].encode())==row["pin"],"every complete original parent blob")
 census=json.loads(snapshots["parent-source-census.json"])
 for name,row in census["files"].items():need(snapshots[row["path"]]==parent["files"][name]["text"].encode(),"all34 whole original parent files retained")
 chains=[]
 specs=[("whole-source-inverses.json","",False),("basis-div48-source-parent-inverses.json","basis-div48-",True),("basis-singlediv80-source-parent-inverses.json","basis-singlediv80-",True),("source-parent-inverses.json","",True)]
 for name,prefix,direct in specs:
  proof=json.loads(snapshots[name]);wanted={"cases.py","driver.py","worker.py","run.py","source-proof.py"} if direct else {"cases.py","worker.py","run.py"}
  need(set(proof["files"])==wanted,"complete original inverse census")
  for subject,row in proof["files"].items():
   before=snapshots[row["basis"]];after=snapshots[prefix+subject]
   need(pin(before)==row["original"] and pin(after)==row["effective"],"complete whole inverse endpoints")
   forward=before.decode()
   for edit in row["edits"]:
    need(forward.count(edit["before"])==edit["count"],"whole forward occurrence");forward=forward.replace(edit["before"],edit["after"])
   need(forward.encode()==after,"whole source forward exact")
   restored=after.decode()
   for edit in reversed(row["edits"]):
    need(restored.count(edit["after"])==edit["count"],"whole inverse occurrence");restored=restored.replace(edit["after"],edit["before"])
   need(restored.encode()==before,"whole source inverse exact")
   chains.append(dict(proof=name,subject=subject,original=pin(before),effective=pin(after),edits=len(row["edits"]),whole_forward_exact=True,whole_inverse_exact=True))
 need(len(chains)==18,"all18 complete original and immediate chains")
 direct=json.loads(snapshots["source-parent-inverses.json"])["files"];guard_rows={}
 for name in ("worker.py","run.py"):
  old=parent["files"][name]["text"];new=snapshots[name].decode()
  old_guards=[n for n in ast.walk(ast.parse(old)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="need"]
  new_guards=[n for n in ast.walk(ast.parse(new)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="need"]
  need(len(old_guards)==len(new_guards),"all original PID/custody/process/stream and numerical guard counts")
  details=[]
  for before,after in zip(old_guards,new_guards,strict=True):
   projected=ast.get_source_segment(old,before)
   for edit in direct[name]["edits"]:projected=projected.replace(edit["before"],edit["after"])
   parsed=ast.parse(projected).body[0].value
   need(ast.dump(parsed,include_attributes=False)==ast.dump(after,include_attributes=False),"whole original guard AST with only declared metadata/error count specialization")
   details.append(dict(original=pin(ast.get_source_segment(old,before).encode()),effective=pin(ast.get_source_segment(new,after).encode())))
  guard_rows[name]=details
 need(len(guard_rows["worker.py"])==21 and len(guard_rows["run.py"])==18,"all39 original worker and coordinator predicates")
 spec=importlib.util.spec_from_file_location("singlemul80_frozen_pure_source_proof",a.source/"source-proof.py");module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 source_report=module.verify(a.source)
 need(source_report["cases"]==80 and source_report["events"]==240 and source_report["backwards"]==204 and source_report["errors"]==16 and source_report["mutations"]==24 and source_report["releases"]==12,"all declared pure projection counts")
 need(source_report["Torch_executed_here"] is False and source_report["native_executed_here"] is False and source_report["numerically_qualified"] is False,"source-only result")
 for name,raw in snapshots.items():need(read(a.source/name)==raw,"every complete source unchanged after pure verification")
 need(read(a.package)==packet_raw and read(a.parent)==parent_raw,"both complete source capsules unchanged")
 need(AUDIT==dict(process_attempts=0,network_attempts=0,Torch_import_attempts=0) and "torch" not in sys.modules,"no Torch, runtime, observer or child process")
 need(not a.output.exists(),"fresh preparation output");a.output.mkdir(mode=0o700,parents=True)
 source_raw=encode(source_report);(a.output/"source-admission.json").write_bytes(source_raw)
 report=dict(schema="heptatorch.singlemul80-reference-source-preparation.r157.v1",status="PASS_COMPLETE_SINGLEMUL80_REFERENCE_SOURCE_PREPARATION",package=pin(packet_raw),parent_package=pin(parent_raw),source_manifest=packet["source_manifest"],source_files=len(snapshots),parent_source_files=34,Python_AST=asts,whole_inverse_chains=chains,original_worker_and_run_guards=guard_rows,source_admission=pin(source_raw),cases=80,events=240,backwards=204,errors=16,mutations=24,releases=12,original_changed_case_ids=[59,65,71,77],original_both_mutation_errors_retained=[60,61,72,73],original_freed_errors_retained=[66,67,78,79],all_original_source_bytes_unchanged_after_pure_verification=True,reference_or_Torch_native_or_observer_executed=False,private_installation_scanned=False,numerically_qualified=False,audit=AUDIT)
 raw=encode(report);(a.output/"report.json").write_bytes(raw)
 need(read(a.output/"report.json")==raw and read(a.output/"source-admission.json")==source_raw,"whole preparation output readback")
 print(json.dumps(dict(status=report["status"],report=pin(raw),source_admission=pin(source_raw),files=len(snapshots),whole_inverse_chains=len(chains),guard_counts={k:len(v) for k,v in guard_rows.items()},audit=AUDIT),sort_keys=True),flush=True)
if __name__=="__main__":main()
