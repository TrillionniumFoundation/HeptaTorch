#!/usr/bin/env python3
"""Capture complete Half/BFloat16 clone108 success, predecessor108 failure, fixed reference, normal4 checks and both exact cold builds without reexecuting numerical producers."""
import argparse,base64,hashlib,importlib.util,inspect,json,lzma,os,stat,sys,tarfile,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471":raise ValueError("whole common")
spec=importlib.util.spec_from_file_location("retained48_complete_capture_common",HERE/"common.py")
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
NATIVE=Path("/data/heptatorch-native-lowrank-half-clone2833-normal108-v1")
PURE=Path("/data/heptatorch-native-lowrank-half-clone2833-pure108-v1")
CANDIDATE=Path("/data/heptatorch-native-lowrank-half-clone2833-candidate-v1")
OLD_NATIVE=Path("/data/heptatorch-native-lowrank-half-clone2832-normal108-v1")
OLD_CANDIDATE=Path("/data/heptatorch-native-lowrank-half-clone2832-candidate-v1")
REFERENCE=Path("/data/heptatorch-halfclone108-fixed215-reference-v1")
FIXED=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2")
PROJECT=Path("/data/heptatorch-root26f138-r33-native2743/new2743/project")
PARENT=Path("/data/heptatorch-native-combined2806-retained160-candidate-v1/paired/composed/aggregate.hepta")
ROOTS={"complete-native2833-108-PASS":NATIVE,"complete-independent-pure2833-108-PASS":PURE,
 "complete-source-and-both-cold2833":CANDIDATE,"complete-native2832-108-FAIL":OLD_NATIVE,
 "complete-source-and-both-cold2832":OLD_CANDIDATE,
 "complete-native2832-normal4":Path("/data/heptatorch-native-lowrank-half-clone2832-normal4-v1"),
 "complete-pure2832-normal4":Path("/data/heptatorch-native-lowrank-half-clone2832-pure4-v1"),
 "complete-actual-fixed108-and-pure":REFERENCE,"complete-fixed-original11-source":FIXED,
 "captured-tool-authority":HERE.parent/"authority"}
IMAGES=json.loads("{\"2832\":{\"source\":{\"bytes\":9392484,\"sha256\":\"97117653d39b2d82601edc0bd0b43ae9234edbd4ae03606921ccd3d0b701a7c7\"},\"native_sha256\":\"3bf40d3facd72c68d51c189bd1de9b1ca96f3a49f6129ef4b610aa3dd548780c\"},\"2833\":{\"source\":{\"bytes\":9396091,\"sha256\":\"ca86627659a2c36802e6a163635e74c3cf6ddcbaeeb4057262376588c161a820\"},\"native_sha256\":\"a3d3de65a0f3b092b297a998f2ecfc02f2fcc8a3fb6da99542561576e13f13ec\"}}")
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
  pins=json.loads(C.read(HERE/"frozen-pins.json"))
  nout=json.loads(C.read(NATIVE/"outcome.json",pins["native_outcome"]))
  pout=json.loads(C.read(PURE/"outcome.json",pins["pure_outcome"]))
  previous=json.loads(C.read(OLD_NATIVE/"outcome.json",pins["previous_native_outcome"]))
  reference=json.loads(C.read(REFERENCE/"outcome.json",pins["reference_outcome"]))
  C.need(nout["status"]=="PASS_HALFCLONE2833_NORMAL108_COMPLETE"
      and pout["status"]=="PASS_HALFCLONE2833_PURE108_CHILD","whole actual native/pure108 success")
  for outcome,root,label in ((nout,NATIVE,"native-process"),(pout,PURE,"pure-process")):
   receipt=json.loads(C.read(root/label/"runner.json"))
   C.need(receipt==outcome["receipt"] and C.complete_receipt(receipt,receipt["argv"]),"whole original9586 success receipt")
   for stream in ("stdout","stderr"):
    C.need(C.simple(C.identity(root/label/("runner."+stream)))==dict(bytes=receipt[stream+"_bytes"],sha256=receipt[stream+"_sha256"]),"entire actual supervisor stream")
  ns,ps=nout["summary"],pout["summary"]
  C.need(ns["cases"]==108 and not ns["failed"] and ns["differences_by_field"]=={}
      and ns["frames"]==21060 and ns["owners"]==42120 and ns["source"]==IMAGES["2833"]["source"]
      and ns["native"]["sha256"]==IMAGES["2833"]["native_sha256"],"whole exact native108 result")
  C.need(ps["cases"]==ps["sessions"]==108 and ps["frames"]==21060 and ps["Owner_endpoints"]==42120
      and ps["logical_Owner_bytes"]==29367396288 and ps["original_files"]==3259
      and ps["original_logical_bytes"]==120434826 and ps["children_started"]==0 and ps["Torch_executed"] is False
      and ps["audit"]==dict(process_attempts=0,Torch_import_attempts=0),"whole actual independent pure108 scope")
  C.need(C.simple(C.identity(NATIVE/"native108/report.json"))==pins["native_report"]
      and C.simple(C.identity(PURE/"pure108/report.json"))==pins["pure_report"],"whole native and pure reports")
  C.need(previous["summary"]["cases"]==108 and previous["summary"]["failed"]==list(range(108))
      and previous["summary"]["differences_by_field"]==dict(version=1908)
      and previous["summary"]["source"]==IMAGES["2832"]["source"]
      and previous["summary"]["native"]["sha256"]==IMAGES["2832"]["native_sha256"],"entire original108 version FAIL retained")
  pr=previous["receipt"]
  C.need(pr["started"] and pr["exit_code"]==1 and pr["stdout_EOF"] and pr["stderr_EOF"]
      and not pr["stderr_bytes"] and not pr["forced_cleanup"] and not pr["cleanup_errors"]
      and json.loads(C.read(OLD_NATIVE/"native-process/runner.json"))==pr,"entire actual original failed process")
  C.need(C.simple(C.identity(OLD_NATIVE/"native108/report.json"))==previous["complete_report"],"entire original failed report")
  for stream in ("stdout","stderr"):
   C.need(C.simple(C.identity(OLD_NATIVE/"native-process"/("runner."+stream)))==dict(bytes=pr[stream+"_bytes"],sha256=pr[stream+"_sha256"]),"entire original failed process stream")
  paired_outcomes={}
  for version,candidate in (("2832",OLD_CANDIDATE),("2833",CANDIDATE)):
   paired_path=candidate/"paired/report.json";paired=json.loads(C.read(paired_path));image=IMAGES[version]
   C.need(paired["complete_products_identical"] and paired["complete_parent_inverse"] and paired["all_inputs_unchanged"]
       and paired["functions"]==int(version) and paired["source"]==image["source"]
       and paired["native_sha256"]==image["native_sha256"],"whole exact independently built image")
   C.need(paired["paired_artifacts"]==172 and set(paired["builds"])=={"native-first","native-second"}
       and all(x["units"]==55 and len(x["artifacts"])==172 for x in paired["builds"].values()),"both55-unit172-product cold builds")
   C.need(C.simple(C.identity(candidate/"paired/composed/aggregate.hepta"))==image["source"],"complete original HIA")
   for label in ("native-first","native-second"):
    C.need(C.simple(C.identity(candidate/"paired"/label/"runtime.hepta"))==image["source"]
        and C.identity(candidate/"paired"/label/"heptatorch")["sha256"]==image["native_sha256"],"complete both original native sources and ELF")
   paired_outcomes[version]=C.simple(C.identity(paired_path))
  C.need(reference["status"]=="PASS_NEW_FIXED_HALF_CLONE108_AND_INDEPENDENT_PURE","original actual fixed108 terminal")
  C.source_manifest(FIXED,"39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46")
  original_reader=C.module(HERE/"basis-native108-driver.py","complete_original_fixed108_read",pins["original_driver"])
  recipes,actual_cases=original_reader.reference(REFERENCE)
  C.need(len(recipes)==len(actual_cases)==108,"all unchanged original fixed108 recipes and entire actual case files")
  del recipes,actual_cases
  outcomes=dict(native108=ns,pure108=ps,previous_native108_failure=previous["summary"],
      native_terminal=pins["native_outcome"],pure_terminal=pins["pure_outcome"],
      previous_failed_terminal=pins["previous_native_outcome"],fixed_reference_terminal=pins["reference_outcome"],
      complete_paired_reports=paired_outcomes,reference108_whole_original_reader_revalidated=True)
  populations={label:C.physical_files(root) for label,root in ROOTS.items()}
  paths={str(path):path for population in populations.values() for path in population.values()}
  environment=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json")
  C.need(C.simple(C.identity(environment))==dict(bytes=1744,sha256="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0"),"exact actual fixed environment contract")
  extra_files={"fixed-environment-contract":environment,"complete-parent2806-HIA":PARENT}
  C.need(C.simple(C.identity(PARENT))==dict(bytes=9324076,sha256="5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e"),"whole exact2806 original parent")
  dependencies=json.loads(C.read(CANDIDATE/"source/build-dependencies.json"))
  C.need(len(dependencies["project_inputs"])==8,"all eight whole original build dependencies")
  for name,expected in dependencies["project_inputs"].items():
   path=PROJECT/name;C.need(C.simple(C.identity(path))==expected,"complete fixed build dependency")
   extra_files["build-project-file/"+name]=path
  for name,path in extra_files.items():paths[str(path)]=path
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
  manifest=dict(schema="heptatorch.halfclone2832-2833.complete-native108-pure-reference-cold-original-packet.v1",
      files_count=len(rows),logical_bytes=sum(x["bytes"] for x in rows),files=rows,archive=dict(name=archive.name,**C.simple(C.identity(archive))),
      original_roots={**{k:str(v) for k,v in ROOTS.items()},**{k:str(v) for k,v in extra_files.items()}},images=IMAGES,actual_outcomes=outcomes,
      native2833_108_passed=108,native2833_108_failed=0,native2832_108_failed=108,native2833_108_pure_passed=True,
      all_previous_unknown_and_actual_failures_preserved=True,fixed_prefix_contents_duplicated=False,
      complete_fixed_reference108_output_and_original11_source_included=True,
      external_dependency_note="This packet preserves every physical file under the ten explicit complete roots, the complete2806 parent HIA, all eight fixed build-project files and the exact environment contract. Both original2832/2833 cold sources and products, original2832 failed108, original2833 native108 and pure108, original2832 normal4 and pure4, complete fixed108 actual/pure output and fixed original11 source are included. The 1,143,467,578-byte installed Torch prefix and its official wheel archives remain the separately frozen reproducible environment dependency; they are not duplicated. Other historical2831 or earlier failures retain their separate immutable originals and are not claimed inside this explicit packet.")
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
  report.update(status="PASS_COMPLETE_HALFCLONE108_SUCCESS_FAILURE_REFERENCE_PURE_AND_TWO_IMAGES_ALL_ORIGINALS_ARCHIVED",
      complete_original_files=len(rows),complete_original_bytes=manifest["logical_bytes"],
      original_roots=manifest["original_roots"],archive=C.simple(C.identity(archive)),manifest=C.simple(mp),
      images=IMAGES,actual_outcomes=outcomes,native2833_cases=108,native2833_passed=108,native2832_failed=108,native2833_pure_passed=True,
      verify_receipt=receipt,verification_report=C.simple(C.identity(out/"whole-archive-verification.json")),
      original_source_inputs=inputs,whole_original_inputs_unchanged=True)
  C.save(out/"report.json",report)
  objects=out/"objects";objects.mkdir();prefix="reports/lowrank_half_clone108_complete_v1"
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
