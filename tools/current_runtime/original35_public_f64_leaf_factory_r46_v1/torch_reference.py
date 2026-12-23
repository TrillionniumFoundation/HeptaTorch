"""Actual Torch reference for the original public192 requires-grad F64 factory packet."""
from pathlib import Path
import argparse,fcntl,gc,hashlib,json,stat,struct,sys,weakref
PREFIX=Path('/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle')
LOCK=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock')
PINNED={'torch/__init__.py':(133486,'7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db'),'torch/_C.cpython-312-x86_64-linux-gnu.so':(10721,'b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0')}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def identity(p):
 s=p.stat();b=p.read_bytes()
 return {'path':str(p),'bytes':len(b),'sha256':sha(b),'device':s.st_dev,'inode':s.st_ino,'mode':stat.S_IMODE(s.st_mode),'uid':s.st_uid,'gid':s.st_gid,'links':s.st_nlink,'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--plan',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(not sys.flags.no_site and sys.flags.isolated and sys.dont_write_bytecode,'isolated site-enabled bytecode-disabled actual Torch')
 a.output.mkdir(parents=True,exist_ok=False)
 paths=[Path(__file__).resolve(),a.plan.resolve(),Path(sys.executable).resolve()]
 paths += [PREFIX/'lib/python3.12/site-packages'/p for p in PINNED]
 before={str(p):identity(p) for p in paths}
 for rel,pin in PINNED.items():
  x=before[str(PREFIX/'lib/python3.12/site-packages'/rel)];need((x['bytes'],x['sha256'])==pin,'pinned Torch module '+rel)
 plan=json.loads(a.plan.read_bytes());raw=bytes.fromhex(plan['payload_hex'])
 need(raw==struct.pack('<2Q',0,0x8000000000000000) and plan['dtype_code']==4 and plan['shape']==[2] and plan['requires_grad'] is True,'original signed-zero packet and requires-grad flag')
 need(Path(sys.executable).resolve()==PREFIX/'bin/python3.12' and (before[str(PREFIX/'bin/python3.12')]['bytes'],before[str(PREFIX/'bin/python3.12')]['sha256'])==(32185208,'56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574'),'exact existing interpreter')
 result={'schema':'heptatorch.original192.f64-leaf-factory.actual-torch.v1','status':'FAIL','Torch_executed':False,'native_executed':False,'inputs':before,'population':1,'plan_sha256':sha(a.plan.read_bytes())}
 try:
  with LOCK.open('a+b') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   import torch
   result['Torch_executed']=True
   need(torch.__version__=='2.15.0+cpu' and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','actual Torch version/git')
   need(Path(torch.__file__).resolve()==PREFIX/'lib/python3.12/site-packages/torch/__init__.py','torch import path')
   need(Path(torch._C.__file__).resolve()==PREFIX/'lib/python3.12/site-packages/torch/_C.cpython-312-x86_64-linux-gnu.so','extension import path')
   rng_before=bytes(torch.get_rng_state().tolist())
   carrier=torch.frombuffer(bytearray(raw),dtype=torch.float64);tensor=carrier.clone();tensor.requires_grad_(True)
   need(tensor.untyped_storage()._cdata!=carrier.untyped_storage()._cdata,'independent owning Storage')
   carrier_ref=weakref.ref(carrier);del carrier;gc.collect();need(carrier_ref() is None,'carrier released')
   observed={'dtype':str(tensor.dtype),'device':str(tensor.device),'element_size':tensor.element_size(),'shape':list(tensor.shape),'strides':list(tensor.stride()),'numel':tensor.numel(),'storage_bytes':tensor.untyped_storage().nbytes(),'storage_offset':tensor.storage_offset(),'version':tensor._version,'requires_grad':tensor.requires_grad,'is_leaf':tensor.is_leaf,'is_view':tensor._is_view(),'retains_grad':tensor.retains_grad,'grad_is_none':tensor.grad is None,'history_present':tensor.grad_fn is not None,'base_absent':tensor._base is None,'logical_hex':bytes(tensor.detach().contiguous().view(torch.uint8).tolist()).hex(),'storage_hex':bytes(tensor.untyped_storage()).hex()}
   public_observation={k:observed[k] for k in ('dtype','shape','strides','numel','element_size','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view')}
   public_observation.update(grad_fn=None if tensor.grad_fn is None else type(tensor.grad_fn).__name__,logical_bytes_hex=observed['logical_hex'])
   held=weakref.ref(tensor);actual_ids={'tensor':id(tensor),'storage':int(tensor.untyped_storage()._cdata)}
   del tensor;gc.collect();released=held() is None;need(released,'all observed Tensors released')
   rng_after=bytes(torch.get_rng_state().tolist());need(rng_before==rng_after,'complete actual RNG unchanged')
   result.update(status='OBSERVED',observation=observed,public_observation=public_observation,rng_before_hex=rng_before.hex(),rng_after_hex=rng_after.hex(),rng_unchanged=True,actual_ids=actual_ids,all_Torch_Tensors_released=released,oracle={'version':torch.__version__,'git_version':torch.version.git_version,'torch_file':torch.__file__,'extension_file':torch._C.__file__,'python':sys.executable,'lock':str(LOCK),'verification_scope':'exact interpreter and two module files; not a fresh complete installation census'})
 finally:
  result['inputs_after']={str(p):identity(p) for p in paths};result['all_inputs_unchanged']=before==result['inputs_after']
  if not result['all_inputs_unchanged']:result['status']='FAIL'
  (a.output/'reference.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
 print(json.dumps({'status':result['status'],'population':1,'Torch_executed':result['Torch_executed'],'reference_sha256':sha((a.output/'reference.json').read_bytes())}))
 return 0 if result['status']=='OBSERVED' else 1
if __name__=='__main__':raise SystemExit(main())
