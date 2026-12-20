"""Whole-source-admitted summaries of two fixed eight-byte header readers.

These summaries do not grant a name-based or generic host-call escape. Each
complete function body and its signature is pinned. The original SSA loops
start with accumulator = index = 0, compare index < 8, load exactly one byte at
each wrapping address, OR that byte shifted by 8*index into the accumulator,
increment the index by one, and return at index 8. For index 0..7 the shift is
0..56, and an unsigned byte shifted by at most 56 never overflows u64. Thus the
finite fold below is exactly that admitted loop on in-bounds known bytes.

getr uses address offset+index; so_uget uses 139264+offset+index. Each addition
wraps modulo 2**64. Unknown buffers or offsets remain unknown, and out-of-bounds
known reads stay unadmitted. No allocation, buffer mutation or Core call occurs.
"""
import hashlib
if not __debug__:raise RuntimeError('assertion-enabled read-summary admission required')

EXPECTED={
 'retain800v1_00/getr':(758,'7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a',0,['readbuf','u64']),
 'retain800v1_00/so_uget':(827,'41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf',139264,['mutbuf','u64']),
}

class ReadPrimitives:
 def __init__(self,program):
  self.admitted={};rows=[]
  for identifier,(size,sha,base,params) in EXPECTED.items():
   d=program['definitions'][identifier];raw=d['source'].encode('utf-8')
   assert len(raw)==size and hashlib.sha256(raw).hexdigest()==sha
   assert d['bytes']==size and d['sha256']==sha and d['signature']=={'params':params,'returns':['u64']}
   assert d['calls']==[] and program['graph'][identifier]==[]
   self.admitted[identifier]=base
   rows.append({'function':identifier,'bytes':size,'sha256':sha,'address_prefix':base,'iterations':8,'load_bits':8,'word_bits':64,'shift_bits_per_iteration':8,'write_operations':0,'calls':0,'allocation_assumed':False})
  self.receipt={'schema':'heptatorch.generator131.whole-source-eight-byte-read-summaries.v2','functions':rows,'proof':'The complete pinned loop starts at (acc,index)=(0,0), iterates exactly for index 0..7, loads a byte at each wrapping u64 address, ORs byte<<(8*index), and returns at index 8. Each byte shift is in 0..56 and cannot overflow u64. Both wrapping address additions are retained.','interpretation_budget_unit':'One admitted read-summary invocation replaces this proven finite source loop; other SSA nodes retain their original counting.','unknowns_remain_unknown':True,'out_of_bounds_remains_unadmitted':True,'historical_interpreter_identity_transferred':False}
 def handles(self,identifier):return identifier in self.admitted
 def evaluate(self,identifier,args,heap):
  from entry_exclusion import Ref,UNKNOWN,Uncertain
  assert identifier in self.admitted
  if len(args)!=2 or not isinstance(args[0],Ref):raise Uncertain('read summary requires exact buffer and offset arguments')
  data,length=heap[args[0].identifier];offset=args[1]
  if offset is UNKNOWN or data is None:return UNKNOWN
  if type(data) is not bytes or type(offset) is not int or not 0<=offset<1<<64:raise Uncertain('read summary requires original bytes and unsigned u64 offset')
  address=(self.admitted[identifier]+offset)&((1<<64)-1);value=0
  for index in range(8):
   position=(address+index)&((1<<64)-1)
   if position>=len(data):raise Uncertain('read summary byte outside admitted original bytes')
   value|=data[position]<<(8*index)
  return value
