#!/usr/bin/env python3
"""Reproduce the paired, seeded Int64 abs comparison on exact images."""
import argparse
import importlib.util
import json
import random
import struct
import sys
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
for key in ("repository", "parent", "candidate", "install_report", "output"):
    p.add_argument(key, type=lambda value: Path(value).absolute())
args = p.parse_args()
if sys.flags.optimize:
    p.error("assertions must remain enabled")
repo = args.repository
rt = repo / "tools/current_runtime"
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
q=load('a',rt/'opt_in_sign_frac_autograd/qualify.py')
prod=q.load(rt/'opt_in_integral_prod/qualify.py','b',q.PINS['opt_in_integral_prod/qualify.py'])
count=q.load(rt/'opt_in_count_nonzero/qualify.py','c',q.PINS['opt_in_count_nonzero/qualify.py'])
life=q.load(rt/'opt_in_count_nonzero/lifecycle.py','d',q.PINS['opt_in_count_nonzero/lifecycle.py'])
old=q.load(rt/'opt_in_round_rne/qualify.py','e',q.PINS['opt_in_round_rne/qualify.py'])
w=prod.load(repo/'tests/integer_tensor_review/wire/protocol.py','wire',prod.WIRE)
sys.path.insert(0,str(repo/'tests'))
from half_logical.native import Memory
import torch
prod.bind(repo/'tests/half_logical/native.py',prod.OWNER)
out = args.output
out.mkdir()
_, checks = prod.observe(repo, out / 'wheel', args.install_report, [])
parent, candidate = args.parent, args.candidate
assert q.sha(parent.read_bytes())=='0b3bd16b90871deb1bdb29b20c96479983a27cce6d7c5809697aa1b3b01f55d7'
assert q.sha(candidate.read_bytes()) == '61b04b7a21d30b65634725674fc83f53775236037c7d5ba99888fb71d3cde9ba'
ps=w.Session(parent,directory=out/'parent')
cs=w.Session(candidate,directory=out/'candidate')
for s in (ps,cs):count.initialize(prod,w,s,Memory,life)
g=random.Random(24686012)
rows=[]
for i in range(96):
 rank=i%5
 shape=tuple(g.randint(1,4) for _ in range(rank))
 strides=tuple(g.randint(0,19) for _ in range(rank))
 off=g.randint(0,9)
 span=off+1+sum((n-1)*s for n,s in zip(shape,strides))
 ints=[g.getrandbits(64) for _ in range(span)]
 ints[off]=(1<<63,2**63-1,2**64-1,0,2**53+1,2**64-2**53-1)[i%6]
 raw=struct.pack(f'<{span}Q',*ints)
 yy=torch.abs(torch.frombuffer(bytearray(raw),dtype=torch.int64).as_strided(shape,strides,off))
 for sess in (ps,cs):
  r=prod.create(w,sess,2,(span,),raw);v=prod.view_token(w,sess,r,(shape,strides,off))
  if sess is ps:
   sess.error([(3,26,v)],7);sess.run([(41,v),(41,r)])
  else:
   old_meta=[prod.meta(w,sess,t) for t in (r,v)]
   y=sess.run([(3,26,v)])[0]['value']
   assert prod.physical(sess,Memory,r,old_meta[0])[0]==raw
   sess.run([(41,v),(41,r)])
   q.i64_abs_output(prod,w,Memory,sess,y,yy,old_meta)
   sess.run([(41,y)])
 rows.append({'shape':shape,'stride':strides,'offset':off,'words':yy.numel()})
for s in (ps,cs):old.finish(s,life,Memory)
r={'status':'SCOPED_PASS','checks':checks,'rows':len(rows),'words':sum(r['words'] for r in rows),'older_refusals':len(rows),'candidate':q.sha(candidate.read_bytes())}
(out/'summary.json').write_text(json.dumps(r,sort_keys=True)+'\n')
print(r)
