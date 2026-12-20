"""Source-proved folding of only the zero/zero arm of one fixed table loop.

At ua2019_state_header block b45, i<256 enters b46. The two getw addresses are
4096+8*i and 6144+8*i. If both words are zero, b46 takes b49, b49 takes b62,
and b62 increments i and jumps back to b45. The only loop-carried values are
the unchanged buffer and i. The path has no mutation, allocation or Core call.
For 0<=i<256, neither multiplication nor address addition wraps, both offsets
are below 2**63, and both full words fit in an 8192-byte buffer. Consequently
an exact run of zero pairs can be replaced by its induction endpoint. Every
nonzero pair, missing byte, unknown input and final i=256 remains on original
SSA control flow. This does not substitute a PASS result for state validation.
"""
import hashlib
if not __debug__:raise RuntimeError('assertion-enabled table-loop source admission required')
FUNCTION='retain800v1_28/ua2019_state_header'
SOURCE_BYTES=8937
SOURCE_SHA='2d8c85f0b97bb4011655115a512e6079319913caf6f1e9a7b2a5f92488e65cbb'
GETW_SHA='ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a'
class ZeroPairRuns:
 def __init__(self,program):
  d=program['definitions'][FUNCTION];raw=d['source'].encode()
  assert len(raw)==SOURCE_BYTES and hashlib.sha256(raw).hexdigest()==SOURCE_SHA and d['entry']=='b0' and d['signature']=={'params':['mutbuf'],'returns':['u64']}
  g=program['definitions']['retain800v1_00/getw'];assert hashlib.sha256(g['source'].encode()).hexdigest()==GETW_SHA
  assert program['exports']['getw']=='retain800v1_00/getw'
  self.receipt={'schema':'heptatorch.generator131.fixed-source-zero-pair-loop-induction.v1','function':FUNCTION,'bytes':SOURCE_BYTES,'sha256':SOURCE_SHA,'loop_header':'b45','zero_arm_blocks':['b46','b49','b62'],'iterations':256,'table_bases':[4096,6144],'word_bytes':8,'induction':'For each 0<=i<256, two exact zero words force b45->b46->b49->b62->b45 with the same buffer and index i+1. A maximal contiguous run composes these transitions without changing any other state. Nonzero pairs are never folded.','buffer_minimum_for_fold':8192,'write_operations':0,'allocation_assumed':False,'nonzero_pair_validation_retained':True,'historical_node_metric_transferred':False}
 def fold(self,identifier,block,env,heap):
  from entry_exclusion import Ref
  if identifier!=FUNCTION or block!='b45':return None
  if set(env)!={'v178','v180'}:return None
  ref=env['v178'];start=env['v180']
  if not isinstance(ref,Ref) or type(start) is not int or not 0<=start<256:return None
  data,length=heap[ref.identifier]
  if type(data) is not bytes or len(data)<8192:return None
  stop=start;zero=bytes(8)
  while stop<256:
   a=4096+8*stop;b=6144+8*stop
   if data[a:a+8]!=zero or data[b:b+8]!=zero:break
   stop+=1
  if stop==start:return None
  return {'function':FUNCTION,'source_sha256':SOURCE_SHA,'start':start,'stop':stop,'iterations':stop-start,'buffer_ref':ref.identifier,'source_path':['b45','b46','b49','b62'],'both_words_verified_zero':True,'nonzero_pair_skipped':False}
