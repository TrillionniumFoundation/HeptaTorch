from pathlib import Path
import hashlib,json,re
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=B/"is-contiguous-native-draft-v1/source-v1/aggregate.hepta";O=B/"is-contiguous-native-draft-v1/detach-fixture-source-inspection-v1"
PIN="a2138b50cf5c30aaf1277fdbf441fc0f94f813518c9d38313f04d737685e8744"
raw=S.read_bytes();assert hashlib.sha256(raw).hexdigest()==PIN
matches=list(re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S));f={m[1].decode():m[0]for m in matches};assert len(f)==len(matches)==1304
targets={n for n in f if "detach"in n.lower()};selected=set(targets)
for i in range(3):
 selected|={n for n,b in f.items()if any(('{"function":"'+t+'"}').encode()in b for t in selected)}
O.mkdir(parents=True,exist_ok=False);(O/"bodies").mkdir();rows=[]
for n in sorted(selected):
 p=O/"bodies"/(n+".hepta");p.write_bytes(f[n]);rows.append(dict(function=n,path=str(p),bytes=len(f[n]),sha256=hashlib.sha256(f[n]).hexdigest()))
out=dict(status="READ_ONLY_FULL_FUNCTION_DETACH_FIXTURE_INSPECTION",source_sha256=PIN,functions=1304,direct_targets=sorted(targets),bodies=rows,source_unchanged=S.read_bytes()==raw,native_executed=False)
(O/"report.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n");print(json.dumps(out,sort_keys=True),flush=True)
