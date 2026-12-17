"""Extra bounded source-applicability scan during the original full raw replay.

The original Replay.owner is called first; complete XZ, length, hash and frame
predicates remain unchanged. This reads metadata only and computes no expected
tensor values. The original Observer comparisons and counts are preserved.
"""
import hashlib,struct
def need(ok,label):
 if not ok:raise ValueError(label)
class Domain:
 def __init__(self,memory_class):
  self.Memory=memory_class;self.owners=0;self.nodes=0
  self.dtypes=set();self.ranks=set();self.operations=set();self.public=set()
  self.maximum_offset=0;self.empty=0;self.tensor_rows=0;self.saved_rows=0
 def observe(self,owner):
  raw=owner["bytes"];self.owners+=1
  need(owner["length"]==len(raw),"whole actual Owner size")
  if not raw:
   need(owner["pointer"]==0 and owner["length"]==0,"exact original initial empty Owner")
   self.empty+=1;return
  memory=self.Memory(raw);count=memory.q(8)
  need(count>=1,"complete descriptor high water mark")
  for index in range(1,count):
   page_at=4096+(index>>8)*8
   need(page_at<=139264-8,"original descriptor page table extent")
   page=memory.q(page_at);need(page>>63==1,"actual relative descriptor page")
   at=memory.start+(page&((1<<63)-1))+(index&255)*672
   need(at<=len(raw)-672,"complete84-word observed descriptor")
   node=struct.unpack_from("<84Q",raw,at)
   if not node[38]:continue
   need(node[0]<=4 and node[72] in (0,1,2,3,4,5,6) and node[5] in (0,3,44)
        and node[25] in (0,1),"actual original seven-dtype low-rank graph source domain")
   self.nodes+=1;self.ranks.add(node[0]);self.dtypes.add(node[72])
   self.operations.add(node[5]);self.public.add(node[25])
  for kind in (1,5,6):
   for slot in range(memory.slots):
    at=139264+128+((kind-1)*memory.slots+slot)*64
    row=struct.unpack_from("<8Q",raw,at)
    if not row[1]:continue
    if kind==6:
     need(row[4] in (0,1,2,3),"no new rankN/typed Hold role in original Half arithmetic corpus")
    else:
     offset=row[4] if kind==1 else row[5]
     if kind==1:self.tensor_rows+=1
     else:self.saved_rows+=1
     need(offset<=1073741824,"all actual Tensor/Saved offsets remain in original inline domain")
     self.maximum_offset=max(self.maximum_offset,offset)
 def report(self):
  return dict(schema="heptatorch.half-native.original-observed-source-domain.v1",
   owner_snapshots=self.owners,live_descriptor_observations=self.nodes,
   empty_initial_owners=self.empty,dtypes=sorted(self.dtypes),ranks=sorted(self.ranks),
   graph_operations=sorted(self.operations),public_counts=sorted(self.public),
   maximum_Tensor_or_Saved_byte_offset=self.maximum_offset,
   Tensor_kind1_row4_observations=self.tensor_rows,Saved_kind5_row5_observations=self.saved_rows,
   actual_kind_to_offset_word={"Tensor1":4,"Saved5":5},Weak_kind4_not_mislabelled_as_Saved=True,
   all_original84_descriptor_words_read=True,all_original_complete_Owner_replay_predicates_retained=True,
   expected_numerical_values_computed=False,native_executed=False,Torch_executed=False)
def qualified_replay(runner,report,repository,build,build_sha,output,inputs):
 original=runner.Replay;domain=Domain(runner.Memory)
 class SourceDomainReplay(original):
  def owner(self):
   value=super().owner();domain.observe(value);return value
 runner.Replay=SourceDomainReplay
 try:
  result=runner.qualify(report,repository,build,build_sha,output,inputs)
 finally:
  runner.Replay=original
 observed=domain.report()
 need(observed["owner_snapshots"]==result["owner_snapshots"],"every original physical Owner consumed and checked")
 return result,observed
