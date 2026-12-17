#!/usr/bin/env python3
import sys
AUDIT={"process_attempts":0}
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError(event)
 if event=="import" and args[0].split(".")[0]=="torch":raise RuntimeError("no Torch import")
sys.addaudithook(audit)
import pathlib,json,hashlib,os,stat,zipfile
R=pathlib.Path("/data/heptatorch-f64-sgd32-fixed-reference-r59-v2")
C=pathlib.Path(__file__).resolve().parent.parent
S=pathlib.Path(__file__).resolve().parent
P=C/"package";P.mkdir()
def need(v,m):
 if not v:raise ValueError(m)
def hp(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"regular nonlink")
 with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
 b=p.lstat();keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need([getattr(a,k) for k in keys]==[getattr(b,k) for k in keys],"stable whole file")
 return dict(bytes=a.st_size,sha256=h,mode=stat.S_IMODE(a.st_mode),identity=[getattr(a,k) for k in keys])
suite_raw=(R/"actual32/report.json").read_bytes()
need(len(suite_raw)==13578 and hashlib.sha256(suite_raw).hexdigest()=="24cdbeb7824185b5a3f70bf87f0fb1078596b992f3003c52adbd29b7c762bce3","fixed entire suite")
suite=json.loads(suite_raw);eleven_raw=(R/"actual32/actual-provenance/report.json").read_bytes()
need(dict(bytes=len(eleven_raw),sha256=hashlib.sha256(eleven_raw).hexdigest())==suite["actual_eleven_report"],"complete original11 report")
eleven=json.loads(eleven_raw)
need(suite["status"]=="PASS_COMPLETE_FIXED_TORCH32_SGD_AND_FULL_CUSTODY" and suite["error"] is None and suite["cases"]==32,"complete32 reference")
selected={};dirs={}
def add(p,member,wanted=None):
 p=pathlib.Path(p);got=hp(p)
 if wanted:
  for k in ("bytes","sha256","mode"):
   if k in wanted:need(got[k]==wanted[k],"declared complete input "+str(p))
 if str(p) in selected:
  need(selected[str(p)]["member"]==member or wanted is not None,"same physical input reselected explicitly")
  return
 need(member not in {r["member"] for r in selected.values()},"unique member")
 selected[str(p)]=dict(path=str(p),member=member,**got)
def tree(root,prefix):
 before=sorted(root.rglob("*"));need(all(not p.is_symlink() for p in before),"no symlinks in complete selected tree")
 dirs[prefix]=stat.S_IMODE(root.stat().st_mode)
 for p in before:
  rel=prefix+"/"+p.relative_to(root).as_posix()
  if p.is_dir():dirs[rel]=stat.S_IMODE(p.stat().st_mode)
  else:add(p,rel)
 return {p.relative_to(root).as_posix() for p in before}
original_census=tree(R,"reference")
for path,wanted in sorted({**suite["fixed_sources"],**suite["inputs"],**eleven["inputs"]}.items()):
 if path in selected:
  add(path,selected[path]["member"],wanted)
 else:add(path,"external/"+path.lstrip("/"),wanted)
add(eleven["actual_torch_module"]["path"],"external/"+eleven["actual_torch_module"]["path"].lstrip("/"),eleven["actual_torch_module"])
environment=json.loads(pathlib.Path(eleven["environment_path"]).read_bytes())
prefix=pathlib.Path(environment["private_prefix"]);site=prefix/"lib/python3.12/site-packages"
dist=list(site.glob("torch-2.15.0+cpu.dist-info"));need(len(dist)==1 and dist[0].is_dir(),"one exact torch distribution")
dist_census=tree(dist[0],"torch-distribution")
tree(S,"capture-source");tree(C/"authority","controller-authority")
rows=sorted(selected.values(),key=lambda r:r["member"])
A=P/"complete.zip"
with zipfile.ZipFile(A,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for row in rows:
  p=pathlib.Path(row["path"]);need(hp(p)=={k:row[k] for k in ("bytes","sha256","mode","identity")},"before complete copy")
  z.write(p,row["member"]);need(hp(p)=={k:row[k] for k in ("bytes","sha256","mode","identity")},"after complete copy")
need({p.relative_to(R).as_posix() for p in R.rglob("*")}==original_census,"whole reference census unchanged")
need({p.relative_to(dist[0]).as_posix() for p in dist[0].rglob("*")}==dist_census,"whole metadata census unchanged")
for row in rows:need(hp(pathlib.Path(row["path"]))=={k:row[k] for k in ("bytes","sha256","mode","identity")},"all original identities unchanged")
manifest=dict(schema="heptatorch.fixed32.complete-reference-originals.v1",files=rows,directories=dirs,total_files=len(rows),total_bytes=sum(r["bytes"] for r in rows),
 archive={k:hp(A)[k] for k in ("bytes","sha256")},scope="all original reference output/source/receipts, exact fixed source11/oracle3/pip report/environment/private Python and Torch module/distribution metadata; full17467/12567 inventories retained; not a second full private installation",audit=AUDIT,
 original_reference_root=str(R),historical_unknown_preserved=True,reference_computation_repeated=False,native_executed=False,Torch_executed=False)
M=P/"manifest.json"
with M.open("xb") as f:f.write((json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode())
report=dict(status="CAPTURED_COMPLETE_FIXED32_ORIGINAL_REFERENCE",files=len(rows),bytes=manifest["total_bytes"],directories=len(dirs),archive=manifest["archive"],manifest={k:hp(M)[k] for k in ("bytes","sha256")},audit=AUDIT)
with (P/"capture-report.json").open("xb") as f:f.write((json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(report),flush=True)
