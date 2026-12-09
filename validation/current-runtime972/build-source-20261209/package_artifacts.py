#!/usr/bin/env python3
"""Freeze actual972 build/source artifacts without transferring numerical qualification."""
from pathlib import Path
import base64,hashlib,importlib.util,json,lzma
B=Path("/home/qq/heptatorch-cbbf7222-20261208");R=B/"development"
O=B/"audit/canonical972-build-source-publication-v1";O.mkdir(exist_ok=False);(O/"payloads").mkdir()
D=R/"tools/current_runtime/canonical972_admission";I=R/"tools/current_runtime/canonical972_integration"
BUILD=B/"canonical972-integrated-build-v1/native";SRC=B/"canonical972-integrated-source-v1"
sha=lambda b:hashlib.sha256(b).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def write(rel,raw):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(raw)
 return p
source_rows=[];copied=[]
for p in sorted(I.iterdir()):
 if p.is_file():
  raw=p.read_bytes();target=write("sources/canonical972_integration/"+p.name,raw)
  source_rows.append(dict(source_path=str(target),repository_path=str(p.relative_to(R)),bytes=len(raw),sha256=sha(raw)))
for p in sorted(D.iterdir()):
 if p.is_file():
  raw=p.read_bytes();target=write("sources/canonical972_admission/"+p.name,raw)
  source_rows.append(dict(source_path=str(target),repository_path=str(p.relative_to(R)),bytes=len(raw),sha256=sha(raw)))
built=json.loads((BUILD/"build.json").read_bytes())
assert built["source_sha256"]=="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
assert built["native_sha256"]=="ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
assert len(built["units"])==21 and len(built["processes"])==22 and not built["objects_reused"]
artifacts=[
 ("actual-native-build.json",BUILD/"build.json","application/json"),
 ("actual-source-manifest.json",SRC/"source/manifest.json","application/json"),
 ("actual-source-partition.json",SRC/"source/partition.json","application/json"),
 ("complete-source-inverse.json",SRC/"projection.json","application/json"),
 ("actual-build-source-preflight.json",B/"canonical972-build-source-preflight-v1/report.json","application/json"),
 ("actual-aggregate.hepta",BUILD/"runtime.hepta","text/x-hepta-hia")]
for unit in built["units"]:
 name=unit["name"];p=BUILD/(name+".hepta")
 assert sha(p.read_bytes())==unit["source_sha256"]
 artifacts.append(("source-unit-"+name.replace("_","-")+".hepta",p,"text/x-hepta-hia"))
rows=[]
for name,path,media in artifacts:
 raw=path.read_bytes();assert 0<len(raw)<=64<<20
 assert b"launch_nonce" not in raw and b"request_digest" not in raw
 value=json.loads(raw) if media=="application/json" else {}
 z=lzma.compress(raw,preset=6);encoded=base64.b64encode(z)
 row=dict(name=name,media_type=media,original_path=str(path),original_status=value.get("status"),
 raw_bytes=len(raw),raw_sha256=sha(raw),xz_bytes=len(z),xz_sha256=sha(z),
 base64_bytes=len(encoded),base64_sha256=sha(encoded),parts=[])
 for index,offset in enumerate(range(0,len(encoded),49152)):
  rel="payloads/"+name+".part-%03d.b64"%index;part=encoded[offset:offset+49152]
  write(rel,part);row["parts"].append(dict(path=rel,bytes=len(part),sha256=sha(part)))
 rows.append(row)
m=dict(schema="heptatorch.lossless-build-source-capsule.v1",qualification_performed_by_capsule_reader=False,
 full_native_raw_included=False,native_execution_performed=False,reports=rows)
dump(O/"artifact-capsule.json",m)
inputs=json.loads(Path(__file__).with_suffix(".inputs.json").read_bytes())
write("readback_artifacts.py",inputs["reader"].encode())
dump(O/"reader-derivation.json",inputs["reader_derivation"])
dump(O/"terminal-jobs.json",inputs["terminals"])
write("package_artifacts.py",Path(__file__).read_bytes())
expected=sha((O/"artifact-capsule.json").read_bytes())
spec=importlib.util.spec_from_file_location("exact_build_source_bytes",O/"readback_artifacts.py")
reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
verification=reader.read(O,expected,O.parent/"canonical972-build-source-restored-v1")
dump(O/"verification.json",verification)
for row in rows:assert sha(Path(row["original_path"]).read_bytes())==row["raw_sha256"]
for row in source_rows:assert sha((R/row["repository_path"]).read_bytes())==row["sha256"]
status=dict(schema="heptatorch.canonical972.build-source-scope.v1",status="PASS_BUILD_AND_SOURCE_ADMISSION_ONLY",
 functions=972,units=21,native_tool_processes=22,source_sha256=built["source_sha256"],native_sha256=built["native_sha256"],
 build_sha256=sha((BUILD/"build.json").read_bytes()),objects_reused=False,
 actual_build_physically_rechecked=True,complete_fixed858_to972_and972_to800_source_chains_verified=True,
 actual_complete_cold_build_reader_inverse_sites=4,original_full35_status="FAIL",
 all_original35_source_gates_executed=False,all_original35_numerically_qualified=False,
 extension_numerical_qualification_transferred=False,native_runtime_executed_here=False,Torch_executed_here=False,
 full_native_raw_included=False,compiled_objects_and_image_included=False,
 complete_actual_aggregate_and_all21_unit_sources_included=True,full_project_status="HOLD")
dump(O/"scope.json",status)
(O/"README.md").write_text("""# Integrated 972 build and source admission

This publication freezes the actual 972-function source produced by Threshold, the two empty-view lifetime fixes, the no-grad pooling route and public F64 sqrt. It contains the complete aggregate and all 21 physical compilation-unit sources, the complete cold-build receipt, full source inverse proof and the actual build/source admission report.

The 21 objects were compiled from scratch and linked in 22 real tool processes. The physical cold-build reader rechecked every source/object, tool identity, stack budget, link request, executable SHA256 and dual EOF. Four explicit identity substitutions derive that reader from the frozen C6 reader; its complete inverse is included.

The source proof reverses EXHA, RNE, pooling, SavedTensor, F32 lifetime and Threshold steps to the exact repaired933 source, then independently recovers the historical canonical800 source. Historical source proofs do not qualify the new executable.

No numerical matrix is claimed for this image here. The original 35-group run remains FAIL; old component passes are not transferred. The full compiled objects, executable and process raw streams remain in the bound durable build directory and are not in this source/report capsule.

Restore exact original artifacts with:

    python3 readback_artifacts.py --directory . --expected-manifest-sha256 """+expected+""" --output restored-artifacts

The reader verifies original bytes and single-XZ EOF only; it does not execute HIA, native code or Torch. The source/report artifact manifest SHA256 is """+expected+""".
""")
prefix="validation/current-runtime972/build-source-20261209"
files=list(source_rows)
source_paths={row["source_path"] for row in source_rows}
for p in sorted(O.rglob("*")):
 if p.is_file() and str(p) not in source_paths:
  raw=p.read_bytes();files.append(dict(source_path=str(p),repository_path=prefix+"/"+p.relative_to(O).as_posix(),bytes=len(raw),sha256=sha(raw)))
manifest=dict(schema="heptatorch.publication-files.v1",files=files,sources=source_rows,
 original_complete_source_and_reports=rows,artifact_capsule_sha256=expected,
 status="READY_EXACT_BUILD_SOURCE_BYTES",full_native_raw_included=False)
dump(O/"publication-files.json",manifest)
index=dict(schema="heptatorch.compact-publication-index.v1",source_root=str(O),files=[
 dict(path=str(Path(row["source_path"]).relative_to(O)),repository_path=row["repository_path"],bytes=row["bytes"],sha256=row["sha256"]) for row in files],
 full_manifest=dict(path="publication-files.json",bytes=(O/"publication-files.json").stat().st_size,sha256=sha((O/"publication-files.json").read_bytes())))
index_path=O.parent/"canonical972-build-source-publication-v1-index.json"
index_path.write_text(json.dumps(index,sort_keys=True,separators=(",",":"))+"\n")
print(json.dumps(dict(status="PASS_EXACT_BUILD_SOURCE_BYTES_ONLY",directory=str(O),files=len(files),
 sources=len(source_rows),complete_artifacts=len(rows),manifest_sha256=sha((O/"publication-files.json").read_bytes()),
 index_path=str(index_path),index_bytes=index_path.stat().st_size,index_sha256=sha(index_path.read_bytes()),
 capsule_sha256=expected,verification_sha256=sha((O/"verification.json").read_bytes()))))
