"""Derive exactly the two original three-axis cases without editing the original driver."""
import hashlib,json,math,types
from pathlib import Path
PINS={'seed_controls.py':{'bytes':14509,'sha256':'42a0df1d3a9b51003dd40443c45db752177c524831ac2b43c7d01e36aa1e3c29'},'run.py':{'bytes':19219,'sha256':'acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b'}}
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def load(repository):
 folder=Path(repository)/'tools/current_runtime/rankn_f64_regression_r41_v1';raws={}
 for name,expected in PINS.items():
  raws[name]=(folder/name).read_bytes()
  if pin(raws[name])!=expected:raise ValueError('fixed original source '+name)
 original=types.ModuleType('unchanged_seed_controls');original.__file__=str(folder/'seed_controls.py')
 exec(compile(raws['seed_controls.py'],original.__file__,'exec'),original.__dict__)
 text=raws['seed_controls.py'].decode();start=text.index('def observe_case(api, session, case):\n');end=text.index('    count, logical = ',start)
 prefix=text[start:end];header='def observe_case(api, session, case):'
 if prefix.count(header)!=1:raise ValueError('unique complete original geometry prefix')
 selected=prefix.replace(header,'def derived_geometry(case):',1)+'    return base_shape, view_shape, view_steps, seed_shape, seed_steps, incoming\n'
 exec(compile(selected,'original_geometry_prefix','exec'),original.__dict__)
 rows=[]
 for case in original.plan():
  if case['kind']!='noncontiguous_three_axes':continue
  bs,vs,vt,ss,st,values=original.derived_geometry(case);count,logical=math.prod(bs),math.prod(vs)
  data=[float('nan')]*math.prod(ss)
  for index,value in zip(original.BASE.addresses(vs,st,1),values):data[index]=value
  rows.append({**case,'original_geometry_prefix':pin(prefix.encode()),'original_case':{'id':case['id'],'dtype':'float64','right':{'shape':list(bs),'data_hex':original.pack([float(i+1)for i in range(count)]).hex(),'view':{'kind':'as_strided','size':list(vs),'stride':list(vt),'offset':0}},'seed':{'shape':list(ss),'data_hex':original.pack(data).hex(),'view':{'kind':'as_strided','size':list(vs),'stride':list(st),'offset':1}}},'first_hex':original.pack([1.0]*logical).hex(),'first_shape':list(vs),'seed_parent_released_before_incoming_backward':True})
 if [x['rank']for x in rows]!=[5,64]:raise ValueError('exact original two-case population')
 return rows,{str(folder/n):p for n,p in PINS.items()}
