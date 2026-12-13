#!/usr/bin/env python3
"""Own cold build of exact wide data_alias1445 SOURCE; execute no Tensor request."""
from pathlib import Path
import hashlib,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=B/"wide-data-alias1445-draft-v1/source-v1"
Q=S/"package"
P=S/"portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
OUT=B/"wide-data-alias1445-draft-v1/native-build-v1"
AUTH=B/"continuation-inputs/wide-data-alias1445-source14589-actual-authority-v1.json"
SOURCE="73647b6b74b4aab90c79e50e1e3a883d989847e668320f8c3b82786ff117c278"
CONTRACT="270a5b31db9041488e9af66dda67f5d12fdd2d813cf2a6883f738a71caee5a22"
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
 need(not OUT.exists(),"one fresh cold build directory")
 own=read(Path(__file__))
 raw=read(S/"aggregate.hepta",SOURCE)
 contract=json.loads(read(Q/"source-contract.json",CONTRACT))
 need(contract["candidate"]["sha256"]==SOURCE and contract["candidate"]["bytes"]==len(raw)==4707552 and contract["functions"]==1445 and contract["changed_functions"]==["data_alias"]and contract["unchanged_functions"]==1444 and not contract["compiler_executed"]and not contract["native_executed"],"own exact one-body SOURCE identity and scope")
 build_contract=json.loads(read(S/"source-build-contract.json","36de4860bb6b62d465cffaeb4a54caba706a9d1c462192ee108ab8003fda6473"))
 need(build_contract["source_contract_sha256"]==CONTRACT and build_contract["candidate"]==contract["candidate"]and build_contract["parent"]==contract["parent"]and build_contract["own_fresh_object_count"]==28 and build_contract["own_tool_processes"]==29,"fixed own source/build input contract")
 report=json.loads(read(S/"report.json","70335cd26ae49777b637aeb9ef113fb28e43e374f12a9452ca47611b7bfc04dc"))
 auth=json.loads(read(AUTH,"50082699b0d52a48caaf71d63796b430bd8c1f8f92df35f465339b581059da9c"))
 status=json.loads(auth["terminal_raw"]);launch=json.loads(auth["launch_raw"]);page=json.loads(auth["output_pages_raw"][0])
 job="1a270750cbe-10ced-14589"
 need(auth["job_id"]==status["job_id"]==launch["job"]["id"]==page["job_id"]==job,"own complete original H SOURCE job")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_durable"]and status["output_complete"]and not status["timed_out"]and not status["cancelled"],"actual source success")
 need(len(auth["output_pages_raw"])==1,"exact one actual SOURCE output page")
 for kind in("stdout","stderr"):
  stream=page[kind];data=stream["text"].encode()
  need(stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(data)==status["log_bytes"][kind]["stored"]==status["log_bytes"][kind]["seen"]and stream["eof"]and data==bytes.fromhex(stream["bytes_hex"])and not status["log_truncated"][kind]and status["log_synced"][kind]and status["log_errors"][kind]is None,"whole original SOURCE stream")
 need(not page["stderr"]["text"]and json.loads(page["stdout"]["text"])==report,"source report equals actual whole stdout")
 source_controller=read(S/"source-controller.py","c582f8f7df5952780996b1b0905e25d3a1e941617c689fe6e2878aff82fed9bc")
 source_config=read(S/"source-config.json","a67a99d627859227b4a966f0174229ba45853b713a22647f412e49538a054e0e")
 expected_request=dict(host="ai395",executable=str(B/"native-activation-oracle-v1/python-base/bin/python3.12"),args=["-I","-S","-B","-c",source_controller.decode(),sha(source_config)],cwd=str(B),env={},stdin=source_config.decode(),timeout_seconds=600,cpu_quota_percent=100,memory_max_bytes=4294967296,idempotency_key="nativeops-wide-data-alias1445-complete-source-v1")
 need(auth["request"]==expected_request and sha(json.dumps(expected_request,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode())=="1725312e1c485ad69a2e5888347effdf1b1443789bf9787a4abd89f7b4ef4c38","complete exact approved original SOURCE request")
 need(launch["job"]["request_digest"]=="a500518924f7be9763e82c417baa997adfda3e62bad62f44992751e862544afb"and launch["job"]["args"]==expected_request["args"]and launch["job"]["cwd"]==expected_request["cwd"]and launch["job"]["executable"]==expected_request["executable"]and launch["job"]["idempotency_key"]==expected_request["idempotency_key"]and launch["job"]["env_keys"]==[],"actual SOURCE launch whole request identity")
 need(report["source_sha256"]==SOURCE and report["functions"]==1445 and report["source_variants"]==23 and report["source_identity_refusals"]==46 and report["partition_units"]==28 and report["unchanged_parent_functions"]==1444 and report["changed_parent_functions"]==["data_alias"]and report["complete_parent_inverse"]and report["inherited_source_constructions"]==20 and report["new_data_alias_source_constructions"]==3 and report["old_qualification_transferred"]is False,"all fixed actual SOURCE gates")
 for relative,pin in report["outputs"].items():
  path=Path(relative);need(not path.is_absolute()and ".."not in path.parts,"source output within fixed source directory")
  data=read(S/path,pin["sha256"]);need(len(data)==pin["bytes"]and WATCH[str(S/path)][1]==pin["mode"],"whole exact actual source output")
 partition_record=json.loads(read(S/"partition/partition.json","199d5aa3c2f63aeddd79a5c9c1487ab220ba87ac2faa613bbb990d7ceae0ddc3"))
 need(partition_record["compiler_executed"]is False and partition_record["full_HIA_SSA_and_semantics_claimed"]is False,"actual SOURCE-only partition envelope")
 partition=partition_record["summary"]
 need(partition["functions"]==1445 and partition["source_sha256"]==SOURCE and partition["units_planned"]==28 and partition["complete_core_bodies_matched"]==1445,"unchanged partitioner actual28 source-only units")
 need(set(partition["module_dependencies"])=={"owners","rng03"}|{"wide_data_alias1445_%02d"%i for i in range(26)},"exact actual26 core units and two original support units")
 manifest=json.loads(read(S/"partition/manifest.json","9fb455f9070d08325c095d14578d22dd5a368300c793d384764e2fcf3ed5a77e"))
 need(manifest==build_contract["expected_manifest"],"complete frozen manifest equals actual SOURCE")
 for name,pin in contract["local_inputs"].items():need(len(read(Q/name,pin["sha256"]))==pin["bytes"],"entire published production source")
 read(S/"source-controls.json","f0c5355dbbdfbeeadf74d406641ca22aeedbbbf5fd9d65e989bd9689e138b416")
 frozen_proof=json.loads(read(S/"source-proof.json","43e451b50a71f713639f12cc9a3cea1f9079a9e2a3158ba76158641cacb616fd"))
 inventory=json.loads(read(S/"input-inventory.json","2328196db75e934b19106f4f884664291d10103f742b93fafe2e136645c76a62"))
 need(len(inventory)==57,"all actual source inventory paths")
 for path,pin in inventory.items():
  data=read(path,pin["sha256"]);need(len(data)==pin["bytes"]and WATCH[path][1]==pin["mode"],"every original SOURCE input full bytes and mode")
 composer=mod(Q/"project.py","ae2bcf91ba1c342bb392d16a1bc542c376ac22d24394057f65df2d2d6a94947d","nativeops_wide_data_alias1445_cold_source")
 proof=composer.verify_source(raw,CONTRACT,read)
 need(proof==frozen_proof and proof["complete_source_inverse"]and proof["functions"]==1445 and proof["unchanged_functions"]==1444 and proof["qualification_transferred"]is False,"complete actual source proof and unchanged1444 whole functions")
 parent=read(S/"parent1445.hepta","a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08")
 need(composer.recover_previous(raw,CONTRACT,read)==parent and composer.compose(parent,CONTRACT,read)==raw,"complete fixed1445 parent forward and inverse")
 info=os.statvfs(OUT.parent);free=info.f_bavail*info.f_frsize;need(free>=16*(1<<30),"unchanged 16GiB minimum free capacity")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
 linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 builder=mod(P/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","nativeops_wide_data_alias1445_exact_builder")
 need(builder.LIMITS==build_contract["limits"]==partition_record["limits"]==report["fixed_limits"],"all original compiler/link/stack limits unchanged")
 argv=["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(OUT)]
 admission=dict(schema="heptatorch.wide-data-alias1445.own-cold-admission.v1",source_sha256=SOURCE,source_job=job,free_bytes=free,minimum_free_bytes=16*(1<<30),controller_sha256=sha(own),builder_sha256=sha(read(P/"build_portable.py")),argv=argv,no_native_qualification_transferred=True,no_Tensor_execution=True)
 write(OUT.parent/"cold-v1-admission.json",js(admission))
 code=builder.main(argv);need(code==0,"own original complete build")
 built=json.loads(read(OUT/"build.json"))
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["source_sha256"]==SOURCE and built["functions"]==1445 and built["units_planned"]==28 and built["complete_core_bodies_matched"]==1445 and not built["objects_reused"]and not built["result_executable_executed"]and built["all_inputs_unchanged"],"own actual28 compiler objects and link")
 need(len(built["processes"])==29 and all(p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in built["processes"]),"all29 actual native tool outcomes")
 need(built["limits"]==build_contract["limits"]and built["compiler_sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"and built["linker_sha256"]=="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e","same original compiler/linker and full limits")
 image=read(OUT/"heptatorch",built["native_sha256"]);need(len(image)==built["native_bytes"],"own executable complete bytes")
 for path,(data,mode)in list(WATCH.items()):need(read(path,sha(data))==data and WATCH[path][1]==mode,"all original source/tool bytes and modes unchanged")
 result=dict(status="PASS_OWN_WIDE_DATA_ALIAS1445_COLD_BUILD_ONLY",source_sha256=SOURCE,source_bytes=len(raw),functions=1445,units=28,tool_processes=29,build_sha256=sha(read(OUT/"build.json")),native_sha256=sha(image),native_bytes=len(image),objects_reused=False,Tensor_executed=False,Torch_executed=False,full_upstream_contract_qualified=False)
 write(OUT/"own-controller-report.json",js(result));write(OUT/"controller-input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}));write(OUT/"own-cold-controller.py",own)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
