#!/usr/bin/env python3
"""Decode a fully pinned single-member gzip/tar and check every declared raw member."""
import argparse,hashlib,io,json,stat,tarfile,zlib
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--archive',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--manifest-bytes',type=int,required=True);p.add_argument('--manifest-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 mr=a.manifest.read_bytes();need(pin(mr)==dict(bytes=a.manifest_bytes,sha256=a.manifest_sha256),'entire actual original manifest')
 m=json.loads(mr);b=a.archive.read_bytes();need(pin(b)==m['archive'],'entire actual compressed archive')
 d=zlib.decompressobj(16+zlib.MAX_WBITS);raw=d.decompress(b,32*1024*1024+1)
 need(len(raw)<=32*1024*1024 and d.eof and not d.unconsumed_tail and not d.unused_data,'bounded single gzip member CRC and complete EOF')
 a.output.mkdir(parents=True,exist_ok=False);seen={};total=0
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as t:
  for item in t:
   name=item.name;path=PurePosixPath(name)
   need(item.isfile() and not item.issym() and not item.islnk() and not item.pax_headers and not path.is_absolute() and '..' not in path.parts and str(path)==name and name not in seen and name in m['members'],'one exact declared ordinary member')
   body=t.extractfile(item).read();row=m['members'][name]
   need(pin(body)=={k:row[k] for k in ('bytes','sha256')} and item.mode==row['original_mode'] and item.mode==stat.S_IMODE(row['original_identity']['st_mode']),'complete raw member bytes and actual mode')
   need(row['original_identity']['st_nlink']==1 and row['original_identity']['st_size']==len(body),'original physical ordinary member')
   out=a.output/name;out.parent.mkdir(parents=True,exist_ok=True)
   with out.open('xb') as stream:stream.write(body)
   out.chmod(item.mode);need(out.read_bytes()==body and stat.S_IMODE(out.stat().st_mode)==item.mode,'complete restored copy bytes and mode')
   seen[name]=dict(**pin(body),mode=item.mode,actual_source_path=row.get('actual_source_path'));total+=len(body)
 need(set(seen)==set(m['members']) and len(seen)==m['archived_file_count'],'entire original archive member population')
 need(total==m.get('original_member_bytes',m.get('archived_original_bytes')),'entire declared original raw byte count')
 report=dict(status='PASS_COMPLETE_ORIGINAL_ARCHIVE_PRIMARY_READBACK',archive=pin(b),manifest=pin(mr),decompressed_tar=pin(raw),files=len(seen),original_bytes=total,members=seen,single_member_gzip_CRC_and_EOF_verified=True,all_complete_raw_bytes_and_modes_verified=True,original_physical_identity_claimed_for_local_copies=False,native_executed=False,Torch_executed=False)
 encoded=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(a.output/'primary-readback.json').write_bytes(encoded)
 print(json.dumps(dict(status=report['status'],files=len(seen),original_bytes=total,report=pin(encoded))))
if __name__=='__main__':main()
