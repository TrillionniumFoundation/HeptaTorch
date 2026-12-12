from pathlib import Path
import hashlib,json,re
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");S=B/"tensor-contiguous-memory-format-draft-v1/source-v1/aggregate.hepta";O=B/"tensor-contiguous-memory-format-draft-v1/typed-fill-route-v1";O.mkdir(exist_ok=False)
raw=S.read_bytes();assert hashlib.sha256(raw).hexdigest()=="3e89578bee678e8558d4cf57bbc2ab732ddded3953047dc5f37eebc54a984625"
bodies={m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S)}
names={n for n,b in bodies.items()if b'"function":"typed_fill"'in b}
rows=[]
for n in sorted(names):
 p=O/(n+".hepta");p.write_bytes(bodies[n]);rows.append(dict(name=n,path=str(p),bytes=len(bodies[n]),sha256=hashlib.sha256(bodies[n]).hexdigest()))
(O/"report.json").write_text(json.dumps(dict(source_sha256=hashlib.sha256(raw).hexdigest(),callers=rows),indent=2,sort_keys=True)+"\n")
print(json.dumps(rows,sort_keys=True))
