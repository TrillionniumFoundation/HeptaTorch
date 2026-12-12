#!/usr/bin/env python3
"""Create-only is_set_to1317 admission and complete unchanged original144 qualification."""
from pathlib import Path
import ast,copy,hashlib,importlib.util,json,stat,sys,time,traceback,types
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=B/"is-contiguous-memory-formats1317/qualification-source-v1"
Q=T/"tensor_is_contiguous_memory_format_qualification1317_v1"
PAYLOAD=B/"continuation-inputs/is-contiguous1317-qualified-source-v1-payload.json"
PAYLOAD_SHA="3790ee9b85610c47b33d48ba6925c3feac576682fa9e36147c5f596501aaffea"
S=B/"is-set-to1317-draft-v1/source-v1";COLD=S.parent/"native-build-v1"
WATCH={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"complete immutable file "+str(path))
 need(pin is None or sha(raw)==pin,"complete pinned input "+str(path))
 need(str(path)not in WATCH or WATCH[str(path)]["sha256"]==sha(raw),"no changed input")
 WATCH[str(path)]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 return raw
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 need(path.read_bytes()==raw,"complete created file")
 return dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
def dump(path,x):return write(path,enc(x))
def load(path,pin,name):
 raw=read(path,pin);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def functions(raw):
 text=raw.decode();tree=ast.parse(text);out={}
 for n in tree.body:
  if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
   need(n.name not in out,"unique Python top-level");out[n.name]=ast.get_source_segment(text,n)
 return out
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated source preparation")
 O.mkdir(parents=True,exist_ok=False);Q.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 payload=json.loads(read(PAYLOAD,PAYLOAD_SHA));read(Path(__file__).resolve())
 original=read(payload["old_qualifier_path"],payload["old_qualifier_sha256"]);old_contract_raw=read(payload["old_contract_path"],payload["old_contract_sha256"])
 need(original==payload["old_qualifier"].encode()and old_contract_raw==payload["old_contract"].encode(),"all original complete source bytes")
 current=original
 for edit in payload["edits"]:
  before,after=edit["before"].encode(),edit["after"].encode();need(current.count(before)==edit["count"],"exact complete source edit count "+edit["role"]);current=current.replace(before,after,edit["count"])
 need(sha(current)==payload["derived_sha256"],"exact full derived source")
 restored=current
 for edit in reversed(payload["edits"]):
  before,after=edit["before"].encode(),edit["after"].encode();need(restored.count(after)==edit["count"],"exact whole inverse count");restored=restored.replace(after,before,edit["count"])
 need(restored==original,"entire old qualifier byte inverse")
 compile(current,str(Q/"qualify.py"),"exec",dont_inherit=True,optimize=0)
 old,new=functions(original),functions(current)
 need(set(new)-set(old)=={"previous_admission"}and not(set(old)-set(new)),"only one immediate previous source custody helper added")
 changed={n for n in old if old[n]!=new[n]}
 need(changed=={"binding","combined_proof","admission","main"},"only explicit source binding and report identities changed")
 unchanged=sorted(n for n in old if old[n]==new[n])
 for n in ["API","read","terminal","wrapped_authority","create_input","run_case","run_controls","capture_tensor","run_worker","initialize","final_counts"]:
  need(n in unchanged,"entire original complete comparator/Owner/loop "+n)
 need(new["main"].replace("IS_CONTIGUOUS1317","IS_CONTIGUOUS1313").replace("functions=1317","functions=1313")==old["main"],"entire main semantic byte inverse except explicit report identity")
 qualifier=write(Q/"qualify.py",current)
 ancestor_path=Path(payload["old_qualifier_path"]).parent/"framework-derivation.json"
 ancestor_raw=read(ancestor_path,"2e144a8ae5456e57abd0b5db47fe9f6fccc18df1582d079c24025a38da858c59");ancestor=json.loads(ancestor_raw)
 recovered=original
 for edit in reversed(ancestor["edits"]):
  before,after=edit["before"].encode(),edit["after"].encode();need(recovered.count(after)==1,"original ancestor literal inverse");recovered=recovered.replace(after,before,1)
 need(recovered==ancestor["complete_original_qualifier"].encode()==read(ancestor["original_path"],ancestor["original_sha256"]),"whole original1304 qualifier inverse independently rechecked")
 derivation=dict(schema="heptatorch.is-contiguous1317.complete-qualifier-inverse.v1",original_path=payload["old_qualifier_path"],original_sha256=sha(original),derived_sha256=sha(current),complete_original_qualifier=original.decode(),complete_original_contract=old_contract_raw.decode(),edits=payload["edits"],whole_original_byte_inverse=True,previous_framework_derivation_path=str(ancestor_path),previous_framework_derivation_sha256=sha(ancestor_raw),whole_original1304_inverse_rechecked=True,unchanged_complete_functions=unchanged,changed_functions=sorted(changed),new_binding_helpers=sorted(set(new)-set(old)),fixture_semantic_change=False,reference_rows_changed=False,comparison_predicates_changed=False,original_case_queries_and_worker_loops_changed=False,native_qualification_transferred=False)
 dr=dump(Q/"framework-derivation.json",derivation)
 contract=json.loads(old_contract_raw)
 contract.update(schema="heptatorch.is-contiguous1317.native-query-qualification.v1",source_sha256="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79",functions=1317,native_sha256="f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71",build_sha256="a01be4e4f363e06a54d8259d11795fb482412f5c5e76be1f5c1183d04dc5fe46",qualifier_sha256=sha(current),framework_derivation_sha256=dr["sha256"],previous_qualifier_sha256=sha(original),previous_contract_sha256=sha(old_contract_raw),previous_functions=1313,previous_source_sha256="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce",previous_framework_derivation_sha256=sha(ancestor_raw),whole_original_byte_inverse=True,old_failure_preserved=True,source_controls_coverage="All original42 source refusals and two fixture sequences preserved;14 new immediate-source refusal controls. All original numerical, physical and packet controls unchanged.")
 pins=contract["pinned_inputs"]
 additions={
 str(S/"project.py"):"1eb2a4ba3cf9bd12b00b0b62d81024a056dcf3d732981059b11d7a6f6e733a26",
 str(S/"source-contract.json"):"69c21c550daea48992031e55479f1cb931b426a302b93ec226a253ea35e0503a",
 str(S/"aggregate.hepta"):contract["source_sha256"],
 str(S/"actual-authority-raw-v1.json"):"9e7131c5beabc0a5c726b1f43e77cf5caf8e136303aacaaf61553f07ff079381",
 str(S/"report.json"):"ff0d7e8071a63ea7788ce2c5da7768a3e96754b016da162391701f2207f91528",
 str(COLD/"actual-authority-raw-v1.json"):"e8d9abd6e78777c6c0de0adde6d561279fabe5cc125bb9bf7e12772862e21e73",
 str(COLD/"report.json"):"0a77a896fd41967580af65c2942c83f3e5270cfaa33ed23b7ad94c879492c777",
 str(Q/"framework-derivation.json"):dr["sha256"],
 payload["old_qualifier_path"]:sha(original),payload["old_contract_path"]:sha(old_contract_raw)}
 for path,h in additions.items():
  need(path not in pins or pins[path]==h,"no replacement of old pinned inputs");pins[path]=h
 cr=dump(Q/"input-contract.json",contract);q=load(Q/"qualify.py",sha(current),"is_set_to1317_original144_gate")
 rows,ctx,half,metadata=q.admission(O/"source-admission",cr["sha256"])
 need(len(rows)==2730 and len({r["spec"]["index"]for r in rows})==2730,"all original cases")
 results=[]
 def rejected(label,call):
  try:call()
  except (AssertionError,ValueError,KeyError,TypeError):results.append(dict(label=label,rejected=True));return
  raise AssertionError("bad source accepted "+label)
 for key,value in [("source_sha256","0"*64),("functions",1304),("functions",True),("native_sha256","0"*64),("build_sha256","0"*64),("source_cases",2729),("query_calls",5459),("model_qualification_transferred",True),("model_qualification_transferred",0),("original_session_timeout_seconds",121),("outer_actual_timeout_seconds",7201),("pure_replay_native_launch",True)]:
  obj=copy.deepcopy(contract);obj[key]=value;rejected("binding/"+key+"/"+repr(value),lambda obj=obj:q.binding(obj))
 proof=json.loads(read(O/"source-admission/admission.json"))["source_inverse"]
 for key,value in [("source_sha256","0"*64),("functions",1304),("functions",True),("source_contract_sha256","0"*64),("whole_original_parent_byte_inverse",False),("whole_typed_parent_byte_inverse",False),("all_kernel_complete_bytes_preserved",False),("native_qualification_transferred",True),("native_qualification_transferred",0),("full_upstream_contract_qualified",True),("parent_source_sha256","0"*64),("typed_parent_source_sha256","0"*64),("changed",["command"])]:
  obj=copy.deepcopy(proof);obj[key]=value;rejected("proof/"+key,lambda obj=obj:q.combined_proof(obj))
 for role in ("missing","reordered","not-exact","different-original144"):
  obj=copy.deepcopy(proof);rr=obj["all_three_independent_candidates_reconstructed"]
  if role=="missing":rr.pop()
  elif role=="reordered":rr.reverse()
  elif role=="not-exact":rr[1]["exact"]=False
  else:rr[1]["sha256"]="0"*64
  rejected("proof/"+role,lambda obj=obj:q.combined_proof(obj))
 raw=read(COLD/"actual-authority-raw-v1.json",additions[str(COLD/"actual-authority-raw-v1.json")])
 for role in ("bad-job","failed","nonzero","undurable","incomplete","timeout","cancel","wrong-output-job","short-output","missing-eof","changed-text","unsynced","truncated"):
  obj=json.loads(raw)
  def event(key):return json.loads(obj[key]["content"][0]["text"])
  st,out=event("status"),event("output")
  if role=="bad-job":st["job_id"]="wrong"
  elif role=="failed":st["state"]="failed"
  elif role=="nonzero":st["exit_code"]=1
  elif role=="undurable":st["output_durable"]=False
  elif role=="incomplete":st["output_complete"]=False
  elif role=="timeout":st["timed_out"]=True
  elif role=="cancel":st["cancelled"]=True
  elif role=="wrong-output-job":out["job_id"]="wrong"
  elif role=="short-output":out["stdout"]["next_offset"]-=1
  elif role=="missing-eof":out["stdout"]["eof"]=False
  elif role=="changed-text":out["stdout"]["text"]+="x"
  elif role=="unsynced":st["log_synced"]["stdout"]=False
  elif role=="truncated":st["log_truncated"]["stdout"]=True
  obj["status"]["content"][0]["text"]=json.dumps(st);obj["output"]["content"][0]["text"]=json.dumps(out)
  rejected("authority/"+role,lambda obj=obj:q.wrapped_authority(enc(obj),"1a267e30b09-10ced-b554"))
 # Exercise only the frozen fixture's Python call sequence with explicit inert IO; this is not HIA/native credit.
 class Prod:
  def create(self,w,n,dtype,shape,raw,requires):n.events.append(("create",dtype,shape,raw.hex(),requires));return 10
 class Old:
  def view_packet(self,w,root,shape,strides,offset):return(111,root,shape,strides,offset)
 class N:
  def __init__(self):self.events=[]
  def run(self,commands):self.events.extend(commands);return[dict(value=20)]
  def one(self,*cmd):
   self.events.append(cmd)
   if cmd[0]==19:return dict(value=30)
   if cmd[0]==90:return dict(value=cmd[1])
   return dict(value=0)
 fixture=[]
 for requires in (False,True):
  spec=dict(physical_hex="0000803f"*6,width=4,dtype=0,shape=[2,3],strides=[1,2],offset=0,requires_grad=requires)
  n=N();result=q.create_input(n,dict(prod=Prod(),old=Old(),wire=None),spec)
  expected=[("create",0,[6],spec["physical_hex"],0),(111,10,[2,3],[1,2],0),(19,20),(41,20)]+([(90,30,1)]if requires else [])
  need(result==(10,30)and n.events==expected,"complete real detach fixture sequence")
  fixture.append(dict(requires_grad=requires,events=n.events,fixture_only_python_call_sequence=True))
 need(len(results)==42,"all original planned new source refusal controls")
 inherited_refusals=len(results)
 for key,value in[("schema","wrong"),("previous_source_sha256","0"*64),("previous_functions",1312),("previous_functions",True),("previous_qualifier_sha256","0"*64),("previous_contract_sha256","0"*64)]:
  obj=copy.deepcopy(contract);obj[key]=value;rejected("new-previous-binding/"+key+"/"+repr(value),lambda obj=obj:q.binding(obj))
 for key,value in[("previous_source_sha256","0"*64),("previous_functions",1312),("previous_functions",True),("whole_previous_parent_byte_inverse",False),("all1312_other_previous_functions_unchanged",False),("changed_previous_functions",[]),("added_previous_functions",[])]:
  obj=copy.deepcopy(proof);obj[key]=value;rejected("new-previous-proof/"+key+"/"+repr(value),lambda obj=obj:q.combined_proof(obj))
 previous=json.loads(read(O/"source-admission/admission.json"))["previous1313_custody"]["complete_original1313_proof"]
 rejected("new-previous-proof/entire-old1313-proof",lambda:q.combined_proof(previous))
 need(len(results)==56 and len(results)-inherited_refusals==14,"all original42 and additional14 source refusals")
 dump(O/"source-controls.json",dict(status="PASS_SOURCE_BINDING_CONTROLS_ONLY",refusals=len(results),inherited_refusals=inherited_refusals,new_previous_refusals=len(results)-inherited_refusals,results=results,fixture_sequences=fixture,native_executed=False,Torch_executed=False,actual_packet_controls_run=False))
 for path,row in list(q.WATCH.items()):q.read(Path(path),row["sha256"])
 for path,row in list(WATCH.items()):read(Path(path),row["sha256"])
 dump(O/"input-inventory.json",dict(preparer=WATCH,qualification_admission=q.WATCH))
 report=dict(status="PASS_IS_SET_TO1317_ORIGINAL144_ADMISSION_AND_UNCHANGED_FIXTURE_SOURCE_ONLY",source_sha256=q.SOURCE,native_sha256=q.ELF,build_sha256=q.BUILD_REPORT,functions=1317,original_cases=2730,original_query_calls=5460,new_source_refusals=len(results),inherited_source_refusals=inherited_refusals,additional_previous_source_refusals=len(results)-inherited_refusals,whole_original_qualifier_byte_inverse=True,all_original_comparison_functions_unchanged=True,original_reference_all_bytes_unchanged=True,fixture_only_real_detach19=True,source_admitted_without_runtime_execution=True,own_cold_already_completed=True,native_executed=False,Torch_executed=False,all_inputs_unchanged=True,qualifier=qualifier,contract=cr,derivation=dr,seconds=time.monotonic()-start)
 dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():dump(O/"failure.json",dict(status="FAIL_SOURCE_OR_BINDING_PREPARATION",traceback=traceback.format_exc()))
  raise
