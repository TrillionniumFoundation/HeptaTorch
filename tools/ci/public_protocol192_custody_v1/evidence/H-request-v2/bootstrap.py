import json,os,pathlib
old_job='1a28a42462b-774e-5fe5'
old_paths=['/tmp/HeptaTorch-public192-complete-custody-source-v1.py','/tmp/HeptaTorch-public192-complete-readback-v1']
assert all(not pathlib.Path(p).exists() and not pathlib.Path(p).is_symlink() for p in old_paths)
markers=[old_job.encode()]+[p.encode() for p in old_paths]
matches=[];count=0
for entry in pathlib.Path('/proc').iterdir():
 if not entry.name.isdecimal() or int(entry.name)==os.getpid():continue
 try:
  if entry.stat().st_uid!=os.getuid():continue
  line=(entry/'cmdline').read_bytes();count+=1
 except (FileNotFoundError,ProcessLookupError):continue
 if any(x in line for x in markers):matches.append(int(entry.name))
assert not matches,'old process exists'
assert all(not pathlib.Path(p).exists() and not pathlib.Path(p).is_symlink() for p in old_paths)
print(json.dumps(dict(schema='heptatorch.public192.custody-predecessor-absence.v1',original_job=old_job,future_fence_sha256='a943f67dc1396534928b9bbbf0c81d4dbdc17fd39b4597dbc270b53bd197d04a',historical_outcome='unknown',matching_processes=matches,same_uid_processes_read=count,absent_paths=old_paths),sort_keys=True),flush=True)
import hashlib,os,pathlib,sys,urllib.request
url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/f3aeabc4110d4e0ca2d734669350ea407f9203fb/tools/ci/public_protocol192_custody_v1/custody.py'
with urllib.request.urlopen(url,timeout=45) as stream:raw=stream.read(11189)
assert len(raw)==11188 and hashlib.sha256(raw).hexdigest()=='b1c24bc2b1aab746191dbe685f9966c128e6a12ee843287b14db73bc13db91c8'
path=pathlib.Path('/tmp/HeptaTorch-public192-complete-custody-source-v2.py')
with path.open('xb') as stream:stream.write(raw)
path.chmod(0o644);assert path.read_bytes()==raw
compile(raw,str(path),'exec')
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(path),'--pack','/tmp/HeptaTorch-public192-complete-readback-v2'])
