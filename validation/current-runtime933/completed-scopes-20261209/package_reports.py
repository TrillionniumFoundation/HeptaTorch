#!/usr/bin/env python3
"""Freeze complete C6 scope reports, retaining their original bytes and scope."""
from pathlib import Path
import base64,hashlib,importlib.util,json,lzma,shutil
B=Path("/home/qq/heptatorch-cbbf7222-20261208")
O=B/"audit/canonical933-completed-scopes-publication-v1"
PREFIX="validation/current-runtime933/completed-scopes-20261209"
SOURCE="54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
IMAGE="955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284"
BUILD="f66caa7e62d22c01b0e5cfeaf1dbbf36401ab939310b76b44fe3f84020c22df5"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def copy(src,rel):
 dst=O/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 raw=Path(src).read_bytes()
 with dst.open("xb") as f:f.write(raw)
 return {"original_path":str(src),"publication_path":rel,"bytes":len(raw),"sha256":sha(raw)}
assert not O.exists();O.mkdir();(O/"payloads").mkdir()
rroot=B/"canonical933-two-source-blocked-groups-v1"
vroot=B/"canonical933-f64-view-c6-v1"
proot=B/"canonical933-public192-c6-v1"
reports=[
("current35.json",rroot/"current35/report.json"),
("resource7.json",rroot/"resource7/report.json"),
("two-groups-scoped-complete.json",rroot/"report.json"),
("f64-native1124.json",vroot/"report.json"),
("f64-physical1124.json",vroot/"physical-qualification.json"),
("f64-original188-reference.json",vroot/"reference/report.json"),
("f64-families936-reference.json",vroot/"reference/families/report.json"),
("f64-half-successors2-reference.json",B/"canonical933-f64-half-reference-c6-v1/reference/report.json"),
("public192-native.json",proot/"public192/native/report.json"),
("public192-qualified.json",proot/"public192/report.json"),
("public192-scoped-complete.json",proot/"report.json")]
rows=[]
for name,path in reports:
 raw=path.read_bytes();value=json.loads(raw)
 assert 0<len(raw)<=64<<20
 assert b"launch_nonce" not in raw and b"request_digest" not in raw
 z=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=6);encoded=base64.b64encode(z)
 row=dict(name=name,original_path=str(path),original_status=value.get("status"),
 raw_bytes=len(raw),raw_sha256=sha(raw),xz_bytes=len(z),xz_sha256=sha(z),
 base64_bytes=len(encoded),base64_sha256=sha(encoded),parts=[])
 for number,offset in enumerate(range(0,len(encoded),49152)):
  rel="payloads/"+name+".part-%03d.b64"%number;part=encoded[offset:offset+49152]
  (O/rel).write_bytes(part);row["parts"].append(dict(path=rel,bytes=len(part),sha256=sha(part)))
 rows.append(row)
capsule=dict(schema="heptatorch.lossless-report-capsule.v1",qualification_performed_by_capsule_reader=False,
 full_native_raw_included=False,native_execution_performed=False,reports=rows)
dump(O/"report-capsule.json",capsule)
copied=[]
reader=B/"audit/canonical933-typed-source-successors-publication-v2/readback_reports.py"
assert sha(reader.read_bytes())=="e94fc8e8b1d1bdd9a3b86f8d8155b07f843bbb371c2970ccd79785bfd34258e3"
copied.append(copy(reader,"readback_reports.py"))
for rel in ["two_source_blocked_groups_v1.py","f64_v6_launch.py","f64_v6_launch.source-proof.json","public192_scoped_v1.py"]:
 copied.append(copy(B/"full35-coordination-v6"/rel,"launchers/"+rel))
copied.append(copy(B/"launchers/canonical933-f64-v3-actual-launch-body.py","launchers/original-executed-v3-c-argv-body.py"))
copied.append(copy(B/"audit/canonical933-full35-v4-final-scope-v1.json","original-full35-failure-scope.json"))
copied.append(copy(Path(__file__),"package_reports.py"))
copied.append(copy(Path(__file__).with_suffix(".terminals.json"),"terminal-jobs.json"))
for name,path in [
("current35",rroot/"current35-execution"),
("resource7",rroot/"resource7-execution"),
("strict2",B/"canonical933-f64-view-execution-c6-v1/strict2-controls-reference"),
("f64-native",B/"canonical933-f64-view-execution-c6-v1/native"),
("f64-physical",B/"canonical933-f64-view-execution-c6-v1/physical-readback"),
("public192",proot/"public192-execution")]:
 for f in sorted(path.iterdir()):
  if f.is_file() and f.stat().st_size<=65536:
   raw=f.read_bytes()
   if b"launch_nonce" in raw or b"request_digest" in raw:raise ValueError("transport fields in "+str(f))
   copied.append(copy(f,"supervisors/"+name+"/"+f.name))
for p in [rroot/"current35/report.json",rroot/"resource7/report.json",vroot/"report.json",proot/"public192/report.json"]:
 v=json.loads(p.read_bytes())
 assert v["source_sha256"]==SOURCE and v["native_sha256"]==IMAGE and v["actual_build_sha256"]==BUILD
assert json.loads((rroot/"report.json").read_bytes())["status"]=="SCOPED_PASS_COMPLETE_ORIGINAL_CURRENT35_RESOURCE7"
assert json.loads((proot/"report.json").read_bytes())["status"]=="SCOPED_PASS_COMPLETE_ORIGINAL_PUBLIC192"
scope=dict(schema="heptatorch.canonical933.completed-scopes.v1",status="SCOPED_PASS_REPORTED_EXECUTIONS",
 source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=BUILD,
 current35=dict(cases=35,frames=6344,compared_values=2590274,preserved_state_version_differences=283),
 resource7=dict(cases=7,frames=378,checks=1060),
 f64_view=dict(cases=1124,native_sessions=1175,frames=55580,checks=392279,owner_reads=30220,mapping_reads=10,complete_physical_replay=True),
 public192=dict(cases=192,native_sessions=196,frames=3723,assertions=8584,packet_controls=18,allocation_controls=2,complete_physical_replay=True),
 original_full35_status="FAIL",original_full35_passing_groups=29,original_full35_total_groups=35,
 original_full35_report=dict(path=str(B/"canonical933-original35-numeric-v4/qualification.json"),bytes=78634769,
 sha256="2dfb7d6907cfa696d391e00d66d36c8b5a8c7571f130ee017450faa0e0f6ec13",complete_bytes_in_this_capsule=False),
 original_full35_failures_preserved=True,original_full35_now_qualified=False,
 independent_pool2d_child_pass_not_transferred=True,new_combined_image_qualified=False,
 full_native_raw_included=False,full_project_status="HOLD")
dump(O/"scope.json",scope)
capsule_sha=sha((O/"report-capsule.json").read_bytes())
spec=importlib.util.spec_from_file_location("offline_complete_reports",O/"readback_reports.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
verification=m.read(O,capsule_sha,O.parent/"canonical933-completed-scopes-restored-v1")
dump(O/"verification.json",verification)
for row in rows:assert sha(Path(row["original_path"]).read_bytes())==row["raw_sha256"]
readme="""# Completed original C6 scopes

These reports record actual executions on the same 933-function source, native image and 17-object build. The original current35 and resource7 entries, all 1,124 F64 view cases and 1,175 sessions, and the original public192 entry have completed with their original physical readers. The two successful Half view controls retain their explicit successor labels and strict independent Torch reference.

The original complete35 run remains FAIL with 29 passing groups. This directory does not replace that result, transfer the independently repaired MaxPool child's qualification, or qualify the future combined image. Full native request, frame, owner and reference archives remain in the report's bound execution directories and are not included here.

All 11 reports are complete original JSON bytes, losslessly compressed and divided into base64 parts. The reader reconstructs these bytes and preserves each original status. It does not rerun numerical qualification, native code or Torch.

Restore with:

    python3 readback_reports.py --directory . --expected-manifest-sha256 """+capsule_sha+""" --output restored-reports

The trusted manifest SHA256 is """+capsule_sha+""".
The copied v3 -c program is an exact saved argv body, not a claim that the original v3 process executed that saved physical file. The C6 launcher records its four explicit path substitutions and whole-file inverse. Public192 launcher bytes were physically read back before the sole numerical launch; an earlier transport writer outcome was unknown and was not treated as execution.

Terminal records omit only transport launch nonce fields. Current numerical reports and original failure records are unchanged.
"""
(O/"README.md").write_text(readme)
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file():
  raw=f.read_bytes();rel=str(f.relative_to(O))
  files.append(dict(source_path=str(f),repository_path=PREFIX+"/"+rel,bytes=len(raw),sha256=sha(raw)))
manifest=dict(schema="heptatorch.publication-files.v1",status="READY_EXACT_REPORT_BYTES",
 repository_prefix=PREFIX,files=files,sources=[],reports=rows,copied_sources_and_receipts=copied,
 verification_sha256=sha((O/"verification.json").read_bytes()),report_capsule_sha256=capsule_sha,
 full_native_raw_included=False,original_full35_status_preserved="FAIL",numerical_execution_performed_by_packager=False)
dump(O/"publication-files.json",manifest)
print(json.dumps(dict(status="PASS_EXACT_REPORT_BYTES_ONLY",directory=str(O),files=len(files),reports=len(rows),
 manifest_bytes=(O/"publication-files.json").stat().st_size,manifest_sha256=sha((O/"publication-files.json").read_bytes()),
 capsule_sha256=capsule_sha,verification_sha256=sha((O/"verification.json").read_bytes()))))
