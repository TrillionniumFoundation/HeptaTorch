#!/usr/bin/env python3
"""Run the unchanged frozen forward gate in a restricted local Docker container."""
import argparse,hashlib,io,json,os,re,shutil,subprocess,sys,tarfile,uuid
from pathlib import Path
if not __debug__:raise RuntimeError("isolation refuses optimized Python")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
ORIGINAL_SHA256="ccf88156e7012ced6b1686a4ec9705941c8381156d0ba4ca15341ba35de82022"
INNER=r"""
import hashlib,json,os,runpy,sys
from pathlib import Path
def require(ok,why):
 if not ok:raise RuntimeError(why)
require(__debug__,"unoptimized Python required")
uid=int(sys.argv[1]);host_network=sys.argv[2]
require(uid>0 and os.getuid()==uid and os.geteuid()==uid,"non-root container UID")
network=os.readlink("/proc/self/ns/net")
require(network!=host_network,"independent network namespace")
interfaces=sorted(p.name for p in Path("/sys/class/net").iterdir())
require(interfaces==["lo"],"network must contain loopback only")
status=dict(line.split(":",1) for line in Path("/proc/self/status").read_text().splitlines() if ":" in line)
capabilities={key:status[key].strip() for key in ("CapInh","CapPrm","CapEff","CapBnd","CapAmb")}
require(all(int(value,16)==0 for value in capabilities.values()),"nonzero capabilities")
require(status["NoNewPrivs"].strip()=="1","no-new-privileges missing")
require(status["Seccomp"].strip()=="2","default syscall filter missing")
mounts={}
for line in Path("/proc/self/mountinfo").read_text().splitlines():
 fields=line.split();mounts[fields[4]]=fields[5].split(",")
readonly=[target for target in ("/","/usr","/lib","/lib64","/workspace") if Path(target).exists()]
require(all(target in mounts and "ro" in mounts[target] for target in readonly),"read-only mount missing")
require("/output" in mounts and "rw" in mounts["/output"],"writable output missing")
require(not Path("/home/qq").exists(),"original home is visible")
require(not Path("/var/run/docker.sock").exists(),"Docker socket visible in container")
os.environ.clear();os.environ["PATH"]="/usr/bin"
preflight=dict(status="PASS",uid=os.getuid(),gid=os.getgid(),network_namespace=network,
 host_network_namespace=host_network,interfaces=interfaces,capabilities=capabilities,
 no_new_privileges=True,seccomp_filter=True,original_home_visible=False,docker_socket_visible=False,
 readonly_mounts=readonly,python=sys.executable,python_version=sys.version,
 python_sha256=hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest(),environment=dict(os.environ))
Path("/output/container-preflight.json").write_text(json.dumps(preflight,sort_keys=True,indent=2)+"\n")
runpy.run_path("/workspace/HeptaTorch/tools/current_runtime/logsoftmax_lastdim_nan_f32/isolated_entry.py",run_name="__main__")
"""
def configuration_gate(data,mounts,uid,gid,image):
 h=data["HostConfig"];c=data["Config"]
 need(c["User"]==str(uid)+":"+str(gid) and uid>0,"explicit non-root UID/GID")
 need(c["Image"]==image,"exact locally imported image")
 need(h["NetworkMode"]=="none","no external network")
 need(h["ReadonlyRootfs"] is True and h["Privileged"] is False,"restricted read-only root")
 need(h["CapAdd"] in (None,[]) and {v.upper() for v in h["CapDrop"]}=={"ALL"},"drop all capabilities")
 need(any(v in ("no-new-privileges","no-new-privileges:true","no-new-privileges=true") for v in h["SecurityOpt"]),"no-new-privileges")
 need(not any("unconfined" in v for v in h["SecurityOpt"]),"unconfined security policy refused")
 need(h["PidMode"] in ("",None) and h["IpcMode"]=="private","private process and IPC namespaces")
 need(h.get("Devices") in (None,[]) and h.get("DeviceRequests") in (None,[]),"host devices refused")
 need(h.get("PortBindings") in (None,{}) and c.get("ExposedPorts") in (None,{}),"port mappings refused")
 need(data["Mounts"] and all(m["Type"]=="bind" for m in data["Mounts"]),"unexpected volume type")
 actual={m["Destination"]:(m["Source"],m["RW"]) for m in data["Mounts"]}
 need(len(actual)==len(data["Mounts"]) and actual==mounts,"exact bind mounts and write permissions")
 need(h.get("Tmpfs")=={"/tmp":"rw,nosuid,nodev,size=256m,mode=1777"},"explicit temporary filesystem")
 need(c.get("Env")==["PATH=/usr/bin"],"host environment inheritance refused")
 return True
def empty_rootfs():
 out=io.BytesIO()
 with tarfile.open(fileobj=out,mode="w",format=tarfile.USTAR_FORMAT) as archive:
  for name in ("bin","dev","etc","home","lib","lib64","output","proc","sbin","sys","tmp","usr","var","var/run","workspace"):
   entry=tarfile.TarInfo(name);entry.type=tarfile.DIRTYPE;entry.mode=0o1777 if name=="tmp" else 0o755
   entry.uid=entry.gid=entry.mtime=0;archive.addfile(entry)
 return out.getvalue()
def execute_container(W,O,python):
 uid=os.getuid();gid=os.getgid();need(uid>0,"run controller as a non-root user")
 need(python.startswith("/usr/") and Path(python).is_file(),"Python must be an existing /usr file")
 docker=shutil.which("docker");need(docker is not None,"local Docker CLI required")
 need(Path("/var/run/docker.sock").is_socket(),"local Docker engine socket required")
 base=[docker,"-H","unix:///var/run/docker.sock"]
 journal=O/"container-setup";journal.mkdir()
 audit=dict(status="FAILED",calls=[],configuration_validated=False,container_id=None,image_tag=None)
 def save(): (O/"container-execution.json").write_text(json.dumps(audit,sort_keys=True,indent=2)+"\n")
 def call(args,*,data=None,timeout=60,check=True):
  sequence=len(audit["calls"]);argv=base+args
  row=dict(sequence=sequence,argv=argv,timeout_seconds=timeout)
  audit["calls"].append(row);save()
  try: result=subprocess.run(argv,input=data,capture_output=True,timeout=timeout)
  except subprocess.TimeoutExpired as error:
   stdout=error.stdout or b"";stderr=error.stderr or b""
   row.update(timeout=True,stdout_EOF=False,stderr_EOF=False)
   (journal/(str(sequence)+".stdout")).write_bytes(stdout);(journal/(str(sequence)+".stderr")).write_bytes(stderr)
   row.update(stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),stdout_bytes=len(stdout),stderr_bytes=len(stderr));save()
   raise
  (journal/(str(sequence)+".stdout")).write_bytes(result.stdout)
  (journal/(str(sequence)+".stderr")).write_bytes(result.stderr)
  row.update(returncode=result.returncode,stdout_EOF=True,stderr_EOF=True,
   stdout_sha256=sha(result.stdout),stderr_sha256=sha(result.stderr),
   stdout_bytes=len(result.stdout),stderr_bytes=len(result.stderr));save()
  if check:need(result.returncode==0,"Docker command failed: "+args[0]+": "+result.stderr.decode(errors="replace"))
  return result
 name="heptatorch-frozen-forward-"+uuid.uuid4().hex;tag="heptatorch-frozen-isolation:"+uuid.uuid4().hex
 container=None;imported=False;cleanup_ok=False
 try:
  audit["docker_version"]=json.loads(call(["version","--format","{{json .}}"]).stdout)
  rootfs=empty_rootfs();audit["empty_rootfs_sha256"]=sha(rootfs);audit["empty_rootfs_bytes"]=len(rootfs)
  image=call(["image","import","--platform","linux/amd64","-",tag],data=rootfs).stdout.decode().strip()
  need(re.fullmatch(r"sha256:[0-9a-f]{64}",image) is not None,"invalid imported image identity")
  imported=True;audit.update(image_id=image,image_tag=tag);save()
  sources=[("/usr","/usr",True)]
  for path in ("/lib","/lib64"):
   if Path(path).exists():sources.append((str(Path(path).resolve()),path,True))
  sources.extend([(str(W),"/workspace",True),(str(O),"/output",False)])
  mounts={target:(source,not readonly) for source,target,readonly in sources}
  argv=["container","create","--name",name,"--network","none","--ipc","private",
   "--read-only","--cap-drop","ALL","--security-opt","no-new-privileges=true",
   "--user",str(uid)+":"+str(gid),"--env","PATH=/usr/bin",
   "--tmpfs","/tmp:rw,nosuid,nodev,size=256m,mode=1777","--workdir","/output"]
  for source,target,readonly in sources:
   need("," not in source and "\n" not in source,"mount source cannot contain separators")
   argv+=["--mount","type=bind,src="+source+",dst="+target+(",readonly" if readonly else "")]
  argv += [image,python,"-I","-S","-B","-c",INNER,str(uid),os.readlink("/proc/self/ns/net")]
  container=call(argv).stdout.decode().strip()
  need(re.fullmatch(r"[0-9a-f]{64}",container) is not None,"invalid container identity")
  audit["container_id"]=container
  inspected=json.loads(call(["container","inspect",container]).stdout)[0]
  configuration_gate(inspected,mounts,uid,gid,image)
  audit.update(configuration_validated=True,configuration=inspected);save()
  started=call(["container","start","--attach",container],timeout=600,check=False)
  state=json.loads(call(["container","inspect",container]).stdout)[0]["State"]
  audit.update(terminal_state=state,docker_attach_returncode=started.returncode);save()
  need(state["Status"]=="exited" and not state["Running"] and not state["OOMKilled"] and not state["Error"],"actual container exit not established")
  need(started.returncode==state["ExitCode"],"Docker attach and container exit disagree")
  audit["preflight"]=json.loads((O/"container-preflight.json").read_bytes()) if (O/"container-preflight.json").is_file() else None
  result=subprocess.CompletedProcess(base+["container","start","--attach",container],state["ExitCode"],started.stdout,started.stderr)
  audit["status"]="COMPLETED";save()
 finally:
  cleanup=[]
  if container is not None:
   cleaned=call(["container","rm","--force",container],check=False)
   cleanup.append(dict(kind="owned_container",id=container,returncode=cleaned.returncode))
  if imported:
   cleaned=call(["image","rm",tag],check=False)
   cleanup.append(dict(kind="owned_image_tag",tag=tag,returncode=cleaned.returncode))
  audit["cleanup"]=cleanup;cleanup_ok=bool(cleanup) and all(r["returncode"]==0 for r in cleanup);audit["cleanup_ok"]=cleanup_ok;save()
 need(cleanup_ok,"owned temporary container/image cleanup failed")
 need(audit["preflight"] is not None and audit["preflight"]["status"]=="PASS","actual isolation preflight missing")
 return result,audit
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--workspace",required=True,type=Path);p.add_argument("--output",required=True,type=Path);p.add_argument("--python",default="/usr/bin/python3.12")
 a=p.parse_args();W=a.workspace.resolve();O=a.output.resolve()
 need(W.is_dir() and W!=O and W not in O.parents and O not in W.parents,"separate existing input and new output")
 original=Path(__file__).resolve().parents[1]/"tools/current_runtime/logsoftmax_lastdim_nan_f32/recovery/run_isolated.py"
 old=original.read_bytes();need(sha(old)==ORIGINAL_SHA256,"frozen numerical verifier changed")
 marker=b"\n native="+b"json.loads"
 need(Path(__file__).read_bytes().split(marker,1)[1]==old.split(marker,1)[1],"complete original numerical tail changed")
 O.mkdir(parents=True,exist_ok=False)
 identity=dict(runner_sha256=sha(Path(__file__).read_bytes()),frozen_verifier_sha256=sha(old),complete_numerical_tail_sha256=sha(old.split(marker,1)[1]))
 record=dict(status="FAILED",actual_compilation=False,actual_linking=False,actual_native_execution=False,**identity)
 (O/"report.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
 try:result,audit=execute_container(W,O,a.python)
 except BaseException as error:
  record["error"]=type(error).__name__+": "+str(error)
  (O/"report.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
  raise
 (O/"container.stdout").write_bytes(result.stdout);(O/"container.stderr").write_bytes(result.stderr)
 record=dict(status="FAILED",backend="restricted_local_docker",argv=result.args,returncode=result.returncode,**identity,
  stdout_EOF=True,stderr_EOF=True,stdout_sha256=sha(result.stdout),stderr_sha256=sha(result.stderr),
  stdout_bytes=len(result.stdout),stderr_bytes=len(result.stderr),original_home_mounted=False,
  source_workspace_readonly=True,network="none",non_root_uid=audit["preflight"]["uid"],
  capabilities_dropped=True,no_new_privileges=True,cleanup_ok=audit["cleanup_ok"],
  isolation_record_sha256=sha((O/"container-execution.json").read_bytes()))
 (O/"report.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
 need(result.returncode==0 and not result.stderr,"isolated native qualification failed: "+result.stderr.decode(errors="replace"))
 native=json.loads((O/"native/report.json").read_bytes())
 need(native["source_sha256"]=="d2ec127b50b937c41c3f42617d68d1964d0dc80c18ba69ec0cdc936da72c2c85","fixed complete candidate")
 need(native["candidate_official_exact"]==690 and native["candidate_inherited_controls_exact"]==12 and native["frames_per_image"]==702,"all actual isolated fixtures")
 need(native["images"]["candidate"]["native_sha256"]=="0789823e17d70c0a2551adbb91399f6551f99403a71a0e2fbd28329477f610db","identical rebuilt candidate image")
 need(native["images"]["parent"]["native_sha256"]=="e0aa8467709c1ab25b4f2fa3e73ac8a695f2fbf2f8ac18351b17b42d0bf5ad61","identical rebuilt parent image")
 files=[dict(path=str(path.relative_to(O)),bytes=path.stat().st_size,sha256=sha(path.read_bytes())) for path in sorted((O/"native").rglob("*")) if path.is_file()]
 record.update(status="PASS_NO_ORIGINAL_HOME_NATIVE_REBUILD_690_PLUS_12",actual_compilation=True,actual_linking=True,actual_native_execution=True,official_cases=690,inherited_controls=12,frames_per_image=702,total_frames=1404,candidate_native_sha256=native["images"]["candidate"]["native_sha256"],native_report_sha256=sha((O/"native/report.json").read_bytes()),files=files,full_runtime_qualified=False,autograd_qualified=False,source800_qualified=False)
 (O/"report.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:record[k] for k in ("status","official_cases","inherited_controls","total_frames","candidate_native_sha256")},sort_keys=True),flush=True)
if __name__=="__main__":main()
