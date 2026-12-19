#!/usr/bin/env python3
"""Recover the exact source-only archive and verify every original member."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,os,tarfile,zlib
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();os.umask(0o022)
 index=json.loads((a.package/'archive-index.json').read_bytes());chunks=[];offset=0
 for row in index['parts']:
  name=PurePosixPath(row['path']);need(not name.is_absolute()and '..'not in name.parts,'safe chunk name');text=(a.package/row['path']).read_bytes();need(pin(text)==row['text']and text.endswith(b'\n'),'whole encoded chunk')
  raw=base64.b64decode(text[:-1],validate=True);need(pin(raw)==row['raw']and row['offset']==offset,'whole sequential chunk');chunks.append(raw);offset+=len(raw)
 compressed=b''.join(chunks);need(pin(compressed)==index['archive'],'complete gzip identity');d=zlib.decompressobj(31);raw=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==index['tar'],'complete gzip CRC/EOF and tar identity')
 a.output.mkdir(parents=True,exist_ok=False)
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
  members=t.getmembers();names=[m.name for m in members];need(len(names)==len(set(names))==index['members'],'all unique complete members')
  for m in members:
   n=PurePosixPath(m.name);need(m.isfile()and not n.is_absolute()and '..'not in n.parts and m.mode in(0o644,0o500),'ordinary bounded archive member')
  mb=t.extractfile('archive-manifest.json').read();need(pin(mb)==index['archive_manifest'],'complete original manifest');manifest=json.loads(mb);rows={r['path']:r for r in manifest['files']};need(len(rows)==len(manifest['files'])==index['files']and set(names)==set(rows)|{'archive-manifest.json'},'exact whole manifest membership')
  for m in members:
   b=t.extractfile(m).read()
   if m.name in rows:need(pin(b)=={k:rows[m.name][k]for k in('bytes','sha256')}and m.mode==rows[m.name]['mode'],'complete original member bytes and mode')
   dest=a.output/m.name;dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open('xb')as f:f.write(b)
   dest.chmod(m.mode);need(dest.read_bytes()==b,'whole restored member readback')
 report=dict(status='PASS_COMPLETE_SOURCE_ARCHIVE_RESTORATION',archive=index['archive'],tar=index['tar'],members=len(members),source=index['source'],physical_parent_J_pending=True,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
 (a.output/'restoration-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
