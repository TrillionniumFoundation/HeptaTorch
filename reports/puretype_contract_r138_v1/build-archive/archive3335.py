#!/usr/bin/env python3
"""Capture exact3335 contract build closure; run no compiler, native image or Torch."""
import hashlib,io,json,os,stat,sys,types,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
CANONICAL=Path("/data/heptatorch-root-canonical3335-r137-v1")
STRICT=Path("/data/heptatorch-puretype-strict3335-r136-v1/actual")
OUTPUT=Path("/data/HeptaTorch_PureType3335_Build_Complete_r138_v2.zip")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p,w=None):
 p=Path(p);a=p.lstat();need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"whole ordinary source "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")) and len(raw)==b.st_size,"stable whole source")
 if w is not None:need(pin(raw)=={k:w[k] for k in ("bytes","sha256")},"whole fixed source "+str(p))
 return raw
def save(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+"\n")
def manifest_rows(path,w):
 raw=read(path,w)
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  m=json.loads(z.read("manifest.json"))
  need(m["schema"]=="heptatorch.original48.finished-normal-physical-capture.v1" and len(m["rows"])==m["files"],"original full archive manifest")
  need(set(z.namelist())=={"manifest.json",*(r["member"] for r in m["rows"])},"exact prior member set")
 return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only capture")
 archive_source=read(HERE/"archive.py",dict(bytes=3880,sha256="555fde8fa7066697560a6ad98953d369d8be335e5b0447d5e563f6b07661b128"))
 old=manifest_rows("/data/HeptaTorch_PureType3324_Build_Complete_r131_v1.zip",dict(bytes=32783272,sha256="e113c176dba7d60ccaee80f654064d9ab2a808d60865f30554ec9e140bc8e728"))
 reference=manifest_rows("/data/HeptaTorch_PureType16554_Complete_r130_v1.zip",dict(bytes=11629329,sha256="6ca6140625b359e96c0f87061a7bde9a71668e863113cdfe1069f08fae227ef0"))
 native=json.loads(read(HERE/"native-manifest.json",dict(bytes=122239,sha256="ca70e2deab63e77b199d02b76bca5de8688370be2060b8b6f07a6373f5a7256a")))
 need(native["files"]==len(native["entries"])==323,"complete new native archive census")
 read(native["archive"]["path"],native["archive"])
 covered={r["original_path"]:{k:r[k] for k in ("bytes","sha256","mode")} for r in reference["rows"]}
 for r in native["entries"]:
  name=r["original_path"];w={k:r[k] for k in ("bytes","sha256","mode")}
  need(name not in covered or covered[name]==w,"same reference/native full member")
  covered[name]=w
 report=json.loads(read(STRICT/"report.json",dict(bytes=3339,sha256="a7044a4b8a4961724dde1de7282628eb276a0b27f920405679692380f0407f31")))
 need(report["status"]=="PASS_COMPLETE_NATIVE_DOMAIN_STRICT_ACTUAL_TORCH" and report["functions"]==3335 and report["matrix_cases"]==4608 and report["differences"]==0,"finished exact3335 strict input closure")
 declared=json.loads(read(STRICT/"inputs.json",report["inputs"]));need(len(declared)==report["complete_inputs"]==886,"entire original strict input census")
 wanted={r["original_path"]:{k:r[k] for k in ("bytes","sha256","mode")} for r in old["rows"]}
 for name,w in declared.items():
  need(name not in wanted or all(wanted[name][k]==w[k] for k in ("bytes","sha256")),"same historical and actual source")
  wanted.setdefault(name,w)
 for name,w in sorted(wanted.items()):
  raw=read(name,w)
  if "mode" in w:need(stat.S_IMODE(Path(name).lstat().st_mode)==w["mode"],"entire fixed permission "+name)
  if name in covered:need(pin(raw)=={k:covered[name][k] for k in ("bytes","sha256")} and stat.S_IMODE(Path(name).lstat().st_mode)==covered[name]["mode"],"exact bytes/mode available in other immutable role")
 files={Path(n) for n in wanted if n not in covered}
 for p in CANONICAL.rglob("*"):
  need(not p.is_symlink(),"ordinary complete new canonical scope")
  if p.is_file():files.add(p)
  else:need(p.is_dir(),"no special canonical member")
 # Bind all declared ordinary inputs of the actual canonical compilers as well.
 for label in ("native-first","native-second"):
  build=CANONICAL/"paired"/label
  b=json.loads(read(build/"build.json"))
  need(b["functions"]==3335 and b["units_planned"]==29 and b["manifest_sha256"]=="6afb6c6c7d6af8ee10d579b390a7e11a762119917bba6aa50460e68cb0d6b5e8" and b["native_sha256"]=="f54485d093ba3cf23b19719e3d4999ba1df3fd02244729ba8af0e8e5afbe016d","entire pre-fixed canonical3335 build identity")
  for name,w in b["inputs"].items():read(name,w);files.add(Path(name))
 files|={Path(__file__).resolve(),HERE/"archive.py",HERE/"native-manifest.json",STRICT/"report.json",STRICT/"inputs.json"}
 # The original finished-cohort archiver receives only final ordinary inputs.
 need(not OUTPUT.exists() and all(not OUTPUT.is_relative_to(p) for p in files),"fresh external archive")
 original_files=sorted(files)
 complete={str(p):dict(**pin(read(p)),mode=stat.S_IMODE(p.lstat().st_mode)) for p in original_files}
 save(HERE/"selected-inputs.json",dict(schema="heptatorch.puretype3335.complete-build-closure.r138.v1",files=complete,files_count=len(complete),logical_bytes=sum(r["bytes"] for r in complete.values()),reference_and_native_roles_cover=sum(n in covered for n in wanted),strict_inputs=886,original_admit_build_function_unchanged=True,native_executed=False,Torch_executed=False,contract_qualified=False))
 print(json.dumps(dict(phase="entire-build-closure",files=len(complete),bytes=sum(r["bytes"] for r in complete.values())),sort_keys=True),flush=True)
 a=types.ModuleType("unchanged_complete_finished_scope_archive");a.__file__=str(HERE/"archive.py")
 exec(compile(archive_source,a.__file__,"exec",dont_inherit=True,optimize=0),a.__dict__)
 sys.argv=[str(HERE/"archive.py"),"--root",str(original_files[0]),"--output",str(OUTPUT)]
 for p in original_files[1:]:sys.argv+=["--include",str(p)]
 a.main()
 for p,w in complete.items():need(dict(**pin(read(p)),mode=stat.S_IMODE(Path(p).lstat().st_mode))==w,"all capture inputs unchanged")
 save(HERE/"summary.json",dict(status="PASS_COMPLETE3335_BUILD_CAPTURE_ONLY",archive=json.loads(read(OUTPUT.with_suffix(".readback.json"))),inputs=len(complete),native_executed=False,Torch_executed=False,contract_qualified=False,Library_saved=False))
if __name__=="__main__":main()
