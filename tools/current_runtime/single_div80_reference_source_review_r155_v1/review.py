#!/usr/bin/env python3
"""Independent source-only review of the exact fixed215 single-gradient div80 capsule."""
import argparse,ast,base64,copy,hashlib,importlib.util,json,os,shutil,sys
from pathlib import Path
AUDIT={"process_attempts":0,"network_attempts":0,"Torch_import_attempts":0}
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("source review cannot start a child")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("source review cannot use a network")
 if event=="import" and (args[0]=="torch" or args[0].startswith("torch.")):
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("source review cannot load Torch")
sys.addaudithook(audit)
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_file() and not p.is_symlink(),"ordinary complete source "+str(p));a=p.stat();raw=p.read_bytes();b=p.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable complete source")
 return raw
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def restore(after,edits):
 text=after.decode()
 for edit in reversed(edits):
  need(text.count(edit["after"])==edit["count"],"independent full inverse occurrence")
  text=text.replace(edit["after"],edit["before"])
 return text.encode()
def census(text):
 tree=ast.parse(text)
 return [{"name":n.name,"type":type(n).__name__,"sha256":pin(ast.get_source_segment(text,n).encode())["sha256"]} for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--projection",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"exact pure interpreter flags")
 a.out.mkdir(parents=True,exist_ok=False);source=a.root/"source"
 raw=read(a.root/"capsule.json");need(pin(raw)=={"bytes":532158,"sha256":"9fc80a4c5d58b6a5d63451b58eeec6489449a8b88891365fb5fff6c86164c892"},"complete remote reference capsule")
 packet=json.loads(raw);need(len(packet["files"])==34,"complete34-file capsule")
 initial={}
 for name,row in packet["files"].items():
  need("/" not in name and name not in (".",".."),"flat capsule")
  body=read(source/name);need(body==row["text"].encode() and pin(body)==row["pin"],"all complete capsule bytes "+name);initial[name]=pin(body)
 need(set(x.name for x in source.iterdir())==set(initial),"exact closed34 source files")
 trees={}
 for name in sorted(initial):
  if name.endswith(".py"):trees[name]=census(read(source/name).decode())
 proof_module=load(source/"source-proof.py","independent_div80_full_source_proof")
 proof=proof_module.verify(source)
 need(proof["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_INVERSES_AND_ALL80_LITERAL_CASES","actual original source proof PASS")
 (a.out/"original-source-proof.json").write_bytes(enc(proof))
 independent=[]
 for ledger_name,prefix in (("source-parent-inverses.json",""),("basis-div48-source-parent-inverses.json","basis-div48-")):
  ledger=json.loads(read(source/ledger_name))
  need(set(ledger["files"])=={"cases.py","driver.py","worker.py","run.py","source-proof.py"},"entire five-file immediate inverse")
  for name,row in ledger["files"].items():
   before=read(source/row["basis"]);after=read(source/(prefix+name))
   need(pin(before)==row["original"] and pin(after)==row["effective"],"independent inverse endpoint")
   need(restore(after,row["edits"])==before,"independent complete parent inverse "+name)
   forward=before.decode()
   for edit in row["edits"]:
    need(forward.count(edit["before"])==edit["count"],"independent complete forward occurrence");forward=forward.replace(edit["before"],edit["after"])
   need(forward.encode()==after,"independent complete roundtrip")
   independent.append({"ledger":ledger_name,"name":name,"basis":row["basis"],"original":pin(before),"effective":pin(after),"edits":len(row["edits"]),"whole_inverse_exact":True,"whole_roundtrip_exact":True})
 projection_raw=read(a.projection);need(pin(projection_raw)=={"bytes":170703,"sha256":"a4a1fd07d1383b57877de06e27dcb69a3de6153e1378646c5a5fe6927f536457"},"independently published projection")
 expected=json.loads(projection_raw);actual=json.loads(read(source/"cases.json"));need(len(expected)==len(actual)==80,"complete80 compared")
 matched=[]
 for index,(plan,case) in enumerate(zip(expected,actual,strict=True)):
  row=copy.deepcopy(plan["projected_control_case"]);side=plan["gradient_side"]
  row.update(id=index,name="div/"+("left_grad/" if side=="left_only" else "right_grad/")+row["name"][4:],scope="single_grad_same_shape")
  need(case==row,"every complete actual literal case equals independently published projection "+str(index))
  overrides=plan["explicit_backward_overrides"]
  if overrides:
   need(side=="left_only" and plan["original_case_id"] in (36,39,42,45),"only original four unsaved sides")
   need(case["actions"].count("backward_after_unsaved_mutation")==1,"exact new action")
  matched.append({"id":index,"parent_id":plan["original_case_id"],"gradient_side":side,"case":pin(enc(case)),"independent_control_projection_equal":True,"explicit_backward_overrides":overrides})
 driver=load(source/"driver.py","independent_div80_original_driver");unused_collect,collector=driver.verify()
 need(callable(unused_collect) and len(collector["edits"])==3 and collector["complete_original_collect_inverse"],"complete original collector")
 original=read(source/"basis-f64-reference.py").decode();node=next(n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef) and n.name=="collect")
 collect_text=ast.get_source_segment(original,node);effective=collect_text
 for edit in collector["edits"]:
  need(effective.count(edit["before"])==edit["count"],"collector exact edit");effective=effective.replace(edit["before"],edit["after"])
 need(restore(effective.encode(),collector["edits"])==collect_text.encode(),"all original collector bytes restored")
 need('if not sample["requires_grad"][side]:return None' in effective,"released no-grad reference remains None")
 need('if action in ("backward_saved_error","backward_freed_error","backward_after_unsaved_mutation"):seed_index=1;retain=False' in effective,"new unsaved action preserves seed1 and retainFalse")
 (a.out/"complete-original-collector.py").write_text(collect_text+"\n")
 (a.out/"complete-effective-collector.py").write_text(effective+"\n")
 obligations={
 "worker.py":[
  'and original_report["actual_process"]["pid"]==os.getpid()',
  'and original_report["actual_process"]["argv"]==original_argv',
  'code=observe.main()',
  'need(code==0,"actual original eleven predicates")',
  'rng_before=bytes(torch.get_rng_state().tolist())',
  'rng_after=bytes(torch.get_rng_state().tolist())',
  'need(rng_before==rng_after,"all actual CPU RNG bytes unchanged")',
  'need(AUDIT==observe.AUDIT==dict(process_attempts=0)',
  'observe.common.unchanged(original_report["inputs"])',
  'need(list(sys.orig_argv)==original_argv and list(sys.argv)==entry_argv',
  'need(read(a.output/"report.json")==original_report_raw',
 ],
 "run.py":[
  'fcntl.flock(lock,fcntl.LOCK_EX)',
  'before=custody.verify(a.environment,a.environment_sha256)',
  'after=custody.verify(a.environment,a.environment_sha256)',
  'original.equal_files(out/"complete-private-before.json",out/"complete-private-after.json")',
  'need(T.identity(lock_path)==lock_before',
  'T.complete_receipt(receipt,command)',
  'actual["pid"]==receipt["pid"] and actual["argv"]==command',
  'data["actual_process"]["pid"]==receipt["pid"] and data["actual_process"]["argv"]==command',
  'T.unchanged(provenance["inputs"]);T.unchanged(inputs);T.unchanged(fixed_sources)',
  'row["held_seeds_before"]==row["held_seeds_after"]',
  'row["expected_gradient_values_versions_layouts_calculated_by_host"] is False',
 ]
 }
 evidence=[]
 for name,fragments in obligations.items():
  before=read(source/("basis-div48-"+name)).decode();after=read(source/name).decode()
  for fragment in fragments:
   need(before.count(fragment)==after.count(fragment)==1,"unchanged exact protected predicate "+name+" "+fragment)
   evidence.append({"file":name,"fragment":fragment,"same_entire_fragment_in_parent_and_child":True})
 controls=[]
 controls_root=a.out/"negative-controls";controls_root.mkdir()
 for label in ("extra-unlisted-source","missing-original-identity","removed-actual-pid-predicate","weakened-rng-predicate","changed-collector-action-route"):
  target=controls_root/label;shutil.copytree(source,target)
  if label=="extra-unlisted-source":(target/"unlisted.py").write_text("pass\n")
  elif label=="missing-original-identity":(target/"original-identity.py").unlink()
  else:
   name="driver.py" if label=="changed-collector-action-route" else "worker.py"
   value=(target/name).read_text()
   old,new={
    "removed-actual-pid-predicate":('and original_report["actual_process"]["pid"]==os.getpid()','and True'),
    "weakened-rng-predicate":('need(rng_before==rng_after,"all actual CPU RNG bytes unchanged")','need(True,"all actual CPU RNG bytes unchanged")'),
    "changed-collector-action-route":('backward_after_unsaved_mutation','backward_wrong_unsaved_mutation')
   }[label]
   need(value.count(old)==1,"negative-control exact one mutation")
   (target/name).write_text(value.replace(old,new))
   # Update only the ordinary census pin so whole-source inverse checks must reject.
   manifest=json.loads((target/"source-index.json").read_bytes());manifest["files"][name]=pin((target/name).read_bytes());(target/"source-index.json").write_bytes(enc(manifest))
  try:proof_module.verify(target)
  except BaseException as error:controls.append({"name":label,"rejected":True,"exception_type":type(error).__name__,"message":str(error)})
  else:raise ValueError("negative control admitted: "+label)
 final={name:pin(read(source/name)) for name in initial};need(final==initial and set(x.name for x in source.iterdir())==set(initial),"all34 original sources reread unchanged")
 need(AUDIT=={"process_attempts":0,"network_attempts":0,"Torch_import_attempts":0} and "torch" not in sys.modules,"pure source-only execution")
 report={"schema":"heptatorch.independent-div80-reference-source-review.r155.v1","status":"PASS_COMPLETE_SOURCE_ONLY_DIV80_REFERENCE_REVIEW","capsule":pin(raw),"source_files":34,"python_sources_AST_parsed":len(trees),"source_index":initial["source-index.json"],"original_source_proof":pin(read(a.out/"original-source-proof.json")),"complete_immediate_inverse_chains":independent,"all80_match_independent_published_projection":True,"all80_cases":matched,"protected_original_predicates":evidence,"collector":collector,"full_AST_function_census":trees,"negative_controls":controls,"all34_sources_unchanged":True,"audit":AUDIT,"worker_or_run_executed":False,"Torch_or_native_executed":False,"actual_reference_qualified":False,"scope":"Only exact source/census/inverse/projection and unchanged provenance predicates. No numeric, process, custody or runtime outcome is inferred."}
 (a.out/"report.json").write_bytes(enc(report));print(json.dumps({"status":report["status"],"report":pin(read(a.out/"report.json")),"original_source_proof":report["original_source_proof"],"negative_controls":len(controls),"audit":AUDIT},sort_keys=True))
if __name__=="__main__":main()
