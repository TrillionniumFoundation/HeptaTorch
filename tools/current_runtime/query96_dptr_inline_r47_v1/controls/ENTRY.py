"""Bounded exact HIA directory-reader component and original source parser checks."""
import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(70)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def read(path,e=None):
 p=Path(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single ordinary input");b=f.read();z=os.fstat(f.fileno())
 t=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 if e is not None:need(pin(b)==ident(e),"whole input "+str(p))
 return b
tr=read(sys.argv[1]);need(pin(tr)["sha256"]==sys.argv[2],"exact whole transport");T=json.loads(tr);Q=json.loads(T["files"]["REQUEST.json"]["whole_utf8"]);D=Path(Q["destination"]);D.mkdir()
def put(n,b):
 b=b if isinstance(b,bytes)else enc(b);p=D/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole written output");return dict(path=str(p),**pin(b))
def module(name,raw,file):
 m=types.ModuleType(name);m.__file__=file;sys.modules[name]=m;exec(compile(raw,file,"exec"),m.__dict__);return m
started=time.monotonic();cpu=time.process_time();R=dict(schema="r47.query96.dptr-inline-component-actual.v1",status="STARTING",pid=os.getpid(),limits=Q["limits"],entry=pin(read(__file__)),transport=pin(tr),full_SOURCE_qualification=None,cold_qualification=None,native_qualification=None,performance_qualification=None);rc=1;proof={};control={};originals={}
try:
 for name,e in T["files"].items():
  raw=e["whole_utf8"].encode();need(pin(raw)==ident(e),"complete fixed control "+name);control[name]=raw;put("controls/"+name,raw)
  if name.endswith(".py"):ast.parse(raw,name);compile(raw,name,"exec")
 S=json.loads(control["SPEC.json"]);U=json.loads(control["UNROLL_SPEC.original.json"]);L=json.loads(control["DIRECT_LOOP_SPEC.original.json"])
 X=module("_query96_dptr_transform",control["TRANSFORM.py"],"TRANSFORM.py")
 need(pin(control["UNROLL_SPEC.original.json"])==S["reader_specification"]and pin(control["DIRECT_LOOP_SPEC.original.json"])==S["direct_loop_specification"],"complete original component identities")
 proof["structural"]=X.verify(S,U,L)
 M=module("_query96_dptr_full_model",control["MODEL.py"],"MODEL.py");proof["directory"]=M.verify(S,U,control["SOURCE_MODEL.original.py"])
 UM=module("_query96_complete202",control["UNROLL_MODEL.original.py"],"UNROLL_MODEL.original.py");proof["original202"]=UM.verify(U,control["SOURCE_MODEL.original.py"])
 need(proof["directory"]["status"]=="PASS_COMPLETE_DIRECTORY_HIA_COMPONENT_ONLY"and len(proof["directory"]["negative_controls"])==6,"all directory controls")
 need(proof["original202"]["status"]=="PASS_202_FULL_HIA_READ_CONTROLS"and len(proof["original202"]["controls"])==202 and len(proof["original202"]["mutation_controls"])==5,"unchanged complete202 and5")
 br=read(Q["builder"]["path"],Q["builder"]);originals[Q["builder"]["path"]]=pin(br);B=module("_query96_dptr_original_builder",br,Q["builder"]["path"]);need(B.LIMITS==Q["original_limits"],"all14 original limits")
 rr=read(Q["parent"]["runtime"]["path"],Q["parent"]["runtime"]);ur=read(Q["parent"]["unit"]["path"],Q["parent"]["unit"])
 originals[Q["parent"]["runtime"]["path"]]=pin(rr);originals[Q["parent"]["unit"]["path"]]=pin(ur)
 need(rr.count(S["directory_function"]["whole_utf8"].encode())==1 and rr.count(U["functions"][S["reader_name"]]["after"]["whole_utf8"].encode())==1,"whole actual dptr and already unrolled reader")
 variants={};results={}
 for use_loop in(False,True):
  name="unroll_direct_loop"if use_loop else"unroll";r=rr;u=ur
  if use_loop:
   before=L["before"]["whole_utf8"].encode();after=L["after"]["whole_utf8"].encode()
   need(r.count(before)==u.count(before)==1,"one prior direct-loop body");r=r.replace(before,after,1);u=u.replace(before,after,1)
  ar,rproof=X.apply(r,S,use_loop);au,uproof=X.apply(u,S,use_loop)
  need(X.apply(ar,S,use_loop,True)[0]==r and X.apply(au,S,use_loop,True)[0]==u,"both complete source inverses")
  p=B.parse_source(u,unit=True);a=B.parse_source(au,unit=True);rp=B.parse_source(r);ra=B.parse_source(ar)
  need(p["signatures"]==a["signatures"]and p["imports"]==a["imports"]and p["exports"]==a["exports"],"whole unit ABI/import/export")
  need(set(p["definitions"])==set(a["definitions"])and [n for n in p["definitions"]if p["definitions"][n]!=a["definitions"][n]]==[S["function"]],"exact one unit function changes")
  need(set(rp["definitions"])==set(ra["definitions"])and len(ra["definitions"])==4459 and [n for n in rp["definitions"]if rp["definitions"][n]!=ra["definitions"][n]]==[S["function"]],"all4458 other runtime functions unchanged")
  need(p["instructions"]==8095+int(use_loop) and a["instructions"]==p["instructions"]+10<=8192,"original builder actual instruction capacity")
  need(p["blocks"]==a["blocks"]==1626 and len(a["signatures"])==256 and len(au)<=1048576,"all original unit structural limits")
  need(ra["instructions"]==rp["instructions"]+10 and ra["blocks"]==rp["blocks"]and ra["functions"]==rp["functions"],"entire runtime exact structural delta")
  result_name="direct_loop_after"if use_loop else"after";need(a["definitions"][S["function"]]==S[result_name]["whole_utf8"].encode(),"original parser exact endpoint")
  variants[name]=dict(runtime=rproof,unit=uproof,instructions_before=p["instructions"],instructions_after=a["instructions"],remaining_instruction_slots=8192-a["instructions"],blocks=a["blocks"],signatures=len(a["signatures"]),unchanged_other_runtime_functions=4458,all_ABI_equal=True,unit_artifact=put("candidate/"+name+"/scan3920v1_27.hepta",au))
  results[name]=(ar,au)
 for i in(0,1):
  plain=results["unroll"][i];both=results["unroll_direct_loop"][i]
  before=S["after"]["whole_utf8"].encode();after=S["direct_loop_after"]["whole_utf8"].encode()
  need(plain.count(before)==1 and plain.replace(before,after,1)==both,"complete component order agreement")
 need(all(pin(read(p))==e for p,e in originals.items()),"all original physical inputs unchanged")
 need(all(read(D/"controls"/n)==b for n,b in control.items()),"all controls unchanged")
 proof["source_relation"]=dict(variants=variants,original_builder=Q["builder"],all14_limits=Q["original_limits"],all_four_full_source_inverses=True,both_component_orders_equal=True,physical_SOURCE_executed=False,native_executed=False)
 raw=enc(proof);packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,"complete proof round trip")
 R.update(status="PASS_DIRECTORY_FULL_HIA_AND_ORIGINAL_SOURCE_RELATIONS",proof=dict(file=put("COMPLETE_PROOF.json.zlib",packed),decoded=pin(raw)),directory_cases=proof["directory"]["cases"],directory_successful=proof["directory"]["successful"],directory_trapping=proof["directory"]["trapping"],directory_negative_controls=6,original_reader_controls=202,original_reader_negative_controls=5,variants=variants,all_original_inputs_unchanged=True,physical_inputs=originals,component_only=True);rc=0
except Exception as e:R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
R.update(exit_code=rc,elapsed_seconds=time.monotonic()-started,CPU_seconds=time.process_time()-cpu);rp=put("REPORT.json",R)
print(json.dumps(dict(status=R["status"],exit_code=rc,report=rp,elapsed_seconds=R["elapsed_seconds"],error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(rc)
