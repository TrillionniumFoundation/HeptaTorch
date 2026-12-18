import hashlib,json,re,stat,sys
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(path,expected):
 p=Path(path);s=p.lstat();assert p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(s.st_mode) and s.st_nlink==1
 raw=p.read_bytes();t=p.lstat();assert all(getattr(s,k)==getattr(t,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns"));assert pin(raw)["sha256"]==expected
 return raw
def bodies(raw):
 ms=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S));d={m[1].decode():m[0] for m in ms}
 assert len(d)==len(ms);assert raw[:ms[0].start()]+b"".join(d.values())==raw;return d
q=json.loads(Path(sys.argv[1]).read_bytes());out=Path(q["output"]);assert not out.exists();out.mkdir()
actual=bodies(read(q["source"]["path"],q["source"]["sha256"]));old=bodies(read(q["canonical"]["path"],q["canonical"]["sha256"]));assert len(actual)==3335 and len(old)==800
owner=json.loads(read(q["owner"]["path"],q["owner"]["sha256"]));tomb=json.loads(read(q["tombstone"]["path"],q["tombstone"]["sha256"]))
groups={"FE":sorted(set([*owner["function_identities"],*tomb["functions"],"half_mul_cast",*[n for group in owner["pure_subtrees_without_descriptor_constructors"].values() for n in group]])-{"round_f16","round_bf16"}),"route_unchanged":["getr","getw","dptr","scalar_peek_public","scalar_peek_resolved","so_uget","tensor_dtype","valid","command_argument","typed_command","typed_fill"],"route_roots":["entry","command","predicate_command","to_command","f64_previous_to_command","logical_dispatch","sd_previous_to_command"]}
result={"schema":"heptatorch.original33.r146.static-actual-body-diagnosis.v1","native_executed":False,"source":q["source"],"canonical":q["canonical"],"groups":{}}
for label,names in groups.items():
 rows=[]
 for n in names:
  a,o=actual[n],old[n];r={"name":n,"same":a==o,"actual":pin(a),"canonical":pin(o),"actual_calls":re.findall(r'"function":"([^"]+)"',a.decode()),"old_calls":re.findall(r'"function":"([^"]+)"',o.decode())}
  if a!=o:
   p=out/label;p.mkdir(exist_ok=True);(p/(n+".actual.hepta")).write_bytes(a);(p/(n+".canonical.hepta")).write_bytes(o)
  rows.append(r)
 result["groups"][label]={"functions":len(names),"unchanged":sum(r["same"] for r in rows),"changed":[r for r in rows if not r["same"]]}
(out/"report.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print(json.dumps({"groups":{k:{"functions":v["functions"],"unchanged":v["unchanged"],"changed":[r["name"] for r in v["changed"]]} for k,v in result["groups"].items()}}))
