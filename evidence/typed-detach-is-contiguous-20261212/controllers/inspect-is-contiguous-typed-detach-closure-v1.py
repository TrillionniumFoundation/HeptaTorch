from pathlib import Path
import hashlib,re,json
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");S=B/"is-contiguous-native-draft-v1/source-v1/aggregate.hepta";O=B/"is-contiguous-native-draft-v1/typed-detach-source-closure-v1"
raw=S.read_bytes();assert hashlib.sha256(raw).hexdigest()=="a2138b50cf5c30aaf1277fdbf441fc0f94f813518c9d38313f04d737685e8744"
f={m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S)}
wanted={n for n in f if "bind_alias"in n or n in ("command_argument","scalar_previous_command_argument","public_node","public_f32","detach","descriptor","typed_descriptor","dtype_width","typed_bind_alias","bind_alias_typed")}
O.mkdir(parents=True,exist_ok=False);(O/"bodies").mkdir();rows=[]
for n in sorted(wanted):
 p=O/"bodies"/(n+".hepta");p.write_bytes(f[n]);rows.append(dict(function=n,path=str(p),bytes=len(f[n]),sha256=hashlib.sha256(f[n]).hexdigest(),calls=[x.decode()for x in re.findall(rb'\"function\":\"([^\"]+)\"',f[n])]))
report=dict(status="READ_ONLY_TYPED_DETACH_FULL_FUNCTIONS",source_sha256=hashlib.sha256(raw).hexdigest(),functions=len(f),bodies=rows,source_unchanged=S.read_bytes()==raw)
(O/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report,sort_keys=True),flush=True)
