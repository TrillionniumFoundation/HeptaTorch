#!/usr/bin/env python3
"""One ordinary, fixed-input Torch complex fill capture; no native execution."""
import argparse,fcntl,hashlib,json,math,os,platform,stat,struct,sys,time,traceback
from pathlib import Path
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def identity(p):
 p=Path(p);a=p.stat();data=p.read_bytes();b=p.stat()
 assert all(getattr(a,k)==getattr(b,k) for k in ATTRS)
 return {'path':str(p),'resolved':str(p.resolve()),'physical':{k:getattr(a,k) for k in ATTRS},**pin(data)}
def dump(p,x):
 with Path(p).open('x') as f:json.dump(x,f,indent=2,sort_keys=True);f.write('\n')
def scalar(spec):
 kind=spec['kind']
 if kind=='complex':return complex(struct.unpack('<d',bytes.fromhex(spec['real64_le']))[0],struct.unpack('<d',bytes.fromhex(spec['imag64_le']))[0])
 if kind=='real':return struct.unpack('<d',bytes.fromhex(spec['real64_le']))[0]
 if kind in ('bool','int','list','string','none'):return spec['value']
 if kind=='tuple':return tuple(spec['value'])
 raise AssertionError(kind)
def create(torch,spec):
 fmt='<ff' if spec['dtype']=='complex64' else '<dd';raw=bytes.fromhex(spec['input_le_hex'])
 values=[complex(a,b) for a,b in struct.iter_unpack(fmt,raw)]
 assert len(values)==math.prod(spec['shape'])
 nodes={'root':torch.tensor(values,dtype=getattr(torch,spec['dtype']),requires_grad=False).reshape(spec['shape'])}
 for v in spec['views']:
  p=nodes[v['parent']]
  if v['op']=='transpose':t=p.transpose(*v['dims'])
  elif v['op']=='permute':t=p.permute(*v['dims'])
  elif v['op']=='as_strided':t=p.as_strided(v['shape'],v['strides'],v['offset'])
  else:raise AssertionError(v['op'])
  nodes[v['name']]=t
 return nodes
def observation(torch,t):
 raw=bytes(t.detach().reshape(-1).contiguous().view(torch.uint8).tolist())
 return {'dtype':str(t.dtype).removeprefix('torch.'),'shape':list(t.shape),'strides':list(t.stride()),'numel':t.numel(),'requires_grad':t.requires_grad,'is_leaf':t.is_leaf,'storage_offset_bytes':t.storage_offset()*t.element_size(),'storage_bytes':t.untyped_storage().nbytes(),'version':t._version,'storage_token':t.untyped_storage()._cdata,'values_le_hex':raw.hex()}
def snapshot(torch,nodes):
 states={k:observation(torch,t) for k,t in nodes.items()};names=list(states)
 shared=[{'left':a,'right':b,'same_storage':states[a]['storage_token']==states[b]['storage_token']} for i,a in enumerate(names) for b in names[i+1:]]
 return {'tensors':states,'storage_relations':shared}
def capture(torch,spec):
 row={'id':spec['id'],'name':spec['name'],'events':[]}
 try:
  nodes=create(torch,spec);row['before_release']=snapshot(torch,nodes)
  for name in spec['release_before_fill']:
   del nodes[name];row['events'].append({'operation':'drop_public_reference','name':name,'after':snapshot(torch,nodes)})
  for value in spec['fills']:
   event={'operation':'fill_','target':spec['target'],'value':value,'before':snapshot(torch,nodes)}
   try:
    result=nodes[spec['target']].fill_(scalar(value));event.update(outcome='RETURNED',return_is_target=result is nodes[spec['target']]);del result
   except Exception as error:event.update(outcome='RAISED',exception={'type':type(error).__name__,'message':str(error),'traceback':traceback.format_exc()})
   event['after']=snapshot(torch,nodes);row['events'].append(event)
  row['final']=snapshot(torch,nodes);row['status']='CAPTURED'
 except Exception as error:row.update(status='CAPTURE_FAILED',exception={'type':type(error).__name__,'message':str(error),'traceback':traceback.format_exc()})
 return row

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--plan',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--lock',type=Path,required=True)
 for name in ('executable','torch-file','extension'):parser.add_argument('--expected-'+name+'-sha256',required=True)
 a=parser.parse_args();assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 lockfd=os.open(a.lock,os.O_RDWR|os.O_CREAT,0o600)
 try:
  fcntl.flock(lockfd,fcntl.LOCK_EX)
  import torch
  torch.set_num_threads(1)
  assert torch.__version__=='2.15.0+cpu' and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
  paths=[Path(__file__).resolve(),a.plan.resolve(),Path(sys.executable),Path(torch.__file__),Path(torch._C.__file__)]
  before={str(p):identity(p) for p in paths};dump(a.output/'inputs-before.json',before)
  assert before[str(Path(sys.executable))]['sha256']==a.expected_executable_sha256
  assert before[str(Path(torch.__file__))]['sha256']==a.expected_torch_file_sha256
  assert before[str(Path(torch._C.__file__))]['sha256']==a.expected_extension_sha256
  plan_raw=a.plan.read_bytes();assert pin(plan_raw)=={'bytes':46357,'sha256':'97052502c3493ae1894fe2cc6b30b5d4062730e6a0c54c03952023f77efbb527'}
  plan=json.loads(plan_raw);assert plan['schema']=='heptatorch.complex-fill.ordinary-reference-plan.v1' and len(plan['cases'])==44
  own=Path(__file__).read_bytes();(a.output/'executed-source.py').write_bytes(own);assert (a.output/'executed-source.py').read_bytes()==own
  oracle={'version':torch.__version__,'git':torch.version.git_version,'sys_executable':sys.executable,'torch_file':torch.__file__,'extension_file':torch._C.__file__,'python':sys.version,'platform':platform.platform(),'cpu_capability':torch.backends.cpu.get_cpu_capability(),'argv':sys.argv,'complete_installed_distribution_qualification':False};dump(a.output/'oracle.json',oracle)
  results=[]
  for spec in plan['cases']:
   d=a.output/'cases'/spec['id'];d.mkdir(parents=True,exist_ok=False)
   result=capture(torch,spec);dump(d/'observation.json',result);results.append(result)
  after={str(p):identity(p) for p in paths};dump(a.output/'inputs-after.json',after);assert after==before
  report={'schema':'heptatorch.complex-fill.ordinary-reference-capture.v1','status':'CAPTURE_COMPLETE' if all(r['status']=='CAPTURED' for r in results) else 'CAPTURE_FAILED','cases':len(results),'captured':sum(r['status']=='CAPTURED' for r in results),'fill_returns':sum(e.get('outcome')=='RETURNED' for r in results for e in r['events']),'fill_exceptions':sum(e.get('outcome')=='RAISED' for r in results for e in r['events']),'observations':results,'plan':pin(plan_raw),'worker':pin(own),'oracle':oracle,'all_inputs_unchanged':True,'elapsed_seconds':time.monotonic()-started,'native_execution':False,'full_reference_installation_qualified':False,'source33_qualified':False,'original35_qualified':False,'default_qualified':False}
  dump(a.output/'report.json',report);print(json.dumps({k:v for k,v in report.items() if k not in ('observations','oracle')}));assert report['status']=='CAPTURE_COMPLETE'
 finally:
  fcntl.flock(lockfd,fcntl.LOCK_UN);os.close(lockfd)

if __name__=='__main__':main()
