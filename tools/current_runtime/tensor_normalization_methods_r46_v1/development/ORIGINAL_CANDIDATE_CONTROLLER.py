import hashlib,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);STAT_KEYS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in STAT_KEYS};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in STAT_KEYS},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in STAT_KEYS}and len(b)==st.st_size,"path stable");return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if isinstance(expected,str):need(pin(b)["sha256"]==expected,"bound digest "+str(p))
 elif expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"same physical input")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for name in ds:need(not(Path(d)/name).is_symlink(),"direct directory")
  out.extend(str((Path(d)/name).relative_to(p))for name in fs)
 return sorted(out)

import ast,math,subprocess,struct,time
O=Path(q["output"]);need(not O.exists(),"fresh method candidate");O.mkdir(parents=True)
C=q["controls"];R=json.loads(bind(C["report"]["path"],C["report"]));P=json.loads(bind(C["plan"]["path"],C["plan"]));bind(C["worker"]["path"],C["worker"]);oracle=json.loads(bind(C["torch"]["path"],C["torch"]));bind(C["baseline"]["path"],C["baseline"])
need(R["torch_observed"]==R["missing_methods"]==R["owner_and_fresh_replay"]==200 and len(P["cases"])==200,"fixed real reference and original baseline")
bind(q["native"]["path"],q["native"]);bind(q["owner"]["path"],q["owner"])
base=Path(q["client"]);candidate=O/"client14";need(members(base)==sorted(q["client_pins"])and len(q["client_pins"])==14,"whole original client14")
old={n:bind(base/n,p)for n,p in q["client_pins"].items()}
name="heptatorch/_tensor.py";before=old[name];tree=ast.parse(before);cls=next(x for x in tree.body if isinstance(x,ast.ClassDef)and x.name=="Tensor")
need(not any(isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))and x.name in("softmax","log_softmax") for x in cls.body),"two methods absent")
at=next(x.lineno for x in cls.body if isinstance(x,ast.FunctionDef)and x.name=="copy_");lines=before.splitlines(keepends=True)
added=b'    def softmax(self, dim, dtype=None):\n        """Apply native softmax along an explicit dimension."""\n        from ._functional import softmax\n        return softmax(self, dim, dtype=dtype)\n\n    def log_softmax(self, dim, dtype=None):\n        """Apply native log-softmax along an explicit dimension."""\n        from ._functional import log_softmax\n        return log_softmax(self, dim, dtype=dtype)\n\n'
after=b"".join(lines[:at-1])+added+b"".join(lines[at-1:]);need(after.count(added)==1 and after.replace(added,b"",1)==before,"complete file inverse")
t=ast.parse(after);c=next(x for x in t.body if isinstance(x,ast.ClassDef)and x.name=="Tensor");new=[x for x in c.body if isinstance(x,ast.FunctionDef)and x.name in("softmax","log_softmax")];need([x.name for x in new]==["softmax","log_softmax"],"exact added methods")
c.body=[x for x in c.body if x not in new];need(ast.dump(t,include_attributes=False)==ast.dump(tree,include_attributes=False),"all other client AST unchanged")
compile(after,str(candidate/name),"exec",dont_inherit=True,optimize=0)
final={**old,name:after};proof_methods={}
for node in new:
 body=b"".join(after.splitlines(keepends=True)[node.lineno-1:node.end_lineno]);proof_methods[node.name]={"whole_source":body.decode(),**pin(body)}
for rel,b in final.items():
 p=candidate/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,stat.S_IMODE((base/rel).stat().st_mode));need(read(p)[0]==b,"whole candidate client readback")
need(members(candidate)==sorted(final),"whole candidate membership")
proof={"schema":"heptatorch.tensor-normalization-methods.source.r46.v1","status":"PASS_TWO_COMPLETE_METHODS_ONLY","before":q["client_pins"],"after":{n:pin(b)for n,b in final.items()},"changed_file":name,"added_methods":proof_methods,"whole_added_block":added.decode(),"complete_file_inverse":True,"complete14_client_inverse":True,"all_other_client_AST_unchanged":True,"all13_other_client_files_byte_identical":True,"runtime_arithmetic_added_in_Python":False,"native_unchanged":q["native"],"native_cold_build_executed":False,"source6_dependency_commit":"08d24386004824ef82ee2fc575f6206f11f26cce","fixed200_plan":C["plan"],"fixed_reference":C["torch"],"baseline":C["baseline"],"full_pytorch_rewrite_complete":False}
proofpath=O/"SOURCE_PROOF.json";proofpath.write_bytes(enc(proof));bind(proofpath)
env=os.environ.copy();env.pop("ATEN_CPU_CAPABILITY",None);env["OMP_NUM_THREADS"]="1";env["MKL_NUM_THREADS"]="1"
argv=["/usr/bin/python3","-I","-B","-S",C["worker"]["path"],"--backend","native","--plan",C["plan"]["path"],"--output",str(O/"actual"),"--client",str(candidate),"--native",q["native"]["path"],"--expected",q["native"]["sha256"]];start=time.monotonic()
with(O/"stdout.bin").open("xb")as out,(O/"stderr.bin").open("xb")as err:proc=subprocess.run(argv,stdout=out,stderr=err,env=env,timeout=600)
process={"argv":argv,"exit_code":proc.returncode,"seconds":time.monotonic()-start,"stdout":pin(bind(O/"stdout.bin")),"stderr":pin(bind(O/"stderr.bin")),"stdout_EOF":True,"stderr_EOF":True}
A=json.loads(bind(O/"actual/REPORT.json"));need([r["id"]for r in A["cases"]]==[c["id"]for c in P["cases"]]==[r["id"]for r in oracle["cases"]],"same complete200 original order")
def compare(expected,actual,path=()):
 diffs=[];maximum=0.0;count=0
 if isinstance(expected,dict):
  if not isinstance(actual,dict)or set(expected)!=set(actual):return [{"path":list(path),"expected_keys":sorted(expected),"actual_keys":sorted(actual)if isinstance(actual,dict)else str(type(actual))}],0.,0
  for key in expected:
   if key=="raw"and path and path[0]in("output","input_gradient"):
    dtype=expected["dtype"];fmt="f"if dtype=="torch.float32"else"d";a=bytes.fromhex(expected[key]);b=bytes.fromhex(actual[key])
    if len(a)!=len(b):diffs.append({"path":list(path)+[key],"expected_bytes":len(a),"actual_bytes":len(b)});continue
    size=struct.calcsize(fmt);left=struct.unpack("<"+str(len(a)//size)+fmt,a);right=struct.unpack("<"+str(len(b)//size)+fmt,b);tol=P["numerical_tolerances"][dtype]
    for i,(x,y)in enumerate(zip(left,right)):
     count+=1
     if math.isfinite(x)and math.isfinite(y):maximum=max(maximum,abs(x-y));ok=abs(x-y)<=tol["atol"]+tol["rtol"]*abs(x)
     else:ok=(math.isnan(x)and math.isnan(y))or x==y
     if not ok:diffs.append({"path":list(path)+[key,i],"expected":repr(x),"actual":repr(y)})
   else:
    ds,ma,co=compare(expected[key],actual[key],path+(key,));diffs+=ds;maximum=max(maximum,ma);count+=co
 elif isinstance(expected,list):
  if not isinstance(actual,list)or len(expected)!=len(actual):return[{"path":list(path),"expected":expected,"actual":actual}],0.,0
  for i,(x,y)in enumerate(zip(expected,actual)):
   ds,ma,co=compare(x,y,path+(i,));diffs+=ds;maximum=max(maximum,ma);count+=co
 elif expected!=actual:diffs.append({"path":list(path),"expected":expected,"actual":actual})
 return diffs,maximum,count
rows=[]
for expected,actual in zip(oracle["cases"],A["cases"]):
 differences,maximum,count=compare(expected.get("observation"),actual.get("observation"))
 complete=actual["status"]=="PASS_OBSERVATION"and actual.get("audit")is True and actual.get("owner",{}).get("only_descriptor_pages_remain")is True and actual.get("replay",{}).get("all_wire_bytes_equal")is True
 rows.append({"id":actual["id"],"passed":not differences and complete,"numerical_fields":count,"maximum_absolute_difference":maximum,"owner_and_fresh_replay":complete,"differences":differences,"runtime_errors":{k:actual[k]for k in("error","cleanup_error","replay_error","close_error")if k in actual}})
for name,b in final.items():need(read(candidate/name)[0]==b,"candidate source unchanged")
for p,v in list(watch.items()):need(read(p)[1]==v,"all original and frozen inputs unchanged")
comparison={"cases":200,"passed":sum(r["passed"]for r in rows),"owner_and_fresh_replay":sum(r["owner_and_fresh_replay"]for r in rows),"numerical_fields":sum(r["numerical_fields"]for r in rows),"maximum_absolute_difference":max(r["maximum_absolute_difference"]for r in rows),"tolerances":P["numerical_tolerances"],"rows":rows,"plan":C["plan"],"reference":C["torch"],"actual":{"path":str(O/"actual/REPORT.json"),**pin(read(O/"actual/REPORT.json")[0])}}
cp=O/"COMPARISON.json";cp.write_bytes(enc(comparison))
report={"schema":"heptatorch.tensor-normalization-methods.qualification.r46.v1","status":"PASS_FIXED200"if comparison["passed"]==200 and proc.returncode==0 else"FAIL_FIXED200_PRESERVED","source":{"path":str(proofpath),**pin(read(proofpath)[0])},"comparison":{"path":str(cp),**pin(read(cp)[0])},"native":q["native"],"client14":str(candidate),"process":process,"cases":200,"passed":comparison["passed"],"owner_and_fresh_replay":comparison["owner_and_fresh_replay"],"numerical_fields":comparison["numerical_fields"],"maximum_absolute_difference":comparison["maximum_absolute_difference"],"input_snapshot":watch,"full_pytorch_rewrite_complete":False}
rp=O/"REPORT.json";rp.write_bytes(enc(report));print(json.dumps({"report":{"path":str(rp),**pin(read(rp)[0])},"status":report["status"],"comparison":report["comparison"],"source":report["source"],"cases":200,"passed":report["passed"],"owner_and_fresh_replay":report["owner_and_fresh_replay"],"numerical_fields":report["numerical_fields"],"maximum_absolute_difference":report["maximum_absolute_difference"],"failed_rows":[r for r in rows if not r["passed"]]},sort_keys=True));sys.exit(0 if report["status"]=="PASS_FIXED200"else 1)
