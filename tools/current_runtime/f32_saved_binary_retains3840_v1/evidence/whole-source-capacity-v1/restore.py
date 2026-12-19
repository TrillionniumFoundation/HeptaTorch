#!/usr/bin/env python3
import argparse,base64,hashlib,json,stat,zlib
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert not a.output.exists()
 index=json.loads((HERE/'archive-index.json').read_bytes());compressed=base64.b64decode((HERE/'complete-originals.json.gz.b64').read_bytes(),validate=False);assert pin(compressed)==index['gzip']
 z=zlib.decompressobj(31);raw=z.decompress(compressed)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==index['uncompressed']
 packet=json.loads(raw);rows=packet['files'];assert [{k:v for k,v in r.items()if k!='base64'}for r in rows]==index['files']
 names=[r['path']for r in rows];assert len(names)==len(set(names));a.output.mkdir(parents=True)
 for r in rows:
  n=PurePosixPath(r['path']);assert not n.is_absolute()and '..'not in n.parts and n.as_posix()==r['path']and r['mode']==0o644
  b=base64.b64decode(r['base64'],validate=True);assert pin(b)=={k:r[k]for k in('bytes','sha256')};f=a.output/n;f.parent.mkdir(parents=True,exist_ok=True)
  with f.open('xb')as s:s.write(b)
  f.chmod(r['mode']);assert f.read_bytes()==b and stat.S_IMODE(f.stat().st_mode)==r['mode']
 inner=json.loads((a.output/'preflight/report.json').read_bytes());outer=json.loads((a.output/'report.json').read_bytes())
 assert inner['status']=='PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY'and outer['status']=='PASS_SUPERVISED_SOURCE_PREFLIGHT_ONLY'
 print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_CAPACITY_ORIGINALS_RESTORED',members=len(rows),gzip=index['gzip'],uncompressed=index['uncompressed']),sort_keys=True))
if __name__=='__main__':main()
