#!/usr/bin/env python3
"""Restore the exact fourteen-module public client before the owning rank-N clone wrap binding."""
import argparse,hashlib,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
BEFORE=b'            return self._session._wrap(self._session.native.command(18, self._session._handle(self)))\n'
AFTER=b'            return self._session._wrap(self._session.native.command(18, self._session._handle(self)), rankn=self._rankn)\n'
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--basis",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 assert a.basis.is_absolute()and a.output.is_absolute()and not a.output.exists()and a.basis not in a.output.parents and a.output not in a.basis.parents
 watch={}
 def read(path):
  assert not any(x.is_symlink()for x in(path,*path.parents));s=path.stat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  before=tuple(getattr(s,k)for k in FIELDS);b=path.read_bytes();assert before==tuple(getattr(path.stat(),k)for k in FIELDS)
  if str(path)in watch:assert watch[str(path)]==(b,before)
  watch[str(path)]=(b,before);return b
 before_raw=read(HERE/"before-index.json");after_raw=read(HERE/"after-index.json")
 assert pin(before_raw)=={"bytes":1786,"sha256":"97405fd028e4181a38315144e08fde7e649e43198bdb8f3e4a8569d1daf4287c"}
 assert pin(after_raw)=={"bytes":1786,"sha256":"be5c392bb404573d82a14b0b038a44b68600365d9529ab4d516626e4f2b20f27"}
 before=json.loads(before_raw);after=json.loads(after_raw);assert set(before)==set(after)=={x.name for x in a.basis.iterdir()}and len(after)==14
 raws={name:read(a.basis/name)for name in after};assert all(pin(raws[n])==after[n]for n in after)
 old=raws["_tensor.py"];assert old.count(AFTER)==1;raws["_tensor.py"]=old.replace(AFTER,BEFORE)
 assert raws["_tensor.py"].replace(BEFORE,AFTER)==old and all(pin(raws[n])==before[n]for n in before)
 a.output.mkdir(mode=0o700);out=a.output/"heptatorch";out.mkdir()
 for name,b in raws.items():
  q=out/name
  with q.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  q.chmod(stat.S_IMODE((a.basis/name).stat().st_mode));assert q.read_bytes()==b
 for path in list(watch):read(Path(path))
 report={"status":"PASS_EXACT_CLIENT_REVERSE","module_count":14,"before_index":pin(before_raw),"after_index":pin(after_raw),"restored":{n:pin(b)for n,b in raws.items()},"all_input_bytes_and_nine_fields_unchanged":True,"native_executions":0}
 (a.output/"report.json").write_bytes(enc(report));print(json.dumps({"status":report["status"],"modules":14,"report":pin(enc(report))},sort_keys=True))
if __name__=="__main__":main()
