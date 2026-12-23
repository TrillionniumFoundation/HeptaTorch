"""Apply or reverse only the three c108 acknowledgement methods on the exact f68 client source."""
import argparse,ast,hashlib,json,os,stat,sys
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watch={}
def pin(raw):return{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
 p=Path(path);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents))
 raw=p.read_bytes();physical={k:str(getattr(s,k))for k in F};assert physical=={k:str(getattr(p.lstat(),k))for k in F}
 if expected is not None:assert pin(raw)=={k:expected[k]for k in("bytes","sha256")},str(p)
 state={**pin(raw),"physical":physical}
 if str(p)in watch:assert watch[str(p)]==state
 watch[str(p)]=state;return raw
def members(root):
 result=[]
 for d,ds,fs in os.walk(root,followlinks=False):
  assert not any((Path(d)/n).is_symlink()for n in ds)
  result.extend(str((Path(d)/n).relative_to(root))for n in fs)
 return sorted(result)
def put(path,raw):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==raw;return{"path":str(p),**pin(raw)}
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--basis",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);parser.add_argument("--report",type=Path,required=True);parser.add_argument("--inputs-sha256",required=True);parser.add_argument("--reverse",action="store_true");a=parser.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 package=Path(__file__).resolve().parent;raw=read(package/"COMPONENT_INPUTS.json");assert pin(raw)["sha256"]==a.inputs_sha256;idx=json.loads(raw);payload={}
 for name,p in idx["files"].items():
  relative=Path(name);assert not relative.is_absolute()and".."not in relative.parts;payload[name]=read(package/relative,p)
 c=json.loads(payload["CONTRACT.json"]);assert c["files"]==60 and c["native_unchanged"]and c["client_modules"]==13
 before=payload["module.before.py"].decode();after=payload["module.after.py"].decode();ast.parse(before);ast.parse(after)
 f=before;r=after
 for row in c["methods"]:
  old=payload[row["before"]].decode();new=payload[row["after"]].decode();assert f.count(old)==1;f=f.replace(old,new,1)
 for row in reversed(c["methods"]):
  old=payload[row["before"]].decode();new=payload[row["after"]].decode();assert r.count(new)==1;r=r.replace(new,old,1)
 assert f==after and r==before
 assert json.loads(payload["index.before.json"])==c["client_before"]and json.loads(payload["index.after.json"])==c["client_after"]
 source_expected=c["after"]if a.reverse else c["before"];target_expected=c["before"]if a.reverse else c["after"];basis=a.basis.absolute();output=a.output.absolute();report=a.report.absolute()
 assert basis.is_dir()and not output.exists()and not report.exists()and not report.is_relative_to(output)
 assert len(source_expected)==len(target_expected)==60 and members(basis)==sorted(source_expected)
 bodies={n:read(basis/n,p)for n,p in source_expected.items()}
 if a.reverse:
  assert bodies["client/heptatorch/_tensor.py"]==payload["module.after.py"]and bodies["CLIENT_INPUTS.json"]==payload["index.after.json"]
  bodies["client/heptatorch/_tensor.py"]=payload["module.before.py"];bodies["CLIENT_INPUTS.json"]=payload["index.before.json"]
 else:
  assert bodies["client/heptatorch/_tensor.py"]==payload["module.before.py"]and bodies["CLIENT_INPUTS.json"]==payload["index.before.json"]
  bodies["client/heptatorch/_tensor.py"]=payload["module.after.py"];bodies["CLIENT_INPUTS.json"]=payload["index.after.json"]
 assert {n:pin(b)for n,b in bodies.items()}==target_expected
 output.mkdir(parents=True,exist_ok=False)
 outputs={n:put(output/n,b)for n,b in bodies.items()};assert members(output)==sorted(target_expected)
 for n,p in target_expected.items():read(output/n,p)
 for path in list(watch):read(path)
 assert members(basis)==sorted(source_expected)
 result={"schema":"heptatorch.client-ack.portable-source.r42.v1","status":"PASS_CLIENT60_REVERSE"if a.reverse else"PASS_CLIENT60_FORWARD","files":60,"client_modules":13,"whole_three_methods_forward_and_inverse":True,"all_other_module_bytes_unchanged":True,"native46_unchanged":True,"native_rebuilt":False,"changed_files":["CLIENT_INPUTS.json","client/heptatorch/_tensor.py"],"direction":"reverse"if a.reverse else"forward","outputs":outputs,"basis":str(basis),"component_inputs":{"path":str(package/"COMPONENT_INPUTS.json"),**pin(raw)},"all_inputs_and_nine_fields_unchanged":True}
 rp=put(report,enc(result));print(json.dumps({"status":result["status"],"report":rp}),flush=True)
if __name__=="__main__":main()
