import base64,hashlib,importlib.util,io,json,lzma,tarfile,zipfile
from pathlib import Path
root=Path('/home/agent/heptatorch-root-r27-half53-ci')
package=root/'complete95-packet'
package.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
original=(root/'official.zip').read_bytes()
assert pin(original)==dict(bytes=590593,sha256='fa16bfeafe3fc7ff59df7ad56dbfb955ff461d757c86dc339884ebac0575b920')
proof=json.loads((root/'complete-root-readback.json').read_bytes())
members=proof['members'];objects={}
with zipfile.ZipFile(io.BytesIO(original)) as z:
 for row in members:
  b=z.read(row['path'])
  assert pin(b)=={k:row[k] for k in ('bytes','sha256')}
  if row['sha256'] in objects:assert objects[row['sha256']]==b
  objects[row['sha256']]=b
 report=json.loads(z.read('report.json'))
 for label,t in zip(('restore53','source-inverse'),report['processes']):
  assert t==json.loads(z.read(label+'-terminal.json'))
  assert t['exit_code']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not t['timed_out']
  for channel in ('stdout','stderr'):assert pin(z.read(label+'-'+channel+'.bin'))==t[channel]
 original53=json.loads(z.read('restored-originals-restore-report.json'))
 assert original53['files']==53 and original53['logical_bytes']==684646
 for row in original53['members']:
  assert pin(z.read('restored-originals/'+row['path']))=={k:row[k] for k in ('bytes','sha256')}
 fresh=z.read('fresh-independent-inverse/report.json')
 assert pin(fresh)==report['fresh_report']
 f=json.loads(fresh)
 assert f['audit']==dict(process_attempts=0,Torch_import_attempts=0) and f['whole47_qualified'] is False
 assert report['status']=='PASS_ALL_53_ORIGINALS_AND_FRESH_COMPLETE_SOURCE_INVERSES'
manifest=dict(schema='heptatorch.complete-original-CI-artifact-members.v1',artifact_id=17079040395,run_id=49970428408,head_sha='fd58d67b09c109ae1843a15fe4fcca15807e7425',original_official_zip=pin(original),all_original_ZIP_CRCs_checked=True,files=len(members),logical_bytes=sum(r['bytes'] for r in members),cas={k:len(v) for k,v in objects.items()},members=members,complete_original_validation=proof['status'],ZIP_permissions_treated_as_original_source_modes=False,new_native_execution=False,original_jobs_rerun=False,full_PyTorch_rewrite_complete=False)
assert manifest['files']==95 and manifest['logical_bytes']==1059927
manifest_raw=enc(manifest);(package/'manifest.json').write_bytes(manifest_raw)
stream=io.BytesIO()
with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT) as tar:
 for key in sorted(objects):
  entry=tarfile.TarInfo('cas/'+key);entry.size=len(objects[key]);entry.mode=0o644;entry.mtime=0
  tar.addfile(entry,io.BytesIO(objects[key]))
tar_raw=stream.getvalue();compressed=lzma.compress(tar_raw,format=lzma.FORMAT_XZ,preset=6)
parts=[]
for offset in range(0,len(compressed),393216):
 b=compressed[offset:offset+393216];s=base64.b64encode(b)
 name='payload.tar.xz.base64-part'+format(len(parts),'04d')
 (package/name).write_bytes(s);parts.append(dict(name=name,raw=pin(b),encoded=pin(s)))
index=dict(schema='heptatorch.complete-CI-artifact-content-packet.v1',manifest=pin(manifest_raw),compressed=pin(compressed),tar=pin(tar_raw),parts=parts,all_original_member_bodies_present=True)
(package/'payload-index.json').write_bytes(enc(index))
source=Path('/home/agent/heptatorch-root-r27-ci-preserver/restore.py').read_bytes()
assert pin(source)=={'bytes':4275,'sha256':"6d6d1e710fbf0dd158683a86d34a7cdd3e546c8289ee4d8b91d004d0fbc03bf4"}
(package/'restore.py').write_bytes(source)
spec=importlib.util.spec_from_file_location('actual_root_complete_half95_restore',package/'restore.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
restored=module.restore(package,root/'complete95-replayed')
assert restored['files']==95 and restored['logical_bytes']==1059927
for r in members:
 assert pin((root/'complete95-replayed'/r['path']).read_bytes())=={k:r[k] for k in ('bytes','sha256')}
verification=dict(status='PASS_COMPLETE95_CI_PACKET_REPLAY_AND_ALL_ORIGINAL53_STREAM_JOINS',files=95,logical_bytes=1059927,artifact_id=17079040395,whole_official_zip=pin(original),compressed=pin(compressed),parts=len(parts),all_original53_full_bytes_equal=True,all_actual_terminal_streams_joined=True,original_whole47_qualified=False,new_native_executed=False,restore_report=pin((root/'complete95-replayed-restore-report.json').read_bytes()))
(root/'complete95-verification.json').write_bytes(enc(verification))
files=[]
for f in sorted(package.iterdir()):files.append(dict(local_path=str(f),path='evidence/github-ci-complete/half47-source-49970428408-v1/'+f.name,mode=420,**pin(f.read_bytes())))
for name in ('complete-root-readback.json','complete95-verification.json','complete95-replayed-restore-report.json'):
 f=root/name;files.append(dict(local_path=str(f),path='evidence/github-ci-complete/half47-source-49970428408-v1/'+name,mode=420,**pin(f.read_bytes())))
(root/'complete95-upload-plan.json').write_bytes(enc(dict(files=files)))
print(json.dumps(dict(**verification,publication_files=len(files)),sort_keys=True))
