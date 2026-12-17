#!/usr/bin/env python3
"""Actual fixed-Torch clone-only chain probe; this is not a formal gate."""
import ctypes,fcntl,gc,hashlib,json,os,resource,sys,time,warnings
from pathlib import Path
ROOT=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')
OUT=Path('/tmp/HeptaTorch-f64clone-chain-gap-v1/reference')
PREFIX=Path('/workspace/scratch/d5c0a953b5f8/torch-reference')
assert sys.flags.isolated and sys.flags.dont_write_bytecode and Path(sys.executable)==PREFIX/'bin/python'
assert os.environ.get('ATEN_CPU_CAPABILITY')=='avx2'
OUT.mkdir(parents=True,exist_ok=False)
lockpath=ROOT/'build/strict-oracle.lock'
with lockpath.open('a+b') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 import torch
 torch.set_num_threads(1);torch.set_num_interop_threads(1)
 assert torch.__version__=='2.15.0+cpu' and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
 assert Path(torch.__file__).is_relative_to(PREFIX)
 def ident(path):
  p=Path(path);h=hashlib.sha256()
  with p.open('rb') as f:
   for b in iter(lambda:f.read(1<<20),b''):h.update(b)
  return {'bytes':p.stat().st_size,'sha256':h.hexdigest()}
 files=[Path(torch.__file__),Path(torch.version.__file__),Path(torch.autograd.__file__),Path(sys.executable)]
 before={str(p):ident(p) for p in files}
 def value(t):
  if t is None:return None
  s=t.untyped_storage();raw=ctypes.string_at(s.data_ptr(),s.nbytes()) if s.nbytes() else b''
  dense=t.detach().contiguous();ds=dense.untyped_storage()
  logical=ctypes.string_at(dense.data_ptr(),t.numel()*t.element_size()) if t.numel() else b''
  return {'dtype':str(t.dtype),'shape':list(t.shape),'strides':list(t.stride()),'offset':t.storage_offset(),
          'numel':t.numel(),'storage_bytes':s.nbytes(),'physical_hex':raw.hex(),'logical_hex':logical.hex(),
          'version':t._version,'is_leaf':t.is_leaf,'requires_grad':t.requires_grad,'retains_grad':t.retains_grad,
          'grad_fn':None if t.grad_fn is None else type(t.grad_fn).__name__,
          'tensor_impl':t._cdata,'storage_impl':s._cdata,'data_ptr':t.data_ptr(),'storage_ptr':s.data_ptr()}
 observed=[]
 with warnings.catch_warnings(record=True) as captured:
  warnings.simplefilter('always')
  for kind,shape,strides,physical,seedmode in [
    ('vector',[2],[1],'000000000000f03f00000000000000c0','held-explicit'),
    ('scalar',[],[],'000000000000f03f','implicit')]:
   for depth in (2,3):
    for retained in ('none','root','all'):
     backing=bytearray.fromhex(physical);base=torch.frombuffer(backing,dtype=torch.float64)
     leaf=torch.as_strided(base,shape,strides,0).detach().requires_grad_()
     nodes=[];x=leaf
     for i in range(depth):
      x=x.clone(memory_format=torch.preserve_format);nodes.append(x)
      if retained=='all' or (retained=='root' and i==depth-1):x.retain_grad()
     seeds=[torch.full_like(nodes[-1],v) for v in (1.,-2.,3.)] if seedmode=='held-explicit' else []
     initial=[value(leaf)]+[value(t) for t in nodes];seeds_before=[value(t) for t in seeds]
     def state():
      return {'sources':[value(leaf)]+[value(t) for t in nodes],
              'gradients':[value(leaf.grad)]+[value(t.grad) if t.retains_grad else None for t in nodes]}
     held=[];events=[]
     for iteration in range(3):
      if iteration==2:
       prev=state();leaf.grad=None
       for node in nodes:
        if node.retains_grad:node.grad=None
       events.append({'operation':'clear','before':prev,'after':state()})
      prev=state()
      answer=nodes[-1].backward(seeds[iteration] if seeds else None,retain_graph=False)
      assert answer is None and leaf.grad is not None
      after=state();assert after['sources']==initial
      held.append(leaf.grad)
      held.extend(t.grad for t in nodes if t.retains_grad)
      events.append({'operation':'backward'+str(iteration),'before':prev,'after':after})
     assert [value(t) for t in seeds]==seeds_before
     observed.append({'id':'%s/depth%d/retain-%s'%(kind,depth,retained),'shape':shape,'depth':depth,'retain':retained,
                      'seed':seedmode,'initial':initial,'held_seeds':seeds_before,'events':events,
                      'held_gradients_after':[value(t) for t in held]})
     held.clear();seeds.clear();nodes.clear();leaf=None;base=None;backing=None;x=None;node=None;gc.collect()
  warning_rows=[{'category':w.category.__name__,'message':str(w.message),'filename':w.filename,'lineno':w.lineno} for w in captured]
 assert not warning_rows
 after={str(p):ident(p) for p in files};assert before==after
 report={'status':'PASS_ACTUAL_FIXED_TORCH_CLONE_CHAIN_SEMANTIC_PROBE','Torch_version':torch.__version__,
         'Torch_git_version':torch.version.git_version,'Torch_file':torch.__file__,'interpreter':sys.executable,
         'AVX_capability':torch.backends.cpu.get_cpu_capability(),'threads':torch.get_num_threads(),
         'cases':len(observed),'backward_calls':sum(sum(e['operation'].startswith('backward') for e in r['events']) for r in observed),
         'cases_observed':observed,'warnings':warning_rows,'whole_observed_library_files_before_after':before,
         'lock':{'path':str(lockpath),'device':os.fstat(lock.fileno()).st_dev,'inode':os.fstat(lock.fileno()).st_ino,'mode':'LOCK_EX|LOCK_NB'},
         'peak_self_RSS':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,
         'full_wheel_or_all_installed_member_custody_claimed':False,'native_or_new_compatibility_qualification_claimed':False}
 (OUT/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
 print(json.dumps({'status':report['status'],'cases':report['cases'],'backward_calls':report['backward_calls'],'peak_self_RSS':report['peak_self_RSS']}))

