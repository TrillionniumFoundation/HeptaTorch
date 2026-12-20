import base64,gzip,hashlib,json,os,re,stat,sys,tarfile
from pathlib import Path
ROOT=Path("/var/tmp/HeptaTorch-peer-unary-error-prefix-source-v2")
BASE=Path("/var/tmp/HeptaTorch-f64-unary-seven-compat-v1/successor-v3/actual-v1")
SOURCE=BASE/"candidate/tools/current_runtime/source/runtime.hepta"
OWNERS=SOURCE.parent/"units/owners.hepta"
BUILD=BASE/"native-first/build.json"
def enc(v):return (json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
def pin(p):
 s=p.stat();b=p.read_bytes();t=p.stat()
 a=[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
 assert a==[t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns]
 return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=stat.S_IMODE(s.st_mode),physical=a)
ROOT.mkdir(parents=True,exist_ok=False)
inputs={str(p):pin(p) for p in (SOURCE,OWNERS,BUILD)}
assert inputs[str(SOURCE)]["sha256"]=="049e3e2570bd6379335be80c2a37f70291e920fe01f5afe9b643c829707b05d1"
assert inputs[str(BUILD)]["sha256"]=="63852cbc4e2244ec49f1718f118be0dd7845d4c8b4965642a09c1b103caf5796"
text=SOURCE.read_text();functions={}
for m in re.finditer(r"^fn ([A-Za-z0-9_]+)\(",text,re.M):
 start=m.start();end=text.index("\nend\n",start)+5;name=m.group(1);assert name not in functions
 functions[name]=text[start:end]
required=["backward_command","scanad3845_previous_backward_command","ranknf64suffix_previous_backward_command",
"ranknmmad3128_previous_backward_command","view_previous_backward_command","backward_execute",
"halfmmad2962_previous_backward_execute","unifiedhalf2876_previous_backward_execute","f64ad_backward",
"f64binaryad_previous_f64ad_backward","f64clonejoin_previous_backward","f64ad_previous_backward_execute",
"scanad3845_selected","ranknf64suffix_chain","ranknmmad3128_selected","halfmmad2962_selected",
"unifiedhalf2876_selected","f64binaryad_node_valid","f64clonejoin_copy_valid","f64ad_chain_check",
"f64ad_node_valid","f64ad_seed","f64ad_accumulate","f64binaryad_retain","graph_saved_check",
"f64mixed3128_linear_step","f64ad_step","f64partial2850_check","to_view_refresh",
"native_targeted_grad_error_single_request","native_targeted_grad_error_clear_reply",
"native_targeted_grad_commit_error","native_targeted_grad_command","native_targeted_grad_error_dispose",
"halfgraph2914_previous_unary","f64ad_compute","terror","reply_error","entry"]
assert all(name in functions for name in required),[name for name in required if name not in functions]
calls={name:re.findall(r'"function":"([^"]+)"',body) for name,body in functions.items()}
names=set(required)
for name in ["f64ad_chain_check","f64ad_node_valid","f64partial2850_check","to_view_refresh",
             "f64binaryad_node_valid","f64clonejoin_copy_valid","ranknf64suffix_chain"]:
 names.update(c for c in calls[name] if c in functions)
frontier=["backward_command"]
while frontier:
 target=frontier.pop()
 for caller,callees in calls.items():
  if target in callees and caller not in names and ("command" in caller or "entry" in caller):
   names.add(caller);frontier.append(caller)
bodydir=ROOT/"bodies";bodydir.mkdir()
rows=[]
for name in sorted(names):
 body=functions[name];b=body.encode();(bodydir/(name+".hepta")).write_bytes(b)
 rows.append(dict(name=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
     calls=re.findall(r'"function":"([^"]+)"',body)))
(ROOT/"owners.hepta").write_bytes(OWNERS.read_bytes());(ROOT/"build.json").write_bytes(BUILD.read_bytes())
delta=[]
for p in sorted((BASE/"delta").rglob("*")):
 if p.is_file() and p.suffix==".hepta":delta.append(dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
report=dict(schema="heptatorch.peer.unary-error-prefix.source-capture.v1",status="PASS_SOURCE_CAPTURE_ONLY",
 source=inputs[str(SOURCE)],owners=inputs[str(OWNERS)],build=inputs[str(BUILD)],
 functions=len(functions),selected=rows,delta_bodies=delta,native_executed=False,torch_executed=False,
 source33_qualified=False,source_inputs_before=inputs,source_inputs_after={str(p):pin(p) for p in (SOURCE,OWNERS,BUILD)})
assert report["source_inputs_before"]==report["source_inputs_after"]
(ROOT/"index.json").write_bytes(enc(report));(ROOT/"capture.executed.py").write_text(sys.stdin.read())
files=[p for p in sorted(ROOT.rglob("*")) if p.is_file()]
members=[dict(relative=p.relative_to(ROOT).as_posix(),**pin(p)) for p in files]
E=ROOT/"export-v1";E.mkdir();archive=E/"originals.tar.gz"
with archive.open("xb") as out:
 with gzip.GzipFile(fileobj=out,mode="wb",mtime=0,filename="",compresslevel=6) as gz:
  with tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as tar:
   for row in members:
    info=tarfile.TarInfo(row["relative"]);info.size=row["bytes"];info.mode=row["mode"];info.mtime=0
    with Path(row["path"]).open("rb") as f:tar.addfile(info,f)
(E/"members.json").write_bytes(enc(dict(files=members,count=len(members),logical_bytes=sum(r["bytes"] for r in members))))
parts=[]
with archive.open("rb") as f:
 offset=0
 while b:=f.read(48000):
  name="part-"+str(len(parts)).zfill(5)+".b64";data=base64.b64encode(b)+b"\n";(E/name).write_bytes(data)
  parts.append(dict(file=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),decoded_bytes=len(b),decoded_sha256=hashlib.sha256(b).hexdigest(),offset=offset));offset+=len(b)
(E/"manifest.json").write_bytes(enc(dict(archive=pin(archive),members=pin(E/"members.json"),parts=parts,member_count=len(members),logical_bytes=sum(r["bytes"] for r in members),index=pin(ROOT/"index.json"))))
print(json.dumps(dict(status=report["status"],selected=len(rows),index=pin(ROOT/"index.json"),manifest=pin(E/"manifest.json"))),flush=True)
