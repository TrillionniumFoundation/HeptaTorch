"""Verify complete source membership, ABI/owners, original limits and all inverses."""
import argparse,hashlib,json,os,re,stat,types,subprocess,sys
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
ap=argparse.ArgumentParser();ap.add_argument("--root",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
R=Path(a.root).resolve();O=Path(a.output).absolute()
if any(p.is_symlink()for p in(O,*O.parents)):raise ValueError("direct output path")
O.mkdir(parents=True,exist_ok=False)
inventory=json.loads((R/"RESTORATION.json").read_bytes())["files"]
if {p.relative_to(R).as_posix()for p in R.rglob("*")if p.is_file()}!=set(inventory)|{"RESTORATION.json"}:raise ValueError("exact restored membership")
def read(path,e=None):
 p=Path(path)
 if any(x.is_symlink()for x in(p,*p.parents))or not p.is_file()or p.stat().st_nlink!=1:raise ValueError("direct input")
 b=p.read_bytes()
 if isinstance(e,str):
  if pin(b)["sha256"]!=e:raise ValueError("bound digest: "+str(p))
 elif e is not None and pin(b)!={k:e[k]for k in("bytes","sha256")}:raise ValueError("bound bytes: "+str(p))
 return b
for n,e in inventory.items():
 read(R/n,e)
 if stat.S_IMODE((R/n).stat().st_mode)!=e["mode"]:raise ValueError("bound mode")
P=json.loads(read(R/"PACKAGE.json"));I=json.loads(read(R/P["inverse"]))
def tree(label,category):
 t=P["trees"][label][category];return {n:read(R/t["root"]/n,e)for n,e in t["files"].items()}
current=tree("current","source82");client=tree("current","client14");runtime_rel="tools/current_runtime/source/runtime.hepta";manifest_rel="tools/current_runtime/source/manifest.json"
bp=R/P["trees"]["current"]["source82"]["root"]/"tools/current_runtime/build.py";m=types.ModuleType("original_build");m.__file__=str(bp);exec(compile(read(bp),str(bp),"exec"),m.__dict__)
manifest=json.loads(current[manifest_rel]);raw,units,summary=m.check_sources(manifest,bp.parent/"source",read)
if raw!=current[runtime_rel]or summary["functions"]!=P["functions"]or summary["units_planned"]!=P["units"]or m.LIMITS!=P["limits"]:raise ValueError("original source gate")
parsed=m.parse_source(raw);defs=parsed["definitions"];owners={};calls=0
for entry,unitraw,u in units:
 if entry["name"]not in m.SUPPORT:
  for n in u["definitions"]:
   if n in owners:raise ValueError("duplicate owner")
   owners[n]=entry["name"]
 calls+=sum(c.decode()in u["imports"]for body in u["definitions"].values()for c in m.CALL.findall(body))
if len(owners)!=P["functions"]or calls!=P["external_calls"]:raise ValueError("complete owner or call census")
restorations={}
for label,delta in I["parents"].items():
 target=tree(label,"source82");target_client=tree(label,"client14");out={}
 if set(current)!=set(target)or len(target)!=82 or len(target_client)!=14:raise ValueError("complete parent inventory")
 for rel,spec in delta["source"].items():
  now=current[rel]
  if pin(now)!=spec["current"]:raise ValueError("inverse current bytes")
  if spec["kind"]=="same":b=now
  elif spec["kind"]=="literal":b=read(R/spec["before_file"],spec["before"])
  elif spec["kind"]=="functions":
   cur=m.parse_source(now,unit=rel!=runtime_rel)["definitions"];parts=[]
   for piece in spec["pieces"]:
    if "gap"in piece:parts.append(piece["gap"].encode())
    else:
     n=piece["function"];body=read(R/piece["before_file"],piece["before"])if "before_file"in piece else cur[n]
     if pin(body)!=piece["before"]:raise ValueError("whole function inverse")
     parts.append(body)
   b=b"".join(parts)
  else:raise ValueError("inverse kind")
  if b!=target[rel]or pin(b)!=spec["before"]:raise ValueError("whole source inverse")
  p=O/"inverses"/label/"source82"/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);out[rel]=pin(read(p))
 restored_client={}
 for rel,spec in delta["client"].items():
  b=client[rel]
  if pin(b)!=spec["current"]:raise ValueError("inverse client current")
  if spec["kind"]=="literal":b=read(R/spec["before_file"],spec["before"])
  if b!=target_client[rel]or pin(b)!=spec["before"]:raise ValueError("whole client inverse")
  p=O/"inverses"/label/"client14"/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);restored_client[rel]=pin(read(p))
 pp=m.parse_source(target[runtime_rel]);pm=json.loads(target[manifest_rel]);po={}
 for e in pm["units"]:
  if e["name"]in m.SUPPORT:continue
  for n in m.parse_source(target["tools/current_runtime/source/"+e["path"]],unit=True)["definitions"]:po[n]=e["name"]
 if set(po)!=set(pp["definitions"])or any(owners[n]!=po[n]for n in po)or any(parsed["signatures"][n]!=pp["signatures"][n]for n in po):raise ValueError("original parent ABI or owner")
 restorations[label]={"source82":out,"client14":restored_client,"functions":len(po),"all_old_owners_and_ABIs_preserved":True}

base=tree("cb9","source82");old=m.parse_source(base[runtime_rel])["definitions"]
changes={n for n in defs if defs[n]!=old[n]}
if set(defs)!=set(old)or changes!=set(P["changed_functions"]):raise ValueError("exact four whole native function changes")
for n,row in P["native_deltas"].items():
 if defs[n]!=read(R/row["after_file"],row["after"])or old[n]!=read(R/row["before_file"],row["before"])or owners[n]!=row["owner"]:raise ValueError("whole native delta")
baseclient=tree("cb9","client14");changed_clients=sorted(n for n in client if client[n]!=baseclient[n])
if changed_clients!=P["changed_clients"]or changed_clients!=["heptatorch/_tensor.py","heptatorch/nn.py"]:raise ValueError("exact client delta")
if sum(client[n]==baseclient[n]for n in client)!=12:raise ValueError("all other client files unchanged")
original_inverses={}
for child in("current","nan","interface"):
 spec=P["original_stage_inverses"][child];parent=spec["parent"];stage_root=R/spec["root"];dest=O/"original-stage-inverses"/child
 proc=subprocess.run([sys.executable,"-I","-B","-S",str(stage_root/"RECONSTRUCT.py"),str(stage_root),str(dest)],capture_output=True,timeout=180,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})
 (O/(child+"-inverse.stdout")).write_bytes(proc.stdout);(O/(child+"-inverse.stderr")).write_bytes(proc.stderr)
 if proc.returncode or proc.stderr:raise ValueError("original complete stage inverse failed")
 for category in("source82","client14"):
  expected=tree(parent,category)
  if {p.relative_to(dest/category).as_posix()for p in(dest/category).rglob("*")if p.is_file()}!=set(expected):raise ValueError("exact original inverse membership")
  for rel,b in expected.items():
   if read(dest/category/rel)!=b:raise ValueError("whole original stage inverse bytes")
 original_inverses[child]={"parent":parent,"source_files":82,"client_files":14,"exit_code":0,"stdout":pin(proc.stdout),"stderr":pin(proc.stderr)}
report={"schema":"heptatorch.elu-family.source-verification.r46.v1","status":"PASS_FULL_SOURCE_AND_PARENT_INVERSES","source_files":82,"client_files":14,"functions":P["functions"],"units":P["units"],"external_calls":calls,"limits":P["limits"],"qualified_native":P["native"],"parents":restorations,"source_builder_original_DAG_gate_executed":True,"changed_functions":sorted(changes),"all_other_functions_unchanged":True,"changed_clients":changed_clients,"client12_all_bytes_unchanged":True,"client14_all_bytes_unchanged":False,"original_stage_inverses":original_inverses,"native_executed":False,"behavior_qualification_transferred":False}
(O/"REPORT.json").write_bytes(enc(report));print(json.dumps({"status":report["status"],"functions":P["functions"],"units":P["units"],"parents":len(restorations),"original_stage_inverses":len(original_inverses),"report":pin(enc(report))},sort_keys=True))
