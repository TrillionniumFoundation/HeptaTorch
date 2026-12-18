import hashlib,json,sys
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=sys.stdin.buffer.read(1048577);assert len(raw)<=1048576
S=json.loads(raw);R=Path("/data/heptatorch-combined3397-original-owner-control-r148-preparation-v1");R.mkdir(parents=True,exist_ok=False)
seen=set()
for row in S["files"]:
 name=row["name"];assert Path(name).name==name and name not in seen;seen.add(name)
 data=row["content"].encode();assert dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())==row["pin"]
 with (R/name).open("xb") as f:f.write(data)
 assert (R/name).read_bytes()==data
with (R/"request-stdin.json").open("xb") as f:f.write(raw)
entry=R/"control.py";body=entry.read_bytes()
sys.argv=[str(entry)]
exec(compile(body,str(entry),"exec",dont_inherit=True,optimize=0),{"__name__":"__main__","__file__":str(entry)})
