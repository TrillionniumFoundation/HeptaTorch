import hashlib,pathlib,runpy,urllib.request
R=pathlib.Path('/tmp/HeptaTorch-training-joint3368-binary96-controller-v2')
import json,os
OLD_PATHS=('/tmp/HeptaTorch-training-joint3368-binary96-controller-v1','/tmp/HeptaTorch-training-joint3368-binary96-native-and-replay-v1')
absent=[]
for item in OLD_PATHS:
 try:pathlib.Path(item).lstat()
 except FileNotFoundError:absent.append(item)
 else:raise ValueError('old workload path exists after original future fence: '+item)
visible=[];scanned=0;vanished=[]
for proc in pathlib.Path('/proc').iterdir():
 if not proc.name.isdigit() or int(proc.name)==os.getpid():continue
 try:
  if proc.stat().st_uid!=os.getuid():continue
  command=(proc/'cmdline').read_bytes();scanned+=1
 except (FileNotFoundError,ProcessLookupError):vanished.append(proc.name);continue
 if any(item.encode() in command for item in OLD_PATHS):visible.append(dict(pid=int(proc.name),argv=command.decode('utf-8','backslashreplace').split('\\x00')))
if visible:raise ValueError('old workload command line still visible: '+repr(visible))
PRECONDITION=dict(schema='heptatorch.joint3368.binary96.independent-v2-precondition.v1',original_job_id='1a286fbc79d-774e-3fde',original_digest='f6ab90cd15940e6f3921c0cf023efe5c999a12d9444795d2b66cf21223b8f18b',future_fence_sha256='1a417121c87b3ded1dd52e1403d24bf0ed23efedce646edfe998d566d162b71e',historical_execution_outcome='unknown',original_paths_observed_absent=absent,same_uid_cmdlines_scanned=scanned,transiently_vanished=vanished,matching_visible_cmdlines=visible,current_global_quiescence_claimed=False,original_request_replayed=False)
R.mkdir(parents=True,exist_ok=False)
(R/'original-v1-reconciliation-at-launch.json').write_text(json.dumps(PRECONDITION,sort_keys=True,indent=2)+'\n')
FILES={"H-joint-binary-controller-v2.py":{"bytes":10684,"sha256":"3e08b964031a0db6327848e80a0c54978dc38f7f213e0e4428f74235ff8aa183"},"H-joint-binary-spec-v2.json":{"bytes":56604,"sha256":"50b2495f7f11942817b24182f9549956df6cbf09beff74656665d6d6ae21233e"}}
for name,expected in FILES.items():
 url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/da48a5411dc56e9a18e75e0cc7b4ca33ea482c0d/tests/training_joint3368_binary96_v1/evidence/H-native-request-v2/'+name
 with urllib.request.urlopen(url,timeout=90) as response:raw=response.read(expected['bytes']+1)
 if len(raw)!=expected['bytes'] or hashlib.sha256(raw).hexdigest()!=expected['sha256']:raise ValueError('complete frozen controller '+name)
 with (R/name).open('xb') as f:f.write(raw)
 (R/name).chmod(0o600)
runpy.run_path(str(R/'H-joint-binary-controller-v2.py'),run_name='__main__')
