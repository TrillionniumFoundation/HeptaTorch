#!/usr/bin/env python3
"""Create one new formal identity and the exact checked header-evidence repair."""
import ast,copy,hashlib,json,os,resource,signal,stat,time
from pathlib import Path
D=Path("/workspace/library-files/heptatorch-execution-cp175/source/frame-disp8-compiler-v1")
OLD=D/"formal-ci-v3"
OUT=D/"formal-ci-v4"
H=Path("/workspace/library-files/heptatorch-execution-cp175/source/disp8-ci53235896912-original-v1/header-join-repair-v1")
OLD_PREFIX="tools/current_runtime/frame_disp8_e157_formal_ci_v2"
NEW_PREFIX="tools/current_runtime/frame_disp8_e157_formal_ci_v3"
OLD_MANIFEST={"bytes":65463,"sha256":"3ac0330a90d7d20ee94247b392b98b2d31c131f79882b72ecc8d0e6aff6c5f49","git_blob_sha":"eab469a072527d15eac802c09dadfe303553e749"}
HELPER={"bytes":11855,"sha256":"1f19888a48e8a1373f0f004edf5eb8984c0a9c844247969825f278d06a691a2a","git_blob_sha":"69d901a5acd11e43e84e2be423018687c55bbd8e"}
CORRECTED={"bytes":18909,"sha256":"a1177b5ccfcac08ce6df8e4fe6f165edc2707e2fbe27ba84ee296b72d1235fdf","git_blob_sha":"4696bf8cbc4b04e552c20947fbb3185bb77242a7"}
FINAL_RELATION={"bytes":43654,"sha256":"353ec47e7bab826016d624d22c8c5c5d508a9227b4a7a8923599c2c2bab13e42","git_blob_sha":"4a611654e7915968997db342ec0bb32498ff7ce8"}
WATCH={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def version(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary complete source path")
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular source")
 with p.open("rb")as f:b=f.read(s.st_size+1);need(len(b)==s.st_size and f.read(1)==b"","complete source EOF")
 need(version(s)==version(p.lstat()),"fixed entity through full source read")
 h=pin(b)
 if w:
  for k in h:need(h[k]==w[k],"fixed whole source "+str(p)+" "+k)
 WATCH[str(p)]={"path":str(p),**h,"physical":version(s)}
 return b
def put(name,b):
 if not isinstance(b,bytes):b=enc(b)
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only candidate");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole candidate write inverse");return pin(b)
def edit(text,before,after,edits,count=1):
 need(text.count(before)==count and before!=after,"exact declared whole edit")
 edits.append({"before":before,"after":after,"count":count})
 return text.replace(before,after)
def fns(raw):
 return{n.name:ast.dump(n,include_attributes=False)for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def relation(name,before,after,edits,allowed):
 t=after.decode()
 for e in reversed(edits):
  need(t.count(e["after"])==e["count"],"exact inverse edit count "+name);t=t.replace(e["after"],e["before"])
 need(t.encode()==before,"complete original source inverse "+name)
 if name.endswith(".py"):
  compile(after,str(OUT/name),"exec",dont_inherit=True,optimize=0)
  a,b=fns(before),fns(after);changed=sorted(k for k in set(a)|set(b)if a.get(k)!=b.get(k))
  need(changed==sorted(allowed),"all complete function AST changes enumerated "+name)
 else:changed=[]
 return{"name":name,"before":{**pin(before),"text":before.decode()},"after":{**pin(after),"text":after.decode()},"edits":edits,"complete_inverse_equal":True,"changed_whole_functions":changed,"all_other_function_ASTs_equal":True}
def main():
 need(resource.getrlimit(resource.RLIMIT_CPU)==(10,10)and resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456)and os.getpriority(os.PRIO_PROCESS,0)==19,"original10CPU15wall256MiB preparation budget")
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("formal-v3 preparation15wall")));signal.alarm(15)
 start=time.monotonic();cpu=time.process_time()
 manifest=json.loads(read(OLD/"CHECKOUT_INPUTS.json",OLD_MANIFEST));need(manifest["file_count"]==217 and manifest["existing_file_count"]==197 and manifest["new_control_file_count"]==20,"original whole217 checkout")
 old={}
 for row in manifest["files"]:
  if row["path"].startswith(OLD_PREFIX+"/"):
   name=row["path"][len(OLD_PREFIX)+1:];old[name]=read(OLD/name,row)
 need(len(old)==20,"all original twenty controller bodies")
 helper=read(H/"HEADER_JOIN.v2.py",HELPER);corrected=read(H/"corrected-final-base-v1/CHECK_FINAL.py",CORRECTED);repair=read(H/"corrected-final-base-v1/COMPLETE_FINAL_REPAIR.json",FINAL_RELATION)
 need(old["CHECK_FINAL.py"]!=corrected,"actual final data repair explicit")
 need(not OUT.exists(),"new unique preparation root");OUT.mkdir(parents=True,exist_ok=False)
 out={};relations=[]
 before=old["COMMON.py"];edits=[];text=edit(before.decode(),OLD_PREFIX,NEW_PREFIX,edits)
 out["COMMON.py"]=text.encode();relations.append(relation("COMMON.py",before,out["COMMON.py"],edits,[]))
 old_common=pin(before);new_common=pin(out["COMMON.py"]);need(old_common["bytes"]==new_common["bytes"],"namespace changes only one character")
 programs=("RESTORE_INPUTS.py","CHECK_SOURCE.py","PREPARE_STAGE.py","RUN_STAGE.py","LAUNCH_STAGE.py","CHECK_FINAL.py","CHECK_PREFLIGHT.py","EMIT_RESULT_LOG.py")
 for name in programs:
  before=old[name];edits=[];text=before.decode()
  if name=="CHECK_FINAL.py":text=edit(text,text,corrected.decode(),edits)
  text=edit(text,old_common["sha256"],new_common["sha256"],edits)
  if name=="CHECK_PREFLIGHT.py":text=edit(text,'"EMIT_RESULT_LOG.py")','"EMIT_RESULT_LOG.py","HEADER_JOIN.py")',edits)
  out[name]=text.encode();relations.append(relation(name,before,out[name],edits,["machine","paired","main"]if name=="CHECK_FINAL.py"else[]))
 out["HEADER_JOIN.py"]=helper
 before=old["BUILD_CONTROL_PACKAGE.py"];edits=[];text=before.decode()
 for a,b,n in(
  (OLD_PREFIX,NEW_PREFIX,1),
  ("heptatorch-disp8-e157-original17-65-paired-once-v2","heptatorch-disp8-e157-original17-65-paired-once-v3",2),
  ('"EMIT_RESULT_LOG.py")','"EMIT_RESULT_LOG.py","HEADER_JOIN.py")',1),
  ("heptatorch-disp8-e157-formal-v2-","heptatorch-disp8-e157-formal-v3-",1),
  ("disp8-e157-original17-65-machine64-paired-v2-complete-","disp8-e157-original17-65-machine64-paired-v3-complete-",1),
  ("Disp8 e157 original bootstrap17 native65 machine64 and paired once v2","Disp8 e157 original bootstrap17 native65 machine64 and paired once v3",1)):
  text=edit(text,a,b,edits,n)
 out["BUILD_CONTROL_PACKAGE.py"]=text.encode();relations.append(relation("BUILD_CONTROL_PACKAGE.py",before,out["BUILD_CONTROL_PACKAGE.py"],edits,["main"]))
 prior=json.loads(old["TRIGGER.json"]);trigger=copy.deepcopy(prior)
 trigger["schema"]="heptatorch.disp8-e157.compiler-original17-native65-machine64-paired.once-trigger.v3"
 trigger["identity"]="disp8-e157-full-original17-65-machine64-paired-formal-v3-exact-header-evidence"
 trigger["earlier_actual_attempt"]=prior["previous_actual_attempt"]
 trigger["previous_actual_attempt"]={"run_id":53235896912,"attempt":1,"head":"77df86e873204fe73f5d34f0abe52e79dae63c5f","conclusion":"failure","bootstrap17":"success","runtime65":"success","MACHINE64":"success","paired64":"success","final_checker":"failure","first_error":"final join incorrectly demanded a new HIA execution from the paired relation; actual execution belongs to original MACHINE64"}
 trigger["repair"]="Bind the unchanged false paired rerun flag and complete two-image header relation to the separate true original MACHINE HIA execution; verify all44 functions,40 loads,1533 ordered stores,complete sources,images,all64 stack records and four exact header edits."
 trigger["header_join_controller"]=HELPER
 trigger["original_failed_run_not_rewritten"]=True
 trigger["new_four_formal_services_required"]=True
 out["TRIGGER.json"]=enc(trigger);relations.append(relation("TRIGGER.json",old["TRIGGER.json"],out["TRIGGER.json"],[{"before":old["TRIGGER.json"].decode(),"after":out["TRIGGER.json"].decode(),"count":1}],[]))
 for name,b in old.items():
  if name not in out and name!="COMPLETE_CONTROL_SOURCE_RELATIONS.json":out[name]=b
 need(len(out)==20,"twenty new input bodies plus generated orchestration relation")
 outputs=[]
 for name,b in sorted(out.items()):outputs.append({"name":name,**put(name,b)})
 put("COMPLETE_FINAL_REPAIR_BASIS.json",repair)
 complete={"schema":"heptatorch.disp8-e157.formal-v2-v3.complete-header-join-source-repair.v1","status":"PREPARED_NEW_FORMAL_V3_NO_EXECUTION","original_checkout":OLD_MANIFEST,"original_run":53235896912,"original_head":"77df86e873204fe73f5d34f0abe52e79dae63c5f","original_conclusion":"failure","relations":relations,"added_header_join":{"name":"HEADER_JOIN.py",**HELPER,"text":helper.decode()},"unchanged_copied_files":[{"name":n,**pin(b)}for n,b in sorted(out.items())if n in old and old[n]==b],"complete_final_repair_basis":FINAL_RELATION,"all197_existing_inputs_unchanged":True,"source113_bootstrap17_native65_machine64_paired_algorithms_changed":False,"new_final_data_join_functions":["machine","paired","main"],"new_actual_input_dependency":"HEADER_JOIN.py","old_paired_HIA_execution_flag_still_false":True,"MACHINE_actual_HIA_execution_required":True,"original14_caps_or_limits_relaxed":False,"new_prefix":NEW_PREFIX,"old_prefix":OLD_PREFIX,"formal_execution_started":False,"old_run_replayed":False,"all_preparation_inputs":list(WATCH.values()),"outputs":outputs}
 ph=put("COMPLETE_FORMAL_V2_V3_HEADER_REPAIR.json",complete)
 for p,r in list(WATCH.items()):need(pin(read(Path(p),r))=={k:r[k]for k in("bytes","sha256","git_blob_sha")},"all original preparation inputs unchanged")
 report={"schema":"heptatorch.disp8-e157.formal-v3.header-repair-construction.v1","status":"PASS_COMPLETE_NEW_CONTROLS_AND_WHOLE_INVERSE_ONLY","complete_source_relation":ph,"new_input_files":len(out),"old_original_CI_conclusion":"failure","limits":{"CPU_seconds":10,"wall_seconds":15,"AS_bytes":268435456,"nice":19},"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"formal_execution_started":False,"native_or_VM_started":False}
 need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"actual bounded preparation");rh=put("REPAIR_CONSTRUCTION_REPORT.json",report);signal.alarm(0);print(json.dumps({"status":report["status"],"report":rh,"relation":ph},sort_keys=True))
if __name__=="__main__":main()

