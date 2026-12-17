#!/usr/bin/env python3
"""Archive original fixed-reference160 PASS and exact2748 normal112 PASS/48 FAIL without reexecuting numerics."""
import argparse,base64,hashlib,importlib.util,inspect,json,lzma,os,stat,sys,tarfile,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471":raise ValueError("whole common")
spec=importlib.util.spec_from_file_location("retained48_complete_capture_common",HERE/"common.py")
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
OWN=Path("/data/heptatorch-native-retainedview2748-normal160-execution-v2")
NEW=Path("/data/heptatorch-native-retainedview2748-normal304-execution-v1")
ROOTS={
 "actual-fixed-reference160":OWN/"reference160-v2",
 "actual-fixed-reference160-launch":OWN/"reference160-launch-v2",
 "complete-retainedview160-source-repository":OWN/"repository",
 "exact2748-complete-new-source-and-v3-basis":NEW/"source",
 "exact2748-native160-failure":NEW/"native160",
 "exact2748-native160-launch":NEW/"native160-launch",
 "captured-tool-authority":HERE.parent/"authority",
}
IMAGES={"2748":dict(
 source=dict(bytes=9091888,sha256="012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27"),
 native=dict(bytes=10493952,sha256="1b371bf337195af2ac57256ead6e575e9bacb737518c7e8fc9b28be5a582369b"),
 supervisor=dict(bytes=23154,sha256="4ca866d58aa5207582e637eeb9c399e1a123b3f34ae11901c7d0399215285f20"),
 stdout=dict(bytes=94492,sha256="8e48ab48164659f46880f73f047d7b2c1693acf5ee111cde7d77dabad6c4c2cf"),
 outer_h_terminal="authoritative_failed_exit1")}
class CountingReader:
 def __init__(self,path):self.stream=Path(path).open("rb");self.sha=hashlib.sha256();self.count=0
 def read(self,size=-1):
  raw=self.stream.read(size);self.count+=len(raw);self.sha.update(raw);return raw
 def close(self):self.stream.close()
def git_blob(path):
 n=path.stat().st_size;sha=hashlib.sha1(b"blob "+str(n).encode()+bytes([0]))
 with path.open("rb") as f:
  while b:=f.read(1048576):sha.update(b)
 return sha.hexdigest()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--source-manifest-sha256",required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual -I -S -B")
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);packet=out/"packet";packet.mkdir()
 inputs=C.source_manifest(HERE,a.source_manifest_sha256)
 process=C.module(HERE/"process.py","retained48_capture_original_supervisor",dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"))
 report=dict(status="RUNNING",native_or_Torch_started_by_capture=False,original_outcomes_reclassified=False)
 try:
  root=ROOTS["exact2748-native160-failure"];pins=IMAGES["2748"]
  top=json.loads(C.read(root/"report.json"))
  C.need(top["status"]=="FAIL_EXACT2748_RETAINEDVIEW160_NATIVE_AND_COMPLETE_RAW_REPLAY"
      and not top["native_plus_pure_qualification"],"preserved real native160 outer failure")
  native_root=root/"native-phase/retainedview160-current2748-v1"
  native_path=native_root/"native160-v1/report.json"
  native=json.loads(C.read(native_path))
  C.need(native["status"]=="FAIL_TYPED_RETAINED_VIEW2748_NORMAL160_NATIVE"
      and len(native["rows"])==112 and len(native["failures"])==48 and len(native["sessions"])==160
      and native["source"]==pins["source"]["sha256"] and native["native"]==pins["native"]["sha256"],
      "complete original112 normal successes and48 actual normal API release failures")
  expected=json.loads(C.read(ROOTS["captured-tool-authority"]/"native160-complete160-cases.json"))
  C.need(len(expected)==160 and [r["index"] for r in expected]==list(range(160))
      and native["sessions"]==[r["session"] for r in expected],"all160 complete raw transport summaries match observed h stream")
  C.need({row["id"] for row in native["rows"]}=={row["id"] for row in expected if row["passed"]}
      and {row["id"] for row in native["failures"]}=={row["id"] for row in expected if not row["passed"]},
      "entire original normal case partition preserved")
  C.need(all(f["error"]=="('release-clone-0', 'actual transaction status', 9, 0)" for f in native["failures"]),
      "all48 actual original errors remain identical")
  C.need(not (root/"pure-phase").exists(),"original native failure stopped controller before native pure replay")
  C.need(C.read(native_root/"native160-v1/cold-products-before.json")==
      C.read(native_root/"native160-v1/cold-products-after.json"),"entire original paired products unchanged during failed normal run")
  launch=ROOTS["exact2748-native160-launch"]
  receipt=json.loads(C.read(launch/"runner.json",pins["supervisor"]))
  C.need(receipt["exit_code"]==1 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
      and not receipt["forced_cleanup"] and not receipt["cleanup_errors"],"complete original9586 failed terminal, dual EOF and no cleanup")
  for stream in ("stdout","stderr"):
   C.need(C.simple(C.identity(launch/("runner."+stream)))==
       dict(bytes=receipt[stream+"_bytes"],sha256=receipt[stream+"_sha256"]),"whole failed child stream including EOF")
  C.need(C.simple(C.identity(launch/"runner.stdout"))==pins["stdout"],"entire failed run stdout identity")
  reference_root=ROOTS["actual-fixed-reference160"]
  ref=json.loads(C.read(reference_root/"report.json"))
  pure=json.loads(C.read(reference_root/"reference-readback.json"))
  C.need(ref["status"]=="PASS_COMPLETE_NEW_CI_PRIVATE_ACTUAL_TYPED_RETAINED_VIEW160"
      and ref["installation_files"]==17467 and ref["wheel_members"]==12567
      and ref["entire_before_after_custody_equal"]
      and pure["status"]=="PASS_COMPLETE_ACTUAL_TYPED_RETAINED_VIEW160_READBACK"
      and pure["complete_snapshots"]==56224 and pure["counts"]["cases"]==160
      and pure["counts"]["backward_success"]==640 and not pure["counts"]["backward_error"],
      "whole original fixed reference160 and zero-child complete reference replay passed")
  ref_receipt=json.loads(C.read(ROOTS["actual-fixed-reference160-launch"]/"process/runner.json",
      dict(bytes=1943,sha256="d8de0cff13301e2fff67e82f1b17261c8fae0bfc18e9881f0cc88ccdeb57eca3")))
  C.need(C.complete_receipt(ref_receipt,ref_receipt["argv"]),"complete original fixed reference supervisor terminal")
  outcomes=dict(native160=dict(top_report=C.simple(C.identity(root/"report.json")),
      native_report=C.simple(C.identity(native_path)),cases=160,passed=112,failed=48,
      native_pure_not_started=True,original_supervisor=pins["supervisor"]),
      reference160=dict(top_report=C.simple(C.identity(reference_root/"report.json")),
      pure_report=C.simple(C.identity(reference_root/"reference-readback.json")),cases=160,
      complete_snapshots=56224,backward_success=640,original_supervisor=C.simple(C.identity(ROOTS["actual-fixed-reference160-launch"]/"process/runner.json"))))
  populations={label:C.physical_files(root) for label,root in ROOTS.items()}
  paths={str(path):path for population in populations.values() for path in population.values()}
  environment=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json")
  C.need(C.simple(C.identity(environment))==dict(bytes=1744,sha256="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0"),"exact actual fixed environment contract")
  paths[str(environment)]=environment
  originals={name:C.identity(path) for name,path in sorted(paths.items())}
  C.need(all(row["nlink"]==1 for row in originals.values()),"all original files remain single-link")
  rows=[dict(archive_path="originals/%06d.bin"%i,original_path=name,**C.simple(row),mode=row["mode"],
      original_identity=row["identity"],original_nlink=row["nlink"]) for i,(name,row) in enumerate(originals.items())]
  archive=packet/"complete.tar.xz"
  with lzma.open(archive,"wb",preset=6) as compressed:
   with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
    for row in rows:
     info=tarfile.TarInfo(row["archive_path"]);info.size=row["bytes"];info.mode=row["mode"];info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
     reader=CountingReader(row["original_path"])
     try:
      tar.addfile(info,reader);C.need(reader.read(1)==b"" and reader.count==row["bytes"] and reader.sha.hexdigest()==row["sha256"],"every raw original archived through EOF")
     finally:reader.close()
  C.unchanged(originals);C.unchanged(inputs)
  for label,root in ROOTS.items():C.need(set(C.physical_files(root))==set(populations[label]),"complete original directory census unchanged")
  manifest=dict(schema="heptatorch.exact2748.normal160-successful-reference-and-native-failure-complete-original-packet.v1",
      files_count=len(rows),logical_bytes=sum(x["bytes"] for x in rows),files=rows,archive=dict(name=archive.name,**C.simple(C.identity(archive))),
      original_roots={k:str(v) for k,v in ROOTS.items()},images=IMAGES,actual_outcomes=outcomes,
      actual_reference160_passed=True,native160_passed=112,native160_failed=48,native160_pure_not_started=True,
      native160_numerically_qualified=False,all_previous_unknown_and_actual_failures_preserved=True,
      fixed_prefix_contents_duplicated=False,shared_original2293_and_cold743_archive_duplicated=False,
      external_dependency_note="Full original2293, exact2748 complete500 cold, source39 and prior normal48/96 packets remain separate frozen dependencies. Original17467 prefix custody is complete without duplicating the physical prefix. Actual160 reference PASS is distinct from native112 PASS/48 FAIL. No failed result is promoted by byte archival.")
  mp=C.save(packet/"manifest.json",manifest)
  directory=out/"verify-process";directory.mkdir()
  command=[sys.executable,"-I","-S","-B",str(HERE/"verify-archive.py"),"--packet",str(packet),"--manifest-sha256",mp["sha256"],"--report",str(out/"whole-archive-verification.json")]
  inspect.signature(process.execute).bind(command,directory,1200,cwd=out,mirror_stderr=False)
  receipt=process.execute(command,directory,1200,cwd=out,mirror_stderr=False)
  C.need(C.complete_receipt(receipt,command),"independent actual no-original-read whole archive verification")
  verification=json.loads(C.read(out/"whole-archive-verification.json"))
  C.need(verification["files"]==len(rows) and verification["logical_bytes"]==manifest["logical_bytes"]
      and not verification["original_payload_paths_read"] and verification["children_started"]==0,"every member independently verified")
  C.unchanged(originals);C.unchanged(inputs)
  report.update(status="PASS_COMPLETE_NORMAL160_REFERENCE_PASS_AND_NATIVE48_FAILURE_ALL_ORIGINALS_ARCHIVED",
      complete_original_files=len(rows),complete_original_bytes=manifest["logical_bytes"],
      original_roots=manifest["original_roots"],archive=C.simple(C.identity(archive)),manifest=C.simple(mp),
      images=IMAGES,actual_outcomes=outcomes,reference_cases=160,reference_complete_snapshots=56224,
      native_cases=160,native_passed=112,native_failed=48,native_pure_not_started=True,
      verify_receipt=receipt,verification_report=C.simple(C.identity(out/"whole-archive-verification.json")),
      original_source_inputs=inputs,whole_original_inputs_unchanged=True)
  C.save(out/"report.json",report)
  objects=out/"objects";objects.mkdir();prefix="reports/native2748_retainedview160_complete_v1"
  selected={}
  for name,path in C.physical_files(HERE).items():selected[prefix+"/source/"+name]=path
  for name,path in C.physical_files(directory).items():selected[prefix+"/archive-verifier/"+name]=path
  selected[prefix+"/archive-index.json"]=packet/"manifest.json"
  selected[prefix+"/complete-capture-report.json"]=out/"report.json"
  selected[prefix+"/whole-archive-verification.json"]=out/"whole-archive-verification.json"
  parts=[];whole=hashlib.sha256();size=0
  with archive.open("rb") as source:
   index=0
   while block:=source.read(393216):
    name="payload/part-%05d.b64"%index;path=objects/name;path.parent.mkdir(parents=True,exist_ok=True)
    encoded=base64.b64encode(block)+b"\n";path.write_bytes(encoded)
    C.need(base64.b64decode(encoded.strip(),validate=True)==block,"whole reversible ASCII transport")
    parts.append(dict(path=name,raw_bytes=len(block),raw_sha256=hashlib.sha256(block).hexdigest(),**C.simple(C.identity(path))))
    selected[prefix+"/"+name]=path;whole.update(block);size+=len(block);index+=1
  C.need(C.simple(manifest["archive"])==dict(bytes=size,sha256=whole.hexdigest()),"complete transport source identity")
  index=dict(schema="heptatorch.complete-original-XZ-ASCII-parts.v1",archive=C.simple(manifest["archive"]),parts=parts,archive_index_sha256=mp["sha256"])
  C.save(objects/"archive-parts.json",index);selected[prefix+"/archive-parts.json"]=objects/"archive-parts.json"
  prepared=[]
  for path,local in sorted(selected.items()):
   row=C.identity(local);prepared.append(dict(path=path,local_path=str(local),**C.simple(row),blob=git_blob(local),mode="100644",physical_mode=row["mode"]))
  C.save(out/"prepared-map.json",dict(schema="heptatorch.complete-local-prepared-publication-map.v1",files=prepared,full_local_bytes_sha256_gitSHA1_checked=True,network_executed=False,main_ref_mutated=False))
  print(json.dumps(dict(status=report["status"],files=len(rows),logical_bytes=manifest["logical_bytes"],
      archive=manifest["archive"],parts=len(parts),prepared_objects=len(prepared),prepared_map=C.simple(C.identity(out/"prepared-map.json")),
      prepared_map_path=str(out/"prepared-map.json")),sort_keys=True),flush=True)
 except BaseException as error:
  C.save(out/"failure-report.json",dict(report,error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc()))
  raise
if __name__=="__main__":main()
