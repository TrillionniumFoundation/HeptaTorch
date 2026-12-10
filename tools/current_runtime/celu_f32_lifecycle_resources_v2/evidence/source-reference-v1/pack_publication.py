#!/usr/bin/env python3
import base64,hashlib,io,json,lzma,stat,tarfile
from pathlib import Path
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d');R=B/'HeptaTorch'
S=R/'tools/current_runtime/celu_f32_lifecycle_resources_v2'
O=B/'publication-celu-lifecycle-resources-source-reference-v1'
E='tools/current_runtime/celu_f32_lifecycle_resources_v2/evidence/source-reference-v1'
sha=lambda b:hashlib.sha256(b).hexdigest()
gsha=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(mode)
def main():
 final=B/'celu-lifecycle-resources-v2/final1173-source-v1'
 final_report=json.loads((final/'report.json').read_bytes())
 terminal=json.loads((final/'authoritative-terminal.json').read_bytes())
 assert final_report['status']=='PASS_FINAL_SOURCE_ADMISSION_ONLY' and final_report['functions']==1173
 assert final_report['source_sha256']=='ec7e4d09a7ad2a04e7615122721ef02bcafab1bb6b669d328aa6c00db3cc2a62'
 assert final_report['source_contract_sha256']==sha((S/'source-contract.json').read_bytes())
 assert not final_report['native_execution_performed'] and not final_report['compiler_executed'] and not final_report['numerical_qualification_transferred']
 assert terminal['job_id']=='1a26219bd07-10ced-5a2e' and terminal['state']=='succeeded' and terminal['exit_code']==0
 assert terminal['output_complete'] and terminal['output_durable'] and not terminal['timed_out'] and not terminal['cancelled']
 assert not (final/'failure.json').exists()
 O.mkdir(exist_ok=False);originals={};rows={};objects={};entries={}
 execution=O/'execution-inputs'
 raw=(B/'runtime-publications/celu-supplement-executed-inputs-v1.json').read_bytes()
 assert sha(raw)=='cca95e46aff6f27f5266ee021426e52038f424b0f4dcde36030fa5c877cb99ee'
 for name,text in json.loads(raw).items():put(execution/name,text.encode())
 collections=[]
 def collect(directory,prefix):
  census=[]
  for p in sorted(directory.rglob('*')):
   assert not p.is_symlink(),str(p)
   if p.is_dir():continue
   assert stat.S_ISREG(p.stat().st_mode),str(p)
   name=prefix+'/'+str(p.relative_to(directory));assert name not in originals
   originals[name]=p;census.append(str(p.relative_to(directory)))
  collections.append((directory,census))
 for name in ('celu_f32_lifecycle_resources_v1','celu_f32_lifecycle_resources_v2'):
  collect(R/'tools/current_runtime'/name,'HeptaTorch/tools/current_runtime/'+name)
 for name in ('celu-lifecycle-resources-v1','celu-lifecycle-resources-v2'):collect(B/name,'work/'+name)
 collect(execution,'execution-inputs')
 for name in ('celu-supplemental-independent-static-review-v1.json','celu-supplemental-v2-framework-independent-static-review-v1.json'):
  originals['reviews/'+name]=B/name
 for name in ('celu-lifecycle-reference-source-v1.json.xz','celu-lifecycle-reference-source-v2.json.xz','celu-lifecycle-native-source-v1.json.xz'):
  originals['executed-source-payloads/'+name]=B/'runtime-publications'/name
 for name,p in sorted(originals.items()):
  raw=p.read_bytes();digest=sha(raw);rows[name]=dict(bytes=len(raw),sha256=digest,mode=stat.S_IMODE(p.stat().st_mode),source_path=str(p))
  if digest in objects:assert objects[digest]==raw
  else:objects[digest]=raw
 manifest=dict(schema='heptatorch.complete-content-addressed-evidence.v1',files=rows,files_count=len(rows),raw_bytes=sum(r['bytes'] for r in rows.values()),unique_objects=len(objects),native_execution_performed=False,resource_OOM_executed=False,source_and_strict_reference_only=True,external_official_wheel_bytes_copied=False)
 manifest_raw=encoded(manifest);archive=O/'complete.cas.tar.xz'
 with lzma.open(archive,'wb',preset=6) as comp:
  with tarfile.open(fileobj=comp,mode='w|',format=tarfile.PAX_FORMAT) as tar:
   for name,raw in [('manifest.json',manifest_raw)]+[('cas/'+h,objects[h]) for h in sorted(objects)]:
    info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o444;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname='';tar.addfile(info,io.BytesIO(raw))
 restored={}
 with tarfile.open(archive,'r:xz') as tar:
  members=tar.getmembers();assert len(members)==len(objects)+1 and len({m.name for m in members})==len(members)
  for m in members:
   assert m.isfile();raw=tar.extractfile(m).read()
   if m.name=='manifest.json':assert raw==manifest_raw
   else:
    h=m.name.removeprefix('cas/');assert m.name=='cas/'+h and sha(raw)==h and raw==objects[h];restored[h]=raw
 assert set(restored)==set(objects)
 for name,row in rows.items():
  p=O/'roundtrip'/name;put(p,restored[row['sha256']],row['mode'])
  assert p.read_bytes()==originals[name].read_bytes() and p.stat().st_size==row['bytes'] and sha(p.read_bytes())==row['sha256'] and stat.S_IMODE(p.stat().st_mode)==row['mode']
 for directory,census in collections:
  assert [str(p.relative_to(directory)) for p in sorted(directory.rglob('*')) if p.is_file()]==census
  assert not any(p.is_symlink() for p in directory.rglob('*'))
 del restored,objects
 put(O/'complete-members.json',manifest_raw)
 def publish(name,raw,mode=0o644,binary=False):
  assert name not in entries;put(O/'payload'/name,raw,mode)
  entries[name]=dict(path=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=gsha(raw),mode='100755' if mode&0o111 else '100644',binary=binary)
 for p in sorted(S.rglob('*')):
  if p.is_file():publish('tools/current_runtime/celu_f32_lifecycle_resources_v2/'+str(p.relative_to(S)),p.read_bytes(),stat.S_IMODE(p.stat().st_mode))
 small={
 'final1173-source-report.json':'celu-lifecycle-resources-v2/final1173-source-v1/report.json',
 'final1173-source-authoritative-terminal.json':'celu-lifecycle-resources-v2/final1173-source-v1/authoritative-terminal.json',
 'final1173-source-protocol-controls.json':'celu-lifecycle-resources-v2/final1173-source-v1/source-protocol-controls.json',
 'reference-report.json':'celu-lifecycle-resources-v2/reference-v1/report.json',
 'reference-chain.json':'celu-lifecycle-resources-v2/chain.json',
 'reference-authoritative-terminal.json':'celu-lifecycle-resources-v2/authoritative-terminal.json',
 'source-controls-153.json':'celu-lifecycle-resources-v2/source-controls-v1/report.json',
 'native-framework-source-controls-31.json':'celu-lifecycle-resources-v2/native-framework-source-v1/controls/report.json',
 'native-framework-authoritative-terminal.json':'celu-lifecycle-resources-v2/native-framework-source-v1/authoritative-terminal.json',
 'binding-correction.json':'celu-lifecycle-resources-v2/binding-correction-v1/report.json',
 'v1-failure.json':'celu-lifecycle-resources-v1/failure.json',
 'v1-authoritative-terminal.json':'celu-lifecycle-resources-v1/authoritative-terminal.json',
 'v1-source-stderr.txt':'celu-lifecycle-resources-v1/coordinator-logs/source-controls.stderr',
 'independent-static-review.json':'celu-supplemental-independent-static-review-v1.json',
 'independent-framework-review.json':'celu-supplemental-v2-framework-independent-static-review-v1.json'}
 for name,path in small.items():publish(E+'/'+name,(B/path).read_bytes())
 for p in sorted(execution.rglob('*')):
  if p.is_file():publish(E+'/executed-inputs/'+str(p.relative_to(execution)),p.read_bytes())
 publish(E+'/complete-members.json',manifest_raw)
 raw=archive.read_bytes();parts=[]
 for i,offset in enumerate(range(0,len(raw),9000000)):
  part=raw[offset:offset+9000000];name=E+'/archive/complete.cas.tar.xz.part-%04d'%i
  publish(name,part,binary=True);parts.append(dict(path=name,bytes=len(part),sha256=sha(part),git_blob_sha1=gsha(part)))
 index=dict(archive_sha256=sha(raw),archive_bytes=len(raw),parts=parts,manifest_sha256=sha(manifest_raw),source_files=len(rows),source_raw_bytes=manifest['raw_bytes'],unique_cas_objects=len(members)-1,all_original_files_materialized_and_byte_mode_rechecked=True,native_execution_performed=False,resource_OOM_executed=False,blob_uploads_completed=False)
 publish(E+'/archive-index.json',encoded(index))
 finish(publish,entries,manifest,index)

def finish(publish,entries,manifest,index):
 publish(E+'/restore.py',RESTORE.encode())
 publish(E+'/pack_publication.py',Path(__file__).read_bytes())
 result=RESULTS+f"\nArchive: {manifest['files_count']} original files, {manifest['raw_bytes']} bytes, {manifest['unique_objects']} unique objects; {index['archive_bytes']} compressed bytes; SHA256 {index['archive_sha256']}.\n"
 publish(E+'/RESULTS.md',result.encode())
 tree=[]
 for row in sorted(entries.values(),key=lambda x:x['path']):
  raw=(O/'payload'/row['path']).read_bytes();assert sha(raw)==row['sha256'] and gsha(raw)==row['git_blob_sha1']
  item=dict(path=row['path'],mode=row['mode'],type='blob')
  if row['binary']:item['sha']=row['git_blob_sha1']
  else:item['content']=raw.decode()
  tree.append(item)
 put(O/'tree-entries.json',encoded(tree))
 meta=dict(files=sorted(entries.values(),key=lambda x:x['path']),file_count=len(entries),archive=index,root_owns_commit_and_ref=True,git_tree_created=False,all_binary_blobs_created=False,native_numerical_qualification=False)
 put(O/'publication-manifest.json',encoded(meta))
 transport(O/'text-transport-v1',(O/'tree-entries.json').read_bytes())
 for i,p in enumerate(index['parts']):transport(O/'binary-transport-v1'/('part-%04d'%i),(O/'payload'/p['path']).read_bytes())
 print(json.dumps(dict(status='PASS_ALL_ORIGINAL_BYTES_MODES_AND_ARCHIVE_ROUNDTRIP_ONLY',publication=str(O),files=len(entries),binary_parts=len(index['parts']),archive=index,manifest_sha256=sha((O/'publication-manifest.json').read_bytes())),sort_keys=True),flush=True)

def transport(directory,raw):
 rows=[]
 for i,off in enumerate(range(0,len(raw),45000)):
  piece=raw[off:off+45000];text=base64.b64encode(piece);name='chunk-%04d.txt'%i
  put(directory/name,text);rows.append([name,off,len(piece),sha(piece),len(text),sha(text)])
 put(directory/'index.json',encoded(dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=gsha(raw),chunk_directory=str(directory),rows=rows)))

RESULTS='''# CELU supplemental source and strict reference

The strict reference actually passed 86 lifetimes, 92 successful backwards,
20 SavedVersion refusals, ten SavedTensor-freed refusals and four resource
recovery references. Alpha 1.0 and 0.5 each retain all 43 original GELU roles.
This new F32 -0.5 fixture exercises the CELU nonlinear branch; the original
CELU 1,612-case package and its expected values remain unchanged.

Job 59a7 failed before Torch because the GELU observer provenance path was
incorrectly named. Its complete source, controller, stderr and authoritative
terminal are preserved. Corrected job 59be succeeded with exit 0 and complete
durable output: six full-file inverses, 153 source refusals and the full strict
reference. Only the provenance path changed to gelu_f32_qualification_draft_v1;
the reference observer and all numerical and Owner predicates are unchanged.
Job 59f9 then succeeded with exit 0 and complete durable output for four native
framework inverses, 31 additional pressure/OS/Owner controls and complete
frozen-reference readback. Both independent static reviews are included.

Reference report SHA256:
3b91d5b35e4d3ae717b24a6bda196e7abea9de08c860af0ff37aca8b2639c30e.
Observer input contract:
bf4201b347e7b7631fffdacea7d24dc13fba55a8f21d0923bb66a34b0870fcbd.
All 11 original provenance checks and 12,567 installed members passed before
and after the strict reference. Job 5a2e completed the exact 1173 source
binding, complete original800 inverse and eleven source-protocol refusals;
its source report, contract and authoritative terminal are included.
No native CELU execution, real native OOM or cold build is claimed.
All 86 actual lifetimes, four real OOM/recoveries and complete pure replay
remain required on the same final image.

The archive includes all new reference observations, source snapshots, custody
manifests, producers/readers/controllers, actual logs and the original durable
failure. Every file was physically restored and checked by bytes, length and
mode. Archive parts are real publication payloads, not host-only hash pointers;
Git blob receipts are a later transport step. The external 751,277,549-byte
official wheel/install tree is not duplicated; complete strict receipts and
member manifests are retained. The original 1,612-case studies were already
published separately and are not relabeled as new observations.
'''

RESTORE='''#!/usr/bin/env python3
import argparse,hashlib,io,json,stat,tarfile
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--repository',type=Path,required=True);p.add_argument('--index',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
index=json.loads(a.index.read_bytes());parts=[]
for row in index['parts']:
 raw=(a.repository/row['path']).read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256'];parts.append(raw)
raw=b''.join(parts);assert len(raw)==index['archive_bytes'] and sha(raw)==index['archive_sha256']
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz') as tar:
 members=tar.getmembers();assert len({m.name for m in members})==len(members) and all(m.isfile() for m in members)
 manifest_raw=tar.extractfile('manifest.json').read();assert sha(manifest_raw)==index['manifest_sha256'];manifest=json.loads(manifest_raw)
 objects={}
 for m in members:
  if m.name=='manifest.json':continue
  value=tar.extractfile(m).read();h=sha(value);assert m.name=='cas/'+h;objects[h]=value
 assert set(objects)=={r['sha256'] for r in manifest['files'].values()}
 a.output.mkdir(parents=True,exist_ok=False)
 for name,row in manifest['files'].items():
  relative=Path(name);assert not relative.is_absolute() and '..' not in relative.parts
  value=objects[row['sha256']];assert len(value)==row['bytes'];target=a.output/relative;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(value)
  target.chmod(row['mode']);assert sha(target.read_bytes())==row['sha256'] and stat.S_IMODE(target.stat().st_mode)==row['mode']
print(json.dumps(dict(status='PASS_ALL_ORIGINAL_BYTES_AND_MODES_RESTORED',files=len(manifest['files']),bytes=sum(x['bytes'] for x in manifest['files'].values()),native_executed=False),sort_keys=True))
'''
if __name__=='__main__':main()
