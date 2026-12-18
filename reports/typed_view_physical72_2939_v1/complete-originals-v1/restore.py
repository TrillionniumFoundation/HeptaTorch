#!/usr/bin/env python3
"""Restore complete original72 evidence; never execute archived source."""
import argparse,gzip,hashlib,io,json,lzma,stat,sys,zipfile
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 here=Path(__file__).resolve().parent;mr=(here/'archive-manifest.json').read_bytes();meta=json.loads(mr);assert not a.output.exists();inputs={};compressed=bytearray()
 for item in meta['parts']:
  rel=Path(item['path']);assert not rel.is_absolute()and '..'not in rel.parts
  src=here/rel;st=src.lstat();assert src.resolve(strict=True)==src and stat.S_ISREG(st.st_mode)and st.st_nlink==1
  b=src.read_bytes();assert item['offset']==len(compressed)and pin(b)=={k:item[k]for k in ('bytes','sha256')}and hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==item['git_blob'];inputs[src]=pin(b);compressed.extend(b)
 assert pin(compressed)==meta['compressed'];decoder=lzma.LZMADecompressor();raw=decoder.decompress(compressed);assert decoder.eof and not decoder.unused_data
 assert pin(raw)==dict(bytes=3281172,sha256='3600de4efafa3a9e78f776d26226ae40bf13c72c3ebe74c53da8f6c2fc4b9951')
 a.output.mkdir(parents=True);(a.output/'complete.zip').write_bytes(raw)
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  mraw=z.read('manifest.json');assert pin(mraw)==dict(bytes=846867,sha256='3fd3d6dade96f103df6ff8cd1650db6e8e624037e737fc6112eacd1396969aa4');files=json.loads(mraw)['files']
  assert len(files)==1800 and sum(x['bytes']for x in files.values())==20863448 and set(z.namelist())=={'manifest.json',*('files/'+s for s in files)}and len(z.namelist())==1801
  for name,expected in files.items():
   rel=Path(name);assert not rel.is_absolute()and '..'not in rel.parts;info=z.getinfo('files/'+name);b=z.read(info)
   assert pin(b)=={k:expected[k]for k in ('bytes','sha256')}and stat.S_ISREG(info.external_attr>>16)and stat.S_IMODE(info.external_attr>>16)==expected['mode']
   dst=a.output/'files'/rel;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b);dst.chmod(expected['mode'])
  (a.output/'manifest.json').write_bytes(mraw)
 actual=a.output/'files/native/full72/actual';b=(actual/'report.json').read_bytes();assert pin(b)==dict(bytes=4856262,sha256='2937d56ec3c40cc0d7bbb8a720938fbeb9b6bf784b2f970fa6f609d3c010fcb9');r=json.loads(b)
 assert r['cases']==r['planned_cases']==len(r['results'])==72 and r['frames']==1584 and r['owner_snapshots']==4032 and not r['failures']
 rows=json.loads((actual/'owner-snapshots.json').read_bytes());assert len(rows)==4032;unique={}
 for x in rows:
  v={k:x[k]for k in ('bytes','sha256')};assert x['sha256']not in unique or unique[x['sha256']]==v;unique[x['sha256']]=v
 assert len(unique)==1381 and {p.name for p in (actual/'owners').iterdir()}=={s+'.bin.gz'for s in unique};decoded=0
 for key,v in unique.items():
  b=gzip.decompress((actual/'owners'/(key+'.bin.gz')).read_bytes());assert pin(b)==v;decoded+=len(b)
 assert decoded==964653120 and (here/'archive-manifest.json').read_bytes()==mr
 for src,v in inputs.items():assert pin(src.read_bytes())==v
 result=dict(status='PASS_PORTABLE_COMPLETE_TYPED72_ORIGINAL_RESTORE',archive=pin(raw),files=1800,total_original_bytes=20863448,cases=72,frames=1584,owner_observations=4032,unique_owner_payloads=1381,decoded_owner_bytes=decoded,numerical_reexecution=False,full_pytorch_rewrite_complete=False)
 (a.output/'readback.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
