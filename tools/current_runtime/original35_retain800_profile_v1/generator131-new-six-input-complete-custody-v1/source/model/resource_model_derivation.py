"""Reversible extension points; the default exclusion semantics are unchanged."""
import hashlib
if not __debug__:raise RuntimeError('assertion-enabled resource model derivation required')
ORIGINAL_BYTES=16866
ORIGINAL_SHA='6cafa22a37a9140a603b673dd61211780ebb0f21a86cf5273d3d18a3658898cf'
EDITS=(
 ('self.primitive_calls={};self.zero_pair_runs=[]','self.primitive_calls={};self.zero_pair_runs=[];self.force_interpret=frozenset()'),
 (' def bind(self,env,outputs,values):\n',' def allocation_result(self,identifier,node,args,heap):\n  return (self.fresh(heap),UNKNOWN)\n def bind(self,env,outputs,values):\n'),
 ('if target not in self.c.may_entry:\n','if target not in self.c.may_entry and target not in self.force_interpret:\n'),
 ("self.bind(env,node['outputs'],(self.fresh(h),UNKNOWN));position+=1;continue","self.bind(env,node['outputs'],self.allocation_result(identifier,node,args,h));position+=1;continue"),
)
def derive(original):
 assert type(original) is bytes and len(original)==ORIGINAL_BYTES and hashlib.sha256(original).hexdigest()==ORIGINAL_SHA
 text=original.decode()
 for old,new in EDITS:
  assert text.count(old)==1,(old,text.count(old));text=text.replace(old,new,1)
 inverse=text
 for old,new in reversed(EDITS):
  assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert inverse.encode()==original
 return text.encode()
def verify(original,actual):return type(actual) is bytes and derive(original)==actual
