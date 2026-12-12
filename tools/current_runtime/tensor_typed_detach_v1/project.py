from pathlib import Path
import hashlib,json,re,stat
HERE=Path(__file__).resolve().parent
PARENT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/integrated-retaintrue-math1300-draft-v1/source-v1/aggregate.hepta")
PARENT_SHA="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
BEFORE_SHA="85cfed33af306a666822b1954dcfd125abb9c9fdd38f29ad2f0ff093cb3efa10"
CHANGED=("command_argument",);ADDED=()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"complete stable original file")
 need(pin is None or sha(raw)==pin,"whole pinned original");return raw
def bodies(raw):
 rows=list(re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S));out={m[1].decode():m[0]for m in rows}
 need(len(rows)==len(out),"unique complete source bodies");return out
def once(raw,before,after):
 need(raw.count(before)==1,"one whole immutable source occurrence");return raw.replace(before,after,1)
def construct(parent):
 need(sha(parent)==PARENT_SHA,"full3b parent");old=bodies(parent);need(len(old)==1300,"complete1300 parent")
 need(sha(old["command_argument"])==BEFORE_SHA,"entire old public argument gate")
 body=read(HERE/"command_argument.hepta");need(set(bodies(body))==set(CHANGED),"one complete new body")
 raw=once(parent,old["command_argument"],body);new=bodies(raw)
 need(set(new)==set(old) and {n for n in old if old[n]!=new[n]}==set(CHANGED),"exact declared one changed;1299 complete unchanged")
 return raw
def recover_parent(raw):
 parent=read(PARENT,PARENT_SHA);need(raw==construct(parent),"exact complete typed detach candidate")
 old,new=bodies(parent),bodies(raw);restored=once(raw,new["command_argument"],old["command_argument"])
 need(restored==parent,"complete1300 parent exact bytes");return restored
def verify_inputs():
 raw=read(HERE/"source-contract.json");obj=json.loads(raw)
 need(obj["schema"]=="heptatorch.public-typed-detach.source.v1" and obj["functions"]==1300 and obj["parent_source_sha256"]==PARENT_SHA,"source contract")
 need(obj["changed"]==list(CHANGED)and obj["added"]==[]and obj["native_qualification_transferred"]is False,"one declared source extension only")
 inputs={PARENT:read(PARENT,PARENT_SHA),HERE/"source-contract.json":raw}
 for name,h in obj["local_inputs"].items():
  p=Path(name);need(not p.is_absolute() and ".."not in p.parts and str(p)==name,"canonical local name");inputs[HERE/p]=read(HERE/p,h)
 for row in obj["evidence_inputs"]:inputs[Path(row["path"])]=read(Path(row["path"]),row["sha256"])
 return inputs
def verify_source(raw,bind=None):
 inputs=verify_inputs();obj=json.loads(inputs[HERE/"source-contract.json"]);need(sha(raw)==obj["source_sha256"],"exact frozen source")
 parent=recover_parent(raw)
 if bind:
  for path,data in inputs.items():need(bind(path,sha(data))==data,"complete actual source binding")
 for path,data in inputs.items():need(read(path,sha(data))==data,"all inputs unchanged")
 return dict(source_sha256=sha(raw),functions=1300,parent_source_sha256=sha(parent),whole_parent_byte_inverse=True,changed=list(CHANGED),added=[],native_qualification_transferred=False,full_upstream_contract_qualified=False)
