import hashlib,json,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated exact source bootstrap")
raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"complete bounded frozen source request")
S=json.loads(raw);base=Path(S["work_root"]);base.mkdir(parents=True,exist_ok=False);repo=base/"repository";repo.mkdir()
seen=set()
for row in S["files"]:
 rel=Path(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts and str(rel)==row["path"] and row["path"] not in seen,"unique contained source path")
 data=row["content"].encode();need(pin(data)==row["pin"],"complete frozen source bytes "+row["path"])
 path=repo/rel;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as stream:stream.write(data)
 need(path.read_bytes()==data and path.stat().st_nlink==1,"complete staged source readback")
 seen.add(row["path"])
config=base/"source-config.json";config_raw=S["config_text"].encode()
with config.open("xb") as stream:stream.write(config_raw)
need(config.read_bytes()==config_raw,"whole frozen source config")
entry=repo/S["entry"];body=entry.read_bytes();need(pin(body)==S["entry_pin"],"exact whole source controller")
with (base/"source-execution-input.json").open("xb") as stream:stream.write(raw)
sys.argv=[str(entry),"--config",str(config)]
exec(compile(body,str(entry),"exec",dont_inherit=True,optimize=0),{"__name__":"__main__","__file__":str(entry)})
