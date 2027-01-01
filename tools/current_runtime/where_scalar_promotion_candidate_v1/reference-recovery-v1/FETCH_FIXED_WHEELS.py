#!/usr/bin/env python3
"""Recover a new, explicitly version-pinned PyTorch CPU reference site; fetch phase only."""
import email.parser,hashlib,json,os,platform,resource,signal,subprocess,sys,time,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
URL="https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl"
TORCH={"bytes":209530490,"sha256":"0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"}
DEPS={"filelock":"4.6.1","fsspec":"2026.9.0","Jinja2":"3.1.6","MarkupSafe":"3.0.3","mpmath":"1.3.0","networkx":"3.7","setuptools":"78.1.0","sympy":"1.14.0","typing_extensions":"4.16.0"}
def enc(o):return (json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def filepin(p):
 h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 return {"bytes":n,"sha256":h.hexdigest()}
started=time.monotonic();resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);resource.setrlimit(resource.RLIMIT_CPU,(120,120));signal.alarm(300);os.nice(19-os.nice(0))
assert sys.version_info[:2]==(3,12) and platform.system()=="Linux" and platform.machine()=="x86_64"
wheels=ROOT/"wheels";wheels.mkdir(exist_ok=False)
target=wheels/"torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl"
with urllib.request.urlopen(URL,timeout=60) as response,target.open("xb") as out:
 status=response.status;final_url=response.url
 assert status==200
 while b:=response.read(1048576):out.write(b)
assert filepin(target)==TORCH
args=[sys.executable,"-m","pip","download","--disable-pip-version-check","--no-cache-dir","--only-binary=:all:","--no-deps","--dest",str(wheels)]+[k+"=="+v for k,v in DEPS.items()]
proc=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
try:stdout,stderr=proc.communicate(timeout=180)
except BaseException:
 os.killpg(proc.pid,signal.SIGKILL);stdout,stderr=proc.communicate(timeout=10)
 (ROOT/"FETCH.pip.stdout").write_bytes(stdout);(ROOT/"FETCH.pip.stderr").write_bytes(stderr)
 raise
(ROOT/"FETCH.pip.stdout").write_bytes(stdout);(ROOT/"FETCH.pip.stderr").write_bytes(stderr)
assert proc.returncode==0,(proc.returncode,stderr.decode(errors="replace")[-2000:])
expected={k.lower().replace("_","-"):v for k,v in DEPS.items()};expected["torch"]="2.15.0+cpu";rows=[]
for p in sorted(wheels.glob("*.whl")):
 with zipfile.ZipFile(p) as z:
  names=z.namelist();assert len(names)==len(set(names));meta=[n for n in names if n.endswith(".dist-info/METADATA")];assert len(meta)==1
  body=z.read(meta[0]);m=email.parser.BytesParser().parsebytes(body);name=m["Name"].lower().replace("_","-");version=m["Version"]
  assert name in expected and expected.pop(name)==version,(name,version)
  if name=="torch":assert pin(body)["sha256"]=="8bbf94c86c3be6cf586385861d476b78cb66d19b67fef49ece4f7d68ca428cc3"
  rows.append({"name":name,"version":version,"file":p.name,**filepin(p),"metadata":pin(body),"requires_dist":m.get_all("Requires-Dist",[])})
assert not expected and len(rows)==10
report={"schema":"heptatorch.new-reference.fixed-wheel-inputs.v1","status":"PASS_NEW10_INPUT_WHEELS_FIXED_BEFORE_INSTALL","new_site_identity":True,"old_site_or_inode_inherited":False,"torch_url":URL,"torch_final_url":final_url,"torch_predownload_pin":TORCH,"dependencies":DEPS,"dependency_body_hashes_established_in_this_fetch_before_install":True,"original_dependency_body_identity_claimed":False,"wheels":rows,"pip":{"argv":args,"returncode":proc.returncode,"stdout":pin(stdout),"stderr":pin(stderr),"wait_returned":True,"stdout_pipe_eof":True,"stderr_pipe_eof":True},"wall_seconds":time.monotonic()-started,"program":filepin(Path(__file__)),"cgroup_or_native_qualification":False}
(ROOT/"FIXED_WHEEL_INPUTS.json").write_bytes(enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"manifest":filepin(ROOT/"FIXED_WHEEL_INPUTS.json"),"wall_seconds":report["wall_seconds"]}),flush=True)
