"""Preserve complete frozen sources and actual source-proof evidence losslessly."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,shutil,stat,tarfile
Q=Path(__file__).resolve().parent
B=Path('/run/heptatorch-ng3951-command-domain-v1')
S=Path('/run/heptatorch-original35-ng-adapters-v2/complete-frozen-sources-v1')
P=S/'helpers/tools/current_runtime/successor_admission/command_domains_v1'
N=Path('/run/heptatorch-original35-ng-adapters-v2/NG-complete-source-archive-v1/extracted/artifact-0/runtime.hepta')
NS='tools/current_runtime/successor_admission/command_domains_ng3951_v1'
OUT=B/'publication-v1'/'repository'/NS
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def dump(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def main():
 OUT.mkdir(parents=True,exist_ok=False);members={}
 def add(name,p):
  assert name not in members and '..'not in Path(name).parts and not Path(name).is_absolute()
  assert Path(p).is_file();members[name]=Path(p)
 for p in sorted(P.rglob('*')):
  if p.is_file()and'__pycache__'not in p.parts:add('basis/'+str(p.relative_to(P)),p)
 for name,p in [('actual',N),('previous',S/'native-source/runtime.hepta'),('canonical',S/'native-source/canonical800.hepta')]:add('inputs/'+name+'.hepta',p)
 for p in sorted((Q/'source').glob('*.py')):add('source/'+p.name,p);shutil.copyfile(p,OUT/p.name)
 for name in('run_increment.py','probe_components.py','probe_to_command.py','inspect_kind_writes.py','inspect_kind_values.py','package_increment.py'):
  add('scripts/'+name,Q/name);shutil.copyfile(Q/name,OUT/name)
 for folder in('frozen-population','development-preserved'):
  for p in sorted((Q/folder).rglob('*')):
   if p.is_file():add(folder+'/'+str(p.relative_to(Q/folder)),p)
 for name in('component-probe-v1.json.gz','component-probe-v1-summary.json','to-command-v1-report.json.gz','to-command-v1-summary.json','actual-v1-sdk.json'):
  add('evidence/'+name,Q/name)
 for name in('report.json','summary.json'):add('evidence/increment-actual-v1/'+name,B/'increment-actual-v1'/name)
 for name in('scan-postconditions-development-v1.json','scan-postconditions-development-v2.json','lookup-development-v1.json','kind-writes-census-v1.json','kind-values-census-v1.json','kind-values-census-v2.json'):add('evidence/development/'+name,B/name)
 archive=Q/'complete-source-evidence-v1.tar.gz';index={};tar_digest=hashlib.sha256();tar_bytes=0
 with archive.open('xb')as f:
  with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=6)as z:
   class Sink:
    def write(self,b):
     nonlocal tar_bytes
     tar_digest.update(b);tar_bytes+=len(b);return z.write(b)
   with tarfile.open(fileobj=Sink(),mode='w|',format=tarfile.PAX_FORMAT)as t:
    for name,p in sorted(members.items()):
     before=p.stat();raw=p.read_bytes();after=p.stat();assert all(getattr(before,k)==getattr(after,k)for k in('st_size','st_mode','st_mtime_ns','st_ctime_ns'))
     row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode),original_path=str(p));index[name]=row
     info=tarfile.TarInfo(name);info.size=len(raw);info.mode=row['mode'];info.mtime=0;t.addfile(info,io.BytesIO(raw))
  f.flush();os.fsync(f.fileno())
 data=archive.read_bytes();parts=[];(OUT/'archive').mkdir()
 for at in range(0,len(data),48000):
  raw=data[at:at+48000];name='archive/part-'+str(len(parts)).zfill(4)+'.b64';encoded=base64.b64encode(raw)+b'\n';(OUT/name).write_bytes(encoded)
  parts.append(dict(path=name,offset=at,bytes=len(raw),sha256=sha(raw),encoded_bytes=len(encoded),encoded_sha256=sha(encoded)))
 transport=dict(schema='heptatorch.ng3951.command-source-capsule.v1',archive=dict(bytes=len(data),sha256=sha(data),format='gzip-tar'),raw_tar=dict(bytes=tar_bytes,sha256=tar_digest.hexdigest()),parts=parts,member_count=len(index),member_bytes=sum(x['bytes']for x in index.values()),members=index,full_source33_admission='HOLD',native_executed=False)
 dump(OUT/'archive-index.json',transport);dump(Q/'complete-source-evidence-v1-index.json',transport)
 shutil.copyfile(Q/'verify.py',OUT/'verify.py');shutil.copyfile(Q/'README.md',OUT/'README.md')
 for name in('summary.json',):shutil.copyfile(B/'increment-actual-v1'/name,OUT/'actual-summary.json')
 shutil.copyfile(Q/'component-probe-v1-summary.json',OUT/'original-component-summary.json')
 delta={p.name:dict(bytes=len(p.read_bytes()),sha256=sha(p.read_bytes()),mode=420)for p in sorted((Q/'source').glob('*.py'))}
 dump(OUT/'source-lock-delta.json',dict(schema='heptatorch.ng3951.command-source-additions.v1',original_api_sha256=sha((P/'api.py').read_bytes()),original_source_lock_sha256=sha((P/'source-lock.json').read_bytes()),new_modules=delta,original_api_modified=False,original_source_lock_modified=False,final_api_integration='BLOCKED_ON_CONSTRUCTOR_POPULATION_PROVENANCE',runtime_qualification_transferred=False))
 dump(B/'publication-v1'/'packet-preparation.json',dict(namespace=NS,archive=transport['archive'],member_count=len(index),member_bytes=transport['member_bytes'],full_source33_admission='HOLD'))
 print(json.dumps(dict(namespace=NS,archive_bytes=len(data),archive_sha256=sha(data),members=len(index),member_bytes=transport['member_bytes'],parts=len(parts)),sort_keys=True))
if __name__=='__main__':main()
