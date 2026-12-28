"""Read every package file and restore all190 literal Owner196 records.
No model, SOURCE, compiler, native process or Torch is executed.
"""
import argparse,hashlib,json,os,pathlib,stat,sys,types
P=pathlib.Path
ARCHIVE={"bytes":10755,"sha256":"a48b4d3460e4e34c85dbd7a2a02c7c3bc5d4d48c84e29e9b855b55f012b3c301"}
INPUTS={"bytes":67489,"sha256":"c6e379e1bdd85a64e28215e2643b37f3ce88485c08324bcda5af714139331126"}
TRANSPORT={"bytes":9545,"sha256":"93319a696c3e09dec6d6fc577bdbc7e6fa15209a008682c2b0cf8b6cdc1c4347"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def read(p):
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary package path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary complete file");b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete package file")
 return b
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"Python -I -S -B")
 ap=argparse.ArgumentParser();ap.add_argument("--package",type=P,default=P(__file__).absolute().parent);ap.add_argument("--restore",type=P);q=ap.parse_args();root=q.package.absolute()
 lr=read(root/"LOCK.json");lock=parse(lr);mr=read(root/"PACKAGE_MANIFEST.json");need(pin(mr)==lock["manifest"],"whole manifest")
 manifest=parse(mr);expected=set(manifest["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"};need(expected==set(lock["members"]),"closed package membership")
 actual=set()
 for p in root.rglob("*"):
  need(not p.is_symlink()and(stat.S_ISDIR(p.lstat().st_mode)or stat.S_ISREG(p.lstat().st_mode)),"no special package entries")
  if p.is_file():actual.add(p.relative_to(root).as_posix())
 need(actual==expected,"every exact package member")
 total=0;program=None
 for n,want in manifest["files"].items():
  rel=P(n);need(not rel.is_absolute()and str(rel)==n and ".."not in rel.parts,"ordinary relative name")
  value=read(root/rel);need(pin(value)==want,"complete package file "+n);total+=len(value)
  if n=="ARCHIVE.py":program=value
 need(program is not None and pin(program)==ARCHIVE and pin(read(root/"ARCHIVE_INPUTS.json"))==INPUTS and pin(read(root/"TRANSPORT.json"))==TRANSPORT,"fixed actual archive closure")
 A=types.ModuleType("_original_owner45_archive");A.__file__=str(root/"ARCHIVE.py");exec(compile(program,A.__file__,"exec"),A.__dict__)
 result=A.verify(root,q.restore)
 need(result["status"]=="PASS_COMPLETE190_ORIGINAL_RECORDS_RESTORE_ONLY"and result["verification"]["original_files"]==190 and result["verification"]["original_workers"]==42,"all complete original actual records")
 need(read(root/"LOCK.json")==lr and read(root/"PACKAGE_MANIFEST.json")==mr,"complete index unchanged")
 result.update(package_files=len(expected),verified_package_payload_bytes=total,all_package_file_pins=True,model_reexecuted=False,SOURCE_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
 print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
