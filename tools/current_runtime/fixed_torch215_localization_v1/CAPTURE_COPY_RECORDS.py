#!/usr/bin/env python3
"""Exact metadata/copy-evidence custody; this is not a second site installation."""
import base64,hashlib,json,stat,time,zipfile,zlib
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/precision/fixed-torch215-localization-v1')
LOCAL=Path('/tmp/heptatorch-fixed-torch215-site-local-v1')
OLD=Path('/workspace/library-files/heptatorch-execution-cp175/precision/lowprecision-rankn-sgd-v5/actual-reference-audit-v3/result/INSTALLED_SITE_MANIFEST.json')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink();v=[str(getattr(s,k))for k in ['st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns']];b=p.read_bytes();t=p.lstat();assert v==[str(getattr(t,k))for k in ['st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns']];return b,v
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 out=LOCAL/'custody';out.mkdir(exist_ok=False);paths={str(p.relative_to(ROOT)):p for p in ROOT.rglob('*')if p.is_file()}
 assert set(paths)=={'LOCALIZE_FIXED_SITE.py','EXECUTOR_START.json','result/REPORT.json','process-v1/REQUEST.json','process-v1/TERMINAL.json','process-v1/stdout','process-v1/stderr'}
 paths['original-site/INSTALLED_SITE_MANIFEST.json']=OLD
 for n in ['LOCALIZED_SITE_MANIFEST.json','COMPLETE_COPY_CENSUS.json','COMPLETE_COPY_CENSUS.json.zlib','CAPTURE_COPY_RECORDS.py']:paths['new-local-site/'+n]=LOCAL/n
 manifest={};archive=out/'complete-copy-records.zip';start=time.monotonic()
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name,p in sorted(paths.items()):
   b,v=read(p);manifest[name]=dict(content=pin(b),physical_decimal_strings=v,crc32=zlib.crc32(b)&0xffffffff,original_path=str(p));z.writestr('originals/'+name,b)
  mb=enc(dict(schema='heptatorch.fixed-torch215.local-copy.records-manifest.v1',files=manifest,count=len(manifest),contains_original_and_new_complete_site_manifests=True,contains_full_source_and_new_copy_identity_census=True,site_payload_bytes_NOT_duplicated=True));z.writestr('MANIFEST.json',mb)
 with zipfile.ZipFile(archive)as z:
  infos=z.infolist();assert len(infos)==len(manifest)+1==len({i.filename for i in infos});assert z.read('MANIFEST.json')==mb
  for name,p in paths.items():b,v=read(p);assert z.read('originals/'+name)==b and pin(b)==manifest[name]['content']and v==manifest[name]['physical_decimal_strings']
 raw=archive.read_bytes();parts=[]
 for i,offset in enumerate(range(0,len(raw),196608)):
  chunk=raw[offset:offset+196608];name='parts/part-%03d.json'%i;body=enc(dict(schema='heptatorch.exact-base64-transport.v1',offset=offset,content=pin(chunk),base64=base64.b64encode(chunk).decode()));put(out/name,body);parts.append(dict(path=name,**pin(body),decoded=pin(chunk)))
 index=dict(schema='heptatorch.fixed-torch215.local-copy.records-index.v1',archive=pin(raw),manifest=pin(mb),parts=parts,original_files=len(manifest),members=len(manifest)+1,original_bytes=sum(v['content']['bytes']for v in manifest.values()),whole_all_members_and_originals_readback=True,all_original_physical_identities_after_equal=True,site_data_source_unchanged=True,site_data_NOT_embedded=True,elapsed_seconds=time.monotonic()-start)
 put(out/'MANIFEST.json',mb);put(out/'INDEX.json',enc(index));print(json.dumps({k:index[k]for k in ['archive','original_files','members','original_bytes','elapsed_seconds']}))
if __name__=='__main__':main()
