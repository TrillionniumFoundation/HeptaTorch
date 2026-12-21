"""Verify every original public-entry file against complete archived backing bytes."""
import argparse,base64,hashlib,io,json,lzma,os,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--restored',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 packet=Path(__file__).resolve().parent.parent;idx=json.loads((packet/'public-entry/index.json').read_bytes());chunks=[]
 assert idx['main_manifest']==json.loads((packet/'archive/index.json').read_bytes())['manifest']
 for row in idx['parts']:
  raw=(packet/row['path']).read_bytes();assert pin(raw)=={k:row[k] for k in ('bytes','sha256')};assert raw.endswith(b'\n');chunk=base64.b64decode(raw[:-1],validate=True);assert len(chunk)==row['decoded_bytes'];chunks.append(chunk)
 compressed=b''.join(chunks);assert pin(compressed)==idx['archive'];atoms={}
 with lzma.LZMAFile(io.BytesIO(compressed),'r') as z:
  with tarfile.open(fileobj=z,mode='r|') as tar:
   it=iter(tar);first=next(it);assert first.name=='manifest.json' and first.isfile();mr=tar.extractfile(first).read();assert pin(mr)==idx['manifest'];m=json.loads(mr)
   for item in it:
    assert item.isfile() and item.name.startswith('new/') and item.name not in atoms
    atoms[item.name]=(tar.extractfile(item).read(),item.mode)
 assert m['main_manifest']==idx['main_manifest']
 assert len(atoms)==idx['new_atoms']==m['new_atoms'];used=set();count=0;total=0
 for row in m['files']:
  rel=PurePosixPath(row['member']);assert not rel.is_absolute() and '..' not in rel.parts
  b=row['backing'];p=PurePosixPath(b['member']);assert not p.is_absolute() and '..' not in p.parts
  if b['kind']=='main-archive':
   source=a.restored.joinpath(*p.parts);raw=source.read_bytes();mode=source.stat().st_mode&0o777
  else:
   assert b['kind']=='new';raw,mode=atoms[b['member']];used.add(b['member'])
  assert pin(raw)=={k:row[k] for k in ('bytes','sha256')} and mode==row['mode'];count+=1;total+=len(raw)
 assert used==set(atoms) and count==idx['files_count']==m['files_count'] and total==idx['file_bytes']==m['file_bytes']
 result={'status':'PASS_ALL_PUBLIC_ENTRY_BACKING_BYTES','files':count,'bytes':total,'new_atoms':len(atoms),'original_physical_identity_inherited':False,'native_executed':False,'compiler_executed':False,'Torch_executed':False}
 with a.output.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
