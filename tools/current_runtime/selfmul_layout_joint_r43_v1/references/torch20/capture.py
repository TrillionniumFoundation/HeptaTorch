import argparse,gc,hashlib,json,os,platform,stat,struct,sys,traceback,weakref
from pathlib import Path
import torch
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def snapshot(t):
 raw=struct.pack("<"+"d"*t.numel(),*t.detach().reshape(-1).tolist())
 return{"shape":list(t.shape),"strides":list(t.stride()),"dtype":str(t.dtype).removeprefix("torch."),"requires_grad":t.requires_grad,"is_leaf":t.is_leaf,"version":t._version,"offset_bytes":t.storage_offset()*t.element_size(),"storage_bytes":t.untyped_storage().nbytes(),"raw_hex":raw.hex(),"base_is_none":t._base is None,"storage_identity":int(t.untyped_storage()._cdata),"object_identity":id(t),"device":str(t.device)}
def same_value(a,b):
 return all(a[k]==b[k]for k in("shape","strides","dtype","requires_grad","is_leaf","version","offset_bytes","storage_bytes","raw_hex","base_is_none","storage_identity","object_identity","device"))
def plan():
 return[{"id":"selfmul-nograd-rank"+str(rank)+"-"+parent+"-"+kind,"rank":rank,"parent":parent,"kind":kind}for rank in(5,64)for parent in("leaf","dense_view","transpose","broadcast","offset")for kind in("ownership","nested_restoration")]
def strides(shape):
 out=[];running=1
 for value in reversed(shape):out.append(running);running*=value
 return tuple(reversed(out))
def factory(values,shape,created,label):
 value=torch.tensor(values,dtype=torch.float64).reshape(shape).detach().requires_grad_(True)
 row=snapshot(value);need(row["base_is_none"]and row["is_leaf"]and row["requires_grad"]and row["version"]==0 and row["offset_bytes"]==0,"owned-root constructor domain")
 created.append({"label":label,"metadata":row});return value
def observe(case):
 rank=case["rank"];leaf_shape=(1,)*(rank-2)+(2,3);values=[2.0,-3.0,0.5,1.25,4.0,-0.25];created=[]
 leaf=factory(values,leaf_shape,created,"leaf");shape,step,offset,indices=leaf_shape,strides(leaf_shape),0,list(range(6))
 if case["parent"]=="transpose":shape=(1,)*(rank-2)+(3,2);step=(6,)*(rank-2)+(1,3);indices=[0,3,1,4,2,5]
 elif case["parent"]=="broadcast":step=(6,)*(rank-2)+(0,1);indices=[0,1,2,0,1,2]
 elif case["parent"]=="offset":shape=(1,)*(rank-2)+(2,2);step=(6,)*(rank-2)+(3,1);offset,indices=1,[1,2,4,5]
 parent=leaf if case["parent"]=="leaf"else leaf.as_strided(shape,step,offset)
 before=snapshot(parent);leaf_before=snapshot(leaf);need(torch.is_grad_enabled(),"initial gradient mode");gradients=None;mutation=None
 with torch.no_grad():
  need(not torch.is_grad_enabled(),"outer disabled")
  explicit=factory(values,leaf_shape,created,"explicit_requires_factory")
  output=parent*parent;out=snapshot(output)
  need(out["shape"]==list(shape)and out["dtype"]=="float64"and not out["requires_grad"]and out["is_leaf"]and out["base_is_none"]and output.grad is None,"actual untracked output")
  need(out["storage_identity"]!=before["storage_identity"]and out["version"]==0 and out["offset_bytes"]==0,"independent fresh native Torch result")
  if case["kind"]=="nested_restoration":
   with torch.enable_grad():
    need(torch.is_grad_enabled(),"inner enabled");tracked=explicit*explicit;need(tracked.requires_grad and not tracked.is_leaf and not tracked.retains_grad,"inner tracked graph")
    tracked.retain_grad();need(tracked.retains_grad,"native retention subscription")
   need(not torch.is_grad_enabled(),"outer restored");again=parent*parent;again_meta=snapshot(again)
   need(not again.requires_grad and again.is_leaf and again.grad is None and again_meta["raw_hex"]==out["raw_hex"],"restored disabled multiplication")
 need(torch.is_grad_enabled(),"outer exit")
 need(same_value(snapshot(parent),before)and same_value(snapshot(leaf),leaf_before),"all forward input metadata and bytes unchanged")
 if case["kind"]=="nested_restoration":
  incoming=torch.tensor([1.0]*6,dtype=torch.float64).reshape(leaf_shape).detach()
  tracked.backward(incoming)
  gradients={"explicit":snapshot(explicit.grad),"tracked":snapshot(tracked.grad),"seed":snapshot(incoming),"original_leaf_grad_is_none":leaf.grad is None,"retains_grad":tracked.retains_grad}
  need(leaf.grad is None and same_value(snapshot(output),out),"later tracked backward leaves original no-grad result untouched")
 else:
  with torch.no_grad():leaf.fill_(9.0)
  leaf_after=snapshot(leaf);parent_after=snapshot(parent);output_after=snapshot(output)
  need(leaf_after["version"]==leaf_before["version"]+1 and same_value(output_after,out),"independent output Version after input mutation")
  weak_leaf,weak_parent=weakref.ref(leaf),weakref.ref(parent);parent=None;leaf=None;gc.collect()
  need(weak_leaf()is None and weak_parent()is None,"untracked output retains neither input public Tensor")
  need(same_value(snapshot(output),out)and output.grad is None,"independent output survives release")
  mutation={"leaf_after":leaf_after,"parent_after":parent_after,"output_after":output_after,"input_weakrefs_dead":True,"input_version_increment":1,"output_version_unchanged":True}
 return{"case":case,"status":"PASS","created_owned_roots":created,"input":before,"leaf_input":leaf_before,"output":out,"logical_input_hex":[values[i].hex()for i in indices],"nested_gradients":gradients,"ownership_mutation":mutation,"restored_gradient_mode":torch.is_grad_enabled()}
def file_identity(path):
 p=Path(path).resolve(strict=True);s=p.stat();need(stat.S_ISREG(s.st_mode),"regular Torch runtime");h=hashlib.sha256();size=0
 with p.open("rb")as f:
  for block in iter(lambda:f.read(1048576),b""):h.update(block);size+=len(block)
 need(all(getattr(s,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))and size==s.st_size,"stable complete Torch runtime file")
 return{"path":str(p),"bytes":size,"sha256":h.hexdigest(),"physical":{k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}}
def main():
 need(__debug__ and sys.flags.isolated and not sys.flags.no_site and sys.flags.dont_write_bytecode,"python -I -B with unchanged Torch installation")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--native-plan",type=Path,required=True);args=ap.parse_args()
 out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
 def save(path,v):
  path.parent.mkdir(parents=True,exist_ok=True);raw=enc(v)
  with path.open("xb")as f:need(f.write(raw)==len(raw),"complete reference write");f.flush();os.fsync(f.fileno())
  need(path.read_bytes()==raw,"complete reference readback");return{"path":str(path),**pin(raw)}
 planraw=args.native_plan.read_bytes();cases=plan();need(json.loads(planraw)==cases and len(cases)==20,"exact original native20 plan")
 torch.set_num_threads(1);torch.set_num_interop_threads(1)
 library=Path(torch.__file__).parent
 paths=[sys.executable,__file__,torch.__file__,torch._C.__file__]
 for name in("libtorch_cpu.so","libtorch_python.so","libc10.so"):
  p=library/"lib"/name
  if p.exists():paths.append(str(p))
 identities={str(Path(p).resolve()):file_identity(p)for p in paths}
 results=[]
 for case in cases:
  try:row=observe(case)
  except BaseException as e:row={"case":case,"status":"FAIL","error":{"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}}
  save(out/"cases"/case["id"]/"result.json",row);results.append(row);print(json.dumps({"case":case["id"],"status":row["status"]}),flush=True)
 for p,value in identities.items():need(file_identity(p)==value,"Torch runtime and capture bytes and nine fields unchanged")
 need(args.native_plan.read_bytes()==planraw,"complete native plan unchanged");passed=sum(x["status"]=="PASS"for x in results)
 reference={"schema":"heptatorch.nograd.actual-torch20.r42.v1","status":"PASS_ACTUAL_TORCH20"if passed==20 else"FAILURES_PRESERVED","cases":20,"passed":passed,"failed":20-passed,"torch_executed":True,"torch_version":torch.__version__,"torch_git_version":torch.version.git_version,"python":platform.python_version(),"executable":sys.executable,"device":"cpu","created_owner_contract":"torch.tensor(...,dtype=float64).reshape(shape).detach().requires_grad_(True); _base is None, is_leaf True, requires_grad True, version 0, offset 0","native_plan":pin(planraw),"runtime":identities,"all_runtime_bytes_and_nine_fields_unchanged":True,"results":results,"forward_stride_parity_not_assumed":True}
 rp=save(out/"reference.json",reference);print(json.dumps({"status":reference["status"],"report":rp,"passed":passed,"failed":20-passed,"torch":torch.__version__}),flush=True);return 0 if passed==20 else 2
if __name__=="__main__":raise SystemExit(main())
