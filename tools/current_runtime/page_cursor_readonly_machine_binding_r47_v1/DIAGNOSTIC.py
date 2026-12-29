"""Exercise the complete reusable readonly machine binding; no compiler or native child."""
import ast,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
Q=json.loads("{\"binding\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/PAGE_CURSOR_READONLY_MACHINE_BINDING.py\",\"bytes\":9546,\"sha256\":\"45ffaf2d797df9f2423f09b643ddc2225500cec2a4401a7fbaabe7057ff45bd2\"},\"original_controller\":{\"bytes\":44522,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/PAGE_CURSOR_MACHINE_READBACK.py\",\"sha256\":\"69e30be4674fbdc93a1879c6bee7d6a5e29b4f059312919c2a243e87910bc1e5\"},\"original_prefix\":{\"bytes\":29000,\"sha256\":\"2d777baa9aa86bb10e04d2ca641fb925ca4eaecfcc02c6fd57c9e07d16cb4d30\"},\"endpoint\":{\"schema\":\"r47.page-cursor.readonly-original65-machine-binding.v1\",\"controller\":{\"bytes\":44522,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/PAGE_CURSOR_MACHINE_READBACK.py\",\"sha256\":\"69e30be4674fbdc93a1879c6bee7d6a5e29b4f059312919c2a243e87910bc1e5\"},\"machine_request\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/PAGE_CURSOR_MACHINE_REQUEST.ready.json\",\"bytes\":5527,\"sha256\":\"ff21d1c9c662302d1902429a5a15644c22b169d1dc77be79151dc302c1a632fc\"},\"actual_report\":{\"bytes\":236504,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-machine-actual-v1/REPORT.json\",\"sha256\":\"15a328f05bbd6466fb0fb5729033cbce13b4a6a95a801d4d8cd1d5d3e36f5dfb\"},\"actual_proof\":{\"compressed\":{\"bytes\":395350,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-machine-actual-v1/COMPLETE64_MACHINE_STACK_PROOF.json.zlib\",\"sha256\":\"89d317957a986ead1d3c6f1c86e1b96322e163a27702405e08e5bc05c484d776\"},\"decoded\":{\"bytes\":3905756,\"sha256\":\"ff99df74dc171365f23ff47fa53a136e7d43046a7fb857f43b010eb23c1f4372\"}},\"source_index\":{\"bytes\":41148,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-original65-actual-v1/DIAGNOSTIC_SOURCE_INDEX.json\",\"sha256\":\"38d66e1833ddf96197e2fd69e2da495cd771ce210c29102babdd801cc25d3b17\"},\"native\":{\"bytes\":16769024,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-original65-actual-v1/cold/heptatorch\",\"sha256\":\"7679d0be7d2a76966a968b04151d0361ef5c1dea7eef607c99f6c8c7b9036505\"},\"full_SOURCE_admission\":null},\"output\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-readonly-machine-binding-v1/actual-v1\"}")
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated asserted diagnostic")
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
signal.alarm(120)
out=Path(Q["output"]);out.mkdir(parents=True,exist_ok=False)
def put(name,b):
 if type(b)is not bytes:b=enc(b)
 path=out/name
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==b,"whole durable output");return dict(path=str(path),**pin(b))
started=time.monotonic();cpu=time.process_time()
R=dict(schema="r47.page-cursor.readonly-machine-binding-actual.v1",status="FAIL_CURRENT_READONLY_MACHINE_BINDING",binding=Q["binding"],endpoint=Q["endpoint"],native_executed=False,compiler_executed=False,linker_executed=False,full_SOURCE_admission=None,numerical_qualification=None)
try:
 control=Path(Q["original_controller"]["path"]).read_bytes();need(pin(control)=={k:Q["original_controller"][k]for k in("bytes","sha256")},"original whole machine reader")
 prefix=control[:Q["original_prefix"]["bytes"]];need(pin(prefix)==Q["original_prefix"],"whole original reader definitions")
 m=types.ModuleType("_original_machine_pinned_reader");exec(compile(prefix,Q["original_controller"]["path"],"exec"),m.__dict__)
 read=m.read;need(read(Q["original_controller"])==control,"original descriptor-bound fixed reader")
 binding=read(Q["binding"]);ast.parse(binding);module=types.ModuleType("_current_readonly_machine_binding");module.__file__=Q["binding"]["path"];exec(compile(binding,module.__file__,"exec"),module.__dict__)
 sys.addaudithook(m.audit)
 index,fact=module.verify_machine_only(read,Q["endpoint"])
 need(index==m.parse(read(Q["endpoint"]["source_index"]))and fact["all65_record_bytes_checked"]and fact["all_stack_paths_recomputed"],"complete actual endpoint and original machine predicates")
 raw=enc(fact);z=zlib.compress(raw,6);need(zlib.decompress(z)==raw,"complete binding fact roundtrip")
 fp=dict(compressed=put("COMPLETE_READONLY_MACHINE_FACT.json.zlib",z),decoded=pin(raw))
 R.update(status="PASS_CURRENT_READONLY_ORIGINAL65_MACHINE_BINDING_ONLY",fact=fp,source_index=Q["endpoint"]["source_index"],native=Q["endpoint"]["native"],stack=fact["stack"],input_count=fact["input_count"],exact_recomputed_proof=fact["exact_recomputed_proof"],all110_whole_files_checked=fact["all110_whole_files_checked"],all65_record_bytes_checked=True,all64_machine_frames_redecoded=True,all_stack_paths_recomputed=True)
except BaseException as error:R.update(error=dict(type=type(error).__name__,message=str(error)),traceback=traceback.format_exc())
R.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,resource=dict(memory_max_bytes=4294967296,cpu_limit_seconds=60,wall_alarm_seconds=120),maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
rp=put("REPORT.json",R)
print(json.dumps(dict(status=R["status"],report=rp,proof=R.get("fact"),error=R.get("error")),sort_keys=True),flush=True)
signal.alarm(0)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
