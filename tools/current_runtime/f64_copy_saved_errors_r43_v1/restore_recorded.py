import argparse,base64,hashlib,io,json,os,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(n):
 p=PurePosixPath(n);assert isinstance(n,str)and n and not p.is_absolute()and all(x not in("","..",".")for x in n.split("/"))and str(p)==n;return n
p=argparse.ArgumentParser();p.add_argument("--output",required=True);p.add_argument("--report",required=True);p.add_argument("--inputs-sha256",required=True);a=p.parse_args()
P=Path(__file__).absolute().parent;O=Path(a.output).absolute();R=Path(a.report).absolute();assert not O.exists()and not R.exists()and O not in R.parents and P not in O.parents and P not in R.parents
ib=(P/"EVIDENCE_INPUTS.json").read_bytes();assert hashlib.sha256(ib).hexdigest()==a.inputs_sha256;I=json.loads(ib);data={}
for name,want in I["files"].items():
 b=(P/safe(name)).read_bytes();assert pin(b)==want;data[name]=b
index=json.loads(data["recorded/INDEX.json"]);members={}
for shard in index["member_shards"]:
 assert pin(data[shard["path"]])=={k:shard[k]for k in("bytes","sha256")};part=json.loads(data[shard["path"]]);assert len(part)==shard["count"]and not(set(part)&set(members));members.update(part)
assert len(members)==index["member_count"]and sum(x["bytes"]for x in members.values())==index["restored_bytes"]
archive=b"".join(base64.b64decode(data[n],validate=True)for n in index["parts"]);assert pin(archive)==index["archive"];O.mkdir(mode=0o700)
with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tf:
 rows=tf.getmembers();assert len(rows)==len(members)and sorted(x.name for x in rows)==sorted(members)
 for row in rows:
  n=safe(row.name);want=members[n];assert row.isfile()and not row.issym()and not row.islnk()and row.mode==want["mode"]
  b=tf.extractfile(row).read();assert len(b)==row.size and pin(b)=={k:want[k]for k in("bytes","sha256")}
  target=O/n;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
  target.chmod(want["mode"]);assert target.read_bytes()==b
actual={}
for path in sorted(O.rglob("*")):
 if path.is_dir():assert not path.is_symlink();continue
 assert path.is_file()and not path.is_symlink()and path.stat().st_nlink==1
 actual[str(path.relative_to(O))]={**pin(path.read_bytes()),"mode":path.stat().st_mode&0o777}
assert actual==members
report={"status":"PASS_COMPLETE_RECORDED_BYTE_AND_MODE_RESTORE","members":len(members),"restored_bytes":index["restored_bytes"],"archive":index["archive"],"all_members_complete":True,"all_bytes_sha256_modes_equal":True,"inputs_sha256":a.inputs_sha256,"output":str(O),"native_reexecuted":False}
R.parent.mkdir(parents=True,exist_ok=True);R.write_bytes(enc(report));print(json.dumps({"report":{"path":str(R),**pin(R.read_bytes())},**report},sort_keys=True))
