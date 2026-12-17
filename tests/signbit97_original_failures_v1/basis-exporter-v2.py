from pathlib import Path
import base64,gzip,hashlib,json,stat
base=Path('/data');out=base/'heptatorch-26f138-signbit97-preserved-failures-v2';out.mkdir(exist_ok=False)
def ident(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
rows=[];attempts=[]
for version in (1,2):
 for variant in ('original-opcodes','u64max-successor'):
  root=base/('heptatorch-26f138-signbit97-unknown2504-v'+str(version))/'preflight'/variant/'execution-v1'
  reports={name:json.loads((root/name).read_bytes()) for name in ('report.json','native/report.json')}
  assert reports['report.json']['status']=='FAIL' and reports['native/report.json']['status']=='FAIL'
  assert reports['native/report.json']['frames']==0 and reports['native/report.json']['checks']==0
  attempts.append(dict(version=version,variant=variant,actual_native_frames=0,suite_status=reports['report.json']['status'],native_error=reports['native/report.json'].get('error')))
  paths=[root/'report.json',root/'native/report.json']
  paths += [p for p in (root/'processes/native').iterdir() if p.is_file()]
  paths += [root/'native/reference/report.json'] if (root/'native/reference/report.json').is_file() else []
  for rel in ('native/reference-execution','native/reference-process'):
   folder=root/rel
   if folder.is_dir():paths.extend(p for p in folder.iterdir() if p.is_file())
  for p in sorted(set(paths)):
   s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink();b=p.read_bytes();assert len(b)==s.st_size
   rows.append(dict(version=version,variant=variant,relative=str(p.relative_to(root)),path=str(p),original=ident(b),content_base64=base64.b64encode(b).decode()))
payload=(json.dumps(dict(schema='heptatorch.signbit97.original-four-attempts.complete-primary-files.v1',attempts=attempts,originals=rows),sort_keys=True,indent=2)+'\n').encode();packed=gzip.compress(payload,mtime=0);transport=base64.b64encode(packed)+b'\n'
assert gzip.decompress(base64.b64decode(transport[:-1],validate=True))==payload
for row in rows:assert Path(row['path']).read_bytes()==base64.b64decode(row['content_base64'],validate=True)
index=dict(status='PRESERVED_FOUR_ORIGINAL_FAILURES_ZERO_NATIVE_FRAMES',original_files=len(rows),original_bytes=sum(r['original']['bytes'] for r in rows),attempts=attempts,transport=ident(transport),decoded=ident(payload),originals=[{k:v for k,v in r.items() if k!='content_base64'} for r in rows],complete_raw_owner_archive_claimed=False,old_attempts_reclassified=False)
(out/'complete-primary-originals.json.gz.base64').write_bytes(transport);(out/'index.json').write_text(json.dumps(index,sort_keys=True,indent=2)+'\n');print(json.dumps({k:index[k] for k in ('status','original_files','original_bytes','transport')}))
