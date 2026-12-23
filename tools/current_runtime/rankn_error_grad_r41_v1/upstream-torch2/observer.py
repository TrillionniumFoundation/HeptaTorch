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
  rank=case["rank"];shape=(1,)*(rank-2)+(2,3)
  leaf=tensor([1.+2.**-40,-2.,.5,-0.,2.**-500,-1.],shape,True)
  output=leaf*leaf;output.retain_grad();seed=torch.ones_like(output)
  output.backward(seed,retain_graph=True)
  leaf_grad=leaf.grad;output_grad=output.grad
  need(leaf_grad is not None and output_grad is not None,"initial gradients published")
  leaf_before=pack(leaf_grad);output_before=pack(output_grad);old_version=leaf._version
  with torch.no_grad():leaf.fill_(9.)
  need(leaf._version==old_version+1,"no_grad mutation increments version once")
  try:output.backward(seed,retain_graph=True)
  except RuntimeError as error:
   message=str(error);need("modified by an inplace operation" in message,"Saved Version error")
  else:raise AssertionError("Saved Version mutation unexpectedly succeeded")
  need(leaf.grad is leaf_grad and pack(leaf_grad)==leaf_before,"Saved Version refusal preserves leaf gradient")
  need(pack(output_grad)==output_before,"old retained output alias unchanged")
  need(output.grad is not None,"current retained output gradient remains public")
  row.update(status="PASS",observation={"rank":rank,"no_grad_fill_succeeded":True,"version_before":old_version,"version_after":leaf._version,"leaf_gradient_unchanged":True,"leaf_gradient_identity_unchanged":True,"held_output_gradient_unchanged":True,"current_output_gradient_same_object":output.grad is output_grad,"exception_type":"RuntimeError","message":message,"leaf_gradient_hex":leaf_before,"old_output_gradient_hex":output_before,"current_output_gradient_hex":pack(output.grad)})
 except BaseException as error:row["error"]={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()}
 rows.append(row);print(json.dumps({"id":row["id"],"status":row["status"]}),flush=True)
for path,pin in list(watch.items()):need(read(path,pin)[1]==pin,"complete pinned inputs unchanged")
put(O/"inputs-after.json",watch);results=put(O/"case-results.json",rows)
passed=sum(r["status"]=="PASS"for r in rows);report={"schema":"heptatorch.f64-leaf-selfmul-saved-version.actual-torch2.r40.v1","status":"PASS_ACTUAL_TORCH2"if passed==2 else"FAILURES_PRESERVED","cases":2,"passed":passed,"failed":2-passed,"torch_version":torch.__version__,"torch_git_version":torch.version.git_version,"torch_module":str(torch.__file__),"torch_extension":str(torch._C.__file__),"python":sys.executable,"reference":results,"module_bytes_and_nine_fields_unchanged":True,"complete_installation_revalidated_this_run":False,"full_pytorch_rewrite_complete":False}
rp=put(O/"report.json",report);print(json.dumps({"status":report["status"],"reference":results,"report":rp}),flush=True);raise SystemExit(0 if passed==2 else 2)
