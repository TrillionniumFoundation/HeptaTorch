"""Restore every ordinary file from the exact public CAS archive, with new identities."""
import argparse,base64,hashlib,json,os,re,shutil,stat,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode)
def encode(j):return (json.dumps(j,indent=2,sort_keys=True)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False);package=a.package.resolve(strict=True);inputs={}
 def read(path):
  before=physical(path);b=path.read_bytes();assert physical(path)==before;inputs[str(path)]={**pin(b),'physical':before};return b
 spec=json.loads(read(package/'archive.json'));assert spec['schema']=='heptatorch.complex-reshape.archive.v1'
 archive=a.output/'complete-originals.tar.xz';h=hashlib.sha256();size=0
 with archive.open('xb') as out:
  for i,row in enumerate(spec['parts']):
   assert row['path']==f'parts/{i:04d}.xz.b64';b=read(package/row['path']);assert pin(b)=={k:row[k] for k in ('bytes','sha256')}
   raw=base64.b64decode(b,validate=False);assert len(raw)==row['decoded_bytes'] and base64.b64encode(raw)+b'\n'==b
   out.write(raw);h.update(raw);size+=len(raw)
  out.flush();os.fsync(out.fileno())
 assert {'bytes':size,'sha256':h.hexdigest()}==spec['archive']
 atoms=a.output/'atoms';atoms.mkdir();restored=a.output/'originals';restored.mkdir()
 with tarfile.open(archive,'r|xz') as tar:
  first=tar.next();assert first.isfile() and first.name=='manifest.json';raw=tar.extractfile(first).read();assert pin(raw)==spec['manifest']
  manifest=json.loads(raw);assert manifest['schema']=='heptatorch.complex-reshape.complete-cas.v1';save(a.output/'capsule-manifest.json',raw)
  rows=manifest['files'];assert len(rows)==manifest['count']==spec['file_count'];assert len({r['name'] for r in rows})==len(rows)
  by_hash={}
  for row in rows:
   name=PurePosixPath(row['name']);assert not name.is_absolute() and '..' not in name.parts
   assert name.parts[0] in ('current','native','basis-materialized','basis-cold','shape-history')
   assert re.fullmatch('[0-9a-f]{64}',row['sha256']) and row['mode'] in (0o400,0o444,0o500,0o600,0o644,0o700,0o744,0o755)
   by_hash.setdefault(row['sha256'],[]).append(row)
  assert len(by_hash)==manifest['unique_atoms']==spec['unique_atoms']
  for digest in sorted(by_hash):
   member=tar.next();assert member and member.isfile() and member.name=='atoms/'+digest
   blob=tar.extractfile(member).read();assert pin(blob)=={k:by_hash[digest][0][k] for k in ('bytes','sha256')}
   save(atoms/digest,blob,0o444)
   for row in by_hash[digest]:
    assert pin(blob)=={k:row[k] for k in ('bytes','sha256')};save(restored/row['name'],blob,row['mode'])
  assert tar.next() is None
 physical_rows=[]
 for row in rows:
  path=restored/row['name'];assert pin(path.read_bytes())=={k:row[k] for k in ('bytes','sha256')};assert stat.S_IMODE(path.stat().st_mode)==row['mode']
  physical_rows.append({'name':row['name'],'original_physical':row['physical'],'restored_physical':physical(path)})
 for path,row in inputs.items():assert physical(Path(path))==row['physical'] and pin(Path(path).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
 report={'status':'PASS_COMPLETE_PUBLIC_CAS_RESTORATION','files':len(rows),'logical_bytes':sum(r['bytes'] for r in rows),'unique_atoms':len(by_hash),'archive':spec['archive'],'inputs':inputs,'restored_files':physical_rows,'all_public_inputs_unchanged':True,'original_identity_is_not_transferred':True,'native_executed':False,'compiler_executed':False,'Torch_executed':False}
 save(a.output/'restore-report.json',encode(report));print(json.dumps({k:report[k] for k in ('status','files','logical_bytes','unique_atoms')}))
if __name__=='__main__':main()
