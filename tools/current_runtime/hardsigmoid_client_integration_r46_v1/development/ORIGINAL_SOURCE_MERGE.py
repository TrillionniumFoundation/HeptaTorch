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

import ast
O=Path(q["output"]);need(not O.exists(),"fresh merged client");O.mkdir(parents=True)
H=json.loads(bind(q["hard_source"]["path"],q["hard_source"]))
A=json.loads(bind(q["assign_source"]["path"],q["assign_source"]))
M=json.loads(bind(q["method_source"]["path"],q["method_source"]))
need(H["complete14_client_inverse"]and A["all14_bytes_modes_inverse"]and M["complete14_client_inverse"],"three whole-client source proofs")
hp=Path(H["client14"]);mp=Path(q["method_client"])
need(members(hp)==sorted(H["client_after"])and members(mp)==sorted(M["after"])and len(M["after"])==14,"complete parent memberships")
base={n:bind(p["path"],p)for n,p in A["client_before"].items()}
hard={n:bind(hp/n,p)for n,p in H["client_after"].items()}
assign={n:bind(p["path"],p)for n,p in A["client_after"].items()}
method={n:bind(mp/n,p)for n,p in M["after"].items()}
need(set(base)==set(hard)==set(assign)==set(method)and len(base)==14,"same whole14 paths")
for n,b in base.items():
 need(pin(b)==H["client_before"][n]==M["before"][n],"one exact common parent "+n)
deltas=[]
for d in H["client_deltas"]:
 before=bind(d["before"]["path"],d["before"]);after=bind(d["after"]["path"],d["after"])
 deltas.append((d["module"],before,after,d["label"]))
reversed_hard=dict(hard)
for n,b,a,label in reversed(deltas):
 need(reversed_hard[n].count(a)==1,"unique whole hard delta "+label)
 reversed_hard[n]=reversed_hard[n].replace(a,b,1)
need(reversed_hard==base,"all whole Hardsigmoid client inverse")
amethods={}
for name,d in A["whole_methods"].items():
 b=bind(d["before"]["path"],d["before"]);a=bind(d["after"]["path"],d["after"]);amethods[name]=(b,a)
def assign_into(files):
 result=dict(files);n="heptatorch/nn.py"
 for name,(b,a)in amethods.items():
  need(result[n].count(b)==1 and a not in result[n],"unique complete assignment method "+name)
  result[n]=result[n].replace(b,a,1)
 return result
need(assign_into(base)==assign,"whole assign parent reproduction")
added=M["whole_added_block"].encode()
need(pin(added)["bytes"]==402,"same complete method block")
def methods_into(files):
 result=dict(files);n="heptatorch/_tensor.py";body=result[n];t=ast.parse(body);c=next(x for x in t.body if isinstance(x,ast.ClassDef)and x.name=="Tensor")
 need(not any(isinstance(x,ast.FunctionDef)and x.name in("softmax","log_softmax")for x in c.body),"new method names absent")
 anchor=next(x for x in c.body if isinstance(x,ast.FunctionDef)and x.name=="copy_");rows=body.splitlines(keepends=True)
 result[n]=b"".join(rows[:anchor.lineno-1])+added+b"".join(rows[anchor.lineno-1:])
 need(result[n].count(added)==1 and result[n].replace(added,b"",1)==body,"complete method insertion inverse")
 return result
need(methods_into(base)==method,"whole tensor-method parent reproduction")
final=methods_into(assign_into(hard))
inverse=dict(final);inverse["heptatorch/_tensor.py"]=inverse["heptatorch/_tensor.py"].replace(added,b"",1)
for name,(b,a)in reversed(list(amethods.items())):
 need(inverse["heptatorch/nn.py"].count(a)==1,"unique assignment inverse "+name)
 inverse["heptatorch/nn.py"]=inverse["heptatorch/nn.py"].replace(a,b,1)
need(inverse==hard,"whole14 inverse to Hardsigmoid parent")
canonical=methods_into(assign_into(base))
for n,b,a,label in deltas:
 need(canonical[n].count(b)==1,"complete hard forward delta after independent merges "+label)
 canonical[n]=canonical[n].replace(b,a,1)
need(canonical==final,"all three complete component deltas commute")
for name in base:
 if name not in("heptatorch/_tensor.py","heptatorch/nn.py"):
  need(final[name]==hard[name],"other12 hard client files unchanged")
def stripped_tree(raw,cls,names):
 t=ast.parse(raw);c=next(x for x in t.body if isinstance(x,ast.ClassDef)and x.name==cls)
 c.body=[x for x in c.body if not(isinstance(x,ast.FunctionDef)and x.name in names)]
 return ast.dump(t,include_attributes=False)
need(stripped_tree(final["heptatorch/_tensor.py"],"Tensor",("softmax","log_softmax"))==ast.dump(ast.parse(hard["heptatorch/_tensor.py"]),include_attributes=False),"all other Tensor AST unchanged")
need(stripped_tree(final["heptatorch/nn.py"],"Module",tuple(amethods))==stripped_tree(hard["heptatorch/nn.py"],"Module",tuple(amethods)),"all other Module AST unchanged")
C=O/"client14";after={}
for n,b in final.items():
 p=C/n;p.parent.mkdir(parents=True,exist_ok=True);compile(b,str(p),"exec",dont_inherit=True,optimize=0)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete client write");f.flush();os.fsync(f.fileno())
 os.chmod(p,stat.S_IMODE((hp/n).stat().st_mode));need(read(p)[0]==b,"complete client readback")
 after[n]={"path":str(p),**pin(b)}
need(members(C)==sorted(after),"complete final membership")
native=q["native"];bind(native["path"],native)
for p,v in list(watch.items()):need(read(p)[1]==v,"all original inputs unchanged")
proof={"schema":"heptatorch.hardsigmoid-state-assign-tensor-methods.client-merge.r46.v1","status":"PASS_COMPLETE_CLIENT14_SOURCE_MERGE","component_proofs":{"hardsigmoid":q["hard_source"],"assign":q["assign_source"],"tensor_methods":q["method_source"]},"client14":str(C),"before":{n:{"path":str(hp/n),**pin(b)}for n,b in hard.items()},"after":after,"complete_parent_inverse":True,"all_three_complete_component_deltas_commute":True,"all12_other_hardsigmoid_client_files_unchanged":True,"all_other_Tensor_and_Module_AST_unchanged":True,"new_methods":["Tensor.softmax","Tensor.log_softmax"],"replaced_methods":["Module.load_state_dict","Module._load_from_state_dict"],"native":native,"native_image_modified":False,"runtime_arithmetic_added_in_Python":False,"native_execution_performed":False,"full_pytorch_rewrite_complete":False,"input_snapshot":watch}
b=enc(proof);p=O/"SOURCE_PROOF.json";p.write_bytes(b);need(read(p)[0]==b,"source proof readback")
print(json.dumps({"source":{"path":str(p),**pin(b)},"client14":str(C),"native":native,"status":proof["status"],"after":after},sort_keys=True))
