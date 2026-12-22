import ast,difflib,hashlib,json,os,stat,sys,traceback
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);os.umask(0o077)
if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise SystemExit("isolated unoptimized frontend builder required")
if not O.is_absolute()or O.exists():raise SystemExit("new absolute output required")
O.mkdir(parents=True,mode=0o700)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");inputs={};outputs={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def physical(p):return{k:str(getattr(p.lstat(),k))for k in F}
def read(p,expected=None):
 p=Path(p);s=p.lstat();need(p.is_absolute()and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"single regular direct path")
 before=physical(p);b=p.read_bytes();row={**pin(b),"physical":before};need(before==physical(p),"stable full input")
 if expected:need(all(row[k]==expected[k]for k in("bytes","sha256")),"exact input pin")
 need(str(p)not in inputs or inputs[str(p)]==row,"input unchanged");inputs[str(p)]=row;return b
def put(rel,b):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback");outputs[str(p)]={**pin(b),"physical":physical(p)};return{"path":str(p),**pin(b)}
put("run.py",q["script"].encode());put("request.json",js(q))
try:
 idxraw=read(q["index"]["path"],q["index"]);index=json.loads(idxraw);need(len(index)==13,"fixed13")
 put("original/CLIENT_INPUTS.json",idxraw);fresh_index={};old=q["delta"]["old"].encode();new=q["delta"]["new"].encode()
 need(pin(old)==index["_tensor.py"],"full transported original Tensor pin")
 forward=old
 for e in q["delta"]["literals"]:
  a=e["old"].encode();b=e["new"].encode();need(forward.count(a)==1,"unique forward literal");forward=forward.replace(a,b,1)
 need(forward==new,"full literal forward")
 back=new
 for e in reversed(q["delta"]["literals"]):
  a=e["old"].encode();b=e["new"].encode();need(back.count(b)==1,"unique reverse literal");back=back.replace(b,a,1)
 need(back==old,"full literal inverse")
 ot=ast.parse(old);nt=ast.parse(new);compile(nt,"candidate/_tensor.py","exec")
 def module_map(t):
  result={}
  for x in t.body:
   if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):key=(type(x).__name__,x.name)
   elif isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name):key=("Assign",x.targets[0].id)
   else:key=("Other",len(result))
   need(key not in result,"unique top-level AST key");result[key]=x
  return result
 a=module_map(ot);b=module_map(nt);allowed={("ClassDef","SumBackward1"),("ClassDef","Tensor"),("Assign","_GRAD_NODE_TYPES")}
 need(set(b)-set(a)=={("ClassDef","SumBackward1")}and not(set(a)-set(b)),"only public Node class added")
 for key,value in a.items():
  if key not in allowed:need(ast.dump(value,include_attributes=False)==ast.dump(b[key],include_attributes=False),"other complete AST unchanged "+str(key))
 oc=a[("ClassDef","Tensor")];nc=b[("ClassDef","Tensor")];need(len(oc.body)==len(nc.body),"same Tensor members")
 for x,y in zip(oc.body,nc.body):
  if isinstance(x,ast.FunctionDef)and x.name=="_reduce":need(isinstance(y,ast.FunctionDef)and y.name=="_reduce","same reduction method")
  else:need(ast.dump(x,include_attributes=False)==ast.dump(y,include_attributes=False),"other Tensor member unchanged")
 changed=[]
 for name,p in index.items():
  raw=read(Path(q["bindings"])/name,p);candidate=new if name=="_tensor.py"else raw
  if name=="_tensor.py":need(raw==old,"actual full original Tensor");changed.append(name)
  ast.parse(candidate);put("original/client/heptatorch/"+name,raw);put("client/heptatorch/"+name,candidate);fresh_index[name]=pin(candidate)
 ip=put("CLIENT_INPUTS.json",js(fresh_index));put("literal-edits.json",js(q["delta"]["literals"]));put("source.patch","".join(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),fromfile="original/_tensor.py",tofile="candidate/_tensor.py")).encode())
 put("scope.json",js(q["scope"]))
 for p,r in list(inputs.items()):read(p,r)
 for p,r in outputs.items():need(pin(Path(p).read_bytes())=={k:r[k]for k in("bytes","sha256")}and physical(Path(p))==r["physical"],"all output bytes and nine fields stable")
 report={"schema":"heptatorch.sum-overloads32.frontend.r40.v1","status":"PASS_SOURCE_ONLY","modules":13,"changed":changed,"unchanged":12,"original":pin(old),"candidate":pin(new),"literal_edits":len(q["delta"]["literals"]),"all_other_Tensor_members_and_top_level_AST_unchanged":True,"full_inverse":True,"index":ip,"inputs":inputs,"outputs":outputs,"scope":q["scope"],"Torch_executed":False,"native_executed":False,"qualification_transferred":False,"all_17_gates":"HOLD"}
 rp=put("report.json",js(report));print(json.dumps({"report":rp,"index":ip,"candidate":report["candidate"],"status":report["status"]}),flush=True)
except BaseException:
 put("failure.json",js({"status":"FAIL","traceback":traceback.format_exc()}));raise
