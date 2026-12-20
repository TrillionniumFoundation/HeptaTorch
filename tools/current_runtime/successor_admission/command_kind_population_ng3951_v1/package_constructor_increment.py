"""Package all actual proof inputs and complete results without changing gates."""
import base64,gzip,hashlib,json,os,shutil,stat,tarfile
from pathlib import Path
Q=Path(__file__).resolve().parent
B=Path('/run/heptatorch-ng3951-command-domain-v1')
S=Path('/run/heptatorch-original35-ng-adapters-v2/complete-frozen-sources-v1')
P=S/'helpers/tools/current_runtime/successor_admission/command_domains_v1'
A=Path('/run/heptatorch-original35-ng-adapters-v2/NG-complete-source-archive-v1/extracted/artifact-0')
ACTUAL=B/'constructor-formal-v3'
NAMESPACE='tools/current_runtime/successor_admission/command_kind_population_ng3951_v1'
ROOT=B/'constructor-publication-v1/repository'/NAMESPACE
ARCHIVE=Q/'constructor-complete-source-evidence-v1.tar.gz'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
class TarHash:
 def __init__(self,stream):self.stream=stream;self.digest=hashlib.sha256();self.bytes=0
 def write(self,raw):self.digest.update(raw);self.bytes+=len(raw);return self.stream.write(raw)
 def flush(self):return self.stream.flush()
def main():
 ROOT.mkdir(parents=True,exist_ok=False);actual=json.loads((ACTUAL/'report.json').read_bytes());assert actual['status']=='PASS_CONDITIONAL_CONSTRUCTOR_LINKAGE_AND_ORIGINAL_REQUEST_INCREMENT'
 members={};aliases={}
 def add(path,relative):
  assert relative not in members and path.is_file()and not path.is_symlink();raw=path.read_bytes();members[relative]=dict(source=str(path),path=relative,bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
 def mapping(path):
  if path.is_relative_to(P):return'inputs/basis/'+str(path.relative_to(P))
  if path.is_relative_to(A):return'inputs/artifact/'+str(path.relative_to(A))
  if path==S/'native-source/canonical800.hepta':return'inputs/canonical800.hepta'
  if path.is_relative_to(Q/'source'):return'source/'+str(path.relative_to(Q/'source'))
  if path.is_relative_to(Q/'frozen-population'):return'inputs/population/'+str(path.relative_to(Q/'frozen-population'))
  if path==Q/'run_constructor_increment.py':return'run_constructor_increment.py'
  raise ValueError('unmapped input '+str(path))
 for path,pin in actual['inputs'].items():
  p=Path(path);raw=p.read_bytes();assert dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))==pin
  name=mapping(p);add(p,name);aliases[path]=name
 for p in sorted(ACTUAL.iterdir()):
  if p.is_file():add(p,'actual/'+p.name)
 for extension in ['stdout','stderr']:add(B/('constructor-formal-v3.'+extension),'actual/process.'+extension)
 add(Q/'owner-kind-read-obligations-v1.json','owner-kind-read-obligations-v1.json')
 for name in ['kind-projection-development-v1','kind-contract-closure-v1','kind-contract-closure-v2','kind-contract-closure-v3','constructor-formal-v2']:
  directory=B/name
  if directory.exists():
   for p in sorted(directory.rglob('*')):
    if p.is_file():add(p,'development/'+name+'/'+str(p.relative_to(directory)))
 for pattern in ['kind-contract-closure-v*.stdout','kind-contract-closure-v*.stderr','constructor-formal-v[12].stdout','constructor-formal-v[12].stderr','kind-projection-controls-v2.json','integer-kind-error-v1.json','integer-binary-kind-v2.json','asstrided-source-domain-v1.json','resource-source-domain-v1.json']:
  for p in sorted(B.glob(pattern)):
   relative='development/'+p.name
   if relative not in members:add(p,relative)
 for p in sorted((Q/'development-preserved').glob('*')):
  if p.is_file()and any(x in p.name for x in ['kind','constructor','compiled']):add(p,'development/preserved-sources/'+p.name)
 for name in ['probe_kind_contract_closure.py','probe_kind_projection.py','probe_kind_projection_controls.py']:add(Q/name,'development/current-probes/'+name)
 assert not ARCHIVE.exists()
 with ARCHIVE.open('xb')as file:
  with gzip.GzipFile(fileobj=file,filename='',mode='wb',mtime=0,compresslevel=6)as zipped:
   stream=TarHash(zipped)
   with tarfile.open(fileobj=stream,mode='w|',format=tarfile.PAX_FORMAT)as archive:
    for name,row in sorted(members.items()):
     p=Path(row['source']);info=tarfile.TarInfo(name);info.size=row['bytes'];info.mode=row['mode'];info.uid=info.gid=0;info.mtime=0;info.uname=info.gname=''
     with p.open('rb')as source:archive.addfile(info,source)
     assert p.stat().st_size==row['bytes']and sha(p.read_bytes())==row['sha256']
  file.flush();os.fsync(file.fileno())
 raw=ARCHIVE.read_bytes();parts=[];(ROOT/'archive').mkdir()
 for offset in range(0,len(raw),48000):
  piece=raw[offset:offset+48000];name='archive/gzip-'+str(offset//48000).zfill(5)+'.base64';encoded=base64.b64encode(piece)+b'\n';(ROOT/name).write_bytes(encoded)
  parts.append(dict(file=name,offset=offset,bytes=len(piece),sha256=sha(piece),file_bytes=len(encoded),file_sha256=sha(encoded)))
 index=dict(schema='heptatorch.ng3951-command-kind-complete-source-evidence.v1',archive_bytes=len(raw),archive_sha256=sha(raw),raw_tar_bytes=stream.bytes,raw_tar_sha256=stream.digest.hexdigest(),members=[{k:v for k,v in row.items()if k!='source'}for name,row in sorted(members.items())],pieces=parts,original_input_aliases=aliases,actual_status=actual['status'],full_source33_admission='HOLD',native_executed=False)
 dump(ROOT/'complete-source-evidence-index.json',index);dump(Q/'constructor-complete-source-evidence-v1-index.json',index)
 for name in ['run_constructor_increment.py','package_constructor_increment.py']:shutil.copyfile(Q/name,ROOT/name)
 shutil.copyfile(Q/'verify_constructor_increment.py',ROOT/'verify.py');(ROOT/'source').mkdir();source_rows={}
 for relative,row in members.items():
  if relative.startswith('source/'):
   shutil.copyfile(row['source'],ROOT/relative);source_rows[relative]=dict(bytes=row['bytes'],sha256=row['sha256'],mode=row['mode'])
 shutil.copyfile(ACTUAL/'report.json',ROOT/'actual-summary.json');shutil.copyfile(Q/'owner-kind-read-obligations-v1.json',ROOT/'owner-kind-read-obligations-v1.json')
 dump(ROOT/'source-lock-delta.json',dict(schema='heptatorch.additive-source-domain-modules.v1',original_api_modified=False,original_source_lock_modified=False,original_guard_budget_modified=False,original_recipe_or_assertion_modified=False,new_modules=source_rows,integration_requires_owner_memory_and_original_prefix_state_premises=True,original_source33_admission='HOLD',native_qualification_transferred=False))
 shutil.copyfile(Q/'constructor-README.md',ROOT/'README.md')
 result=dict(namespace=NAMESPACE,root=str(ROOT),archive=str(ARCHIVE),archive_bytes=len(raw),archive_sha256=sha(raw),raw_tar_bytes=stream.bytes,raw_tar_sha256=stream.digest.hexdigest(),members=len(members),member_bytes=sum(x['bytes']for x in members.values()),pieces=len(parts),status='PACKAGED_PENDING_INDEPENDENT_READER',full_source33_admission='HOLD')
 dump(Q/'constructor-package-v1.json',result);print(json.dumps(result));return 0
if __name__=='__main__':raise SystemExit(main())
