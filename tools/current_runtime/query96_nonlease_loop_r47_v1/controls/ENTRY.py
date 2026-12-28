"""Finite query96 cut-point proof and original-parser source checks."""
import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(70)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def read(path,e=None):
 p=Path(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"one regular input");b=f.read();z=os.fstat(f.fileno())
 t=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 if e is not None:need(pin(b)==ident(e),"complete input pin "+str(p))
 return b
tr=read(sys.argv[1]);need(pin(tr)["sha256"]==sys.argv[2],"whole transport");T=json.loads(tr);Q=json.loads(T["files"]["REQUEST.json"]["whole_utf8"]);D=Path(Q["destination"]);D.mkdir()
def put(name,b):
 b=b if isinstance(b,bytes)else enc(b);p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole output");return dict(path=str(p),**pin(b))
started=time.monotonic();cpu=time.process_time();R=dict(schema="r47.query96-direct-loop-root-actual.v1",status="STARTING",host="ai395",pid=os.getpid(),entry=pin(read(__file__)),transport=dict(path=sys.argv[1],**pin(tr)),limits=Q["limits"],SOURCE_qualification=None,cold_qualification=None,native_qualification=None,performance_qualification=None)
proof={};rc=1;originals={};control={}
try:
 for name,e in T["files"].items():
  raw=e["whole_utf8"].encode();need(pin(raw)==ident(e),"complete control "+name);control[name]=raw;put("controls/"+name,raw)
  if name.endswith(".py"):ast.parse(raw,name);compile(raw,name,"exec")
 def module(name,raw,file):
  m=types.ModuleType(name);m.__file__=file;sys.modules[name]=m;exec(compile(raw,file,"exec"),m.__dict__);return m
 V=module("_query96_independent_cut",control["VERIFY.py"],"VERIFY.py");X=module("_query96_exact_transform",control["TRANSFORM.py"],"TRANSFORM.py")
 S=json.loads(control["SPEC.json"]);U=json.loads(control["UNROLL_SPEC.original.json"])
 a=time.monotonic();c=time.process_time();proof["cut"]=V.verify(S);R["component_elapsed_seconds"]=time.monotonic()-a;R["component_CPU_seconds"]=time.process_time()-c
 need(proof["cut"]["status"]=="PASS_EXACT_QUERY96_NONLEASE_CUT_ONLY"and len(proof["cut"]["concrete_controls"])==2304,"complete component")
 br=read(Q["builder"]["path"],Q["builder"]);originals[Q["builder"]["path"]]=pin(br);M=module("_query96_unchanged_builder",br,Q["builder"]["path"]);need(M.LIMITS==Q["original_limits"],"all original limits retained")
 variants={};raws={};outputs={}
 for name,e in Q["variants"].items():
  rr=read(e["runtime"]["path"],e["runtime"]);ur=read(e["unit"]["path"],e["unit"]);originals[e["runtime"]["path"]]=pin(rr);originals[e["unit"]["path"]]=pin(ur)
  ar,rproof=X.apply(rr,S);au,uproof=X.apply(ur,S)
  need(X.apply(ar,S,True)[0]==rr and X.apply(au,S,True)[0]==ur,"both complete source inverses")
  p=M.parse_source(ur,unit=True);q=M.parse_source(au,unit=True)
  need(p["signatures"]==q["signatures"]and p["imports"]==q["imports"]and p["exports"]==q["exports"],"whole unit ABI/import/export unchanged")
  need(set(p["definitions"])==set(q["definitions"]),"all original definitions")
  changed=[n for n in p["definitions"]if p["definitions"][n]!=q["definitions"][n]];need(changed==[S["function"]],"one original unit body changes")
  need(p["definitions"][S["function"]]==S["before"]["whole_utf8"].encode()and q["definitions"][S["function"]]==S["after"]["whole_utf8"].encode(),"exact parser body endpoints")
  need(p["instructions"]==e["original_unit_instructions"]and q["instructions"]==p["instructions"]+1<=M.LIMITS["instructions"],"original parser instruction capacity")
  need(p["blocks"]==q["blocks"]==1626 and len(q["signatures"])==256 and len(au)<=M.LIMITS["source_bytes"],"unchanged original block and signature capacity")
  rp=M.parse_source(rr);ap=M.parse_source(ar)
  need(set(rp["definitions"])==set(ap["definitions"])and len(ap["definitions"])==4459,"all runtime definitions")
  need([n for n in rp["definitions"]if rp["definitions"][n]!=ap["definitions"][n]]==[S["function"]],"all4458 other runtime bodies unchanged")
  need(ap["instructions"]==rp["instructions"]+1 and ap["blocks"]==rp["blocks"]and ap["functions"]==rp["functions"],"whole runtime static relation")
  variants[name]=dict(runtime=rproof,unit=uproof,original_parser=dict(before_instructions=p["instructions"],after_instructions=q["instructions"],remaining_instruction_slots=M.LIMITS["instructions"]-q["instructions"],blocks=q["blocks"],signatures=len(q["signatures"]),definitions=len(q["definitions"]),imports=len(q["imports"])),whole_runtime_functions=4459,other4458_functions_unchanged=True,all_unit_ABIs_equal=True,unit_artifact=put("candidate/"+name+"/scan3920v1_27.hepta",au))
  raws[name]=(rr,ur);outputs[name]=(ar,au)
 reader=U["functions"][U["function"]];old=reader["before"]["whole_utf8"].encode();new=reader["after"]["whole_utf8"].encode()
 need(S["function"]!=U["function"],"disjoint original function components")
 for i,label in((0,"runtime"),(1,"unit")):
  a=raws["getter32"][i];u=raws["getter32_unroll"][i];q=outputs["getter32"][i];both=outputs["getter32_unroll"][i]
  need(a.count(old)==1 and a.replace(old,new,1)==u,"exact original unroll "+label)
  need(q.count(old)==1 and q.replace(old,new,1)==both,"whole two component orders "+label)
  need(both.count(new)==1 and both.replace(new,old,1)==q,"whole inverse unroll after query "+label)
 proof["source_relation"]=dict(variants=variants,both_runtime_and_unit_composition_orders_equal=True,all_four_full_source_inverses=True,original_builder=Q["builder"],original_limits=M.LIMITS,source_indexes=Q["source_indexes"],physical_full_SOURCE_executed=False,native_executed=False)
 need(all(pin(read(p))==e for p,e in originals.items()),"all original physical inputs unchanged")
 need(all(read(D/"controls"/name)==raw for name,raw in control.items()),"all controls unchanged")
 rawproof=enc(proof);packed=zlib.compress(rawproof,9)
 R.update(status="PASS_QUERY96_CUT_AND_TWO_ORIGINAL_SOURCE_RELATIONS",proof=dict(file=put("COMPLETE_PROOF.json.zlib",packed),decoded=pin(rawproof)),symbolic_assignments=4,concrete_controls=2304,negative_controls=6,all_original_inputs_unchanged=True,all_control_inputs_unchanged=True,physical_inputs=originals,variants=variants,component_only=True)
 rc=0
except Exception as e:R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
R.update(exit_code=rc,elapsed_seconds=time.monotonic()-started,CPU_seconds=time.process_time()-cpu);rp=put("REPORT.json",R)
print(json.dumps(dict(status=R["status"],exit_code=rc,report=rp,elapsed_seconds=R["elapsed_seconds"],error=R.get("error")),sort_keys=True),flush=True);raise SystemExit(rc)
