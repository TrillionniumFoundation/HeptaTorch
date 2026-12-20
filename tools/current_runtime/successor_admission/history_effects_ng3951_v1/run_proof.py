from pathlib import Path
import argparse,gzip,hashlib,json,sys,time,traceback
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'source'))
import history_effects_ng as M
p=argparse.ArgumentParser();p.add_argument('--basis',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
inputs=[a.basis/'runtime.hepta',a.basis/'full-aggregate.hepta',a.basis/'manifest.json',*sorted((a.basis/'units').glob('*.hepta')),Path(__file__),*sorted((ROOT/'source').glob('*.py'))]
before=[dict(path=str(f),mode=f.stat().st_mode&511,**pin(f.read_bytes()))for f in inputs];(a.output/'inputs-before.json').write_text(json.dumps(before,sort_keys=True,indent=2)+'\n');report=dict(status='FAIL_HISTORY_EFFECT_SOURCE_CHECK',native_executed=False,source33_admitted=False)
try:
 for f in inputs:
  if f.is_relative_to(ROOT):
   dest=a.output/'source-inputs'/f.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(f.read_bytes())
 proof=M.prove({f.name:f.read_bytes()for f in(a.basis/'units').glob('*.hepta')},(a.basis/'runtime.hepta').read_bytes(),(a.basis/'full-aggregate.hepta').read_bytes(),(a.basis/'manifest.json').read_bytes());raw=(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode();(a.output/'proof.json').write_bytes(raw);(a.output/'proof.json.gz').write_bytes(gzip.compress(raw,mtime=0))
 after=[dict(path=str(f),mode=f.stat().st_mode&511,**pin(f.read_bytes()))for f in inputs];(a.output/'inputs-after.json').write_text(json.dumps(after,sort_keys=True,indent=2)+'\n');assert before==after
 keys={tuple(r['key'])for c in proof['closures']for r in c['complete_members']};report.update(status=proof['status'],closures=len(proof['closures']),unique_non_error_closure_functions=len(keys),metadata_projections=len(proof['metadata_traces']),discharged_effect_contracts=proof['discharged_effect_contracts'],remaining_modular_contracts=len(proof['remaining_modular_contracts']),proof=pin(raw),inputs=len(before),all_inputs_unchanged=True)
except BaseException:report['error']=traceback.format_exc()
report['elapsed_seconds']=time.monotonic()-started;(a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report),flush=True);raise SystemExit(report['status'].startswith('FAIL'))
