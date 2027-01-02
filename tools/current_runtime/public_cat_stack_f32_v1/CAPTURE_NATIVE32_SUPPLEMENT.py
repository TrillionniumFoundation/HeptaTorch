#!/usr/bin/env python3
"""Whole checkpoint of declared sources and already completed legitimate work."""
import argparse,base64,hashlib,json,stat,time,zipfile,zlib
from pathlib import Path
ROOTS=['PREPARE_NATIVE_GRADFN_V2.py', 'MAKE_NATIVE_V2_REQUEST.py', 'NATIVE_REQUEST.v2.json', 'NATIVE_REQUEST_V1_V2_RELATION.json', 'native-prepared-v2', 'native-bind-v2', 'native-bind-process-v2', 'native-request-process-v2', 'actual-native32-v2', 'READ_NATIVE32_GRAPH_SYNC.py', 'READ_NATIVE32_GRAPH_SYNC.v2.py', 'READ_NATIVE32_GRAPH_SYNC.v3.py', 'READBACK_HEADER_V1_V2_RELATION.json', 'READBACK_QUERY_V2_V3_RELATION.json', 'READ_RRELU18_GRAPH_SYNC.py', 'READ_RRELU18_GRAPH_SYNC.v2.py', 'READ_RRELU18_GRAPH_SYNC.v3.py', 'RRELU_READER_TERMINAL_V1_V2_RELATION.json', 'RRELU_READER_PATH_V2_V3_RELATION.json', 'native32-readback-v1', 'native32-readback-v2', 'native32-readback-v3', 'native32-readback-process-v1', 'native32-readback-process-v2', 'native32-readback-process-v3', 'rrelu18-readback-v1', 'rrelu18-readback-v2', 'rrelu18-readback-v3', 'rrelu18-readback-process-v1', 'rrelu18-readback-process-v2', 'rrelu18-readback-process-v3']
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(s):return [str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
def read(p):
 before=p.lstat();need(stat.S_ISREG(before.st_mode),'regular original');b=p.read_bytes();need(physical(before)==physical(p.lstat()),'stable original');return b,physical(before)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only result')
 need(p.read_bytes()==b,'whole output readback')
def inventory(root):
 rows={}
 for rel in ROOTS:
  p=root/rel;need(p.exists()and not p.is_symlink(),'declared input exists')
  for q in ([p]if p.is_file()else sorted(p.rglob('*'))):
   need(not q.is_symlink(),'no symlink')
   if q.is_file():
    key=q.relative_to(root).as_posix();need(key not in rows,'unique input');rows[key]=q
 return rows
def main():
 a=argparse.ArgumentParser();a.add_argument('--root',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args();q.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();paths=inventory(q.root);manifest={};archive=q.output/'complete.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
  for rel,p in sorted(paths.items()):
   b,v=read(p);manifest[rel]={**pin(b),'physical_decimal_strings':v,'crc32':zlib.crc32(b)&0xffffffff};info=zipfile.ZipInfo('originals/'+rel,(2026,12,16,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,b)
  mb=enc(dict(schema='heptatorch.cat-stack.native82964-and-readonly-sync.complete-originals.v2',roots=ROOTS,files=manifest,count=len(manifest),source_only_or_historical=True));z.writestr('MANIFEST.json',mb)
 need(set(paths)==set(inventory(q.root)),'final full membership')
 with zipfile.ZipFile(archive)as z:
  infos=z.infolist();need(len(infos)==len(manifest)+1 and len({x.filename for x in infos})==len(infos),'ZIP unique full membership');need(z.read('MANIFEST.json')==mb,'whole manifest')
  for rel,row in manifest.items():
   b,v=read(paths[rel]);decoded=z.read('originals/'+rel);need(b==decoded and pin(decoded)=={k:row[k]for k in('bytes','sha256','git_blob_sha')}and v==row['physical_decimal_strings'],'all original full bytes/CRC/content/physical unchanged')
 raw=archive.read_bytes();parts=[]
 for i,off in enumerate(range(0,len(raw),196608)):
  b=raw[off:off+196608];name='parts/part-%03d.json'%i;body=enc(dict(schema='heptatorch.exact-base64-transport.v1',offset=off,content=pin(b),base64=base64.b64encode(b).decode()));put(q.output/name,body);parts.append(dict(path=name,**pin(body),decoded=pin(b)))
 index=dict(schema='heptatorch.cat-stack.native82964-and-readonly-sync.index.v2',archive=pin(raw),parts=parts,manifest=pin(mb),members=len(manifest)+1,original_files=len(manifest),original_bytes=sum(x['bytes']for x in manifest.values()),all_full_members_read=True,all_originals_after_equal=True,elapsed_seconds=time.monotonic()-started,new_native_executed=False,native82964_worker_status='FAIL',native82964_actual_original_frames=5722,native82964_numeric_stages=94,native82964_probe_refusals=0,native82964_named_nodes=30,independent32_readback='PASS',independent_RReLU18_readback='PASS')
 put(q.output/'MANIFEST.json',mb);put(q.output/'INDEX.json',enc(index));print(json.dumps({k:index[k]for k in('archive','original_files','original_bytes','members','elapsed_seconds')},sort_keys=True))
if __name__=='__main__':main()
