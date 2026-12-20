#!/usr/bin/env python3
"""Semantic mutations: deliberately bypass identity locks, never run native."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"source"))
import descriptor_copy_ng as m
from ssa_paths import Trace,linked,pin,need
ap=argparse.ArgumentParser();ap.add_argument("--basis",required=True);ap.add_argument("--output",required=True);args=ap.parse_args()
b=Path(args.basis);out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
defs,res,exports,units,calls=linked({p.name:p.read_bytes() for p in (b/"units").glob("*.hepta")},(b/"manifest.json").read_bytes())
specs=[
 ("snapshot-short-zero","history_snapshot",'"value":672}', '"value":40}',"constructor",{}),
 ("snapshot-shape-over-kind","history_snapshot",'"value":96}', '"value":40}',"constructor",{}),
 ("typed-requires-over-kind","typed_descriptor",'"value":32}', '"value":40}',"wrapper",{}),
 ("scalar-requires-over-kind","scalar_previous_typed_descriptor",'  v469:u64 = const() {"value":32}', '  v469:u64 = const() {"value":40}',"constructor",{1:4}),
 ("transfer-introduces-scan-kind","history_transfer_role",'  v8:u64 = const() {"value":0}', '  v8:u64 = const() {"value":63320}',"transfer",{}),
 ("transfer-reads-destination","history_transfer_role",'  v6:u64 = call(v0,v5)', '  v6:u64 = call(v0,v4)',"transfer",{}),
 ("capture-partial-kind-write","history_capture",'  v275:u64 = const() {"value":40}', '  v275:u64 = const() {"value":41}',"capture",{}),
 ("allocation-nonzero-fill","alloc",'  v82:u64 = const() {"value":0}', '  v82:u64 = const() {"value":63320}',"alloc",{}),
 ("descriptor-page-short-allocation","descriptor_page",'"value":172032}', '"value":172024}',"page",{1:("interval",0,65535,"valid_node_id")}),
 ("copy-source-offset-alias","so_copy_range",'  v7:u64 = int.add.wrap(v5,v3)', '  v7:u64 = int.add.wrap(v5,v2)',"primitives",{}),
 ("migration-copy-new-capacity","so_state_migrate",'  v73:u64 = call(v42,v41,v71,v72,v46)', '  v73:u64 = call(v42,v41,v71,v72,v44)',"migration",{}),
 ("migration-missing-row-kind","so_state_migrate",'  v32:u64 = const() {"value":8}', '  v32:u64 = const() {"value":7}',"migration",{}),
 ("clone-shifted-whole-copy","clone_state",'  v28:u64 = const() {"value":0}', '  v28:u64 = const() {"value":1}',"clone",{}),
 ("typed-nan-integer-constant","typed_descriptor",'"value":32}', '"value":NaN}',"wrapper",{}),
 ("putw-out-of-range-u8-constant","putw",'  v25:u64 = const() {"value":1}', '  v25:u8 = const() {"value":256}',"primitives",{}),
 ("valid-u8-wrap-must-not-use-u64","so_data_base",'block b0(v0:u64)\n','block b0(v0:u64)\n  narrow_a:u8 = const() {"value":250}\n  narrow_b:u8 = const() {"value":10}\n  narrow_sum:u8 = int.add.wrap(narrow_a,narrow_b)\n',"primitives",{}),
 ("valid-u32-wrap-must-not-use-u64","so_data_base",'block b0(v0:u64)\n','block b0(v0:u64)\n  narrow_a:u32 = const() {"value":4294967295}\n  narrow_b:u32 = const() {"value":1}\n  narrow_sum:u32 = int.add.wrap(narrow_a,narrow_b)\n',"primitives",{}),
]
checks={"constructor":m.check_constructor,"wrapper":m.check_wrapper,"transfer":m.check_transfer,"capture":m.check_capture,"alloc":m.check_alloc,"page":m.check_page,"migration":m.check_migration,"clone":m.check_clone}
rows=[]
for number,(label,name,old,new,kind,overrides) in enumerate(specs):
 key=exports[name];original=defs[key];needle=old.encode();replacement=new.encode()
 need(original.count(needle)==1,"unique negative mutation "+label)
 changed=original.replace(needle,replacement);case=out/("%02d-%s"%(number,label));case.mkdir()
 (case/"old.hepta").write_bytes(original);(case/"new.hepta").write_bytes(changed)
 mutated=dict(defs);mutated[key]=changed;vm=Trace(mutated,res);rejection=None
 try:
  if kind=="primitives":
   m.check_primitives({n:vm.run(exports[n],{3:0} if n in ("memory_fill","so_fill_range") else None) for n in m.PRIMITIVES})
  else:checks[kind](vm.run(key,overrides))
 except ValueError as exc:rejection=str(exc)
 need(rejection is not None,"semantic mutation incorrectly admitted "+label)
 row=dict(label=label,function=name,unit=key[0],old=pin(original),new=pin(changed),old_fragment=old,new_fragment=new,identity_lock_bypassed=True,semantic_rejection=rejection,status="REJECTED")
 (case/"report.json").write_text(json.dumps(row,sort_keys=True,indent=2)+"\n");rows.append(row)
report=dict(status="PASS_ALL_SEMANTIC_NEGATIVE_CONTROLS",count=len(rows),controls=rows,all_identity_locks_bypassed=True,native_executed=False,source33_admitted=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(out/"report.json").write_bytes(raw)
print(json.dumps(dict(status=report["status"],count=len(rows),report=pin(raw)),sort_keys=True))
