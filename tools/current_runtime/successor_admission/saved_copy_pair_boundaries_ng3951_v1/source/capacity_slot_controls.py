"""Whole typed capacity mutations and retained complete slot controls."""
import os,json
import capacity_slot_composition as M
import slot_controls as B
from ssa_paths import need,pin,type_proof
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
def run(definitions,resolutions,exports,out):
 out.mkdir(parents=True,exist_ok=False)
 baseline=B.run(definitions,resolutions,exports,out/'slot-baseline')
 tests=[
 ('request-growth-one','  v70:u64 = const() {"value":2}\n','  v70:u64 = const() {"value":1}\n'),
 ('maximum-slot-bound','  v52:u64 = const() {"value":65536}\n','  v52:u64 = const() {"value":65535}\n'),
 ('unavailable-keeps-old-request','  jump b9(v61,v63,v64,v65,v71,v67)\n','  jump b9(v61,v63,v64,v65,v64,v67)\n'),
 ('reversed-final-slot-comparison','  v166:bool = compare.gt(v164,v162)\n','  v166:bool = compare.lt(v164,v162)\n'),
 ('reversed-final-branch','  branch v168 b20(v159,v164,v165) b21(v159)\n','  branch v168 b21(v159) b20(v159,v164,v165)\n'),
 ('availability-wrong-family','  v35:u64 = call(v19,v20) {"function":"so_slot_available"}\n','  v35:u64 = call(v19,v21) {"function":"so_slot_available"}\n'),
 ('reversed-family-guard','  v18:bool = compare.ne(v10,v17)\n','  v18:bool = compare.eq(v10,v17)\n'),
 ('growth-resets-slot-request','  jump b16(v143,v145,v146,v147,v148,v158)\n','  jump b16(v143,v145,v146,v147,v146,v158)\n'),
 ('success-value-two','  v237:u64 = const() {"value":1}\n','  v237:u64 = const() {"value":2}\n'),
 ('success-mutates-header','block b21(v176:mutbuf)\n','block b21(v176:mutbuf)\n  injected_offset:u64 = const() {"value":16}\n  injected_zero:u64 = const() {"value":0}\n  injected_write:u64 = call(v176,injected_offset,injected_zero) {"function":"putw"}\n'),
 ('availability-wrong-reader','  v35:u64 = call(v19,v20) {"function":"so_slot_available"}\n','  v35:u64 = call(v19,v20) {"function":"so_extent_room"}\n'),
 ('growth-add-instead-of-double','  v71:u64 = int.mul.wrap(v64,v70)\n','  v71:u64 = int.add.wrap(v64,v70)\n')]
 rows=[];key=exports['storage_capacity'];original=definitions[key]
 for name,before,after in tests:
  before=before.encode();after=after.encode();need(original.count(before)==1,'one whole capacity mutation site')
  changed=original.replace(before,after,1);variant=dict(definitions);variant[key]=changed
  put(out/'mutations'/name/'original.hepta',original);put(out/'mutations'/name/'changed.hepta',changed)
  typed=type_proof(key,changed,variant,resolutions)
  try:M.capacity_equations(variant,resolutions,exports)
  except ValueError as e:
   rows.append(dict(name=name,whole_changed_source=pin(changed),complete_type_proof=typed,semantic_rejected=True,reason=str(e),source_hash_gate_used=False))
  else:raise ValueError('accepted incorrect whole capacity source '+name)
 proof=dict(status='PASS_COMPLETE_CAPACITY_AND_SLOT_SOURCE_CONTROLS',complete_capacity_mutations=rows,retained_slot_controls=baseline,native_executed=False,source33_admitted=False)
 raw=enc(proof);put(out/'proof.json',raw)
 report=dict(status=proof['status'],complete_typed_capacity_controls=len(rows),complete_typed_slot_controls=baseline['complete_typed_source_controls'],effect_controls=baseline['effect_controls'],proof=pin(raw),source_hash_gate_used=False)
 put(out/'report.json',enc(report));return report
