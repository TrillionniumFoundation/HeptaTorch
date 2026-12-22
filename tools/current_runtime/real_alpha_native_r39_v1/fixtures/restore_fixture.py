"""Restore the complete frozen finite inputs and observations without running Torch or native code."""
import argparse,base64,gzip,hashlib,io,json,os,stat,sys,tarfile
from pathlib import Path,PurePosixPath
if sys.flags.optimize:raise SystemExit("run with assertions enabled; no output created")
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):return{k:str(getattr(p.stat(),k))for k in P}
def safe(name):
 p=PurePosixPath(name);need(isinstance(name,str)and name and chr(92)not in name and not p.is_absolute()and str(p)==name and all(q not in("..",".","")for q in p.parts),"unsafe archive member");return p
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();root=Path(__file__).absolute().parent;out=Path(os.path.abspath(a.output));need(not out.exists()and not out.is_symlink(),"absent output");need(not any(p.is_symlink()for p in(out.parent,*out.parents)),"no symlink parent")
 watched={}
 def read(p,n=None,h=None):
  need(not any(q.is_symlink()for q in(p,*p.parents)),"symlink");st=p.stat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"regular single link");before=physical(p);b=p.read_bytes();need(before==physical(p),"stable input")
  if n is not None:need(len(b)==n,"full input size")
  if h is not None:need(sha(b)==h,"full input hash")
  row={"bytes":len(b),"sha256":sha(b),"physical":before};need(str(p)not in watched or watched[str(p)]==row,"input changed");watched[str(p)]=row;return b
 raw=read(root/"FIXTURE_ARCHIVE.json",3284,"eaa693ee7c2f50339076e2a1f6328c74b22329e4f0af900203d408d9513e95a7");index=json.loads(raw);need(index["schema"]=="heptatorch.real-alpha496.frozen-observation-archive.r39.v1","archive schema")
 chunks=[]
 for row in index["parts"]:
  enc=read(root/safe(row["path"]),row["bytes"],row["sha256"]);need(enc.endswith(b"\n")and enc.count(b"\n")==1,"canonical part line");part=base64.b64decode(enc[:-1],validate=True);need(len(part)==row["decoded_bytes"]and sha(part)==row["decoded_sha256"],"decoded part");chunks.append(part)
 archive=b"".join(chunks);need(len(archive)==index["archive"]["bytes"]and sha(archive)==index["archive"]["sha256"],"full gzip bytes")
 payload=gzip.decompress(archive);need(len(payload)==index["tar"]["bytes"]and sha(payload)==index["tar"]["sha256"],"full tar bytes")
 contents={}
 with tarfile.open(fileobj=io.BytesIO(payload),mode="r:")as tf:
  members=tf.getmembers();need(len(members)==index["files"]+1 and all(m.isfile()for m in members),"exact regular members")
  for m in members:
   safe(m.name);need(m.name not in contents,"duplicate member");b=tf.extractfile(m).read();need(len(b)==m.size,"full member read");contents[m.name]=(m,b)
  need("manifest.json"in contents,"complete member manifest");manifest=contents["manifest.json"][1];need(len(manifest)==index["manifest"]["bytes"]and sha(manifest)==index["manifest"]["sha256"],"manifest pin");rows=json.loads(manifest)["files"]
 need(len(rows)==index["files"]and set(contents)=={"manifest.json"}|{"records/"+r["path"]for r in rows},"complete member set")
 for row in rows:
  safe(row["path"]);m,b=contents["records/"+row["path"]];need(len(b)==row["bytes"]and sha(b)==row["sha256"]and m.mode==row["mode"]and m.uid==m.gid==0,"complete frozen member bytes/mode")
 out.mkdir(mode=0o700);restored=[]
 for row in rows:
  p=out/safe(row["path"]);p.parent.mkdir(parents=True,exist_ok=True);b=contents["records/"+row["path"]][1]
  with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
  p.chmod(row["mode"]);need(p.read_bytes()==b,"full restored readback");restored.append({"path":str(p),"bytes":len(b),"sha256":sha(b),"mode":row["mode"],"new_physical":physical(p)})
 for p,row in list(watched.items()):
  old=dict(row);read(Path(p),row["bytes"],row["sha256"]);need(watched[p]==old,"all transport inputs unchanged")
 report={"schema":"heptatorch.real-alpha496.fixture-restore.r39.v1","status":"PASS_COMPLETE_FROZEN_INPUTS_AND_OBSERVATIONS_RESTORED","files":len(rows),"bytes":sum(r["bytes"]for r in rows),"all_member_bytes_and_modes_verified":True,"historical_identity_is_data_only":True,"source_paths_not_repopulated":True,"native_executed":False,"Torch_executed":False,"production_oracle_qualified":False,"restored":restored,"inputs":watched}
 with(out/"restore-report.json").open("xb")as f:f.write(js(report));f.flush();os.fsync(f.fileno())
 print(json.dumps({"status":report["status"],"files":len(rows),"bytes":report["bytes"]},sort_keys=True))
if __name__=="__main__":main()
