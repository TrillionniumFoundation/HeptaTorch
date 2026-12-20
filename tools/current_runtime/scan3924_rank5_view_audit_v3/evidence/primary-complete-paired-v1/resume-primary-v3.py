"""A fresh isolated paired build after the previous tool session was interrupted."""
from pathlib import Path
import hashlib,importlib.util,json,sys,time,stat
BASE=Path('/tmp/HeptaTorch-scan3924-rank5-view-audit-H-v3')
HERE=Path(__file__).resolve().parent
CTRL=HERE/'primary-complete-v3-resume-v1'
PY='/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def main():
 CTRL.mkdir(exist_ok=False);old=HERE/'primary-complete-v3';records=[]
 for directory in (old,BASE/'paired-native-v3'):
  for path in sorted(directory.rglob('*')):
   if path.is_file():
    b=path.read_bytes();s=path.stat();records.append(dict(path=str(path),**pin(b),mode=stat.S_IMODE(s.st_mode),mtime_ns=str(s.st_mtime_ns)))
 save(CTRL/'interrupted-session-observation.json',dict(previous_tool_session=15154,previous_tool_session_lookup='Unknown process id',previous_paired_terminal='UNKNOWN_NO_COMPLETE_RECEIPT_OBSERVED',observation_only=True,previous_outputs_not_modified=True,current_output=str(BASE/'paired-native-v3-resume-v1'),files=records))
 gate=json.loads((BASE/'prepared-source.json').read_bytes());assert gate['status']=='PASS_COMPLETE_PARENT_AND_RANK5_VIEW_AUDIT_SOURCE_ONLY'
 assert gate['candidate_manifest']==dict(bytes=5561,sha256='97fe19f86ff8e63661e2d8106ef2c390c6a069bffa246f372535e2be489fa47f') and gate['external_calls']==31898
 supervisor=Path('/tmp/HeptaTorch-scan3924-native-H-v2/projection-package/basis-process.py');assert pin(supervisor.read_bytes())==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
 spec=importlib.util.spec_from_file_location('rank5_resume_original_supervisor',supervisor);p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
 argv=[PY,'-I','-S','-B',str(BASE/'source/build-paired.py'),'--partition',str(BASE/'partition'),'--manifest-sha256',gate['candidate_manifest']['sha256'],'--external-calls','31898','--source-lock-sha256','7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39','--output',str(BASE/'paired-native-v3-resume-v1')]
 run=CTRL/'paired-native';run.mkdir();save(run/'request.json',dict(argv=argv,timeout_seconds=3600));receipt=p.execute(argv,run,3600,cwd=BASE,mirror_stderr=False)
 save(CTRL/'execution.json',receipt);assert receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt.get('timed_out') and not receipt.get('forced_cleanup') and not receipt.get('running_descendants_after_cleanup') and not receipt.get('cleanup_errors'),receipt
 report=json.loads((BASE/'paired-native-v3-resume-v1/paired.json').read_bytes());save(CTRL/'final.json',dict(status=report['status'],native=report['native'],new_output_identity=True,previous_paired_status='UNKNOWN'))
 print(json.dumps(dict(status=report['status'],native=report['native']),sort_keys=True),flush=True)
if __name__=='__main__':main()
