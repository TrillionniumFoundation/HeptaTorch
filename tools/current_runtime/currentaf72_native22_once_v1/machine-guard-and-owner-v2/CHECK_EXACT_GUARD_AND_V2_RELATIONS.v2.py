#!/usr/bin/env python3
"""Exact original artifact and pure v2 controls. No HIA/native/model execution."""
import argparse,ast,copy,hashlib,json,os,resource,signal,subprocess,sys,time,traceback,types,zipfile
from pathlib import Path
PREFIX="tools/current_runtime/currentaf72_native22_once_v1"
OLD='profile["source_counts"] == {"functions": 4483, "blocks": 44388, "instructions": 210013, "units_planned": 64}'
NEW='profile["source_counts"] == {"functions": 4524, "blocks": 44594, "instructions": 210300, "units_planned": 64}'
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole durable reread");return {"path":str(p),**pin(b),"git_blob_sha":git(b)}
def mod(name,path):
 raw=path.read_bytes();ast.parse(raw);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec"),m.__dict__);return m
def assignments(raw):
 out={}
 for n in ast.parse(raw).body:
  if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
   try:out[n.targets[0].id]=ast.literal_eval(n.value)
   except(ValueError,TypeError):pass
 return out
def guard(raw):
 matches=[n for n in ast.walk(ast.parse(raw))if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="need"and len(n.args)==2 and isinstance(n.args[1],ast.Constant)and n.args[1].value=="fixed isolated final candidate with absent historical origin and original14 limits"]
 need(len(matches)==1 and isinstance(matches[0].args[0],ast.BoolOp)and len(matches[0].args[0].values)==4,"one whole original four-part guard");return matches[0].args[0]
def evaluate(node,profile,entry,population,limits):
 return eval(compile(ast.Expression(node),"<exact-original-machine-guard>","eval"),{"__builtins__":{}},{"profile":profile,"E":types.SimpleNamespace(EXPECTED_PROFILE=entry),"EXPECTED_PROFILE":population,"EXPECTED_LIMITS":limits})
def restore(a,R):
 h=hashlib.sha256()
 with a.archive.open("rb")as f:
  st=os.fstat(f.fileno())
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b)
  end=os.fstat(f.fileno())
 keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
 need(st.st_size==119966031 and h.hexdigest()=="91dfacfa6330feca97a364aa8a9613ed2e0167fb8488bf97aa0e9f213f777429"and all(getattr(st,k)==getattr(end,k)for k in keys),"whole exact official failed archive stable")
 R["original_archive"]={"artifact_id":18397036082,"run_id":53126787313,"head":"40599bb23ad2c1f91b7902d57a74c1f87bbbf3ac","bytes":st.st_size,"sha256":h.hexdigest()}
 package=a.output/"inputs/package";parent=a.output/"inputs/parent";critical={};inputs=[]
 with zipfile.ZipFile(a.archive)as z:
  names=z.namelist();need(len(names)==len(set(names))==967,"whole original967 member inventory")
  wanted=[n for n in names if n.startswith("candidate-preparation/construct_af72/constructed/package/")];need(len(wanted)==113,"complete candidate113")
  for n in wanted:
   rel=n.split("/package/",1)[1];need(not Path(rel).is_absolute()and".."not in Path(rel).parts,"ordinary exact member");raw=z.read(n);inputs.append({"archive_member":n,**put(package/rel,raw)})
  for rel in("PROFILE.json","source82/tools/current_runtime/source/runtime.hepta"):
   n="candidate-preparation/construct_c9a/complete113/package/"+rel;raw=z.read(n);inputs.append({"archive_member":n,**put(parent/rel,raw)})
  for n in("candidate-preparation/formal/MACHINE64.py","candidate-preparation/formal/ENTRY.py","candidate-preparation/formal/CI.py","candidate-preparation/formal/SUPERVISED65.py","candidate-preparation/formal/COMPLETE_CONTROL_RELATION.json","machine/REPORT.json","machine/result/REPORT.json","native/result/REPORT.json","native/result/REQUEST.json","native/result/cold/build.json"):
   raw=z.read(n);critical[n]=raw;inputs.append({"archive_member":n,**put(a.output/"original"/n,raw)})
 R["original_members_read_full_CRC_EOF"]=len(inputs);put(a.output/"COMPLETE_INPUTS.json",enc(inputs));return package,parent,critical
def check_guard(a,R,package,critical):
 raw=(package/"PROFILE.json").read_bytes();profile=json.loads(raw);machine=critical["candidate-preparation/formal/MACHINE64.py"];entry=critical["candidate-preparation/formal/ENTRY.py"]
 need(pin(machine)=={"bytes":42183,"sha256":"0dae9425972a0379cba987da9cf49a42131d5637310759c86d722506a42d3060"}and pin(raw)=={"bytes":49916,"sha256":"cfa96ffb85b27d2a9b742e1f03d1fc440da114441f9a2f37b008e68d4b339c47"},"exact original failed controller and actual profile")
 A=assignments(machine);E=assignments(entry);g0=guard(machine);need(machine.decode().count(OLD)==1,"one old population")
 repaired=machine.decode().replace(OLD,NEW).encode();need(repaired.decode().replace(NEW,OLD).encode()==machine,"whole one-edit inverse");g1=guard(repaired)
 parts=[evaluate(n,profile,E["EXPECTED_PROFILE"],A["EXPECTED_PROFILE"],A["EXPECTED_LIMITS"])for n in g0.values];need(parts==[True,False,True,True],"population is the only failing clause")
 need(not evaluate(g0,profile,E["EXPECTED_PROFILE"],A["EXPECTED_PROFILE"],A["EXPECTED_LIMITS"])and evaluate(g1,profile,E["EXPECTED_PROFILE"],A["EXPECTED_PROFILE"],A["EXPECTED_LIMITS"]),"actual original refusal and repaired predicate")
 failures=[]
 def refuse(label,p,ep=None):
  try:accepted=evaluate(g1,p,ep if ep is not None else E["EXPECTED_PROFILE"],A["EXPECTED_PROFILE"],A["EXPECTED_LIMITS"])
  except(KeyError,TypeError):accepted=False
  need(not accepted,"strict refusal "+label);failures.append(label)
 for key in profile["source_counts"]:
  p=copy.deepcopy(profile);p["source_counts"][key]+=1;refuse("one-count-"+key,p)
 p=copy.deepcopy(profile);p["source_counts"]={"functions":4483,"blocks":44388,"instructions":210013,"units_planned":64};refuse("old4483-population",p)
 for n,value in enumerate([False,0,[],{},"historical-index"]):
  p=copy.deepcopy(profile);p["source_origin_index"]=value;refuse("non-None-origin-"+str(n),p)
 for key in profile["original14_limits"]:
  p=copy.deepcopy(profile);p["original14_limits"][key]+=1;refuse("one-original-limit-"+key,p)
 for key in("bytes","sha256"):
  ep=copy.deepcopy(E["EXPECTED_PROFILE"]);ep[key]=ep[key]+1 if key=="bytes"else"0"*64;refuse("wrong-entry-profile-"+key,profile,ep)
 for key in("source_counts","source_origin_index","original14_limits"):
  p=copy.deepcopy(profile);del p[key];refuse("missing-required-"+key,p)
 R["exact_guard"]={"old_actual_four_clauses":parts,"new_actual_four_clauses":[evaluate(n,profile,E["EXPECTED_PROFILE"],A["EXPECTED_PROFILE"],A["EXPECTED_LIMITS"])for n in g1.values],"strict_refusals":failures,"new_population":profile["source_counts"],"source_origin_index":profile["source_origin_index"],"all_original14_limits":A["EXPECTED_LIMITS"],"repaired_actual_body":put(a.output/"MACHINE64.actual53126787313.repaired.py",repaired)}
 failure=json.loads(critical["machine/result/REPORT.json"]);need(failure["units_decoded"]==0 and failure["status"]=="FAIL_DIAGNOSTIC_MACHINE_READBACK"and failure["error"]["text"]=="fixed isolated final candidate with absent historical origin and original14 limits","original failure preserved")
 selected=[n for n in ast.parse(machine).body if isinstance(n,ast.FunctionDef)and n.name in("need","successful_ci65","checked_children","checked_build")];need(len(selected)==4,"whole original native binding functions")
 ns={k:A[k]for k in("REPORT_SCHEMA","ORIGIN","BUILD_POLICY")};exec(compile(ast.Module(body=selected,type_ignores=[]),"<original-native-bindings>","exec"),ns)
 S=json.loads(critical["native/result/REPORT.json"]);J=json.loads(critical["native/result/cold/build.json"]);ns["successful_ci65"](S);ns["checked_build"](J,S,A["EXPECTED_LIMITS"],A["EXPECTED_COUNTS"]);ns["checked_children"](S["children"],Path(S["build"]["path"]).parent)
 R["original_native65_pure_bindings"]={"processes":len(J["processes"]),"units":len(J["units"]),"source_counts":S["source_counts"],"PASS":True,"new_native_execution":False}

def check_formal(a,R,package,parent):
 controls=a.output/"controls";controls.mkdir()
 for p in (a.baseline/PREFIX).glob("*.py"):put(controls/p.name,p.read_bytes())
 for p in (a.candidate/PREFIX).glob("*.py"):put(controls/p.name,p.read_bytes())
 for name in("LOCAL_AF72_PROFILE.json","LOCAL_C9A_PROFILE.json"):put(controls/"dependencies"/name,(a.baseline/PREFIX/"dependencies"/name).read_bytes())
 F0=mod("_actual_v1_formal",controls/"DERIVE_FORMAL_CONTROLS.py");F1=mod("_actual_v2_formal",controls/"DERIVE_FORMAL_CONTROLS.v2.py")
 out0,proof0=F0.generate(a.repo,a.head,package,a.output/"formal-comparison",parent);out1,proof1=F1.generate(a.repo,a.head,package,a.output/"formal-comparison",parent)
 need(set(out0)==set(out1),"entire same generated controls")
 need(out1["MACHINE64.py"]==out0["MACHINE64.py"].replace(OLD.encode(),NEW.encode()),"exact generated machine sole count fix")
 changed=[];oldpin=pin(out0["MACHINE64.py"]);newpin=pin(out1["MACHINE64.py"])
 oldtuple='('+str(oldpin["bytes"])+', "'+oldpin["sha256"]+'")';newtuple='('+str(newpin["bytes"])+', "'+newpin["sha256"]+'")'
 for name in out0:
  if name in("CI.py","CI_NATIVE22_RESOURCES.py"):need(out0[name].count(oldtuple.encode())==1 and out0[name].replace(oldtuple.encode(),newtuple.encode())==out1[name],"only downstream machine full pin "+name)
  elif name!="MACHINE64.py":need(out0[name]==out1[name],"every other generated control unchanged "+name)
  if out0[name]!=out1[name]:changed.append(name)
  put(a.output/"generated-old"/name,out0[name]);put(a.output/"generated-new"/name,out1[name]);ast.parse(out1[name],filename=name)
 put(a.output/"COMPLETE_FORMAL_RELATION_OLD.json",enc(proof0));put(a.output/"COMPLETE_FORMAL_RELATION_NEW.json",enc(proof1))
 R["actual_complete113_formal_regeneration"]={"changed_controls":changed,"all112_nonprofile_files_fixed":len(proof1["all112_nonprofile_files_fixed"]),"full_parent_profile_and_provenance_validated":True,"original_source_VM_executed":False};return controls

def check_owner_and_deadline(a,R,controls):
 U=mod("_actual_v2_owner_auditor",controls/"AUDIT_NATIVE22_OUTPUT.v2.py");ep={"pointer":4096,"length":4,"live":1};U.continuous_owner(ep,b"data",dict(ep),b"data");refusals=[]
 changes=[("changed-raw",dict(ep),b"date"),("swapped-before",dict(ep),b"old!"),("pointer",{**ep,"pointer":4104},b"data"),("length",{**ep,"length":5},b"data"),("live",{**ep,"live":0},b"data"),("live-bool",{**ep,"live":True},b"data"),("pointer-float",{**ep,"pointer":4096.0},b"data")]
 for label,right,raw in changes:
  try:U.continuous_owner(ep,b"data",right,raw)
  except (AssertionError,ValueError):refusals.append(label)
  else:raise AssertionError("wrong adjacent Owner accepted: "+label)
 R["adjacent_Owner_synthetic_refusals"]={"positive":1,"refused":refusals,"actual_native_Owner_execution":False}
 def final_read_nodes(raw):
  mainnode=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=="main")
  for node in ast.walk(mainnode):
   if isinstance(node,ast.Try):
    for k,n in enumerate(node.body):
     if isinstance(n,ast.For)and ast.unparse(n.iter)=="watched.values()":return node.body[k:k+2]
  raise AssertionError("whole final input reread block")
 newnodes=final_read_nodes((controls/"RUN_NATIVE22_STAGE.v2.py").read_bytes());oldnodes=final_read_nodes((controls/"RUN_NATIVE22_STAGE.py").read_bytes())[:1]
 need(len(newnodes)==2 and isinstance(newnodes[1],ast.Expr)and"after every complete input reread"in ast.unparse(newnodes[1]),"new deadline follows complete reread")
 rows=[]
 for label,nodes,end,accept in[("old-late-reread-gap",oldnodes,1800.01,True),("new-late-reread-rejected",newnodes,1800.01,False),("new-before-deadline",newnodes,1799.99,True),("new-exact-deadline",newnodes,1800.0,True)]:
  clock=[1799.0];done=[]
  def same(row):done.append(row);clock[0]=end
  ns={"watched":{"original":1},"deadline":1800.0,"C":types.SimpleNamespace(same=same,need=need),"time":types.SimpleNamespace(monotonic=lambda:clock[0])};accepted=True
  try:exec(compile(ast.Module(body=nodes,type_ignores=[]),"<exact-final-source-block>","exec"),ns)
  except AssertionError:accepted=False
  need(accepted==accept and done==[1],"complete-reread deadline fixture "+label);rows.append({"name":label,"accepted":accepted,"end":end,"synthetic_clock":True})
 R["exact_final_input_reread_deadline_fixtures"]=rows

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("archive","baseline","candidate","repo","output"):ap.add_argument("--"+k,type=Path,required=True)
 ap.add_argument("--head",required=True);a=ap.parse_args();need(not a.output.exists(),"new independent source review");a.output.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("original small15-second source review")));signal.alarm(15)
 start=time.monotonic();cpu=time.process_time();R={"status":"FAIL","source_VM_executed":False,"HIA_compiler_or_linker_executed":False,"native_image_executed":False,"cgroup_resource_qualification":False,"old_CI_result_changed":False,"new_CI_started":False}
 try:
  package,parent,critical=restore(a,R);check_guard(a,R,package,critical);controls=check_formal(a,R,package,parent);check_owner_and_deadline(a,R,controls)
  workflow=json.loads((a.candidate/".github/workflows/heptatorch-af72-original65-native22-once-v2.yml").read_bytes());bash=[]
  for step in workflow["jobs"]["cold-build"]["steps"]:
   if"run"in step:
    x=subprocess.run(["/bin/bash","-n"],input=step["run"].encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=2);need(x.returncode==0 and not x.stdout and not x.stderr,"whole Bash source syntax "+step["name"]);bash.append(step["name"])
  R["complete_Bash_syntax_only"]=bash;R.update(status="PASS_EXACT_ACTUAL_MACHINE_REFUSAL_AND_COMPLETE_V2_SOURCE_RELATIONS",qualification_inherited=False,source_origin_and_all14_limits_removed_or_widened=False)
 except BaseException:R["error"]=traceback.format_exc()
 finally:
  signal.alarm(0);R.update(elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu,RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
  if R["elapsed_seconds"]>15 or R["CPU_seconds"]>10:R["status"]="FAIL_OBSERVED_SMALL_SOURCE_REVIEW_RESOURCE_BOUND"
  row=put(a.output/"REPORT.json",enc(R));print(json.dumps({"status":R["status"],"report":row,"error":R.get("error")},sort_keys=True),flush=True)
 return int(not R["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())

