"""Independent full-byte verification of the actual ae7f analysis archive."""
import argparse,base64,hashlib,json,lzma,stat,tarfile
from pathlib import Path,PurePosixPath
if not __debug__:raise RuntimeError('assertion-enabled archive verification required')
ARCHIVE={'bytes':797588,'sha256':'38683f58ff58d848c7b15e050be9b593f2daf3d6155940f6808854f0c14f0e68'}
MANIFEST={'bytes':18458,'sha256':'54e92a7b2bdfcc65e6fbaefa342ae0772710540987af2b19265e1b294c15bc1d'}
def identity(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def verify(archive,manifest):
 original_archive=archive.read_bytes();original_manifest=manifest.read_bytes()
 assert identity(original_archive)==ARCHIVE and identity(original_manifest)==MANIFEST
 m=json.loads(original_manifest);assert m['member_count']==len(m['members'])==17 and m['original_bytes']==17442259
 assert m['original_job_id']=='1a291869f53-774e-ae7f' and m['classification_pending'] is True and m['general_classifier_complete'] is False
 rows={r['path']:r for r in m['members']};assert len(rows)==17
 for name,r in rows.items():
  p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts and p.as_posix()==name
  assert r['bytes']==r['physical']['st_size'] and r['mode']==stat.S_IMODE(r['physical']['st_mode'])
 seen=set();total=0
 with tarfile.open(archive,'r|xz') as stream:
  for item in stream:
   assert item.name in rows and item.name not in seen and item.isfile()
   row=rows[item.name];assert item.size==row['bytes'] and item.mode==row['mode']
   member=stream.extractfile(item);assert member is not None
   h=hashlib.sha256();n=0
   with member:
    while chunk:=member.read(1024*1024):h.update(chunk);n+=len(chunk)
   assert n==row['bytes'] and h.hexdigest()==row['sha256']
   seen.add(item.name);total+=n
 assert seen==set(rows) and total==17442259
 expanded=0
 with lzma.open(archive,'rb') as stream:
  while chunk:=stream.read(1024*1024):expanded+=len(chunk)
 assert archive.read_bytes()==original_archive and manifest.read_bytes()==original_manifest
 return {'schema':'heptatorch.generator131.source-entry-exclusion.independent-archive-readback.v1','status':'PASS_ALL17_FULL_SOURCE_REPORT_AND_ACTUAL_JOB_MEMBERS','archive':ARCHIVE,'manifest':MANIFEST,'members':17,'original_bytes':total,'expanded_tar_bytes':expanded,'all_member_sha256_and_modes_matched':True,'full_xz_footer_read':True,'classification_pending':True,'general_classifier_complete':False,'whole35_qualified':False,'full_pytorch_rewrite_complete':False,'native_or_Torch_executed':False}
def receive(root):
 manifest=root/'manifest.json';raw=manifest.read_bytes();assert identity(raw)==MANIFEST
 m=json.loads(raw);expected={r['path']:r for r in m['parts']};parts={};receipts=[]
 for p in sorted((root/'batches').glob('*.json'),key=lambda p:int(p.stem)):
  data=json.loads(p.read_bytes());assert data['encoding']=='utf-8' and data.get('truncated') is False
  for f in data['files']:
   row=expected[f['path']];assert row['index'] not in parts and f['eof'] is True
   text=f['text'].encode('ascii');assert len(text)==row['bytes']==f['size'] and hashlib.sha256(text).hexdigest()==row['sha256']==f['sha256'] and f['version']==row['version']
   binary=base64.b64decode(text,validate=True);assert len(binary)==row['raw_bytes'] and hashlib.sha256(binary).hexdigest()==row['raw_sha256']
   parts[row['index']]=binary;receipts.append({'index':row['index'],'version':row['version'],'bytes':len(binary),'sha256':row['raw_sha256']})
 assert set(parts)==set(range(17));archive=b''.join(parts[i] for i in range(17));assert identity(archive)==ARCHIVE
 for row in m['parts']:assert archive[row['offset']:row['offset']+row['raw_bytes']]==parts[row['index']]
 target=root/'complete-source-entry-exclusion-v1.tar.xz';target.write_bytes(archive)
 result=verify(target,manifest);result['immutable_transport_parts']=receipts;return result
def main():
 p=argparse.ArgumentParser();p.add_argument('archive_or_root',type=Path);p.add_argument('manifest',type=Path,nargs='?');p.add_argument('--report',type=Path);a=p.parse_args()
 result=verify(a.archive_or_root,a.manifest) if a.manifest else receive(a.archive_or_root);text=json.dumps(result,sort_keys=True,indent=2)+'\n'
 if a.report:a.report.write_text(text)
 print(text,end='')
if __name__=='__main__':main()
