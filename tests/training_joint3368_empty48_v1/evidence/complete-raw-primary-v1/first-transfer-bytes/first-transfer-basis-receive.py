from pathlib import Path
import base64,hashlib,json,os,sys
ROOT=Path('/tmp/HeptaTorch-empty3368-complete-primary-v1')
REMOTE='/tmp/HeptaTorch-training-joint3368-empty48-complete-readback-v1/complete-native-and-pure.tar.gz'
VERSION='2050:43403622:1836930:1797560799301970131:1797560799301970131'
SIZE=1836930
SHA='2acba1ef8c74709c1d79b802ef132478d182853396b83e6ae78ea77a488cb018'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.is_file() and not p.is_symlink() and p.read_bytes()==b
 else:
  with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
  p.chmod(0o600)
s=os.statvfs('/tmp');assert s.f_bavail*s.f_frsize>=512<<20
ROOT.mkdir(exist_ok=True)
for j in json.loads(Path(sys.argv[1]).read_bytes()):
 b=base64.b64decode(j['data_base64'],validate=True)
 assert j['path']==REMOTE and j['version']==VERSION and j['size']==SIZE
 assert j['offset']%65536==0 and 0<=j['offset']<SIZE
 assert len(b)==min(65536,SIZE-j['offset']) and j['next_offset']==j['offset']+len(b)
 assert j['eof']==(j['next_offset']==SIZE) and hashlib.sha256(b).hexdigest()==j['chunk_sha256']
 p=ROOT/'chunks'/('%012d.bin'%j['offset']);put(p,b)
 row={k:v for k,v in j.items() if k!='data_base64'}
 put(ROOT/'ranges'/('%012d.json'%j['offset']),(json.dumps(row,sort_keys=True,indent=2)+'\n').encode())
rows=[];offset=0
while (ROOT/'ranges'/('%012d.json'%offset)).exists():
 j=json.loads((ROOT/'ranges'/('%012d.json'%offset)).read_bytes())
 b=(ROOT/'chunks'/('%012d.bin'%offset)).read_bytes();assert pin(b)==dict(bytes=j['next_offset']-offset,sha256=j['chunk_sha256'])
 rows.append(j);offset=j['next_offset']
ledger=dict(schema='heptatorch.empty3368.single-version-binary-transfer.v1',remote=REMOTE,expected_version=VERSION,expected_size=SIZE,expected_sha256=SHA,complete_ranges=rows,complete_prefix_bytes=offset,complete=offset==SIZE)
tmp=ROOT/'ledger.tmp';tmp.write_text(json.dumps(ledger,sort_keys=True,indent=2)+'\n');tmp.replace(ROOT/'transfer-ledger.json')
if offset==SIZE:
 b=b''.join((ROOT/'chunks'/('%012d.bin'%r['offset'])).read_bytes() for r in rows)
 assert pin(b)==dict(bytes=SIZE,sha256=SHA)
 put(ROOT/'complete-native-and-pure.tar.gz',b)
print(json.dumps(dict(complete_ranges=len(rows),complete_prefix_bytes=offset,complete=offset==SIZE),sort_keys=True))

