#!/usr/bin/env python3
import hashlib,json,re,runpy,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
source=HERE.parent/"source3014-v1"
parent=Path("/workspace/library-files/HeptaTorch_work_6bd16b57/builds/training2962-unified-v1/composed/aggregate.hepta")
raw=parent.read_bytes()
need(pin(raw)==dict(bytes=9680608,sha256="4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441"),"whole original2962 source")
original=raw.decode();ms=list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",original,re.M))
old={m[1]:m[0] for m in ms};need(len(old)==len(ms)==2962,"entire parent function census")
graft=(HERE/"graft.py").read_bytes()
need(pin(graft)==dict(bytes=6325,sha256="e422f1d1cc57438e5b96b068cfc5b46f3511d28b21c380968f42e5013b838a1d"),"whole immutable graft")
new,changed,report=runpy.run_path(str(HERE/"graft.py"),run_name="graft")["derive"](old,source)
combined=original
for name,body in changed.items():
    need(combined.count(old[name])==1,"unique whole replacement")
    combined=combined.replace(old[name],body)
for body in new.values():combined+=body
recorded=(HERE.parent/"emitted-v2"/"aggregate.hepta").read_bytes()
need(combined.encode()==recorded and pin(recorded)==dict(bytes=9860761,sha256="888633c8c08db08870299b3ecba273f5e949ee5e0d3c61ea4c6dbc0385daafca"),"graft equals entire independently composed3014")
inverse=combined
for body in reversed(list(new.values())):
    need(inverse.endswith(body),"whole added suffix")
    inverse=inverse[:-len(body)]
for name,body in changed.items():
    need(inverse.count(body)==1,"whole replacement inverse count")
    inverse=inverse.replace(body,old[name])
need(inverse.encode()==raw,"whole2962 recovered")
need(parent.read_bytes()==raw and (HERE/"graft.py").read_bytes()==graft,"originals unchanged")
report.update(whole_fixed_parent=pin(raw),whole_previously_emitted_source=pin(recorded),whole_emitted_source_byte_equality=True,entire_parent_inverse=True,qualified_native_or_Torch=False)
out=HERE/"report.json";need(not out.exists(),"fresh evidence output");out.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status="PASS_EXACT_GRAFT_3014_SOURCE_ONLY",parent=pin(raw),source=pin(recorded),added=len(new),changed=list(changed),report=pin(out.read_bytes()),native=False,Torch=False),sort_keys=True),flush=True)
