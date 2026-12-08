#!/usr/bin/env python3
import fcntl,hashlib,importlib.util,json,struct,time
from pathlib import Path
B=Path("/home/qq/heptatorch-cbbf7222-20261208");R=B/'development';O=B/'strided-view-grad-fold-probe-v1'
O.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);exec(compile(p.read_bytes(),str(p),'exec'),m.__dict__);return m
with (B/'oracle.lock').open('a+b') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 layout=load(R/'tools/current_runtime/opt_in_round_strided/qualify.py','foldprobe_layout')
 mods=layout.dependencies(R);prod=mods['prod'];(O/'oracle').mkdir()
 _,checks=prod.observe(R,O/'oracle',B/'pytorch-install.json',[])
 assert len(checks)==11 and all(v is True for v in checks.values())
 import torch
 assert torch.__version__=='2.15.0+cpu' and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
 assert torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==1
 rows=[]
 for route in ('inner','outer-full32','outer-tail8','scalar'):
  for level in (1,2,3):
   for phase in ('fold','carry'):
    steps=16**level + 1 if phase=='fold' else 2*16**level
    if route=='inner': n=32*steps;k=1;gap=1
    elif route=='outer-full32':n=steps;k=32;gap=1
    elif route=='outer-tail8':n=4*steps;k=8;gap=1
    else:n=4*steps;k=1;gap=2
    total=n*k
    split=total-(32 if route in ('inner','outer-tail8') else k if route=='outer-full32' else 4) if phase=='fold' else total//2
    for reverse in (False,True):
     a,b=(0x7fc6f56d,0xffc000ef) if not reverse else (0xffc000ef,0x7fc6f56d)
     packed=struct.pack('<I',a)*split+struct.pack('<I',b)*(total-split)
     if gap==2:
      raw=b''.join(packed[i:i+4]+b'\0\0\0\0' for i in range(0,len(packed),4))
     else:raw=packed
     base=torch.frombuffer(bytearray(raw),dtype=torch.float32)
     if route in ('outer-full32','outer-tail8'):
      grad=torch.as_strided(base,(n,k),(k,1));x=torch.ones(k,requires_grad=True);view=x.as_strided((n,k),(0,1));reduced=grad.sum(0)
     else:
      grad=torch.as_strided(base,(n,),(gap,));x=torch.ones(1,requires_grad=True);view=x.as_strided((n,),(0,));reduced=grad.sum(0).reshape(1)
     view.backward(grad)
     actual=bytes(x.grad.untyped_storage());reduction=bytes(reduced.untyped_storage())
     assert actual==reduction
     outputs=struct.unpack('<'+'I'*k,actual)
     selected=['A' if w==a else 'B' if w==b else f'{w:08x}' for w in outputs]
     row={'route':route,'cascade_level':level,'phase':phase,'steps':steps,'shape':list(grad.shape),'strides':list(grad.stride()),'split_logical_elements':split,'seed_a':f'{a:08x}','seed_b':f'{b:08x}','seed_storage_sha256':sha(raw),'seed_storage_bytes':len(raw),'root_words':[f'{w:08x}' for w in outputs],'selected':selected,'sum_and_view_backward_identical':True}
     rows.append(row)
     print(json.dumps(row,sort_keys=True),flush=True)
 report={'schema':'heptatorch.strided-view-grad-fold-phase-probe.v1','status':'OBSERVED_PINNED_TORCH_ONLY','cases':rows,'oracle_checks':checks,'oracle':{'version':torch.__version__,'git':torch.version.git_version,'cpu':'AVX2','threads':1},'native_executed':False,'probe_sha256':sha(Path(__file__).read_bytes())}
 (O/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
