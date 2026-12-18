import base64,gzip,hashlib,json,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
 b=p.read_bytes();c=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input");return b
def save(p,b):
 with p.open("xb") as f:f.write(b)
 need(read(p)==b,"whole output readback")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated data-only archive")
C=json.load(sys.stdin);R=Path(C["output"]);R.mkdir(parents=True,exist_ok=False);rows=[];before={}
for name,spec in C["files"].items():
 raw=read(spec["path"]);identity=pin(raw)
 if "pin" in spec:need(identity==spec["pin"],"whole already observed identity "+name)
 value=json.loads(raw) if name.endswith(".json") else None
 if "status" in spec:need(value["status"]==spec["status"],"actual observed status "+name)
 before[spec["path"]]=identity
 data=gzip.compress(raw,compresslevel=9,mtime=0);need(gzip.decompress(data)==raw,"entire gzip inverse")
 p=R/(name+".gz");save(p,data)
 rows.append(dict(name=name,source_path=spec["path"],original=identity,gzip=dict(path=str(p),**pin(data)),summary={k:value[k] for k in ("status","cases","frames","complete_Owner_endpoints","failed_cases") if value is not None and k in value}))
need(all(pin(read(p))==v for p,v in before.items()),"all entire inputs reread unchanged")
packet=dict(schema="heptatorch.combined3397.owner28.complete-records.r148.v1",status="PASS_COMPLETE_DATA_ONLY_RECORD_ARCHIVE",files=rows,all_inputs_unchanged=True,native_executed=False,Torch_executed=False)
save(R/"packet.json",(json.dumps(packet,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(packet,sort_keys=True),flush=True)
