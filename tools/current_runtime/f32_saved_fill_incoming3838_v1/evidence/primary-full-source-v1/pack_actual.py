#!/usr/bin/env python3
"""Preserve complete new source and all original local source execution reports."""
from pathlib import Path,PurePosixPath
import base64,gzip,hashlib,io,json,stat,tarfile,zlib
HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def main():
 out=HERE/'publication-v2';out.mkdir(exist_ok=False);files={}
 for n in ['run_source.py','request.json','request-v2.json','supervisor-prelaunch-failure-sdk.json','outer-report-v2.json','control-v2/runner.json','control-v2/runner.stdout','control-v2/runner.stderr']:
  files[n]=HERE/n
 actual=HERE/'actual-v2'
 files['source/aggregate.hepta']=actual/'joint3838/aggregate.hepta'
 for p in actual.rglob('*.json'):files['original/'+p.relative_to(actual).as_posix()]=p
 for p in (HERE.parent/'joint3838-incoming-v1/source-package').iterdir():files['component/'+p.name]=p
 data={};rows=[]
 for name,p in sorted(files.items()):
  s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink();b=p.read_bytes();assert all(getattr(p.lstat(),n)==getattr(s,n)for n in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
  data[name]=b;rows.append(dict(path=name,original_path=str(p),**pin(b),mode=stat.S_IMODE(s.st_mode)))
 assert pin(data['source/aggregate.hepta'])==dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
 manifest=encode(dict(schema='heptatorch.joint3838.complete-primary-source-archive.v1',files=rows,physical_parent_J_pending=True,native_executed=False,Torch_executed=False))
 data['archive-manifest.json']=manifest;buf=io.BytesIO()
 with tarfile.open(fileobj=buf,mode='w',format=tarfile.USTAR_FORMAT)as t:
  for name,b in sorted(data.items()):
   i=tarfile.TarInfo(name);i.size=len(b);i.mode=next((r['mode']for r in rows if r['path']==name),0o644);i.mtime=0;t.addfile(i,io.BytesIO(b))
 raw=buf.getvalue();compressed=gzip.compress(raw,compresslevel=9,mtime=0);(out/'complete-source-originals.tar.gz').write_bytes(compressed)
 parts=[]
 for off in range(0,len(compressed),49152):
  b=compressed[off:off+49152];name=f'parts/part-{len(parts):03}.b64';p=out/name;p.parent.mkdir(exist_ok=True);text=base64.b64encode(b)+b'\n';p.write_bytes(text);parts.append(dict(path=name,offset=off,raw=pin(b),text=pin(text)))
 index=dict(schema='heptatorch.complete-archive-base64-parts.v1',archive=pin(compressed),tar=pin(raw),archive_manifest=pin(manifest),members=len(data),files=len(rows),parts=parts,source=pin(data['source/aggregate.hepta']),source_only=True,full_parent_J_pending=True)
 (out/'archive-index.json').write_bytes(encode(index))
 decoder=zlib.decompressobj(31);decoded=decoder.decompress(compressed)+decoder.flush();assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and decoded==raw
 with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as t:
  members=t.getmembers();assert len(members)==len(data)and len({x.name for x in members})==len(members)
  for m in members:
   path=PurePosixPath(m.name);assert m.isfile()and not path.is_absolute()and '..'not in path.parts and t.extractfile(m).read()==data[m.name]
 for name,p in files.items():assert p.read_bytes()==data[name]
 (out/'complete-primary-verification.json').write_bytes(encode(dict(status='PASS_ALL_ORIGINAL_ARCHIVE_BYTES_MODES_AND_FULL_GZIP_TAR',archive=index['archive'],tar=index['tar'],members=len(data),source=index['source'],all_original_inputs_reread=True,source_gate_exit_code=0,native_executed=False,Torch_executed=False,physical_parent_J_pending=True)))
 print(json.dumps({k:index[k]for k in ['archive','tar','members','files','source']},sort_keys=True))
if __name__=='__main__':main()
