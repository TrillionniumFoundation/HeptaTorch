#!/usr/bin/env python3
"""Own cold build of actual data_alias1493 SOURCE15233; execute no Tensor request."""
from pathlib import Path
import hashlib,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=B/"tensor-data-alias1493-draft-v1/source-v1"
Q=B/"HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1"
P=S/"portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
OUT=B/"tensor-data-alias1493-draft-v1/native-build-v1"
AUTH=B/"continuation-inputs/data-alias1493-source-actual-authority-v1.json"
SOURCE="0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9"
CONTRACT="36ef2e3075faa57e9b9ea5104fbd8f7d64925ceb2b2320a7eaeaea622b0c4d24"
SOURCE_BINDINGS=json.loads(r'''{"source_report_sha256":"87bfff12ab14ef18d70ef29a0b38afb234b03ca2ff37ce22074dcf745e3ecae6","authority_sha256":"0e81fbecbf169f3fe80919eda5b726c77365a8b6358190a60247165fa1e7baec","source_job_id":"1a2717f5f5d-10ced-15233","source_request_digest":"16e63652dcf2ea55855f09ba72d93f57605f1853f4021c1c0fe73372da607628","partition_record_sha256":"7e6618049cc9f69045d1ea4286ac4922d05f7a47115d09f5ccb014cdf8d011a7","source_controls_sha256":"bebf951b2f27fe6ae75b1183f9e5cd24c872cfe803a3b410e17df537bdcf53b8","source_proof_sha256":"a9ec0069264838cb1f8a23e770e8bbe3ed75b8ccc883fb4ef24b172d03bdeaf6","source_inventory_sha256":"6b8bd3d63d1e57201d66496238e6dd0b874a27a85f96fd7914f16ce821bf848f","source_inventory_count":61}''')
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
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unchanged isolated Python3.12")
 need(set(SOURCE_BINDINGS)=={"source_report_sha256","authority_sha256","source_job_id","source_request_digest","partition_record_sha256","source_controls_sha256","source_proof_sha256","source_inventory_sha256","source_inventory_count"}and all(v is not None for v in SOURCE_BINDINGS.values()),"new candidate actual SOURCE binding required; draft cannot execute")
 for key in ("source_report_sha256","authority_sha256","source_request_digest","partition_record_sha256","source_controls_sha256","source_proof_sha256","source_inventory_sha256"):need(type(SOURCE_BINDINGS[key])is str and len(SOURCE_BINDINGS[key])==64 and set(SOURCE_BINDINGS[key])<=set("0123456789abcdef"),"one complete actual SOURCE SHA or digest")
 need(type(SOURCE_BINDINGS["source_job_id"])is str and SOURCE_BINDINGS["source_job_id"] and type(SOURCE_BINDINGS["source_inventory_count"])is int and SOURCE_BINDINGS["source_inventory_count"]>0,"actual job and complete source inventory")
 need(not OUT.exists(),"one fresh cold build directory")
 own=read(Path(__file__))
 raw=read(S/"aggregate.hepta",SOURCE)
 contract=json.loads(read(Q/"source-contract.json",CONTRACT))
 need(contract["source_sha256"]==SOURCE and contract["source_bytes"]==len(raw)==4886611 and contract["functions"]==1493 and contract["changed_parent_functions"]==["data_alias"]and contract["unchanged_parent_functions"]==1492 and not contract["compiler_executed"]and not contract["native_executed"],"own exact one-body SOURCE identity and scope")
 build_contract=json.loads(read(S/"source-build-contract.json","c5923730dff93e16d301a99e1e81796338bfcde95a40191675a1a3c9789f9009"))
 need(build_contract["source_contract_sha256"]==CONTRACT and build_contract["candidate"]==dict(bytes=len(raw),sha256=SOURCE,git_blob_sha1=contract["source_git_blob_sha1"])and build_contract["parent"]==dict(bytes=4886611,sha256=contract["parent_source_sha256"],git_blob_sha1=contract["parent_source_git_blob_sha1"])and build_contract["own_fresh_object_count"]==28 and build_contract["own_tool_processes"]==29,"fixed own source/build input contract")
 report=json.loads(read(S/"report.json",SOURCE_BINDINGS["source_report_sha256"]))
 auth=json.loads(read(AUTH,SOURCE_BINDINGS["authority_sha256"]))
 status=json.loads(auth["terminal_raw"]);launch=json.loads(auth["launch_raw"]);page=json.loads(auth["output_pages_raw"][0])
 job=SOURCE_BINDINGS["source_job_id"]
 need(auth["job_id"]==status["job_id"]==launch["job"]["id"]==page["job_id"]==job,"own complete original H SOURCE job")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_durable"]and status["output_complete"]and not status["timed_out"]and not status["cancelled"],"actual source success")
 need(len(auth["output_pages_raw"])==1,"exact one actual SOURCE output page")
 for kind in("stdout","stderr"):
  stream=page[kind];data=stream["text"].encode()
  need(stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(data)==status["log_bytes"][kind]["stored"]==status["log_bytes"][kind]["seen"]and stream["eof"]and data==bytes.fromhex(stream["bytes_hex"])and not status["log_truncated"][kind]and status["log_synced"][kind]and status["log_errors"][kind]is None,"whole original SOURCE stream")
 need(not page["stderr"]["text"]and json.loads(page["stdout"]["text"])==report,"source report equals actual whole stdout")
 source_controller=read(S/"source-controller.py","0226d57658c3c2186df6b9df0118e425a29bf41062932bf86aecee32c3aeef28")
 source_config=read(S/"source-config.json","6ccf699d84349f92cc4a35ffe540d22014ea6c78229aaa30474c638c7d3e849d")
 expected_request=dict(host="ai395",executable=str(B/"native-activation-oracle-v1/python-base/bin/python3.12"),args=["-I","-S","-B","-c",source_controller.decode(),sha(source_config)],cwd=str(B),env={},stdin=source_config.decode(),timeout_seconds=600,cpu_quota_percent=100,memory_max_bytes=4294967296,idempotency_key="nativeops-data-alias1493-published13-complete-source-v1")
 need(auth["request"]==expected_request and sha(json.dumps(expected_request,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode())=="be466596a832b36fc666beba53cbc3e26871236b5f58020e4ce1afa116f7c74b","complete exact approved original SOURCE request")
 need(launch["job"]["request_digest"]==SOURCE_BINDINGS["source_request_digest"]and launch["job"]["args"]==expected_request["args"]and launch["job"]["cwd"]==expected_request["cwd"]and launch["job"]["executable"]==expected_request["executable"]and launch["job"]["idempotency_key"]==expected_request["idempotency_key"]and launch["job"]["env_keys"]==[],"actual SOURCE launch whole request identity")
 need(report["source_sha256"]==SOURCE and report["functions"]==1493 and report["source_variants"]==24 and report["source_identity_refusals"]==48 and report["partition_units"]==28 and report["unchanged_parent_functions"]==1492 and report["changed_parent_functions"]==["data_alias"]and report["complete_parent_inverse"]and report["inherited_source_constructions"]==20 and report["published_data_alias_constructions"]==3 and report["new_actual_parent_constructions"]==1 and report["old_qualification_transferred"]is False,"all fixed actual SOURCE gates")
 need(report["source_contract_sha256"]==CONTRACT and report["source_build_contract_sha256"]==sha(read(S/"source-build-contract.json"))and report["compiler_executed"]is False and report["native_executed"]is False and report["Torch_executed"]is False,"own actual source contracts and scope")
 need(set(report["outputs"])=={"source-build-contract.json","source-proof.json","source-controls.json","function-identities.json","input-inventory.json","partition/manifest.json","partition/partition.json","aggregate.hepta","parent1493.hepta","source-config.json"},"all ten fixed source outputs")
 for relative,pin in report["outputs"].items():
  path=Path(relative);need(not path.is_absolute()and ".."not in path.parts and pin["path"]==str(S/path),"source output within fixed source directory")
  data=read(S/path,pin["sha256"]);need(len(data)==pin["bytes"]and WATCH[str(S/path)][1]==pin["mode"],"whole exact actual source output")
 partition_record=json.loads(read(S/"partition/partition.json",SOURCE_BINDINGS["partition_record_sha256"]))
 need(partition_record["compiler_executed"]is False and partition_record["full_HIA_SSA_and_semantics_claimed"]is False,"actual SOURCE-only partition envelope")
 partition=partition_record["summary"]
 need(partition["functions"]==1493 and partition["source_sha256"]==SOURCE and partition["units_planned"]==28 and partition["complete_core_bodies_matched"]==1493,"unchanged partitioner actual28 source-only units")
 need(set(partition["module_dependencies"])=={"owners","rng03"}|{"data_alias1493_%02d"%i for i in range(26)},"exact actual26 core units and two original support units")
 manifest=json.loads(read(S/"partition/manifest.json","91d6427d412f036801da848ed6e795148d467ec78ffe883a40608a3a4b841cda"))
 need(manifest==build_contract["expected_manifest"],"complete frozen manifest equals actual SOURCE")
 need(set(contract["local_inputs"])==set(contract["local_modes"])and len(contract["local_inputs"])==12,"complete published source contract")
 for name,pin in contract["local_inputs"].items():
  read(Q/name,pin);need(WATCH[str(Q/name)][1]==contract["local_modes"][name],"entire published production source and mode")
 read(S/"source-controls.json",SOURCE_BINDINGS["source_controls_sha256"])
 frozen_proof=json.loads(read(S/"source-proof.json",SOURCE_BINDINGS["source_proof_sha256"]))
 inventory=json.loads(read(S/"input-inventory.json",SOURCE_BINDINGS["source_inventory_sha256"]))
 need(len(inventory)==SOURCE_BINDINGS["source_inventory_count"],"all actual source inventory paths")
 for path,pin in inventory.items():
  data=read(path,pin["sha256"]);need(len(data)==pin["bytes"]and WATCH[path][1]==pin["mode"],"every original SOURCE input full bytes and mode")
 composer=mod(Q/"project.py","895e2d0185d75f07ede51af25f2f79532d4f8af3d6903a6dbe443135e3a6ec25","nativeops_data_alias1493_cold_source")
 proof=composer.verify_source(raw,read)
 need(proof==frozen_proof and proof["complete_parent_inverse"]and proof["functions"]==1493 and proof["unchanged_parent_functions"]==1492 and proof["native_qualification_transferred"]is False,"complete actual source proof and unchanged1492 whole functions")
 parent=read(S/"parent1493.hepta","69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c")
 composed,composed_proof=composer.compose()
 need(composer.recover_parent(raw,read)==parent and composed==raw and composed_proof==proof,"complete actual1493 parent forward and inverse")
 info=os.statvfs(OUT.parent);free=info.f_bavail*info.f_frsize;need(free>=16*(1<<30),"unchanged 16GiB minimum free capacity")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
 linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 builder=mod(P/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","nativeops_data_alias1493_exact_builder")
 need(builder.LIMITS==build_contract["limits"]==partition_record["limits"]==report["fixed_limits"],"all original compiler/link/stack limits unchanged")
 argv=["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(OUT)]
 admission=dict(schema="heptatorch.data-alias1493.own-cold-admission.v1",source_sha256=SOURCE,source_job=job,free_bytes=free,minimum_free_bytes=16*(1<<30),controller_sha256=sha(own),builder_sha256=sha(read(P/"build_portable.py")),argv=argv,no_native_qualification_transferred=True,no_Tensor_execution=True)
 write(OUT.parent/"cold-v1-admission.json",js(admission))
 code=builder.main(argv);need(code==0,"own original complete build")
 built=json.loads(read(OUT/"build.json"))
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["source_sha256"]==SOURCE and built["functions"]==1493 and built["units_planned"]==28 and built["complete_core_bodies_matched"]==1493 and not built["objects_reused"]and not built["result_executable_executed"]and built["all_inputs_unchanged"],"own actual28 compiler objects and link")
 need(len(built["processes"])==29 and all(p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in built["processes"]),"all29 actual native tool outcomes")
 need(built["limits"]==build_contract["limits"]and built["compiler_sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"and built["linker_sha256"]=="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e","same original compiler/linker and full limits")
 image=read(OUT/"heptatorch",built["native_sha256"]);need(len(image)==built["native_bytes"],"own executable complete bytes")
 for path,(data,mode)in list(WATCH.items()):need(read(path,sha(data))==data and WATCH[path][1]==mode,"all original source/tool bytes and modes unchanged")
 result=dict(status="PASS_OWN_DATA_ALIAS1493_COLD_BUILD_ONLY",source_sha256=SOURCE,source_bytes=len(raw),functions=1493,units=28,tool_processes=29,build_sha256=sha(read(OUT/"build.json")),native_sha256=sha(image),native_bytes=len(image),objects_reused=False,Tensor_executed=False,Torch_executed=False,full_upstream_contract_qualified=False)
 write(OUT/"own-controller-report.json",js(result));write(OUT/"controller-input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}));write(OUT/"own-cold-controller.py",own)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
