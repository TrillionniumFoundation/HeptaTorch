#!/usr/bin/env python3
from pathlib import Path
import gc,hashlib,importlib.util,json,sys
R=Path('/dev/shm/heptatorch-root-unified3124-regressions-r116-v1');OBS=R/'observer48';PROJECT=R/'project48';BUILD=Path('/tmp/heptatorch-root-unified3124-r115-v1/paired-v2/native-first')
A=Path('/workspace/scratch/26f138161a0c/unified3124-r116-results');A.mkdir(parents=True,exist_ok=True)
RUN=R/'original48';RUN.mkdir(exist_ok=False)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,x):
 with p.open('x') as f:f.write(json.dumps(x,sort_keys=True,indent=2)+'\n')
source='e43c07e24033eac642b95c043127686161d50e1425f5044527e42da03f2baa9b';native='54f69c0944a54001caed0979463f6411fd5316239b62f277e5e4b1ea934cd08b'
assert pin((BUILD/'runtime.hepta').read_bytes())==dict(bytes=10210578,sha256=source) and pin((BUILD/'heptatorch').read_bytes())==dict(bytes=11694080,sha256=native)
proc=PROJECT/'tests/current_runtime_process.py';assert pin(proc.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
s=importlib.util.spec_from_file_location('unified3124_original48_original_supervisor',proc);P=importlib.util.module_from_spec(s);s.loader.exec_module(P)
initial={str(p):pin(p.read_bytes()) for d in [OBS,PROJECT] for p in d.rglob('*') if p.is_file()}
initial.update({str(BUILD/n):pin((BUILD/n).read_bytes()) for n in ['runtime.hepta','heptatorch','build.json']})
dump(RUN/'inputs.json',initial)
def phase(name,script,args,timeout):
 log=RUN/('process-'+name);log.mkdir();argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)]
 dump(log/'request.json',dict(argv=argv,cwd=str(R),timeout_seconds=timeout))
 receipt=P.execute(argv,log,timeout,cwd=R,mirror_stderr=True);dump(log/'terminal.json',receipt)
 for ch in ['stdout','stderr']:assert pin((log/('runner.'+ch)).read_bytes())==dict(bytes=receipt[ch+'_bytes'],sha256=receipt[ch+'_sha256'])
 assert receipt['started'] and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt.get('timed_out')
 print(json.dumps({'phase':name,'exit_code':receipt['exit_code'],'stdout_bytes':receipt['stdout_bytes'],'stderr_bytes':receipt['stderr_bytes']}),flush=True)
 return receipt
args=['--project',PROJECT,'--build',BUILD,'--reference',PROJECT/'reference/observations.jsonl.gz','--reference-report',PROJECT/'reference/report.json','--output',RUN/'native','--source-sha256',source,'--native-sha256',native,'--functions','3124']
n=phase('native48',OBS/'native.py',args,2100)
native_summary=dict(process_exit_code=n['exit_code'])
if (RUN/'native/report.json').is_file():
 raw=(RUN/'native/report.json').read_bytes();report=json.loads(raw)
 native_summary.update({k:report[k] for k in ['status','cases','failed','observed_gaps','frames','complete_Owner_observations','source','native','source_functions']});native_summary['report']=pin(raw);del report,raw;gc.collect()
dump(RUN/'native-summary.json',native_summary)
common=['--include',OBS,'--include',PROJECT/'tests','--include',PROJECT/'tools','--include',PROJECT/'reference','--include',BUILD/'runtime.hepta','--include',BUILD/'heptatorch','--include',BUILD/'build.json','--include',Path(__file__)]
a=phase('capture-native48',OBS/'archive.py',['--root',RUN/'native','--include',RUN/'process-native48','--include',RUN/'native-summary.json','--include',RUN/'inputs.json',*common,'--output',A/'HeptaTorch_Unified3124_Original48_Complete_r116_v1.zip'],900);assert a['exit_code']==0
assert n['exit_code']==0 and native_summary.get('cases')==48
p=phase('pure48',OBS/'pure.py',['--project',PROJECT,'--native',RUN/'native','--reference',PROJECT/'reference/observations.jsonl.gz','--reference-report',PROJECT/'reference/report.json','--output',RUN/'pure'],1200)
pure_summary=dict(process_exit_code=p['exit_code'])
if (RUN/'pure/report.json').is_file():
 raw=(RUN/'pure/report.json').read_bytes();report=json.loads(raw);pure_summary.update({k:report[k] for k in ['status','cases','frames','complete_Owner_observations','cumulative_raw_Owner_bytes','process_events','Torch_import_events','original_native_failures_preserved','original_observed_gaps','original_native_numerical_PASS']});pure_summary['report']=pin(raw);del report,raw;gc.collect()
dump(RUN/'pure-summary.json',pure_summary)
b=phase('capture-pure48',OBS/'archive.py',['--root',RUN/'pure','--include',RUN/'process-pure48','--include',RUN/'pure-summary.json',*common,'--output',A/'HeptaTorch_Unified3124_Original48_PureComplete_r116_v1.zip'],900);assert b['exit_code']==0
assert all(pin(Path(k).read_bytes())==v for k,v in initial.items())
success=native_summary.get('failed')==[] and native_summary.get('observed_gaps')==0 and p['exit_code']==0 and pure_summary.get('original_native_numerical_PASS') is True
final=dict(schema='heptatorch.unified3124.original48-native-and-pure.r116.v1',status='PASS_NATIVE48_AND_COMPLETE_PURE' if success else 'FAIL_NATIVE48_OR_PURE',native=native_summary,pure=pure_summary,all_original_inputs_unchanged=True,original_observer15_unchanged=True,original_reference_unchanged=True,original_floor_and_budgets_unchanged=True,full_pytorch_rewrite_complete=False)
dump(A/'original48-summary.json',final);print(json.dumps(final),flush=True);raise SystemExit(0 if success else 1)
