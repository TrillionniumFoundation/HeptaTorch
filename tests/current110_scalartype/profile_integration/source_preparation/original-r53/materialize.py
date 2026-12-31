#!/usr/bin/env python3
"""Restore the exact R53 qualification profile from five immutable evidence files."""
import argparse,hashlib,importlib.util,json,os,sys
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[3]
FILES={"native_image":"native.heptatorch","build":"build.zip","execution":"execution.json","reference":"reference.zip","readback":"readback.zip"}
EXPECTED_MANIFEST={"bytes":18743,"sha256":"0e1e6fd9ea2f191469b7011e2d414b55a228ce949aee933af58520f9351158d8"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def mod(path,name):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def put(path,raw):
 need(not path.exists() and not path.is_symlink(),"create-only profile file");path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:need(f.write(raw)==len(raw),"whole profile write");f.flush();os.fsync(f.fileno())
 path.chmod(0o644);need(path.read_bytes()==raw,"whole profile readback")
 return {"path":str(path),**pin(raw)}
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 parser.add_argument("--evidence",type=Path,required=True)
 parser.add_argument("--output",type=Path,required=True)
 args=parser.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"use Python -I -S -B")
 source=args.evidence.resolve(strict=True);out=args.output.resolve()
 need(source.is_dir() and not out.exists() and not out.is_symlink(),"existing evidence and fresh profile root")
 C=mod(ROOT/"tools/acceptance_contracts.py","_r53_materialize_engine")
 V=mod(ROOT/"tools/acceptance_verifiers/puretype48_r53_v1.py","_r53_materialize_verifier")
 identities={};raws={}
 for role,name in FILES.items():
  raw=C.read_regular(source,name,128*1024*1024,identities)
  wanted=V.LOCKS["native" if role=="native_image" else role]
  need(pin(raw)==wanted,"exact complete evidence role "+role);raws[role]=raw
 bundle=V.Bundle([V.Archive(raws["build"],V.LOCKS["build"],True)])
 p=V.R53_PROFILE;first=bundle.Path(p["first"]["root"])
 physical_raw=bundle.read(first/"candidate/source82/tools/current_runtime/source/manifest.json")
 manifest=V.strict_json(physical_raw)
 build=V.strict_json(bundle.read(first/"native/build.json",p["first"]["build"]))
 objects={r["name"]:r["object_sha256"] for r in build["units"]}
 need(len(objects)==len(manifest["units"])==64 and build["native_sha256"]==V.LOCKS["native"]["sha256"],"complete original64 object identities")
 manifest["expected_native_sha256"]=V.LOCKS["native"]["sha256"]
 for entry in manifest["units"]:entry["expected_object_sha256"]=objects[entry["name"]]
 mraw=V.json_bytes(manifest);need(pin(mraw)==EXPECTED_MANIFEST,"exact qualified canonical manifest")
 out.mkdir();written=[]
 for role,name in FILES.items():written.append(put(out/"evidence"/name,raws[role]))
 for entry in [manifest["runtime"]]+manifest["units"]:
  rel=PurePosixPath(entry["path"]);need(not rel.is_absolute() and ".." not in rel.parts,"contained canonical member")
  raw=bundle.read(first/"candidate/source82/tools/current_runtime/source"/entry["path"])
  need(V.sha(raw)==entry["sha256"],"every complete canonical source")
  written.append(put(out/"tools/current_runtime/source"/entry["path"],raw))
 written.append(put(out/"tools/current_runtime/source/manifest.json",mraw))
 inverse=put(out/"MANIFEST_METADATA_INVERSE.json",enc({"schema":"heptatorch.r53.puretype.profile-manifest-inverse.v1","before":{**pin(physical_raw),"utf8":physical_raw.decode()},"after":{**pin(mraw),"utf8":mraw.decode()},"HIA_source_bytes_changed":False,"only_expected_native_and64_expected_object_fields_added":True}))
 for role,name in FILES.items():need(C.read_regular(source,name,128*1024*1024,identities)==raws[role],"complete final evidence reread")
 for row in written:need(pin(Path(row["path"]).read_bytes())=={k:row[k] for k in ("bytes","sha256")},"complete final profile reread")
 report={"schema":"heptatorch.r53.puretype.materialized-profile.v1","status":"PASS_EXACT_R53_PROFILE_MATERIALIZED_ONLY","source":V.LOCKS["source"],"native":V.LOCKS["native"],"manifest":EXPECTED_MANIFEST,"written":written,"manifest_inverse":inverse,"registered_contracts":2,"qualified_contracts":0,"full_SOURCE_admission":False,"whole_pytorch_rewrite_complete":False}
 put(out/"MATERIALIZATION_REPORT.json",enc(report));print(json.dumps({"status":report["status"],"files":len(written),"manifest":EXPECTED_MANIFEST},sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
