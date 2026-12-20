from pathlib import Path
import sys,json,traceback,hashlib
q=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-ng3951-command-domain-v1/allocator-conditions-v1');sys.path.insert(0,str(q/'source'))
import allocator_conditions as A
import allocator_loop_derivation as L
b={p.name.removesuffix('-current.hepta'):p.read_bytes() for p in (q/'inputs').glob('*-current.hepta')}
try:
 r={'lookup':A.run_slot_lookup(b),'caller':A.run_alloc_callsite(b),'capacity_full_u64':A.run_capacity(b)}
 raw=(json.dumps(L.payload(r),indent=2,sort_keys=True)+'\n').encode();p=Path('/run/heptatorch-ng3951-allocator-conditions-v1/development-v4');p.mkdir(exist_ok=True);(p/'caller-lookup.json').write_bytes(raw)
 print(json.dumps({'status':'CALLER_LOOKUP_MATCHED','lookup_paths':len(r['lookup']['source']['paths']),'caller_paths':len(r['caller']['source_control_and_arguments']['paths']),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}))
except BaseException:
 s=traceback.format_exc();(q/'development-caller-v4.error.txt').write_text(s);print(s);raise
