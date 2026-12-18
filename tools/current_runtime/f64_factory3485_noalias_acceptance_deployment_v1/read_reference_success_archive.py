#!/usr/bin/env python3
"""Validate the complete fixed reference-installation evidence archive using only bytes."""
import argparse, gzip, hashlib, io, json, lzma, stat, sys, tarfile
from pathlib import Path, PurePosixPath
PINS = {
 "complete-selected-evidence.tar.xz": (7120164,"166f50c57e917525371feac86ca46efbf34bb28af36ef2cfc7cf0358b59f4f27","64a6b65ea76a45f985347d5244791eff2bb6d0f1"),
 "index.json": (147985,"729d023d57dcb18f6a9b1ab1fdd1fefb950420b889b471a961f821c16b6be0dd","538be5bd267c37abe484b70d008353ec7cfd91eb"),
 "executed.py": (6298,"421c48e531a850eb0c9eafc4b1283f3bd9d2da30a58ad63f09410dc496fe154b","7d1e1c8feacd0fa500283754db8101c0ba43e342")
}
FIELDS = {"st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"}
def need(ok, message):
 if not ok: raise ValueError("fixed reference evidence archive: "+message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def git(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def parse(raw):
 def pairs(items):
  d={}
  for key,value in items:
   need(key not in d,"unique JSON key");d[key]=value
  return d
 def constant(v): raise ValueError("non-finite JSON constant "+v)
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def physical(value, size):
 need(type(value) is dict and set(value)==FIELDS and all(type(n) is int and n>=0 for n in value.values()),"all seven physical integers")
 need(value["st_nlink"]==1 and value["st_ino"]>0 and value["st_size"]==size and stat.S_ISREG(value["st_mode"]),"ordinary singly-linked file")
 return value["st_dev"],value["st_ino"]
def run(args):
 need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"active isolated assertions")
 archive=args.archive.absolute();output=args.output.absolute()
 need(not output.exists() and output.parent.is_dir(),"fresh independent archive-read output")
 raws={name:(archive/name).read_bytes() for name in PINS}
 for name,raw in raws.items():
  need((len(raw),sha(raw),git(raw))==PINS[name],"whole fixed original "+name)
 index=parse(raws["index.json"])
 need(index["schema"]=="heptatorch.reference31216.complete-selected-success-evidence-archive.v1" and
      index["status"]=="PASS_COMPLETE_SELECTED_REFERENCE_SUCCESS_EVIDENCE_ARCHIVE_ONLY","actual fixed original archive index")
 need(index["complete_selected_files"]==245 and index["complete_selected_bytes"]==64363617 and
      index["archive_bytes"]==len(raws["complete-selected-evidence.tar.xz"]) and
      index["archive_sha256"]==sha(raws["complete-selected-evidence.tar.xz"]),"complete original archive population")
 decoder=lzma.LZMADecompressor()
 tarraw=decoder.decompress(raws["complete-selected-evidence.tar.xz"])
 need(decoder.eof and not decoder.unused_data and len(tarraw)==index["tar_bytes"]==64563200,"full XZ CRC EOF and tar size")
 declared={}
 for row in index["files"]:
  name=row["archive_path"];p=PurePosixPath(name)
  need(type(name) is str and p.as_posix()==name and not p.is_absolute() and ".." not in p.parts and name not in declared,"unique complete regular archive path")
  need(row["source"].startswith("/tmp/heptatorch-reference31216-desktop-c10d-v2/"),"original installation evidence path")
  physical(row["physical"],row["bytes"]);declared[name]=row
 need(len(declared)==245 and sum(r["bytes"] for r in declared.values())==64363617,"all complete selected members")
 bodies={};members=[]
 with tarfile.open(fileobj=io.BytesIO(tarraw),mode="r:") as packed:
  items=packed.getmembers()
  need(len(items)==245 and {m.name for m in items}==set(declared),"exact full tar member set")
  for m in items:
   need(m.isfile() and m.name not in bodies,"one ordinary full tar member")
   pin=declared[m.name];raw=packed.extractfile(m).read()
   need(len(raw)==m.size==pin["bytes"] and sha(raw)==pin["sha256"] and
        m.mode==stat.S_IMODE(pin["physical"]["st_mode"]),"entire member byte digest and original mode")
   bodies[m.name]=raw
   members.append(dict(path=m.name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=m.mode))
 report_raw=bodies["reference-success/report.json"]
 need(len(report_raw)==208433 and sha(report_raw)=="ab60220f165b0e58edeb174b3659124972a5efb2148e0a072d3f8b6e37306304" and
      gzip.decompress(bodies["reference-success/report.json.gz"])==report_raw,"whole fixed original installation result and gzip")
 report=parse(report_raw)
 need(report["status"]=="PASS_TWO_COMPLETE_INDEPENDENT_REFERENCE31216_INSTALLATIONS_AND_ORIGINAL_SNAPSHOTS_ONLY" and
      report["exact_python_version"]==[3,12,16] and report["original_installation_processes"]==14 and
      report["original_private_preparation_processes"]==2 and report["original_final_private_import_processes"]==2 and
      report["original_snapshot_preparation_processes"]==2,"original entire installation stages")
 need(report["source_only"] is False and report["Torch_installation_acceptance_executed"] is True and
      report["reference_installation_executed"] is True and report["frozen_runtime_unchanged"] is True and
      report["all_fixed_sources_unchanged"] is True,"retain actual original installation acceptance scope")
 need(all(report[k] is False for k in ("native_HIA_executed","original35_executed","full_pytorch_rewrite_complete","numerical_qualification_transferred")),"no original candidate numerical qualification")
 original_children=[];environments={}
 labels=("01-venv","02-wheel","03-resolution","04-lock","05-install","06-pip-check","07-actual-import")
 for role in ("a","b"):
  prefix="reference-success/environment-"+role
  environment=parse(bodies[prefix+"/report.json"])
  need(environment["status"]=="PASS_FRESH_FIXED_REFERENCE_ENVIRONMENT_AND_ACTUAL_IMPORT" and len(environment["processes"])==7,"complete original seven-process reference environment")
  need(environment["actual_Torch_import_executed"] is True and environment["fixed_three_loaded_reference_gate_not_yet_run"] is True and
       environment["complete_fixed_private17467_environment_verified"] is False,"preserve original unrun gate distinction")
  imported=environment["actual_import"]
  need(imported["status"]=="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT" and imported["python_version"]==[3,12,16] and
       imported["torch_version"]=="2.15.0+cpu" and imported["wheels"]==11 and len(imported["installed"])==11 and
       imported["reference_import_executed"] is True and imported["torch_numpy_interoperability"] is True and
       imported["native_hia_executed"] is False,"original actual dependency and tensor.numpy acceptance")
  for expected,label in zip(environment["processes"],labels,strict=True):
   base=prefix+"/processes/"+label
   request=parse(bodies[base+"/request.json"]);terminal=parse(bodies[base+"/terminal.json"])
   need(terminal==expected and request["argv"]==terminal["argv"] and terminal["exit_code"]==0 and terminal["timed_out"] is False and
        terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True,"whole original process request and terminal "+base)
   need(type(request["timeout_seconds"]) is int and request["timeout_seconds"]>0,"preserved original process time limit")
   for stream in ("stdout","stderr"):
    raw=bodies[base+"/"+stream]
    need(terminal[stream]==dict(bytes=len(raw),sha256=sha(raw)),"complete original process stream "+base+"/"+stream)
   original_children.append(dict(role=role,name=label,timeout_seconds=request["timeout_seconds"],exit_code=terminal["exit_code"],
                                request_sha256=sha(bodies[base+"/request.json"]),terminal_sha256=sha(bodies[base+"/terminal.json"])))
  environments[role]=dict(whole_report_sha256=sha(bodies[prefix+"/report.json"]),actual_import=imported,
                         fixed_three_loaded_reference_gate_not_yet_run=True,complete_fixed_private17467_environment_verified=False)
 pair=parse(bodies["reference-success/complete-private-pair.json"])
 need(pair["all_file_inodes_disjoint"] is True and pair["role_files"]=={"a":17643,"b":17643},"complete actual private reference population")
 entities=set()
 for role in ("a","b"):
  files=pair["files"][role]
  need(len(files)==17643 and sum(row["bytes"] for row in files.values())==pair["role_bytes"][role],"all whole private file records")
  for name,row in files.items():
   path=PurePosixPath(name);need(not path.is_absolute() and ".." not in path.parts,"ordinary private relative path")
   entity=physical(row["physical"],row["bytes"]);need(entity not in entities,"all actual private reference inodes disjoint");entities.add(entity)
  copied=parse(bodies["reference-success/private-copy-"+role+"/copied-manifest.json"])
  need(len(copied)==17642 and set(copied)<set(files) and set(files)-set(copied)=={"strict-oracle.lock"},"complete copied private files and separately created lock")
  for name,row in copied.items():
   actual=files[name]
   need(actual["bytes"]==row["bytes"] and actual["sha256"]==row["sha256"] and
        stat.S_IMODE(actual["physical"]["st_mode"])==row["mode"],"every original copied private byte and mode")
 snapshot=parse(bodies["reference-success/independent-original-snapshots/snapshot-independence.json"])
 need(snapshot["installed_members"]==12567 and snapshot["bytes_per_copy"]==751277549 and
      snapshot["every_link_count_one"] is True and snapshot["every_source_candidate_inode_distinct"] is True and len(snapshot["files"])==12567,
      "complete two original immutable wheel snapshots")
 snapshot_entities=set();totals={"source":0,"candidate":0}
 for name,roles in snapshot["files"].items():
  need(set(roles)=={"source","candidate"},"two whole original snapshot roles")
  left,right=roles["source"],roles["candidate"]
  need(all(left[k]==right[k] for k in ("bytes","sha256","mode")),"whole source and candidate snapshot bytes and modes")
  for role,row in roles.items():
   entity=physical(row["physical"],row["bytes"]);need(entity not in snapshot_entities,"all original snapshot inode identities disjoint")
   snapshot_entities.add(entity);totals[role]+=row["bytes"]
 need(totals=={"source":751277549,"candidate":751277549},"entire original snapshot byte populations")
 original_preparation=parse(bodies["reference-success/independent-original-snapshots/original-preparation.json"])
 need(original_preparation["status"]=="PREPARED_ALL_FIXED_REFERENCE_INPUTS_ONLY" and
      original_preparation["candidate"]=="/tmp/heptatorch-reference31216-desktop-c10d-v2/prepared-v1/repository-b" and
      original_preparation["source_repository"]=="/tmp/heptatorch-reference31216-desktop-c10d-v2/prepared-v1/repository-a" and
      all(original_preparation[k] is False for k in ("Torch_executed","native_executed","numerical_qualification_transferred")),
      "original snapshot rehearsal stays separate from future candidate custody")
 terminal=parse((archive/"installation-terminal.json").read_bytes())
 need(terminal["job_id"]=="1a289e885e6-774e-5cca" and terminal["state"]=="succeeded" and terminal["exit_code"]==0 and
      terminal["output_complete"] is True and terminal["output_durable"] is True and terminal["timed_out"] is False and
      terminal["cancelled"] is False,"authoritative original installation terminal")
 for stream,size in (("stdout",8203),("stderr",0)):
  raw=(archive/("installation-"+stream)).read_bytes()
  need(len(raw)==size and terminal["log_bytes"][stream]=={"seen":size,"stored":size} and terminal["log_synced"][stream] is True and
       terminal["log_truncated"][stream] is False and terminal["log_errors"][stream] is None,"full original installation output")
 for name,raw in raws.items():need((archive/name).read_bytes()==raw,"all complete fixed archive inputs unchanged")
 result=dict(schema="heptatorch.reference31216.complete-selected-evidence-read.v1",
  status="PASS_COMPLETE_FIXED_REFERENCE_EVIDENCE_READ_ONLY",selected_members=245,selected_bytes=64363617,tar_bytes=len(tarraw),
  original_installation_job="1a289e885e6-774e-5cca",original_installation_status=report["status"],
  original_seven_process_children=original_children,original_reference_environments=environments,
  complete_private_role_files=pair["role_files"],complete_private_role_bytes=pair["role_bytes"],
  complete_private_copied_member_count=17642,complete_original_snapshot_files=12567,complete_original_snapshot_bytes_per_copy=751277549,
  original_snapshot_preparation=original_preparation,not_included=index["not_included"],members=members,
  whole_archive_crc_eof_and_all_members_verified=True,all_original_fourteen_process_streams_verified=True,
  all_private_and_snapshot_physical_integers_preserved=True,archive_read_is_live_installation_recheck=False,
  reference_installation_rerun=False,Torch_executed_here=False,native_HIA_executed=False,
  original35_executed=False,F64_executed=False,candidate_reference_custody_prepared_here=False,numerical_qualification_transferred=False)
 output.mkdir();raw=(json.dumps(result,indent=2,sort_keys=True)+"\n").encode();(output/"report.json").write_bytes(raw)
 print(json.dumps(dict(status=result["status"],members=245,bytes=64363617,original_processes=14,report_bytes=len(raw),report_sha256=sha(raw)),sort_keys=True))
 return 0
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 p.add_argument("--archive",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 return run(p.parse_args())
if __name__=="__main__":raise SystemExit(main())
