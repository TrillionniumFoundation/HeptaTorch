"""Run the complete rank-five source gate and two cold builds under the original supervisor."""
from pathlib import Path
import hashlib,importlib.util,json,sys,time
BASE=Path('/tmp/HeptaTorch-scan3924-rank5-view-audit-H-v3')
CTRL=Path(__file__).resolve().parent/'primary-complete-v3'
PY='/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3'
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def main():
 CTRL.mkdir(exist_ok=False);supervisor=Path('/tmp/HeptaTorch-scan3924-native-H-v2/projection-package/basis-process.py');raw=supervisor.read_bytes();assert len(raw)==9586 and hashlib.sha256(raw).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
 spec=importlib.util.spec_from_file_location('rank5_primary_original_supervisor',supervisor);p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
 lock='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39';phases=[]
 def run(name,argv,seconds):
  out=CTRL/name;out.mkdir();cmd=[PY,'-I','-S','-B',*map(str,argv)];save(out/'request.json',dict(argv=cmd,timeout_seconds=seconds));receipt=p.execute(cmd,out,seconds,cwd=BASE,mirror_stderr=False);phases.append(dict(name=name,receipt=receipt));save(CTRL/('phases-through-'+name+'.json'),phases)
  assert receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt.get('timed_out') and not receipt.get('forced_cleanup') and not receipt.get('running_descendants_after_cleanup') and not receipt.get('cleanup_errors'),receipt
  print(json.dumps(dict(phase=name,status='PASS_ORIGINAL_SUPERVISED_PROCESS',receipt=receipt),sort_keys=True),flush=True)
 run('prepare-source',[BASE/'source/check.py','--source-lock-sha256',lock,'--prepare','--output',BASE/'prepared-source.json'],1200)
 gate=json.loads((BASE/'prepared-source.json').read_bytes());run('paired-native',[BASE/'source/build-paired.py','--partition',BASE/'partition','--manifest-sha256',gate['candidate_manifest']['sha256'],'--external-calls',str(gate['external_calls']),'--source-lock-sha256',lock,'--output',BASE/'paired-native-v3'],3600)
 final=json.loads((BASE/'paired-native-v3/paired.json').read_bytes());save(CTRL/'final.json',dict(status=final['status'],native=final['native'],phases=phases,host='Primary',new_physical_identity=True));print(json.dumps(dict(status=final['status'],native=final['native']),sort_keys=True),flush=True)
if __name__=='__main__':main()
