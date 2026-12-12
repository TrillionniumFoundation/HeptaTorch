#!/usr/bin/env python3
"""Readonly exact1433 source/cold admission; no inherited numerical qualification."""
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


HERE=Path(__file__).resolve().parent
NATIVE="d0d3186aa178d03c45b9f89425ae5dcb4cf7e2bbb9e010f5d10e1700773c2817"
BUILD="4d7e44d78c7a12df32cfae3df4c62a2be8aeb9878503bb3cc7e126198945ccea"
FIXED=json.loads("{\"schema\":\"heptatorch.singleton1433-complete-readonly-admission.v1\",\"source_sha256\":\"87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685\",\"project_sha256\":\"4bbc52e15c5cf0796c1da7eadcccd04a053c3df643393a7a8d977169d7fe34e7\",\"source_contract_sha256\":\"a2663013cdbf989192d90376e708be27364b1de411d614d7c043ff1cdefa994a\",\"functions\":1433,\"units\":27,\"native_sha256\":\"d0d3186aa178d03c45b9f89425ae5dcb4cf7e2bbb9e010f5d10e1700773c2817\",\"build_sha256\":\"4d7e44d78c7a12df32cfae3df4c62a2be8aeb9878503bb3cc7e126198945ccea\",\"cold_job\":\"1a26a471bba-10ced-ee11\",\"cold_report_sha256\":\"0e5e853022659497941e045e8ed5426b4421ec9b6f5c60559f8b713d53106d12\",\"cold_authority_sha256\":\"75579883b89d083d0c07bb5cccf331b39328c6e80823e10fef60675848f30eda\",\"native_execution_performed\":false,\"native_qualification_transferred\":false,\"source_ancestry_verified\":true,\"actual_cold_builds\":1,\"old_unknown_preserved\":true,\"old_failure_preserved\":true}")
ACTUAL_COLD_REQUEST=json.loads("{\"host\":\"ai395\",\"executable\":\"/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12\",\"args\":[\"-I\",\"-S\",\"-B\",\"/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-rankn152-singleton-copy1433-own-cold-recovery-v3.py\",\"--expected-controller-sha256\",\"70e1c6c07bf816c39d45a9c93ae821d92eefe92f1a76057829864f035fd746d8\"],\"cwd\":\"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch\",\"idempotency_key\":\"native-ops-rankn152-singleton-copy1433-own-cold-recovery-v3-20261212\",\"timeout_seconds\":3597,\"cpu_quota_percent\":200,\"memory_max_bytes\":4294967296}")
def check_contract(c):
 need(type(c)is dict and set(c)==set(FIXED)|{"local_inputs"},"entire explicit1433 admission contract")
 for key,value in FIXED.items():need(type(c[key])is type(value)and c[key]==value,"exact admission field "+key)
 need(set(c["local_inputs"])=={"admit.py","build_binding.py","derivation.json","source_controls.py"},"whole five-file source closure")
 need(all(type(pin)is str and len(pin)==64 for pin in c["local_inputs"].values()),"every local full SHA")
 return c
def verify_derivation(c):
 d=json.loads(read(HERE/"derivation.json",c["local_inputs"]["derivation.json"]))
 need(d["schema"]=="heptatorch.singleton1433-readonly-admission-complete-inverses.v1"and d["native_executed"]is False,"explicit full derivation")
 for item in d["modules"]:
  original=read(item["original"]["path"],item["original"]["sha256"])
  need(original==item["original"]["text"].encode()and len(original)==item["original"]["bytes"],"whole original source "+item["name"])
  current=read(HERE/item["name"],c["local_inputs"][item["name"]])
  need(current==item["derived"]["text"].encode()and sha(current)==item["derived"]["sha256"],"whole current source "+item["name"])
  recovered=current
  for e in reversed(item["edits"]):
   before,after=e["before"].encode(),e["after"].encode()
   need(recovered.count(after)==e["count"],"complete inverse anchor")
   recovered=recovered.replace(after,before,e["count"])
  need(recovered==original,"whole previous module recovered")
 return d
def admit(expected_contract_sha256):
 need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch"not in sys.modules,"isolated readonly1433 admission before Torch")
 WATCH.clear()
 c=check_contract(json.loads(read(HERE/"source-contract.json",expected_contract_sha256)))
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==set(c["local_inputs"])|{"source-contract.json"},"all and only five complete admission sources")
 for name,pin in c["local_inputs"].items():read(HERE/name,pin)
 verify_derivation(c)
 source_report,proof,contract=source_admission()
 candidate=read(S/"aggregate.hepta",SOURCE)
 need(json.loads(read(O/"fresh-source-proof.json"))==proof,"cold complete source proof exactly reproduced")
 buildscript=T/"tensor_rankn_unified1396_v2/build_portable.py";partscript=T/"tensor_rankn_unified1396_v2/partition_portable.py"
 read(buildscript,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
 read(partscript,"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de")
 rng=T/"source/units/rng03.hepta";owners=T/"tensor_rankn_unified1396_v2/owners.hepta"
 read(rng,"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865");read(owners,"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler");linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f");read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 read(R/"tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")

 cold_report=json.loads(read(O/"report.json",FIXED["cold_report_sha256"]))
 cold_request=authority(O/"actual-authority-raw-v1.json",FIXED["cold_authority_sha256"],FIXED["cold_job"],cold_report,("terminal","output","launch","request"))
 need(cold_request==ACTUAL_COLD_REQUEST,"complete actual ee11 request, original budgets and identity")
 need(cold_report["status"]=="PASS_SINGLETON_COPY1433_COMPLETE_SOURCE_AND_OWN_COLD_ONLY"
  and cold_report["source_sha256"]==SOURCE and cold_report["parent_source_sha256"]==PARENT
  and cold_report["functions"]==1433 and cold_report["units"]==27 and cold_report["compiler_and_linker_processes"]==28
  and cold_report["source_report_sha256"]==SOURCE_REPORT_SHA and cold_report["source_authority_sha256"]==SOURCE_AUTHORITY_SHA
  and cold_report["project_sha256"]==PROJECT_SHA and cold_report["source_contract_sha256"]==CONTRACT_SHA
  and cold_report["source_actual_job"]==SOURCE_JOB and cold_report["source_proof_sha256"]==SOURCE_PROOF_SHA
  and cold_report["complete1431_inverse"]is True and cold_report["complete1411_source_projection"]is True
  and cold_report["unchanged_parent_functions"]==1430 and cold_report["all_inputs_unchanged"]is True,"entire own source/cold identity")
 for key in("HIA_model_executed","native_image_executed","Torch_executed","original1411_qualification_transferred","original1431_qualification_transferred","original_resource_roles0_to6_rerun"):
  need(cold_report[key]is False,"no numerical transfer "+key)
 need(cold_report["original128MiB_performance_pending_for_this_candidate"]is True
  and cold_report["previous_failed_recovery_job"]=="1a26a324e59-10ced-ec3d"
  and cold_report["original_outer_budget_seconds"]==3600 and cold_report["prior_actual_attempt_debit_seconds"]==3
  and cold_report["remaining_outer_budget_seconds"]==3597,"real failure history and cumulative cold budget")
 for process in cold_report["processes"]:
  need(process["exit_code"]==0 and process["stdout_EOF"]is process["stderr_EOF"]is True and process["stderr_bytes"]==0
   and 0<process["timeout_seconds"]<=3600,"all original cold child limits and actual completion")
  need(json.loads(read(O/(process["label"]+"-process.json")))==process,"complete actual cold child receipt")
  for channel in("stdout","stderr"):
   need(len(read(O/(process["label"]+"."+channel),process[channel+"_sha256"]))==process[channel+"_bytes"],"entire actual cold child log")
 br=json.loads(read(D/"build.json","4d7e44d78c7a12df32cfae3df4c62a2be8aeb9878503bb3cc7e126198945ccea"))
 partition=json.loads(read(PD/"partition.json",cold_report["partition_sha256"]))
 manifest_raw=read(PD/"manifest.json","809ef9e7c66d3dc35d1d256bcbcc0d61eeec609b2f24b46cb3991ff64d664118");manifest=json.loads(manifest_raw)
 need(partition["source_sha256"]==SOURCE and partition["functions"]==partition["complete_core_bodies_matched"]==1433
  and partition["manifest_sha256"]==sha(manifest_raw)and partition["original_unit_pins_reproduced"]is False,"whole own partition and no substituted old unit identities")
 original=load(buildscript,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","rankn1433_readonly_fixed_portable_builder")
 full_source,units,summary=original.check_sources(manifest,PD,read)
 need(full_source==candidate and len(units)==27 and all(br[k]==v for k,v in summary.items()),"every complete current unit body/SSA/import dependency recomputed")
 local_contract=c
 binder=load(Path(__file__).with_name("build_binding.py"),local_contract["local_inputs"]["build_binding.py"],"rankn1433_original_full_build_binding")
 binding=binder.bind_build(D/"build.json",D/"heptatorch")
 need(binding["functions"]==1433 and binding["objects"]==27 and binding["native_sha256"]=="d0d3186aa178d03c45b9f89425ae5dcb4cf7e2bbb9e010f5d10e1700773c2817"
  and binding["source_sha256"]==SOURCE and binding["report_sha256"]==cold_report["build_sha256"]==sha(read(D/"build.json")),"whole own linked image admission")
 need(br["limits"]==original.LIMITS and br["objects_reused"]is False and br["all_inputs_unchanged"]is True and br["link_exit"]==0,"all original complete compiler/link/stack budgets and fresh objects")
 need(len(br["processes"])==28 and all(x["started"]is True and x["exit_code"]==0 and x["stdout_EOF"]is x["stderr_EOF"]is True and x["stderr_bytes"]==0 for x in br["processes"]),"every actual compiler and linker terminal")
 inspector=load(R/"tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92","rankn1433_readonly_fixed_stack_inspector")
 views=[];objects=[]
 for (entry,raw,parsed),unit in zip(units,br["units"]):
  need(entry["name"]==unit["name"]and sha(raw)==unit["source_sha256"],"same complete compiled source order")
  need(read(D/(unit["name"]+".hepta"),unit["source_sha256"])==raw,"whole build input source copy")
  obj=read(D/(unit["name"]+".o"),unit["object_sha256"]);objects.append(obj)
  need(len(obj)==unit["object_bytes"]and read(D/(unit["name"]+".stderr"))==b"","whole compiled object and stderr")
  views.append(inspector.inspect(raw,obj))
 stack=inspector.longest(views);need({k:v for k,v in stack.items()if k!="per_function_path_bytes"}==br["stack"]
  and stack["maximum_path_bytes"]<=original.LIMITS["stack_path_bytes"],"actual full object stack recomputed under unchanged original budget")
 import struct
 request=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
 need(read(D/"link.request.bin",br["processes"][-1]["input_sha256"])==request and read(D/"link.stderr")==b"","complete linker transaction reconstructed from all own objects")
 need(read(D/"runtime.hepta",SOURCE)==candidate and read(D/"manifest.json",br["manifest_sha256"])==manifest_raw,"whole cold source and manifest copies")
 image=read(D/"heptatorch",binding["native_sha256"]);need(len(image)==br["native_bytes"]==6033408 and stat.S_IMODE((D/"heptatorch").stat().st_mode)==0o500,"full native image and executable mode")
 for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):
  read(D/"toolchain"/name,br[role+"_sha256"])
 for path,row in br["inputs"].items():need(len(read(path,row["sha256"]))==row["bytes"],"all actual compiler inputs")
 cold_inventory=json.loads(read(O/"input-inventory.json","a25ba8d91fdf6a163e5776ffc784e6c78e35a78f950ad9467c75f8465b5e4c63"))
 for path,row in cold_inventory.items():need(len(read(path,row["sha256"]))==row["bytes"],"entire cold source/model/input inventory reread")

 bijection=match_source_partition(manifest,PD)
 need(json.loads(read(O/"partition-source-bijection.json",cold_report["partition_source_bijection_sha256"]))==bijection,"complete fixed manifest projection")
 need(cold_report["manifest_sha256"]==sha(manifest_raw)and cold_report["source_manifest_sha256"]==MANIFEST_SHA,"both complete manifest identities")
 for path,row in list(WATCH.items()):need(len(read(path,row["sha256"]))==row["bytes"],"all complete current admission inputs unchanged")
 profile=dict(source_sha256=SOURCE,functions=1433,native_sha256=NATIVE,source_contract_sha256=CONTRACT_SHA,
  build_sha256=BUILD,independent_cold_builds=1,source_proof=proof,build=binding,
  cold_report_sha256=FIXED["cold_report_sha256"],cold_authority_sha256=FIXED["cold_authority_sha256"],
  actual_cold_job=FIXED["cold_job"],native_qualification_transferred=False,
  finite99_qualification_pending=True,original_role7_qualification_pending=True)
 return profile,dict(WATCH)
