#!/usr/bin/env python3
"""Inactive own1524 cold: actual SOURCE binding is mandatory; no result ELF/Tensor/Torch execution."""
from pathlib import Path
import hashlib,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2")
Q=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_unified_leaf_where1524_source_v2")
OUT=B/"tensor-unified-leaf-where1524-draft-v1/native-build-v1"
CONFIG_PATH=B/"continuation-inputs/unified-leaf-where1524-own-cold-config-v1.json"
CONFIG_SHA="ef52b39cc338b07890b7deb31afb4613018f00d951c47a5dd70ed038f80cb3fe"
SOURCE="9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807"
SOURCE_CONTRACT="b69e1563464457ce0a11315ddeb8d177b2a06d2b9cc7272e8ae2c86ac90e39db"
BUILD_CONTRACT="a36d87540da289688f58b2fe763fb73b422ffe835af1295ce1435c95128cfd18"
SOURCE_INTENT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/launch-unified-leaf-where1524-complete-source-v2-intent.json")
SOURCE_INTENT_SHA="fe751b95c57e33fa89bb0567e831d9f1fe63cb3c8a6659846dda90b8f45a7763"
SOURCE_REQUEST_SHA="8e3b61e229a5244ba24cbbc59d9386eaa6b4d8c4141d64052c0551bbc088566c"
AUTHORITY_PATH=B/"continuation-inputs/unified-leaf-where1524-source-v2-actual-authority.json"
SOURCE_OUTPUTS=("source-build-contract.json","source-proof.json","source-controls.json","retained-source-controls.json","function-identities.json","package-source-manifest.json","input-inventory.json","partition/manifest.json","partition/partition.json","aggregate.hepta","parent0433.hepta","source-config.json")
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
 raw=p.read_bytes();b=p.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(h is None or sha(raw)==h),"whole stable pinned input "+str(p))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==row,"unchanged original bytes/mode");WATCH[str(p)]=row;return raw
def write(p,b):
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"whole create-only evidence")
def mod(p,h,name):
 raw=read(p,h);m=type(sys)(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def bound_source(actual,role):
 row=actual["files"][role];raw=read(Path(row["path"]),row["sha256"])
 need(len(raw)==row["bytes"]and stat.S_IMODE(Path(row["path"]).lstat().st_mode)==row["mode"],"complete actual source bytes/mode "+role)
 return raw
def verify_source_authority(auth,intent,report,actual):
 need(auth["schema"]=="heptatorch.original-H-authority.v1"and auth["request"]==intent["request"],"entire actual SOURCE request and exact original-H envelope")
 status=json.loads(auth["terminal_raw"]);launch=json.loads(auth["launch_raw"]);job=actual["job_id"]
 need(auth["job_id"]==status["job_id"]==launch["job"]["id"]==job,"own original SOURCE job identity")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_durable"]and status["output_complete"]and not status["timed_out"]and not status["cancelled"],"actual SOURCE terminal success")
 need(type(auth["output_pages_raw"])is list and len(auth["output_pages_raw"])==actual["output_pages"],"all exact actual output pages")
 parts={"stdout":[],"stderr":[]};offsets={"stdout":0,"stderr":0};eofs={"stdout":False,"stderr":False}
 for raw_page in auth["output_pages_raw"]:
  need(type(raw_page)is str and not all(eofs.values()),"one ordered raw page until both EOF")
  page=json.loads(raw_page);need(page["job_id"]==job,"every original page bound to same SOURCE job")
  for kind in("stdout","stderr"):
   stream=page[kind];data=stream["text"].encode();limit=status["log_bytes"][kind]["stored"]
   need(type(stream["offset"])is int and type(stream["next_offset"])is int and type(stream["size"])is int and stream["offset"]==offsets[kind]and stream["next_offset"]==offsets[kind]+len(data)and stream["size"]==limit and stream["next_offset"]<=limit and data==bytes.fromhex(stream["bytes_hex"]),"continuous whole raw bytes, text and total stream extent")
   need(type(stream["eof"])is bool and(not eofs[kind]or(not data and stream["eof"]))and stream["eof"]==(stream["next_offset"]==limit),"exact original EOF progression")
   parts[kind].append(data);offsets[kind]=stream["next_offset"];eofs[kind]=stream["eof"]
 for kind in("stdout","stderr"):
  need(eofs[kind]and offsets[kind]==status["log_bytes"][kind]["stored"]==status["log_bytes"][kind]["seen"]and not status["log_truncated"][kind]and status["log_synced"][kind]and status["log_errors"][kind]is None,"complete original seen/stored/EOF with no truncation or sync error")
 stdout=b"".join(parts["stdout"]);stderr=b"".join(parts["stderr"])
 need(not stderr and json.loads(stdout)==report,"lossless complete SOURCE report equals the entire original stdout")
 return job
def source_configuration():
 configuration_raw=read(CONFIG_PATH,CONFIG_SHA);configuration=json.loads(configuration_raw)
 need(configuration["schema"]=="heptatorch.unified1524.own-cold-configuration.v1"and configuration["source_directory"]==str(S)and configuration["package_directory"]==str(Q)and configuration["output_directory"]==str(OUT),"exact own source, package and fresh build namespaces")
 need(configuration["candidate"]==dict(bytes=4991576,sha256=SOURCE,git_blob_sha1="ccf031b134cc5b66195447b4f620e55ffbb65070")and configuration["functions"]==1524,"complete current1524 candidate")
 need(configuration["limits"]==dict(expected_objects=29,expected_processes=30,cpu_quota_percent=100,memory_max_bytes=17179869184,timeout_seconds=3600,each_native_tool_timeout_seconds=120,minimum_free_bytes=17179869184,session_timeout_seconds=120),"all original cold resources and own29 objects plus link")
 actual=configuration["actual_SOURCE"]
 paths={relative:str(S/relative)for relative in SOURCE_OUTPUTS}
 paths.update(contract=str(Q/"source-contract.json"),report=str(S/"report.json"),source_intent=str(SOURCE_INTENT),authority=str(AUTHORITY_PATH))
 need(actual["units"]==29 and actual["source_files"]==96 and actual["local_inputs"]==95 and set(actual["files"])==set(paths),"all exact16 complete SOURCE roles and denominator")
 need(type(actual["output_pages"])is int and actual["output_pages"]>0 and type(actual["job_id"])is str and actual["job_id"],"actual original job and all original stream pages")
 for role,path in paths.items():
  row=actual["files"][role]
  need(set(row)=={"path","bytes","sha256","mode"}and row["path"]==path and type(row["bytes"])is int and row["bytes"]>=0 and type(row["sha256"])is str and len(row["sha256"])==64 and type(row["mode"])is int and row["mode"]in(0o600,0o644),"complete fixed whole-byte file binding "+role)
 need(actual["files"]["contract"]["sha256"]==SOURCE_CONTRACT and actual["files"]["source-build-contract.json"]["sha256"]==BUILD_CONTRACT and actual["files"]["source_intent"]["sha256"]==SOURCE_INTENT_SHA,"exact current contract, build contract and source intent")
 need(actual["files"]["aggregate.hepta"]["bytes"]==4991576 and actual["files"]["aggregate.hepta"]["sha256"]==SOURCE and actual["files"]["parent0433.hepta"]["bytes"]==4886611 and actual["files"]["parent0433.hepta"]["sha256"]=="0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9","whole own and common-parent source evidence")
 return configuration,actual,configuration_raw

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unchanged isolated Python3.12")
 need(not OUT.exists()and not(OUT.parent/"cold-v1-admission.json").exists(),"one fresh cold build and admission")
 own=read(Path(__file__))
 configuration,actual,configuration_raw=source_configuration()
 contract_raw=bound_source(actual,"contract");contract=json.loads(contract_raw)
 build_contract_raw=bound_source(actual,"source-build-contract.json");build_contract=json.loads(build_contract_raw)
 report=json.loads(bound_source(actual,"report"));auth=json.loads(bound_source(actual,"authority"));source_intent=json.loads(bound_source(actual,"source_intent"))
 job=verify_source_authority(auth,source_intent,report,actual)
 request=source_intent["request"]
 need(sha(json.dumps(request,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode())==SOURCE_REQUEST_SHA,"entire original SOURCE request")
 need(request["args"][:4]==["-I","-S","-B","-c"]and len(request["args"])==6 and request["args"][4].encode()==read(S/"source-controller.py","111f5264226a788fb7d45dc085214aa9f2d3ccee768b319df7306e3dd2c203f0")and sha(request["stdin"].encode())==request["args"][5],"whole actual source controller and configuration")
 need(request["timeout_seconds"]==600 and request["cpu_quota_percent"]==100 and request["memory_max_bytes"]==4294967296 and request["env"]=={}and request["idempotency_key"]=="runtime-validation-unified-leaf-where1524-complete-source-v2","exact existing SOURCE resources and identity")
 need(bound_source(actual,"source-config.json")==request["stdin"].encode(),"complete actual config equals original stdin")
 raw=bound_source(actual,"aggregate.hepta");parent=bound_source(actual,"parent0433.hepta")
 need(contract["schema"]=="heptatorch.unified-leaf-where1524.source-contract.v1"and contract["planned_namespace"]==str(Q)and contract["planned_output"]==str(S)and contract["source_sha256"]==SOURCE and contract["source_bytes"]==len(raw)==4991576 and contract["functions"]==1524 and contract["parent_functions"]==1493 and len(contract["local_inputs"])==95 and set(contract["local_inputs"])==set(contract["local_modes"]),"entire current96-file source identity and scope")
 need(contract["unchanged_parent_functions"]==1482 and len(contract["changed_parent_functions"])==len(set(contract["changed_parent_functions"]))==11 and len(contract["added_functions"])==len(set(contract["added_functions"]))==31 and contract["units_planned"]==29,"all1524 bodies and own29 units")
 need(report["status"]=="PASS_UNIFIED1524_COMPLETE_PARENT_BRANCH_INVERSES_FIXED_PARSER_PARTITION_SOURCE_IDENTITIES_ONLY"and report["source_sha256"]==SOURCE and report["source_bytes"]==len(raw)and report["functions"]==1524 and report["source_files"]==96 and report["source_local_inputs"]==95 and report["source_modes_all_exact"]and report["all_inputs_unchanged"],"entire own actual SOURCE success")
 need(report["source_contract_sha256"]==sha(contract_raw)and report["source_build_contract_sha256"]==sha(build_contract_raw)and report["unchanged_parent_functions"]==1482 and report["changed_parent_functions"]==contract["changed_parent_functions"]and report["added_functions"]==contract["added_functions"],"whole current source contracts and declared edits")
 need(report["complete_parent_inverse"]and report["complete_leaf1505_inverse"]and report["complete_where1512_inverse"],"all actual whole branch inverses")
 need((report["source_variants"],report["source_identity_refusals"],report["complete_typed_parser_diagnostic_roundtrips"])==(97,194,71)and (contract["total_source_variants"],contract["total_source_identity_refusals"],contract["complete_typed_diagnostic_roundtrips"])==(97,194,71),"all actual97 variants194 identity refusals71 complete typed diagnostics")
 need((report["retained_parent_variants"],report["new_whole_branch_omissions"],report["own_whole_body_variants"],report["own_whole_body_identity_refusals"],report["retained_fill_body_variants"],report["new_leaf_body_variants"],report["new_where_body_variants"])==(24,3,70,140,32,17,21),"complete unchanged control-family denominators")
 need(report["AD_view_cases_unimplemented"]==contract["AD_view_cases_unimplemented"]==[36,37,38,39],"explicit unimplemented AD-view boundary")
 for flag in("compiler_executed","native_executed","Torch_executed","reference_executed","HIA_interpreted","old_qualification_transferred","full_HIA_SSA_and_semantics_claimed","full_upstream_contract_qualified"):
  need(report[flag]is False,"no execution qualification imported "+flag)
 need(set(report["outputs"])==set(SOURCE_OUTPUTS),"all12 exact current SOURCE evidence roles")
 for role in SOURCE_OUTPUTS:
  row=actual["files"][role];announced=report["outputs"][role]
  need(announced["path"]==row["path"]and announced["bytes"]==row["bytes"]and announced["sha256"]==row["sha256"]and announced["mode"]==row["mode"],"actual reported complete evidence identity "+role)
  bound_source(actual,role)
 partition_record=json.loads(bound_source(actual,"partition/partition.json"));manifest=json.loads(bound_source(actual,"partition/manifest.json"))
 need(partition_record["status"]=="PASS_FIXED_SOURCE_ENVELOPE_AND_PARTITION_ONLY"and partition_record["compiler_executed"]is False and partition_record["full_HIA_SSA_and_semantics_claimed"]is False,"original fixed source-only partition")
 partition=partition_record["summary"];units=actual["units"];processes=units+1
 need(report["partition_units"]==partition["units_planned"]==units==29 and report["partition_summary"]==partition and partition["functions"]==partition["complete_core_bodies_matched"]==1524 and partition["source_sha256"]==SOURCE,"all actual29 source units and complete1524 partition")
 need(set(partition["module_dependencies"])=={"owners","rng03"}|{"leaf_where1524_%02d"%i for i in range(units-2)}and len(manifest["units"])==units and{row["name"]for row in manifest["units"]}==set(partition["module_dependencies"]),"exact29 unit/module dependency bijection")
 need(manifest==build_contract["expected_manifest"]and build_contract["source_contract_sha256"]==SOURCE_CONTRACT and build_contract["candidate"]==configuration["candidate"]and build_contract["functions"]==1524 and build_contract["own_fresh_object_count"]==units and build_contract["own_tool_processes"]==processes,"whole frozen original partition manifest and current cold denominator")
 need(build_contract["expected_source_variants"]==97 and build_contract["expected_identity_refusals"]==194 and build_contract["expected_actual_typed_parser_roundtrips"]==71,"original source/build contract counts")
 for name,pin in contract["local_inputs"].items():
  read(Q/name,pin);need(stat.S_IMODE((Q/name).lstat().st_mode)==contract["local_modes"][name],"all complete current source bytes and modes")
 package=json.loads(bound_source(actual,"package-source-manifest.json"))
 need(type(package)is list and len(package)==96 and len({row["path"]for row in package})==96 and{row["path"]for row in package}==set(contract["local_inputs"])|{"source-contract.json"},"entire actual96-file source manifest")
 for row in package:
  path=Q/row["path"];data=read(path,row["sha256"])
  need(row["source_path"]==str(path)and row["bytes"]==len(data)and row["mode"]==stat.S_IMODE(path.lstat().st_mode)and row["git_blob_sha1"]==hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest(),"every complete manifest source/Git/mode")
 composer=mod(Q/"project.py",contract["local_inputs"]["project.py"],"runtime_unified1524_cold_source")
 own_proof=composer.verify_source(raw,read)
 need(own_proof==json.loads(bound_source(actual,"source-proof.json"))and composer.recover_parent(raw,read)==parent,"entire original SOURCE proof and complete common0433 inverse")
 need(own_proof["functions"]==1524 and own_proof["parent_functions"]==1493 and own_proof["unchanged_parent_functions"]==1482 and own_proof["complete_parent_inverse"]and own_proof["complete_leaf1505_inverse"]and own_proof["complete_where1512_inverse"],"all current whole-body inverse proofs")
 need(own_proof["complete_public_entry_unchanged"]and own_proof["complete_data_alias_unchanged"]and own_proof["complete_original_fill_numeric_body_unchanged"]and own_proof["external_call_sites_unchanged"]==57,"unchanged public/numeric/common body and full external calls")
 need(own_proof["original_fill_reference_cases"]==48 and own_proof["original_fill_attempts"]==112 and own_proof["AD_view_cases_unimplemented"]==[36,37,38,39],"fixed observation scope without execution transfer")
 for key in("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
  need(own_proof[key]is False and contract[key]is False,"no inherited or current numerical qualification")
 for path,pin in own_proof["inputs"].items():need(len(read(path,pin["sha256"]))==pin["bytes"],"complete transitive source binding")
 toolkit=S/"portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
 for relative,row in build_contract["support_and_tools"].items():
  path=S/"portable/HeptaTorch"/relative;data=read(path,row["sha256"])
  need(len(data)==row["bytes"]and hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==row["git_blob_sha1"]and stat.S_IMODE(path.lstat().st_mode)==0o644,"all five original complete support/tool sources")
 info=os.statvfs(OUT.parent);free=info.f_bavail*info.f_frsize;need(free>=16*(1<<30),"unchanged16GiB minimum free capacity")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
 linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 builder=mod(toolkit/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","runtime_unified1524_exact_builder")
 need(builder.LIMITS==build_contract["limits"]==partition_record["limits"]==report["fixed_limits"]and units<=builder.LIMITS["objects"],"all original build and SOURCE limits equal")
 checked,checked_units,checked_summary=builder.check_sources(manifest,S/"partition",read)
 need(checked==raw and len(checked_units)==units and checked_summary==partition,"whole source partition rechecked by unchanged actual builder")
 argv=["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(OUT)]
 admission=dict(schema="heptatorch.unified1524.own-cold-admission.v1",source_sha256=SOURCE,source_job=job,configuration_sha256=sha(configuration_raw),actual_SOURCE_units=units,actual_expected_tool_processes=processes,free_bytes=free,minimum_free_bytes=16*(1<<30),controller_sha256=sha(own),builder_sha256=sha(read(toolkit/"build_portable.py")),argv=argv,no_native_qualification_transferred=True,no_Tensor_execution=True)
 write(OUT.parent/"cold-v1-admission.json",js(admission))
 code=builder.main(argv);need(code==0,"own original complete build")
 built=json.loads(read(OUT/"build.json"))
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["source_sha256"]==SOURCE and built["functions"]==1524 and built["units_planned"]==units and built["complete_core_bodies_matched"]==1524 and not built["objects_reused"]and not built["result_executable_executed"]and built["all_inputs_unchanged"],"own exact SOURCE-derived fresh compiler objects and link")
 need(len(built["processes"])==processes and all(p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in built["processes"]),"all30 actual tool outcomes and complete EOF")
 image=read(OUT/"heptatorch",built["native_sha256"]);need(len(image)==built["native_bytes"]and stat.S_IMODE((OUT/"heptatorch").lstat().st_mode)==0o500,"own complete executable bytes and mode")
 for path,(data,mode)in list(WATCH.items()):need(read(path,sha(data))==data and WATCH[path][1]==mode,"all original source/tool bytes and modes unchanged")
 result=dict(status="PASS_OWN_UNIFIED1524_COLD_BUILD_ONLY",source_sha256=SOURCE,source_bytes=len(raw),functions=1524,units=units,tool_processes=processes,configuration_sha256=sha(configuration_raw),build_sha256=sha(read(OUT/"build.json")),native_sha256=sha(image),native_bytes=len(image),objects_reused=False,Tensor_executed=False,Torch_executed=False,full_upstream_contract_qualified=False)
 write(OUT/"own-controller-report.json",js(result));write(OUT/"controller-input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}));write(OUT/"own-cold-controller.py",own);write(OUT/"own-cold-config.json",configuration_raw)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
