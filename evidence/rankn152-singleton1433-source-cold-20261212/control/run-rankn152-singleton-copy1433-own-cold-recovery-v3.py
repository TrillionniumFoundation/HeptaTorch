#!/usr/bin/env python3
"""One isolated1433 complete cold build; actual composition source, no inherited behavior qualification."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
PURE=B/"native-activation-oracle-v1/python-base/bin/python3.12"
Q=T/"rankn_i64_dims_singleton_copy1433_v1";S=B/"rankn152-singleton-copy1433-draft-v1/source-v1"
BASE=B/"rankn152-singleton-copy1433-draft-v1";O=BASE/"own-cold-recovery-v3";PD=BASE/"partition-recovery-v3";D=BASE/"native-build-recovery-v3"
SOURCE="87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685"
PARENT="64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a"
PROJECT_SHA="4bbc52e15c5cf0796c1da7eadcccd04a053c3df643393a7a8d977169d7fe34e7"
CONTRACT_SHA="a2663013cdbf989192d90376e708be27364b1de411d614d7c043ff1cdefa994a"
SOURCE_REPORT_SHA="97eb6dd1aa50334a769902f4043011c660742abdee6ae4c8736edc71497b3ddb"
SOURCE_AUTHORITY_SHA="8af4f34ffda0a1d65681a9d0eebbd90f6f514b0dd15694e408ec2e1df62f8ca1"
SOURCE_PROOF_SHA="e13c1625d86e0c2a2c41c2bd17ee8bd888eedc435369db60988ac6afed6f4b16"
SOURCE_INVENTORY_SHA="f462010fe7556f98b70fa729b740b4c468ff2a8775e5d23bd1028bb3742815e8"
MANIFEST_SHA="3b50b54e8be3b2318dc0f54545904893275ba1939ee90b3f8b626ae0a7e5fdd8"
SOURCE_JOB="1a269faab71-10ced-e634"
SOURCE_WRAPPER=C/"prepare-rankn152-singleton1433-complete-composition-source-v1.py"
SOURCE_WRAPPER_SHA="4ee98fe8ff14a8fc901cf179385eaf824e2905be9446cf28c74c102b26849fd7"
REVIEW=B/"scope-singleton1433-composition-review-v2/independent-static-review.json"
REVIEW_SHA="dea6e88347e36db9ef6e854ebfe2815bf400b698a55d8ebe6adf60b2db037716"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def meta(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and not path.is_symlink()and a.st_nlink==1,"complete single-link regular input")
 b=path.read_bytes();need(meta(a)==meta(path.lstat())and len(b)==a.st_size and(pin is None or sha(b)==pin),"whole immutable input "+str(path))
 item=dict(bytes=len(b),sha256=sha(b));need(str(path)not in WATCH or WATCH[str(path)]==item,"one input identity");WATCH[str(path)]=item;return b
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(path,data):
 with path.open("xb")as f:f.write(data)
def load(path,pin,name):
 b=read(path,pin);m=type(sys)(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def tool(obj):
 need(obj.get("isError")is False and isinstance(obj["content"],list),"actual successful H tool result")
 texts=[x["text"]for x in obj["content"]if x["type"]=="text"];need(len(texts)==1,"one complete original H JSON text");return json.loads(texts[0])
def authority(path,pin,job,report,keys):
 a=json.loads(read(path,pin));sk,ok,lk,rk=keys
 status=tool(a[sk]);output=tool(a[ok]);launch=tool(a[lk]);request=a[rk]
 need(status["job_id"]==output["job_id"]==launch["job"]["id"]==job,"one actual H job identity")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["terminal_publication_confirmed"]is True
      and status["output_complete"]is True and status["output_durable"]is True and status["cancelled"]is False and status["timed_out"]is False,"actual confirmed successful terminal")
 need(launch["job"]["launch_state"]=="launched"and launch["launch"]["ok"]is True,"real launched workload")
 for name in("stdout","stderr"):
  s=output[name];raw=bytes.fromhex(s["bytes_hex"]);need(s["offset"]==0 and s["next_offset"]==s["size"]==len(raw)and s["eof"]is True and raw.decode()==s["text"],"complete final single-page H stream")
  need(status["log_bytes"][name]["stored"]==status["log_bytes"][name]["seen"]==len(raw)and status["log_synced"][name]is True and status["log_truncated"][name]is False and status["log_errors"][name]is None,"full durable original H bytes")
 need(output["stderr"]["size"]==0 and json.loads(output["stdout"]["text"].splitlines()[-1])==report,"full emitted report equals actual file")
 return request

def source_admission():
 report=json.loads(read(S/"report.json",SOURCE_REPORT_SHA))
 request=authority(S/"actual-authority-raw-v1.json",SOURCE_AUTHORITY_SHA,SOURCE_JOB,report,("terminal","output","launch","request"))
 need(request==dict(host="ai395",executable=str(PURE),args=["-I","-S","-B",str(SOURCE_WRAPPER)],cwd=str(R),env=dict(PYTHONDONTWRITEBYTECODE="1",PYTHONHASHSEED="0"),idempotency_key="native-ops-rankn152-singleton1433-composition-source-v1-20261212",timeout_seconds=600,cpu_quota_percent=200,memory_max_bytes=4294967296),"exact complete actual source request")
 read(SOURCE_WRAPPER,SOURCE_WRAPPER_SHA)
 need(report["status"]=="PASS_SINGLETON1433_COMPLETE_SOURCE_COMPOSITION_INVERSES_AND_PARTITION_ONLY"
      and report["source_sha256"]==SOURCE and report["source_bytes"]==4664521 and report["functions"]==1433
      and report["parent_source_sha256"]==PARENT and report["parent_functions"]==1431
      and report["project_sha256"]==PROJECT_SHA and report["source_contract_sha256"]==CONTRACT_SHA
      and report["source_proof_sha256"]==SOURCE_PROOF_SHA and report["input_inventory_sha256"]==SOURCE_INVENTORY_SHA
      and report["manifest_sha256"]==MANIFEST_SHA and report["partition_units"]==27
      and report["unchanged_parent_functions"]==1430 and report["source_identity_refusals"]==12 and report["source_inputs"]==43,
      "exact actual1433 composition source report")
 for key in("complete1431_inverse","complete1411_projection","all1408_shared_functions_except_outer_dispatcher_byte_equal"):
  need(report[key]is True,"complete source boundary "+key)
 for key in("compiler_executed","native_executed","Torch_executed","native_qualification_transferred"):
  need(report[key]is False,"source-only boundary "+key)
 inventory=json.loads(read(S/"input-inventory.json",SOURCE_INVENTORY_SHA))
 for path,row in inventory.items():
  raw=read(path,row["sha256"])
  need(len(raw)==row["bytes"]and stat.S_IMODE(Path(path).stat().st_mode)==row["mode"],"every captured physical source input and mode")
 controls=json.loads(read(S/"source-controls.json"))
 need(controls["status"]=="PASS_12_COMPLETE_SOURCE_IDENTITY_REFUSALS_ONLY"and controls["semantic_or_native_execution"]is False
      and len(controls["controls"])==12 and len({x["label"]for x in controls["controls"]})==12
      and all(x["refused"]is True for x in controls["controls"]),"twelve actual source refusals retained without rerun")
 project=load(Q/"project.py",PROJECT_SHA,"singleton1433_cold_project")
 contract=json.loads(read(Q/"source-contract.json",CONTRACT_SHA))
 need(contract["source_sha256"]==SOURCE and contract["functions"]==1433 and contract["parent_source_sha256"]==PARENT
      and contract["native_qualification_transferred"]is False and contract["units_planned"]==27,"actual1433 contract")
 need({str(p.relative_to(Q))for p in Q.rglob("*")if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"complete frozen12 file candidate census")
 for name,pin in contract["local_inputs"].items():read(Q/name,pin)
 candidate=read(S/"aggregate.hepta",SOURCE);sealed=json.loads(read(S/"source-proof.json",SOURCE_PROOF_SHA));proof=project.verify_source(candidate,read)
 need(proof==sealed and len(proof["inputs"])==43 and proof["complete_parent_inverse"]is True and proof["complete_original1411_projection"]is True
      and proof["unchanged_parent_functions"]==1430 and proof["native_qualification_transferred"]is False
      and project.sha(project.recover_previous(candidate,read))==PARENT,"fresh complete1431 inverse and exact whole1411 source projection")
 parent_proof=json.loads(read(S/"parent-proof.json"))
 need(parent_proof["whole_parent_inverse_sha256"]==PARENT and parent_proof["all_inputs_reexecuted_by_parent_composer"]is False
      and parent_proof["parent_contract"]["source_sha256"]==PARENT,"explicit parent ancestry boundary")
 manifest=json.loads(read(S/"partition/manifest.json",MANIFEST_SHA))
 need(manifest["runtime"]["sha256"]==SOURCE and manifest["runtime"]["functions"]==1433 and len(manifest["units"])==27,"actual fixed complete source partition")
 read(S/"partition"/manifest["runtime"]["path"],SOURCE)
 for row in manifest["units"]:read(S/"partition"/row["path"],row["sha256"])
 review=json.loads(read(REVIEW,REVIEW_SHA))
 need(review["schema"]=="heptatorch.scope-independent-singleton1433-review.v1"
      and review["status"]=="NO_BLOCKER_FOUND_IN_REVIEWED_STATIC_COMPOSITION_DOMAIN"
      and review["candidate"]==dict(source_sha256=SOURCE,functions=1433,project_sha256=PROJECT_SHA,contract_sha256=CONTRACT_SHA)
      and review["production_files_modified"]is False and review["native_qualification_transferred"]is False
      and review["HIA_model_executed"]is False and review["compiler_executed"]is False and review["native_executed"]is False,
      "independent static review is source-only")
 for row in review["complete_files_read"]:need(len(read(row["path"],row["sha256"]))==row["bytes"],"all complete independently reviewed bodies")
 return report,proof,contract

def match_source_partition(manifest,directory):
 sealed_raw=read(S/"partition/manifest.json",MANIFEST_SHA);sealed=json.loads(sealed_raw)
 expected=json.loads(sealed_raw)
 need(len(sealed["units"])==27 and len({x["name"]for x in sealed["units"]})==27,"entire original source unit inventory")
 for row in expected["units"]:
  need(set(row)=={"name","path","sha256"}and row["path"]==row["name"]+".hepta"and Path(row["path"]).name==row["path"],"exact original flat source path")
  row["path"]="units/"+row["path"]
 need(manifest==expected,"whole portable manifest is exact fixed path projection")
 actual_raw=read(directory/"manifest.json","809ef9e7c66d3dc35d1d256bcbcc0d61eeec609b2f24b46cb3991ff64d664118")
 need(actual_raw==encoded(expected),"complete canonical actual portable manifest")
 recovered=json.loads(actual_raw)
 for row in recovered["units"]:
  need(row["path"]=="units/"+row["name"]+".hepta","strict one-prefix inverse")
  row["path"]=row["path"][len("units/"):]
 need(encoded(recovered)==sealed_raw,"entire SOURCE manifest byte inverse")
 need(read(directory/manifest["runtime"]["path"],SOURCE)==read(S/"partition"/sealed["runtime"]["path"],SOURCE),"complete runtime bytes equal")
 entries=[]
 for source_row,fresh_row in zip(sealed["units"],manifest["units"]):
  before=read(S/"partition"/source_row["path"],source_row["sha256"])
  after=read(directory/fresh_row["path"],fresh_row["sha256"])
  need(before==after and source_row["name"]==fresh_row["name"]and source_row["sha256"]==fresh_row["sha256"],"whole unit bytes, names and order unchanged")
  entries.append(dict(name=source_row["name"],source_path=source_row["path"],portable_path=fresh_row["path"],bytes=len(after),sha256=sha(after)))
 return dict(status="PASS_COMPLETE_SOURCE_TO_PORTABLE_PATH_BIJECTION",source_manifest_sha256=sha(sealed_raw),portable_manifest_sha256=sha(actual_raw),all_other_manifest_fields_equal=True,complete_original_manifest_byte_inverse=True,complete_runtime_byte_equal=True,all27_complete_units_byte_equal=True,units=entries,source_or_partition_files_modified=False)


def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original isolated interpreter flags")
 need(not O.exists()and not PD.exists()and not D.exists(),"fresh controller partition and build outputs")
 O.mkdir();started=time.monotonic();deadline=started+3597;stage="source-composition-admission";processes=[]
 try:
  read(Path(__file__),a.expected_controller_sha256)
  source_report,proof,contract=source_admission()
  write(O/"fresh-source-proof.json",encoded(proof))
  buildscript=T/"tensor_rankn_unified1396_v2/build_portable.py";partscript=T/"tensor_rankn_unified1396_v2/partition_portable.py"
  read(buildscript,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
  read(partscript,"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de")
  rng=T/"source/units/rng03.hepta";owners=T/"tensor_rankn_unified1396_v2/owners.hepta"
  read(rng,"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865");read(owners,"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
  compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler");linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
  read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f");read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
  read(R/"tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
  def run(label,args):
   begin=time.monotonic();remaining=deadline-begin;need(remaining>0,"original3600 outer budget")
   command=[str(PURE),"-I","-S","-B",*map(str,args)];print(json.dumps(dict(stage=label,argv=command)),flush=True)
   process=subprocess.run(command,cwd=R,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1"),capture_output=True,timeout=remaining)
   write(O/(label+".stdout"),process.stdout);write(O/(label+".stderr"),process.stderr)
   record=dict(label=label,argv=command,timeout_seconds=remaining,exit_code=process.returncode,stdout_bytes=len(process.stdout),stderr_bytes=len(process.stderr),stdout_sha256=sha(process.stdout),stderr_sha256=sha(process.stderr),stdout_EOF=True,stderr_EOF=True,seconds=time.monotonic()-begin)
   processes.append(record);write(O/(label+"-process.json"),encoded(record));need(process.returncode==0 and not process.stderr,"original full native tool chain "+label)
   print(process.stdout.decode(),end="",flush=True)
  stage="complete-partition";run(stage,[partscript,"--runtime",S/"aggregate.hepta","--rng",rng,"--owners",owners,"--name","rankn152_singleton1433","--prefix","rankn152_singleton1433","--output",PD])
  partition=json.loads(read(PD/"partition.json"));manifest=json.loads(read(PD/"manifest.json",partition["manifest_sha256"]))
  need(partition["source_sha256"]==SOURCE and partition["functions"]==1433 and partition["complete_core_bodies_matched"]==1433 and partition["original_unit_pins_reproduced"]is False,"own complete source partitions, no reused runtime pins")
  partition_source_bijection=match_source_partition(manifest,PD);write(O/"partition-source-bijection.json",encoded(partition_source_bijection))
  stage="complete-cold-build";run(stage,[buildscript,"--manifest",PD/"manifest.json","--source-root",PD,"--compiler",compiler,"--linker",linker,"--output",D])
  br=json.loads(read(D/"build.json"));need(br["status"]=="PASS_NATIVE_BUILD_ONLY"and br["source_sha256"]==SOURCE and br["functions"]==1433 and br["units_planned"]==len(br["units"])==len(manifest["units"]),"actual complete cold build")
  original=load(buildscript,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","fixed_portable_build")
  need(br["limits"]==original.LIMITS==contract["unit_limits"]==source_report["fixed_limits"] and br["objects_reused"]is False and br["all_inputs_unchanged"]is True and br["link_exit"]==0,"original all limits, fresh objects, unchanged inputs")
  need(len(br["processes"])==len(br["units"])+1 and all(x["started"]and x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and x["stderr_bytes"]==0 for x in br["processes"]),"every actual compile/link terminal")
  for unit,entry in zip(br["units"],manifest["units"]):
   need(unit["name"]==entry["name"]and unit["source_sha256"]==entry["sha256"],"whole unit/source order")
   read(D/(unit["name"]+".o"),unit["object_sha256"])
  image=read(D/"heptatorch",br["native_sha256"]);need(len(image)==br["native_bytes"],"whole actual image")
  need(br["stack"]["maximum_path_bytes"]<=br["limits"]["stack_path_bytes"],"fixed stack path bound")
  for path,row in br["inputs"].items():need(len(read(path,row["sha256"]))==row["bytes"],"complete cold input identity")
  for path,row in list(WATCH.items()):read(path,row["sha256"])
  write(O/"input-inventory.json",encoded(WATCH))
  report=dict(status="PASS_SINGLETON_COPY1433_COMPLETE_SOURCE_AND_OWN_COLD_ONLY",source_sha256=SOURCE,parent_source_sha256=PARENT,functions=1433,project_sha256=PROJECT_SHA,source_contract_sha256=CONTRACT_SHA,source_report_sha256=SOURCE_REPORT_SHA,source_authority_sha256=SOURCE_AUTHORITY_SHA,source_actual_job=SOURCE_JOB,source_proof_sha256=SOURCE_PROOF_SHA,complete1431_inverse=True,complete1411_source_projection=True,unchanged_parent_functions=1430,partition_sha256=sha((PD/"partition.json").read_bytes()),manifest_sha256=sha((PD/"manifest.json").read_bytes()),source_manifest_sha256=MANIFEST_SHA,partition_source_bijection_sha256=sha((O/"partition-source-bijection.json").read_bytes()),previous_failed_recovery_job="1a26a324e59-10ced-ec3d",original_outer_budget_seconds=3600,prior_actual_attempt_debit_seconds=3,remaining_outer_budget_seconds=3597,build_sha256=sha((D/"build.json").read_bytes()),native_sha256=br["native_sha256"],native_bytes=len(image),units=len(br["units"]),compiler_and_linker_processes=len(br["processes"]),processes=processes,all_inputs_unchanged=True,upstream_physical_source_ancestry_reexecuted=False,HIA_model_executed=False,native_image_executed=False,Torch_executed=False,original1411_qualification_transferred=False,original1431_qualification_transferred=False,original_resource_roles0_to6_rerun=False,original128MiB_performance_pending_for_this_candidate=True,seconds=time.monotonic()-started)
  write(O/"report.json",encoded(report));print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  write(O/"failure.json",encoded(dict(status="FAIL",stage=stage,traceback=traceback.format_exc(),processes=processes)));raise
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--expected-controller-sha256",required=True);main(p.parse_args())
