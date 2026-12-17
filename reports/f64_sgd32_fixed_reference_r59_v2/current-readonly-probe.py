import pathlib,os,json,hashlib,fcntl,subprocess
old=pathlib.Path('/data/heptatorch-f64-sgd32-fixed-reference-r58-v1')
new=pathlib.Path('/data/heptatorch-f64-sgd32-fixed-reference-r59-v2')
env=pathlib.Path('/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json')
private=env.parent/'private';lock=private/'strict-oracle.lock'
old_exists=old.exists();new_exists=new.exists();matches=[];seen=0;uid=os.getuid()
for p in pathlib.Path('/proc').iterdir():
 if not p.name.isdigit() or int(p.name)==os.getpid():continue
 try:
  if p.stat().st_uid!=uid:continue
  raw=(p/'cmdline').read_bytes();argv=[x.decode(errors='replace') for x in raw.split(b'\0') if x];seen+=1
 except (FileNotFoundError,PermissionError,ProcessLookupError):continue
 if any(a==str(old) or a.startswith(str(old)+'/') or a==str(new) or a.startswith(str(new)+'/') or a.startswith(str(private/'bin')+'/python') for a in argv):matches.append({'pid':int(p.name),'argv':argv})
 assert seen<8192
unit=subprocess.run(['/usr/bin/systemctl','--user','show','hepta-runtime-job-1a2850f95b7-774e-2a0e','-p','LoadState','-p','ActiveState','-p','SubState','-p','MainPID'],capture_output=True,check=False)
b=env.read_bytes();env_pin={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
assert env_pin=={'bytes':1744,'sha256':'0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0'}
f=os.open(lock,os.O_RDONLY)
try:
 fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);available=True;fcntl.flock(f,fcntl.LOCK_UN)
except BlockingIOError:available=False
finally:os.close(f)
result={'schema':'heptatorch.sgd32-exact-fenced-identity-current-probe.v1','old_output_exists':old_exists,'new_output_exists':new_exists,'same_uid_processes_observed':seen,'matching_processes':matches,'private_lock_available_at_probe':available,'environment':env_pin,'original_unit':{'returncode':unit.returncode,'stdout':unit.stdout.decode(),'stderr':unit.stderr.decode()},'historical_outcome':'UNKNOWN','future_fence_sha256':'767c7bdd1aa0f8acf087cf4ca113063596b1169cca5a4e6de02c745ded135f1c','new_reference_started':False}
print(json.dumps(result,sort_keys=True),flush=True)
assert not old_exists and not new_exists and not matches and available
assert 'MainPID=0' in result['original_unit']['stdout'] and 'ActiveState=active' not in result['original_unit']['stdout']
