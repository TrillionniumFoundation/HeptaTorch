"""Bounded complete-HIA address-reader composition and original parser admission."""
import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(70)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def read(path,e=None):
 p=Path(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single ordinary input")
  b=f.read();z=os.fstat(f.fileno())
 t=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 if e is not None:need(pin(b)==ident(e),"whole input "+str(p))
 return b
def module(n,b,file):
 m=types.ModuleType(n);m.__file__=file;sys.modules[n]=m;exec(compile(b,file,"exec"),m.__dict__);return m
tr=read(sys.argv[1]);need(pin(tr)["sha256"]==sys.argv[2],"exact transport")
T=json.loads(tr);Q=json.loads(T["files"]["REQUEST.json"]["whole_utf8"])
D=Path(Q["destination"]);D.mkdir()
def put(n,b):
 b=b if isinstance(b,bytes)else enc(b);p=D/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush()
 need(read(p)==b,"complete create-only postread")
 return dict(path=str(p),**pin(b))
started=time.monotonic();cpu=time.process_time();control={};proof={};inputs={};rc=1
R=dict(schema="r47.query96.address-combined-component-actual.v1",status="STARTING",pid=os.getpid(),entry=pin(read(__file__)),transport=pin(tr),limits=Q["limits"],full_SOURCE_qualification=None,cold_qualification=None,native_qualification=None,performance_qualification=None)
try:
 for name,e in T["files"].items():
  b=e["whole_utf8"].encode();need(pin(b)==ident(e),"exact control "+name);control[name]=b;put("controls/"+name,b)
  if name.endswith(".py"):ast.parse(b,name);compile(b,name,"exec")
 S=json.loads(control["SPEC.json"]);U=json.loads(control["UNROLL_SPEC.original.json"]);A=json.loads(control["ADDRESS_SPEC.original.json"]);Ds=json.loads(control["DIRECTORY_SPEC.original.json"])
 for label,name in(("unroll","UNROLL_SPEC.original.json"),("address","ADDRESS_SPEC.original.json"),("directory","DIRECTORY_SPEC.original.json"),("loop","DIRECT_LOOP_SPEC.original.json")):need(pin(control[name])==S["original_components"][label],"original whole component "+label)
 I=module("_r47_address_original_transform",control["ADDRESS_TRANSFORM.original.py"],"ADDRESS_TRANSFORM.original.py")
 X=module("_r47_address_combined_rebase",control["REBASE.py"],"REBASE.py");proof["structural"]=X.verify(S,U,A,Ds,I)
 inv=json.loads(control["DIRECTORY_MODEL_INVERSE.json"])
 before=control["DIRECTORY_MODEL.original.py"];after=control["DIRECTORY_INLINE_MODEL.py"]
 need(before==inv["whole_before_utf8"].encode()and after==inv["whole_after_utf8"].encode()and pin(before)==inv["before"]and pin(after)==inv["after"],"whole directory model inverse endpoints")
 current=before
 for e in inv["edits"]:
  old=e["before_utf8"].encode();new=e["after_utf8"].encode();need(current.count(old)==1,"unique forward model edit");current=current.replace(old,new,1)
 need(current==after,"whole model forward equality")
 for e in reversed(inv["edits"]):
  old=e["before_utf8"].encode();new=e["after_utf8"].encode();need(current.count(new)==1,"unique reverse model edit");current=current.replace(new,old,1)
 need(current==before,"whole original model restored")
 proof["directory_control_inverse"]=inv
 vm=control["SOURCE_MODEL.original.py"]
 UM=module("_r47_address_combined_unroll_model",control["UNROLL_MODEL.original.py"],"UNROLL_MODEL.original.py")
 AM=module("_r47_address_combined_inline_model",control["ADDRESS_MODEL.original.py"],"ADDRESS_MODEL.original.py")
 DM=module("_r47_address_combined_original_directory",before,"DIRECTORY_MODEL.original.py")
 IM=module("_r47_address_combined_inline_directory",after,"DIRECTORY_INLINE_MODEL.py")
 proof["original_unroll"]=UM.verify(U,vm);proof["original_address"]=AM.verify(A,vm)
 proof["directory_unroll"]=DM.verify(Ds,U,vm);proof["directory_address"]=IM.verify(Ds,A,vm)
 for name,negative in(("original_unroll",5),("original_address",10)):
  p=proof[name];need(len(p["controls"])==202 and len(p["mutation_controls"])==negative and p["status"]=="PASS_202_FULL_HIA_READ_CONTROLS","original complete reader population "+name)
 for name in("directory_unroll","directory_address"):
  p=proof[name];need(p["cases"]==338 and len(p["negative_controls"])==6 and p["status"]=="PASS_COMPLETE_DIRECTORY_HIA_COMPONENT_ONLY","whole directory population "+name)
 joined=[]
 reader_fields=("function","memory_limit","failure_phase","live_slots_decimal","pointer_decimal","outcome","whole_state","byte_read_addresses","reads","before_steps","before_calls")
 for a,b in zip(proof["original_unroll"]["controls"],proof["original_address"]["controls"],strict=True):
  need(all(a[k]==b[k]for k in reader_fields),"same original execution and complete observable reader result")
  need(b["after_calls"]=={S["function"]:1}and a["after_steps"]>=b["after_steps"],"exact removed address calls")
  joined.append(dict(identity={k:a[k]for k in("live_slots_decimal","pointer_decimal","memory_limit")},whole_memory=a["whole_state"],outcome=a["outcome"],ordered_reads=a["byte_read_addresses"],unroll_steps=a["after_steps"],inline_steps=b["after_steps"],unroll_calls=a["after_calls"],inline_calls=b["after_calls"],same_complete_original_endpoint=True))
 proof["reader_transitive_relation"]=dict(cases=joined,all202_exact=True,both_original_models_executed=True)
 joined_directory=[]
 fields=("index_decimal","directory_word_decimal","memory_limit","directory_address_decimal","outcome","whole_state","read_addresses","reads","before_steps","before_calls")
 for a,b in zip(proof["directory_unroll"]["controls"],proof["directory_address"]["controls"],strict=True):
  need(all(a[k]==b[k]for k in fields),"same complete directory baseline and observables")
  need(a["after_steps"]-b["after_steps"]==1 and b["removed_blocks"]==a["removed_blocks"]+1,"exact extra plain address block removed")
  ac=dict(a["after_calls"]);need(ac.pop("object_address")==1 and ac==b["after_calls"],"exact extra plain address call removed")
  joined_directory.append(dict(identity={k:a[k]for k in("index_decimal","directory_word_decimal","memory_limit")},outcome=a["outcome"],whole_memory=a["whole_state"],ordered_reads=a["read_addresses"],unroll_steps=a["after_steps"],inline_steps=b["after_steps"],one_address_call_and_block_removed=True))
 proof["directory_transitive_relation"]=dict(cases=joined_directory,all338_exact=True,both_complete_models_executed=True)
 for label,e in Q["parent"].items():
  if isinstance(e,dict)and "path"in e:inputs[e["path"]]=pin(read(e["path"],e))
 runtime=read(Q["parent"]["runtime"]["path"],Q["parent"]["runtime"]);unit=read(Q["parent"]["unit"]["path"],Q["parent"]["unit"])
 nr,nu,relation=X.apply(runtime,unit,S,U,A,Ds,I);proof["source_relation"]=relation
 br=read(Q["builder"]["path"],Q["builder"]);inputs[Q["builder"]["path"]]=pin(br)
 B=module("_r47_address_combined_original_builder",br,Q["builder"]["path"]);need(B.LIMITS==Q["original_limits"],"all14 original source and backend limits")
 p=B.parse_source(unit,unit=True);a=B.parse_source(nu,unit=True);rp=B.parse_source(runtime);ra=B.parse_source(nr)
 need(p["signatures"]==a["signatures"]and p["imports"]==a["imports"]and p["exports"]==a["exports"],"all unit ABI import export bytes")
 need(set(p["definitions"])==set(a["definitions"])and [n for n in p["definitions"]if p["definitions"][n]!=a["definitions"][n]]==[S["function"]],"one actual unit function changes")
 need(set(rp["definitions"])==set(ra["definitions"])and len(ra["definitions"])==4459 and [n for n in rp["definitions"]if rp["definitions"][n]!=ra["definitions"][n]]==[S["function"]],"all4458 other runtime bodies unchanged")
 need(p["instructions"]==8106 and a["instructions"]==8182<=8192 and p["blocks"]==1626 and a["blocks"]==1628 and len(a["signatures"])==256 and len(nu)<=1048576,"exact original parser capacities")
 need(ra["instructions"]==rp["instructions"]+76 and ra["blocks"]==rp["blocks"]+2 and ra["functions"]==rp["functions"],"complete runtime exact structural delta")
 need(a["definitions"][S["function"]]==S["after"]["whole_utf8"].encode()and a["definitions"][S["query_function"]]==S["unchanged_query"]["whole_utf8"].encode(),"actual reader and unchanged whole combined query")
 for name,e in {"getw":A["canonical"],**A["dependencies"]}.items():need(rp["definitions"][name]==ra["definitions"][name]==e["whole_utf8"].encode(),"all original canonical/address dependencies unchanged")
 unit_entry=put("candidate/scan3920v1_27.hepta",nu);runtime_entry=put("candidate/runtime.hepta",nr)
 proof["source_relation"].update(original_builder=Q["builder"],all14_limits=Q["original_limits"],unit_before=dict(instructions=p["instructions"],blocks=p["blocks"],functions=p["functions"]),unit_after=dict(instructions=a["instructions"],blocks=a["blocks"],functions=a["functions"]),remaining_unit_instruction_slots=10,runtime_before=dict(instructions=rp["instructions"],blocks=rp["blocks"],functions=rp["functions"]),runtime_after=dict(instructions=ra["instructions"],blocks=ra["blocks"],functions=ra["functions"]),actual_reader_and_query_bodies_equal=True,unchanged_runtime_bodies=4458)
 need(all(pin(read(path))==e for path,e in inputs.items()),"all original complete physical inputs unchanged")
 need(all(read(D/"controls"/name)==b for name,b in control.items()),"all original complete controls unchanged")
 raw=enc(proof);packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,"whole proof roundtrip")
 R.update(status="PASS_ADDRESS_COMBINED_COMPLETE_HIA_AND_ORIGINAL_SOURCE_RELATIONS",proof=dict(file=put("COMPLETE_PROOF.json.zlib",packed),decoded=pin(raw)),candidate=dict(runtime=runtime_entry,unit=unit_entry),original_reader_cases=202,original_reader_mutants=5,address_reader_cases=202,address_reader_mutants=10,original_directory_cases=338,original_directory_mutants=6,address_directory_cases=338,address_directory_mutants=6,source_relation=proof["source_relation"],all_physical_inputs=inputs,all_inputs_unchanged=True,component_only=True);rc=0
except Exception as e:R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
R.update(exit_code=rc,elapsed_seconds=time.monotonic()-started,CPU_seconds=time.process_time()-cpu)
rp=put("REPORT.json",R)
print(json.dumps(dict(status=R["status"],exit_code=rc,report=rp,elapsed_seconds=R["elapsed_seconds"],error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(rc)
