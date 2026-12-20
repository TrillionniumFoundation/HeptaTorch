"""Exact new summary-enabled exclusion model; v1 is retained unchanged."""
import hashlib
if not __debug__:raise RuntimeError('assertion-enabled model derivation required')
ORIGINAL_BYTES=15824
ORIGINAL_SHA='a95b9d6577f8244704d6da43337aba19b3b54f81d88cb1da2cb66527ae43cdd1'
EDITS=(
 ('Conservative fixed-source entry exclusion; unresolved paths stay unclassified.',
  'Fixed-source entry exclusion with admitted read summaries; unresolved paths stay unclassified.'),
 ('  self.program=source_graph.derive(self.directory)\n',
  '  self.program=source_graph.derive(self.directory)\n  from read_primitives import ReadPrimitives\n  self.read_primitives=ReadPrimitives(self.program)\n'),
 (' def resolve(self,identifier,name):\n',
  "  self.source_summary['read_primitives']=self.read_primitives.receipt\n def resolve(self,identifier,name):\n"),
 ("'schema':'heptatorch.generator131.source-entry-exclusion.v1'",
  "'schema':'heptatorch.generator131.source-entry-exclusion.v2'"),
 ("'steps':vm.steps,'max_steps':4096",
  "'steps':vm.steps,'source_read_primitive_calls':dict(sorted(vm.primitive_calls.items())),'step_budget_unit':'SSA nodes plus whole-source-admitted read summaries','max_steps':4096"),
 ('self.next_ref=4\n','self.next_ref=4;self.primitive_calls={}\n'),
 ("raise Hold('unchanged 4096-step interpretation bound reached')",
  "raise Hold('4096-node interpretation budget including admitted read summaries reached')"),
 ("  self.visited.add(identifier);d=self.c.program['definitions'][identifier];blocks=self.c.blocks(identifier)\n",
  "  self.visited.add(identifier);d=self.c.program['definitions'][identifier]\n  if self.c.read_primitives.handles(identifier):\n   self.tick();self.primitive_calls[identifier]=self.primitive_calls.get(identifier,0)+1\n   return [('return',(self.c.read_primitives.evaluate(identifier,arguments,heap),),heap)]\n  blocks=self.c.blocks(identifier)\n"),
)
def derive(original):
 assert type(original) is bytes and len(original)==ORIGINAL_BYTES and hashlib.sha256(original).hexdigest()==ORIGINAL_SHA
 text=original.decode('utf-8')
 for old,new in EDITS:
  assert text.count(old)==1,(old,text.count(old));text=text.replace(old,new,1)
 result=text.encode();inverse=text
 for old,new in reversed(EDITS):
  assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert inverse.encode()==original
 return result
def verify(original,actual):return type(actual) is bytes and actual==derive(original)
