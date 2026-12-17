#!/usr/bin/env python3
"""Archive every lowrankHalf/BF leaf2780 cold, normal16 and pure16 original, retaining all real failures and unknown authority."""
import argparse,base64,hashlib,importlib.util,inspect,json,lzma,os,stat,sys,tarfile,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471":raise ValueError("whole common")
spec=importlib.util.spec_from_file_location("retained48_complete_capture_common",HERE/"common.py")
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
NATIVE=Path("/data/heptatorch-native-lowrank-half-leaf2780-normal16-v3")
PURE=Path("/data/heptatorch-native-lowrank-half-leaf2780-pure16-v1")
CANDIDATE=Path("/data/heptatorch-native-lowrank-half-leaf2780-candidate-v3")
FAILED=Path("/data/heptatorch-native-lowrank-half-leaf2780-normal16-v1")
ROOTS={
 "normal16-final-native":NATIVE,"normal16-independent-pure":PURE,
 "leaf2780-final-source-and-both-cold-builds":CANDIDATE,
 "original101-probe16-FAIL":FAILED,
 "original-cold-v1-prechild-supervisor-pin-FAIL":Path("/data/heptatorch-native-lowrank-half-leaf2780-candidate-v1"),
 "original-cold-v2-partition-FAIL":Path("/data/heptatorch-native-lowrank-half-leaf2780-candidate-v2"),
 "captured-tool-authority":HERE.parent/"authority"}
IMAGES={"leaf2780":dict(
 source=dict(bytes=9222491,sha256="aa9ccc6eba4a1e558e872bd14c8dce1bd3bbc11a678a0d03ea4a096f23c8e915"),
 native_sha256="2f7abd91568b63e8407f2179e6603ea74ca22a89fa60215bf2d19b46fda416da",
 native_report=dict(bytes=8854103,sha256="cf9a4c0031ec8d95b8d1f7017ae9fec7a7d7a75cebfa7133ad6b13c908fe78be"),
 pure_report=dict(bytes=71317,sha256="f3b345151cade913b38fad877d014b17916ce12f94fe018dadd61d0babdcb583"),
 paired_report=dict(bytes=81976,sha256="694700cb9336c3acf63a50e672b2bb555e562f375bbccff7b4071fd0dbb419b3"))}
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
  pins=IMAGES["leaf2780"]
  nout=json.loads(C.read(NATIVE/"outcome.json",dict(bytes=1362,sha256="b930dc788cfcaea9f6541cb4cf23c105580e01d3808fda8d485c21d8c3accd64")))
  pout=json.loads(C.read(PURE/"outcome.json",dict(bytes=1360,sha256="f5d600aa8d38687fb2d5426cc146e309e22f5f3d8e07189df70b3aae3df8ad11")))
  C.need(nout["status"]==pout["status"]=="PASS" and not nout["error"] and not pout["error"],"whole actual independent16 native/pure terminals")
  for outcome,root,label in ((nout,NATIVE,"native-process"),(pout,PURE,"pure-process")):
   receipt=json.loads(C.read(root/label/"runner.json"))
   C.need(receipt==outcome["receipt"] and C.complete_receipt(receipt,receipt["argv"]),"original9586 successful receipt")
   for stream in ("stdout","stderr"):
    C.need(C.simple(C.identity(root/label/("runner."+stream)))==dict(bytes=receipt[stream+"_bytes"],sha256=receipt[stream+"_sha256"]),"every complete actual supervisor stream")
  native_path=NATIVE/"native16/report.json";pure_path=PURE/"pure16/report.json"
  native=json.loads(C.read(native_path,pins["native_report"]));pure=json.loads(C.read(pure_path,pins["pure_report"]))
  C.need(native["status"]=="PASS_ALL16_NORMAL_FACTORY_FLAGS_AND_RELEASE" and native["cases"]==16 and len(native["rows"])==16 and not native["failed"] and native["frames"]==336 and native["complete_owner_endpoints"]==672 and native["source"]["sha256"]==pins["source"]["sha256"] and native["native"]["sha256"]==pins["native_sha256"],"all sixteen actual factory/flag/release and exact image")
  C.need(all(r["status"]=="PASS_NORMAL_HALF_LEAF_FACTORY_FLAG_AND_RELEASE" for r in native["rows"]),"all original normal numerical/Owner/lifetime rows succeeded")
  C.need(pure["status"]=="PASS_ALL16_NORMAL_LEAF_COMPLETE_ZERO_CHILD_REPLAY" and pure["cases"]==16 and pure["frames"]==336 and pure["complete_owner_endpoints"]==672 and pure["complete_original_files"]==167 and pure["complete_original_bytes"]==36655587 and pure["every_original_normal_row_equal"] and not pure["children_started"] and not pure["Torch_executed"] and not pure["audit_violations"],"whole original16 replay and original census with zero producer execution")
  failed=json.loads(C.read(FAILED/"native16/report.json"))
  C.need(failed["status"]=="FAIL_NORMAL_LEAF16" and failed["cases"]==16 and failed["failed"]==list(range(16)) and failed["frames"]==96 and failed["complete_owner_endpoints"]==192,"entire original mistaken101 probe sixteen failures retained")
  for row in failed["rows"]:C.need(row["status"]=="FAIL" and "101,token,flag" in row["error"],"original unmodified actual wrong-opcode failure")
  paired_path=CANDIDATE/"paired/report.json";paired=json.loads(C.read(paired_path,pins["paired_report"]))
  C.need(paired["status"]=="PASS_LOWRANK_HALF_LEAF2780_PAIRED_COLD_BUILD_ONLY" and paired["complete_products_identical"] and paired["complete_parent_inverse"] and paired["all_inputs_unchanged"] and paired["functions"]==2780 and paired["source"]==pins["source"] and paired["native_sha256"]==pins["native_sha256"] and paired["paired_artifacts"]==166,"complete same-image paired cold report")
  for label in ("native-first","native-second"):
   result=paired["builds"][label]
   C.need(result["units"]==53 and len(result["artifacts"])==166,"all original cold products")
   for name,expected in result["artifacts"].items():C.need(C.simple(C.identity(Path(result["path"])/name))==expected,"every actual paired cold product byte")
  C.need(C.simple(C.identity(CANDIDATE/"paired/composed/aggregate.hepta"))==pins["source"],"entire exact HIA")
  failed_cold=json.loads(C.read(ROOTS["original-cold-v2-partition-FAIL"]/"outcome.json"))
  C.need(failed_cold["status"]=="FAIL_LOWRANK_HALF_LEAF2780_COLD" and failed_cold["receipt"]["exit_code"]==1,"original actual partition failure retained")
  # The original v1 supervisor pin failure occurred before creating outcome.json.
  C.need((ROOTS["original-cold-v1-prechild-supervisor-pin-FAIL"]/"request.json").is_file(),"complete original prechild source request retained")
  outcomes=dict(native16=dict(cases=16,frames=336,owners=672,report=pins["native_report"]),
   pure16=dict(cases=16,frames=336,owners=672,report=pins["pure_report"],children_started=0,Torch_executed=False),
   old101_probe=dict(cases=16,failed=16,frames=96,owners=192,report=C.simple(C.identity(FAILED/"native16/report.json"))),
   original90_v2_historical_unknown_future_fenced=True,old_cold_failures_preserved=True,
   complete_paired_report=pins["paired_report"])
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
  manifest=dict(schema="heptatorch.lowrank-half-leaf2780.complete-native16-pure16-cold-and-failures-original-packet.v1",
      files_count=len(rows),logical_bytes=sum(x["bytes"] for x in rows),files=rows,archive=dict(name=archive.name,**C.simple(C.identity(archive))),
      original_roots={k:str(v) for k,v in ROOTS.items()},images=IMAGES,actual_outcomes=outcomes,
      native16_passed=16,original_probe16_failed=16,native16_pure_passed=True,
      all_previous_unknown_and_actual_failures_preserved=True,fixed_prefix_contents_duplicated=False,
      previous_fixed_reference160_archive_duplicated=False,
      external_dependency_note="This packet preserves all physical files of both actual normal16 cohorts, the independent whole pure16, all three cold candidates including original prechild/partition failures, and complete captured small authority. The original90-v2 historical UNKNOWN remains UNKNOWN with its exact future fence and current observation; its absent output is not fabricated. No fixedTorch prefix, old160 reference or numerical qualification is duplicated or transferred.")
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
  report.update(status="PASS_COMPLETE_LEAF2780_NATIVE16_PURE16_BOTH_COLD_AND_OLD_FAILURES_ARCHIVED",
      complete_original_files=len(rows),complete_original_bytes=manifest["logical_bytes"],
      original_roots=manifest["original_roots"],archive=C.simple(C.identity(archive)),manifest=C.simple(mp),
      images=IMAGES,actual_outcomes=outcomes,native_cases=16,native_passed=16,original_probe_failed=16,native_pure_passed=True,
      verify_receipt=receipt,verification_report=C.simple(C.identity(out/"whole-archive-verification.json")),
      original_source_inputs=inputs,whole_original_inputs_unchanged=True)
  C.save(out/"report.json",report)
  objects=out/"objects";objects.mkdir();prefix="reports/lowrank_half_leaf2780_normal16_complete_v1"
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
