"""Recover packaging inputs from preserved originals after an executor reset.

This reads every archive member. Only source/preparation inputs are materialized;
the later independent reader restores the complete original execution separately.
No native program is executed and no original physical identity is claimed.
"""
from pathlib import Path
import gzip,hashlib,json,os,stat,sys,tarfile

C=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-f64-clone-dirty-public-custody-v1')
B=Path('/run/heptatorch-f64-clone-dirty-public-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def fpin(p):
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  while True:
   b=f.read(1048576)
   if not b:break
   h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
def write(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==mode
def safe(s):
 p=Path(s);assert not p.is_absolute()and '..'not in p.parts and p.parts
 return p
def physical(p):
 s=p.stat();return[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode)]
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 assert not B.exists()
 index_raw=(C/'index.json').read_bytes();idx=json.loads(index_raw)
 result=json.loads((C/'result.json').read_bytes())
 assert result['status']=='PASS'and result['exit_code']==0 and result['stderr_bytes']==0
 assert idx['complete_member_readback']and idx['complete_population_unchanged']and idx['process_success']
 assert fpin(C/'complete-originals.tar.gz')==idx['archive']==result['archive']
 expected={r['path']:r for r in idx['members']};assert len(expected)==len(idx['members'])==4992
 seen=set();size=0;restored=[]
 with tarfile.open(C/'complete-originals.tar.gz','r|gz')as a:
  for m in a:
   assert m.isfile()and m.name in expected and m.name not in seen
   r=expected[m.name];b=a.extractfile(m).read()
   assert pin(b)=={k:r[k]for k in('bytes','sha256')}and m.mode==r['mode']
   rel=safe(m.name)
   if rel.parts[0]in('artifact-1','artifact-3'):
    sub='repository'if rel.parts[0]=='artifact-1'else'preparation'
    out=B/sub/Path(*rel.parts[1:]);write(out,b,m.mode)
    restored.append(dict(path=m.name,restored_path=str(out),restored_physical=physical(out),original_physical=r['physical'],same_physical_identity=False,**pin(b)))
   seen.add(m.name);size+=len(b)
 assert seen==set(expected)and size==idx['original_bytes']
 # Consume the compressed stream to EOF independently, including final trailer.
 raw_tar_hash=hashlib.sha256();raw_tar_bytes=0
 with gzip.open(C/'complete-originals.tar.gz','rb')as f:
  while True:
   b=f.read(1048576)
   if not b:break
   raw_tar_hash.update(b);raw_tar_bytes+=len(b)
 publisher_index=json.loads((C/'publisher-sources-index.json').read_bytes())
 assert fpin(C/'publisher-sources.tar.gz')==publisher_index['archive']
 pexpect={r['path']:r for r in publisher_index['members']};pseen=set()
 with tarfile.open(C/'publisher-sources.tar.gz','r|gz')as a:
  for m in a:
   assert m.isfile()and m.name in pexpect and m.name not in pseen
   b=a.extractfile(m).read();assert pin(b)=={k:pexpect[m.name][k]for k in('bytes','sha256')}
   write(B/'publisher'/safe(m.name),b,m.mode);pseen.add(m.name)
 assert pseen==set(pexpect)
 record=dict(schema='heptatorch.f64-clone-dirty-public.post-reset-input-recovery.v1',status='PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_SELECTED_INPUT_RECOVERY',
  original_archive=idx['archive'],original_index=pin(index_raw),original_members=len(seen),original_bytes=size,
  original_raw_tar=dict(bytes=raw_tar_bytes,sha256=raw_tar_hash.hexdigest()),original_gzip_EOF_verified=True,
  publisher_archive=publisher_index['archive'],publisher_files=len(pseen),restored_source_files=len(restored),restored=restored,
  old_executor_run_directory_lost=True,original_physical_identities_restored=False,native_reexecuted=False,
  original_successful_execution_preserved=True,complete_independent_execution_restore_still_pending=True)
 b=(json.dumps(record,sort_keys=True,indent=2)+'\n').encode()
 write(C/'post-reset-input-recovery.json',b);write(B/'publisher/post-reset-input-recovery.json',b)
 write(B/'publisher/recover-packaging.py',Path(__file__).read_bytes())
 print(json.dumps({k:v for k,v in record.items()if k!='restored'},sort_keys=True))
if __name__=='__main__':main()
