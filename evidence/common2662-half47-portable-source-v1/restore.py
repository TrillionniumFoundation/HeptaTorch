#!/usr/bin/env python3
"""Restore all files from immutable complete evidence, without reading old paths."""
import argparse,base64,gzip,hashlib,json,stat
from pathlib import Path
MANIFEST_SHA='307b83d8ba193e35204c686bf6462359f2ca306a46c97bdc6cb0d4183af1c333'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(__debug__,'assertions enabled');package=a.package.absolute();output=a.output.absolute();output.mkdir(parents=True,exist_ok=False)
 manifest_raw=(package/'manifest.json').read_bytes();need(pin(manifest_raw)['sha256']==MANIFEST_SHA,'entire fixed manifest')
 manifest=json.loads(manifest_raw);packed=(package/'payload.json.gz').read_bytes();need(pin(packed)==manifest['payload'],'complete compressed evidence')
 raw=gzip.decompress(packed);need(pin(raw)==manifest['decoded_payload'],'complete decoded evidence')
 rows=json.loads(raw);need(len(rows)==manifest['files'] and [r['path'] for r in rows]==[r['path'] for r in manifest['members']],'entire original member census and order')
 checked=[]
 for row,wanted in zip(rows,manifest['members']):
  name=Path(row['path']);need(name.as_posix()==row['path'] and not name.is_absolute() and '..' not in name.parts and '\\' not in row['path'],'safe physical output member')
  value=base64.b64decode(row['base64'],validate=True);need({k:row[k] for k in wanted}==wanted and pin(value)=={k:wanted[k] for k in ('bytes','sha256')},'every full original member byte')
  target=output/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(value)
  target.chmod(wanted['mode']);need(stat.S_IMODE(target.stat().st_mode)==wanted['mode'] and pin(target.read_bytes())==pin(value),'all restored bytes and exact captured original modes')
  checked.append(dict(path=row['path'],mode=wanted['mode'],**pin(value)))
 result=dict(status='PASS_ALL_PHYSICAL_ORIGINAL_BYTES_AND_MODES',files=len(checked),logical_bytes=sum(r['bytes'] for r in checked),members=checked,
  original_absolute_paths_read=False,qualification_replayed=False,native_executed=False,Torch_executed=False)
 with (output.parent/(output.name+'-restore-report.json')).open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ('status','files','logical_bytes')}),flush=True)
if __name__=='__main__':main()
