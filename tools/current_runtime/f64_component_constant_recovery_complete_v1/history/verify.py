"""Complete checkpoint restore; no compiler, native or Torch execution."""
import argparse,base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def safe(name):
 p=PurePosixPath(name);assert name and not p.is_absolute() and '..'not in p.parts
 return p
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--output',type=Path,required=True);v=a.parse_args()
 root=Path(__file__).resolve().parent;manifest=json.loads((root/'manifest.json').read_bytes())
 expected={r['path'] for r in manifest['files']}|{'manifest.json'}
 assert {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==expected
 before={str(root/name):physical(root/name) for name in expected}
 for row in manifest['files']:assert pin((root/safe(row['path'])).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
 archive=json.loads((root/'archive.json').read_bytes());chunks=[]
 for row in archive['parts']:
  raw=(root/safe(row['path'])).read_bytes();assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
  assert raw.endswith(b'\n');decoded=base64.b64decode(raw[:-1],validate=True);assert pin(decoded)==row['decoded'];chunks.append(decoded)
 compressed=b''.join(chunks);assert pin(compressed)==archive['archive']
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=d.decompress(compressed)
 assert d.eof and not d.unused_data and d.check==lzma.CHECK_CRC64 and pin(raw)==archive['tar']
 blobs={};index=None
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tf:
  names=set()
  for m in tf:
   assert m.isfile() and m.name not in names;names.add(m.name);b=tf.extractfile(m).read();assert len(b)==m.size
   if m.name=='index.json':assert pin(b)==archive['index'];index=json.loads(b)
   else:
    assert m.name.startswith('blobs/') and hashlib.sha256(b).hexdigest()==m.name[6:];blobs[m.name[6:]]=b
 assert index and len(index['files'])==index['count']==archive['original_files']
 assert sum(r['bytes'] for r in index['files'])==index['bytes']==archive['original_bytes']
 assert {r['sha256'] for r in index['files']}==set(blobs)
 v.output.mkdir(parents=True,exist_ok=False);fresh=[]
 for row in index['files']:
  p=v.output/'originals'/safe(row['logical']);p.parent.mkdir(parents=True,exist_ok=True)
  b=blobs[row['sha256']];assert pin(b)=={k:row[k] for k in ('bytes','sha256')}
  with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
  p.chmod(row['mode']);assert p.read_bytes()==b and stat.S_IMODE(p.lstat().st_mode)==row['mode']
  fresh.append({'logical':row['logical'],**pin(b),'new_physical':physical(p),'recorded_original_physical':row['physical']})
 for name in index['empty_directories']:(v.output/'originals'/safe(name)).mkdir(parents=True,exist_ok=True)
 assert before=={name:physical(Path(name)) for name in before}
 report={'status':'PASS_COMPLETE_CHECKPOINT_RESTORE','files':len(fresh),'bytes':index['bytes'],'new_native_execution':False,'new_Torch_execution':False,'historical_custody_gap_not_recovered':True,'inputs_unchanged':True}
 for name,val in [('restore-identities.json',fresh),('report.json',report)]:
  (v.output/name).write_text(json.dumps(val,indent=2,sort_keys=True)+'\n')
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
