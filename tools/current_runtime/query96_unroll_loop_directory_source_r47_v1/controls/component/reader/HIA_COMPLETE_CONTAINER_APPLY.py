import hashlib,json,pathlib,resource,signal,sys,time,types
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(60)
start=time.monotonic();root=pathlib.Path("/home/qq/HeptaTorch-work/r47-integer148-diagnostics160-component-root-v1")
out=pathlib.Path("/home/qq/HeptaTorch-work/r47-integer148-whole-container-application-root-v2");assert not out.exists();out.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def guard(e,a):
 if e in ("subprocess.Popen","os.system","os.fork","os.forkpty") or e.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source application only")
sys.addaudithook(guard)
p=root/"HIA_APPLY.py";m=types.ModuleType("HIA_APPLY");m.__file__=str(p);exec(compile(p.read_bytes(),str(p),"exec"),m.__dict__)
spec=json.loads((root/"HIA_PATCH_SPEC.json").read_bytes())
ix=json.loads(pathlib.Path("/home/qq/HeptaTorch-work/r47-complex-leaf-cfg-repair-precision-v1/proposal-v2/STATIC_SOURCE_INDEX.json").read_bytes())
sources={"original11000d":spec["runtime"],"owner":spec["owner"],"repaired0ebe":ix["source82"]["tools/current_runtime/source/runtime.hepta"]}
rows=[]
for kind,e in sources.items():
 b=pathlib.Path(e["path"]).read_bytes();assert pin(b)=={k:e[k] for k in ("bytes","sha256")}
 a=m.apply(b,kind,spec);old,new=m.function_pair(spec);assert a.count(new)==1 and a.replace(new,old,1)==b and len(a)-len(b)==334
 rejected=0
 for bad in (b+b"\n",a):
  try:m.apply(bad,kind,spec)
  except ValueError:rejected+=1
  else:raise AssertionError("invalid full container accepted")
 rows.append(dict(kind=kind,input=e,before=pin(b),after=pin(a),complete_inverse=True,rejected=rejected))
 assert pathlib.Path(e["path"]).read_bytes()==b
report=dict(status="PASS_THREE_PINNED_COMPLETE_HIA_CONTAINERS",rows=rows,elapsed_seconds=time.monotonic()-start,timeout_seconds=60,memory_limit_bytes=1073741824,source_gate_pending=True,compiler_executed=False,native_executed=False,files_modified=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(out/"REPORT.json").write_bytes(raw);(out/"APPLY_CHECK.py").write_text(sys.orig_argv[-1]);print(json.dumps(dict(report=dict(path=str(out/"REPORT.json"),**pin(raw)),status=report["status"],elapsed_seconds=report["elapsed_seconds"]),sort_keys=True))
