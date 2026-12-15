import ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12)
os.umask(0o077)
BASE=Path("/data/heptatorch-1b03-unified2191-src-v1")
BUILD=Path("/data/heptatorch-1b03-unified2191-build-v1")
ROOT=Path("/data/heptatorch-1b03-owned-sgd2191-v1")
SOURCE=ROOT/"source";PREP=ROOT/"preparation"
SOURCE_SHA="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d"
NATIVE_SHA="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"
def need(v,m):
 if not v:raise ValueError(m)
def raw(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary source "+str(p))
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))and len(b)==a.st_size,"stable complete source")
 return b
def identity(p):
 b=raw(p);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=stat.S_IMODE(Path(p).stat().st_mode))
def content_identity(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def dump(p,v):
 with Path(p).open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def unpack(v):
 if isinstance(v,dict)and v.get("status")=="fulfilled":return unpack(v["value"])
 if isinstance(v,dict)and v.get("structuredContent")is not None:return v["structuredContent"]
 if isinstance(v,dict)and isinstance(v.get("content"),list):return json.loads("".join(x["text"]for x in v["content"]if x["type"]=="text"))
 return v
payload=json.loads(sys.stdin.buffer.read())
ROOT.mkdir(exist_ok=False);PREP.mkdir();SOURCE.mkdir()
for fd,name in((1,"stdout"),(2,"stderr")):
 f=os.open(str(PREP/name),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.dup2(f,fd);os.close(f)
dump(PREP/"input.json",payload);(PREP/"source.py").write_text(payload["staging_source"])
report=dict(schema="heptatorch.unified2191-owned-sgd.strict-stream-v2-independent-source-stage.v1",status="RUNNING",git_commit="f2dec02a73dd5c9d00f3eda3c33b09a230d31e56",source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,native_executed=False,Torch_executed=False)
try:
 a=unpack(payload["build_authority"]);streams=unpack(payload["build_complete_streams"])
 need(a["job_id"]==streams["job_id"]=="1a2793be8cb-10ced-1d13d"and a["state"]=="succeeded"and a["exit_code"]==0 and a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"],"actual fixed upstream build")
 for c in("stdout","stderr"):
  s=streams[c];need(s["eof"]and s["offset"]==s["next_offset"]==s["size"]==0 and s["text"]==s["bytes_hex"]=="","complete original quiet build streams")
 base_manifest=BASE/"unified2191-staging.json";base_raw=raw(base_manifest)
 need(hashlib.sha256(base_raw).hexdigest()=="24f40639704172082827541fdfe186023b2329cc714416dabb2fbd054f5bb03c","whole exact488 source manifest")
 base=json.loads(base_raw);need(base["status"]=="PASS_COMPLETE_UNIFIED2191_SOURCE_STAGE"and len(base["files"])==base["source_files"]==488,"complete original source population")
 (PREP/"upstream-source-staging.json").write_bytes(base_raw)
 inv_raw=raw(BUILD/"fresh-build-inventory.json")
 need(hashlib.sha256(inv_raw).hexdigest()=="499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825","whole exact527 build inventory")
 inv=json.loads(inv_raw);need(len(inv)==527,"all original build artifacts")
 (PREP/"upstream-build-inventory.json").write_bytes(inv_raw)
 driver=raw(BUILD/"driver-report.json")
 need(len(driver)==11867 and hashlib.sha256(driver).hexdigest()=="e3da911a53fcfd1c1673dc7fe1e8e98a2ec8e00188adc539b944d0807da0b244","whole original build driver")
 (PREP/"upstream-driver-report.json").write_bytes(driver)
 need(os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize>=10*(1<<30),"independent data capacity")
 sources={}
 for name,pin in base["files"].items():
  relative=Path(name);need(not relative.is_absolute()and".."not in relative.parts and str(relative)==name,"contained base source")
  p=BASE/relative;need(identity(p)=={k:pin[k]for k in("bytes","sha256","mode")},"original source bytes and mode")
  target=SOURCE/relative;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb")as f:f.write(raw(p))
  target.chmod(pin["mode"]);need(identity(target)==identity(p),"complete independent source copy")
  sources[name]=dict(**identity(target),origin="unchanged_complete488_stage")
 for name,item in payload["files"].items():
  relative=Path(name);need(not relative.is_absolute()and".."not in relative.parts and str(relative)==name,"contained fixed Git source")
  body=item["content"].encode();row=content_identity(body)
  need(row["git_blob_sha1"]==item["git_blob_sha1"],"whole exact fixed Git blob "+name)
  target=SOURCE/relative;target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():need(raw(target)==body,"existing dependency must already equal fixed source")
  else:
   with target.open("xb")as f:f.write(body)
   target.chmod(0o644)
  if target.suffix==".py":ast.parse(body,filename=str(target));compile(body,str(target),"exec",dont_inherit=True,optimize=0)
  sources[name]=dict(**identity(target),git_blob_sha1=row["git_blob_sha1"],origin=item["origin"])
 for name,pin in inv.items():
  p=BUILD/"fresh"/name;need(identity(p)==pin,"all527 actual fresh-build bytes and modes")
 found={str(p.relative_to(BUILD/"fresh"))for p in(BUILD/"fresh").rglob("*")if p.is_file()or p.is_symlink()}
 need(found==set(inv),"complete original build file census")
 # Preserve v1 completely and derive an independent v2 package.
 old_package=SOURCE/"tests/unified_owned_sgd_v1"
 package=SOURCE/"tests/unified_owned_sgd_stream_v2"
 package.mkdir(exist_ok=False)
 for old_path in sorted(old_package.rglob("*")):
  if old_path.is_dir():continue
  relative=old_path.relative_to(old_package);target=package/relative
  target.parent.mkdir(parents=True,exist_ok=True)
  body=raw(old_path)
  if str(relative)=="stream_store.py":body=payload["fixed_stream"].encode()
  elif str(relative)=="README.md":body=payload["v2_readme"].encode()
  with target.open("xb")as f:f.write(body)
  target.chmod(0o644)
  if target.suffix==".py":ast.parse(body,filename=str(target));compile(body,str(target),"exec",dont_inherit=True,optimize=0)
  sources[str(target.relative_to(SOURCE))]=dict(**identity(target),**{"git_blob_sha1":content_identity(body)["git_blob_sha1"]},origin="explicit_v2_adapter"if str(relative)in("stream_store.py","README.md")else"unchanged_f2dec02a_wrapper_or_original")
 reconstructed=raw(package/"stream_store.py").decode()
 for change in reversed(payload["stream_inverse"]["changes"]):
  need(reconstructed.count(change["after"])==1,"unique entire adapter inverse")
  reconstructed=reconstructed.replace(change["after"],change["before"],1)
 need(reconstructed.encode()==raw(old_package/"stream_store.py"),"entire original adapter reconstructed")
 need(content_identity(raw(package/"stream_store.py"))==payload["stream_inverse"]["fixed_adapter"],"exact controlled v2 adapter")
 dump(package/"stream-inverse.json",payload["stream_inverse"])
 sources[str((package/"stream-inverse.json").relative_to(SOURCE))]=dict(**identity(package/"stream-inverse.json"),origin="complete_explicit_five_edit_inverse")
 for old_path in sorted(old_package.rglob("*")):
  if old_path.is_file()and old_path.name not in("stream_store.py","README.md"):
   need(raw(package/old_path.relative_to(old_package))==raw(old_path),"all original wrappers and22 files byte identical")
 sys.path.insert(0,str(package))
 spec=importlib.util.spec_from_file_location("gate_support",package/"gate_support.py");G=importlib.util.module_from_spec(spec);sys.modules["gate_support"]=G
 exec(compile(raw(package/"gate_support.py"),str(package/"gate_support.py"),"exec",dont_inherit=True,optimize=0),G.__dict__)
 inputs=G.Inputs();original,specification=G.frozen(inputs)
 binding=G.bind_build(inputs,BUILD/"fresh/native/heptatorch",SOURCE_SHA,NATIVE_SHA)
 need(binding["functions"]==2191 and binding["units"]==40 and binding["compiler_linker_processes"]==41 and binding["unchanged_owner_role_bodies"]==12,"complete actual current build and original roles")
 need(original["file_count"]==22 and original["total_bytes"]==231729 and G.SELECTED==list(range(1,14))+[15,18,19],"whole original recipe and source population")
 need(hashlib.sha256(raw(SOURCE/"tests/common2019_base270_v1/reference.py")).hexdigest()=="3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954","exact external complete private checker")
 need(hashlib.sha256(raw(SOURCE/"tests/rankn_float_copysign_v1/reference_environment.py")).hexdigest()=="04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1","exact entire private verifier")
 inputs.recheck()
 for name,pin in base["files"].items():need(identity(BASE/name)=={k:pin[k]for k in("bytes","sha256","mode")},"whole original488 sources unchanged")
 for name,pin in sources.items():need(identity(SOURCE/name)=={k:pin[k]for k in("bytes","sha256","mode")},"whole independent sources unchanged")
 need({str(p.relative_to(SOURCE))for p in SOURCE.rglob("*")if p.is_file()or p.is_symlink()}==set(sources),"complete independent source census")
 dump(PREP/"source-files.json",sources);dump(PREP/"original-sgd-build-binding.json",binding)
 report.update(status="PASS_COMPLETE_INDEPENDENT_SGD_SOURCE_STAGE_AND_ORIGINAL_BUILD_BINDING_ONLY",source_files=len(sources),base_source_files=488,all_original_base_sources_unchanged=True,original_sgd_sources=22,original_sgd_source_bytes=231729,complete_fresh_build_files=527,current_binding=binding,private_installation_modified=False,original_sgd_predicates_modified=False,strict_stream_adapter=payload["stream_inverse"]["fixed_adapter"],entire_original_adapter_byte_inverse=True,original_v1_package_unchanged=True,all42_workers_pending=True,actual_Torch_collection_pending=True,complete_native21_qualification_pending=True)
except BaseException as e:
 report.update(status="FAIL_INDEPENDENT_SGD_STAGE",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()));raise
finally:dump(PREP/"report.json",report)
print(json.dumps(report,sort_keys=True))
