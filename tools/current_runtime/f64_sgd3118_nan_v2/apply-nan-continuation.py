#!/usr/bin/env python3
"""One complete SGD value-function successor; retain all prior predicates."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
 if not x:raise ValueError(m)
def apply(prior):
 raw=(HERE/'sgd-nan-continuation.json').read_bytes();q=json.loads(raw)
 need(pin(prior)==q['parent'],'exact whole prior SGD3118')
 old=q['old'];new=q['new'];need(pin(old)=={k:q['old_pin'][k] for k in ('bytes','sha256')} and pin(new)=={k:q['new_pin'][k] for k in ('bytes','sha256')},'whole old and new function')
 v=old
 for e in q['edits']:
  need(v.count(e['before'])==e['count'] and e['after'] not in v,'one exact old branch');v=v.replace(e['before'],e['after'])
 need(v==new,'complete forward derivation')
 for e in reversed(q['edits']):
  need(v.count(e['after'])==e['count'],'complete reverse occurrence');v=v.replace(e['after'],e['before'])
 need(v==old and prior.count(old)==1 and new not in prior,'whole function inverse')
 current=prior.replace(old,new,1);need(current.replace(new,old,1)==prior,'entire predecessor inverse')
 fun=lambda t:{m[1]:m[0] for m in re.finditer(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',t,re.M)}
 a=fun(prior);b=fun(current);need(len(a)==len(b)==3118 and set(a)==set(b),'complete unchanged3118 population')
 need([n for n in a if a[n]!=b[n]]==['f64sgd2971_value'],'only complete SGD value function changed')
 need((HERE/'sgd-nan-continuation.json').read_bytes()==raw,'complete patch source unchanged')
 return current,dict(schema=q['schema'],parent=pin(prior),source=pin(current),patch=pin(raw),functions=3118,changed=['f64sgd2971_value'],added=[],whole_predecessor_inverse=True,whole_other_3117_functions_unchanged=True,scope=q['scope'],old_function=pin(old),new_function=pin(new))
