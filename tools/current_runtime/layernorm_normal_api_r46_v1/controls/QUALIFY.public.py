import ast,copy,hashlib,json,math,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(a.is_symlink()for a in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 rec=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==rec,str(p);watch[str(p)]=rec;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,pins):
 root=Path(root);assert{p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins)
 return{n:read(root/n,e)for n,e in pins.items()}
def full_authority(a):
 assert a["kind"]=="actual_local_os_process"
 p=json.loads(read(a["process"]["path"],a["process"]));assert p["schema"]=="heptatorch.real-os-child-process.r46.v1"and p["process_kind"]=="subprocess.Popen"and p["pid"]>0 and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p["timed_out"]and p["logs_written_fsynced_and_read_back"]and p["H_authority_claimed"]is False
 for key in("stdout","stderr"):read(p[key]["path"],p[key])
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
try:
 S=json.loads(read(q["source"]["path"],q["source"]));C=json.loads(read(q["cold"]["path"],q["cold"]));B=json.loads(read(C["build"]["path"],C["build"]));full_authority(q["source_authority"]);full_authority(q["cold_authority"])
 assert S["status"]=="PASS_SOURCE_ONLY"and S["schema"]=="heptatorch.layernorm-normal-api.native-source.r46.v1"and S["functions"]==4234 and S["unit_count"]==53 and S["source_count"]==71 and S["external_calls_after"]==22345
 assert C["status"]=="PASS_NATIVE_BUILD_ONLY"and C["source"]==q["source"]and C["functions"]==4234 and C["units"]==53 and C["processes"]==54 and C["external_calls"]==22345
 sources=tree(S["candidate"],S["after"]);client=tree(S["client14"],S["client_after"]);assert len(sources)==71 and len(client)==14
 P=json.loads(read(S["parent"]["path"],S["parent"]));original=tree(P["candidate"],S["before"]);oc=tree(P["client14"],S["client_before"]);assert S["before"]==P["after"]and S["client_before"]==P["client_after"]and S["limits"]==P["limits"]and len(original)==67
 assert tree(Path(q["source"]["path"]).parent/"reverse-parent67",S["before"])==original and tree(Path(q["source"]["path"]).parent/"reverse-client-parent14",S["client_before"])==oc
 I=json.loads(read(S["all_inputs"]["path"],S["all_inputs"]))
 for p,e in I.items():read(p,e);assert watch[p]["physical"]==e["physical"]
 comp=types.ModuleType("layernorm_complete_composition");comp.__file__=q["composition"]["path"];exec(compile(read(comp.__file__,q["composition"]),comp.__file__,"exec"),comp.__dict__);comp.Composition.bind=lambda self,p,e=None:read(p,None if e is None else dict(bytes=len(Path(p).read_bytes()),sha256=e))
 a=comp.Composition(S["candidate"]);parent=comp.Composition(P["candidate"]);assert len(a.old)==4234 and len(a.rows)==53 and a.builder.LIMITS==S["limits"]
 rd=dict(a.old)
 for n,v in S["new_functions"].items():assert rd[n]==read(v["body"]["path"],v["body"])and a.ownership[n]==v["owner"];del rd[n]
 for n,v in S["changed_functions"].items():assert rd[n]==read(v["after"]["path"],v["after"]);rd[n]=read(v["before"]["path"],v["before"])
 assert rd==parent.old and list(rd)==list(parent.old)and len(S["changed_functions"])==16 and len(S["new_functions"])==39
 for n,b in parent.old.items():assert a.ownership[n]==parent.ownership[n]and a.builder.signature(a.builder.HEADER.match(a.old[n]))==parent.builder.signature(parent.builder.HEADER.match(b))
 cc=dict(client)
 for d in reversed(S["client_deltas"]):
  before=read(d["before"]["path"],d["before"]);after=read(d["after"]["path"],d["after"]);assert cc[d["module"]].count(after)==1;cc[d["module"]]=cc[d["module"]].replace(after,before,1)
 assert cc==oc
 products={n:read(e["path"],e)for n,e in C["products"].items()};assert len(products)==54 and products["heptatorch"]==read(q["native"]["path"],q["native"])and q["native"]==C["native"]
 assert B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["functions"]==4234 and B["complete_core_bodies_matched"]==4234 and len(B["units"])==53 and len(B["processes"])==54 and not B["objects_reused"]and B["limits"]==S["limits"]
 relas=0
 for u in B["units"]:
  raw=products[u["name"]+".o"];assert pin(raw)==dict(bytes=u["object_bytes"],sha256=u["object_sha256"])
  off=struct.unpack_from("<Q",raw,40)[0];es,count=struct.unpack_from("<HH",raw,58)
  for i in range(count):
   h=struct.unpack_from("<IIQQQQIIQQ",raw,off+i*es)
   if h[1]==4:assert h[9]==24 and h[5]%24==0;relas+=h[5]//24
 assert relas==22345
 D=Path(q["native"]["path"]).parent
 assert read(D/"runtime.hepta")==sources["tools/current_runtime/source/runtime.hepta"]and read(D/"manifest.json")==sources["tools/current_runtime/source/manifest.json"]
 objs=[products[u["name"]+".o"]for u in B["units"]];request=b"HIACGS01"+struct.pack("<3Q",53,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objs);assert read(D/"link.request.bin")==request
 for p in B["processes"]:assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0
 plan_raw=read(q["plan"]["path"],q["plan"]);plan=json.loads(plan_raw);reference=json.loads(read(q["reference"]["path"],q["reference"]));policy=json.loads(read(q["policy"]["path"],q["policy"]));assert len(plan["cases"])==180 and len({x["id"]for x in plan["cases"]})==180 and reference["case_count"]==180
 assert reference["oracle"]["cpu_capability"]=="AVX512"and reference["oracle"]["threads"]==reference["oracle"]["interop_threads"]==1
 for p,e in reference["oracle_inputs"].items():read(p,e);assert watch[p]["physical"]==e["physical"]
 original_worker=read(q["original_worker"]["path"],q["original_worker"]);assert original_worker==q["original_worker_utf8"].encode()
 worker=q["worker"].encode();inverse=worker
 for d in reversed(q["worker_deltas"]):assert inverse.count(d["after"].encode())==1;inverse=inverse.replace(d["after"].encode(),d["before"].encode(),1)
 assert inverse==original_worker;ast.parse(worker.decode());wp=put(O/"WORKER.py",worker);put(O/"WORKER.original.py",original_worker);put(O/"WORKER_INVERSE.json",enc(q["worker_deltas"]))
 for name,e in q["helpers"].items():put(O/"helpers"/name,read(e["path"],e))
 helper=read(q["replay_original"]["path"],q["replay_original"]);module=ast.parse(helper.decode());fn=next(n for n in module.body if isinstance(n,ast.FunctionDef)and n.name=="replay");replay=ast.get_source_segment(helper.decode(),fn).encode()+b"\n";assert replay==q["replay_function"].encode().rstrip()+b"\n";put(O/"helpers/replay.py",replay)
 derived=copy.deepcopy(plan);previous=derived.get("native");derived["native"]=q["native"];dp=put(O/"PLAN.json",enc(derived));back=copy.deepcopy(derived)
 if "native"in plan:back["native"]=previous
 else:del back["native"]
 assert back==plan;put(O/"PLAN_INVERSE.json",enc(dict(original=q["plan"],original_native=previous,native=q["native"],all180_cases_original_order_and_parameters=True,whole_original_plan_bytes=q["plan"],original_plan_utf8=plan_raw.decode())))
 for r,c in zip(reference["cases"],plan["cases"]):assert r["id"]==c["id"]and r["spec"]==c and r["complete"]
 before=put(O/"INPUTS_BEFORE.json",enc(watch))
 argv=[q["python"],"-I","-B",str(O/"WORKER.py"),"--backend","native","--plan",str(O/"PLAN.json"),"--output",str(O/"actual"),"--native",q["native"]["path"],"--client14",S["client14"]]
 start=time.monotonic();p=subprocess.run(argv,env={"PATH":"/usr/bin:/bin","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"},capture_output=True,timeout=3600)
 process=put(O/"PROCESS.json",enc(dict(argv=argv,env={"PATH":"/usr/bin:/bin","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1"},exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"stdout.bin",p.stdout),stderr=put(O/"stderr.bin",p.stderr),stdout_EOF=True,stderr_EOF=True)))
 assert p.returncode==0,p.stderr.decode(errors="replace");actual_raw=read(O/"actual/REPORT.json");actual=json.loads(actual_raw);assert actual["case_count"]==180 and actual["backend"]=="native"and actual["module"]==str(Path(S["client14"])/"heptatorch/__init__.py")
 diffs=[];raw_diffs=[];counts=dict(exact=0,values=0,raw=0);case_results=[]
 def compare(a,b,path,dtype=None,values=False):
  if isinstance(a,dict):
   if not isinstance(b,dict)or set(a)!=set(b):diffs.append(dict(path=path,expected=a,actual=b,reason="dictionary keys"));return
   dt=a.get("dtype",dtype)
   for k in a:
    if k=="raw_hex":
     counts["raw"]+=1
     if a[k]!=b[k]:raw_diffs.append(dict(path=path+"."+k,dtype=dt,expected=a[k],actual=b[k]))
    else:compare(a[k],b[k],path+"."+k,dt,k=="values"or values)
  elif isinstance(a,list):
   if not isinstance(b,list)or len(a)!=len(b):diffs.append(dict(path=path,expected=a,actual=b,reason="list length"));return
   for i,(x,y)in enumerate(zip(a,b)):compare(x,y,path+"["+str(i)+"]",dtype,values)
  elif values and isinstance(a,(int,float))and not isinstance(a,bool):
   counts["values"]+=1;tol=policy["tolerances"][dtype]
   if not isinstance(b,(int,float))or isinstance(b,bool)or abs(a-b)>tol["atol"]+tol["rtol"]*abs(a):diffs.append(dict(path=path,expected=a,actual=b,reason="frozen actual Torch tolerance",dtype=dtype,tolerance=tol))
  else:
   counts["exact"]+=1
   if type(a)!=type(b)or a!=b:diffs.append(dict(path=path,expected=a,actual=b,reason="exact"))
 keys=("id","spec","complete","semantic","outcome","error")
 for i,(ref,act,c)in enumerate(zip(reference["cases"],actual["cases"],plan["cases"])):
  assert act["id"]==c["id"]and act["spec"]==c and act["complete"];d0=len(diffs);b0=len(raw_diffs)
  compare({k:ref[k]for k in keys if k in ref},{k:act[k]for k in keys if k in act},c["id"])
  life=bool(act.get("lifetime",{}).get("all_handles_revoked"))and"lifetime_error"not in act and"error_audit"not in act
  owner=act.get("owner",{});ownerok=bool(owner.get("all_eight_tables_checked"))and(owner.get("only_descriptor_pages_remain")or owner.get("no_tensor_ever_created")and owner.get("full_owner_bytes_and_pointer_unchanged"))and"owner_error"not in act
  fresh=act.get("fresh_replay",{});replayok=fresh.get("complete_request_and_response_bytes_equal")is True and fresh.get("owner",{}).get("status")=="PASS"and"fresh_replay_error"not in act
  case_results.append(dict(id=c["id"],semantic_pass=len(diffs)==d0,differences=len(diffs)-d0,raw_differences=len(raw_diffs)-b0,lifetime_pass=life,owner_pass=bool(ownerok),fresh_replay_pass=bool(replayok),frames=fresh.get("frames",0),owner_reads=owner.get("full_owner_reads",0),pass_all=len(diffs)==d0 and life and bool(ownerok)and bool(replayok),native_errors={k:v for k,v in act.items()if k in("lifetime_error","owner_error","fresh_replay_error","error_audit")}))
 comparison=put(O/"COMPARISON.json",enc(dict(policy=q["policy"],counts=counts,differences=diffs,raw_bit_differences=raw_diffs,raw_bit_equality_claimed=not raw_diffs,cases=case_results)))
 for p,e in list(watch.items()):read(p,e)
 status="PASS"if all(x["pass_all"]for x in case_results)else"FAIL"
 report=dict(schema="heptatorch.layernorm.original180.complete-native-qualification.r46.v1",status=status,source=q["source"],cold=q["cold"],native=q["native"],source_authority=q["source_authority"],cold_authority=q["cold_authority"],functions=4234,units=53,sources=71,cold_processes=54,external_calls=22345,source67_parent_and14_client_whole_inverse=True,all_old_ABIs_and_owners_and14limits=True,plan=q["plan"],worker_original=q["original_worker"],worker=wp,policy=q["policy"],reference=q["reference"],oracle_CPU=reference["oracle"],cases=180,passed=sum(x["pass_all"]for x in case_results),semantic_passed=sum(x["semantic_pass"]for x in case_results),lifetime_passed=sum(x["lifetime_pass"]for x in case_results),owner_passed=sum(x["owner_pass"]for x in case_results),fresh_replay_passed=sum(x["fresh_replay_pass"]for x in case_results),complete_frames=sum(x["frames"]for x in case_results),owner_reads=sum(x["owner_reads"]for x in case_results),counts=counts,differences=len(diffs),raw_bit_difference_records=len(raw_diffs),comparison=comparison,actual=dict(path=str(O/"actual/REPORT.json"),**pin(actual_raw)),process=process,inputs_before=before,inputs_after=put(O/"ALL_INPUTS.json",enc(watch)),all180_cases_completed_in_original_order=True,all_original_Torch_parameters_predicates_and_CPU_unchanged=True,parent_behavior_transferred=False,full_pytorch_rewrite_complete=False)
 rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=status,report=rp,passed=report["passed"],semantic_passed=report["semantic_passed"],lifetime_passed=report["lifetime_passed"],owner_passed=report["owner_passed"],fresh_replay_passed=report["fresh_replay_passed"],differences=len(diffs),first_differences=diffs[:8],raw_bit_difference_records=len(raw_diffs)),sort_keys=True),flush=True);sys.exit(0 if status=="PASS"else 1)
except BaseException as e:
 if isinstance(e,SystemExit):raise
 r=dict(status="FAIL_CLOSED_CONTROL",error=type(e).__name__,message=str(e),traceback=traceback.format_exc());put(O/"FAILURE.json",enc(r));print(json.dumps(r),flush=True);raise
