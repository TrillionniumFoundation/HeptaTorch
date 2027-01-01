#!/usr/bin/env python3
"""Install only preverified local wheels into a new site and hash every resulting file and RECORD."""
import base64,csv,email.parser,hashlib,io,json,os,platform,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def fp(p):
 a=p.stat();h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 z=p.stat();assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 return{"bytes":n,"sha256":h.hexdigest()}
def identity(p):
 s=p.stat();return{"device":s.st_dev,"inode":s.st_ino,"size":s.st_size,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns}
started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);resource.setrlimit(resource.RLIMIT_CPU,(120,120));signal.alarm(180);os.nice(19-os.nice(0))
body=(ROOT/"FIXED_WHEEL_INPUTS.json").read_bytes();assert pin(body)=={"bytes":17085,"sha256":"9ebdc7bff88d7870a4898b1bc70c3f8c88a14a9a9f70b9d5e605326a7ce899bf"};plan=json.loads(body);wheels=[]
for row in plan["wheels"]:
 p=ROOT/"wheels"/row["file"];assert fp(p)=={"bytes":row["bytes"],"sha256":row["sha256"]};wheels.append(str(p))
site=ROOT/"site";assert not site.exists()
args=[sys.executable,"-m","pip","install","--disable-pip-version-check","--no-cache-dir","--no-index","--no-deps","--no-compile","--target",str(site),"--report",str(ROOT/"PIP_INSTALL_REPORT.json")]+wheels
env=dict(os.environ);env.update(PYTHONDONTWRITEBYTECODE="1",PYTHONNOUSERSITE="1",PIP_CONFIG_FILE="/dev/null",PIP_NO_INDEX="1")
proc=subprocess.Popen(args,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
try:stdout,stderr=proc.communicate(timeout=120)
except BaseException:
 os.killpg(proc.pid,signal.SIGKILL);stdout,stderr=proc.communicate(timeout=10)
 (ROOT/"INSTALL.stdout").write_bytes(stdout);(ROOT/"INSTALL.stderr").write_bytes(stderr);raise
(ROOT/"INSTALL.stdout").write_bytes(stdout);(ROOT/"INSTALL.stderr").write_bytes(stderr);assert proc.returncode==0,(proc.returncode,stderr.decode(errors="replace")[-2000:])
try:os.killpg(proc.pid,0)
except ProcessLookupError:group_absent=True
else:raise AssertionError("installer process group still exists")
paths={}
for p in sorted(site.rglob("*")):
 assert not p.is_symlink(),str(p)
 if p.is_file():paths[p.relative_to(site).as_posix()]=p
allfiles={name:fp(p) for name,p in paths.items()};distributions=[];expected=dict(plan["versions"]);record_members=set()
for record in sorted(site.glob("*.dist-info/RECORD")):
 metadata=(record.parent/"METADATA").read_bytes();m=email.parser.BytesParser().parsebytes(metadata);name=m["Name"].lower().replace("_","-");version=m["Version"]
 assert name in expected and expected.pop(name)==version
 checked=0;unsigned=[];relocations=[];seen=set()
 for rel,digest,length in csv.reader(io.StringIO(record.read_text())):
  assert rel not in seen;seen.add(rel);actual=rel
  if rel.startswith("../../bin/") or rel.startswith("../../share/"):
   actual=rel[6:];relocations.append({"record_path":rel,"actual_target_path":actual})
  p=site/actual;assert p.resolve().is_relative_to(site.resolve()) and actual in paths,(name,rel)
  record_members.add(actual)
  if digest:
   alg,h=digest.split("=",1);assert alg=="sha256"
   assert base64.urlsafe_b64encode(bytes.fromhex(allfiles[actual]["sha256"])).decode().rstrip("=")==h
   assert allfiles[actual]["bytes"]==int(length);checked+=1
  else:
   assert p==record and length=="",rel;unsigned.append(actual)
 distributions.append({"name":name,"version":version,"verified_RECORD_files":checked,"unsigned_RECORD_files":unsigned,"target_script_relocations":relocations})
assert not expected and len(distributions)==10
assert record_members==set(paths),(sorted(set(paths)-record_members)[:20],sorted(record_members-set(paths))[:20])
pip=json.loads((ROOT/"PIP_INSTALL_REPORT.json").read_bytes());assert len(pip["install"])==10
for row in pip["install"]:
 name=row["metadata"]["name"].lower().replace("_","-");w=next(w for w in plan["wheels"] if w["name"]==name)
 assert row["metadata"]["version"]==w["version"] and row["download_info"]["archive_info"]["hashes"]["sha256"]==w["sha256"]
report={"schema":"heptatorch.new-reference.complete-installed-site.v1","status":"PASS_COMPLETE_NEW_SITE_ALL_FILES_AND_ALL_RECORDS","site":str(site),"site_identity":identity(site),"old_site_or_inode_identity_inherited":False,"wheel_input_manifest":pin(body),"dependency_wheels_pinned_before_install":True,"all_files":allfiles,"file_count":len(allfiles),"file_bytes":sum(x["bytes"] for x in allfiles.values()),"distributions":distributions,"pip_install_report":fp(ROOT/"PIP_INSTALL_REPORT.json"),"pip":{"argv":args,"returncode":proc.returncode,"stdout":pin(stdout),"stderr":pin(stderr),"wait_returned":True,"stdout_pipe_eof":True,"stderr_pipe_eof":True,"session_group_absent":group_absent},"python":sys.version,"platform":platform.platform(),"program":fp(Path(__file__)),"wall_seconds":time.monotonic()-started,"CPU_seconds":time.process_time()-cpu,"resource_limit_readback_is_not_hard_enforcement_proof":True,"cgroup_or_native_qualification":False}
raw=enc(report);(ROOT/"INSTALLED_SITE_MANIFEST.json").write_bytes(raw)
summary={k:v for k,v in report.items() if k!="all_files"};summary["manifest"]=pin(raw);(ROOT/"INSTALL_SUMMARY.json").write_bytes(enc(summary));signal.alarm(0)
print(json.dumps({"status":report["status"],"files":len(allfiles),"file_bytes":report["file_bytes"],"manifest":pin(raw),"summary":pin(enc(summary)),"pip_report":report["pip_install_report"],"wall_seconds":report["wall_seconds"]}),flush=True)
