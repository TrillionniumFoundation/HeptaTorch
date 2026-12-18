"""Verify exact old transport recovery and the complete source inverse, no original execution."""
import ast,base64,copy,hashlib,importlib.util,json,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
old=(HERE/"basis-preserve.py").read_bytes()
new=(HERE/"preserve.py").read_bytes()
inverse=json.loads((HERE/"inverse.json").read_bytes())
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(old)=={k:inverse["basis"][k] for k in ("bytes","sha256")}
assert pin(new)=={k:inverse["candidate"][k] for k in ("bytes","sha256")}
text=old.decode()
for e in inverse["edits"]:
 assert text.count(e["before"])==1
 text=text.replace(e["before"],e["after"])
assert text.encode()==new
for e in reversed(inverse["edits"]):
 assert text.count(e["after"])==1
 text=text.replace(e["after"],e["before"])
assert text.encode()==old
definitions=lambda b:{x.name:ast.get_source_segment(b.decode(),x) for x in ast.parse(b).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
od,nd=definitions(old),definitions(new)
assert set(nd)==set(od)|{"original_terminal_bytes"}
assert {k for k in od if od[k]!=nd[k]}=={"main"}
compile(new,"preserve.py","exec")
spec=importlib.util.spec_from_file_location("archive633f_v2",HERE/"preserve.py")
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
with zipfile.ZipFile(HERE.with_name("heptatorch-pair633f-complete-custody-c10d-v1")/"h-originals.zip") as z:
 data={n:z.read(n) for n in z.namelist()}
rows=[]
def reject(name,fn):
 try:fn()
 except Exception as e:rows.append(dict(name=name,accepted=False,error=type(e).__name__,message=str(e)))
 else:raise AssertionError("accepted corruption:"+name)
for label,transport in (("first-before","first-terminal-transport.json"),("second-before","second-terminal-transport.json")):
 rec=json.loads(data[transport]);raw=base64.b64decode(rec["data_base64"],validate=True)
 keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
 current={"physical_identity":dict(zip(keys,map(int,rec["version"].split(":"))))}
 assert len(raw)==rec["size"] and hashlib.sha256(raw).hexdigest()==rec["chunk_sha256"]
 assert data[label+"-terminal.json"]==raw+b"\n"
 assert M.original_terminal_bytes(label,data,current)==raw
 rows.append(dict(name=label+"-whole-authoritative-transport",accepted=True,actual_bytes=pin(raw),observed_local_copy=pin(data[label+"-terminal.json"]),extra_local_bytes_hex="0a",original_version=rec["version"]))
 for field,value in (("path",rec["path"]+"x"),("offset",1),("eof",False),("next_offset",len(raw)-1),("size",len(raw)+1),("chunk_sha256","0"*64),("version",rec["version"]+"0"),("data_base64","!")):
  changed=copy.deepcopy(rec);changed[field]=value
  d=dict(data);d[transport]=json.dumps(changed).encode()
  reject(label+"-"+field,lambda d=d:M.original_terminal_bytes(label,d,current))
 d=dict(data);d[label+"-terminal.json"]=raw
 reject(label+"-erase-observed-LF",lambda d=d:M.original_terminal_bytes(label,d,current))
for label in ("first-after","second-after"):
 assert M.original_terminal_bytes(label,data,{})==data[label+"-terminal.json"]
 rows.append(dict(name=label+"-whole-original-copy-unchanged",accepted=True,bytes=pin(data[label+"-terminal.json"])))
assert len(rows)==22 and sum(x["accepted"] for x in rows)==4
report=dict(schema="heptatorch.pair633f.archive-v2.exact-transport-controls.v1",status="PASS_WHOLE_SOURCE_INVERSE_AND_ORIGINAL_TRANSPORT_CONTROLS",basis=pin(old),candidate=pin(new),whole_inverse_exact=True,whole_forward_exact=True,changed_definitions=["main"],added_definitions=["original_terminal_bytes"],unchanged_complete_definitions=sorted(set(od)-{"main"}),positive=4,negative=18,rows=rows,original633f_executed=False,new_archive_executed=False)
out=HERE/"transport-controls-report.json"
out.write_bytes((json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=report["status"],positive=4,negative=18,report=pin(out.read_bytes()))))
