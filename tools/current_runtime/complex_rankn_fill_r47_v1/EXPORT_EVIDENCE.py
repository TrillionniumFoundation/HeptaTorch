#!/usr/bin/env python3
"""Freeze complete complex rank-N fill implementation, failures and controls."""
import ast,hashlib,io,json,sys,tarfile,time
from pathlib import Path
B=Path("/home/qq/HeptaTorch-work/r47-complex-rankn-fill-39d4e389")
P=B/"publication-v1";E=B/"evidence-v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 assert p.is_file() and not p.is_symlink(),str(p)
 return p.read_bytes()
def row(p):return {"path":str(p),**pin(read(p))}
def enc(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,r):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(r)
 assert read(p)==r
 return row(p)
def native(name,count,matched):
 p=B/name/"REPORT.json";q=json.loads(read(p))
 assert (q["observed"],q["matched"],q["mismatched"])==(count,matched,count-matched) and q.get("failure") is None
 batches=[]
 for b in q["batches"]:
  o,r,t=b["owner_summary"],b["replay"],b["native_terminal"]
  assert b["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"
  assert o["all_eight_tables_checked"] and o["only_descriptor_pages_remain"]
  assert r["all_wire_bytes_equal"] and r["owner"]["status"]=="PASS"
  assert r["owner"]["reads"]==r["owner"]["expected_reads"] and all(x["equal"] for x in r["owner"]["records"])
  for z in (t,r["terminal"]):
   assert z["exit_code"]==0 and z["process_stopped"] and z["clean_eof"] and z["error"] is None and not z["cleanup_errors"]
   assert z["attempted_frames"]==z["completed_frames"]
  batches.append(dict(status=b["status"],frames=t["completed_frames"],full_owner_reads=o["full_owner_reads"],
   all_eight_tables_checked=True,only_descriptor_pages_remain=True,all_wire_bytes_equal=True,all_owner_bytes_equal=True))
 return dict(report=row(p),status=q["status"],observed=count,matched=matched,mismatched=count-matched,elapsed_seconds=q.get("elapsed_seconds"),batches=batches)
def main():
 start=time.monotonic();ip=B/"source-v2/STATIC_SOURCE_INDEX.json";ir=read(ip);ix=json.loads(ir)
 assert pin(ir)["sha256"]=="24367cf6a104b1e5a8057586f33331aa22bb7b7dba6711da503f3ab59fd19f24"
 parent=json.loads(read(Path(ix["parent_index"]["path"])))
 for group,count in (("source82",82),("client14",14),("canonical_client14",14)):
  assert len(ix[group])==count
  for name,v in ix[group].items():
   r=read(Path(v["path"]));assert pin(r)=={k:v[k] for k in ("bytes","sha256")}
   if group!="source82":assert r==read(Path(parent[group][name]["path"]))
   if name.endswith(".py"):ast.parse(r,filename=name)
 assert ix["unit_count"]==64 and len(ix["limits"])==14
 assert tuple(ix[k] for k in ("functions","blocks","instructions","external_calls"))==(4461,44286,211660,26479)
 n=row(B/"cold-v2/heptatorch");assert n["sha256"]=="312c1d3e4d3252affa6f1f69bc164681188ab124351453ba4fe6f4e90ddd36d3" and n["bytes"]==16769024
 cold=json.loads(read(B/"cold-v2/build.json"));assert cold["status"]=="PASS_NATIVE_BUILD_ONLY" and cold["all_inputs_unchanged"]
 st=json.loads(read(B/"source-v2/REPORT.json"));assert st["maximum_ssa_slot"]==2046 and st["all110_input_output_readback"]
 assert set(st["changed_native_functions"])=={"complex_fill_v1","native_f32_nograd_fill_admit_v1","native_half_cast_fill_audit_r47_v1"}
 runs={name:native(name,count,matched) for name,count,matched in [
  ("baseline-four-canonical-v1",4,0),("four-canonical-v1",4,0),("four-matching-v1",4,0),
  ("four-canonical-v2",4,4),("four-matching-v2",4,4),("controls30-canonical-v2",30,30),("controls30-matching-v2",30,30)]}
 mp=B/"model-controls-v1/REPORT.json";m=json.loads(read(mp));assert m["passed"]==18 and len(m["results"])==18
 assert all(x["status"]=="PASS_COMPLETE_HIA_ACTUAL_OWNER_FILL_CONTROL" for x in m["results"])
 pos=[x for x in m["results"] if x["control"]=="valid"];neg=[x for x in m["results"] if x["control"]!="valid"]
 assert len(pos)==2 and len(neg)==16
 assert all(x["result"]==1 and x["error_word"]==0 for x in pos)
 assert all(x["result"]==0 and x["unchanged_except_error_word"] for x in neg)
 dp=B/"export-package-v1/DURABLE_JOBS.json";d=json.loads(read(dp));assert len(d)==17
 assert all(x["status"]["state"] in ("succeeded","failed") and x["status"]["output_complete"] and x["status"]["output_durable"] for x in d)
 binding=dict(schema="r47.complex-rankn-fill.endpoint-binding.v1",source_index=row(ip),runtime=ix["source82"]["tools/current_runtime/source/runtime.hepta"],
  native=n,cold_build=row(B/"cold-v2/build.json"),structure_report=row(B/"source-v2/REPORT.json"),limits=ix["limits"],image_headroom_bytes=8192,
  all110_files_verified=True,both_clients_unchanged=True)
 controls=[72,792,793,794,795,796,804,805,806,807,808,809,864,865,866,867,868,990,1080,2250,2251,2254,2864,2865,2872,2873,2878,2879,2884,2888]
 actual=dict(schema="r47.complex-rankn-fill.actual-results.v1",status="PASS_ORIGINAL34_BOTH_CLIENTS_AND_COMPLETE_HIA_OWNER_CONTROLS",
  endpoint=binding,new_original_cases=[2874,2875,2876,2877],existing_original_controls=controls,distinct_original_cases_per_client=34,
  full_original3043_run=False,full_source257_run=False,full_pytorch_rewrite_complete=False,portable_R50_R51_equivalence_claim=False,
  changed_native_functions=st["changed_native_functions"],maximum_ssa_slot=2046,all8950_SSA_CFG_functions_checked=True,all14_original_limits_unchanged=True,
  source_census={k:ix[k] for k in ("functions","blocks","instructions","external_calls","unit_count")},native_runs=runs,
  actual_owner_model=dict(report=row(mp),positive=2,negative=16,native_executed=False,whole_HIA_helpers_execute=True,negative_payload_and_owner_unchanged_except_error_word=True),
  first_failures_preserved=dict(original_image="9dd193bab0240bda006542bfc70fbf8c0fc0520fe291879bf599cddb5c998dd4",
   original_fields_different_per_case=[39,17,39,17],original_native_errors=[7,5,7,5],first_candidate_native_errors=[9,9,9,9],
   root_cause="whole Owner dtype audit rejected rank-N C32 leaf",failed_orchestration_jobs=["1a2bfc65545-49c7-10653","1a2bfc64048-49c7-1064e"],
   orchestration_failure="request filename typo; no native launched; preserved and corrected under fresh durable identities"),durable_jobs=row(dp))
 roots=["baseline-four-canonical-v1","four-canonical-v1","four-matching-v1","four-canonical-v2","four-matching-v2","controls30-canonical-v2","controls30-matching-v2",
  "model-2874-v1","model-2874-v2","model-2874-v3","model-2875-v3","model-controls-v1","package-v1","package-v2","model-package-v1","model-package-v2",
  "controls-package-v1","source-inspection-v1","export-package-v1"]
 paths=set()
 for name in roots:
  root=B/name;assert root.is_dir(),str(root);paths.update(p for p in root.rglob("*") if p.is_file())
 for name in ("source-v1","source-v2"):paths.update(p for p in (B/name).iterdir() if p.is_file())
 for name in ("cold-v1","cold-v2"):paths.add(B/name/"build.json")
 paths.update(B.glob("*_REQUEST.json"))
 rows=[dict(member=str(p.relative_to(B)),original_path=str(p),**pin(read(p))) for p in sorted(paths)]
 E.mkdir(exist_ok=False);archive=E/"EVIDENCE.tar.xz"
 with tarfile.open(archive,"w:xz",preset=1) as f:
  for v in rows:
   r=read(Path(v["original_path"]));assert pin(r)=={k:v[k] for k in ("bytes","sha256")}
   info=tarfile.TarInfo(v["member"]);info.size=len(r);info.mode=0o644;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
   f.addfile(info,io.BytesIO(r))
 expected={v["member"]:v for v in rows};seen=set()
 with tarfile.open(archive,"r:xz") as f:
  for info in f:
   assert info.isfile() and info.name in expected and info.name not in seen;seen.add(info.name)
   assert pin(f.extractfile(info).read())=={k:expected[info.name][k] for k in ("bytes","sha256")}
 assert seen==set(expected)
 for v in rows:assert pin(read(Path(v["original_path"])))=={k:v[k] for k in ("bytes","sha256")}
 ei=dict(schema="r47.complex-rankn-fill.evidence-index.v1",files=len(rows),decoded_bytes=sum(v["bytes"] for v in rows),members=rows,
  all_members_read_back=True,all_original_records_unchanged=True,excluded="native binaries, compiled objects and duplicate complete110 source trees; exact identities bound separately")
 eir=put(E/"EVIDENCE_INDEX.json",enc(ei))
 location=dict(schema="r47.complex-rankn-fill.evidence-location.v1",host="ai395",archive=row(archive),index=eir,files=len(rows),decoded_bytes=ei["decoded_bytes"],
  all_members_read_back=True,all_original_records_unchanged=True)
 P.mkdir(exist_ok=False)
 copies={"INTEGRATE.py":B/"package-v2/INTEGRATE.py","variants/INTEGRATE.v1.py":B/"package-v1/INTEGRATE.py","FILL_MODEL_CONTROLS.py":B/"controls-package-v1/FILL_MODEL_CONTROLS.py",
  "DIAGNOSE_FILL_MODEL.py":B/"model-package-v2/DIAGNOSE_FILL_MODEL.py","variants/DIAGNOSE_FILL_MODEL.v1.py":B/"model-package-v1/DIAGNOSE_FILL_MODEL.py",
  "EXPORT_EVIDENCE.py":Path(__file__),"STATIC_SOURCE_INDEX.json":ip,"MODEL_CONTROLS.json":mp,"DURABLE_JOBS.json":dp}
 for name,path in copies.items():put(P/name,read(path))
 put(P/"ENDPOINT_BINDING.json",enc(binding));put(P/"ACTUAL_RESULTS.json",enc(actual));put(P/"EVIDENCE_LOCATION.json",enc(location))
 readme="""# Complex rank-N no-grad fill

Original cases2874–2877 cover rank5/rank6 C32 input fill and C64 cast-output
fill under no-grad. They now match exact reference data, version, warnings
and backward observations on both clients.

Three native functions change, with eight additional HIA instructions:
native_f32_nograd_fill_admit_v1 admits bounded tracked plain C32 leaves;
complex_fill_v1 selects rank-N cast kind43 while inline keeps64162;
native_half_cast_fill_audit_r47_v1 recognizes that leaf in whole-Owner
dtype audit. Complete graph and Owner validation, version checks,
all-address preflight, stores and version commit remain active.
Both14-file clients are byte-for-byte unchanged.

The four failures pass4/4 and unchanged original24 plus highrank6 pass30/30,
on both clients. Every native batch checks all eight Owner tables, final
release census, full wire replay and full Owner-byte replay.
Complete-HIA actual-Owner controls pass2 positive and16 negative cases.
They cover grad mode, rank65, requires-grad, cross-rank kind, missing view
row, missing storage, offset overflow and unrelated invalid dtype. Every
rejection preserves all payload and Owner bytes except the error word.

All64 units, all14 limits, all8950 SSA/CFG bodies and a fresh65-command
build pass. Maximum SSA slot2046; image16,769,024 bytes;8192 bytes headroom.
The original failures and first candidate status9 failures remain in the
evidence archive, along with both pre-native request-path launch mistakes.

INTEGRATE.py applies three reversible edits to pinned parent index
028d4596ad5ff06bad1ca1aaeee69ac0f4f1ca0c469f560039cfae1848d8d3d1:

    python3 -I -S -B INTEGRATE.py --assembler COMPLETE_ROUTES.py --source-index PARENT_STATIC_SOURCE_INDEX.json --guards ORIGINAL_GUARDS --output FRESH_DIRECTORY

STATIC_SOURCE_INDEX.json binds110 files. ENDPOINT_BINDING.json binds the
native build. ACTUAL_RESULTS.json records exact cases and results.
FILL_MODEL_CONTROLS.py executes the complete HIA helpers on captured Owner
data. EVIDENCE_LOCATION.json pins the full archive and per-member index.
EXPORT_EVIDENCE.py verifies every source and archived record.

This package qualifies34 distinct original cases per client on native312c.
It does not claim full3043, full source257, portable R50/R51 equivalence or
completion of the PyTorch rewrite. Later joint endpoints and their full
population results are recorded separately.
"""
 put(P/"README.md",readme.encode())
 manifest=dict(schema="r47.complex-rankn-fill.publication-manifest.v1",files={str(p.relative_to(P)):pin(read(p)) for p in sorted(P.rglob("*")) if p.is_file()},evidence=location)
 put(P/"MANIFEST.json",enc(manifest))
 print(json.dumps(dict(status=actual["status"],publication=str(P),files=len(manifest["files"])+1,manifest=row(P/"MANIFEST.json"),
  actual_results=row(P/"ACTUAL_RESULTS.json"),source_index=row(ip),evidence=location,elapsed_seconds=time.monotonic()-start),sort_keys=True),flush=True)
if __name__=="__main__":main()
