import json,sys,os,itertools,torch
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
assert str(torch.__version__)=="2.15.0+cpu" and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
assert torch.backends.cpu.get_cpu_capability()=="AVX2"
types={0:torch.float32,1:torch.bool,2:torch.int64,4:torch.float64,5:torch.float16,6:torch.bfloat16}
print(json.dumps({"process":{"pid":os.getpid(),"executable":sys.executable,"torch_version":str(torch.__version__),"torch_git":torch.version.git_version,"cpu_capability":torch.backends.cpu.get_cpu_capability()}}),flush=True)
for dtype,typ in types.items():
 for shape,dims,mode in [([],[],"scalar-flat"),([0,3],[9],"empty-invalid-axis"),([2,3],[],"matrix-flat"),([2,3],[0,1],"later-shift")]:
  n=1
  for size in shape:n*=size
  source=torch.tensor(list(range(n)),dtype=typ).reshape(shape)
  for delta in (-1,0,1):
   k=-(1<<62)+delta
   shifts=[1,k] if mode=="later-shift" else [k]
   row=dict(dtype=dtype,shape=shape,dims=dims,shifts=shifts,mode=mode,delta=delta,input_hex=bytes(source.untyped_storage()).hex())
   try:
    out=source.roll(tuple(shifts),tuple(dims))
    raw=bytes(out.untyped_storage());width=out.element_size()
    logical=b"".join(raw[(out.storage_offset()+sum(i*s for i,s in zip(index,out.stride())))*width:(out.storage_offset()+sum(i*s for i,s in zip(index,out.stride()))+1)*width] for index in itertools.product(*(range(d) for d in out.shape)))
    row["outcome"]=dict(status="success",shape=list(out.shape),strides=list(out.stride()),offset=out.storage_offset(),version=out._version,is_view=out._is_view(),base_none=out._base is None,storage_bytes=len(raw),physical_hex=raw.hex(),logical_hex=logical.hex())
   except Exception as exc:
    row["outcome"]=dict(status="error",exception_type=type(exc).__name__,message=str(exc))
   print(json.dumps(row,sort_keys=True),flush=True)
