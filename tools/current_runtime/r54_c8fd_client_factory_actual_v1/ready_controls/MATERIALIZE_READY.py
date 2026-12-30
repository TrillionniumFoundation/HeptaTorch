"""Materialize seven exact original32-bound metadata files; no full factory run."""
import ast,hashlib,json,os,resource,signal,stat,sys,types
from pathlib import Path,PurePosixPath
FIXED=json.loads("{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1\",\"numeric_root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1\",\"bundle\":{\"bytes\":58595,\"sha256\":\"16f9170c912adf2f3d18d548b2fac3efc8223973470a13c7ad19e371bcc09002\"},\"files\":{\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/BOUND_REQUESTS_PROOF.json\":{\"bytes\":9171,\"sha256\":\"b0d793a0976daa8229759e0ebef15f72f41ec59ca091fc800ffd7ed029090747\",\"git_blob\":\"e5ff483fac5b628edf768498f5de443dce33b82d\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/CALLER_REQUEST.ready.json\":{\"bytes\":4308,\"sha256\":\"5d95c1cb9c0d78c4b46b8bf9d05bde3414f0c48cacc218060bbf41703671df29\",\"git_blob\":\"efaf42710ee42c902d18ef72ae071be84ff657c0\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/CALLER_REQUEST_READY_WHOLE_INVERSE.json\":{\"bytes\":8955,\"sha256\":\"16c6e046721591d0f845e2c97120d463bbdf3f71676c80f38c930c67900cc82f\",\"git_blob\":\"b1094bb38429955b324497db5a53ff61ddb1bba9\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/FACTORY_REQUEST.ready.json\":{\"bytes\":3443,\"sha256\":\"30e6b9815352879a0df2e45181ef982b92f17412c3c84ac04a385cfce9835a75\",\"git_blob\":\"d9c1a2d8840d430fffa68075b52786420a426e91\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/FACTORY_REQUEST_READY_WHOLE_INVERSE.json\":{\"bytes\":7501,\"sha256\":\"a3c0e592d9fd34b62788f0c53324a5d8069883cd54ceb3c4b57f13241577b433\",\"git_blob\":\"d93e1647b80e40ee802c7a191057e43e2bc7cf38\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/LAUNCH.ready.json\":{\"bytes\":5342,\"sha256\":\"a07a1f9a5f24009775142a8c5eaae56c66bb7bf0966db42b4b339edeaa64a195\",\"git_blob\":\"8cb8d125497c1dd5f0d58082e6d98e23f7680d3d\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/LAUNCH_READY_WHOLE_INVERSE.json\":{\"bytes\":11484,\"sha256\":\"a26d72c655e609495edd6cdbb2d52b78c90b67880bc692bbb9936544bd5b510e\",\"git_blob\":\"49deef84afd62d59969030d3702d2bda4c24efcb\"}},\"prior_runner_names\":[\"BIND_READY_REQUESTS.py\",\"BIND_READY_REQUESTS.unbound.json\",\"BIND_READY_REQUESTS_WHOLE_INVERSE.json\",\"CALLER_REQUEST.unbound.json\",\"CLIENT_BINDING_INTERFACE.original.json\",\"CONTROL_CONTRACT.json\",\"LAUNCH.unbound.json\",\"MATERIALIZATION_REPORT.json\",\"ORIGINAL3043_QUALIFIED_COMMAND.unbound.json\",\"ORIGINAL_BUNDLE.json\",\"ORIGINAL_NO_EFFECTS.py\",\"ORIGINAL_RUN_GENUINE_COLLECTOR.py\",\"RUN_CLIENT_FACTORY.py\",\"RUN_CLIENT_FACTORY_WHOLE_INVERSE.json\"],\"prior_numeric_names\":[\"CLIENT_BINDING.template.py\",\"CLIENT_BINDING_FACTORY.py\",\"CLIENT_BINDING_TEMPLATE_WHOLE_INVERSE.json\",\"CLIENT_ENDPOINT.unbound.json\",\"FACTORY_REQUEST.unbound.json\",\"ORIGINAL_SOURCE_COLD_CLIENT_BINDING.py\",\"ORIGINAL_SOURCE_COLD_CLIENT_ENDPOINT.json\"],\"binder\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/BIND_READY_REQUESTS.py\",\"bytes\":8560,\"sha256\":\"c31546131865f7890cd0a6049519d241d105c035f78dc8eed1261c6d4d898f21\"},\"guard\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/ORIGINAL_NO_EFFECTS.py\",\"bytes\":2346,\"sha256\":\"54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9\"},\"binding_input\":{\"schema\":\"r54.c8fd.client-factory.bind-ready-inputs.v1\",\"ready\":true,\"original32_report\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-r54-c8fd-source-v5-actual-v2/REPORT.json\",\"bytes\":902295,\"sha256\":\"800d2865d8d766672020a51926d03ec6e92d7ad5c9a16b857406ffb91aae2468\"},\"resource_profile\":\"original32_full_result\"},\"metadata_inputs\":[{\"bytes\":902295,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-r54-c8fd-source-v5-actual-v2/REPORT.json\",\"sha256\":\"800d2865d8d766672020a51926d03ec6e92d7ad5c9a16b857406ffb91aae2468\"},{\"bytes\":3635,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/CALLER_REQUEST.unbound.json\",\"sha256\":\"35f13272802b6b1b4aad8639f368d735c1e288936d674e219349429283e72bd8\"},{\"bytes\":4632,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/LAUNCH.unbound.json\",\"sha256\":\"0de542979e38d5d72c49b26e01040239118d125810fba778c20bac99cfad1363\"},{\"bytes\":3198,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/FACTORY_REQUEST.unbound.json\",\"sha256\":\"af6b9d8887e06d349e7e757543082bc808444e02f4fde104f749d7bf14d07e40\"}],\"required_existing_rows\":[{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-r54-c8fd-source-v5-actual-v2/REPORT.json\",\"bytes\":902295,\"sha256\":\"800d2865d8d766672020a51926d03ec6e92d7ad5c9a16b857406ffb91aae2468\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/BIND_READY_REQUESTS_WHOLE_INVERSE.json\",\"bytes\":19175,\"sha256\":\"b775b0690fafd9171e8c8aa075d1efe4e3be9eb3892577b4811e512bbd953467\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/BIND_READY_REQUESTS.py\",\"bytes\":8560,\"sha256\":\"c31546131865f7890cd0a6049519d241d105c035f78dc8eed1261c6d4d898f21\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/BIND_READY_REQUESTS.unbound.json\",\"bytes\":138,\"sha256\":\"9e3eab2aa8b70cb9cad11e66ca36d893ebeb900c36d8dba88227b8c882968ae4\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/CALLER_REQUEST.unbound.json\",\"bytes\":3635,\"sha256\":\"35f13272802b6b1b4aad8639f368d735c1e288936d674e219349429283e72bd8\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/CLIENT_BINDING_INTERFACE.original.json\",\"bytes\":8093,\"sha256\":\"02d7e4f5ed2cb4b5f2d8960c5c62e98efa88ccefca3a73fd0753e6921a5bf97b\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/CONTROL_CONTRACT.json\",\"bytes\":15294,\"sha256\":\"3bd03b516ffa3253acb2475f04461b2312392902d5e591922b940684aa2c61d4\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/LAUNCH.unbound.json\",\"bytes\":4632,\"sha256\":\"0de542979e38d5d72c49b26e01040239118d125810fba778c20bac99cfad1363\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/MATERIALIZATION_REPORT.json\",\"bytes\":11606,\"sha256\":\"a8a6533c76eb6095212d8b9ea5a5dcc0c5e11e7c7957e52b6c8b3564404f0106\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/ORIGINAL_BUNDLE.json\",\"bytes\":315862,\"sha256\":\"fefb2d7218cacb22459e5b715956f53c00e965bea90fe0ebb25cbf0ceefd1e0a\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/ORIGINAL_NO_EFFECTS.py\",\"bytes\":2346,\"sha256\":\"54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/ORIGINAL_RUN_GENUINE_COLLECTOR.py\",\"bytes\":18446,\"sha256\":\"d0157aaf4889e4c9904cc4e6d9f0f92724d54e66d9fc82e7875464c4f87437d6\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/ORIGINAL3043_QUALIFIED_COMMAND.unbound.json\",\"bytes\":1584,\"sha256\":\"d4387d9e01778a75140bc8cb6e5e83096d77b84bf6fd8fd6cf4848da5ea859a4\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/RUN_CLIENT_FACTORY_WHOLE_INVERSE.json\",\"bytes\":96608,\"sha256\":\"0453033cea798d40794563d40f0570ed9b4643f6fc2fdb89363e1929608c5329\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/RUN_CLIENT_FACTORY.py\",\"bytes\":30353,\"sha256\":\"98cb057bc4850a9ac3ab042da28ae37fe607aae92134eff728b43d189a74837f\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/CLIENT_BINDING_FACTORY.py\",\"bytes\":23142,\"sha256\":\"f636ed5c95d4d20e6bfcc17d8919c395ede1e149ee87f7804d58e75201a3dea1\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/CLIENT_BINDING_TEMPLATE_WHOLE_INVERSE.json\",\"bytes\":31389,\"sha256\":\"73ca632d5e698f2a993b54310bb42415c7eececa04de823e63195367d96ccc35\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/CLIENT_BINDING.template.py\",\"bytes\":9052,\"sha256\":\"10f80f8d0d91452e81249dba5c0c92056812156c1653c32d4d4358637e028cfd\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/CLIENT_ENDPOINT.unbound.json\",\"bytes\":1633,\"sha256\":\"27e043e3e70aa9b0337ac1f24fbbe80f17768893f10a35c970ce05372c8d5d6f\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/FACTORY_REQUEST.unbound.json\",\"bytes\":3198,\"sha256\":\"af6b9d8887e06d349e7e757543082bc808444e02f4fde104f749d7bf14d07e40\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/ORIGINAL_SOURCE_COLD_CLIENT_BINDING.py\",\"bytes\":5788,\"sha256\":\"7703507643e97851b363bb487b6a4b1f6d5dfc23dc199204835d0ffd1f3363c1\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/ORIGINAL_SOURCE_COLD_CLIENT_ENDPOINT.json\",\"bytes\":1868,\"sha256\":\"e06ea7b6663398908908f8657753efe033ed117dc3b23bf04d3d93a0bc7aebc5\"}]}")
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def ordinary(p):
 p=Path(p);need(p.is_absolute() and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p
def fsync_dir(p):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def put(root,name,b):
 need(str(PurePosixPath(name))==name and "/"not in name and name not in(".",".."),"fixed filename")
 p=ordinary(root/name)
 with p.open("xb")as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==b and p.lstat().st_nlink==1,"whole new control")
 return dict(path=str(p),**pin(b))
def stable_read(r):
 global READ_CALLS
 need(type(r)is dict and all(k in r for k in("path","bytes","sha256")),"full source input")
 p=Path(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts and type(r["bytes"])is int and r["bytes"]>=0,"absolute regular input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==r["bytes"],"whole ordinary pinned input")
   with os.fdopen(fd,"rb",closefd=False)as f:b=f.read(r["bytes"]+1)
   after=os.fstat(fd);named=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   stamp=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,s.st_mode,s.st_uid,s.st_gid)
   need(stamp(before)==stamp(after)==stamp(named)and pin(b)==ident(r),"whole stable input bytes and directory entry")
  finally:os.close(fd)
 finally:os.close(parent)
 prior=READS.get(r["path"]);rr=dict(path=r["path"],**pin(b))
 need(prior is None or prior["row"]==rr,"one immutable identity per physical input")
 READS[r["path"]]=dict(row=rr,calls=1 if prior is None else prior["calls"]+1);READ_CALLS+=1
 return b
def tracked_read(r):
 b=stable_read(r)
 ORDERED_READS.append(dict(ordinal=len(ORDERED_READS)+1,requested=parse(enc(r)),complete_result=pin(b)))
 return b
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(name,b):
 ast.parse(b);m=types.ModuleType(name);exec(compile(b,name,"exec"),m.__dict__);return m
READS={}
READ_CALLS=0
ORDERED_READS=[]
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated ready materializer")
raw=sys.stdin.buffer.read(1048577);need(pin(raw)==FIXED["bundle"],"whole ready bundle under original read bound")
q=parse(raw);need(q["schema"]=="r54.c8fd.client-factory-ready-metadata-installation.v1"and len(q["files"])==7,"all seven ready metadata files")
files={}
for row in q["files"]:
 path=row["path"];need(path in FIXED["files"]and path not in files and str(Path(path).parent)==FIXED["root"],"closed seven ready destinations")
 b=row["whole_utf8"].encode();f=FIXED["files"][path]
 need(pin(b)==ident(f)==ident(row),"whole ready payload identity")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==f["git_blob"]==row["git_blob"],"exact ready Git object")
 parse(b);files[path]=b
need(set(files)==set(FIXED["files"]),"complete ready payload population")
root=ordinary(FIXED["root"]);numeric=ordinary(FIXED["numeric_root"])
need(root.is_dir()and numeric.is_dir(),"previous exact controls installed")
need({p.name for p in root.iterdir()}==set(FIXED["prior_runner_names"])and {p.name for p in numeric.iterdir()}==set(FIXED["prior_numeric_names"]),"closed preexisting controls names")
for path in files:need(not os.path.lexists(path),"every ready target absent before writes")
existing={r["path"]:tracked_read(r)for r in FIXED["required_existing_rows"]}
binder=existing[FIXED["binder"]["path"]];guard_raw=existing[FIXED["guard"]["path"]]
D=module("_frozen_ready_metadata_binder",binder);G=module("_original_ready_metadata_guard",guard_raw);guard=G.NoEffects()
with guard:result=D.derive(tracked_read,FIXED["binding_input"])
need(not guard.events and guard.stdout.getvalue()==guard.stderr.getvalue()==""and not guard.active,"pure metadata binder no writes processes or output")
for name,function in guard.saved_os.items():need(getattr(os,name)is function,"original OS callable restored")
need(len(result["files"])==7 and result["proof"]["complete_input_rows"]==FIXED["metadata_inputs"],"all complete bound metadata inputs")
generated={r["path"]:r["whole_utf8"].encode()for r in result["files"]}
need(set(generated)==set(files)and all(generated[p]==files[p]for p in files),"whole actual H derivation equals every frozen local ready byte")
need(result["proof"]["resource_profile"]=="original32_full_result"and result["proof"]["resource"]==dict(cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648),"explicit original32 execution boundary unchanged")
for row in [READS[p]["row"]for p in sorted(READS)]:tracked_read(row)
need({p.name for p in root.iterdir()}==set(FIXED["prior_runner_names"])and {p.name for p in numeric.iterdir()}==set(FIXED["prior_numeric_names"]),"original control populations unchanged before writes")
written={}
try:
 for path in sorted(files):
  p=Path(path);written[path]=put(p.parent,p.name,files[path])
 br=put(root,"READY_ORIGINAL_BUNDLE.json",raw)
 for row in [READS[p]["row"]for p in sorted(READS)]:tracked_read(row)
 for path in files:need(Path(path).read_bytes()==files[path],"whole seven ready outputs read back")
 report=dict(schema="r54.c8fd.client-factory-ready-metadata-materialization.v1",status="PASS_EXACT_SEVEN_READY_METADATA_FILES_ONLY",files=written,original_bundle=br,actual_original32_report=FIXED["binding_input"]["original32_report"],pure_binding_proof=result["proof"],
  complete_input_readback=dict(rows=[READS[p]for p in sorted(READS)],ordered_calls=ORDERED_READS,read_calls=READ_CALLS,all_inputs_reread_unchanged=True),
  materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),selected_factory_resource=result["proof"]["resource"],
  original_guard_events=guard.events,existing_controls_modified=False,complete_factory_executed=False,wrapper_executed=False,PREPARE_executed=False,compiler_or_linker_or_native_started=False,full3043_qualification=None,full_PyTorch_qualification=None)
 rr=put(root,"READY_MATERIALIZATION_REPORT.json",encoded(report))
 expected=set(FIXED["prior_runner_names"])|{Path(p).name for p in files}|{"READY_ORIGINAL_BUNDLE.json","READY_MATERIALIZATION_REPORT.json"}
 need({p.name for p in root.iterdir()}==expected and {p.name for p in numeric.iterdir()}==set(FIXED["prior_numeric_names"]),"closed complete materialized populations")
 fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
 print(json.dumps(dict(status=report["status"],report=rr,files=len(written),selected_factory_resource=report["selected_factory_resource"]),sort_keys=True),flush=True)
except BaseException as error:
 signal.alarm(0)
 failure=dict(schema="r54.c8fd.client-factory-ready-metadata-failure.v1",status="FAIL_READY_METADATA_NO_FACTORY_EXECUTION",error_type=type(error).__name__,error=str(error),written=written,existing_controls_modified=False,partial_new_files_retained=True,complete_factory_executed=False)
 if not os.path.lexists(root/"READY_MATERIALIZATION_FAILURE.json"):
  try:put(root,"READY_MATERIALIZATION_FAILURE.json",encoded(failure));fsync_dir(root)
  except BaseException:pass
 raise
