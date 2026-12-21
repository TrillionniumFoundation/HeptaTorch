"""Restore the final run and preserved ten-module history without native execution."""
import argparse,base64,gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
ARCHIVE={'bytes':528587,'sha256':'73070b241d35d8ccf145095770b582e49fbc040811eb30f72099baf40d5ff4a6'}
HISTORY={'bytes':269236,'sha256':'27f766bb9d21e53eeda92484ff5742e7b4dd79d3ac3f2ebb7d904f662221d43e'}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def restore(archive,index,destination):
 assert pin(archive)==index['archive'];tar=gzip.decompress(archive);assert pin(tar)==index['tar'];restored=[]
 with tarfile.open(fileobj=io.BytesIO(tar),mode='r:') as tf:
  it=iter(tf);first=next(it);assert first.isreg() and first.name=='manifest.json';mr=tf.extractfile(first).read();assert pin(mr)==index['manifest'];manifest=json.loads(mr)
  rows={x['path']:x for x in manifest['files']};assert len(rows)==len(manifest['files'])==index['logical_files'];seen=set()
  for member in it:
   assert member.isreg() and member.name.startswith('originals/');name=member.name[10:];rel=PurePosixPath(name)
   assert not rel.is_absolute() and rel.as_posix()==name and all(x not in ('','.','..') for x in rel.parts) and name in rows and name not in seen
   row=rows[name];b=tf.extractfile(member).read();assert pin(b)=={k:row[k] for k in ('bytes','sha256')} and member.mode==row['mode'] and row['mode']&~0o777==0
   path=destination/name;path.parent.mkdir(parents=True,exist_ok=True)
   with path.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
   path.chmod(row['mode']);assert path.read_bytes()==b;restored.append({'path':name,**pin(b),'mode':row['mode'],'new_physical':ph(path)});seen.add(name)
  assert seen==set(rows)
 assert sum(x['bytes'] for x in restored)==index['logical_bytes'];return mr,restored
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);inputs={}
 def read(p):
  before=ph(p);b=p.read_bytes();assert ph(p)==before;inputs[str(p)]={'physical':before,**pin(b)};return b
 index=json.loads(read(HERE/'archive/index.json'));parts=[]
 for row in index['parts']:
  raw=read(HERE/'archive'/row['path']);assert pin(raw)=={k:row[k] for k in ('bytes','sha256')};b=base64.b64decode(raw,validate=False)
  assert base64.b64encode(b)+b'\n'==raw and pin(b)==row['decoded'] and row['decoded_offset']==sum(map(len,parts));parts.append(b)
 archive=b''.join(parts);assert pin(archive)==index['archive']==ARCHIVE;mr,restored=restore(archive,index,out/'originals');assert len(restored)==236 and sum(x['bytes'] for x in restored)==1622582
 oldroot=out/'originals/history/ten-module-v1';oldindex=json.loads(read(oldroot/'archive-index.json'));oldarchive=read(oldroot/'complete-originals.tar.gz');assert pin(oldarchive)==HISTORY
 offset=0
 for row in oldindex['parts']:
  b=oldarchive[offset:offset+row['decoded']['bytes']];assert row['decoded_offset']==offset and pin(b)==row['decoded'];raw=base64.b64encode(b)+b'\n';assert pin(raw)=={k:row[k] for k in ('bytes','sha256')};offset+=len(b)
 assert offset==len(oldarchive);hmr,history=restore(oldarchive,oldindex,out/'history-originals');assert len(history)==205 and sum(x['bytes'] for x in history)==1540728
 for p,r in inputs.items():assert ph(Path(p))==r['physical'] and pin(Path(p).read_bytes())=={k:r[k] for k in ('bytes','sha256')}
 report={'status':'PASS_FINAL_AND_PRESERVED_HISTORY_ORIGINALS_RESTORED','outer_files':len(restored),'outer_bytes':sum(x['bytes'] for x in restored),'history_files':len(history),'history_bytes':sum(x['bytes'] for x in history),'archive':ARCHIVE,'all_inputs_physically_unchanged':True,'inputs':inputs,'restored':restored,'restored_history':history,'historical_identity_transferred':False,'native_executed':False,'Torch_executed':False}
 (out/'manifest.json').write_bytes(mr);(out/'history-manifest.json').write_bytes(hmr);(out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('inputs','restored','restored_history')},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
