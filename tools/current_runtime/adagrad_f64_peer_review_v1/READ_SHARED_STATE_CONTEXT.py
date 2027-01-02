import hashlib,json,resource,signal,re,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
start=time.monotonic();cpu=time.process_time()
P=Path("/home/qq/HeptaTorch-work/source-adagrad-f64-on2817-r71-v1/complete113-v1/package/source82/tools/current_runtime/source/runtime.hepta")
D=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/peer-adagrad-f64-state-v1");D.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
before=P.stat();raw=P.read_bytes();after=P.stat()
fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
assert tuple(getattr(before,k)for k in fields)==tuple(getattr(after,k)for k in fields)
assert len(raw)==16441535 and pin(raw)["sha256"]=="dc5a9f6b29c0acc4514cd71f981a2ef92757bf8cda1393d7845039089cbd45b9"
ms=list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\(",raw,re.M));functions={m[1].decode():raw[m.start():(ms[i+1].start()if i+1<len(ms)else len(raw))]for i,m in enumerate(ms)}
assert len(functions)==4727
target="adam_public_state_tensor_r46_v1";assert pin(functions[target])==json.loads("{\"bytes\":11033,\"git_blob_sha\":\"a8f3efcf3c90fea09aa1db1c5f3c6a952dd58675\",\"sha256\":\"565b7dfe12df2fb665b152a10887508b02964f019e9c352026ee50e1c8233319\"}")
callers=[]
for name,body in functions.items():
 text=body.decode();found=[];block=None
 for line in text.splitlines():
  if line.startswith("block "):block=line.split("(",1)[0][6:]
  if line.startswith("  ")and'= call('in line and'"function":"'+target+'"'in line:found.append({"block":block,"whole_line":line})
 if found:callers.append({"function":name,"body_pin":pin(body),"complete_body":text,"calls":found})
selected=["owned_adam_new_step","owned_adagrad_initialize","owned_adagrad_initial_sum","owned_adagrad_step_value","owned_adagrad_audit_state","owned_adagrad_apply","owned_adagrad_save_state","owned_adagrad_drop","adagrad_public_discard_state_v1","runtime_default_scalar_dtype_valid",target]
full=[{"function":name,"pin":pin(functions[name]),"complete_body":functions[name].decode()}for name in selected]
assert P.read_bytes()==raw and tuple(getattr(P.stat(),k)for k in fields)==tuple(getattr(after,k)for k in fields)
report={"schema":"heptatorch.peer.adagrad-f64.shared-state-domain.v1","status":"STATIC_SOURCE_REVIEW_IDENTIFIES_F64_SCALAR_STEP_REJECTION","runtime":pin(raw),"source_path":str(P),"functions":len(functions),"target":target,"target_pin":pin(functions[target]),"direct_callers":callers,"complete_selected_functions":full,"source_original_unmodified":True,"native_VM_Torch_or_Owner_mutation_executed":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU_seconds":10,"wall_seconds":15,"address_space_bytes":268435456}}
b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();out=D/"COMPLETE_SHARED_STATE_CONTEXT.json";out.write_bytes(b);assert out.read_bytes()==b
assert report["CPU_seconds"]<10 and report["wall_seconds"]<15
print(json.dumps({"status":report["status"],"direct_callers":[{"function":x["function"],"calls":x["calls"],"body_pin":x["body_pin"]}for x in callers],"report":{"path":str(out),"content":pin(b)},"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"]},sort_keys=True))
