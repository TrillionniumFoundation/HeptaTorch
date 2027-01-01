#!/usr/bin/env python3
"""Read exact RMSprop sources and public routes; no model or native execution."""
import hashlib,json,os,re,resource,signal,stat,time
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
OUT=Path("/workspace/library-files/heptatorch-execution-cp175/precision/rmsprop-public-f32-v1/basis-v1")
RUNTIME=B/"root-f64-adam-rank64-v1/v2/source-v1/package/source82/tools/current_runtime/source/runtime.hepta"
CLIENT=B/"precision/adam-f64-rank64-native20-v1/client-source-v1/client/heptatorch/optim.py"
TORCH=B/"precision/lowprecision-rankn-sgd-v5/reference-download/site-v2/torch/optim/rmsprop.py"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(j):return(json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time();watch={}
 def read(p,expect=None):
  st=p.lstat();need(stat.S_ISREG(st.st_mode)and not p.is_symlink(),"regular source");v=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns);b=p.read_bytes();st=p.lstat();need(v==(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns),"immutable source")
  if expect:need(all(pin(b)[k]==x for k,x in expect.items()),"exact source pin")
  watch[str(p)]=dict(physical=list(v),content=pin(b));return b
 raw=read(RUNTIME,dict(bytes=15869210,sha256="8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd"));text=raw.decode();starts=list(re.finditer(r"(?m)^fn ([A-Za-z_][A-Za-z0-9_]*)\(",text));need(len(starts)==4540 and len({m[1]for m in starts})==4540,"all4540 exact source definitions")
 defs={m[1]:dict(start=m.start(),end=starts[i+1].start()if i+1<len(starts)else len(text),source=text[m.start():starts[i+1].start()if i+1<len(starts)else len(text)])for i,m in enumerate(starts)}
 wanted={n for n in defs if "rmsprop"in n}
 wanted|={n for n in defs if n.startswith("adam_public_state")or n in("owned_optimizer_command","owned_adam_new_moment","owned_adam_new_step","owned_rankn_adam_moment","owned_rankn_adam_plain","public_node","private_tensor","rankn_previous_private_tensor","private_tensor_retain","private_tensor_release","retained_publish","runtime_default_scalar_dtype_get")}
 rows=[]
 for name in sorted(wanted):
  d=defs[name];rows.append(dict(name=name,offset=d["start"],end=d["end"],content=pin(d["source"].encode()),source=d["source"],calls=sorted(set(re.findall(r"callee=([A-Za-z_][A-Za-z0-9_]*)",d["source"])))))
 OUT.mkdir(parents=True,exist_ok=False)
 def put(n,b):
  with(OUT/n).open("xb")as f:need(f.write(b)==len(b),"complete output");f.flush()
  need((OUT/n).read_bytes()==b,"whole output readback")
 optim=read(CLIENT,dict(bytes=43041,sha256="c6e85cb582b6a213d66065d1e3dcc86cd5bdbc52a4368cf23f5b6bb160a949e0"));upstream=read(TORCH)
 put("ORIGINAL_OPTIM.py",optim);put("FIXED_WHEEL_RMSPROP.py",upstream)
 context=dict(schema="heptatorch.rmsprop-public-f32.exact-source-context.v1",runtime=pin(raw),source_functions=4540,selected_function_count=len(rows),functions=rows,all_sources_complete=True,native_model_Torch_executed=False,transitive_closure_claim=False)
 put("CONTEXT.json",enc(context))
 inventory=[dict(name=n,content=pin(d["source"].encode()),calls=sorted(set(re.findall(r"callee=([A-Za-z_][A-Za-z0-9_]*)",d["source"]))))for n,d in defs.items()]
 put("ALL4540_FUNCTION_CALL_INVENTORY.json",enc(inventory))
 for p,q in watch.items():
  st=Path(p).lstat();need(list((st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns))==q["physical"]and pin(Path(p).read_bytes())==q["content"],"all whole inputs unchanged")
 report=dict(schema="heptatorch.rmsprop-public-f32.source-read.v1",status="PASS_COMPLETE_ORIGINAL_SOURCE_READ_ONLY",inputs=watch,context=pin((OUT/"CONTEXT.json").read_bytes()),inventory=pin((OUT/"ALL4540_FUNCTION_CALL_INVENTORY.json").read_bytes()),selected_function_count=len(rows),native_executed=False,Torch_executed=False,model_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,alarm=15,outer=20,AS=256<<20,nice=19));put("REPORT.json",enc(report));print(json.dumps(report),flush=True);signal.alarm(0)
if __name__=="__main__":main()
