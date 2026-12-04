#!/usr/bin/env python3
from pathlib import Path
import itertools,json,sys
import argparse
import hashlib
p = argparse.ArgumentParser(description="Compare an exact Bool sign ELF with the pinned PyTorch oracle.")
for flag in ("repository", "native", "install_report", "output"):
    p.add_argument(flag, type=Path)
p.add_argument("--baseline", action="store_true")
a = p.parse_args()
if sys.flags.optimize:
    raise ValueError("assertions must remain enabled")
expected_sha = ("70a28c40ac071ecb63b67a2fcb6d805342d8caaa140d57e5b4a9817f9fbd0d7c" if a.baseline else
                "c65994c95d4455ecb0515270f10a3f0e97638cf9e7bb58717e3af13044d021d0")
assert hashlib.sha256(a.native.read_bytes()).hexdigest() == expected_sha
repo = a.repository.absolute()
p=repo/'tools/current_runtime'
sys.path.insert(0,str(p/'opt_in_sign_frac_autograd'))
import qualify as q
out=a.output.absolute();out.mkdir();(out/'oracle').mkdir()
prod=q.load(p/'opt_in_integral_prod/qualify.py','p',q.PINS['opt_in_integral_prod/qualify.py'])
life=q.load(p/'opt_in_count_nonzero/lifecycle.py','l',q.PINS['opt_in_count_nonzero/lifecycle.py'])
old=q.load(p/'opt_in_round_rne/qualify.py','o',q.PINS['opt_in_round_rne/qualify.py'])
count=q.load(p/'opt_in_count_nonzero/qualify.py','c',q.PINS['opt_in_count_nonzero/qualify.py'])
_,checks=prod.observe(repo,out/'oracle',a.install_report.absolute(),[])
import torch
w=prod.load(repo/'tests/integer_tensor_review/wire/protocol.py','w',prod.WIRE)
sys.path.insert(0,str(repo/'tests'))
from half_logical.native import Memory
raw=bytes(int((i*i+5*i+2)%19 < 9) for i in range(1000))
s=w.Session(a.native.absolute(),directory=out/'native')
count.initialize(prod,w,s,Memory,life)
rows=[]
import random
g=random.Random(845442)
cases=[]
for rank in (2,3,4):
 for case in range(160):
  shape=tuple(g.randint(0 if case%7==0 else 1,5) for i in range(rank))
  choices=(0,1,1,2,2,3,5,8,13,21,34)
  st=tuple(g.choice(choices) for i in range(rank))
  cases.append((shape,st))
for shape,st in cases:
 offset=3
 x=torch.frombuffer(bytearray(raw),dtype=torch.bool).as_strided(shape,st,offset)
 y=torch.sign(x)
 base=prod.create(w,s,1,(len(raw),),raw)
 view=prod.view_token(w,s,base,(shape,st,offset))
 before=s.owner()
 status,records=w.parse(s.exchange(w.packet([(3,18,view)])))
 row={'shape':shape,'input_strides':st,'torch_output_strides':list(y.stride()),'torch_input_contiguous':x.is_contiguous(),'status':status}
 assert status in ((0,7) if a.baseline else (0,)), (shape,st,status)
 if status:
  assert not records
  assert s.owner()==before
 else:
  yy=records[0]['value']
  mm=prod.meta(w,s,yy)
  row['native_output_strides']=mm['strides'][:len(shape)]
  z=s.run([(98,yy,0,y.numel())])[0]['payload']
  row['logical_words_match']=z==bytes(y.contiguous().untyped_storage())
  row['physical_words_match']=prod.physical(s,Memory,yy,mm)[0]==bytes(y.untyped_storage())
  assert row['physical_words_match']
  assert row['logical_words_match']
  s.run([(41,yy)])
 s.run([(41,view),(41,base)])
 rows.append(row)
old.finish(s,life,Memory)
summary={'rows':rows,'oracle_checks':checks,'matched_values_but_stride_drift':[x for x in rows if x.get('native_output_strides') not in (None,x['torch_output_strides'])]}
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
assert not summary['matched_values_but_stride_drift']
print(json.dumps({'cases':len(rows),'refused':sum(row['status']==7 for row in rows)}))
