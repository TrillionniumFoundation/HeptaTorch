#!/usr/bin/env python3
"""Verify literal archives and replay the frozen field comparator without a native process."""
import argparse,hashlib,importlib.util,io,json,lzma,pathlib,sys,tarfile

HERE=pathlib.Path(__file__).resolve().parent
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read_checked(path,expected):
 raw=path.read_bytes()
 assert pin(raw)=={k:expected[k] for k in ("bytes","sha256")},str(path)
 return raw
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--extract",type=pathlib.Path)
 ap.add_argument("--require-final-pass",action="store_true")
 args=ap.parse_args()
 freeze=json.loads((HERE/"freeze.json").read_bytes())
 assert pin((HERE/"freeze.json").read_bytes())["sha256"]=="b0a0e87b6e65b1ab3868378ea8aad12db85d2b91b650b08539cd866eb58e7600"
 for name in ("run.py","cases.py"):read_checked(HERE/name,freeze["source"][name])
 matrix_raw=lzma.decompress((HERE/"frozen-cases.json.xz").read_bytes())
 assert pin(matrix_raw)==freeze["matrix"]
 matrix=json.loads(matrix_raw);assert len(matrix["cases"])==976
 extra=HERE/"zero_axis_controls_v1"
 assert pin((extra/"freeze.json").read_bytes())["sha256"]=="b5168eeae514ddaf1f060c7be56e50d92f9ca8aaf5f9ad2935e11733105331cc"
 xf=json.loads((extra/"freeze.json").read_bytes())
 for name,record in xf["source"].items():read_checked(extra/name,record)
 extra_raw=read_checked(extra/"cases.json",xf["matrix"]);extra_matrix=json.loads(extra_raw)
 assert len(extra_matrix["cases"])==16
 assert not ({c["id"] for c in matrix["cases"]}&{c["id"] for c in extra_matrix["cases"]})
 spec=importlib.util.spec_from_file_location("frozen_f64_saved_observer",HERE/"run.py")
 observer=importlib.util.module_from_spec(spec);spec.loader.exec_module(observer)
 assert observer.encoded_cases()==matrix_raw
 pairs=[
 ("baseline7a8","reference-v1/results.json","recovered-native-aggregates-v1/baseline7a8.json","comparison-baseline-v1/report.json",976,608),
 ("mathc6eb","reference-v1/results.json","recovered-native-aggregates-v1/mathc6eb.json","comparison-math-v3-v1/report.json",976,906),
 ("divb2ac","reference-v1/results.json","candidate-div-layout-v1/capture/results.json","candidate-div-layout-v1/comparison/report.json",976,949),
 ("zero5cda_subset96","candidate-zero-axis-v1-subset96/reference-subset.json","candidate-zero-axis-v1-subset96/capture/results.json","candidate-zero-axis-v1-subset96/comparison/report.json",96,93),
 ("controls_c6eb","zero-axis-controls-v1-results/reference/results.json","zero-axis-controls-v1-results/baseline-c6eb/results.json","zero-axis-controls-v1-results/compare-baseline-c6eb/report.json",16,7),
 ("controls_5cda","zero-axis-controls-v1-results/reference/results.json","zero-axis-controls-v1-results/candidate-5cda/results.json","zero-axis-controls-v1-results/compare-candidate-5cda/report.json",16,13)]
 index=json.loads((HERE/"evidence/archives.json").read_bytes())
 if index["final992_included"]:
  pairs += [
   ("final13_original976","reference-v1/results.json","final-current-client-v1/original976/capture/results.json","final-current-client-v1/original976/comparison/report.json",976,None),
   ("final13_zero_axis16","zero-axis-controls-v1-results/reference/results.json","final-current-client-v1/zero_axis16/capture/results.json","final-current-client-v1/zero_axis16/comparison/report.json",16,None)]
 needed={p for row in pairs for p in row[1:4]}
 needed.update(["final-current-client-v1/report.json","final-current-client-v1/inputs.json","final-current-client-v1-controller/terminal.json","final-current-client-v1-controller/request.json","client-profiles-v1/profiles.json"])
 saved={};seen=set();verified_members={};archive_checks=[]
 if args.extract:args.extract.mkdir(parents=True,exist_ok=False)
 for a in index["archives"]:
  raw=b"".join(read_checked(HERE/"evidence"/p["path"],p) for p in a["parts"])
  assert pin(raw)==a["archive"],a["label"]
  mraw=lzma.decompress(read_checked(HERE/"evidence"/a["members"]["path"],a["members"]))
  assert pin(mraw)==a["members"]["uncompressed"]
  entries=json.loads(mraw);expected={r["path"]:r for r in entries};assert len(expected)==len(entries)
  observed=set();raw_bytes=0
  with tarfile.open(fileobj=io.BytesIO(raw),mode="r:xz") as tf:
   for member in tf:
    assert member.isfile() and member.name in expected and member.name not in observed,member.name
    logical=pathlib.PurePosixPath(member.name)
    assert not logical.is_absolute() and ".." not in logical.parts
    assert member.name not in seen,"archive member collision: "+member.name
    data=tf.extractfile(member).read()
    assert pin(data)=={k:expected[member.name][k] for k in ("bytes","sha256")},member.name
    observed.add(member.name);seen.add(member.name);verified_members[member.name]=pin(data);raw_bytes+=len(data)
    if member.name in needed:saved[member.name]=data
    if args.extract:
     dst=args.extract.joinpath(*logical.parts);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
  assert observed==set(expected) and len(observed)==a["files"] and raw_bytes==a["uncompressed_bytes"]
  archive_checks.append({"label":a["label"],"files":len(observed),"bytes":raw_bytes,"literal_identity":"PASS"})
 results=[]
 for label,rp,np,cp,count,known_passed in pairs:
  ref=json.loads(saved[rp]);native=json.loads(saved[np]);report=json.loads(saved[cp])
  assert pin(saved[rp])==report["reference"] and pin(saved[np])==report["native"],label
  assert ref["backend"]=="torch" and native["backend"]=="native",label
  assert ref["torch_version"]==observer.ORACLE_VERSION and ref["torch_git_version"]==observer.ORACLE_COMMIT
  assert ref["case_sha256"]==native["case_sha256"]==report["case_sha256"]
  assert len(ref["results"])==len(native["results"])==count
  assert [r["id"] for r in ref["results"]]==[r["id"] for r in native["results"]]
  rows=[]
  for r,n in zip(ref["results"],native["results"]):
   diff=observer.differences(r,n,r["dtype"])
   rows.append({"id":r["id"],"passed":not diff,"differences":diff})
  assert rows==report["rows"],label
  passed=sum(r["passed"] for r in rows)
  assert count==report["cases"] and passed==report["passed"]
  if known_passed is not None:assert passed==known_passed
  if label.startswith("final13_"):
   assert len(native["bindings"])==13
   assert native["native_image"]["sha256"]=="db8ee65f7864464b40bc52f31efbf567769f1014519f7a43bcdfff1725238f54"
  elif label!="zero5cda_subset96":
   assert native["bindings"]==freeze["bindings"],label
  results.append({"stage":label,"cases":count,"passed":passed,"status":"PASS" if passed==count else "FAIL"})
 final_pass=False
 if index["final992_included"]:
  final=json.loads(saved["final-current-client-v1/report.json"])
  inputs=json.loads(saved["final-current-client-v1/inputs.json"])
  control=json.loads(saved["final-current-client-v1-controller/request.json"])
  terminal=json.loads(saved["final-current-client-v1-controller/terminal.json"])
  profiles=json.loads(saved["client-profiles-v1/profiles.json"])
  assert profiles["original12"]["modules"]==freeze["bindings"]
  assert profiles["current13"]["modules"]==final["client_variant"]
  for profile in profiles.values():
   for name,expected in profile["modules"].items():
    assert verified_members[profile["root"]+"/"+name]==expected
  final_counts={r["stage"]:r for r in results if r["stage"].startswith("final13_")}
  final_pass=all(r["passed"]==r["cases"] for r in final_counts.values())
  assert final["passed"]==final_pass and final["distinct_cases"]==992
  assert len(final["client_variant"])==13 and final["client_variant"]==inputs["request"]["client_pins"]
  assert inputs["original_frozen12"]==freeze["bindings"]
  assert control["stdin"]["client_pins"]==final["client_variant"]
  assert final["observer_functions_changed"] is False and final["numeric_policy_changed"] is False
  assert final["original_frozen12_results_reassigned"] is False
  assert terminal["timed_out"] is False and terminal["native_products_unchanged"] is True
  assert terminal["exit_code"]==(0 if final_pass else 1)
 summary={"schema":"heptatorch.f64-binary-v2.saved-evidence-verification.v1","archive_integrity":"PASS","frozen_comparator_replay":"PASS","archives":archive_checks,"stages":results,"final992_included":index["final992_included"],"final992_pass":final_pass,"distinct_case_population":992,"native_wire_reexecution_performed":False,"full_pytorch_rewrite_complete":False}
 print(json.dumps(summary,sort_keys=True,indent=2))
 return 0 if not args.require_final_pass or final_pass else 1
if __name__=="__main__":raise SystemExit(main())
