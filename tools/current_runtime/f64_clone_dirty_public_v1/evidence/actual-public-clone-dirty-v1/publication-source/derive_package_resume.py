"""Derive bounded-memory archive-only packaging after the executor reset."""
from pathlib import Path
import hashlib,json,os
B=Path('/run/heptatorch-f64-clone-dirty-public-v1')
C=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-f64-clone-dirty-public-custody-v1')
P=B/'publisher'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
raw=(P/'package.py').read_bytes()
assert pin(raw)==dict(bytes=11938,sha256='e3573bcaef66ce89189ffea5c58e0a63e8efb3b9ab0ed6bbba251328274b2f45')
s=raw.decode();edits=[]
def edit(old,new,purpose):
 global s
 assert old!=new and s.count(old)==1,(purpose,s.count(old))
 s=s.replace(old,new);edits.append(dict(old=old,new=new,purpose=purpose))
edit("O=B/'publication-v1'","O=B/'publication-v2'",'Fresh publication namespace after interrupted packaging')
edit("RESTORE=B/'independent-restored-v1'","RESTORE=B/'independent-restored-v2'",'Fresh independent restoration with new physical identities')
edit("def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())\n", "def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())\ndef file_pin(p):\n h=hashlib.sha256();n=0\n with p.open('rb')as f:\n  while True:\n   b=f.read(1048576)\n   if not b:break\n   h.update(b);n+=len(b)\n return dict(bytes=n,sha256=h.hexdigest())\n",'Hash complete containers with one bounded buffer')
edit(" raw=(C/'complete-originals.tar.gz').read_bytes()\n assert pin(raw)==result['archive']==index['archive']", " assert file_pin(C/'complete-originals.tar.gz')==result['archive']==index['archive']\n recovery=json.loads((C/'post-reset-input-recovery.json').read_bytes())\n assert recovery['status']=='PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_SELECTED_INPUT_RECOVERY'\n assert recovery['original_archive']==index['archive'] and not recovery['original_physical_identities_restored']",'Retain original execution archive without loading complete gzip in memory')
edit("'package-derivation.json','README.template.md'", "'package-derivation.json','README.template.md','README.template.initial.md','package.py','derive_package_resume.py','package-resume-derivation.json','initial-packaging-interruption.json','post-reset-input-recovery.json','recover-packaging.py','recover-packaging.syntax-error.py','publisher-sources-index.json'",'Preserve original interrupted packager, recovery, failure and complete inverse')
edit(" with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz')as archive:"," with tarfile.open(C/'complete-originals.tar.gz',mode='r|gz')as archive:",'Read every original member in bounded streaming order')
edit("   original=Path(r['source']);s=original.stat()\n   assert [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,stat.S_IMODE(s.st_mode)]==r['physical']\n   assert original.read_bytes()==b", "   # The original controller already pinned these physical records.\n   # Its /run originals were lost after reset; only archive bytes and modes\n   # are reverified here. New restored inodes never replace old metadata.\n   assert len(r['physical'])==6 and r['physical'][2]==len(b) and r['physical'][5]==member.mode",'Do not claim post-reset physical identity; retain complete archived old metadata')
edit(" gzip_identity=pin(raw)"," gzip_identity=file_pin(C/'complete-originals.tar.gz')",'Use complete streaming original-container identity')
edit(" xz_dir=B/'xz-transfer-v1'"," xz_dir=B/'xz-transfer-v2'",'Fresh XZ path; initial partial container was lost and remains unqualified')
edit(" with gzip.GzipFile(fileobj=io.BytesIO(raw))as original,lzma.open(xz_path,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)as output:"," with gzip.open(C/'complete-originals.tar.gz','rb')as original,lzma.open(xz_path,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=1)as output:",'Low-memory XZ preset1 of identical complete raw tar')
edit(" assert pin((C/'complete-originals.tar.gz').read_bytes())==gzip_identity"," assert file_pin(C/'complete-originals.tar.gz')==gzip_identity\n assert raw_tar==recovery['original_raw_tar']",'Complete source container remains unchanged; exact tar matches independent recovery read')
edit("original_member_bytes_and_modes_unchanged=True,native_executed=False)","original_member_bytes_and_modes_unchanged=True,native_executed=False,\n  original_run_directory_lost_after_executor_reset=True,original_physical_identities_restored=False,\n  initial_packaging_exit_code=137,initial_exit_reason_not_proven=True,xz_preset=1)",'Record actual interruption without changing original successful execution')
edit("  native_replayed_by_publication=False,old_physical_qualification_transferred=False,full_pytorch_rewrite_complete=False,default_runtime_promoted=False,refs_updated=False)","  native_replayed_by_publication=False,old_physical_qualification_transferred=False,full_pytorch_rewrite_complete=False,default_runtime_promoted=False,refs_updated=False,\n  original_run_directory_lost_after_executor_reset=True,original_physical_identities_restored=False,\n  initial_packaging_exit_code=137,initial_exit_reason_not_proven=True,xz_preset=1)",'Expose original reset facts in final manifest')
inverse=s
for r in reversed(edits):
 assert inverse.count(r['new'])==1,r['purpose']
 inverse=inverse.replace(r['new'],r['old'])
assert inverse.encode()==raw
compile(s,'package-resume-v2.py','exec')
template=(P/'README.template.md').read_bytes()
old=b'retained explicitly in `evidence/actual-public-clone-dirty-v1`.\n'
new=old+b'\nThe first archive-only packaging attempt terminated with exit 137 and no error\ntext. An executor reset then removed the temporary run directory. Its complete\ngzip, original index, successful execution result and packager sources survived\nin persistent workspace storage. The cause of exit 137 is not established.\nRecovery checked every original member and the complete gzip trailer before\nresuming with streaming reads and low-memory XZ preset 1. The interrupted\npackager, recovery source, actual SDK record and complete inverse are included.\nNo successful native execution was repeated and no old inode identity is\nclaimed for restored files.\n'
assert template.count(old)==1
write(P/'README.template.initial.md',template)
(P/'README.template.md').write_bytes(template.replace(old,new))
write(P/'package-resume-v2.py',s.encode())
write(P/'derive_package_resume.py',Path(__file__).read_bytes())
record=dict(schema='heptatorch.f64-clone-dirty-public.package-resume-derivation.v1',status='PASS_COMPLETE_SOURCE_INVERSE',parent=pin(raw),derived=pin(s.encode()),changes=edits,complete_inverse=True,template_parent=pin(template),template_derived=pin(template.replace(old,new)),template_edit=dict(old=old.decode(),new=new.decode()),native_executed=False,original_physical_identities_restored=False)
b=(json.dumps(record,sort_keys=True,indent=2)+'\n').encode()
write(P/'package-resume-derivation.json',b);write(C/'package-resume-derivation.json',b)
write(C/'package-resume-v2.py',s.encode())
print(json.dumps({k:v for k,v in record.items()if k not in('changes','template_edit')},sort_keys=True))
