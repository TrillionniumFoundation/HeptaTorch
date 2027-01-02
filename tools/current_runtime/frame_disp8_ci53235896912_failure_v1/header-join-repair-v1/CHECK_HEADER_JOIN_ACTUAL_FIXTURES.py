"""One read-only full-artifact header-contract check and substantive data refusals."""
import ast,copy,hashlib,json,os,resource,signal,stat,struct,sys,time,types
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175/source/disp8-ci53235896912-original-v1")
CORPUS=Path("/dev/shm/heptatorch-disp8-ci53235896912-original-v1/complete")
OUTPUT=BASE/"header-join-repair-v1/actual-fixtures-v1"
JOIN=BASE/"header-join-repair-v1/HEADER_JOIN.v2.py"
JOIN_PIN={"bytes":11855,"sha256":"1f19888a48e8a1373f0f004edf5eb8984c0a9c844247969825f278d06a691a2a"}
CENSUS_PIN={"bytes":367377,"sha256":"c4da60fb016fcbbbd3eb4eebd195663ed70260ab48422754891bb4ca51d164ea"}
WATCH={}
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(j):return(json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def version(s):return [getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")]
def read(p,w=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,"single regular recorded input")
 with p.open("rb")as f:b=f.read(s.st_size+1);need(len(b)==s.st_size and f.read(1)==b"","whole EOF")
 need(version(s)==version(p.lstat()),"same complete read identity");h=pin(b)
 if w:
  for k in("bytes","sha256","git_blob_sha"):
   if k in w:need(h[k]==w[k],"whole input "+k+" "+str(p))
 WATCH[str(p)]={"path":str(p),**h,"physical":version(s)};return b
def put(p,b):
 if type(b)is not bytes:b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole new output")
 need(p.read_bytes()==b,"full new output inverse");return pin(b)
def load_module(raw):
 m=types.ModuleType("_exact_header_join");exec(compile(raw,str(JOIN),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def changed(root,path,value):
 q=root
 for k in path[:-1]:q=q[k]
 q[path[-1]]=value
def main():
 need(resource.getrlimit(resource.RLIMIT_CPU)==(90,90)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648)and os.getpriority(os.PRIO_PROCESS,0)==19,"original final90CPU120wall2GiB diagnostic limit")
 signal.alarm(120);start=time.monotonic();cpu=time.process_time();need(not OUTPUT.exists(),"new fixture identity");OUTPUT.mkdir()
 raw=read(JOIN,JOIN_PIN);M=load_module(raw)
 census=json.loads(read(BASE/"COMPLETE_ARTIFACT_READBACK.json",CENSUS_PIN));need(census["file_count"]==987 and census["decoded_bytes"]==421591922,"whole original artifact population")
 by={r["path"]:r for r in census["files"]};need(len(by)==987,"all original members unique")
 def member(name):need(name in by,"actual member role");return read(CORPUS/name,by[name])
 paired=json.loads(member("paired/result/COMPLETE_HEADER_RELATION.json"))
 model=json.loads(member("machine-controls/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json"))
 links=json.loads(member("paired/result/COMPLETE_LINKED_IMAGES.json"))
 old=member("restore/e157/restored/actual/nativee157e693-lowp-adam-rankn-local-v1/cold/heptatorch")
 new=member("native/result/cold/heptatorch")
 authority={};authority_members={}
 for name,w in M._HEADER_FIXED.items():
  matches=sorted(n for n,r in by.items()if r["bytes"]==w["bytes"]and r["sha256"]==w["sha256"])
  need(matches,"actual whole authority body retained in archive");authority[name]=member(matches[0]);authority_members[name]=matches
 actual=M.verify_complete_header_evidence(paired,model,links,old,new,authority)
 put(OUTPUT/"POSITIVE_COMPLETE_HEADER_JOIN.json",actual)
 reduced_links={side:{k:v for k,v in row.items()if k in("image","header","units","startup_calls","stack")}for side,row in links.items()}
 base={"paired":paired,"model":model,"links":reduced_links,"old":old,"new":new,"inputs":authority}
 def fresh():
  return {"paired":copy.deepcopy(base["paired"]),"model":copy.deepcopy(base["model"]),"links":{s:{**v,"image":copy.deepcopy(v["image"]),"header":copy.deepcopy(v["header"]),"stack":copy.deepcopy(v["stack"]),"startup_calls":copy.deepcopy(v["startup_calls"])}for s,v in base["links"].items()},"old":old,"new":new,"inputs":dict(authority)}
 def call(d,module=M):return module.verify_complete_header_evidence(d["paired"],d["model"],d["links"],d["old"],d["new"],d["inputs"])
 controls=[]
 def reject(label,fn):
  d=fresh();fn(d)
  try:call(d)
  except (ValueError,KeyError,TypeError,IndexError,struct.error)as e:controls.append({"name":label,"rejected":True,"error_type":type(e).__name__,"error":str(e)})
  else:raise AssertionError("accepted "+label)
 field_cases=[
 ("paired falsely claims HIA rerun",["paired","header_HIA_model_rerun"],True),
 ("missing MACHINE HIA execution",["model","whole_actual_HIA_header_executed"],False),
 ("paired stack predicate false",["paired","all64_stack_same"],False),
 ("paired other bytes false",["paired","entire_other_header_bytes_equal"],False),
 ("changed paired authority",["paired","authority"],"reexecuted"),
 ("wrong old-header digest",["paired","before","sha256"],"0"*64),
 ("wrong new-header digest",["paired","after","sha256"],"0"*64),
 ("wrong exact edit offset",["paired","edits",2,"offset"],876),
 ("wrong exact edit role",["paired","edits",2,"role"],"close"),
 ("wrong exact edit value",["paired","edits",2,"after_hex"],"00000000"),
 ("wrong MACHINE native digest",["model","current_native","sha256"],"0"*64),
 ("wrong MACHINE emitted header digest",["model","complete_header","sha256"],"0"*64),
 ("MACHINE guard check false",["model","all_original_error_guard_cleanup_bytes_checked"],False),
 ("MACHINE application scope widened",["model","application_executed"],True),
 ("MACHINE callee identity scope widened",["model","actual_callee_identity_claimed"],True),
 ("MACHINE resource scope widened",["model","resource_test_qualification"],True),
 ("MACHINE complete64 flag false",["model","complete64_machine_replay_required"],False),
 ("wrong actual original HIA model",["model","complete_original_model","sha256"],"0"*64),
 ("wrong actual linker source",["model","complete_actual_linker_sources","header_parent_source","sha256"],"0"*64),
 ("wrong complete source relation",["model","source_relation","sha256"],"0"*64),
 ("wrong stack maximum",["model","maximum_path_bytes"],467601),
 ("wrong stack required",["model","required_stack_bytes"],471697),
 ("wrong guard bytes",["model","guard_bytes_each"],8192),
 ("wrong original image cap",["model","maximum_image_bytes"],33554432),
 ("wrong callsite target",["model","current_callsite_relocations",0,"target_file_offset"],4096),
 ("wrong callsite role",["model","current_callsite_relocations",0,"role"],"close"),
 ("wrong stack immediate",["model","current_immediates",0,"value"],0),
 ("wrong linked whole image",["links","new","image","sha256"],"0"*64),
 ("wrong linked stack reserve",["links","new","stack","reserved_helper_and_startup_bytes"],8192),
 ("wrong linked target name",["links","new","startup_calls",0,"target"],"owners/close"),
 ("wrong linked rel32",["links","new","startup_calls",0,"signed_rel32"],0),
 ("wrong linked operand",["links","new","startup_calls",0,"operand"],876),
 ("duplicate typed HIA function",["model","all44_typed_SSA_CFG",1,"name"],"f0"),
 ("typed HIA negative instruction count",["model","all44_typed_SSA_CFG",0,"instructions"],-1),
 ("typed HIA bool is not integer",["model","all44_typed_SSA_CFG",0,"blocks"],True),
 ("wrong initial HIA call",["model","complete_header_execution","ordered_calls",0],"f0"),
 ("wrong HIA total steps",["model","complete_header_execution","steps"],23823),
 ("wrong HIA work load",["model","complete_header_execution","complete_loads",0,1],1),
 ("out of bounds HIA load",["model","complete_header_execution","complete_loads",0,0],128),
 ("wrong HIA emitted store",["model","complete_header_execution","complete_stores",0,1],0),
 ("out of bounds HIA store",["model","complete_header_execution","complete_stores",0,0],4096)
 ]
 for label,path,value in field_cases:reject(label,lambda d,p=path,v=value:changed(d,p,v))
 reject("missing typed HIA function",lambda d:d["model"]["all44_typed_SSA_CFG"].pop())
 reject("missing complete HIA load",lambda d:d["model"]["complete_header_execution"]["complete_loads"].pop())
 reject("missing complete HIA store",lambda d:d["model"]["complete_header_execution"]["complete_stores"].pop())
 reject("extra complete HIA store",lambda d:d["model"]["complete_header_execution"]["complete_stores"].append([4095,0]))
 reject("missing linked unit",lambda d:d["links"]["new"].update(units=d["links"]["new"]["units"][:-1]))
 reject("missing authority role",lambda d:d["inputs"].pop("header_parent_source"))
 reject("changed full authority bytes",lambda d:d["inputs"].update(header_model=authority["header_model"]+b"\n"))
 reject("changed full old header",lambda d:d.update(old=b"\x00"+old[1:]))
 reject("changed full new header",lambda d:d.update(new=b"\x00"+new[1:]))
 reject("changed actual startup target",lambda d:d.update(new=new[:16226923]+b"\x00"+new[16226924:]))
 mutants=[]
 specs=[
 ("allow_false_machine_execution",'_hj_need(model["whole_actual_HIA_header_executed"]is True and model["all_original_error_guard_cleanup_bytes_checked"]is True and model["complete64_machine_replay_required"]is True,"actual complete HIA model belongs to MACHINE stage")','_hj_need(True,"actual complete HIA model belongs to MACHINE stage")',lambda d:changed(d,["model","whole_actual_HIA_header_executed"],False)),
 ("allow_false_paired_claim",'_hj_need(paired["header_HIA_model_rerun"]is False and paired["authority"]==_HEADER_AUTHORITY,"truthful unchanged paired non-execution authority")','_hj_need(True,"truthful unchanged paired non-execution authority")',lambda d:changed(d,["paired","header_HIA_model_rerun"],True)),
 ("omit_actual_work_load_binding",'_hj_need(work[off]==value,"every actual model load binds current size, calls and stack")','_hj_need(True,"every actual model load binds current size, calls and stack")',lambda d:changed(d,["model","complete_header_execution","complete_loads",0,1],1))]
 for name,before,after,poison in specs:
  text=raw.decode();need(text.count(before)==1,"one real mutant edit");mut=text.replace(before,after);need(mut.replace(after,before)==text,"whole mutant inverse")
  mm=load_module(mut.encode());d=fresh();poison(d);call(d,mm)
  pp=put(OUTPUT/"mutants"/(name+".py"),mut.encode());mutants.append({"name":name,"effective":True,"full_source":pp,"edit":{"before":before,"after":after,"count":1}})
 for p,row in list(WATCH.items()):
  b=read(Path(p),row);need(WATCH[p]==row,"all actual inputs physically unchanged after fixtures")
 report={"schema":"heptatorch.disp8-header-evidence-join.actual-fixtures.v1","status":"PASS_ACTUAL_FULL_HEADER_JOIN_AND_SUBSTANTIVE_REFUSALS","original_CI_run":53235896912,"original_CI_conclusion":"failure","controller":pin(raw),"positive":actual,"actual_inputs":list(WATCH.values()),"authority_content_aliases":authority_members,"historical_physical_identity_inherited":False,"negative_controls":controls,"negative_count":len(controls),"effective_mutants":mutants,"MACHINE_model_reexecuted":False,"bootstrap_or_native_or_paired_reexecuted":False,"all_original_caps_unchanged":True,"original_final_join_modified":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU_seconds":90,"wall_seconds":120,"AS_bytes":2147483648,"nice":19}}
 need(report["CPU_seconds"]<=90 and report["wall_seconds"]<=120,"original final budgets");p=put(OUTPUT/"REPORT.json",report);signal.alarm(0);print(json.dumps({"status":report["status"],"negative_controls":len(controls),"effective_mutants":len(mutants),"report":p,"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
