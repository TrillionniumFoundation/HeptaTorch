"""Prepare and check the isolated final candidate native adapters.

No compiler, linker, candidate application or Torch execution is performed.
The existing production adapters and historical source-origin gate are untouched.
"""
import argparse,ast,copy,hashlib,json,os,re,resource,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path
PROFILE={"bytes":22499,"sha256":"87679e70c5d752d5c08976552c3bf07fd004124e7e99050c2ddccf6da834c240"}
DERIVATION={"bytes":174070,"sha256":"d1c13c761222603d689fc89e99791295a961c09a923cd9be715d26656048c3da"}
DRIVER_DERIVATION={"bytes":149965,"sha256":"8f526f56e2e5bec9852d825eb13343348a5b0e4d2a74174eaca5f19ac6143b6e"}
COUNTS={"functions":4483,"blocks":44388,"instructions":210013,"external_calls":26550,"unit_count":64}
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
INSPECTOR={"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"}
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def parse(b):
 def unique(rows):
  d={}
  for k,v in rows:need(k not in d,"duplicate JSON field");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=unique)
def ident(row):return {k:row[k] for k in ("bytes","sha256")}
def version(s):return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p,want=None):
 p=Path(p).absolute();need(not any(x.is_symlink() for x in (p,*p.parents)),"ordinary complete input path")
 with p.open("rb") as handle:
  before=os.fstat(handle.fileno());need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"single-link ordinary input")
  b=handle.read();after=os.fstat(handle.fileno())
 need(version(before)==version(after)==version(p.lstat()) and len(b)==before.st_size,"whole stable input")
 if want is not None:
  need(pin(b)==ident(want),"complete fixed input "+str(p))
  if "git_blob_sha" in want:need(git(b)==want["git_blob_sha"],"complete fixed Git blob "+str(p))
 row={"path":str(p),**pin(b),"git_blob_sha":git(b),"version":list(version(after))}
 if str(p) in WATCH:need(WATCH[str(p)]==row,"unchanged complete physical input")
 else:WATCH[str(p)]=row
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as handle:handle.write(b);handle.flush();os.fsync(handle.fileno())
 need(p.read_bytes()==b,"whole output readback")
def same_head(repo,head,p,b):
 relative=p.absolute().relative_to(repo).as_posix()
 actual=subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"cat-file","blob",head+":"+relative],timeout=10)
 need(actual==b,"whole same-head control "+relative)
def defs(b):
 t=b.decode();tree=ast.parse(t)
 return {n.name:ast.get_source_segment(t,n) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def assignment(b,name):
 tree=ast.parse(b)
 matches=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
 need(len(matches)==1,"one exact assignment "+name)
 return ast.literal_eval(matches[0].value)
def inverse(after,steps):
 for row in reversed(steps):
  old=row["before_utf8"].encode();new=row["after_utf8"].encode();at=row["offset"]
  need(pin(after)==ident(row["after"]) and git(after)==row["after"]["git_blob_sha"],"whole inverse after identity")
  need(after[at:at+len(new)]==new,"complete inverse edit bytes")
  after=after[:at]+old+after[at+len(new):]
  need(pin(after)==ident(row["before"]) and git(after)==row["before"]["git_blob_sha"],"whole inverse before identity")
 return after
def gate_expression(raw):
 text=raw.decode();tree=ast.parse(text);matches=[]
 for node in ast.walk(tree):
  if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="need" and node.args:
   value=ast.get_source_segment(text,node.args[0])
   if value and 'profile["source_counts"]' in value and 'profile["source_origin_index"]' in value and "E.EXPECTED_PROFILE" in value:matches.append(node.args[0])
 need(len(matches)==1 and isinstance(matches[0],ast.BoolOp) and isinstance(matches[0].op,ast.And) and len(matches[0].values)==4,"all four original entry conjuncts retained")
 return matches[0]
def eval_condition(expr,profile,entry_pin,expected):
 ns={"profile":profile,"E":types.SimpleNamespace(EXPECTED_PROFILE=entry_pin),"EXPECTED_PROFILE":expected,"EXPECTED_LIMITS":LIMITS}
 return eval(compile(ast.Expression(expr),"<complete-original-machine-entry-condition>","eval"),{"__builtins__":{}},ns)
def check_gate(raw,profile):
 expression=gate_expression(raw)
 positives=[eval_condition(node,profile,PROFILE,PROFILE) for node in expression.values]
 need(positives==[True]*4 and eval_condition(expression,profile,PROFILE,PROFILE) is True,"actual complete new profile passes all four exact conjuncts")
 rejected=[]
 def reject(name,p,ep=PROFILE,expected=PROFILE):
  try:value=eval_condition(expression,p,ep,expected)
  except (KeyError,TypeError,ValueError) as error:rejected.append({"name":name,"status":"REJECTED","error":str(error)});return
  need(value is False,"negative profile unexpectedly admitted "+name);rejected.append({"name":name,"status":"REJECTED_FALSE"})
 bad=dict(PROFILE);bad["bytes"]+=1;reject("wrong_entry_profile_pin",profile,bad)
 bad=dict(PROFILE);bad["sha256"]="0"*64;reject("wrong_fixed_profile_pin",profile,PROFILE,bad)
 for field in ("functions","blocks","instructions","units_planned"):
  bad=copy.deepcopy(profile);bad["source_counts"][field]+=1;reject("wrong_current_count_"+field,bad)
 for name,origin in (("old_production_origin",{"bytes":23305,"sha256":"75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb"}),("other_origin",{})):
  bad=copy.deepcopy(profile);bad["source_origin_index"]=origin;reject(name,bad)
 bad=copy.deepcopy(profile);del bad["source_origin_index"];reject("missing_origin_key",bad)
 for field in sorted(LIMITS):
  bad=copy.deepcopy(profile);bad["original14_limits"][field]+=1;reject("changed_original_limit_"+field,bad)
 need(len(rejected)==23,"all twenty-three exact binding/limit negatives")
 return {"positive_conjuncts":positives,"negative_controls":rejected,"original_four_conjuncts_preserved":True,"source_origin_admitted_value":None,"original_production_source_origin_admission":False}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--repo",type=Path,required=True);ap.add_argument("--head",required=True);ap.add_argument("--package",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(180)
 repo=a.repo.resolve();package=a.package.absolute();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic();code=1
 report={"schema":"heptatorch.final-candidate.native-binding-preflight.v1","status":"RUNNING","native_dispatched":False,"new_image":None,"fresh65_qualification":None,"machine64_qualification":None,"original3043_qualification":None,"original_production_source_origin_admission":False,"source_origin_scope":"isolated fixed final candidate","head":a.head,"resources":{"cpu_seconds":120,"wall_seconds":180,"address_space_bytes":2147483648}}
 try:
  need(re.fullmatch(r"[a-f0-9]{40}",a.head) is not None,"complete head identity")
  need(subprocess.check_output(["git","--no-replace-objects","-C",str(repo),"rev-parse","HEAD"],timeout=10).decode().strip()==a.head,"actual checked-out head")
  self_path=Path(__file__).resolve();self_raw=read(self_path);same_head(repo,a.head,self_path,self_raw)
  dpath=self_path.with_name("COMPLETE_THREE_CONTROLLER_DERIVATIONS.json");d_raw=read(dpath,DERIVATION);same_head(repo,a.head,dpath,d_raw);d=parse(d_raw)
  need(d["schema"]=="heptatorch.final-candidate.original-fresh65-machine64.complete-controller-derivations.v1" and len(d["files"])==3,"all three complete controller derivations")
  current={};previous={};relations=[]
  for row in d["files"]:
   name=row["name"];path=repo/row["path"];raw=read(path,row["after"]);same_head(repo,a.head,path,raw)
   before=row["before"]["whole_utf8"].encode();after=row["after"]["whole_utf8"].encode()
   need(raw==after and pin(before)==ident(row["before"]) and git(before)==row["before"]["git_blob_sha"],"entire old and new controller bytes")
   need(inverse(after,row["steps"])==before,"all steps restore the entire unchanged original")
   for value in (before,after):compile(ast.parse(value),str(path),"exec",dont_inherit=True,optimize=0)
   old_defs,new_defs=defs(before),defs(after);need(set(old_defs)==set(new_defs),"all original controller functions retained")
   changed=sorted(n for n in old_defs if old_defs[n]!=new_defs[n])
   if name=="machine":
    need(changed==["checked_build"],"only machine source-count literal changes within a function")
    needle='J["complete_core_bodies_matched"] == 4483'
    need(new_defs["checked_build"].count(needle)==1 and new_defs["checked_build"].replace(needle,'J["complete_core_bodies_matched"] == 4470',1)==old_defs["checked_build"],"entire original checked_build algorithm except exact new core population")
   else:need(changed==[],"all original entry and fresh65 functions byte-identical")
   current[name]=raw;previous[name]=before;relations.append({"name":name,"path":row["path"],"before":ident(row["before"]),"after":pin(raw),"whole_forward_and_inverse":True,"steps":len(row["steps"]),"changed_functions":changed})
  need(sum(r["steps"] for r in relations)==17,"all seventeen declared edits")
  need(assignment(current["entry"],"EXPECTED_PROFILE")==PROFILE and assignment(current["machine"],"EXPECTED_PROFILE")==PROFILE,"exact final profile identities")
  need(assignment(current["supervisor"],"EXPECTED_ENTRY")==pin(current["entry"])==assignment(current["machine"],"EXPECTED_ENTRY"),"all entry bindings")
  need(assignment(current["machine"],"EXPECTED_SUPERVISOR")==pin(current["supervisor"]),"complete actual supervisor binding")
  need(assignment(current["machine"],"EXPECTED_COUNTS")==COUNTS and assignment(current["machine"],"EXPECTED_LIMITS")==LIMITS,"exact complete counts and all14 caps")
  need(assignment(current["machine"],"BUILD_POLICY")=={"authority":"external-systemd-driver","memory_max_bytes":4294967296,"timeout_seconds":600,"nice":0,"cpu_quota":None},"unchanged original native resource policy")
  header_start=current["supervisor"].index(b"def fresh_image_stack(");header_end=current["supervisor"].index(b"\nassert sys.flags.isolated",header_start)
  need(pin(current["supervisor"][header_start:header_end])=={"bytes":4475,"sha256":"fa2b8e21b81d1d6d7845a51dcb2e6cb25c1bb8064aba5995f8cae1f91b711259"},"entire original startup/header verifier")
  ddpath=self_path.with_name("COMPLETE_DIAGNOSTIC_DRIVER_INVERSE.json");ddraw=read(ddpath,DRIVER_DERIVATION);same_head(repo,a.head,ddpath,ddraw);dd=parse(ddraw)
  driver_path=repo/"tools/current_runtime/current110_final_scalar_bulk_shared_v1_ci.py";driver=read(driver_path,dd["after"]);same_head(repo,a.head,driver_path,driver)
  need(dd["schema"]=="heptatorch.final-candidate.original-ci-driver.complete-inverse.v1" and len(dd["steps"])==14,"all fourteen original driver edits")
  need(driver==dd["after"]["whole_utf8"].encode() and inverse(driver,dd["steps"])==dd["before"]["whole_utf8"].encode(),"whole original driver restored")
  old_driver_defs,new_driver_defs=defs(dd["before"]["whole_utf8"].encode()),defs(driver)
  need(set(old_driver_defs)==set(new_driver_defs) and all(old_driver_defs[n]==new_driver_defs[n] for n in old_driver_defs if n!="main"),"all original cgroup, same-head and machine readback helper functions unchanged")
  old_choices='choices=("source", "toolchain", "native", "machine", "api112", "copy112", "fixed208", "sgd-lifecycle", "original3043-matching", "original3043-canonical")'
  new_choices='choices=("source", "toolchain", "native", "machine")'
  new_main=new_driver_defs["main"];need(new_main.count(new_choices)==1 and new_main.count('root / "runtime/current110_final_scalar_bulk_shared_v1"')==7,"only explicit four diagnostic choices and seven exact package paths")
  old_main=new_main.replace(new_choices,old_choices,1).replace('root / "runtime/current110_final_scalar_bulk_shared_v1"','root / "runtime/current110_capacity_souget_physical_u8_bulk_io"')
  need(old_main==old_driver_defs["main"],"entire original main except closed diagnostic scope and package locators")
  need(assignment(driver,"ENTRY")=="tools/current_runtime/current110_final_scalar_bulk_shared_v1.py" and assignment(driver,"ENTRY_PIN")==(pin(current["entry"])["bytes"],pin(current["entry"])["sha256"]),"same-head driver entry pin")
  need(assignment(driver,"PROFILE")=="runtime/current110_final_scalar_bulk_shared_v1/PROFILE.json" and assignment(driver,"PROFILE_PIN")==(PROFILE["bytes"],PROFILE["sha256"]),"same-head driver complete profile pin")
  need(assignment(driver,"MACHINE")=="tools/current_runtime/current110_final_scalar_bulk_shared_v1_machine64.py" and assignment(driver,"MACHINE_PIN")==(pin(current["machine"])["bytes"],pin(current["machine"])["sha256"]),"same-head driver complete machine pin")
  compile(ast.parse(driver),str(driver_path),"exec",dont_inherit=True,optimize=0)
  driver_relation={"path":str(driver_path),"before":ident(dd["before"]),"after":pin(driver),"complete_inverse":True,"steps":14,"allowed_stages":["source","toolchain","native","machine"],"all_non_main_functions_byte_identical":True,"new_numerical_stages_admitted":False}
  profile_raw=read(package/"PROFILE.json",PROFILE);profile=parse(profile_raw)
  need(profile["source_origin_index"] is None and profile["source_counts"]=={"functions":4483,"blocks":44388,"instructions":210013,"units_planned":64} and profile["original14_limits"]==LIMITS,"entire actual fixed candidate source metadata")
  gate=check_gate(current["machine"],profile)
  source_path=package/"source82/tools/stack_budget/inspect_stack.py";target=package/profile["stack_inspector"]["path"]
  need(profile["stack_inspector"]=={"path":"tools/stack_budget/inspect_stack.py",**INSPECTOR} and profile["stack_inspector"]["path"] not in profile["files"],"same fixed separate original inspector")
  source=read(source_path,INSPECTOR)
  existed=target.exists()
  if not existed:
   target.parent.mkdir(parents=True,exist_ok=True)
   with target.open("xb") as handle:handle.write(source);handle.flush();os.fsync(handle.fileno())
  need(read(target,INSPECTOR)==source,"active inspector exact copied original bytes")
  inspector={"source":str(source_path),"target":str(target),**INSPECTOR,"already_present":existed,"new_regular_single_link_copy":not existed,"original_source_bytes_modified":False}
  E=types.ModuleType("_fixed_isolated_final_candidate_entry");E.__file__=str(repo/"tools/current_runtime/current110_final_scalar_bulk_shared_v1.py")
  exec(compile(current["entry"],E.__file__,"exec",dont_inherit=True,optimize=0),E.__dict__)
  context=E.load(package);result=E.check(context);E.recheck(context)
  need(result["status"]=="PASS_COMPLETE110_SOURCE_ONLY" and result["all_inputs_unchanged"] is True and result["source_files"]==110 and result["native_tools_executed"] is False,"complete original entry source check")
  need(len(context["data"])==113 and len(context["rows"])==112,"complete source110 plus two active helpers and PROFILE")
  members=[{"path":n,**pin(b),"git_blob_sha":git(b)} for n,b in sorted(context["data"].items())]
  put(out/"COMPLETE113_ACTIVE_PACKAGE_BINDING.json",enc({"schema":"heptatorch.final-candidate.complete113-active-package.v1","profile":PROFILE,"source_files":110,"logical_files":113,"members":members,"active_inspector":inspector,"all_inputs_unchanged":True,"native_dispatched":False}))
  for row in list(WATCH.values()):read(Path(row["path"]),row)
  report.update(status="PASS_EXACT_THREE_DERIVATIONS_113_ACTIVE_SOURCE_AND_ENTRY_CONTROLS",controller_derivations=relations,controller_inverses=DERIVATION,driver_derivation=driver_relation,driver_inverse=DRIVER_DERIVATION,final_profile=PROFILE,source_result=result,entry_gate=gate,active_inspector=inspector,logical_files=113,source_files=110,source_counts=profile["source_counts"],all14_limits=LIMITS,source110_and_all113_package_inputs_unchanged=True,all_complete_source_reader_checks=True,all_machine_algorithms_preserved=True,actual_image_required_via_complete_new_65_report=True,expected_native_image_identity=None)
  code=0
 except BaseException as error:report.update(status="FAIL_COMPLETE_RETAINED_NATIVE_BINDING_PREFLIGHT",error={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()})
 finally:
  report["elapsed_seconds"]=time.monotonic()-started;report["complete_inputs"]=list(WATCH.values());raw=enc(report);put(out/"REPORT.json",raw);print(json.dumps({"status":report["status"],"report":pin(raw),"elapsed_seconds":report["elapsed_seconds"],"native_dispatched":False},sort_keys=True));signal.alarm(0)
 return code
if __name__=="__main__":sys.exit(main())
