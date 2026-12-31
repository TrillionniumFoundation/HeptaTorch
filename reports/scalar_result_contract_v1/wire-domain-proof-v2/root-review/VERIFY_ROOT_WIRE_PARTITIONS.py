from pathlib import Path
import ast,hashlib,itertools,json,types
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(name,path,expected):
 raw=path.read_bytes();assert pin(raw)==expected
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m,raw
W,wire=module('_root_wire',R/'WIRE_ACTUAL_CONTROLLER.py',dict(bytes=26117,sha256='ca20f64c5aab92c1c5cb3aa64bede5b623216ae1fb684e27f39c352e16355190'))
B,basis=module('_root_type_basis',R/'PUBLISHED_TYPE_BASIS.py',dict(bytes=19113,sha256='b347ddd4fea0fbd65f012d9acd1c9bd88ba62c73573aef21d3f220ae7942d823'))
M,model=module('_root_original_hia_model',R/'ORIGINAL_HIA_MODEL.py',dict(bytes=27185,sha256='7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045'))
closure=(R/'PURE_VALUE_CLOSURE.hepta').read_bytes();assert pin(closure)==B.CLOSURE
functions=M.parse(closure.decode());assert set(functions)==W.EXPECTED_FUNCTIONS and len(functions)==16
decoder=W.prove_decoder(functions);assert decoder['complete_load_offsets']==list(range(8)) and decoder['independent_input_bits']==64
regions=B.regions();volumes=B.partition(regions);assert sum(volumes)==1<<192
boxes=W.record_regions(regions);partitions=[]
for opcode,count in ((61102,326),(61103,56),(61104,9)):
 vv=W.check_partition(boxes[opcode],count);assert sum(vv)==1<<448
 partitions.append(dict(opcode=opcode,boxes=count,independent_free_record_bits=448,full_volume=str(sum(vv)),pairwise_disjoint=True,complete=True))
vm=W.Whole(functions,B);intervals=[B.U(a,b) for a in range(9) for b in range(a,9)];checks=0
for a,b in itertools.product(intervals,repeat=2):
 for op in ('ne','le','gt'):
  result=vm.compare(op,a,b)
  actual=frozenset((x!=y if op=='ne' else x<=y if op=='le' else x>y) for x in range(a.lo,a.hi+1) for y in range(b.lo,b.hi+1))
  assert actual<=result;checks+=1
assert sum(p['boxes'] for p in partitions)*48==18768
report=dict(schema='heptatorch.scalar-result.root-whole-wire-partition-and-decoder-review.v1',status='PASS_COMPLETE_RECORD_PARTITIONS_AND_SYMBOLIC_EIGHT_BYTE_DECODER',controller=pin(wire),type_basis=pin(basis),original_model=pin(model),closure=pin(closure),complete_original_functions=16,complete_symbolic_decoder=decoder,partitions=partitions,current_default_states=48,original_total_abstract_regions=18768,independent_extended_comparison_soundness_checks=checks,full_18768_region_execution_repeated=False,native_executed=False,Torch_executed=False,outer_framing_qualified=False,Owner_qualified=False,formal_runtime_qualified=False)
encoded=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(R/'ROOT_WIRE_REVIEW.json').write_bytes(encoded)
print(json.dumps(dict(status=report['status'],review=pin(encoded),partitions=partitions,decoder_steps=decoder['source_steps'],independent_comparison_checks=checks)))
