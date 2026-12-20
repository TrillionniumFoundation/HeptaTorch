from pathlib import Path
import sys,traceback,json,hashlib
q=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-ng3951-command-domain-v1/allocator-conditions-v1');sys.path.insert(0,str(q/'source'))
import allocator_conditions as A
import allocator_loop_derivation as L
b={p.name.removesuffix('-current.hepta'):p.read_bytes() for p in (q/'inputs').glob('*-current.hepta')}
try:
    result={'readonly':A.readonly_closure(b),'initialization':A.run_initialization(b),'growth':A.run_growth(b),'capacity':A.run_capacity(b)}
    raw=(json.dumps(L.payload(result),sort_keys=True,indent=2)+'\n').encode()
    d=Path('/run/heptatorch-ng3951-allocator-conditions-v1/development-v2');d.mkdir(parents=True,exist_ok=True);(d/'new-contracts.json').write_bytes(raw)
    print(json.dumps({'status':'SOURCE_CONTRACTS_MATCHED','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'readonly':[x['name'] for x in result['readonly']['complete_closure']], 'growth':{'paths':[len(result['growth'][k]['paths']) for k in ['entry','iteration']],'steps':[result['growth'][k]['steps'] for k in ['entry','iteration']]},'capacity':{'paths':[len(result['capacity'][k]['paths']) for k in ['entry','iteration']],'steps':[result['capacity'][k]['steps'] for k in ['entry','iteration']],'success_paths':result['capacity']['success_paths']}},indent=2))
except BaseException:
    s=traceback.format_exc();(q/'development-contracts-v2.error.txt').write_text(s);print(s);raise
