"""Whole-invertible addition of a fixed-source zero-pair induction rule."""
import hashlib
if not __debug__:raise RuntimeError('assertion-enabled loop-model derivation required')
ORIGINAL_BYTES=16430
ORIGINAL_SHA='e8730cf49db06d3b4597480ad963b1136c429aa592e341703749f215d3cceeff'
EDITS=(
 ('  self.read_primitives=ReadPrimitives(self.program)\n','  self.read_primitives=ReadPrimitives(self.program)\n  from zero_pair_runs import ZeroPairRuns\n  self.zero_pair_runs=ZeroPairRuns(self.program)\n'),
 ("  self.source_summary['read_primitives']=self.read_primitives.receipt\n","  self.source_summary['read_primitives']=self.read_primitives.receipt\n  self.source_summary['zero_pair_runs']=self.zero_pair_runs.receipt\n"),
 ("'schema':'heptatorch.generator131.source-entry-exclusion.v2'","'schema':'heptatorch.generator131.source-entry-exclusion.v3'"),
 ("'source_read_primitive_calls':dict(sorted(vm.primitive_calls.items())),","'source_read_primitive_calls':dict(sorted(vm.primitive_calls.items())),'source_zero_pair_runs':vm.zero_pair_runs,"),
 ("'step_budget_unit':'SSA nodes plus whole-source-admitted read summaries'","'step_budget_unit':'SSA nodes, admitted read summaries, and proved zero table runs'"),
 ('self.primitive_calls={}\n','self.primitive_calls={};self.zero_pair_runs=[]\n'),
 ("raise Hold('4096-node interpretation budget including admitted read summaries reached')","raise Hold('4096-node proof budget including read and zero-table-run summaries reached')"),
 ("   block,position,env,h=pending.pop();nodes=blocks[block][1]\n","   block,position,env,h=pending.pop()\n   if position==0:\n    proof=self.c.zero_pair_runs.fold(identifier,block,env,h)\n    if proof is not None:\n     self.tick();self.zero_pair_runs.append(proof);env=dict(env);env['v180']=proof['stop']\n   nodes=blocks[block][1]\n"),
)
def derive(original):
 assert type(original) is bytes and len(original)==ORIGINAL_BYTES and hashlib.sha256(original).hexdigest()==ORIGINAL_SHA
 text=original.decode()
 for old,new in EDITS:
  assert text.count(old)==1,(old,text.count(old));text=text.replace(old,new,1)
 result=text.encode();inverse=text
 for old,new in reversed(EDITS):
  assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert inverse.encode()==original
 return result
def verify(original,actual):return type(actual) is bytes and derive(original)==actual
