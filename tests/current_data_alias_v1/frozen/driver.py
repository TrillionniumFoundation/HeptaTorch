"""Immediate fixed3 public Tensor observations; no scalar or Torch evaluator."""
import json
from common import require, sha

def serial(value):
 if isinstance(value,bytes):
  return dict(encoding='hex',bytes=len(value),sha256=sha(value),hex=value.hex())
 if isinstance(value,tuple):return [serial(x)for x in value]
 if isinstance(value,list):return [serial(x)for x in value]
 if isinstance(value,dict):return {k:serial(v)for k,v in value.items()}
 return value

class Driver:
 def __init__(self,native,owner,checks,events,index):
  self.n=native;self.owner=owner;self.live={};self.checks=checks;self.events=events
  self.index=index;self.check_count=0;self.failed_checks=0;self.event_count=0
  self.counts={'data-alias':0,'fill':0,'release':0,'fourteen-field-reference-phase':0}
 def check(self,label,actual,expected):
  passed=actual==expected
  row=dict(index=self.check_count,label=label,actual=serial(actual),expected=serial(expected),passed=passed)
  self.check_count+=1;self.failed_checks+=int(not passed)
  self.checks.write(json.dumps(row,sort_keys=True,allow_nan=False)+'\n');self.checks.flush()
  require(passed,'fixed3 actual comparison '+label,actual=serial(actual),expected=serial(expected))
 def record(self,value):
  row=dict(event=self.event_count,case=self.index,**serial(value));self.event_count+=1
  if value['kind']in self.counts:self.counts[value['kind']]+=1
  self.events.write(json.dumps(row,sort_keys=True,allow_nan=False)+'\n');self.events.flush()
 def drop(self,role):
  require(role in self.live,'release only a live role')
  token=self.live[role];result=self.n.one(41,token)
  self.check('release/'+role+'/return',result['value'],1)
  self.check('release/'+role+'/payload',result['payload'],b'')
  del self.live[role]
