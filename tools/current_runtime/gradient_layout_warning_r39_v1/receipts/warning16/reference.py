#!/usr/bin/env python3
"""Independent bounded Torch capture; strict original pip-receipt gate is explicitly not claimed."""
import argparse,hashlib,importlib.metadata,importlib.util,json,os,stat,sys,traceback,fcntl,contextlib,io,subprocess
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def line(x):return(json.dumps(x,sort_keys=True,allow_nan=False)+"\n").encode()
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
def physical(s):return{k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,expected=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"regular input "+str(p));raw=p.read_bytes();t=p.lstat();need(physical(s)==physical(t),"stable full read")
 r={"path":str(p),"bytes":len(raw),"sha256":sha(raw),"physical":physical(t)}
 if expected:need(r["bytes"]==expected["bytes"]and r["sha256"]==expected["sha256"],"complete fixed bytes "+str(p))
 return raw,r
def main():
 p=argparse.ArgumentParser();p.add_argument("--plan",type=Path,required=True);p.add_argument("--observer",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.no_site,"actual isolated Torch process")
 a.output.mkdir(parents=True,exist_ok=False);lock=open("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock","a");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 before={};raw,record=read(a.plan,{"bytes": 9212, "sha256": "5fb6c07c827351e56d9457abb55261e5bd3c7abc2a5157aed4a3f1d80af77dd8"});before[record["path"]]=record;cases=json.loads(raw);need(len(cases)==16,"frozen exact public case count")
 raw,record=read(a.observer,{"bytes": 3590, "sha256": "273f308b5c151161195ad160e0fcbfdf3de8389c58c038e1b981da443bcc7350"});before[record["path"]]=record
 prefix=Path("/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1");raw,record=read(prefix/"complete-official-installed-members.json",{"bytes":3162732,"sha256":"e4bc12aebab86923dc4226cce46e22101e52fbb86133271e17f6312ab6ac2fd9"});before[record["path"]]=record;original=json.loads(raw);members=original["installed_members"]
 need(len(members)==12567 and original["installed_count"]==12567 and original["installed_bytes"]==751277549,"complete known restoration manifest")
 site=prefix/"oracle/lib/python3.12/site-packages";installed={}
 for name,expected in sorted(members.items()):
  _,r=read(site/name,expected);need(stat.S_IMODE(int(r["physical"]["st_mode"]))==expected["mode"],"original installed mode");installed[name]=r
 need(sum(x["bytes"]for x in installed.values())==751277549,"complete installed byte count");put(a.output/"installed-before.json",js(installed))
 _,r=read(Path(__file__));before[r["path"]]=r
 worker=Path(__file__).with_name("worker.py");_,r=read(worker,{'bytes': 2690, 'sha256': '7d4bb085d163b98300eee44cf2635861cbc963372f27891aa0bca82ff46819a3'});before[r["path"]]=r
 _,r=read(Path(sys.executable).resolve());before[r["path"]]=r
 for k in("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):os.environ[k]="1"
 os.environ["ATEN_CPU_CAPABILITY"]="avx2"
 captured_out,captured_err=io.StringIO(),io.StringIO()
 with contextlib.redirect_stdout(captured_out),contextlib.redirect_stderr(captured_err):
  import torch
 put(a.output/"torch-import.stdout",captured_out.getvalue().encode());put(a.output/"torch-import.stderr",captured_err.getvalue().encode())
 need(captured_out.getvalue()==captured_err.getvalue()=="","clean actual Torch import")
 torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.manual_seed(1729);torch.backends.mkldnn.enabled=False;torch.use_deterministic_algorithms(True)
 need(torch.__version__=="2.15.0+cpu"and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","actual fixed installed Torch wheel version and git")
 need(Path(torch.__file__).resolve()==site/"torch/__init__.py","actual imported fixed installation")
 need(torch.backends.cpu.get_cpu_capability()=="AVX2","frozen AVX2 CPU capability")
 distribution=importlib.metadata.distribution("torch");dist=Path(distribution._path).resolve();need(dist==site/"torch-2.15.0+cpu.dist-info","actual fixed distribution")
 for name in("METADATA","WHEEL","RECORD","direct_url.json","INSTALLER","REQUESTED"):
  raw,r=read(dist/name);before[r["path"]]=r;put(a.output/"distribution"/name,raw)
 direct=json.loads((dist/"direct_url.json").read_bytes());need(direct["url"]=="https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl"and direct["archive_info"]["hashes"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3","actual original direct URL and wheel hash")
 process={"pid":str(os.getpid()),"cwd":str(Path.cwd()),"argv":list(sys.orig_argv),"sys_executable":sys.executable,"sys_prefix":sys.prefix,"sys_base_prefix":sys.base_prefix,"python_version":sys.version,"environment":{k:os.environ.get(k)for k in("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","ATEN_CPU_CAPABILITY")}}
 put(a.output/"actual-process.json",js(process));put(a.output/"before.maps",Path("/proc/self/maps").read_bytes());put(a.output/"inputs-before.json",js(before))
 spec=importlib.util.spec_from_file_location("frozen_public_memory_format",a.observer);observer=importlib.util.module_from_spec(spec);spec.loader.exec_module(observer);rows=[]
 try:
  with(a.output/"case-results.jsonl").open("xb")as f:
   for index,case in enumerate(cases):
    child_out=a.output/"cases"/case["id"];child_out.parent.mkdir(parents=True,exist_ok=True)
    request={"argv":[sys.executable,"-I","-B",str(worker),"--mode","torch","--plan",str(a.plan),"--observer",str(a.observer),"--index",str(index),"--output",str(child_out)],"cwd":str(a.output),"env":{"PATH":"","PYTHONDONTWRITEBYTECODE":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","ATEN_CPU_CAPABILITY":"avx2"},"timeout_seconds":90}
    put(child_out.parent/(case["id"]+".request.json"),js(request))
    child=subprocess.run(request["argv"],capture_output=True,cwd=request["cwd"],env=request["env"],timeout=request["timeout_seconds"])
    put(child_out.parent/(case["id"]+".stdout.bin"),child.stdout);put(child_out.parent/(case["id"]+".stderr.bin"),child.stderr)
    terminal={"exit_code":child.returncode,"stdout_eof":True,"stderr_eof":True,"stdout_bytes":len(child.stdout),"stdout_sha256":sha(child.stdout),"stderr_bytes":len(child.stderr),"stderr_sha256":sha(child.stderr)}
    put(child_out.parent/(case["id"]+".terminal.json"),js(terminal));need(child.returncode==0 and not child.stderr,"actual child Torch zero and clean streams")
    row=json.loads(child.stdout);need(row["semantic"]["case_id"]==case["id"],"fixed child case identity");f.write(line(row));f.flush();rows.append(row)
    if index%200==0:print(json.dumps({"completed":index+1,"mode":"Torch","cases":16}),flush=True)
  after={}
  for name,old in installed.items():
   _,r=read(site/name,old);need(r==old,"complete installed bytes and nine physical fields unchanged");after[name]=r
  put(a.output/"installed-after.json",js(after))
  final={}
  for path,old in before.items():
   _,r=read(path,old);need(r==old,"complete reference inputs and nine fields unchanged");final[path]=r
  put(a.output/"inputs-after.json",js(final));put(a.output/"after.maps",Path("/proc/self/maps").read_bytes())
  report={"schema":"heptatorch.gradient-layout-warning16.actual-Torch-capture.r39.v1","status":"COMPLETE_BOUNDED_TORCH_CAPTURE_STRICT_PIP_RECEIPT_NOT_YET_ADMITTED","cases":len(rows),"torch_version":torch.__version__,"torch_git":torch.version.git_version,"source_audit_upstream_git":"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","cpu_capability":torch.backends.cpu.get_cpu_capability(),"installed_members":12567,"installed_bytes":751277549,"actual_installed_full_bytes_and_nine_fields_unchanged":True,"installation_observation_is_new":True,"manifest_basis":"Pinned existing complete-official-installed-members.json; independently re-read every actual installed member before and after this execution","original_eleven_check_gate_executed":False,"original_pip_install_receipt_admitted":False,"official_wheel_archive_read_this_run":False,"production_oracle_qualified":False,"no_old_qualification_transferred":True,"native_executed":False,"case_results":read(a.output/"case-results.jsonl")[1],"observer":before[str(a.observer)],"plan":before[str(a.plan)],"process":process,"all_expected_observations_from_actual_Torch":True}
  put(a.output/"report.json",js(report));print(json.dumps({k:report[k]for k in("status","cases","torch_version","torch_git","installed_members","installed_bytes")}),flush=True)
 except BaseException:
  put(a.output/"failure.json",js({"status":"FAIL","completed":len(rows),"traceback":traceback.format_exc()}));raise
if __name__=="__main__":main()
