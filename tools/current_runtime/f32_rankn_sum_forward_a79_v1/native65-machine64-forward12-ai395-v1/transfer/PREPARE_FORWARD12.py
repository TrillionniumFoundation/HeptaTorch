#!/usr/bin/env python3
"""Restore exact immutable controls and client16 for one new native application."""
import ast,hashlib,json,sys,time
from pathlib import Path,PurePosixPath
ROOT=Path("/home/qq/HeptaTorch-work/root-a79-recovery-r68-v1")
TARGET=ROOT/"forward12-v1"
EXPECTED={"APP_CONTROLS_BUNDLE.json":{"bytes":404723,"sha256":"ebc39fdffbc3a0723e1c16e7c709f7c9a7088fca95c851bd7216714fae7905f3","git_blob_sha":"eae147f9c5098595ba673c744cd03a3e4a76c464"},"APP_CLIENT_BUNDLE.json":{"bytes":530011,"sha256":"c9ca4a22da853cf50a1d8e506469fb981ea4ff9df94a590cb8c4df2e09c7d6e4","git_blob_sha":"f63e05c695c065131b2c9d77e87cc73816e375f6"}}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def physical(p):
 s=p.lstat();return {k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
started=time.monotonic();rows=[];seen=set();bundles={}
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated original execution")
for name,want in EXPECTED.items():
 b=(ROOT/name).read_bytes();need(pin(b)==want,"full input bundle");q=json.loads(b);need(q["root"]==str(TARGET),"bound target")
 bundles[name]=b
 for row in q["files"]:
  name=row["path"];p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and ".."not in p.parts and "\\"not in name and name not in seen,"unique relative member");seen.add(name)
  data=row["raw"].encode();need(pin(data)==row["content"],"complete original member")
  if name.endswith(".py"):ast.parse(data,filename=name)
  rows.append((name,data,row["content"]))
need(len(rows)==26 and sum(n.startswith("client/heptatorch/")for n,_,_ in rows)==16,"full26 transfer")
need(not TARGET.exists(),"new isolated application preparation")
TARGET.mkdir()
observed=[]
for name,data,want in rows:
 p=TARGET/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(data)==len(data),"complete create-only member")
 p.chmod(0o644);need(p.read_bytes()==data,"complete restored bytes")
 observed.append(dict(path=name,content=want,physical_decimal_strings=physical(p)))
q=json.loads((TARGET/"REQUEST.json").read_bytes())
for row in q["control_inputs"]+[q["worker"]]:
 p=Path(row["path"]);need(p.is_file()and not p.is_symlink()and pin(p.read_bytes())==row["content"],"all real application roles")
binding=json.loads(Path(q["image_binding"]["path"]).read_bytes());need(len(binding["checked_inputs"])==316,"actual whole binding population")
manifest=json.loads(Path(q["client_manifest"]["path"]).read_bytes())
need(set(manifest)=={n.removeprefix("client/heptatorch/")for n,_,_ in rows if n.startswith("client/heptatorch/")},"full exact16 client")
for name,want in manifest.items():need(pin((TARGET/"client/heptatorch"/name).read_bytes())==want,"client complete manifest")
relation=json.loads((TARGET/"controls/COMPLETE_WORKER_INVERSE.json").read_bytes());f=relation["parent_complete"]
for e in relation["edits"]:need(f.count(e["before"])==e["count"],"forward exact count");f=f.replace(e["before"],e["after"])
need(f==relation["candidate_complete"]==(TARGET/"controls/CHECK_RANKN_SUM12.a79.v1.py").read_text(),"full forward worker equality")
for e in reversed(relation["edits"]):need(f.count(e["after"])==e["count"],"inverse exact count");f=f.replace(e["after"],e["before"])
need(f==relation["parent_complete"],"full reverse equality")
for name,b in bundles.items():need((ROOT/name).read_bytes()==b,"whole transfer inputs stable")
report=dict(schema="heptatorch.a79.forward12.actual-preparation.v1",status="PASS_ALL26_IMMUTABLE_APPLICATION_INPUTS",members=observed,request=pin((TARGET/"REQUEST.json").read_bytes()),binding=pin(Path(q["image_binding"]["path"]).read_bytes()),native_or_Torch_executed=False,elapsed_seconds=time.monotonic()-started)
b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();p=TARGET/"PREPARATION_REPORT.json"
with p.open("xb")as f:need(f.write(b)==len(b),"complete report")
need(p.read_bytes()==b,"report whole readback");print(json.dumps(dict(status=report["status"],report=pin(b),elapsed_seconds=report["elapsed_seconds"])),flush=True)
