"""Source execution under explicit, universally partitioned resource conditions.

This evaluates hypothetical capacity intervals and both allocation outcomes. It
does not supply a historical allocation result and does not classify the actual
original population. Every executed call body comes from the admitted 31 units.
"""
from dataclasses import dataclass
import hashlib
import entry_exclusion as e
if not __debug__:raise RuntimeError('assertion-enabled conditional prefix evaluation required')
MASK=(1<<64)-1
MAX_KNOWN_BYTES=1<<20
@dataclass(frozen=True)
class CapacityInterval:
 minimum:int
 maximum:int
 def __post_init__(self):
  if type(self.minimum) is not int or type(self.maximum) is not int or not 0<=self.minimum<=self.maximum<=MASK:raise ValueError('exact unsigned capacity interval required')
 def record(self):return dict(minimum=self.minimum,maximum=self.maximum)

CAPACITY_PARTITION=(CapacityInterval(0,31),CapacityInterval(32,63),CapacityInterval(64,MASK))
assert CAPACITY_PARTITION[0].minimum==0 and CAPACITY_PARTITION[-1].maximum==MASK
assert all(a.maximum+1==b.minimum for a,b in zip(CAPACITY_PARTITION,CAPACITY_PARTITION[1:]))
def digest(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def limits(value):
 if isinstance(value,CapacityInterval):return value.minimum,value.maximum
 if type(value) is int and 0<=value<=MASK:return value,value
 raise e.Hold('comparison requires an exact unsigned value or capacity interval')
def compare(op,left,right):
 a,b=limits(left);c,d=limits(right)
 if op=='compare.lt':yes=b<c;no=a>=d
 elif op=='compare.le':yes=b<=c;no=a>d
 elif op=='compare.gt':yes=a>d;no=b<=c
 elif op=='compare.ge':yes=a>=d;no=b<c
 elif op=='compare.eq':yes=a==b==c==d;no=b<c or d<a
 elif op=='compare.ne':yes=b<c or d<a;no=a==b==c==d
 else:raise e.Hold('unadmitted interval comparison')
 if yes:return True
 if no:return False
 raise e.Hold('capacity interval crosses a source branch boundary')

class Prefix(e.Explorer):
 def __init__(self,classifier,allocation_conditions):
  super().__init__(classifier)
  if type(allocation_conditions) is not tuple or len(allocation_conditions)!=2 or any(type(x) is not bool for x in allocation_conditions):raise ValueError('two explicit hypothetical allocation Booleans required')
  self.conditions=allocation_conditions;self.allocation_conditions=[];self.capacity_comparisons=[];self.memory_operations=[];self.stack=[]
  self.force_interpret=frozenset(classifier.program['definitions'])-{classifier.entry}
 def walk(self,identifier,arguments,heap,depth,pure):
  if self.c.read_primitives.handles(identifier):
   if len(arguments)!=2 or not isinstance(arguments[0],e.Ref) or type(arguments[1]) is not int or type(heap[arguments[0].identifier][0]) is not bytes:raise e.Hold('complete known reader inputs required for a conditional proof')
  self.stack.append(identifier)
  try:return super().walk(identifier,arguments,heap,depth,pure)
  finally:self.stack.pop()
 def allocation_result(self,identifier,node,args,heap):
  if len(args)!=1 or type(args[0]) is not int or not 0<=args[0]<=MASK:raise e.Hold('exact source allocation amount required')
  n=len(self.allocation_conditions)
  if n>=2:raise e.Hold('unresolved additional allocation before first Core entry')
  expected=('tensor_generator_owners01/tensor_step','tensor_generator_owners01/make_trial')[n]
  if identifier!=expected:raise e.Hold('unexpected source allocation site')
  amount=args[0];success=self.conditions[n]
  self.allocation_conditions.append(dict(sequence=n,function=identifier,line=node['line'],amount=amount,hypothetical_success=success,historical_result_supplied=False))
  # Success supplies a length, never an initialization assumption. A failed
  # buffer remains unknown and is only dropped on the admitted failure path.
  return self.fresh(heap,amount if success else None),success
 def bound(self,heap,ref,offset,count):
  if not isinstance(ref,e.Ref) or type(offset) is not int or type(count) is not int or min(offset,count)<0:raise e.Hold('exact buffer operation bounds required')
  data,length=heap[ref.identifier];low,high=limits(length)
  if offset+count>low:raise e.Hold('buffer operation not safe for the entire capacity interval')
  if data is not None and (type(data) is not bytes or low!=high or len(data)!=low):raise e.Hold('whole known buffer identity required')
  return data,length
 def operation(self,node,args,heap):
  op=node['op'];where=dict(function=self.stack[-1] if self.stack else None,line=node.get('line'))
  if op.startswith('compare.') and any(isinstance(x,CapacityInterval) for x in args):
   if len(args)!=2 or node['meta']:raise e.Hold('source interval comparison arity')
   result=compare(op,*args);self.capacity_comparisons.append(dict(**where,operator=op,arguments=[x.record() if isinstance(x,CapacityInterval) else x for x in args],result=result,all_interval_members_proved=True));return (result,)
  if op=='buffer.load':
   if len(args)!=2:raise e.Hold('exact byte load arguments required')
   data,_=self.bound(heap,args[0],args[1],1)
   if data is None:raise e.Hold('unknown buffer bytes cannot prove a conditional prefix')
  if op not in ('buffer.store','buffer.fill_range','buffer.copy_range'):return super().operation(node,args,heap)
  if node['meta']:raise e.Hold('buffer operation metadata not admitted')
  if op=='buffer.store':
   if len(args)!=3 or type(args[2]) is not int or not 0<=args[2]<=255:raise e.Hold('exact byte store required')
   ref,offset,value=args;data,length=self.bound(heap,ref,offset,1)
   if data is not None:data=data[:offset]+bytes([value])+data[offset+1:]
   heap[ref.identifier]=(data,length);row=dict(**where,operator=op,target=ref.identifier,offset=offset,count=1,value=value)
  elif op=='buffer.fill_range':
   if len(args)!=4 or type(args[3]) is not int or not 0<=args[3]<=255:raise e.Hold('exact fill range required')
   ref,offset,count,value=args;data,length=self.bound(heap,ref,offset,count)
   if count>MAX_KNOWN_BYTES:raise e.Hold('explicit materialized prefix byte bound reached')
   if data is not None:data=data[:offset]+bytes([value])*count+data[offset+count:]
   elif type(length) is int and offset==0 and count==length:data=bytes([value])*count
   heap[ref.identifier]=(data,length);row=dict(**where,operator=op,target=ref.identifier,offset=offset,count=count,value=value)
  else:
   if len(args)!=5:raise e.Hold('exact copy range required')
   target,source,at,source_at,count=args;data,length=self.bound(heap,target,at,count);source_data,_=self.bound(heap,source,source_at,count)
   if count>MAX_KNOWN_BYTES:raise e.Hold('explicit materialized prefix byte bound reached')
   part=None if source_data is None else source_data[source_at:source_at+count]
   if part is not None and data is not None:data=data[:at]+part+data[at+count:]
   elif part is not None and type(length) is int and at==0 and count==length:data=part
   else:data=None
   heap[target.identifier]=(data,length);row=dict(**where,operator=op,target=target.identifier,source=source.identifier,offset=at,source_offset=source_at,count=count)
  row['whole_known_target_after']=None if data is None else digest(data);row['all_interval_bounds_proved']=True;self.memory_operations.append(row)
  return (None,)

def evaluate(classifier,body,owner,capacity_interval,allocation_conditions):
 if type(body) is not bytes or type(owner) is not bytes or not isinstance(capacity_interval,CapacityInterval):raise ValueError('exact source inputs and an explicit capacity interval required')
 vm=Prefix(classifier,allocation_conditions)
 heap={0:(body,len(body)),1:(None,capacity_interval),2:(owner,len(owner)),3:(None,None)}
 outcomes=vm.walk(classifier.root,(e.Ref(0),e.Ref(1),e.Ref(2),e.Ref(3)),heap,0,False)
 if len(outcomes)!=1 or vm.uncertainties or vm.free_calls or classifier.entry in vm.visited:raise e.Hold('one complete condition-resolved pre-entry outcome required')
 kind,values,h=outcomes[0]
 if kind not in ('entry','return'):raise e.Hold('complete source prefix termination required')
 buffers=[]
 for identifier,(data,length) in sorted(h.items()):
  buffers.append(dict(reference=identifier,length=length.record() if isinstance(length,CapacityInterval) else length,whole_bytes=None if data is None else digest(data)))
 return dict(schema='heptatorch.generator131.source-resource-conditioned-prefix.v1',status='PASS_EXACT_CONDITIONAL_SOURCE_PREFIX',request=digest(body),owner_before=digest(owner),capacity_interval=capacity_interval.record(),hypothetical_allocation_conditions=list(allocation_conditions),actual_reached_entry=None,hypothetical_reached_core_entry=kind=='entry',allocation_conditions=vm.allocation_conditions,capacity_comparisons=vm.capacity_comparisons,memory_operations=vm.memory_operations,terminal_buffers=buffers,functions_interpreted=sorted(vm.visited),opaque_callee_count=len(vm.free_calls),source_read_summaries=dict(sorted(vm.primitive_calls.items())),source_zero_pair_runs=vm.zero_pair_runs,steps=vm.steps,max_steps=4096,max_depth=128,max_materialized_known_bytes=MAX_KNOWN_BYTES,step_budget_unit='SSA nodes, admitted read summaries, and proved zero table runs',all_capacity_interval_members_proved=True,all_memory_accesses_checked=True,resource_results_are_hypothetical=True,historical_allocation_result_supplied=False,native_or_Torch_executed=False,classification_pending=True,whole35_qualified=False,full_pytorch_rewrite_complete=False)
