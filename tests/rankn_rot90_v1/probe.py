"""Actual pinned Torch rot90 identity/Version probe; no native execution."""
import json, os, platform, sys
import torch
def emit(x):
 print(json.dumps(x,sort_keys=True,separators=(",",":")),flush=True)
assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert str(torch.__version__) == "2.15.0+cpu"
assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
assert sys.version_info[:2] == (3,12) and platform.machine() == "x86_64"
torch.set_num_threads(1); torch.set_num_interop_threads(1)
assert torch.backends.cpu.get_cpu_capability() == "AVX2"
emit(dict(kind="process",executable=sys.executable,python=sys.version,pid=os.getpid(),torch_version=str(torch.__version__),torch_git=torch.version.git_version,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),cpu_capability=torch.backends.cpu.get_cpu_capability(),argv=sys.orig_argv,native_executed=False,torch_executed=True))
dtypes={"float32":(4,0x3f800000),"bool":(1,255),"int64":(8,(1<<63)+1),"float64":(8,0x3ff0000000000000),"float16":(2,0x3c00),"bfloat16":(2,0x3f80)}
n=0
for dtype,(width,word) in dtypes.items():
 for label,shape,strides in (("dense",[2,3],[3,1]),("empty",[0,3],[17,5])):
  for k in (0,1,2,3,-(1<<63),(1<<63)-1):
   raw=bytearray(word.to_bytes(width,"little")*9)
   backing=torch.frombuffer(raw,dtype=getattr(torch,dtype))
   source=torch.as_strided(backing,shape,strides,1).detach()
   before=bytes(source.untyped_storage())
   output=source.rot90(k,(0,1))
   result=dict(kind="case",dtype=dtype,label=label,k=k,source_version=source._version,result_version=output._version,shape=list(output.shape),strides=list(output.stride()),offset=output.storage_offset(),is_view=output._is_view(),base_is_none=output._base is None,storage_independent=output.untyped_storage()._cdata!=source.untyped_storage()._cdata,raw_hex=bytes(output.untyped_storage()).hex())
   assert bytes(source.untyped_storage()) == before and result["storage_independent"]
   output.fill_(9)
   result["after_fill_version"]=output._version
   assert source._version==0 and bytes(source.untyped_storage())==before
   emit(result); n+=1
emit(dict(kind="terminal",status="PASS_ACTUAL_TORCH_ROT90_SMALL_PROBE",cases=n,native_executed=False,torch_executed=True,full_population=False,runtime_qualified=False))
