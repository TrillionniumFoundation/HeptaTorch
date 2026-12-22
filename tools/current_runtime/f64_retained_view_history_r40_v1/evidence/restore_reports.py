"""Restore complete historical reports; this reader performs no native qualification."""
import sys
if sys.flags.optimize:raise SystemExit("unoptimized interpreter required; no output created")
import argparse,base64,hashlib,json,lzma,os,stat
from pathlib import Path,PurePosixPath
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def relative(s):
 p=PurePosixPath(s);need(isinstance(s,str)and s and not p.is_absolute()and str(p)==s and chr(92)not in s and all(x not in("..",".","")for x in p.parts),"safe path");return p
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated")
 root=Path(__file__).absolute().parent;out=Path(os.path.abspath(a.output));need(not out.exists()and not out.is_symlink()and not any(x.is_symlink()for x in(out.parent,*out.parents)),"create-only no-link output");watch={}
 def physical(p):
  st=p.stat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"regular nonlink");return{k:str(getattr(st,k))for k in P}
 def read(p,n=None,h=None):
  before=physical(p);b=p.read_bytes();need(before==physical(p),"stable")
  if n is not None:need(len(b)==n,"full bytes")
  if h is not None:need(sha(b)==h,"full SHA")
  row={"bytes":len(b),"sha256":sha(b),"physical":before};need(str(p)not in watch or watch[str(p)]==row,"unchanged");watch[str(p)]=row;return b
 index=json.loads(read(root/"INPUTS.json",h=a.inputs_sha256));need(index["schema"]=="heptatorch.f64history.report-inputs.r40.v1","index")
 need(len(index["files"])==len({r["path"]for r in index["files"]}),"unique inputs")
 for row in index["files"]:read(root/relative(row["path"]),row["bytes"],row["sha256"])
 c=json.loads(read(root/"ARCHIVE.json"));need(c["schema"]=="heptatorch.f64history.report-archive.r40.v1","archive")
 need({r["path"]for r in index["files"]}=={"restore_reports.py","ARCHIVE.json"}|{r["path"]for r in c["parts"]},"exact reader closure")
 chunks=[]
 for row in c["parts"]:
  enc=read(root/relative(row["path"]),row["encoded"]["bytes"],row["encoded"]["sha256"]);need(enc.endswith(b"\n")and enc.count(b"\n")==1,"part line")
  b=base64.b64decode(enc[:-1],validate=True);need(len(b)==row["decoded"]["bytes"]and sha(b)==row["decoded"]["sha256"],"decoded part");chunks.append(b)
 compressed=b"".join(chunks);need(len(compressed)==c["compressed"]["bytes"]and sha(compressed)==c["compressed"]["sha256"],"full compressed archive")
 need(0<c["raw"]["bytes"]<16777216,"bounded archive");d=lzma.LZMADecompressor();raw=d.decompress(compressed,max_length=c["raw"]["bytes"]+1);need(d.eof and not d.unused_data and len(raw)==c["raw"]["bytes"]and sha(raw)==c["raw"]["sha256"],"complete decoded archive")
 records=json.loads(raw);need(len(records)==len(c["files"])and len({r["path"]for r in records})==len(records),"unique complete members");by={r["path"]:r for r in records}
 for row in c["files"]:
  relative(row["path"]);record=by[row["path"]];b=record["text"].encode();need(record["mode"]==row["mode"]and len(b)==row["bytes"]and sha(b)==row["sha256"],"whole original member")
 out.mkdir(mode=0o700);os.umask(0o077);restored=[]
 for row in c["files"]:
  b=by[row["path"]]["text"].encode();p=out/relative(row["path"]);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
  p.chmod(row["mode"]);need(p.read_bytes()==b,"whole restored bytes");restored.append({"path":str(p),"bytes":len(b),"sha256":sha(b),"mode":row["mode"],"new_physical":physical(p)})
 for path,row in list(watch.items()):
  before=dict(row);read(Path(path),row["bytes"],row["sha256"]);need(watch[path]==before,"all transport inputs unchanged")
 for row in restored:
  p=Path(row["path"]);b=p.read_bytes();need(len(b)==row["bytes"]and sha(b)==row["sha256"]and physical(p)==row["new_physical"],"all restored report bytes9 unchanged")
 report={"schema":"heptatorch.f64history.report-restore.r40.v1","status":"PASS_COMPLETE_ORIGINAL_REPORT_BYTES_RESTORED","files":len(restored),"restored":restored,"inputs":watch,"historical_physical_identity_preserved_as_data_only":True,"source_paths_not_repopulated":True,"native_executed":False,"Torch_executed":False,"report_claims_independently_requalified_by_this_reader":False,"all17gates":"HOLD"}
 with(out/"report.json").open("xb")as f:f.write(js(report));f.flush();os.fsync(f.fileno())
 print(json.dumps({"status":report["status"],"files":len(restored)},sort_keys=True),flush=True)
if __name__=="__main__":main()
