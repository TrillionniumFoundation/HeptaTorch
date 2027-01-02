import ast,hashlib,json,os,re,resource,signal,stat,sys,time,traceback
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
st=time.monotonic();cpu=time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode()
def phys(p):
 s=p.lstat();return[str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")]
def read(p,expected):
 need(all(not q.is_symlink()for q in(p,*p.parents)),"no symlink input");v=phys(p);b=p.read_bytes();need(phys(p)==v and pin(b)==expected,"complete input identity");return b,v
def write(p,b):
 need(all(not q.is_symlink()for q in(p,*p.parents)),"no symlink output");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback");return dict(path=str(p),content=pin(b))
raw=sys.stdin.buffer.read();need(pin(raw)["sha256"]=="228b83ce4d7456e7e0977dc6cee809375114e7ebd81037bacf108997f64f4165","whole frozen installation input")
q=json.loads(raw);R=Path(q["root"]);need(not R.exists(),"new source root only");R.mkdir(parents=True)
report=dict(schema="heptatorch.a834.census-source-control-installation.v1",status="FAIL",files=[],inputs=[],SOURCE_executed=False,native_executed=False)
try:
 P=q["skeleton"];root=Path(q["parent_package"]);oldnumeric=None
 for n,u in P["complete_unit_relations"].items():
  b,v=read(root/"source82/tools/current_runtime/source/units"/(n+".hepta"),u["before"]);report["inputs"].append(dict(path=str(root/"source82/tools/current_runtime/source/units"/(n+".hepta")),content=pin(b),physical_decimal_strings=v));before=b.decode();after=before
  for e in u["edits"]:
   need(after.count(e["before"])==1,"unique unit delta");after=after.replace(e["before"],e["after"])
  after+="".join(P["added"][x]for x in u["appended_helpers"]);need(pin(after.encode())==u["after"],"whole new unit identity")
  reverse=after
  suffix="".join(P["added"][x]for x in u["appended_helpers"])
  if suffix:need(reverse.endswith(suffix),"complete helper suffix");reverse=reverse[:-len(suffix)]
  for e in reversed(u["edits"]):
   need(reverse.count(e["after"])==1,"unique unit inverse");reverse=reverse.replace(e["after"],e["before"])
  need(reverse==before,"complete unit inverse");u["complete_before"]=before;u["complete_after"]=after
  if n=="numeric_capacity_partition_r40_v1":oldnumeric=before
 need(oldnumeric is not None,"complete numeric provider")
 funcs={m[1]:m[0]for m in re.finditer(r"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\nblock [\s\S]*?^end\n",oldnumeric)}
 need(len(funcs)==37 and set(funcs)==set(P["complete_preserved_providers"]),"37 complete providers")
 for n in P["complete_preserved_providers"]:P["complete_preserved_providers"][n]=funcs[n]
 patch=enc(P);need(pin(patch)==q["complete_patch"],"whole exact normalized PATCH")
 report["files"].append(write(R/"controls/PATCH.v1.json",patch))
 for f in q["files"]:
  rel=PurePosixPath(f["path"]);need(not rel.is_absolute()and ".."not in rel.parts,"relative new control path");b=f["text"].encode();need(pin(b)==f["content"],"whole supplied control")
  if f["path"].endswith(".py"):ast.parse(f["text"])
  report["files"].append(write(R/rel,b))
 for x in report["inputs"]:
  b,v=read(Path(x["path"]),x["content"]);need(v==x["physical_decimal_strings"],"parent unit entity unchanged")
 report["status"]="PASS_COMPLETE_FROZEN_CENSUS_SOURCE_CONTROLS"
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
finally:
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-st)
 if report["CPU_seconds"]>10 or report["wall_seconds"]>15:report["status"]="FAIL_ORIGINAL_RESOURCE_BOUND"
 signal.alarm(0);result=write(R/"INSTALL_REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],REPORT=result,CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],failure=report.get("failure"))),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
