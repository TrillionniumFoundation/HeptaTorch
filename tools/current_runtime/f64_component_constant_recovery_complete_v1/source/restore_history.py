"""Restore surviving checkpoint members with explicitly new physical identities."""
import argparse,hashlib,json,os,stat,tarfile,time
from pathlib import Path,PurePosixPath
C=Path('/workspace/HeptaTorch-compatibility776-component-constant-checkpoint-v1')
ATTRS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
 return {k:getattr(s,k)for k in ATTRS}
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x')as f:json.dump(v,f,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
def main():
 a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);a.add_argument('--receipt',type=Path,required=True);v=a.parse_args();v.output.mkdir(parents=True,exist_ok=False)
 sets=[('first','complete-first-candidate-v1','complete-originals.tar.gz',1211,113346300,'cabb63306a0ced949293acbc08014ba502ce5f527431b3337d796498c15b1d6d'),('second','complete-second-candidate-increment-v1','incremental-originals.tar.gz',748,123020881,'a3008cbf8ae62e3d6da32c89fe17cbac006cfeb00202e9af721f7c1f85f7a1ed')]
 results=[]
 for label,directory,filename,count,total,sha in sets:
  root=C/directory;archive=root/filename;idx=root/'index.json';inputs={str(p):{'physical':physical(p),**pin(p.read_bytes())}for p in [archive,idx]}
  assert inputs[str(archive)]['sha256']==sha
  original_raw=idx.read_bytes();original=json.loads(original_raw);rows=original['files'];assert len(rows)==count
  names={r['path']:r for r in rows};assert len(names)==count and sum(r['physical']['size']for r in rows)==total
  O=v.output/label;O.mkdir();(O/'recorded-original-index.json').write_bytes(original_raw);fresh=[];seen=set()
  with tarfile.open(archive,'r|gz')as tf:
   for m in tf:
    if m.isdir():continue
    assert m.isfile() and m.name in names and m.name not in seen,m.name;seen.add(m.name)
    pp=PurePosixPath(m.name);assert not pp.is_absolute() and '..'not in pp.parts and str(pp)==m.name
    row=names[m.name];assert m.size==row['physical']['size'] and m.mode==row['physical']['mode']
    p=O/'members'/pp;p.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();n=0
    with tf.extractfile(m)as src,p.open('xb')as out:
     while True:
      b=src.read(1048576)
      if not b:break
      assert out.write(b)==len(b);h.update(b);n+=len(b)
     out.flush();os.fsync(out.fileno())
    p.chmod(m.mode);assert n==m.size and h.hexdigest()==row['sha256'];ph=physical(p);assert pin(p.read_bytes())=={'bytes':n,'sha256':row['sha256']} and physical(p)==ph
    fresh.append({'path':m.name,'restored_path':str(p),'bytes':n,'sha256':row['sha256'],'mode':m.mode,'recorded_old_physical':row['physical'],'new_physical':ph})
  assert seen==set(names)
  for path,row in inputs.items():assert physical(Path(path))==row['physical'] and pin(Path(path).read_bytes())=={k:row[k]for k in ('bytes','sha256')}
  save(O/'new-physical-ledger.json',fresh);results.append({'label':label,'files':count,'bytes':total,'original_inputs':inputs,'original_indices_preserved':True,'all_members_whole_bytes_mode_checked':True})
 report={'status':'PASS_SURVIVING_1959_MEMBERS_NEW_IDENTITY_RESTORE','members':1959,'bytes':236367181,'sets':results,'old_missing_final_records_recovered':False,'new_native_executed':False,'new_Torch_executed':False,'backup_transport_containers_not_reidentified_as_execution_originals':True}
 save(v.receipt,report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
