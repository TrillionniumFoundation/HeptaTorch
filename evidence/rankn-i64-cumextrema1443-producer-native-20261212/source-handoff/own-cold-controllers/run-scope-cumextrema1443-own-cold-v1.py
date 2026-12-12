#!/usr/bin/env python3
"""Own cold build of actual1443 paired extrema over1437; execute no Tensor request."""
from pathlib import Path
import hashlib,json,os,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=B/"rankn-i64-cumextrema-draft-v1/source-v2"
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_v2"
P=B/"HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
OUT=B/"rankn-i64-cumextrema-draft-v1/native-build-v2"
SOURCE="fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0"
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
 contract=json.loads(read(Q/"source-contract.json","ba0ba59cf1d2afdadb3dbdbd372cc30a438987b90cff54033f741454adf7af5f"))
 need(contract["source_sha256"]==SOURCE and contract["functions"]==1443 and not contract["compiler_executed"]and not contract["native_executed"],"own SOURCE identity and scope")
 report=json.loads(read(S/"report.json","7ed37b573e30d6183f7444632e3cb0d475ef18a3f14e7c26d08c244b87ea715c"))
 auth=json.loads(read(S/"actual-authority-raw-v1.json","ca3368b7aae8e641d9a16440ad827db1ef5e3541081c604d32ea8889cadfd074"))
 status=json.loads(auth["terminal_raw"]);launch=json.loads(auth["launch_raw"]);page=json.loads(auth["output_pages_raw"][0])
 job="1a26a5b9221-10ced-efbd"
 need(auth["job_id"]==status["job_id"]==launch["job"]["id"]==page["job_id"]==job,"own complete original H SOURCE job")
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_durable"]and status["output_complete"]and not status["timed_out"]and not status["cancelled"],"actual source success")
 need(len(auth["output_pages_raw"])==1,"exact one actual SOURCE output page")
 for kind in("stdout","stderr"):
  stream=page[kind];data=stream["text"].encode()
  need(stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(data)==status["log_bytes"][kind]["stored"]==status["log_bytes"][kind]["seen"]and stream["eof"]and data==bytes.fromhex(stream["bytes_hex"])and not status["log_truncated"][kind]and status["log_synced"][kind]and status["log_errors"][kind]is None,"whole original SOURCE stream")
 need(not page["stderr"]["text"]and json.loads(page["stdout"]["text"])==report,"source report equals actual whole stdout")
 need(report["source_sha256"]==SOURCE and report["functions"]==1443 and report["source_variants"]==20 and report["source_refusals"]==40 and report["units_planned"]==28,"whole fixed source gates")
 partition=json.loads(read(S/"partition/partition.json","fb4e76c170de67bbe309cba8564f28f0480753ef27749ce4b3c1bf2bf93e260e"))
 need(partition["functions"]==1443 and partition["source_sha256"]==SOURCE and partition["units_planned"]==28 and partition["complete_core_bodies_matched"]==1443 and not partition["compiler_executed"]and not partition["runtime_executed"],"unchanged partitioner actual28 source-only units")
 need(set(partition["module_dependencies"])=={"owners","rng03"}|{"rankn_i64_cumextrema1443_%02d"%i for i in range(26)},"exact actual26 core units and two original support units")
 read(S/"partition/manifest.json","97723dee58983427e0b54e1c57d2dad4c4097e001f14d1cd22ce42d7993ea8ce")
 composer=mod(Q/"compose.py","2837a02f90a2c39cc215f18d79b00456e1268eee972a7fb0f91eaaccb3cfa968","scope_cumextrema1443_cold_source")
 proof=composer.verify_source(raw)
 need(proof["complete_parent_inverse"]and proof["functions"]==1443 and proof["unchanged_parent_functions"]==1436,"own complete parent inverse")
 need(proof["parent_source_sha256"]=="8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9"and proof["whole_prior157_inverse_sha256"]=="c5d752c4e6e04ba17c208c045289a2686cd0206ada5fa434921d80447ee7bdc0"and proof["five_prior157_kernel_bodies_unchanged"]and not proof["parent_qualification_transferred"]and not proof["prior157_qualification_transferred"],"whole published1437 and historical157 source inverses without qualification transfer")
 for path,pin in proof["inputs"].items():need(len(read(path,pin["sha256"]))==pin["bytes"],"complete transitive source binding")
 info=os.statvfs(OUT.parent);free=info.f_bavail*info.f_frsize;need(free>=16*(1<<30),"unchanged 16GiB minimum free capacity")
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
 linker=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker")
 read(compiler,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
 read(linker,"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")
 builder=mod(P/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","scope_cumextrema1443_exact_builder")
 argv=["--manifest",str(S/"partition/manifest.json"),"--source-root",str(S/"partition"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(OUT)]
 admission=dict(schema="heptatorch.cumextrema1443.own-cold-admission.v1",source_sha256=SOURCE,source_job=job,free_bytes=free,minimum_free_bytes=16*(1<<30),controller_sha256=sha(own),builder_sha256=sha(read(P/"build_portable.py")),argv=argv,no_native_qualification_transferred=True,no_Tensor_execution=True)
 write(OUT.parent/"cold-v2-admission.json",js(admission))
 code=builder.main(argv);need(code==0,"own original complete build")
 built=json.loads(read(OUT/"build.json"))
 need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["source_sha256"]==SOURCE and built["functions"]==1443 and built["units_planned"]==28 and built["complete_core_bodies_matched"]==1443 and not built["objects_reused"]and not built["result_executable_executed"]and built["all_inputs_unchanged"],"own actual28 compiler objects and link")
 need(len(built["processes"])==29 and all(p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 for p in built["processes"]),"all29 actual native tool outcomes")
 image=read(OUT/"heptatorch",built["native_sha256"]);need(len(image)==built["native_bytes"],"own executable complete bytes")
 for path,(data,mode)in list(WATCH.items()):need(read(path,sha(data))==data and WATCH[path][1]==mode,"all original source/tool bytes and modes unchanged")
 result=dict(status="PASS_OWN_CUMEXTREMA1443_COLD_BUILD_ONLY",source_sha256=SOURCE,source_bytes=len(raw),functions=1443,units=28,tool_processes=29,build_sha256=sha(read(OUT/"build.json")),native_sha256=sha(image),native_bytes=len(image),objects_reused=False,Tensor_executed=False,Torch_executed=False,full_upstream_contract_qualified=False)
 write(OUT/"own-controller-report.json",js(result));write(OUT/"controller-input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}));write(OUT/"own-cold-controller.py",own)
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
