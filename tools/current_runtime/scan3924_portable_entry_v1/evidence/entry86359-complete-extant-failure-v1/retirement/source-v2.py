"""Retire only the fully archived, terminal old actual-v2 after all consumers finish."""
from pathlib import Path
import base64,hashlib,json,os,shutil,stat
HERE=Path(__file__).resolve().parent
OLD=Path('/run/heptatorch-scan3924-tracked-leaf-portable-v4/actual-v2')
NEW=OLD.with_name('actual-v3')
CONSUMERS=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-public84-reshape36-tracked-leaf-v4/functional-single-cold-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1;b=p.read_bytes();assert ident(s)==ident(p.lstat())and len(b)==s.st_size
 if w is not None:assert pin(b)=={k:w[k]for k in('bytes','sha256')}
 return b,s
def save(p,b):
 with p.open('xb')as f:f.write(b)
 p.chmod(420);assert p.read_bytes()==b
def main():
 os.umask(0o022);A=HERE/'entry86359-complete-extant-archive-v1';OUT=HERE/'entry86359-retirement-v2';assert not OUT.exists()and OLD.is_dir()and NEW.is_dir()and OLD.resolve()==OLD and NEW.resolve()==NEW;OUT.mkdir()
 mr,_=read(A/'manifest.json',dict(bytes=614274,sha256='55771ff4d2b631637d4cdac09733793d6dab9fa287be433df0095d3d098ef5f7'));manifest=json.loads(mr)
 ar,_=read(A/'complete-extant-originals.tar.gz',dict(bytes=60981436,sha256='a292eb4e98ffd60a4381d086933e469d017bbb0129833d1d9652814f43962f6c'))
 ir,_=read(A/'transport-index.json',dict(bytes=471807,sha256='135de920ae85580bf1a3f289a9b9da28c4c764fac493b142c197fc33c5ffe249'));index=json.loads(ir);h=hashlib.sha256();n=0
 for row in index['parts']:
  b,_=read(A/row['path'],row);chunk=base64.b64decode(b,validate=True);assert pin(chunk)==row['decoded']and row['offset']==n;h.update(chunk);n+=len(chunk)
 assert dict(bytes=n,sha256=h.hexdigest())==pin(ar)
 report=json.loads(read(A/'report.json')[0]);assert report['status']=='PASS_COMPLETE_EXTANT_ENTRY_CUSTODY'and report['all_member_bytes_modes_and_identities_verified']and report['all_directory_censuses_verified']and report['archive']==pin(ar)and report['manifest']==pin(mr)and report['entry_outcome']=='FAILED_OR_INCOMPLETE_PORTABLE_ENTRY'
 stages={}
 for name in ['source','ad84-native','ad84-compare','reshape36-native','reshape36-compare']:
  control=CONSUMERS/(name+'-control');raw,_=read(control/'terminal.json');assert read(control/'runner.json')[0]==raw;r=json.loads(raw);assert r['exit_code']==0 and r['stdout_EOF']and r['stderr_EOF']and not r['forced_cleanup']and not r['cleanup_errors']and not r['running_descendants_after_cleanup']
  for stream in('stdout','stderr'):read(control/('runner.'+stream),dict(bytes=r[stream+'_bytes'],sha256=r[stream+'_sha256']))
  proof,_=read(CONSUMERS/name/'report.json');d=json.loads(proof);assert not d['paired_qualification_granted']and not d['public_entry_qualification_granted']
  if name.endswith('compare'):assert d['status']=='PASS_SINGLE_COLD_ORIGINAL_NUMERICAL_FUNCTIONS'and d['failed']==0 and d['differences']==0
  stages[name]=dict(terminal=pin(raw),report=pin(proof))
 rows=[r for r in manifest['files']if r['path'].startswith('actual/')];assert rows and not any(p.is_symlink()for p in OLD.rglob('*'));inventory={p.relative_to(OLD).as_posix()for p in OLD.rglob('*')if p.is_file()};assert inventory=={r['path'][7:]for r in rows}
 for row in rows:
  p=OLD/row['path'][7:];b,s=read(p,row);assert str(p)==row['original_path']and ident(s)==row['physical']and stat.S_IMODE(s.st_mode)==row['mode']
 for name in ('parent-source.json','rank5-source.json','tracked-leaf-source.json'):
  p=NEW/name
  if not p.exists():continue
  proof=json.loads(read(p)[0]);assert isinstance(proof,dict)and all(not path.startswith(str(OLD)+'/')for path in proof.get('inputs',{}))
 active=[]
 for p in NEW.glob('*-control/request.json'):
  raw,_=read(p);assert str(OLD).encode()not in raw;active.append(dict(path=str(p),**pin(raw)))
 before=dict(status='PASS_FULL_ARCHIVE_AND_OLD_SITE_REVALIDATED_BEFORE_RETIREMENT',target=str(OLD),files=len(rows),logical_bytes=sum(r['bytes']for r in rows),archive=pin(ar),transport_index=pin(ir),manifest=pin(mr),whole_transport_reconstructed=True,all_old_bytes_modes_physical_identities_and_census_unchanged=True,consumer_terminals=stages,new_entry_requests=active,new_entry_not_modified=True,original_entry_still_failed=True,original_physical_ids_are_historical_after_retirement=True)
 save(OUT/'before.json',enc(before));save(OUT/'original-files.json',enc(rows));shutil.rmtree(OLD);assert not OLD.exists()and NEW.is_dir()
 after=dict(status='PASS_ARCHIVED_TEMPORARY_OLD_SITE_RETIRED',target=str(OLD),files=before['files'],logical_bytes=before['logical_bytes'],before=pin(enc(before)),original_files=pin(enc(rows)),full_recovery_archive=str(A/'complete-extant-originals.tar.gz'),full_recovery_transport=str(A/'transport-index.json'),new_entry_not_modified=True,old_physical_qualification_transferred=False,paired_qualification_granted=False,public_entry_qualification_granted=False)
 save(OUT/'report.json',enc(after));print(json.dumps(after,sort_keys=True))
if __name__=='__main__':main()
