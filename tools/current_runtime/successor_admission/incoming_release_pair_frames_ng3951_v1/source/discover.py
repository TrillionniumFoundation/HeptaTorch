import hashlib,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'source'))
from ssa_paths import linked,Trace,pin
N=R/'inputs/native';D=R/'discovery-v1';D.mkdir(exist_ok=False)
defs,resolutions,exports,units,calls=linked({p.name:p.read_bytes()for p in(N/'units').glob('*.hepta')},(N/'manifest.json').read_bytes())
vm=Trace(defs,resolutions);out={n:vm.run(exports[n])for n in ['so_storage_release','so_version_release','so_slot_drop']}
b=(json.dumps(out,sort_keys=True,indent=2)+'\n').encode();(D/'complete-traces.json').write_bytes(b)
print(json.dumps(dict(trace_file=str(D/'complete-traces.json'),**pin(b),functions={n:dict(events=len(t['events']),paths=len(t['returns']))for n,t in out.items()}),sort_keys=True))
