import hashlib,json,sys,types,traceback
from pathlib import Path
ROOT=Path('/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2')
TYPED_ROOT=Path('/data/heptatorch-1b03-f64-typed-controls-src-v1')
REFERENCE=Path('/home/qian-qi/heptatorch-1b03-f64-evidence-v1/typed-controls-run-v2')
ORIGINAL=Path('/data/heptatorch-1b03-originalf64view-run-v3/original')
BUILD=Path('/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native')
OUT=Path('/home/qian-qi/heptatorch-1b03-f64-evidence-v1/typed-fault-injection-probe-v2')
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def module(p,name):
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
 exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
payload=json.load(sys.stdin);OUT.mkdir(exist_ok=False)
p=OUT/'contract.py';p.write_text(payload['contract'])
assert sha(p.read_bytes())=='227e07484002c1bea52f0dcfdba6735418174301b562816d32aee5a9f729e4db'
report=dict(status='FAIL_DIAGNOSTIC',runtime_qualified=False,complete1175_qualified=False,original_failure_relabelled=False,Torch_executed_by_probe=False,native_executed=False)
try:
 R=module(ROOT/'tests/f64_view/run.py','typed_fault_probe_original_runner');inputs=R.Inputs()
 inputs.bind(p);inputs.bind(ROOT/'tests/f64_view/run.py','8abb8cf8666c859d68038031efa24b426b2cc34a186d13a9905bac263fc868c5')
 for name,pin in (('runtime.hepta','0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6'),('heptatorch','babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c'),('build.json','1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae')):inputs.bind(BUILD/name,pin)
 original,families,plans=R.references(ORIGINAL/'reference',ORIGINAL/'reference-execution',inputs)
 plan=[row for row in plans if row[0]=='packet-controls'];assert len(plan)==1;plan=plan[0]
 previous_contract=module(TYPED_ROOT/'tests/common2019_f64_typed_controls_v1/contract.py','contract')
 reader=module(TYPED_ROOT/'tests/common2019_f64_typed_controls_v1/reference_reader.py','typed_fault_probe_reader')
 typed=reader.read(TYPED_ROOT,REFERENCE/'reference',REFERENCE/'reference-execution',inputs)
 C=module(p,'typed_fault_probe_contract');packet,proof=C.native_adapter(R,typed)
 wire=R.native.load_wire(ROOT,inputs.bind);native=OUT/'native';native.mkdir()
 live=R.execute_plan(BUILD,native,(plan[0],packet,plan[2],plan[3]),wire,inputs,False);dump(OUT/'live.json',live)
 report['native_executed']=live['original_native_process_observed']
 assert live['status']=='PASS',live.get('error')
 replay_packet,replay_proof=C.native_adapter(R,typed);assert replay_proof==proof
 repeated=R.execute_plan(BUILD,native,(plan[0],replay_packet,plan[2],plan[3]),wire,inputs,True);dump(OUT/'replay.json',repeated)
 assert repeated==live
 inputs.recheck()
 report.update(status='PASS_NEW_TYPED_FAULT_INJECTION_DIAGNOSTIC',live=live,whole_current19_controls=True,all_old17_protocol_expectations_unchanged=True,complete_original84word_and8table_model_preserved=True,whole_record_replayed_exactly=True,source_inverse=proof,inputs=inputs.records)
except BaseException as e:report.update(error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
finally:dump(OUT/'report.json',report)
print(json.dumps({k:report.get(k)for k in ('status','runtime_qualified','complete1175_qualified','native_executed','live','error')},sort_keys=True),flush=True)
raise SystemExit(0 if report['status']=='PASS_NEW_TYPED_FAULT_INJECTION_DIAGNOSTIC'else 1)
