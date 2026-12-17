import base64,gzip,hashlib,importlib.util,json,re,stat,sys,time,zipfile
from pathlib import Path
D=Path("/tmp/HeptaTorch-current-saved3125-transport-v1");R=D/"repository";S=D/"sources"
R.mkdir();S.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def loadmod(p,n):
 q=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);return m
def put(p,b):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
files=json.loads((D/"producer-files.json").read_bytes())
for f in files:put(R/f["path"],f["content"].encode())
A=Path("/workspace/scratch/d5c0a953b5f8/current-source-convergence-v1")
archives=[
 ("HeptaTorch_Unified3112_CompleteCold_r111_v1.zip",34125680,"5d4b04105948b9f24810274ffbc5eb3cb643d29776e04a92cb9ba263c064cc77",
  [("unified3112-source/aggregate.hepta","3112",10173445,"2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17")]),
 ("HeptaTorch_Unified3061_Complete_Cold_Primary_v1.zip",19872080,"8f725d96f9864d538ca7f8aa15e649888e5009cf46dcae6fc05aa860cbd1b9e3",
  [("cold3061/build/aggregate.hepta","3061",10020515,"c141ca5a04e48b3e8cafdaefbb32b7dca699d319b05fa136c5f4ba4161f53393"),
   ("inputs/000/aggregate.hepta","2812",9219023,"768bf8f6e6c88e9be4d520dd11cd3f6aa0e2d548b41877d1ab216335a6e89a7b"),
   ("inputs/048/aggregate.hepta","3056",9998305,"7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397")])]
observed=[]
for name,size,sha,members in archives:
 p=A/name
 with p.open("rb") as f:assert p.stat().st_size==size and hashlib.file_digest(f,"sha256").hexdigest()==sha
 with zipfile.ZipFile(p) as z:
  for member,label,n,h in members:
   raw=z.read(member);assert pin(raw)==dict(bytes=n,sha256=h)
   put(S/(label+".hepta"),raw);observed.append(dict(archive=name,member=member,source=label,**pin(raw)))
g=loadmod(R/"tools/current_runtime/f64_elementary_chain3118_v1/compose.py","restore3118")
t=time.monotonic();raw,report=g.compose(S/"3112.hepta")
assert pin(raw)==dict(bytes=10198862,sha256="2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d")
put(S/"3118.hepta",raw);put(D/"3118-source-admission.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
g=loadmod(R/"tools/current_runtime/current_saved3125_v1/compose.py","restore3125final")
raw,report=g.compose(S/"3118.hepta",S/"3061.hepta",S/"2812.hepta",S/"3112.hepta")
assert pin(raw)==dict(bytes=10237090,sha256="16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5")
put(S/"3125.hepta",raw);put(D/"3125-source-admission.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
pattern=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
base=(S/"3056.hepta").read_bytes();base_rows=list(pattern.finditer(base));base_map={m[1].decode():m[0] for m in base_rows}
assert len(base_map)==len(base_rows)==len(re.findall(rb"^fn ",base,re.M))==3056
targets=[]
for label in ("3112","3118","3061","2812","3125"):
 raw=(S/(label+".hepta")).read_bytes();rows=list(pattern.finditer(raw))
 assert len(rows)==len({r[1] for r in rows})==int(label)==len(re.findall(rb"^fn ",raw,re.M))
 segments=[];at=0;copied=0;literal=0
 for m in rows:
  if m.start()>at:segments.append(dict(literal=raw[at:m.start()].decode()))
  name=m[1].decode()
  if base_map.get(name)==m[0]:
   segments.append(dict(base_function=name,**pin(m[0])));copied+=1
  else:segments.append(dict(literal=m[0].decode()));literal+=1
  at=m.end()
 if at<len(raw):segments.append(dict(literal=raw[at:].decode()))
 restored=b"".join(base_map[x["base_function"]] if "base_function" in x else x["literal"].encode() for x in segments)
 assert restored==raw
 targets.append(dict(path=label+".hepta",functions=int(label),**pin(raw),segments=segments,whole_equal_base_functions=copied,literal_functions=literal))
packet=dict(schema="heptatorch.current-saved3125.whole-function-lossless-transfer.v1",base=dict(path="/tmp/HeptaTorch-unified3056-native-v1/build/aggregate.hepta",functions=3056,**pin(base)),targets=targets,files=[dict(path=f["path"],content=f["content"],**pin(f["content"].encode())) for f in files],provenance=observed)
packet_raw=(json.dumps(packet,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode();packed=gzip.compress(packet_raw,compresslevel=9,mtime=0)
put(D/"whole-function-transfer.json.gz",packed)
summary=dict(status="PASS_COMPLETE_CURRENT3125_FINAL_SOURCE_AND_LOSSLESS_TRANSPORT_ONLY",elapsed_seconds=time.monotonic()-t,source=pin((S/"3125.hepta").read_bytes()),packed=pin(packed),unpacked=pin(packet_raw),files=len(files),targets=[{k:v for k,v in x.items() if k!="segments"} for x in targets],reports={name:pin((D/name).read_bytes()) for name in ("3118-source-admission.json","3125-source-admission.json")},native_executed=False,Torch_executed=False)
put(D/"transport-check.json",(json.dumps(summary,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(summary),flush=True)
