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
def strides(shape):
 out=[];running=1
 for value in reversed(shape):out.append(running);running*=value
 return tuple(reversed(out))
def factory(values,shape,created,label):
 value=torch.tensor(values,dtype=torch.float64).reshape(shape).detach().requires_grad_(True)
 row=snapshot(value);need(row["base_is_none"]and row["is_leaf"]and row["requires_grad"]and row["version"]==0 and row["offset_bytes"]==0,"owned-root constructor domain")
 created.append({"label":label,"metadata":row});return value
def file_identity(path):
 p=Path(path).resolve(strict=True);s=p.stat();need(stat.S_ISREG(s.st_mode),"regular Torch runtime");h=hashlib.sha256();size=0
 with p.open("rb")as f:
  for block in iter(lambda:f.read(1048576),b""):h.update(block);size+=len(block)
 need(all(getattr(s,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))and size==s.st_size,"stable complete Torch runtime file")
 return{"path":str(p),"bytes":size,"sha256":h.hexdigest(),"physical":{k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}}
def observe4(case):
 shape=(1,)*(case["rank"]-2)+(2,3);values=[1.0+2.0**-40,-2.0,0.5,-0.0,2.0**-500,-1.0];created=[]
 leaf=factory(values,shape,created,"owned_root")
 parent=leaf if case["parent"]=="leaf"else leaf.as_strided(shape,strides(shape),0)
 if case["parent"]=="view":parent.retain_grad();need(parent.retains_grad,"original tracked-view subscription")
 before=snapshot(parent);leaf_before=snapshot(leaf);need(torch.is_grad_enabled(),"original mode")
 with torch.no_grad():
  need(not torch.is_grad_enabled(),"disabled actual Torch mode");output=parent*parent;out=snapshot(output)
  need(not output.requires_grad and output.is_leaf and output.grad is None and output._base is None,"fresh no-grad result")
 need(torch.is_grad_enabled()and same_value(snapshot(parent),before)and same_value(snapshot(leaf),leaf_before),"complete input invariance")
 need(out["version"]==0 and out["offset_bytes"]==0 and out["storage_identity"]!=before["storage_identity"],"independent native ownership")
 with torch.no_grad():leaf.fill_(9.0)
 need(leaf._version==leaf_before["version"]+1 and same_value(snapshot(output),out),"independent version after root mutation")
 weak_leaf,weak_parent=weakref.ref(leaf),weakref.ref(parent);leaf=None;parent=None;gc.collect()
 need(weak_leaf()is None and weak_parent()is None and same_value(snapshot(output),out),"independent result after input release")
 return{"case":case,"status":"PASS","input":before,"leaf_input":leaf_before,"output":out,"created_owned_roots":created,"output_grad_is_none":output.grad is None,"independent_input_mutation_version":True,"input_weakrefs_dead":True,"restored_gradient_mode":torch.is_grad_enabled()}
def main():
 need(__debug__ and sys.flags.isolated and not sys.flags.no_site and sys.flags.dont_write_bytecode,"python -I -B")
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);ap.add_argument("--native-plan",type=Path,required=True);args=ap.parse_args();O=args.output.absolute();O.mkdir(parents=True,exist_ok=False)
 def save(p,v):
  p.parent.mkdir(parents=True,exist_ok=True);b=enc(v)
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==b,"reference bytes");return{"path":str(p),**pin(b)}
 planraw=args.native_plan.read_bytes();cases=json.loads(planraw)
 need(len(cases)==4 and {(x["rank"],x["parent"])for x in cases}=={(r,k)for r in(5,64)for k in("leaf","view")}and all(x["kind"]=="normal_backward"for x in cases),"the exact four original normal admission cases")
 torch.set_num_threads(1);torch.set_num_interop_threads(1)
 library=Path(torch.__file__).parent;paths=[sys.executable,__file__,torch.__file__,torch._C.__file__]+[str(library/"lib"/n)for n in("libtorch_cpu.so","libtorch_python.so","libc10.so")if(library/"lib"/n).exists()]
 identities={str(Path(p).resolve()):file_identity(p)for p in paths};rows=[]
 for case in cases:
  try:row=observe4(case)
  except BaseException as e:row={"case":case,"status":"FAIL","error":{"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}}
  save(O/"cases"/case["id"]/"result.json",row);rows.append(row)
 for p,v in identities.items():need(file_identity(p)==v,"all nine actual runtime fields stable")
 need(args.native_plan.read_bytes()==planraw,"original exact four plan unchanged");passed=sum(x["status"]=="PASS"for x in rows)
 report={"schema":"heptatorch.nograd.actual-torch-original-admission4.r42.v1","status":"PASS_ACTUAL_TORCH_ORIGINAL4"if passed==4 else"FAILURES_PRESERVED","cases":4,"passed":passed,"failed":4-passed,"torch_executed":True,"torch_version":torch.__version__,"torch_git_version":torch.version.git_version,"python":platform.python_version(),"executable":sys.executable,"native_plan":pin(planraw),"runtime":identities,"all_runtime_bytes_and_nine_fields_unchanged":True,"results":rows}
 rp=save(O/"reference.json",report);print(json.dumps({"status":report["status"],"reference":rp,"passed":passed,"failed":4-passed,"torch":torch.__version__}),flush=True);return 0 if passed==4 else 2
if __name__=="__main__":raise SystemExit(main())
