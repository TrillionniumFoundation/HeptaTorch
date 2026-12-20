"""Explicit transcription of the four visible executed request bodies."""
from pathlib import Path
import json
R=Path('/run/heptatorch-ng3951-allocator-conditions-v1/publication-v1/repository/tools/current_runtime/successor_admission/allocator_conditions_ng3951_v1')
programs={
'development-v1':r'''from pathlib import Path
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
''',
'development-v2':r'''from pathlib import Path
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
''',
'development-v3':r'''from pathlib import Path
import sys,json,hashlib,traceback
q=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-ng3951-command-domain-v1/allocator-conditions-v1');sys.path.insert(0,str(q/'source'))
import allocator_conditions as A
import allocator_integer_induction as I
try:
 r=I.prove(A);raw=(json.dumps(r,indent=2,sort_keys=True)+'\n').encode();p=Path('/run/heptatorch-ng3951-allocator-conditions-v1/development-v3');p.mkdir(exist_ok=True);(p/'integers.json').write_bytes(raw)
 print(json.dumps({'status':'INTEGER_IDENTITIES_CHECKED','certificates':len(r['certificates']),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}))
except BaseException:
 s=traceback.format_exc();(q/'development-integers-v3.error.txt').write_text(s);print(s);raise
''',
'development-v4':r'''from pathlib import Path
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
'''}
budgets={'development-v1':5000,'development-v2':6000,'development-v3':4000,'development-v4':5000}
for key,program in programs.items():
    # The raw literal above preserves source backslash spelling. In the
    # actual Python program the newline string literal has one backslash.
    program=program.replace("+'\\\\n'", "+'\\n'")
    (R/'records'/key/'stdin-program.transcribed.py').write_text(program)
    value={'origin':'full visible functions.exec exec_command input, transcribed at freeze time',
           'tool':'exec_command','arguments':{'cmd':"python3 -I -S -B - <<'PY'\n"+program+'PY',
           'shell':'/bin/bash','login':False,'workdir':'/','max_output_tokens':budgets[key]}}
    (R/'records'/key/'request.transcribed.json').write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
(R/'packaging/record_original_requests.py').write_bytes(Path(__file__).read_bytes())
print(json.dumps({'status':'FOUR_COMPLETE_VISIBLE_REQUESTS_TRANSCRIBED','separately_measured_original_streams':False}))
