import argparse,base64,hashlib,json,lzma,os,stat,sys
from pathlib import Path,PurePosixPath
if not __debug__ or not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode:raise RuntimeError("use unoptimized python3 -I -S -B")
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def parse(b):
 def pairs(items):
  d={}
  for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def path(s):
 q=PurePosixPath(s);need(isinstance(s,str)and s and not q.is_absolute()and str(q)==s and all(x not in ("",".","..")for x in q.parts),"canonical relative path");return q
def read(p,pin=None):
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonlinked input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)for k in P)and len(b)==z.st_size,"stable read")
 if pin:need(len(b)==pin["bytes"]and sha(b)==pin["sha256"],"input pin mismatch "+str(p))
 return b,{k:str(getattr(z,k))for k in P}
a=argparse.ArgumentParser();a.add_argument("--index",choices=("SOURCE_INDEX.json","EVIDENCE_INDEX.json"),required=True);a.add_argument("--index-sha256",required=True);a.add_argument("--output",required=True);v=a.parse_args()
root=Path(__file__).absolute().parent;indexraw,ist=read(root/v.index);need(sha(indexraw)==v.index_sha256,"explicit index pin");index=parse(indexraw);need(index["schema"]=="heptatorch.rankn-union20.carrier.r40.v1","index schema")
selfraw,selfst=read(Path(__file__).absolute(),index["decoder"])
out=Path(v.output);need(out.is_absolute()and not out.exists()and not any(x.is_symlink()for x in(out,*out.parents))and out.parent.is_dir(),"absolute absent output with existing parent")
watch={str(root/v.index):(indexraw,ist),str(Path(__file__).absolute()):(selfraw,selfst)}
chunks=[]
for part in index["parts"]:
 p=root/path(part["path"]);raw,st=read(p,part);watch[str(p)]=(raw,st);chunks.append(raw)
encoded=b"".join(chunks);need(len(encoded)==index["base64"]["bytes"]and sha(encoded)==index["base64"]["sha256"],"whole carrier base64")
packed=base64.b64decode(encoded,validate=True);need(len(packed)==index["compressed"]["bytes"]and sha(packed)==index["compressed"]["sha256"],"compressed carrier")
raw=lzma.decompress(packed);need(len(raw)==index["carrier"]["bytes"]and sha(raw)==index["carrier"]["sha256"],"decoded carrier")
body=parse(raw);need(body["schema"]=="heptatorch.rankn-union20.file-set.r40.v1","carrier schema");rows=body["files"];need(len(rows)==len(index["files"]),"complete membership")
pins={x["path"]:x for x in index["files"]};need(len(pins)==len(index["files"]),"unique index paths")
data={};prior=""
for f in rows:
 rel=f["path"];path(rel);need(rel not in data and rel in pins,"unique exact members");prior=rel;b=base64.b64decode(f["base64"],validate=True);p=pins[rel];need(len(b)==p["bytes"]and sha(b)==p["sha256"],"restored source bytes");data[rel]=b
need(set(data)==set(pins),"full member set")
for p,(b,st)in watch.items():need(read(Path(p))==(b,st),"input bytes and nine physical fields")
out.mkdir(mode=0o700)
for rel,b in data.items():
 p=out/path(rel);p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);need(read(p)[0]==b,"whole output readback")
need(sorted(str(p.relative_to(out))for p in out.rglob("*")if p.is_file())==sorted(data),"output membership")
for p,(b,st)in watch.items():need(read(Path(p))==(b,st),"input identity after restore")
print(json.dumps({"status":"PASS_EXACT_FILE_SET_RESTORE","files":len(data),"bytes":sum(map(len,data.values())),"index_sha256":v.index_sha256,"output":str(out)},sort_keys=True))
