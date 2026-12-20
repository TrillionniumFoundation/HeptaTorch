"""Retire only independently checked C recovery copies; persistent originals stay."""
from pathlib import Path
import hashlib,json,os,shutil,stat
J=Path(__file__).resolve().parent
R=Path('/run/heptatorch-f64-strided-independent-v1')
O=J/'c84-recovered-inputs-retirement-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def whole(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink();b=p.read_bytes();assert ident(s)==ident(p.lstat());return b,s
def save(p,b):
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 O.mkdir(exist_ok=False);report_raw,_=whole(R/'reports/report.json');assert pin(report_raw)==dict(bytes=6033,sha256='7749bca74ec2e3af58a5958151508be31a398e2336fc58e52339f307ba332c5c');report=json.loads(report_raw)
 assert pin(whole(J/'c84-reshape36-reserved-v1.hcj')[0])==report['journal'];archive=J/'c84-reshape36-independent-products-v1.tar.gz';assert pin(whole(archive)[0])==dict(bytes=2877182,sha256='c6fc15b2c751e7de1d68b8b2d53da47f39e2bea7afa24810f784f85550c0064d')
 ledger_raw,_=whole(R/'reports/restored-ledger.json');assert pin(ledger_raw)==report['files']['restored-ledger.json'];ledger=json.loads(ledger_raw)['restored'];roots=[R/'restored'/n for n in('files','input-blobs','inputs')];rows=[]
 for root in roots:
  assert not root.is_symlink();paths=sorted(p for p in root.rglob('*')if p.is_file());assert not any(p.is_symlink()for p in root.rglob('*'))
  expected={p for p in ledger if Path(p).is_relative_to(root)};assert{str(p)for p in paths}==expected
  for p in paths:
   b,s=whole(p);want=ledger[str(p)];assert pin(b)=={k:want[k]for k in('bytes','sha256')}and ident(s)==want['physical']and stat.S_IMODE(s.st_mode)==want['mode'];rows.append(dict(path=str(p),**want))
 before=dict(status='PASS_ALL_RECOVERABLE_DUPLICATES_MATCH_PERSISTENT_JOURNAL',journal=report['journal'],proof_archive=pin(whole(archive)[0]),independent_report=pin(report_raw),ledger=pin(ledger_raw),files=rows,roots=[str(p)for p in roots],unique_originals_removed=False,qualification_transferred=False);save(O/'before.json',enc(before))
 for row in rows:
  b,s=whole(Path(row['path']));assert pin(b)=={k:row[k]for k in('bytes','sha256')}and ident(s)==row['physical']
 for root in roots:shutil.rmtree(root)
 assert not any(p.exists()for p in roots)
 result=dict(status='RETIRED_ONLY_FULLY_RECOVERABLE_C_INPUT_COPIES',files=len(rows),logical_bytes=sum(r['bytes']for r in rows),before=pin(enc(before)),roots=before['roots'],persistent_journal=report['journal'],proof_archive=before['proof_archive'],unique_originals_removed=False,qualification_transferred=False);save(O/'report.json',enc(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
