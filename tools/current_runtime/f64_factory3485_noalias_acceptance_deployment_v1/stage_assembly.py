#!/usr/bin/env python3
"""Stage the pinned input assembler and invoke its ordinary deployment CLI."""
import argparse,base64,hashlib,json,os,re,stat,sys,urllib.request,zlib
from pathlib import Path
P="/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("input assembly stage: "+message)
def identity(p):
 s=p.lstat();return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
def put(p,raw):
 with p.open("xb")as f:f.write(raw)
 p.chmod(0o644);need(p.read_bytes()==raw and p.lstat().st_nlink==1,"whole new file")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--ref",required=True);p.add_argument("--program-directory",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and tuple(sys.version_info[:3])==(3,12,16)and sys.executable==P,"fixed active Python")
 need(re.fullmatch("[0-9a-f]{40}",a.ref)is not None,"immutable publication ref")
 python=Path(P);python_id=identity(python)
 need(python.resolve()==python and stat.S_ISREG(python_id[2])and python_id[3]==1,"ordinary physical fixed Python")
 python_bytes=python.read_bytes()
 need(len(python_bytes)==13363368 and sha(python_bytes)=="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796","whole fixed Python")
 root=a.program_directory.absolute();out=a.output.absolute()
 need(root.parent.resolve(strict=True)==root.parent and out.parent.resolve(strict=True)==out.parent and not root.exists()and not root.is_symlink()and not out.exists()and not out.is_symlink()and root!=out,"two fresh physical roots")
 old=os.umask(0o022);root.mkdir();put(root/"stage-executed.py",Path(__file__).read_bytes())
 url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+a.ref+"/tools/current_runtime/f64_factory3485_noalias_acceptance_deployment_v1/assembly-payload.json.gz"
 with urllib.request.urlopen(url,timeout=60)as response:
  need(response.status==200,"complete immutable payload response");packed=response.read()
 need(len(packed)==636818 and sha(packed)=="36447839d2333e8564732812f9a7a83ab9f4bd1822f8e1f8b34f5ebc6522fcdd","entire pinned compressed payload")
 d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,"complete gzip CRC and EOF")
 need(len(raw)==3771131 and sha(raw)=="7c721de5e261a1aeb1f928304b2c4590eb21c6dc0c3f520eb767844f9c36d5e9","entire input envelope")
 data=json.loads(raw);names={"assemble.py","foundation.py","foundation-manifest.json","foundation-report.json","supplement-manifest.json","components-manifest.json","materializer-files.json"}
 need(data["schema"]=="heptatorch.noalias-input-assembly.payload.v1"and len(data["files"])==len(names)and {r["name"]for r in data["files"]}==names,"all seven exact staged files")
 for r in data["files"]:
  body=base64.b64decode(r["base64"],validate=True);need(len(body)==r["bytes"]and sha(body)==r["sha256"],"complete staged input")
  put(root/r["name"],body)
 put(root/"payload.json.gz",packed)
 argv=[P,"-I","-S","-B",str(root/"assemble.py"),"--output",str(out)]
 record=dict(schema="heptatorch.noalias-input-assembly.stage.v1",ref=a.ref,url=url,download_timeout_seconds=60,automatic_retries=0,files=[{k:v for k,v in r.items()if k!="base64"}for r in data["files"]],original_umask=old,explicit_umask=0o022,argv=argv,Python=sys.version,native_executed=False,Torch_executed=False)
 put(root/"stage-launch.json",(json.dumps(record,sort_keys=True,indent=2)+"\n").encode())
 need(python.read_bytes()==python_bytes and identity(python)==python_id,"frozen Python unchanged")
 print(json.dumps(record,sort_keys=True),flush=True);os.execv(P,argv)
if __name__=="__main__":main()
