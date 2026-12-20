"""Derive NG535 publication, preserving the original gzip and identical raw tar."""
from pathlib import Path
import hashlib,json
B=Path('/run/heptatorch-f64-clone-dirty-public-v1');OLD=Path('/run/heptatorch-f64-clone-parent-public-v1');P=B/'publisher'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def main():
 parent=(OLD/'publisher/package.py').read_bytes();text=parent.decode();edits=[]
 def replace(old,new,count=1):
  nonlocal text
  if count is None:count=text.count(old);assert count>0
  assert text.count(old)==count,(old,text.count(old),count)
  text=text.replace(old,new);edits.append(dict(before=old,after=new,count=count))
 replace('f64-clone-parent-public','f64-clone-dirty-public',None)
 replace('f64_clone_parent_public_v1','f64_clone_dirty_public_v1',None)
 replace('actual-public-clone-v1','actual-public-clone-dirty-v1',None)
 replace('HT_F64_CLONE_PARENT','HT_F64_CLONE_DIRTY',None)
 replace('native-f64-clone-parent','native-f64-clone-dirty',None)
 replace('import base64,gzip,hashlib,io,json,os,shlex,stat,subprocess,sys,tarfile,time','import base64,gzip,hashlib,io,json,lzma,os,shlex,stat,subprocess,sys,tarfile,time')
 replace("assert len(profile['files'])==207","assert len(profile['files'])==242")
 start=text.index(" parent=(W/'f64-matmul-public-v1/verify_archives.py').read_bytes()")
 end=text.index(" source_stages=",start)
 old=text[start:end]
 new=""" for name in ['verify_archives.py','verify_actual.py']:
  write(PKG/name,(B/'publisher'/name).read_bytes())
 for name in ['parent-verify-actual.py','actual-auditor-derivation.json','derive_auditor.py','derive_package.py','parent-package.py','package-derivation.json','README.template.md']:
  write(PKG/E/'publication-source'/name,(B/'publisher'/name).read_bytes())
"""
 replace(old,new)
 replace("('clone-matmul36',36)]","('clone-matmul36',36),('dirty32',32),('lifecycle22',22),('f64-controls4',4),('interactions42',42)]")
 replace(" for n in native_stages+['numerical-'+n for n,c in matrices]:wanted['artifact-0/'+n+'/report.json']=n+'-report.json'"," for n in native_stages+['numerical-'+n for n,c in matrices]:\n  auxiliary=n in('numerical-lifecycle22','numerical-f64-controls4')\n  wanted['artifact-0/'+n+('/receipt.json'if auxiliary else '/report.json')]=n+'-report.json'\n  if auxiliary:wanted['artifact-0/'+n+'/actual/report.json']=n+'-nested-report.json'")
 replace("len(reports)==len(wanted)==20","len(reports)==len(wanted)==27")
 replace(" with gzip.GzipFile(fileobj=io.BytesIO(raw))as z:\n  while z.read(1048576):pass", """ gzip_identity=pin(raw)
 xz_dir=B/'xz-transfer-v1';xz_dir.mkdir(exist_ok=False)
 xz_path=xz_dir/'complete-originals.tar.xz'
 h=hashlib.sha256();raw_size=0
 with gzip.GzipFile(fileobj=io.BytesIO(raw))as original,lzma.open(xz_path,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)as output:
  while True:
   b=original.read(1048576)
   if not b:break
   output.write(b);h.update(b);raw_size+=len(b)
 raw_tar=dict(bytes=raw_size,sha256=h.hexdigest())
 verify_hash=hashlib.sha256();verify_size=0
 with gzip.open(C/'complete-originals.tar.gz','rb')as original,lzma.open(xz_path,'rb')as transported:
  while True:
   left=original.read(1048576);right=transported.read(1048576)
   assert left==right
   if not left:break
   verify_hash.update(left);verify_size+=len(left)
 assert dict(bytes=verify_size,sha256=verify_hash.hexdigest())==raw_tar
 assert pin((C/'complete-originals.tar.gz').read_bytes())==gzip_identity
 raw=xz_path.read_bytes()
 equivalence=dict(schema='heptatorch.f64-clone-dirty-public.original-container-equivalence.v1',status='PASS_COMPLETE_RAW_TAR_BYTE_EQUALITY',
  original_gzip=gzip_identity,xz=pin(raw),raw_tar=raw_tar,original_members=index['member_count'],original_bytes=total,
  original_gzip_preserved_path=str(C/'complete-originals.tar.gz'),original_gzip_preserved=True,
  original_gzip_bytes_in_Git=False,raw_tar_compared_byte_for_byte=True,original_member_bytes_and_modes_unchanged=True,native_executed=False)
 write(PKG/E/'container-equivalence.json',equivalence);write(C/'container-equivalence.json',equivalence)""")
 replace("PASS_SOURCE_NATIVE_COLD_PAIR_AND_435_CASES","PASS_SOURCE_NATIVE_COLD_PAIR_AND_535_CASES")
 replace("actual['numerical_cases']==435","actual['numerical_cases']==535")
 replace("len(actual['phases'])==17","len(actual['phases'])==22")
 replace("heptatorch.f64-clone-dirty-public.complete-originals-transfer.v1","heptatorch.f64-clone-dirty-public.complete-originals-xz-transfer.v1")
 replace("dict(name='public-actual-v1',archive=pin(raw),index_path=","dict(name='public-actual-v1',transport='xz-of-identical-original-raw-tar',archive=pin(raw),original_gzip=gzip_identity,raw_tar=raw_tar,index_path=")
 replace("for n in ['derive_entry.py','derivation-result.json','local-input-recovery.json','fixed-N-publication-manifest.json']:","for n in ['derive_entry.py','derivation-result.json','Git-ng-manifest.txt','frozen535-sources-before.json','frozen535-sources-after.json','original535-controller.py','original535-report.json','composition-report.json']:")
 replace("'--package',str(PKG),'--restore',str(RESTORE)","'--package',str(PKG),'--original-gzip',str(C/'complete-originals.tar.gz'),'--restore',str(RESTORE)")
 replace("audit['numerical_cases']==435","audit['numerical_cases']==535")
 start=text.index(" readme=r'''")
 end=text.index("\n write(PKG/'README.md'",start)
 old=text[start:end]
 replace(old," readme=(B/'publisher/README.template.md').read_text().format(elapsed=result['elapsed_seconds'],members=index['member_count'],original_bytes=total,archive_bytes=len(raw),archive_sha=pin(raw)['sha256'],gzip_bytes=gzip_identity['bytes'],gzip_sha=gzip_identity['sha256'],raw_tar_bytes=raw_tar['bytes'],raw_tar_sha=raw_tar['sha256'])")
 replace("actual_cases=435,actual_phases=17","actual_cases=535,actual_phases=22")
 replace("source_inputs=207,fixed_inputs=69","source_inputs=242,fixed_inputs=69",2)
 replace("complete_originals=dict(members=index['member_count'],bytes=total,archive=pin(raw)),complete_payload=True","complete_originals=dict(members=index['member_count'],bytes=total,archive=pin(raw),original_gzip=gzip_identity,raw_tar=raw_tar),complete_payload=True,\n  transport='xz-of-identical-original-raw-tar',original_gzip_preserved=True,original_gzip_bytes_in_Git=False")
 replace("PASS_COMPLETE_PUBLIC_ENTRY_AND_435_ACTUALS","PASS_COMPLETE_PUBLIC_ENTRY_AND_535_ACTUALS")
 replace("source_phases=6,phases=17,passed_cases=435","source_phases=7,phases=22,passed_cases=535")
 replace("original_bytes=total,archive=pin(raw),manifest=pin(manifest_raw)","original_bytes=total,archive=pin(raw),original_gzip=gzip_identity,raw_tar=raw_tar,manifest=pin(manifest_raw)")
 after=text.encode();inverse=text
 for e in reversed(edits):
  assert inverse.count(e['after'])==e['count'],e
  inverse=inverse.replace(e['after'],e['before'])
 assert inverse.encode()==parent
 compile(after,str(P/'package.py'),'exec')
 write(P/'package.py',after);write(P/'parent-package.py',parent)
 write(P/'package-derivation.json',dict(before=pin(parent),after=pin(after),edits=edits,complete_inverse=True,native_replayed_by_publication=False))
 print(json.dumps(dict(status='PASS_COMPLETE_PUBLISHER_DERIVATION',edits=len(edits),source=pin(after)),sort_keys=True))
if __name__=='__main__':main()

