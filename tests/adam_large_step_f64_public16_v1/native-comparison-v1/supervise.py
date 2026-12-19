#!/usr/bin/env python3
"""Execute both frozen candidates and preserve successful and failing exact comparisons."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--role',choices=['baseline','candidate'],required=True);a=p.parse_args()
 supervisor=R/'basis-process.py';raw=supervisor.read_bytes();assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 spec=importlib.util.spec_from_file_location('beta27_original_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 package=R/(a.role+'-package-v1');d=json.loads((package/'large-step-derivation.json').read_bytes());root=Path(d['root']);native=R/(a.role+'-native-v1');exact=R/(a.role+'-exact-v1')
 reference=Path('/run/heptatorch-optimizer-f64-workbench-v4/large-step-complete-fixed-reference-report.json')
 phases=[('native',[package/'run_native.py','--root',root,'--output',native]),('exact',[package/'compare_component.py','--native',native,'--reference',reference,'--output',exact])]
 terminals=[]
 for name,args in phases:
  out=R/(a.role+'-'+name+'-supervised-v1');out.mkdir(exist_ok=False);argv=[sys.executable,'-I','-S','-B',*map(str,args)]
  (out/'request-intent.json').write_text(json.dumps(dict(argv=argv,cwd=str(R),timeout_seconds=1200,supervisor=pin(raw)),sort_keys=True,indent=2)+'\n')
  t=P.execute(argv,out,1200,cwd=R);(out/'terminal.json').write_text(json.dumps(t,sort_keys=True,indent=2)+'\n');terminals.append(t)
  print(json.dumps(dict(role=a.role,phase=name,terminal=t),sort_keys=True),flush=True)
  assert t['started'] and t['stdout_EOF'] and t['stderr_EOF'] and t['stderr_bytes']==0
  assert not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
  assert t['exit_code']==0 if name=='native' else t['exit_code'] in (0,1)
 report=json.loads((exact/'report.json').read_bytes());assert terminals[-1]['exit_code']==int(bool(report['difference_count']))
 summary=dict(status='COMPLETE_NATIVE_AND_EXACT_COMPARISON',role=a.role,exact_status=report['status'],difference_count=report['difference_count'],cases=report['cases'],cycles=report['cycles'],snapshots=report['snapshots'],fields=report['fields'],frames=report['frames'],words=report['words'],audit=report['audit'],exact_report=pin((exact/'report.json').read_bytes()),fixed_reference=pin(reference.read_bytes()))
 (R/(a.role+'-summary.json')).write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=='__main__':main()
