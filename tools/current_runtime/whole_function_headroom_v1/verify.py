#!/usr/bin/env python3
"""Recreate the exact partition and all source controls from the included, explicitly pinned final sources."""
import argparse,hashlib,json,os,stat,subprocess,sys,time,types
from pathlib import Path,PurePosixPath
MATERIALIZER="47503ee8c4894a2485eda4887b1684f12f980088684f0f829ee061ab16f1f156"
CONTROLS="da625c468fc7900bee041d7a526d654eaf99bad3d39c088ba8e26f2bd6a66a23"
def require(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def snapshot(p):
 s=p.lstat();require(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular input")
 fields=lambda z:[z.st_dev,z.st_ino,z.st_mode,z.st_nlink,z.st_size,z.st_mtime_ns,z.st_ctime_ns]
 b=p.read_bytes();require(fields(s)==fields(p.lstat()),"input changed during full read")
 return {"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":fields(s)},b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--basis-candidate",type=Path);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 require(not sys.flags.optimize,"assertions enabled");start=time.monotonic();P=Path(__file__).resolve().parent;O=a.output.resolve();O.mkdir(parents=True,exist_ok=False)
 rr=P/"restore.py";module=types.ModuleType("source_records_restorer");module.__file__=str(rr);exec(compile(rr.read_bytes(),str(rr),"exec"),module.__dict__)
 records,restoration=module.restore(P,O/"restored")
 upstream=a.basis_candidate.resolve(strict=True)if a.basis_candidate is not None else(records/"basis/candidate").resolve(strict=True)
 census=json.loads((records/"inputs/census.json").read_bytes());plan=records/"inputs/placement.json";basis=O/"basis";B=basis/"candidate";originals=[];copies=[]
 rows=[r for r in census["inputs"]if r["relative"].startswith("candidate/")]
 require(len(rows)==35,"complete35 source/tool input closure")
 for row in rows:
  relative=PurePosixPath(row["relative"]);require(".."not in relative.parts and relative.parts[0]=="candidate","basis relative path")
  source=upstream.joinpath(*relative.parts[1:]);before,b=snapshot(source)
  require(len(b)==row["bytes"]and sha(b)==row["sha256"],"fixed complete final63b6 source/tool input")
  destination=basis.joinpath(*relative.parts);destination.parent.mkdir(parents=True,exist_ok=True)
  with destination.open("xb")as f:f.write(b)
  destination.chmod(row["mode"]);after,copybytes=snapshot(destination)
  require(copybytes==b and stat.S_IMODE(destination.stat().st_mode)==row["mode"],"new-identity input restoration bytes/mode")
  originals.append(before);copies.append(after)
 (O/"original-inputs-before.json").write_bytes(enc(originals));(O/"copied-inputs-before.json").write_bytes(enc(copies))
 for name,pin in(("materialize.py",MATERIALIZER),("controls.py",CONTROLS)):require(sha((P/name).read_bytes())==pin,"fixed whole source checker")
 stages=[]
 def run(name,argv):
  folder=O/(name+"-control");folder.mkdir();(folder/"request.json").write_bytes(enc({"argv":argv,"timeout_seconds":120,"cwd":str(O)}));t=time.monotonic()
  result=subprocess.run(argv,cwd=O,capture_output=True,timeout=120)
  (folder/"stdout.bin").write_bytes(result.stdout);(folder/"stderr.bin").write_bytes(result.stderr)
  row={"name":name,"exit_code":result.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout_bytes":len(result.stdout),"stdout_sha256":sha(result.stdout),"stderr_bytes":len(result.stderr),"stderr_sha256":sha(result.stderr),"elapsed_seconds":time.monotonic()-t}
  (folder/"terminal.json").write_bytes(enc(row));stages.append(row);require(result.returncode==0 and not result.stderr,"fresh complete source stage failed: "+name)
 py=[sys.executable,"-I","-S","-B"];fresh=O/"materialized";controls=O/"controls"
 run("materialize",py+[str(P/"materialize.py"),"--basis",str(basis),"--census",str(records/"inputs/census.json"),"--plan",str(plan),"--output",str(fresh)])
 run("controls",py+[str(P/"controls.py"),"--materialization",str(fresh),"--materializer",str(P/"materialize.py"),"--census",str(records/"inputs/census.json"),"--output",str(controls)])
 actual=json.loads((fresh/"source-report.json").read_bytes());expected=json.loads((records/"evidence/source-report.json").read_bytes())
 for key in("status","source_sha256","old_manifest_sha256","manifest_sha256","plan_sha256","census_sha256","original_builder_sha256","original_inspector_sha256","limits","old_summary","new_summary","units","moved_functions","old_external_calls","external_calls"):
  require(actual[key]==expected[key],"whole source report semantic field: "+key)
 compared=[]
 for row in expected["products"]:
  if not row["path"].startswith("candidate/"):continue
  path=fresh/row["path"];b=path.read_bytes();require(len(b)==row["bytes"]and sha(b)==row["sha256"]and stat.S_IMODE(path.stat().st_mode)==row["mode"],"complete reproduced source product")
  compared.append(row)
 require(len(compared)==35,"whole candidate35 products")
 for name in("whole-unit-inverse.json","function-census.json","movements.json","original-manifest.json"):
  require((fresh/"source"/name).read_bytes()==(records/"source"/name).read_bytes(),"complete inverse/census output byte equality")
 require((fresh/"candidate/tools/current_runtime/source/manifest.json").read_bytes()==(records/"source/manifest.json").read_bytes(),"complete manifest output")
 newcontrols=json.loads((controls/"report.json").read_bytes());oldcontrols=json.loads((records/"evidence/controls-report.json").read_bytes())
 require(newcontrols["status"]==oldcontrols["status"]=="PASS_COMPLETE_SOURCE_CONTROLS"and newcontrols["negative_control_count"]==oldcontrols["negative_control_count"]==10,"all original control population")
 for new,old in zip(newcontrols["negative_controls"],oldcontrols["negative_controls"]):
  for key in("name","status","expected_error_contains","error"):require(new[key]==old[key],"exact control refusal")
  require([(r["path"],r["bytes"],r["sha256"])for r in new["artifacts"]]==[(r["path"],r["bytes"],r["sha256"])for r in old["artifacts"]],"complete counterexample bytes")
 after=[snapshot(Path(r["path"]))[0]for r in originals];copyafter=[snapshot(Path(r["path"]))[0]for r in copies];require(after==originals and copyafter==copies,"all complete inputs unchanged")
 (O/"original-inputs-after.json").write_bytes(enc(after));(O/"copied-inputs-after.json").write_bytes(enc(copyafter))
 report={"schema":"heptatorch.function-headroom.public-source-replay.v1","status":"PASS_COMPLETE_SOURCE_REPLAY","restoration":restoration,"source_sha256":actual["source_sha256"],"manifest_sha256":actual["manifest_sha256"],"source_products":len(compared),"original_inputs":len(originals),"whole_core_functions":3774,"moved_functions":129,"units":31,"old_external_calls":31475,"external_calls":31716,"negative_controls":10,"all_inputs_physically_unchanged":True,"all35_recreated_candidate_products_bytes_modes_match":True,"whole_inverse_census_and_control_bytes_match":True,"stages":stages,"elapsed_seconds":time.monotonic()-start,"archived_cold_reports_reexecuted":False,"compiler_executed":False,"native_executed":False,"old_physical_identities_reused":False,"source33_qualified":False,"original35_qualified":False,"global_owner_qualified":False,"default_promoted":False}
 (O/"report.json").write_bytes(enc(report));print(json.dumps({k:report[k]for k in("status","source_sha256","manifest_sha256","source_products","whole_core_functions","external_calls","negative_controls","elapsed_seconds")},sort_keys=True))
if __name__=="__main__":main()
