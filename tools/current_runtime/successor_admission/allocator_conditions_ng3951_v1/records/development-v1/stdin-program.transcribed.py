from pathlib import Path
import sys,traceback,json,hashlib
q=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-ng3951-command-domain-v1/allocator-conditions-v1');sys.path.insert(0,str(q/'source'))
import allocator_conditions as A
import allocator_loop_derivation as L
b={p.name.removesuffix('-current.hepta'):p.read_bytes() for p in (q/'inputs').glob('*-current.hepta')}
old={p.name.removesuffix('-previous.hepta'):p.read_bytes() for p in (q/'inputs').glob('*-previous.hepta')}
try:
    inverse=A.source_inverse(b,old)
    r=A.run_core(b)
    report=L.payload(r);raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
    d=Path('/run/heptatorch-ng3951-allocator-conditions-v1/development-v1');d.mkdir(parents=True,exist_ok=True);(d/'core.json').write_bytes(raw)
    print(json.dumps({'status':'CORE_TRANSITIONS_MATCHED','segments':{k:{'paths':len(v['paths']),'steps':v['steps']} for k,v in r['segments'].items()},'coverage':r['whole_loop_coverage'],'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'inverse':inverse},indent=2))
except BaseException:
    s=traceback.format_exc();(q/'development-core-v1.error.txt').write_text(s);print(s);raise
