import hashlib,io,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"path stable")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if expected is not None:need(v["sha256"]==expected if isinstance(expected,str)else pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"bound identity stable")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for n in ds:need(not(Path(d)/n).is_symlink(),"direct directory")
  out.extend(str((Path(d)/n).relative_to(p))for n in fs)
 return sorted(out)

R=Path(q["root"]);R.mkdir(parents=True,mode=0o700,exist_ok=False)
def put(name,raw):
 p=R/name
 with p.open("xb")as f:need(f.write(raw)==len(raw),"whole output");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==raw,"whole readback");return {"path":str(p),**pin(raw)}
put("controller.py",q["controller"].encode());put("REQUEST.json",enc(q))
reports={k:json.loads(bind(v["path"],v))for k,v in q["reports"].items()}
ref,old,new=reports["reference"],reports["baseline"],reports["candidate"]
need(ref["backend"]=="torch"and ref["count"]==ref["executed"]==44 and ref["torch"]==q["oracle"],"actual full fixed Torch44")
need(old["backend"]==new["backend"]=="native"and old["count"]==new["count"]==44,"full native44")
need([x["id"]for x in ref["cases"]]==[x["id"]for x in old["cases"]]==[x["id"]for x in new["cases"]],"exact complete order")
checks=[];failures=[]
for r,b,n in zip(ref["cases"],old["cases"],new["cases"]):
 difference=[k for k in sorted(set(r["semantic"])|set(n["semantic"]))if r["semantic"].get(k)!=n["semantic"].get(k)]
 lifetime=n.get("ownership",{}).get("only_descriptor_pages_remain")is True
 wire=n.get("wire_owner_replay",{}).get("equal")is True
 readonly=all(x.get("complete_owner_readonly")is True and x.get("all8_tables_and84_words")is True for x in n["query_checks"])and len(n["query_checks"])==2
 passed=n["status"]=="PASS_EXECUTION"and not difference and lifetime and wire and readonly and not n["cleanup_errors"]
 if b["scope"]=="direct":need(b["status"]=="PASS_EXECUTION"and b["semantic"]==r["semantic"],"original direct24")
 else:need(b["status"]=="FAIL_EXECUTION"and b["phase"]=="first_query"and b["error"]["native_status"]==7 and b["query_checks"][0]["complete_raw_and_pointer_rollback"]is True,"original named-group refusal")
 need(b.get("ownership",{}).get("only_descriptor_pages_remain")is True and b.get("wire_owner_replay",{}).get("equal")is True and not b["cleanup_errors"],"baseline full lifetime/replay")
 row={"id":n["id"],"scope":n["scope"],"pass":passed,"different_semantic_fields":difference,"whole_semantic_dictionary_equal":not difference,"complete_query_readonly":readonly,"complete_lifetime":lifetime,"full_wire_owner_replay":wire,"before_status":b["status"],"after_status":n["status"]}
 checks.append(row)
 if not passed:failures.append(row)
proof=json.loads(bind(q["source_proof"]["path"],q["source_proof"]));need(proof["status"]=="PASS_COMPLETE_47_FORWARD_47_REVERSE"and proof["source_47_files_and_modes_equal"]is True and proof["inputs_unchanged"]is True and proof["native_executions"]==0,"complete current47 source derivation")
need(len(proof["forward"])==len(proof["reverse"])==47 and proof["source"]==q["candidate"],"exact source populations")
need([p["name"]for p in proof["processes"]]==["forward","reverse"]and all(p["exit"]==0 and p["stderr"]["bytes"]==0 for p in proof["processes"]),"actual source forward/reverse processes")
for name,p in proof["forward"].items():
 original=Path(q["candidate"])/name;restored=Path(proof["forward_output"])/name;need(bind(original,p)==bind(restored,p)and stat.S_IMODE(original.stat().st_mode)==stat.S_IMODE(restored.stat().st_mode),"complete current forward bytes/modes")
for name,p in proof["reverse"].items():bind(Path(proof["reverse_output"])/name,p)
for path,p in proof["inputs"].items():bind(Path(path),p);need(read(Path(path))[1]==p,"original source input nine-field identity")
contract=json.loads(bind(q["source_contract"]["path"],q["source_contract"]));need(contract==q["source_contract_value"],"complete unchanged source contract")
build=json.loads(bind(q["build"]["path"],q["build"]));need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["objects_reused"]is False and build["functions"]==4073 and build["units_planned"]==43 and build["limits"]==q["limits"],"exact actual cold")
need(len(build["processes"])==44 and all(x.get("started")and x.get("exit_code")==0 and x.get("stdout_EOF")and x.get("stderr_EOF")and x.get("stderr_bytes")==0 for x in build["processes"]),"all actual44 native processes")
need(new["image"]==q["image"]and q["image"]["sha256"]==build["native_sha256"]and q["image"]["bytes"]==build["native_bytes"],"same native image");bind(q["image"]["path"],q["image"])
for name,p in q["client14"].items():bind(Path(q["client"])/name,p)
for p,w in watch.items():need(read(p)[1]==w,"all byte/nine-field stable")
result={"schema":"heptatorch.f64-group-gradfn.qualification44.r43.v1","status":"PASS_F64_GROUP_44"if not failures else"FAILURES_PRESERVED","count":44,"passed":sum(x["pass"]for x in checks),"failed":failures,"comparisons":checks,"native":q["image"],"source_proof":q["source_proof"],"functions":4073,"units":43,"external_calls":q["external_calls_after"],"baseline":{"passed":24,"group_refusals":20,"report":q["reports"]["baseline"]},"oracle":ref["torch"],"all_bound_inputs_bytes_and_nine_fields_unchanged":True,"inputs":watch,"full_pytorch_rewrite_complete":False,"default_promoted":False}
report=put("REPORT.json",enc(result));print(json.dumps({k:v for k,v in result.items()if k not in("inputs","comparisons")}|{"report":report},sort_keys=True),flush=True);sys.exit(bool(failures))
