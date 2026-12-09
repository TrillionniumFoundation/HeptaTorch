#!/usr/bin/env python3
"""Verify all complete selected records without claiming a full raw capture."""
import argparse,base64,hashlib,json,lzma,stat
from pathlib import Path
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(root,name):
 p=Path(name);assert not p.is_absolute() and '..' not in p.parts
 f=root/p;s=f.lstat();assert f.resolve()==f and stat.S_ISREG(s.st_mode) and s.st_nlink==1
 raw=f.read_bytes();t=f.stat();assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns);return raw
def main():
 p=argparse.ArgumentParser();p.add_argument('--package',type=lambda x:Path(x).absolute(),required=True);p.add_argument('--output',type=lambda x:Path(x).absolute());a=p.parse_args()
 m=json.loads(read(a.package,'entities.json'));seen=set();parts=set();total=0;records=[]
 if a.output:a.output.mkdir(parents=True,exist_ok=False)
 for row in m['entities']:
  name=row['name'];assert name not in seen and not Path(name).is_absolute() and '..' not in Path(name).parts;seen.add(name);chunks=[]
  for part in row['parts']:
   assert part['path'] not in parts;parts.add(part['path']);raw=read(a.package,part['path']);assert len(raw)==part['bytes'] and sha(raw)==part['sha256'] and raw.endswith(b'\n');chunks.append(raw[:-1])
  packed=base64.b64decode(b''.join(chunks),validate=True);d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=d.decompress(packed,max_length=row['bytes']+1)
  assert d.eof and not d.unused_data and len(raw)==row['bytes'] and sha(raw)==row['sha256'];total+=len(raw)
  if a.output:
   f=a.output/name;f.parent.mkdir(parents=True,exist_ok=True)
   with f.open('xb') as stream:stream.write(raw)
  records.append(dict(name=name,bytes=len(raw),sha256=sha(raw)))
 assert {str(x.relative_to(a.package)) for x in (a.package/'parts').iterdir()}==parts
 assert len(seen)==m['files'] and total==m['bytes']
 print(json.dumps(dict(status='PASS_COMPLETE_SELECTED_ENTITY_BYTES',entities=len(seen),bytes=total,records=records,complete_native_raw_archive_included=False,complete_reference_archive_included=False),sort_keys=True))
if __name__=='__main__':main()
