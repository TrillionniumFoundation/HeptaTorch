#!/usr/bin/env python3
"""Create a distinct formal v2 package; preserve every original algorithm body."""
import ast,hashlib,json,os,resource,signal,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD=ROOT/"formal-ci-v2"
NEW=ROOT/"formal-ci-v3"
OLD_PREFIX="tools/current_runtime/frame_disp8_e157_formal_ci_v1"
NEW_PREFIX="tools/current_runtime/frame_disp8_e157_formal_ci_v2"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(n,b):
 p=NEW/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only repair")
 need(p.read_bytes()==b,"whole readback")
 return pin(b)
def functions(s):return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.alarm(15)
 start,cpu=time.monotonic(),time.process_time();NEW.mkdir(exist_ok=False)
 names=["COMMON.py","RESTORE_INPUTS.py","CHECK_SOURCE.py","PREPARE_STAGE.py","RUN_STAGE.py","LAUNCH_STAGE.py","CHECK_FINAL.py","CHECK_PREFLIGHT.py","EMIT_RESULT_LOG.py","BUILD_CONTROL_PACKAGE.py","EXISTING_INPUTS.json","TRIGGER.json","ORIGINAL_BOOTSTRAP_MODE_CONTRACT.json","COMPLETE_PREFLIGHT_MODE_CONTRACT_CORRECTION.json"]
 names += [str(p.relative_to(OLD))for p in sorted((OLD/"basis").iterdir())if p.is_file()]
 old={n:(OLD/n).read_bytes()for n in names};new=dict(old);edits={n:[]for n in names}
 def edit(n,a,b,count=1):
  t=new[n].decode();need(t.count(a)==count,"fixed full source edit occurrence "+n);new[n]=t.replace(a,b).encode();edits[n].append({"before":a,"after":b,"count":count})
 edit("COMMON.py",'PREFIX="'+OLD_PREFIX+'"','PREFIX="'+NEW_PREFIX+'"')
 old_loop=' for key,name in SOURCE_ROLES.items():put(relative(a.root/"compiler-source",name),role(a,key)[1])'
 replacement=''' bootstrap_canonical=[]
 for key,name in SOURCE_ROLES.items():
  original=role(a,key)[1]
  staged=put(relative(a.root/"compiler-source",name),original)
  target=relative(CANONICAL_BASE/"source/frame-disp8-compiler-v1",name)
  canonical_source=put(target,original)
  bootstrap_canonical.append({"role":key,"name":name,"staged":staged,"canonical":canonical_source,"new_physical_entity":True,"old_physical_identity_inherited":False})'''
 edit("RESTORE_INPUTS.py",old_loop,replacement)
 edit("RESTORE_INPUTS.py",'"bootstrap8_inputs":selected,"source113":sourcefiles','"bootstrap8_inputs":selected,"bootstrap6_canonical_source_bindings":bootstrap_canonical,"source113":sourcefiles')
 old_prepare='''  base=str(CANONICAL_BASE/"source/frame-disp8-compiler-v1")
  for name,k in keys.items():
   target=a.root/"compiler-source"/name;need(read(target)[0]==role(a,k)[1],"whole fixed new bootstrap source");new=replace_exact(new,base+"/"+name,str(target),edits)'''
 new_prepare='''  original_ast=ast.parse(old)
  pins_nodes=[n for n in original_ast.body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="PINS"]
  need(len(pins_nodes)==1,"one complete original bootstrap PINS declaration")
  original_pins=ast.literal_eval(pins_nodes[0].value)
  rows=restore["bootstrap6_canonical_source_bindings"];need(len(rows)==6,"all6 actual canonical bootstrap source bindings")
  actual={r["role"]:r for r in rows};need(len(actual)==6 and set(actual)==set(keys.values()),"exact canonical6 source roles")
  absolute={k for k in original_pins if Path(k).is_absolute()}
  need(absolute=={str(relative(CANONICAL_BASE/"source/frame-disp8-compiler-v1",name))for name in keys},"all and only original absolute source roles")
  for name,k in keys.items():
   target=relative(a.root/"compiler-source",name);canonical=relative(CANONICAL_BASE/"source/frame-disp8-compiler-v1",name)
   original=role(a,k)[1];row=actual[k]
   need(row["name"]==name and row["new_physical_entity"]is True and row["old_physical_identity_inherited"]is False,"explicit new physical source restoration")
   staged_bytes,staged=read(target);canonical_bytes,current=read(canonical)
   need(staged_bytes==canonical_bytes==original,"whole staged/canonical/fixed original source equality")
   same(staged,row["staged"],"same complete staged input entity since restoration");same(current,row["canonical"],"same complete canonical input entity since restoration")
   need(original_pins[str(canonical)]==(len(original),pin(original)["sha256"]),"original full PINS accepts the actual canonical body")
  need(new==old and not edits,"whole bootstrap controller unchanged; no path substitution")'''
 edit("PREPARE_STAGE.py",old_prepare,new_prepare)
 # All other stage bindings and every original algorithm guard stay intact.
 ch=pin(new["COMMON.py"])
 old_assert='assert len(_RAW)==11419 and hashlib.sha256(_RAW).hexdigest()=="4c8d06ced206aa738a8baf07e5304339b04a9734e00e1d22e283cfd881b4cd42"'
 new_assert='assert len(_RAW)=='+str(ch["bytes"])+' and hashlib.sha256(_RAW).hexdigest()=="'+ch["sha256"]+'"'
 for n in names:
  if n.endswith(".py")and n not in("COMMON.py","BUILD_CONTROL_PACKAGE.py")and n.startswith("basis/")is False:
   edit(n,old_assert,new_assert)
 edit("BUILD_CONTROL_PACKAGE.py",OLD_PREFIX,NEW_PREFIX)
 edit("BUILD_CONTROL_PACKAGE.py","heptatorch-disp8-e157-original17-65-paired-once-v1","heptatorch-disp8-e157-original17-65-paired-once-v2",2)
 edit("BUILD_CONTROL_PACKAGE.py","heptatorch-disp8-e157-formal-v1-","heptatorch-disp8-e157-formal-v2-")
 edit("BUILD_CONTROL_PACKAGE.py","disp8-e157-original17-65-machine64-paired-v1-complete-","disp8-e157-original17-65-machine64-paired-v2-complete-")
 edit("BUILD_CONTROL_PACKAGE.py",'"name":"Disp8 e157 original bootstrap17 native65 machine64 and paired once"','"name":"Disp8 e157 original bootstrap17 native65 machine64 and paired once v2"')
 trigger=json.loads(old["TRIGGER.json"])
 trigger["schema"]="heptatorch.disp8-e157.compiler-original17-native65-machine64-paired.once-trigger.v2"
 trigger["identity"]="disp8-e157-full-original17-65-machine64-paired-formal-v2-canonical-inputs"
 trigger["previous_actual_attempt"]={"run_id":53230079614,"attempt":1,"head":"49e83b6f03a6ef65d75eec2e6659429aaef14f45","conclusion":"failure","first_error":"bootstrap preparation exact-one path replacement; three report paths occur twice","bootstrap17_started":False,"runtime65_started":False,"MACHINE64_started":False,"paired64_started":False}
 trigger["repair"]="create and fully read six exact original absolute input bodies as new physical entities; original bootstrap runner remains byte-for-byte unchanged"
 new["TRIGGER.json"]=enc(trigger)
 files=[]
 for n in names:
  if n.endswith(".py"):compile(new[n],str(NEW/n),"exec",dont_inherit=True,optimize=0)
  if n!="TRIGGER.json":
   reverse=new[n].decode()
   for e in reversed(edits[n]):
    need(reverse.count(e["after"])==e["count"],"entire reverse occurrence "+n);reverse=reverse.replace(e["after"],e["before"])
   need(reverse.encode()==old[n],"whole original control reverse "+n)
  oldf=functions(old[n].decode())if n.endswith(".py")else{}
  newf=functions(new[n].decode())if n.endswith(".py")else{}
  files.append({"name":n,"before":pin(old[n]),"after":save(n,new[n]),"before_text":old[n].decode(),"after_text":new[n].decode(),"exact_edits":edits[n],"whole_before_after_preserved":True,"changed_whole_function_names":sorted(k for k in oldf.keys()|newf.keys()if oldf.get(k)!=newf.get(k))})
 need(functions(new["COMMON.py"].decode())==functions(old["COMMON.py"].decode()),"all original shared predicates unchanged")
 need(functions(new["RUN_STAGE.py"].decode())==functions(old["RUN_STAGE.py"].decode()),"all original service stage algorithms unchanged")
 need(functions(new["CHECK_FINAL.py"].decode())==functions(old["CHECK_FINAL.py"].decode()),"all original final join predicates unchanged")
 need(functions(new["CHECK_PREFLIGHT.py"].decode())==functions(old["CHECK_PREFLIGHT.py"].decode()),"all original preflight and refusal controls unchanged")
 relation={"schema":"heptatorch.disp8-formal-v1-v2.complete-canonical-source-repair.v1","status":"PREPARED_NEW_FORMAL_V2_NO_NATIVE_EXECUTION","old_prefix":OLD_PREFIX,"new_prefix":NEW_PREFIX,"old_workflow":".github/workflows/heptatorch-disp8-e157-original17-65-paired-once-v1.yml","new_workflow":".github/workflows/heptatorch-disp8-e157-original17-65-paired-once-v2.yml","files":files,"complete_all_files_inverse":True,"original_bootstrap_controller_unchanged":True,"original17_native65_MACHINE64_paired_algorithms_unchanged":True,"all14_caps_and_original_resources_unchanged":True,"previous_actual_failure_preserved":trigger["previous_actual_attempt"],"new_formal_execution_started":False}
 rr=save("COMPLETE_FORMAL_V1_V2_REPAIR.json",enc(relation))
 result={"schema":"heptatorch.disp8-formal-v2.repair-construction.v1","status":"PASS_COMPLETE_NEW_CONTROL_CONSTRUCTION_ONLY","relation":rr,"files":len(files),"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"native_or_model_started":False}
 need(result["CPU_seconds"]<=10 and result["wall_seconds"]<=15,"original construction bounds")
 rh=save("REPAIR_CONSTRUCTION_REPORT.json",enc(result));signal.alarm(0);print(json.dumps({"status":result["status"],"report":rh,"relation":rr},sort_keys=True))
if __name__=="__main__":main()
