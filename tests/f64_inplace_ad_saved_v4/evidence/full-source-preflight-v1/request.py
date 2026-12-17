#!/usr/bin/env python3
"""Create-or-identically-verify the fixed v4 observer, then execute original imports and both complete help paths."""
import hashlib,importlib.util,json,os,resource,subprocess,sys,time,traceback,urllib.request
from pathlib import Path
D=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
HERE=D/"tests/f64_inplace_ad_saved_v4"
OUT=Path("/tmp/HeptaTorch-f64-live-generation-source-preflight-v1")
REF="0c739987362354bf2efb795e63ac2726294995ef"
PINS={"adapter.py":{"bytes":3957,"sha256":"2e7c913fe670d66dbf7c2dfe170b72f8c064f045de4c92ddcab98c13c4303a79"},"lifetime.py":{"bytes":9554,"sha256":"31157a076fb3605640703a466adcebb8ef90491e39a5d7e438e490160552b1bb"},"run.py":{"bytes":285,"sha256":"068a0245d36ca9e6be966f5f36d8277a0aa88c10b8dbd8d3b7860f3205df4567"},"gate_stage.py":{"bytes":267,"sha256":"9f08a79e6512c2dc44b040fb3703f7c9a6f846bf88faf31df0044b348f415bcf"},"source-lock.json":{"bytes":2896,"sha256":"dd117b86238d366ca9a7f50b9d58bc2c0383e285c18598b2c979c3b3755b2e0a"}}
def need(ok,why):
 if not ok:raise ValueError(why)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def file(path):return identity(path.read_bytes())
def save(path,value):
 with path.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
def available():
 return next(int(line.split()[1])*1024 for line in Path("/proc/meminfo").read_text().splitlines() if line.startswith("MemAvailable:"))
def resources():
 fs=os.statvfs("/tmp")
 return dict(disk_free_bytes=fs.f_bavail*fs.f_frsize,memory_available_bytes=available())
start=time.monotonic()
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated nonoptimized source-only Python")
initial=resources()
need(initial["disk_free_bytes"]>=512*1024**2 and initial["memory_available_bytes"]>=1024**3,"independent small source-preflight reserve")
OUT.mkdir(parents=True,exist_ok=False)
restored=[]
try:
 need(D.is_dir(),"existing actual original desktop repository")
 HERE.mkdir(exist_ok=True)
 for name,expected in PINS.items():
  path=HERE/name
  url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+REF+"/tests/f64_inplace_ad_saved_v4/"+name
  if path.exists():
   raw=path.read_bytes();need(file(path)==expected,"entire existing immutable v4 source")
   status="EXISTING_WHOLE_EQUAL"
  else:
   with urllib.request.urlopen(url,timeout=30) as response:
    need(response.status==200,"fixed public Git source response")
    raw=response.read(expected["bytes"]+1);need(response.read(1)==b"","full fixed Git source EOF")
   need(identity(raw)==expected,"all fixed source bytes and SHA")
   with path.open("xb") as stream:stream.write(raw)
   status="CREATED_FIXED_SOURCE"
  need(file(path)==expected,"complete published-source readback")
  if name.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
  restored.append(dict(path=str(path),status=status,**expected))
 save(OUT/"source-restoration.json",restored)
 spec=importlib.util.spec_from_file_location("f64_live_generations_source_preflight",HERE/"adapter.py")
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 installed=module.install()
 need(installed.derivation["whole_original_source_inverse"],"whole original engine inverse")
 need(installed.installed.original_model_file_unchanged,"whole original Model unchanged")
 imported={}
 for name,value in list(sys.modules.items()):
  path=getattr(value,"__file__",None)
  if path:
   p=Path(path)
   if p.is_file() and str(p.resolve()).startswith("/tmp/HeptaTorch-"):
    imported[str(p.resolve())]=file(p)
 helps=[]
 for entry in ("run.py","gate_stage.py"):
  command=[sys.executable,"-I","-S","-B",str(HERE/entry),"--help"]
  before=time.monotonic()
  proc=subprocess.run(command,cwd=str(D),env={"PATH":os.environ.get("PATH","/usr/bin:/bin"),"LANG":"C.UTF-8","LC_ALL":"C.UTF-8"},stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90)
  (OUT/(entry+".stdout")).write_bytes(proc.stdout);(OUT/(entry+".stderr")).write_bytes(proc.stderr)
  row=dict(argv=command,returncode=proc.returncode,stdout=identity(proc.stdout),stderr=identity(proc.stderr),elapsed_seconds=time.monotonic()-before,stdout_EOF=True,stderr_EOF=True)
  helps.append(row);save(OUT/(entry+".process.json"),row)
  need(proc.returncode==0 and proc.stderr==b"" and b"usage:" in proc.stdout,"complete original actual CLI help")
 final=resources()
 need(final["disk_free_bytes"]>=512*1024**2 and final["memory_available_bytes"]>=1024**3,"source-only final reserve")
 need(all(file(HERE/name)==value for name,value in PINS.items()),"final five frozen source bytes unchanged")
 report=dict(schema="heptatorch.f64-saved105.live-generation-full-source-preflight.v1",status="PASS_COMPLETE_IMPORTS_INVERSE_AND_TWO_HELPS",restored=restored,imported_physical_sources=imported,engine_derivation=installed.derivation,whole_previous_v3_binding=installed.installed.binding_derivation,entire_previous_v2_model_unchanged=installed.installed.original_model_file_unchanged,help_processes=helps,initial_resources=initial,final_resources=final,elapsed_seconds=time.monotonic()-start,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,native_executed=False,Torch_executed=False,complete_14cold_bind_executed=False,original_native73_PASS32_FAIL_unchanged=True)
 save(OUT/"report.json",report)
 print(json.dumps(dict(status=report["status"],report=dict(path=str(OUT/"report.json"),**file(OUT/"report.json")),helps=len(helps),imported_sources=len(imported))))
except BaseException:
 save(OUT/"failure.json",dict(status="FAIL_SOURCE_PREFLIGHT_PRESERVED",traceback=traceback.format_exc(),restored=restored,initial_resources=initial,elapsed_seconds=time.monotonic()-start))
 raise
