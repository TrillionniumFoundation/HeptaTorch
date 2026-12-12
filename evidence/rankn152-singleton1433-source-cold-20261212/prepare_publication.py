#!/usr/bin/env python3
"""Archive complete1433 source/cold/history; no compiler, native, Torch or product gate execution."""
from pathlib import Path
import ast,base64,hashlib,io,json,lzma,os,re,stat,sys,tarfile,time,types,zlib
CONFIG=json.loads(r'''{"B":"/home/qq/heptatorch-work/20261210-96be4b2d","C":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs","T":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime","R":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch","output":"/home/qq/heptatorch-work/20261210-96be4b2d/publication-singleton1433-source-cold-complete-v1","prefix":"evidence/rankn152-singleton1433-source-cold-20261212","candidate_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_copy1433_v1","source_root":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/source-v1","cold_output":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/own-cold-recovery-v3","cold_partition":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/partition-recovery-v3","cold_build":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/native-build-recovery-v3","source_sha256":"87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685","source_report_sha256":"97eb6dd1aa50334a769902f4043011c660742abdee6ae4c8736edc71497b3ddb","contract_sha256":"a2663013cdbf989192d90376e708be27364b1de411d614d7c043ff1cdefa994a","source_job":"1a269faab71-10ced-e634","source_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/source-v1/actual-authority-raw-v1.json","bytes":9532,"sha256":"8af4f34ffda0a1d65681a9d0eebbd90f6f514b0dd15694e408ec2e1df62f8ca1"},"cold_intent":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-recovery-intent-v3.json","bytes":9775,"sha256":"b20c437797b82fa286022f6fdab6997a468b333441fd235e7d38937a1bf149d3"},"unknown_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-v1-launch-unknown-retirement-authority.json","bytes":5008,"sha256":"7078addce6332173e980e9df4ae46d4f2ac0e5d7ea151d85dec6a0f4510fd5f2"},"failed_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/own-cold-recovery-v2/actual-authority-raw-v1.json","bytes":11273,"sha256":"26470d0f277e0723943b78ca66261456b37c9fd67acabf833ad575d1b85ea919"},"failed_report":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/own-cold-recovery-v2/failure.json","bytes":2185,"sha256":"fd5d9b5fd59d6c9b1b4c1b08cd49ca7e0d8eefd165fd4c6bdecc77e4549f7cd4"},"roots":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_copy1433_v1","role":"production","expected_files":12},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/source-v1","role":"complete_source"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/cold-controller-source-v1","role":"first_controller_source"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/cold-controller-recovery-source-v2","role":"recovery_controller_source_v2"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/cold-controller-path-projection-source-v3","role":"path_projection_source_v3"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/own-cold-recovery-v2","role":"original_failed_recovery_v2"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/partition-recovery-v2","role":"original_actual_partition_v2"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/own-cold-recovery-v3","role":"actual_cold_recovery_v3"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/partition-recovery-v3","role":"actual_partition_v3"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/native-build-recovery-v3","role":"actual_build_v3"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/scope-singleton1433-composition-review-v2","role":"independent_composition_review"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/scope-singleton1433-word-closure-v1","role":"independent_word_closure_review"}],"extra":[{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton-copy1433-integration-source-payload-v1.json","bytes":66368,"sha256":"d8c3a957568c60fbfab2e76e4db51bf268614106bbd8f71157d59cde643bcca3"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn152-singleton1433-complete-composition-source-v1.py","bytes":10514,"sha256":"4ee98fe8ff14a8fc901cf179385eaf824e2905be9446cf28c74c102b26849fd7"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-intent-v1.json","bytes":6939,"sha256":"a29898ef1868f124af786d27fcecb8805665847406f56a816c2d8a7d414eb398"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-v1.py","bytes":15694,"sha256":"b4fa4a3e8b4f21571d1e3ad4db556656b5932638fbdf1d4f8c474be8d65a3b83"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-v1-derivation.json","bytes":42589,"sha256":"fea9d9f064d67e6f8619b532dbb2de0ca4654a9d565c1f148a30daf4c5d20eba"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-v1-launch-unknown-retirement-authority.json","bytes":5008,"sha256":"7078addce6332173e980e9df4ae46d4f2ac0e5d7ea151d85dec6a0f4510fd5f2"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-recovery-v2.py","bytes":15721,"sha256":"0ebcaf1a704df8ce31ca3b5e0874ea898c4d6ed344afaa92bdafe8d8d73b64c2"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-recovery-v2-derivation.json","bytes":36042,"sha256":"e8b3924dcb978463cdbe83a18adf0dcb69ea5ab1ed95b33c749bf0093f2e8d2d"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-recovery-intent-v2.json","bytes":8177,"sha256":"f827a749fc87cd4a728d4d827ce25556be4f90f62669e492e4cd258c767cf287"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/check-rankn152-singleton1433-own-cold-recovery-source-v2.py","bytes":10857,"sha256":"fc1c0c63d48dbd6b00dfbda49eacac4cda1dd18a82d66d99b43d212514a02b5a"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-recovery-v2-actual-launch.json","bytes":3212,"sha256":"50432c0c27aea84f990dc46ba7db915914e5c54cc45ca965097dc7e853724e04"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-recovery-v3.py","bytes":18032,"sha256":"70e1c6c07bf816c39d45a9c93ae821d92eefe92f1a76057829864f035fd746d8"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-recovery-v3-derivation.json","bytes":47554,"sha256":"60d6f7b12a228d1e1968911061ef6f60a82faada7d8381ba59f6d3d1579b26c7"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-recovery-intent-v3.json","bytes":9775,"sha256":"b20c437797b82fa286022f6fdab6997a468b333441fd235e7d38937a1bf149d3"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/check-rankn152-singleton1433-portable-path-projection-source-v3.py","bytes":14561,"sha256":"0ada3b7fe67fcd7684b7712bb7b412afd9dcbd515260cce874c687c2a5d0e683"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1433-own-cold-v1.json","bytes":3507,"sha256":"4af9119660fc5e239101c4b256c2f42a205df2aa079636f79ce2c0078686f53e"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1433-own-cold-explicit-recovery-v2.json","bytes":3261,"sha256":"c048fcbf321acc083b71d2956ddc267d9c9dbb5d3be8b31eefdbbff3405f6016"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/check-rankn152-singleton1433-own-cold-controller-source-v1.py","bytes":5802,"sha256":"55d67ed479b41814f5b91323d1ecea43513134dd532a90992ffa79b3cd2e70b8"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1433-own-cold-path-recovery-v3.json","bytes":3956,"sha256":"4ae5c075eb196362ad628b7c85a8541ffb7fe2e7b396b1820baf39bf10d80a27"},{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1433-own-cold-recovery-v3-actual-launch.json","bytes":3225,"sha256":"f5f37ef5331b890a83d79a806761c47525597506d36fe4f86b2329f3fda47a6e"}],"captured_input_inventories":["/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/source-v1/input-inventory.json","/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/cold-controller-source-v1/input-inventory.json","/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/cold-controller-recovery-source-v2/input-inventory.json","/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/cold-controller-path-projection-source-v3/input-inventory.json","/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/own-cold-recovery-v3/input-inventory.json"],"restorer":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1433-source-cold-complete-evidence-v1.py","bytes":3189,"sha256":"ae2c64c93ff24f5993b8e8201cff60aeb6ade1ca11bcfeb744a3c40d240878cb"},"restorer_derivation":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/restore-singleton1433-source-cold-complete-evidence-v1-derivation.json","bytes":7546,"sha256":"0ba6206b0bff86a429f8d925a40a35ea8112f19c13f0241b08b2b2673b91f7a5"},"generator_derivation_path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-singleton1433-source-cold-complete-publication-v1-derivation.json","cold_job":"1a26a471bba-10ced-ee11","cold_report_sha256":"0e5e853022659497941e045e8ed5426b4421ec9b6f5c60559f8b713d53106d12","build_sha256":"4d7e44d78c7a12df32cfae3df4c62a2be8aeb9878503bb3cc7e126198945ccea","native_sha256":"d0d3186aa178d03c45b9f89425ae5dcb4cf7e2bbb9e010f5d10e1700773c2817","cold_authority":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1433-draft-v1/own-cold-recovery-v3/actual-authority-raw-v1.json","bytes":26446,"sha256":"75579883b89d083d0c07bb5cccf331b39328c6e80823e10fef60675848f30eda"},"root_v3_approval":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/root-reviewed-singleton1433-own-cold-path-recovery-v3.json","bytes":3956,"sha256":"4ae5c075eb196362ad628b7c85a8541ffb7fe2e7b396b1820baf39bf10d80a27"}}''')
B=Path(CONFIG["B"]);R=Path(CONFIG["R"]);T=Path(CONFIG["T"]);C=Path(CONFIG["C"]);P=Path(CONFIG["output"]);PREFIX=CONFIG["prefix"];CAS=P/"cas";PAYLOAD=P/"payload"
WATCH={};INCLUDED={};EXTERNAL={};ROOTS=[];PAYLOAD_MAP={}
def need(v,m):
 if not v:raise AssertionError(m)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def gitsha(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def metadata(st):return(st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink)

def whole(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and not path.is_symlink()and a.st_nlink==1,"single-link regular original "+str(path))
 sh=hashlib.sha256();count=0
 with path.open("rb")as stream:
  for chunk in iter(lambda:stream.read(1048576),b""):count+=len(chunk);sh.update(chunk)
 b=path.lstat();need(metadata(a)==metadata(b)and count==a.st_size and(pin is None or sh.hexdigest()==pin),"whole stable original "+str(path))
 row=dict(original_path=str(path),bytes=count,sha256=sh.hexdigest(),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in WATCH or WATCH[str(path)]==row,"stable repeated original");WATCH[str(path)]=row;return row

def read(path,pin=None):
 row=whole(path,pin);data=Path(path).read_bytes();need(len(data)==row["bytes"]and sha(data)==row["sha256"],"complete bound input");return data

def write(path,raw,mode=0o644):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:stream.write(raw)
 path.chmod(mode)

def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def dump(path,value):write(path,encoded(value))

def add(path,pin=None,included=True,reason=None):
 row=whole(path,pin)
 if included:
  key=row["sha256"];target=CAS/key
  if not target.exists():
   with Path(path).open("rb")as src,target.open("xb")as dst:
    for chunk in iter(lambda:src.read(1048576),b""):dst.write(chunk)
   need(target.stat().st_size==row["bytes"]and sha(target.read_bytes())==key,"whole CAS copy")
  INCLUDED[str(path)]=row
 else:
  EXTERNAL[str(path)]={**row,"reason":reason}
 return row

def tool(result):
 need(result["isError"]is False,"original successful H tool")
 values=[x["text"]for x in result["content"]if x["type"]=="text"];need(len(values)==1,"complete raw H text")
 return json.loads(values[0])

def emit(rel,raw,origin=None):
 need(rel not in PAYLOAD_MAP and not rel.startswith("/")and".."not in Path(rel).parts,"unique safe publication path")
 dest=PAYLOAD/rel;write(dest,raw)
 row=dict(path=rel,mode="100644",type="blob",bytes=len(raw),sha256=sha(raw),git_sha1=gitsha(raw),source=str(dest),original=origin)
 try:raw.decode("utf8");row["encoding"]="utf8"
 except UnicodeDecodeError:row["encoding"]="binary"
 PAYLOAD_MAP[rel]=row;return row

def original_payload(path,rel):
 row=INCLUDED[str(path)];return emit(rel,read(path,row["sha256"]),dict(path=str(path),mode=row["mode"],sha256=row["sha256"]))

def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.posix_spawn","resource.prlimit","resource.setrlimit"):raise RuntimeError("publication cannot execute product")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("no Torch")

def confirm_history():
 unknown=json.loads(read(CONFIG["unknown_authority"]["path"],CONFIG["unknown_authority"]["sha256"]));retired=tool(unknown["retirement"])
 need(retired["job_id"]=="1a26a223f1e-10ced-ea55"and retired["historical_execution_outcome"]=="unknown"and retired["future_original_launch_fenced"]is True and retired["retirement_publication_confirmed"]is True and retired["current_process_quiescence_verified"]is False and retired["original_request_must_not_be_replayed"]is True,"original unknown is fenced, not historical nonexecution")
 failed=json.loads(read(CONFIG["failed_authority"]["path"],CONFIG["failed_authority"]["sha256"]));st=tool(failed["terminal"]);out=tool(failed["output"]);la=tool(failed["launch"])
 need(st["job_id"]==out["job_id"]==la["job"]["id"]=="1a26a324e59-10ced-ec3d"and st["state"]=="failed"and st["exit_code"]==1 and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True and st["timed_out"]is False and st["cancelled"]is False,"original failed attempt remains actual FAIL")
 need(st["at_unix_ms"]-la["job"]["created_unix_ms"]==2158 and failed["request"]["timeout_seconds"]==3600,"actual original elapsed and unchanged budget")
 for name in("stdout","stderr"):
  row=out[name];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)and row["eof"]is True and row["text"]==raw.decode(),"whole original failed H stream")
  need(st["log_bytes"][name]["seen"]==st["log_bytes"][name]["stored"]==len(raw)and st["log_synced"][name]is True and st["log_truncated"][name]is False and st["log_errors"][name]is None,"all failed output bytes durable")
 need(out["stdout"]["size"]==1057 and out["stderr"]["size"]==1046 and "fresh full partition equals actually sealed SOURCE manifest"in out["stderr"]["text"],"exact retained manifest-domain failure")
 f=json.loads(read(CONFIG["failed_report"]["path"],CONFIG["failed_report"]["sha256"]))
 need(f["status"]=="FAIL"and f["stage"]=="complete-partition"and len(f["processes"])==1 and f["processes"][0]["label"]=="complete-partition"and f["processes"][0]["exit_code"]==0,"failed before actual compiler")
 return dict(unknown_job=retired["job_id"],historical_outcome=retired["historical_execution_outcome"],fence_sha256=retired["fence_sha256"],failed_job=st["job_id"],failed_exit_code=1,actual_prior_milliseconds=2158,ceil_debit_seconds=3)
def confirm_success_authority(row,job,report):
 value=json.loads(read(row["path"],row["sha256"]));st=tool(value["terminal"]);out=tool(value["output"]);la=tool(value["launch"])
 need(st["job_id"]==out["job_id"]==la["job"]["id"]==job and st["state"]=="succeeded"and st["exit_code"]==0 and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True and st["cancelled"]is False and st["timed_out"]is False,"actual complete successful source/cold job")
 for name in("stdout","stderr"):
  x=out[name];raw=bytes.fromhex(x["bytes_hex"])
  need(x["offset"]==0 and x["next_offset"]==x["size"]==len(raw)and x["eof"]is True and raw.decode()==x["text"],"complete original H stream")
  need(st["log_bytes"][name]["seen"]==st["log_bytes"][name]["stored"]==len(raw)and st["log_synced"][name]is True and st["log_truncated"][name]is False and st["log_errors"][name]is None,"whole durable H bytes")
 need(out["stderr"]["size"]==0 and json.loads(out["stdout"]["text"].splitlines()[-1])==report,"whole emitted report equals physical report")
 return value
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated publication interpreter")
 sys.addaudithook(deny);P.mkdir(parents=True,exist_ok=False);CAS.mkdir();PAYLOAD.mkdir();started=time.monotonic()
 Q=Path(CONFIG["candidate_directory"]);S=Path(CONFIG["source_root"]);O=Path(CONFIG["cold_output"]);PD=Path(CONFIG["cold_partition"]);D=Path(CONFIG["cold_build"])
 history=confirm_history()
 source_report=json.loads(read(S/"report.json",CONFIG["source_report_sha256"]));cold_report=json.loads(read(O/"report.json",CONFIG["cold_report_sha256"]));build=json.loads(read(D/"build.json",CONFIG["build_sha256"]))
 source_authority=confirm_success_authority(CONFIG["source_authority"],CONFIG["source_job"],source_report)
 cold_authority=confirm_success_authority(CONFIG["cold_authority"],CONFIG["cold_job"],cold_report)
 intent=json.loads(read(CONFIG["cold_intent"]["path"],CONFIG["cold_intent"]["sha256"]))
 need(cold_authority["request"]==intent["request"]and intent["request"]["timeout_seconds"]==3597 and intent["request"]["cpu_quota_percent"]==200 and intent["request"]["memory_max_bytes"]==4294967296,"actual approved complete cold request")
 need(source_report["source_sha256"]==cold_report["source_sha256"]==build["source_sha256"]==CONFIG["source_sha256"]and source_report["functions"]==cold_report["functions"]==build["functions"]==1433,"same complete1433 candidate")
 need(cold_report["status"]=="PASS_SINGLETON_COPY1433_COMPLETE_SOURCE_AND_OWN_COLD_ONLY"and build["status"]=="PASS_NATIVE_BUILD_ONLY"and cold_report["compiler_and_linker_processes"]==len(build["processes"])==28 and len(build["units"])==27,"all27 compiler and link processes")
 need(build["objects_reused"]is False and build["all_inputs_unchanged"]is True and build["link_exit"]==0 and build["native_sha256"]==cold_report["native_sha256"]==CONFIG["native_sha256"],"own fresh build only")
 for r in build["processes"]:need(r["started"]is True and r["exit_code"]==0 and r["stderr_bytes"]==0 and r["stdout_EOF"]is True and r["stderr_EOF"]is True,"every full compile/link terminal")
 need(cold_report["original_outer_budget_seconds"]==3600 and cold_report["prior_actual_attempt_debit_seconds"]==3 and cold_report["remaining_outer_budget_seconds"]==3597,"same aggregate budget with actual failed attempt debit")
 for key in("native_image_executed","Torch_executed","HIA_model_executed","original1411_qualification_transferred","original1431_qualification_transferred"):need(cold_report[key]is False,"no behavior transfer "+key)
 need(cold_report["original128MiB_performance_pending_for_this_candidate"]is True,"new image resource behavior still pending")
 for spec in CONFIG["roots"]:
  root=Path(spec["path"]);census=[]
  for path in sorted(root.rglob("*")):
   st=path.lstat()
   if stat.S_ISDIR(st.st_mode):continue
   need(stat.S_ISREG(st.st_mode)and not path.is_symlink(),"only full regular captured tree")
   census.append(str(path.relative_to(root)));add(path)
  if "expected_files"in spec:need(len(census)==spec["expected_files"],"whole frozen source census")
  ROOTS.append(dict(root=str(root),role=spec["role"],complete_regular_file_census=census))
 for row in CONFIG["extra"]:need(add(row["path"],row["sha256"])["bytes"]==row["bytes"],"all pinned control/history records")
 input_maps=[]
 for path in CONFIG["captured_input_inventories"]:
  inventory=json.loads(read(path))
  if set(inventory)=={"checker","controller"}:maps=list(inventory.values())
  elif set(inventory)=={"explicit_recovery","original_complete_admission"}:maps=list(inventory.values())
  else:maps=[inventory]
  for mapping in maps:
   for name,row in mapping.items():
    need(name.startswith("/")and isinstance(row,dict)and"sha256"in row and"bytes"in row,"complete physical input record")
    added=add(name,row["sha256"]);need(added["bytes"]==row["bytes"]and("mode"not in row or row["mode"]==added["mode"]),"captured whole input bytes/mode")
  input_maps.append(dict(path=path,sha256=sha(read(path)),entries=sum(len(x)for x in maps)))
 for name,row in build["inputs"].items():need(add(name,row["sha256"])["bytes"]==row["bytes"],"all actual cold tool/source inputs")
 contract=json.loads(read(Q/"source-contract.json",CONFIG["contract_sha256"]))
 need(build["limits"]==source_report["fixed_limits"]==contract["unit_limits"],"all fixed compiler, object, link and stack limits unchanged")
 need({str(x.relative_to(Q))for x in Q.rglob("*")if x.is_file()}==set(contract["local_inputs"])|{"source-contract.json"}and len(contract["local_inputs"])+1==12,"full frozen12 production files")
 for name,pin in contract["local_inputs"].items():read(Q/name,pin)
 source=read(S/"aggregate.hepta",CONFIG["source_sha256"]);need(source==read(PD/"runtime.hepta",CONFIG["source_sha256"])==read(D/"runtime.hepta",CONFIG["source_sha256"]),"complete source through actual partition and build")
 manifest=json.loads(read(PD/"manifest.json",cold_report["manifest_sha256"]));sealed=json.loads(read(S/"partition/manifest.json",cold_report["source_manifest_sha256"]))
 projected=json.loads(json.dumps(manifest))
 for row in projected["units"]:
  need(row["path"]=="units/"+row["name"]+".hepta","explicit fixed portable prefix");row["path"]=row["path"][6:]
 need(projected==sealed and encoded(projected)==read(S/"partition/manifest.json"),"full original manifest inverse")
 for sr,fr,unit in zip(sealed["units"],manifest["units"],build["units"]):
  need(sr["name"]==fr["name"]==unit["name"]and sr["sha256"]==fr["sha256"]==unit["source_sha256"],"whole unit order/name/source")
  raw=read(S/"partition"/sr["path"],sr["sha256"]);need(raw==read(PD/fr["path"],fr["sha256"])==read(D/(unit["name"]+".hepta"),unit["source_sha256"]),"all27 source files byte-identical")
  obj=read(D/(unit["name"]+".o"),unit["object_sha256"]);need(len(obj)==unit["object_bytes"],"all27 full actual objects")
 image=read(D/"heptatorch",CONFIG["native_sha256"]);need(len(image)==build["native_bytes"]==cold_report["native_bytes"],"complete actual cold ELF")
 add(CONFIG["restorer"]["path"],CONFIG["restorer"]["sha256"]);add(CONFIG["restorer_derivation"]["path"],CONFIG["restorer_derivation"]["sha256"]);add(Path(__file__))
 restorer_derivation=json.loads(read(CONFIG["restorer_derivation"]["path"],CONFIG["restorer_derivation"]["sha256"]));old_restore=read(restorer_derivation["before_path"],restorer_derivation["before_sha256"]);new_restore=read(CONFIG["restorer"]["path"],CONFIG["restorer"]["sha256"])
 need(old_restore==restorer_derivation["before"].encode()and new_restore==restorer_derivation["after"].encode()and len(restorer_derivation["edits"])==1,"complete original restore module")
 edit=restorer_derivation["edits"][0];need(old_restore.count(edit["before"].encode())==1 and old_restore.replace(edit["before"].encode(),edit["after"].encode())==new_restore and new_restore.replace(edit["after"].encode(),edit["before"].encode())==old_restore,"whole one-schema restorer inverse")
 add(restorer_derivation["before_path"],restorer_derivation["before_sha256"])
 generator=json.loads(read(CONFIG["generator_derivation_path"]));old_generator=read(generator["before_path"],generator["before_sha256"]);this_generator=read(Path(__file__))
 need(old_generator==generator["before"].encode()and this_generator==generator["after"].encode()and sha(this_generator)==generator["after_sha256"],"complete old/new publication modules")
 def functions(raw):
  lines=raw.decode().splitlines(keepends=True)
  return{node.name:"".join(lines[node.lineno-1:node.end_lineno]).encode()for node in ast.parse(raw).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}
 previous_functions=functions(old_generator);current_functions=functions(this_generator)
 need(len(generator["unchanged_complete_helpers"])==14 and all(previous_functions[name]==current_functions[name]for name in generator["unchanged_complete_helpers"]),"all14 original complete CAS/bytes/modes/audit helpers")
 add(generator["before_path"],generator["before_sha256"]);add(CONFIG["generator_derivation_path"])
 catalog=dict(schema="heptatorch.singleton1433-source-cold-complete-catalog.v1",included=[INCLUDED[k]for k in sorted(INCLUDED)],external=[],complete_roots=ROOTS,captured_input_inventories=input_maps,scope="All named1433 source/cold outputs, actual bound physical inputs and explicit unknown/failure/recovery history. This is not all ancestor numeric qualification evidence.",source_job=CONFIG["source_job"],cold_job=CONFIG["cold_job"],original_unknown_job="1a26a223f1e-10ced-ea55",failed_partition_job="1a26a324e59-10ced-ec3d",native_behavior_qualified=False)
 catalog_raw=encoded(catalog);write(P/"catalog.json",catalog_raw)
 archive=P/"complete-source-cold-evidence.cas.tar.xz"
 with tarfile.open(archive,"w:xz",preset=6,format=tarfile.PAX_FORMAT)as tf:
  for source_file in sorted(CAS.iterdir()):
   info=tarfile.TarInfo("cas/"+source_file.name);info.size=source_file.stat().st_size;info.mode=0o444;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
   with source_file.open("rb")as stream:tf.addfile(info,stream)
 module=types.ModuleType("singleton1433_complete_restorer");module.__file__=CONFIG["restorer"]["path"];exec(compile(new_restore,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 restored=module.restore(archive,P/"catalog.json",P/"roundtrip",sha(catalog_raw))
 for row in catalog["included"]:
  target=P/"roundtrip"/module.safe_original(row["original_path"])
  need(target.read_bytes()==read(row["original_path"],row["sha256"])and stat.S_IMODE(target.stat().st_mode)==row["mode"],"every restored full original and mode")
 for root in ROOTS:need(sorted(str(x.relative_to(root["root"]))for x in Path(root["root"]).rglob("*")if x.is_file())==sorted(root["complete_regular_file_census"]),"complete original tree census unchanged")
 for path in sorted(Q.rglob("*")):
  if path.is_file():original_payload(path,str(path.relative_to(R)))
 direct_controls={row["path"]for row in CONFIG["extra"]}
 direct_controls|={path for path in INCLUDED if Path(path).parent==C and"1433"in Path(path).name and Path(path).name.startswith(("prepare-","check-","run-","root-reviewed-"))and Path(path)!=Path(__file__)}
 for path in sorted(direct_controls):original_payload(Path(path),PREFIX+"/control/"+Path(path).name)
 for root in ROOTS:
  if root["root"]==str(Q):continue
  base=Path(root["root"])
  for rel in root["complete_regular_file_census"]:
   path=base/rel
   if len(Path(rel).parts)==1 and path.suffix in(".json",".jsonl",".stdout",".stderr")and INCLUDED[str(path)]["bytes"]<=65536:
    original_payload(path,PREFIX+"/results/"+root["role"]+"/"+rel)
 emit(PREFIX+"/restore_complete.py",new_restore)
 original_payload(Path(CONFIG["generator_derivation_path"]),PREFIX+"/publication-generator-derivation.json")
 original_payload(Path(CONFIG["restorer_derivation"]["path"]),PREFIX+"/restore-derivation.json")
 emit(PREFIX+"/catalog.json",catalog_raw);dump(P/"restore-report.json",restored);emit(PREFIX+"/restore-report.json",encoded(restored))
 archive_raw=archive.read_bytes();parts=[]
 for ordinal,offset in enumerate(range(0,len(archive_raw),9000000)):
  row=emit(PREFIX+"/archive/complete-source-cold-evidence.cas.tar.xz.part-%04d"%ordinal,archive_raw[offset:offset+9000000]);parts.append({k:row[k]for k in("path","bytes","sha256","git_sha1")})
 scope=dict(status="SOURCE_AND_BUILD_ONLY",source_sha256=CONFIG["source_sha256"],source_functions=1433,parent_functions=1431,source_job=CONFIG["source_job"],cold_job=CONFIG["cold_job"],native_sha256=CONFIG["native_sha256"],complete_parent1431_inverse=True,complete_original1411_source_projection=True,unchanged_parent_functions=1430,production_files=12,compiler_objects=27,link_processes=1,all_objects_ELF_and_tools_complete=True,original_unknown_job="1a26a223f1e-10ced-ea55",original_historical_execution_outcome="unknown",original_future_launch_fenced=True,failed_partition_job="1a26a324e59-10ced-ec3d",old_failure_retained=True,original_outer_seconds=3600,prior_actual_debit_seconds=3,remaining_outer_seconds=3597,per_tool_seconds=120,native_behavior_qualified=False,original1411_role7_qualification_transferred=False,original1431_cumsum_qualification_transferred=False,canonical800_changed=False)
 emit(PREFIX+"/scope.json",encoded(scope))
 emit(PREFIX+"/README.md",("# Singleton-copy1433: source and own cold build\n\nThis package contains all12 complete new production files, the full1433 aggregate and1431 inverse, exact1411 component projection, all27 actual source units and compiled objects, complete linked ELF, fixed tools and every catalogued source/cold physical input. The CAS archive restores all included bytes and original modes.\n\nThe first launch ea55 remains historically unknown and future-fenced. The next attempt ec3d failed before compilation at a flat versus units/ path comparison. Its original full H streams, source, manifest and failure remain unchanged. The independent successor verifies a complete27-entry path bijection, every unit byte and full manifest inverse; it debits the actual2158ms prior attempt upward to3 seconds from the approved3600-second recovery budget; the originalea55 history remains unknown. Tool deadlines remain120 seconds.\n\nThe resulting image has only been compiled and linked. No image behavior,128MiB request,full reduction matrix,prior1411 role7 or1431 cumsum result is transferred to1433. Default800 is unchanged.\n\nConcatenate archive parts in manifest order and run restore_complete.py with --archive, --catalog, --output and the catalog SHA256. Restore writes only a fresh output directory. The catalog covers the named source/cold/history roots and captured input closure, not every ancestor numerical test record.\n").encode())
 original_payload(Path(__file__),PREFIX+"/prepare_publication.py")
 for path,row in list(WATCH.items()):need(whole(path,row["sha256"])==row,"all originals unchanged at close")
 tree=[];inline=[];binary=[];payload=[]
 for rel,row in sorted(PAYLOAD_MAP.items()):
  raw=(PAYLOAD/rel).read_bytes();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and gitsha(raw)==row["git_sha1"],"all complete payload bytes")
  payload.append(row)
  if row["encoding"]=="utf8":
   entry=dict(path=rel,mode=row["mode"],type="blob",content=raw.decode("utf8"));inline.append(entry)
  else:
   entry=dict(path=rel,mode=row["mode"],type="blob",sha=row["git_sha1"])
   binary.append(dict(ordinal=len(binary),path=rel,source=str(PAYLOAD/rel),bytes=len(raw),sha256=row["sha256"],git_sha1=row["git_sha1"]))
  tree.append(entry)
 manifest=dict(schema="heptatorch.singleton1433-source-and-own-cold-publication.v1",status="PASS_COMPLETE_SOURCE_COLD_HISTORY_RESTORE_AND_PAYLOAD",prefix=PREFIX,scope=scope,source_files=12,payload_files=len(payload),payload_bytes=sum(x["bytes"]for x in payload),payload=payload,archive=dict(format="tar.xz-cas",sha256=sha(archive_raw),bytes=len(archive_raw),parts=parts),catalog=dict(path=PREFIX+"/catalog.json",bytes=len(catalog_raw),sha256=sha(catalog_raw)),included_originals=len(INCLUDED),included_original_bytes=sum(x["bytes"]for x in INCLUDED.values()),external_originals=0,restore=restored,all12_production_sources_direct=True,all27_objects_and_linked_image_archived=True,all_captured_source_cold_inputs_archived=True,history=history,all_ancestor_numeric_evidence_claimed=False)
 dump(P/"publication-manifest.json",manifest);dump(P/"tree-entries.json",tree);dump(P/"inline-entries.json",inline);dump(P/"binary-entries.json",binary)
 # Base64 transports are immutable views of already verified payloads, not repackaged evidence.
 for obj in binary:
  raw=Path(obj["source"]).read_bytes();root=P/"binary-transport"/("object-%04d"%obj["ordinal"]);root.mkdir(parents=True)
  chunks=[]
  for i,offset in enumerate(range(0,len(raw),45000)):
   part=raw[offset:offset+45000];data=base64.b64encode(part);path=root/("chunk-%04d.b64"%i);write(path,data)
   chunks.append(dict(index=i,path=str(path),offset=offset,decoded_bytes=len(part),decoded_sha256=sha(part),bytes=len(data),sha256=sha(data)))
  dump(root/"index.json",dict(schema="heptatorch.immutable-binary-transport.v1",object=obj,chunks=chunks,chunk_decoded_bytes=45000))
 bundle=dict(manifest=manifest,tree_entries=tree,inline_entries=inline,binary_entries=binary)
 bundle_raw=(json.dumps(bundle,sort_keys=True,separators=(",",":"),ensure_ascii=True)+"\n").encode();compressed=zlib.compress(bundle_raw,9)
 need(zlib.decompress(compressed)==bundle_raw and json.loads(zlib.decompress(compressed))==bundle,"whole metadata transport roundtrip")
 write(P/"metadata-bundle.json",bundle_raw);write(P/"metadata-bundle.json.zlib",compressed)
 transport=P/"metadata-transport";transport.mkdir();chunks=[]
 for i,offset in enumerate(range(0,len(compressed),45000)):
  part=compressed[offset:offset+45000];data=base64.b64encode(part);path=transport/("chunk-%04d.b64"%i);write(path,data)
  chunks.append(dict(index=i,path=str(path),offset=offset,decoded_bytes=len(part),decoded_sha256=sha(part),bytes=len(data),sha256=sha(data)))
 index=dict(schema="heptatorch.zlib-text-transport.v1",raw_path=str(P/"metadata-bundle.json"),raw_bytes=len(bundle_raw),raw_sha256=sha(bundle_raw),compressed_path=str(P/"metadata-bundle.json.zlib"),compressed_bytes=len(compressed),compressed_sha256=sha(compressed),algorithm="zlib9",chunk_decoded_bytes=45000,chunks=chunks)
 dump(transport/"index.json",index)
 report=dict(status="PASS_SINGLETON1433_COMPLETE_SOURCE_COLD_HISTORY_PACKAGE",source_sha256=CONFIG["source_sha256"],native_sha256=CONFIG["native_sha256"],source_job=CONFIG["source_job"],cold_job=CONFIG["cold_job"],production_files=12,payload_files=len(payload),inline_files=len(inline),binary_files=len(binary),payload_bytes=sum(x["bytes"]for x in payload),included_originals=len(INCLUDED),included_original_bytes=sum(x["bytes"]for x in INCLUDED.values()),CAS_objects=len({x["sha256"]for x in INCLUDED.values()}),external_originals=0,complete_restore=True,archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),manifest_sha256=sha((P/"publication-manifest.json").read_bytes()),tree_entries_sha256=sha((P/"tree-entries.json").read_bytes()),metadata_index=str(transport/"index.json"),metadata_index_sha256=sha((transport/"index.json").read_bytes()),metadata_chunks=len(chunks),unknown_ea55_retained=True,failed_ec3d_retained=True,prior_debit_seconds=3,remaining_cold_seconds=3597,native_behavior_qualification=False,native_Torch_compiler_or_gate_executed_by_packager=False,seconds=time.monotonic()-started)
 dump(P/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  import traceback
  if P.exists()and not(P/"failure.json").exists():dump(P/"failure.json",dict(status="FAIL_PACKAGING_ONLY",traceback=traceback.format_exc(),native_Torch_compiler_or_gate_executed=False))
  raise
