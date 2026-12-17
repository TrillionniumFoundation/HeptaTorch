#!/usr/bin/env python3
"""Archive exact combined2806 original160 native/pure PASS and both54-unit cold builds. All older failures remain separate immutable originals."""
import argparse,base64,hashlib,importlib.util,inspect,json,lzma,os,stat,sys,tarfile,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471":raise ValueError("whole common")
spec=importlib.util.spec_from_file_location("retained48_complete_capture_common",HERE/"common.py")
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
NATIVE=Path("/data/heptatorch-native-combined2806-retained160-normal-v1")
PURE=Path("/data/heptatorch-native-combined2806-retained160-pure-v1")
CANDIDATE=Path("/data/heptatorch-native-combined2806-retained160-candidate-v1")
ROOTS={"exact-combined2806-complete-native160":NATIVE,"exact-combined2806-complete-pure160":PURE,
 "exact-combined2806-complete-source-and-both-cold-builds":CANDIDATE,
 "captured-tool-authority":HERE.parent/"authority"}
IMAGES={"combined2806":dict(
 source=dict(bytes=9324076,sha256="5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e"),
 native_sha256="94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac",
 native_report=dict(bytes=354890071,sha256="03caf9a3971744bde3478a68f516c8f0c9abd54ea806036ace5aa401036ee233"),
 pure_report=dict(bytes=4061759,sha256="ced31324815b52ad82df2404bc3153e96c2db96ea8686156cf6ccd25926a6f15"),
 paired_report=dict(bytes=81999,sha256="57e8cc1db36e105a04581ab289bf2d35ab10b19b2ecec2f3cfaa3f30ad7205d5"))}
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
  pins=IMAGES["combined2806"]
  nout=json.loads(C.read(NATIVE/"outcome.json",dict(bytes=26508,sha256="b655de5b543dfde3a9c2ccd1ef198961eebae03ee6b53d0ba5751f2f9ae8787c")))
  pout=json.loads(C.read(PURE/"outcome.json",dict(bytes=2085,sha256="8359f125f5a03b0bc859ee592608f5e0402f33b6d81dc93333cd1c6086804779")))
  C.need(nout["status"]=="PASS_NEW_COMBINED2806_COMPLETE_ORIGINAL160_NATIVE" and not nout["error"]
      and pout["status"]=="PASS_NEW_COMBINED2806_ORIGINAL160_NATIVE_AND_INDEPENDENT_PURE" and not pout["error"],"whole actual independent native/pure terminals")
  for outcome,root,label in ((nout,NATIVE,"native-process"),(pout,PURE,"pure-process")):
   receipt=json.loads(C.read(root/label/"runner.json"))
   C.need(receipt==outcome["receipt"] and C.complete_receipt(receipt,receipt["argv"]),"original9586 successful receipt")
   for stream in ("stdout","stderr"):
    C.need(C.simple(C.identity(root/label/("runner."+stream)))==dict(bytes=receipt[stream+"_bytes"],sha256=receipt[stream+"_sha256"]),"every complete actual supervisor stream")
   summary=outcome["summary"]
   C.need(summary["cases"]==160 and summary["frames"]==9568 and summary["owners"]==12912
       and summary["source"]==pins["source"]["sha256"] and summary["native"]==pins["native_sha256"],"same exact160 case and image scope")
  C.need(not pout["summary"]["children_started"] and not pout["summary"]["Torch_executed"]
      and pout["summary"]["complete_original_files"]==18058
      and pout["summary"]["complete_original_bytes"]==679312867
      and pout["summary"]["complete_logical_owner_bytes"]==9025797888,"whole pure original scope, no producer execution")
  native_path=NATIVE/"retainedview160-current2806-v1/native160-v1/report.json"
  pure_path=PURE/"pure160-v1/complete-readback.json"
  C.need(C.simple(C.identity(native_path))==pins["native_report"]
      and C.simple(C.identity(pure_path))==pins["pure_report"],"complete354890071-byte native report and complete pure report through EOF")
  paired_path=CANDIDATE/"paired/report.json"
  paired=json.loads(C.read(paired_path,pins["paired_report"]))
  C.need(paired["complete_products_identical"] and paired["complete_parent_inverse"] and paired["all_inputs_unchanged"]
      and paired["functions"]==2806 and paired["source"]==pins["source"]
      and paired["native_sha256"]==pins["native_sha256"],"complete same-image paired cold report")
  C.need(paired["paired_artifacts"]==169 and all(x["units"]==54 and len(x["artifacts"])==169 for x in paired["builds"].values()),"all54 units and169 complete products per cold")
  C.need(C.simple(C.identity(CANDIDATE/"paired/composed/aggregate.hepta"))==pins["source"]
      and C.identity(CANDIDATE/"paired/native-first/heptatorch")["sha256"]==pins["native_sha256"]
      and C.identity(CANDIDATE/"paired/native-second/heptatorch")["sha256"]==pins["native_sha256"],"complete exact source and both native images")
  outcomes=dict(native160=nout["summary"],pure160=pout["summary"],
      native_terminal=C.simple(C.identity(NATIVE/"outcome.json")),pure_terminal=C.simple(C.identity(PURE/"outcome.json")),
      complete_paired_report=pins["paired_report"],original2748_native112PASS48FAIL_preserved_in_separate_packet=True,
      original_fixed_reference160_preserved_in_separate_packet=True)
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
  manifest=dict(schema="heptatorch.exact-combined2806.original160-complete-native-pure-cold-original-packet.v1",
      files_count=len(rows),logical_bytes=sum(x["bytes"] for x in rows),files=rows,archive=dict(name=archive.name,**C.simple(C.identity(archive))),
      original_roots={k:str(v) for k,v in ROOTS.items()},images=IMAGES,actual_outcomes=outcomes,
      native160_passed=160,native160_failed=0,native160_pure_passed=True,
      all_previous_unknown_and_actual_failures_preserved=True,fixed_prefix_contents_duplicated=False,
      previous_fixed_reference160_archive_duplicated=False,
      external_dependency_note="Original fixedTorch160 complete17803 packet, original2293 basis and source packages remain separately frozen dependencies. This packet preserves every file under all three new exact combined2806 native160/pure160/cold roots and explicitly captured tool-authority root plus exact environment contract. It does not claim to contain the entire physical fixedTorch prefix or duplicate old112PASS/48FAIL originals.")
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
  report.update(status="PASS_COMPLETE_COMBINED2806_NATIVE160_PURE160_AND_PAIRED_COLD_ALL_ORIGINALS_ARCHIVED",
      complete_original_files=len(rows),complete_original_bytes=manifest["logical_bytes"],
      original_roots=manifest["original_roots"],archive=C.simple(C.identity(archive)),manifest=C.simple(mp),
      images=IMAGES,actual_outcomes=outcomes,native_cases=160,native_passed=160,native_failed=0,native_pure_passed=True,
      verify_receipt=receipt,verification_report=C.simple(C.identity(out/"whole-archive-verification.json")),
      original_source_inputs=inputs,whole_original_inputs_unchanged=True)
  C.save(out/"report.json",report)
  objects=out/"objects";objects.mkdir();prefix="reports/combined2806_retainedview160_complete_v1"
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
