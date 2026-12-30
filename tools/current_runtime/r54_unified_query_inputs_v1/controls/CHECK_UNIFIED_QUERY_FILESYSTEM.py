import hashlib,json,os,pathlib,resource,subprocess,sys,types
P=pathlib.Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge");D=P/"query-unified-v1";E=D/"prepared";B=D/"filesystem-checks-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def ident(r):return {k:r[k]for k in("bytes","sha256")}
if len(sys.argv)>1 and sys.argv[1]=="--child":
 case=sys.argv[2];root=B/case/"fs";meta=json.loads((B/case/"CASE.json").read_bytes());physical=lambda p:root/str(p).lstrip("/")
 class MappedPath(type(pathlib.Path())):
  def read_bytes(self):return physical(self).read_bytes()
  def read_text(self,*a,**kw):return physical(self).read_text(*a,**kw)
  def open(self,*a,**kw):return physical(self).open(*a,**kw)
  def mkdir(self,*a,**kw):return physical(self).mkdir(*a,**kw)
  def stat(self,*a,**kw):return physical(self).stat(*a,**kw)
  def lstat(self):return physical(self).lstat()
  def exists(self,**kw):return physical(self).exists(**kw)
  def is_symlink(self):return physical(self).is_symlink()
 class OS:
  def __getattr__(self,n):return getattr(os,n)
  def open(self,path,flags,mode=0o777,*,dir_fd=None):
   if dir_fd is None and str(path).startswith("/"):path=physical(path)
   return os.open(path,flags,mode,dir_fd=dir_fd)
 q=meta["request"];source=physical(q["controller"]["path"]).read_bytes();assert pin(source)==ident(q["controller"])
 m=types.ModuleType("production_original_query_materializer");m.__file__=q["controller"]["path"];exec(compile(source,m.__file__,"exec"),m.__dict__)
 m.Path=MappedPath;m.os=OS();old_module=m.module
 def module(name,raw,path):
  value=old_module(name,raw,path);value.Path=MappedPath;return value
 m.module=module
 resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
 sys.argv=[m.__file__,"--request",meta["request_path"],"--request-sha256",meta["request_pin"]["sha256"]]
 m.main();raise SystemExit(0)
assert not B.exists();B.mkdir()
delivery=json.loads((E/"EXACT_MATERIALIZATION_DELIVERY.json").read_bytes());q0=json.loads((E/"REQUEST.json").read_bytes());output=q0["output"]
cases=[("positive",None),("existing_target","new isolated create-only directory"),("changed_payload","all complete bundle bytes"),("missing_asset","exact target and full assets"),("missing_factory_step","all seven exact current factory edits"),("wrong_source_endpoint","exact canonical current endpoint")]
results=[]
for name,expected in cases:
 case=B/name;fs=case/"fs";fs.mkdir(parents=True);q=json.loads((E/"REQUEST.json").read_bytes())
 values={r["name"]:r["whole_utf8"].encode()for r in delivery["files"]}
 assets=json.loads(values["QUERY_ASSETS.json"]);extra=json.loads(values["QUERY_ANCILLARY.json"])
 if name=="changed_payload":assets["files"][0]["utf8"]+="\n"
 if name=="missing_asset":assets["files"].pop()
 if name=="missing_factory_step":
  row=next(x for x in extra["files"]if x["name"]=="WHOLE_MODEL_INVERSE.json");x=json.loads(row["utf8"]);x["factory_source_inverse"]["edits"].pop();raw=enc(x);row["utf8"]=raw.decode();row.update(pin(raw))
 if name=="wrong_source_endpoint":
  row=next(x for x in extra["files"]if x["name"]=="PAGE_CURSOR_QUERY_INPUTS.json");x=json.loads(row["utf8"]);x["current_endpoint"]["source_index"]["path"]+=".wrong";raw=enc(x);row["utf8"]=raw.decode();row.update(pin(raw))
 values["QUERY_ASSETS.json"]=enc(assets);values["QUERY_ANCILLARY.json"]=enc(extra)
 q["asset_bundle"].update(pin(values["QUERY_ASSETS.json"]));q["ancillary_bundle"].update(pin(values["QUERY_ANCILLARY.json"]));values["REQUEST.json"]=enc(q)
 for r in delivery["files"]:
  p=fs/r["path"].lstrip("/");p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(values[r["name"]])
 request_path=next(r["path"]for r in delivery["files"]if r["name"]=="REQUEST.json")
 out=fs/output.lstrip("/")
 if name=="existing_target":out.mkdir();(out/"sentinel.original").write_bytes(b"retain original existing output\n")
 meta=dict(request=q,request_path=request_path,request_pin=pin(values["REQUEST.json"]),production_controller_unchanged=True)
 (case/"CASE.json").write_bytes(enc(meta))
 result=subprocess.run([sys.executable,"-I","-S","-B",__file__,"--child",name],capture_output=True,timeout=35)
 (case/"stdout.log").write_bytes(result.stdout);(case/"stderr.log").write_bytes(result.stderr)
 if expected is None:
  assert result.returncode==0,result.stderr.decode()
  for r in assets["files"]+extra["files"]:
   actual=(out/r["name"]).read_bytes();assert pin(actual)==ident(r)
  assert (out/"QUERY_ASSET_UNIT_BINDING.json").read_bytes()==(E/"QUERY_ASSET_UNIT_BINDING.json").read_bytes()
  report=json.loads((out/"MATERIALIZATION_REPORT.json").read_bytes())
  assert len(report["written_files"])==len(report["all27_complete_readbacks"])==27
  assert report["resource"]==dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912)
  assert report["SOURCE_executed"]is False and report["model_executed"]is False
  detail=dict(full_payload_files=27,binding_exact=True,report=pin((out/"MATERIALIZATION_REPORT.json").read_bytes()),elapsed_ns=report["elapsed_ns"],cpu_ns=report["cpu_ns"],maxrss_kib=report["maxrss_kib"])
 else:
  assert result.returncode!=0 and expected.encode()in result.stderr,(name,result.returncode,result.stderr)
  if name=="existing_target":assert sorted(p.name for p in out.iterdir())==["sentinel.original"]and(out/"sentinel.original").read_bytes()==b"retain original existing output\n"
  else:assert not out.exists(),name
  detail=dict(exact_refusal=expected,created_no_output=True if name!="existing_target"else None,preserved_existing_exact=True if name=="existing_target"else None)
 results.append(dict(name=name,exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr),production_main_actually_executed=True,**detail))
report=dict(schema="r54.unified-query.production-main-filesystem-validation.v1",controller=pin((E/"MATERIALIZE.py").read_bytes()),status="PASS_PRODUCTION_MAIN_ALL27_AND_FIVE_REFUSALS",all_original_production_helper_bodies_used=True,production_code_not_edited=True,fixture_only_logical_path_to_local_filesystem_mapping=True,all27_full_bytes_and_exact_binding=True,cases=results,H_executed=False,models_executed=False,full_SOURCE_admission=None)
(D/"FILESYSTEM_LOCAL_CHECK.json").write_bytes(enc(report))
print(json.dumps(report,sort_keys=True))
