import hashlib,importlib,json,math,os,stat,struct,sys,traceback
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not any(t.is_symlink()for t in(p,*p.parents)),"direct single regular input")
 raw=p.read_bytes();ph={k:str(getattr(a,k))for k in P};need(ph=={k:str(getattr(p.lstat(),k))for k in P},"stable complete read")
 r={"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"physical":ph}
 if pin:need(all(r[k]==pin[k]for k in("bytes","sha256")),"pinned reference input")
 watch[str(p)]=r;return raw,r
def put(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def pack(t):
 vals=t.detach().contiguous().reshape(-1).tolist();return struct.pack("<"+str(len(vals))+"d",*vals).hex()
need(sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.no_site and not sys.flags.optimize,"actual Torch isolated site-enabled interpreter")
for p in q["modules"].values():read(p["path"],p)
torch=importlib.import_module("torch")
need(str(Path(torch.__file__).resolve())==q["modules"]["torch"]["path"] and str(Path(torch._C.__file__).resolve())==q["modules"]["torch_C"]["path"],"actual pinned Torch imports")
need(torch.__version__==q["torch_version"]and torch.version.git_version==q["torch_git_version"],"fixed actual Torch build")
O.mkdir(mode=0o700,parents=True,exist_ok=False);put(O/"request.json",q);put(O/"plan.json",q["plan"]);put(O/"inputs-before.json",watch)
def tensor(values,shape,tracked):return torch.tensor(values,dtype=torch.float64).reshape(shape).requires_grad_(tracked)
rows=[]
for case in q["plan"]:
 row={"id":case["id"],"status":"FAIL"}
 try:
  rank=case["rank"];shape=(1,)*(rank-2)+(2,3);base_shape=(1,)*(rank-2)+(1,3);steps=(3,)*(rank-2)+(0,1)
  base=tensor([1.,2.,3.],base_shape,True);view=torch.as_strided(base,shape,steps,0);view.retain_grad()
  seed=tensor(case["values"],shape,case["tracked"]);initial_seed_grad=None
  if case["existing_grad"]:
   seed.backward(torch.ones_like(seed));initial_seed_grad=seed.grad;need(initial_seed_grad is not None,"seed own gradient")
  seed_before={"hex":pack(seed),"version":seed._version,"requires_grad":seed.requires_grad,"is_leaf":seed.is_leaf,"grad_hex":None if seed.grad is None else pack(seed.grad)}
  events=[];previous_leaf=None;previous_retained=None
  for step in(1,2):
   view.backward(seed,retain_graph=step==1);leaf=base.grad;retained=view.grad
   need(leaf is not None and retained is not None and not leaf.requires_grad and not retained.requires_grad,"detached gradients")
   need(previous_leaf is None or leaf is previous_leaf,"leaf gradient identity");need(previous_retained is None or retained is not previous_retained,"retained gradient replacement")
   events.append({"step":step,"leaf_hex":pack(leaf),"retained_hex":pack(retained),"leaf_shape":list(leaf.shape),"retained_shape":list(retained.shape),"gradients_detached":True,"leaf_identity_stable":True,"retained_fresh_object":True})
   previous_leaf,previous_retained=leaf,retained
  seed_after={"hex":pack(seed),"version":seed._version,"requires_grad":seed.requires_grad,"is_leaf":seed.is_leaf,"grad_hex":None if seed.grad is None else pack(seed.grad)}
  need(seed_after==seed_before and seed.grad is initial_seed_grad,"external seed and own gradient unchanged")
  row.update(status="PASS",observation={"seed":seed_before,"events":events,"seed_unchanged":True,"seed_gradient_identity_preserved":True,"base_hex":pack(base),"view_hex":pack(view),"forward_version":base._version})
 except BaseException as e:row["error"]={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
 rows.append(row);print(json.dumps({"id":row["id"],"status":row["status"]}),flush=True)
for path,pin in list(watch.items()):need(read(path,pin)[1]==pin,"complete pinned inputs unchanged")
put(O/"inputs-after.json",watch);results=put(O/"case-results.json",rows)
passed=sum(r["status"]=="PASS"for r in rows);report={"schema":"heptatorch.f64-tracked-leaf-seed.actual-torch6.r40.v1","status":"PASS_ACTUAL_TORCH6"if passed==6 else"FAILURES_PRESERVED","cases":6,"passed":passed,"failed":6-passed,"torch_version":torch.__version__,"torch_git_version":torch.version.git_version,"torch_module":str(torch.__file__),"torch_extension":str(torch._C.__file__),"python":sys.executable,"reference":results,"module_bytes_and_nine_fields_unchanged":True,"complete_installation_revalidated_this_run":False,"full_pytorch_rewrite_complete":False}
rp=put(O/"report.json",report);print(json.dumps({"status":report["status"],"reference":results,"report":rp}),flush=True);raise SystemExit(0 if passed==6 else 2)
