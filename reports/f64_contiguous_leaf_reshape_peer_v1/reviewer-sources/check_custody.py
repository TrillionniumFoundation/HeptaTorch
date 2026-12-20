"""Check every restored1205 and complete physical stability around new executions."""
import argparse,hashlib,json,os,stat
from pathlib import Path
W=Path(__file__).resolve().parent
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=physical(p);assert stat.S_ISREG(a[2]);b=p.read_bytes();assert a==physical(p);return b,a
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def snapshot():
 manifest=json.loads((W/'public/reports/f64_contiguous_leaf_reshape_v1/complete-native-originals-v1/manifest.json').read_bytes());rows=[]
 assert len(manifest['members'])==1205 and sum(x['bytes']for x in manifest['members'])==188273116
 for r in manifest['members']:
  p=W/'restored'/r['path'];b,s=read(p);assert pin(b)=={k:r[k]for k in('bytes','sha256')}and stat.S_IMODE(s[2])==r['mode'];rows.append(dict(path=str(p),physical=s,mode=r['mode'],**pin(b)))
 assert {str(p.relative_to(W/'restored'))for p in (W/'restored').rglob('*')if p.is_file()}=={r['path']for r in manifest['members']}|{'restoration.json'}
 return rows
def main():
 p=argparse.ArgumentParser();p.add_argument('phase',choices=['before','after']);a=p.parse_args();rows=snapshot()
 if a.phase=='after':assert rows==json.loads((W/'verification/restored-before.json').read_bytes())
 save(W/'verification'/('restored-'+a.phase+'.json'),enc(rows));report=dict(status='PASS_RESTORED1205_FULL_BYTES_MODES_AND_PHYSICAL_'+a.phase.upper(),members=1205,bytes=188273116,previous_physical_identity_transferred=False)
 save(W/'verification'/('restored-'+a.phase+'-report.json'),enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
