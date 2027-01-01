#!/usr/bin/env python3
"""Verify all newly downloaded wheel bodies, root distribution metadata and complete ZIP CRCs."""
import email.parser,hashlib,json,os,resource,signal,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
EXPECTED={"filelock":"4.6.1","fsspec":"2026.9.0","jinja2":"3.1.6","markupsafe":"3.0.3","mpmath":"1.3.0","networkx":"3.7","setuptools":"78.1.0","sympy":"1.14.0","torch":"2.15.0+cpu","typing-extensions":"4.16.0"}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def fp(p):
 h=hashlib.sha256();n=0;a=p.stat()
 with p.open("rb") as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 z=p.stat();assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 return{"bytes":n,"sha256":h.hexdigest()}
started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);resource.setrlimit(resource.RLIMIT_CPU,(120,120));signal.alarm(180);os.nice(19-os.nice(0))
expected=dict(EXPECTED);rows=[]
for p in sorted((ROOT/"wheels").glob("*.whl")):
 with zipfile.ZipFile(p) as z:
  names=z.namelist();assert len(names)==len(set(names))
  meta=[n for n in names if n.count("/")==1 and n.endswith(".dist-info/METADATA")];assert len(meta)==1,(p.name,meta)
  body=z.read(meta[0]);m=email.parser.BytesParser().parsebytes(body);name=m["Name"].lower().replace("_","-");version=m["Version"]
  assert name in expected and expected.pop(name)==version,(name,version)
  wheelpin=fp(p)
  if name=="torch":
   assert wheelpin=={"bytes":209530490,"sha256":"0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"}
   assert pin(body)["sha256"]=="8bbf94c86c3be6cf586385861d476b78cb66d19b67fef49ece4f7d68ca428cc3"
  assert z.testzip() is None
  rows.append({"name":name,"version":version,"file":p.name,**wheelpin,"root_metadata_path":meta[0],"metadata":pin(body),"requires_dist":m.get_all("Requires-Dist",[]),"complete_zip_crc_checked":True,"members":len(names),"decoded_bytes":sum(x.file_size for x in z.infolist())})
assert not expected and len(rows)==10
report={"schema":"heptatorch.new-reference.fixed-wheel-inputs.v2","status":"PASS_ALL10_WHOLE_WHEEL_BODIES_ROOT_METADATA_AND_ALL_ZIP_CRCS","new_site_identity":True,"old_site_or_inode_inherited":False,"torch_url":"https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl","versions":EXPECTED,"wheels":rows,"dependency_body_hashes_established_before_install":True,"original_dependency_body_identity_claimed":False,"fetch_controller":fp(ROOT/"FETCH_FIXED_WHEELS.py"),"fetch_pip_stdout":fp(ROOT/"FETCH.pip.stdout"),"fetch_pip_stderr":fp(ROOT/"FETCH.pip.stderr"),"fetch_v1_failure":{"preserved":True,"phase":"root metadata selection","type":"AssertionError","reason":"first checker counted vendored nested METADATA together with the single root distribution metadata","installation_started_before_fix":False,"wheel_downloads_repeated":False},"wall_seconds":time.monotonic()-started,"CPU_seconds":time.process_time()-cpu,"program":fp(Path(__file__)),"cgroup_or_native_qualification":False}
body=enc(report);(ROOT/"FIXED_WHEEL_INPUTS.json").write_bytes(body);signal.alarm(0);print(json.dumps({"status":report["status"],"report":pin(body),"wall_seconds":report["wall_seconds"],"CPU_seconds":report["CPU_seconds"]}),flush=True)
