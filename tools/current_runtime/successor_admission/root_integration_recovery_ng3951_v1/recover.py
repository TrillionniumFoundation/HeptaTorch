import argparse,base64,hashlib,io,json,os,tarfile,zlib
from pathlib import Path,PurePosixPath
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(s):
 p=PurePosixPath(s);assert p.as_posix()==s and not p.is_absolute()and '..'not in p.parts;return p
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
assert __debug__;out=a.output;out.mkdir(parents=True,exist_ok=False)
config=json.loads((R/'container.json').read_bytes());assert config['schema']=='heptatorch.root-integration-archive.v1'
pieces=[]
for row in config['parts']:
 b=(R/safe(row['path'])).read_bytes();assert pin(b)==row['encoded']
 raw=base64.b64decode(b,validate=True);assert pin(raw)==row['decoded'];pieces.append(raw)
compressed=b''.join(pieces);assert pin(compressed)==config['archive']
d=zlib.decompressobj(31);raw=d.decompress(compressed)+d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==config['raw_tar']
seen=set();index=None;total=0
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
 for m in t:
  assert m.isfile();safe(m.name);b=t.extractfile(m).read()
  if index is None:
   assert m.name=='index.json'and pin(b)==config['index'];index=json.loads(b)
   rows={r['path']:r for r in index['members']};assert len(rows)==len(index['members'])==config['members']
   (out/'index.json').write_bytes(b);continue
  assert m.name in rows and m.name not in seen;row=rows[m.name];seen.add(m.name)
  assert pin(b)=={k:row[k]for k in('bytes','sha256')}and m.mode==row['mode']
  f=out/safe(m.name);f.parent.mkdir(parents=True,exist_ok=True)
  with f.open('xb')as stream:stream.write(b);stream.flush();os.fsync(stream.fileno())
  os.chmod(f,row['mode']);assert f.read_bytes()==b and f.stat().st_mode&511==row['mode'];total+=len(b)
assert seen==set(rows)and total==config['logical_bytes']==index['logical_bytes']
result=dict(status='PASS_COMPLETE_ROOT_REVIEW_ORIGINALS',members=len(seen),logical_bytes=total,archive=config['archive'],original_input_dependency=index['complete_original_input_dependency'],new_native_execution=False,source33_admitted=False)
(out/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))

