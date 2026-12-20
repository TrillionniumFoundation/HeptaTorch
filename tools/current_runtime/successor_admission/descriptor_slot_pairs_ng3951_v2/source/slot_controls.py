"""Typed semantic controls for the complete slot birth/availability/lookup theorem."""
import json,os
import slot_birth as M
from ssa_paths import Trace,need,pin,type_proof
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
def literal(v,n):return '  '+v+':u64 = const() {"value":'+str(n)+'}\n'
def run(definitions,resolutions,exports,out):
 out.mkdir(parents=True,exist_ok=False)
 const_tests=[
 ('birth-short-fill','so_slot_new','v45',64,63,'scan'),
 ('birth-nonzero-fill','so_slot_new','v46',0,1,'scan'),
 ('birth-index-zero','so_slot_new','v2',1,0,'scan'),
 ('birth-skips-row','so_slot_new','v53',1,2,'scan'),
 ('availability-index-zero','so_slot_available','v2',1,0,'scan'),
 ('availability-false-success','so_slot_available','v45',0,1,'scan'),
 ('handle-family-shift','so_handle','v5',24,23,'codec'),
 ('handle-generation-shift','so_handle','v3',32,31,'codec'),
 ('slot-row-stride','so_slot_at','v11',64,63,'codec'),
 ('slot-row-base-index','so_slot_at','v4',1,2,'codec'),
 ('lookup-family-mask','so_slot_lookup','v25',255,127,'lookup'),
 ('lookup-index-mask','so_slot_lookup','v35',16777215,65535,'lookup'),
 ('lookup-live-value','so_slot_lookup','v99',1,2,'lookup')]
 tests=[(n,f,literal(v,a),literal(v,b),p)for n,f,v,a,b,p in const_tests]
 for prefix,function in [('birth','so_slot_new'),('availability','so_slot_available')]:
  tests.append((prefix+'-active-row',function,'  v20:bool = compare.eq(v18,v19)\n','  v20:bool = compare.ne(v18,v19)\n','scan'))
  tests.append((prefix+'-generation-overflow',function,'  v33:bool = compare.lt(v31,v32)\n','  v33:bool = compare.le(v31,v32)\n','scan'))
 tests.extend([
 ('birth-zero-live','so_slot_new','  v51:u64 = call(v34,v50,v43) {"function":"so_uput"}\n','  v51:u64 = call(v34,v50,v46) {"function":"so_uput"}\n','scan'),
 ('birth-generation-decrement','so_slot_new','  v44:u64 = int.add.wrap(v42,v43)\n','  v44:u64 = int.sub.wrap(v42,v43)\n','scan'),
 ('birth-handle-family-index-swap','so_slot_new','  v52:u64 = call(v35,v36,v44) {"function":"so_handle"}\n','  v52:u64 = call(v36,v35,v44) {"function":"so_handle"}\n','scan'),
 ('birth-shifted-fill','so_slot_new','  v47:u64 = call(v34,v37,v45,v46) {"function":"so_fill_range"}\n','  shifted_offset:u64 = const() {"value":8}\n  shifted_row:u64 = int.add.wrap(v37,shifted_offset)\n  v47:u64 = call(v34,shifted_row,v45,v46) {"function":"so_fill_range"}\n','scan'),
 ('lookup-final-select-reversed','so_slot_lookup','  v102:u64 = select(v95,v101,v93)\n','  v102:u64 = select(v95,v93,v101)\n','lookup')])
 rows=[]
 for name,function,before,after,phase in tests:
  key=exports[function];raw=definitions[key];before=before.encode();after=after.encode();need(raw.count(before)==1,'one exact semantic mutation site')
  changed=raw.replace(before,after);variant=dict(definitions);variant[key]=changed
  put(out/'mutations'/name/'original.hepta',raw);put(out/'mutations'/name/'changed.hepta',changed)
  typed=type_proof(key,changed,variant,resolutions);vm=Trace(variant,resolutions)
  try:
   if phase=='scan':M.scan(vm,exports,function)
   elif phase=='codec':M.handle_and_row(vm,exports)
   else:M.lookup(vm,exports)
  except ValueError as e:rows.append(dict(name=name,function=list(key),whole_source=pin(changed),complete_type_proof=typed,rejected=True,reason=str(e),source_hash_gate_used=False))
  else:raise ValueError('accepted semantically incorrect complete slot source '+name)
 effects=[]
 for name,value in [('post-write-generation-read',('read','so_uget',M.W,M.ROW,2)),('different-owner-read',('read','so_uget',('buffer',1),M.ROW,1))]:
  try:M.canon(value)
  except ValueError as e:effects.append(dict(name=name,expression=value,rejected=True,reason=str(e)))
  else:raise ValueError('accepted invalid slot read normalization '+name)
 proof=dict(status='PASS_COMPLETE_TYPED_SLOT_SOURCE_CONTROLS',source_controls=rows,effect_controls=effects,native_executed=False,global_memory_induction_complete=False)
 raw=enc(proof);put(out/'proof.json',raw);report=dict(status=proof['status'],complete_typed_source_controls=len(rows),effect_controls=len(effects),proof=pin(raw),source_hash_gate_used=False);put(out/'report.json',enc(report));return report
