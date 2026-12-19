import gzip,hashlib,json,os,re,stat,sys
from pathlib import Path
src=Path('/tmp/HeptaTorch-joint3836-public-Make-v1/actual/source/aggregate.hepta')
out=Path('/tmp/HeptaTorch-f32-saved-fill3836-source-readback-v1')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
st=src.lstat();assert stat.S_ISREG(st.st_mode)and st.st_nlink==1
raw=src.read_bytes();assert pin(raw)=={'bytes':12564779,'sha256':'1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0'}
ms=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',raw,re.M))
assert len(ms)==3836 and len({m.group(1)for m in ms})==3836
names={m.group(1).decode():m for m in ms}
explicit=set('ranknf64prefix_contains ranknf32triple_previous_contains ranknf64double_previous_ranknf64prefix_contains ranknf64prefix_chain ranknf64suffix_graph ranknf64prefix_leaf typedclone2711_leaf_valid rankn_previous_valid rankn_previous_public_node version_can_bump bump_version halfmmad2962_node_valid scalar_float_fill_command f64mixed3118_chain_valid f64ranknfill3219_candidate'.split())
selected={n:m.group().decode()for n,m in names.items()if n in explicit or ('u1542_rankn_adview' in n)or ('fill' in n and any(x in n for x in ('lookup','admit','tensor','address')))or ('typedview2765_'in n and any(x in n for x in ('valid','structure')))}
assert explicit<=set(selected)
result={'schema':'heptatorch.f32-saved-fill.full-source-readback.v1','source':pin(raw),'source_path':str(src),'source_mode':stat.S_IMODE(st.st_mode),'explicit':sorted(explicit),'bodies':selected,'body_pins':{n:pin(b.encode())for n,b in selected.items()},'function_count':3836,'compiler_executed':False,'native_executed':False,'Torch_executed':False}
blob=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();assert len(blob)<=3000000
packed=gzip.compress(blob,mtime=0);assert len(packed)<=1000000
assert src.read_bytes()==raw and src.lstat()==st
out.mkdir(parents=True,exist_ok=False)
for name,b in [('source-functions.json',blob),('source-functions.json.gz',packed)]:
 p=out/name
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
report={'status':'PASS_COMPLETE_REGULAR_SOURCE_READBACK_ONLY','source':pin(raw),'selected_functions':len(selected),'json':pin(blob),'gzip':pin(packed),'output':str(out),'native_executed':False,'Torch_executed':False,'compiler_executed':False}
(out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
