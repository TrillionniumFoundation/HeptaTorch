#!/usr/bin/env python3
"""Preserve rank-N metadata when the existing public clone method wraps its native result."""
import argparse,ast,hashlib,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
BEFORE=b'            return self._session._wrap(self._session.native.command(18, self._session._handle(self)))\n'
AFTER=b'            return self._session._wrap(self._session.native.command(18, self._session._handle(self)), rankn=self._rankn)\n'
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert p.read_bytes()==b
def read(p):
 assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  first=os.fstat(f.fileno());raw=f.read();last=os.fstat(f.fileno())
 a={k:str(getattr(first,k))for k in FIELDS};b={k:str(getattr(last,k))for k in FIELDS}
 assert stat.S_ISREG(first.st_mode)and first.st_nlink==1 and a==b=={k:str(getattr(p.lstat(),k))for k in FIELDS}
 return raw,{**pin(raw),"physical":b}
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--basis",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 assert a.basis.is_absolute()and a.output.is_absolute()and not a.output.exists()
 assert a.basis not in a.output.parents and a.output not in a.basis.parents
 indexraw,indexidentity=read(HERE/"before-index.json");assert pin(indexraw)=={"bytes":1786,"sha256":"97405fd028e4181a38315144e08fde7e649e43198bdb8f3e4a8569d1daf4287c"}
 index=json.loads(indexraw);assert len(index)==14 and {x.name for x in a.basis.iterdir()}==set(index)
 watched={};raws={}
 for n,expected in index.items():
  raw,identity=read(a.basis/n);assert pin(raw)==expected;watched[n]=identity;raws[n]=raw
 old=raws["_tensor.py"];assert old.count(BEFORE)==1 and AFTER not in old
 new=old.replace(BEFORE,AFTER,1);assert new.replace(AFTER,BEFORE,1)==old
 oldtree=ast.parse(old);newtree=ast.parse(new)
 def methods(tree):
  return {(c.name,m.name,m.lineno):ast.dump(m,include_attributes=False)for c in tree.body if isinstance(c,ast.ClassDef)for m in c.body if isinstance(m,ast.FunctionDef)}
 x=methods(oldtree);y=methods(newtree);changed=[key for key in x if x[key]!=y[key]];assert len(changed)==1 and changed[0][:2]==("Tensor","clone")
 raws["_tensor.py"]=new;a.output.mkdir(mode=0o700);out=a.output/"heptatorch";out.mkdir()
 for n,b in raws.items():put(out/n,b,int(watched[n]["physical"]["st_mode"])&0o777)
 after={n:pin(b)for n,b in raws.items()};put(a.output/"client-index.json",enc(after))
 post={n:read(a.basis/n)[1]for n in index};assert post==watched and read(HERE/"before-index.json")[1]==indexidentity
 report={"status":"PASS_CLIENT_EXACT_TRANSFORM_ONLY","changed_module":"_tensor.py","changed_method":"Tensor.clone","whole_file_inverse":True,"all_other_ast_methods_unchanged":True,"other_13_modules_unchanged":True,"before":index,"after":after,"input_physical":watched,"output_index":pin((a.output/"client-index.json").read_bytes()),"native_executed":False}
 put(a.output/"report.json",enc(report));print(json.dumps({"status":report["status"],"index":report["output_index"],"tensor":after["_tensor.py"]},sort_keys=True))
if __name__=="__main__":main()
