"""Exact summaries for pinned u64 readers and the tagged object-address map.

The complete three reader bodies and two supporting bodies are admitted before
use. The eight-byte loops start at accumulator/index zero, iterate exactly for
index 0..7 and OR byte<<(8*index). Byte shifts 0..56 cannot overflow u64.
All address arithmetic retains the source's u64 wrap, including tagged getw:
for offset < 2**63 use offset directly; otherwise load the slot count at
139264+16, compute (slots*552+144) modulo 2**64 and add 139264 and the low 63
offset bits modulo 2**64. Unknown and out-of-bounds cases remain unadmitted or
unknown. No buffer mutation, allocation, RNG kernel or Core entry is performed.
"""
import hashlib
if not __debug__:raise RuntimeError('assertion-enabled complete reader-source admission required')
MASK=(1<<64)-1
EXPECTED={
 'getr':(758,'7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a',['readbuf','u64'],[]),
 'so_uget':(827,'41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf',['mutbuf','u64'],[]),
 'getw':(809,'ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a',['mutbuf','u64'],['object_address']),
 'object_address':(607,'84dcf6bf58740d7859664891ed463c1024a46c75d13c1364d372eef319afd549',['mutbuf','u64'],['so_uget','so_data_base']),
 'so_data_base':(227,'e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5',['u64'],[]),
}
class ReadPrimitives:
 def __init__(self,program):
  rows=[]
  for name,(size,sha,params,calls) in EXPECTED.items():
   identifier='retain800v1_00/'+name;d=program['definitions'][identifier];raw=d['source'].encode()
   assert len(raw)==size and hashlib.sha256(raw).hexdigest()==sha and d['bytes']==size and d['sha256']==sha
   assert d['signature']=={'params':params,'returns':['u64']}
   assert [r['name'] for r in d['calls']]==calls and program['graph'][identifier]==sorted('retain800v1_00/'+x for x in calls)
   rows.append({'function':identifier,'bytes':size,'sha256':sha,'source_calls':calls,'write_operations':0,'allocation_assumed':False})
  self.admitted={'retain800v1_00/'+name for name in ['getr','so_uget','getw']}
  self.receipt={'schema':'heptatorch.generator131.whole-source-tagged-u64-read-summaries.v3','functions':[r for r in rows if r['function'] in self.admitted],'supporting_functions':[r for r in rows if r['function'] not in self.admitted],'iterations':8,'load_bits':8,'word_bits':64,'proof':'The complete pinned byte loops are folded for indices 0..7; each unsigned-byte shift is nonoverflowing. The tagged getw branch and all three wrapping address additions and the slots*552+144 wrapping map are retained exactly from the complete pinned helper bodies.','interpretation_budget_unit':'One admitted whole-source reader summary per invocation; other SSA nodes keep their original counting.','unknowns_remain_unknown':True,'out_of_bounds_remains_unadmitted':True,'historical_interpreter_identity_transferred':False}
 def handles(self,identifier):return identifier in self.admitted
 def evaluate(self,identifier,args,heap):
  from entry_exclusion import Ref,UNKNOWN,Uncertain
  assert identifier in self.admitted
  if len(args)!=2 or not isinstance(args[0],Ref):raise Uncertain('exact read-summary buffer and offset arguments required')
  data,length=heap[args[0].identifier];offset=args[1]
  if offset is UNKNOWN:
   if identifier.endswith('/getw'):raise Uncertain('undecided original tagged-address branch')
   return UNKNOWN
  if type(offset) is not int or not 0<=offset<1<<64:raise Uncertain('read-summary offset must be unsigned u64')
  if data is None:return UNKNOWN
  if type(data) is not bytes:raise Uncertain('read-summary data must be original immutable bytes')
  def read_word(address):
   value=0
   for index in range(8):
    position=(address+index)&MASK
    if position>=len(data):raise Uncertain('read-summary byte outside admitted original bytes')
    value|=data[position]<<(8*index)
   return value
  if identifier.endswith('/getr'):address=offset
  elif identifier.endswith('/so_uget'):address=(139264+offset)&MASK
  elif offset<(1<<63):address=offset
  else:
   slots=read_word(139264+16);data_base=(slots*552+144)&MASK
   address=(139264+data_base+(offset&((1<<63)-1)))&MASK
  return read_word(address)
