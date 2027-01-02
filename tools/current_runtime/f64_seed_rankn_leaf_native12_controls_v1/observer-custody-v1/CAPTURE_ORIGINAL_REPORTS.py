import hashlib,json,os,resource,signal
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
S=Path('/home/qq/HeptaTorch-work/precision-f64-seed-bridge-r69-v1');O=S/'observer-custody-v1';O.mkdir(exist_ok=False)
rows=[]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
for name,path,want in [('READONLY_REPORT.json',S/'strict-observer-readonly-v4/REPORT.json',(97020,'3f27babf18d49a39c4b529eccf4d7d294e6a8e858995c48942ea74142cccacac')),('NATIVE_IMAGE_BINDING.json',Path('/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/native-binding-v1/NATIVE_IMAGE_BINDING.json'),(263438,'1b76fadfd274f24c6d76af9a85ddc53dd0ea7c9e2e3f5ccbdcbe71ff5601d1c7'))]:
 b=path.read_bytes();assert (len(b),hashlib.sha256(b).hexdigest())==want;parts=[]
 for at in range(0,len(b),32000):
  raw=b[at:at+32000];p=O/name/('%08d.txt'%at);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
  assert p.read_bytes()==raw;parts.append(dict(path=str(p),offset=at,content=pin(raw)))
 assert path.read_bytes()==b;rows.append(dict(name=name,path=str(path),content=pin(b),fragments=parts))
raw=(json.dumps(dict(schema='heptatorch.seed64.observer-original-custody.v1',rows=rows,physical_ns_reencoding=False,native_executed=False),sort_keys=True,indent=2)+'\n').encode()
with(O/'INDEX.json').open('xb')as f:f.write(raw)
assert (O/'INDEX.json').read_bytes()==raw;signal.alarm(0);print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_REPORT_CAPTURE',INDEX=pin(raw))),flush=True)
