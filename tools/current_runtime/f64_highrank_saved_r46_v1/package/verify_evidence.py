#!/usr/bin/env python3
"""Verify the full frozen package and every archived byte; optionally extract evidence."""
import argparse,json,sys,tarfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from portable import WATCH,archive,encoded,need,pin,put,read,source_inputs,stable
p=argparse.ArgumentParser(allow_abbrev=False)
p.add_argument("--inputs-sha256",required=True)
p.add_argument("--output",type=Path,required=True)
p.add_argument("--extract",action="store_true")
a=p.parse_args();P=Path(__file__).resolve().parent;O=a.output.absolute()
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"run with -I -B -S and assertions")
need(not O.exists(),"fresh output");O.mkdir(parents=True)
I=json.loads(read(P/"INPUTS.json",a.inputs_sha256))
names={x.relative_to(P).as_posix()for x in P.rglob("*")if x.is_file()}
need(names==set(I["files"])|{"INPUTS.json"},"exact complete package membership")
for n,e in I["files"].items():
 q=Path(n);need(not q.is_absolute()and ".."not in q.parts,"relative package path");read(P/q,e)
source,C=source_inputs(P,I["source_inputs_sha256"])
source_members=archive(read(P/"source-base.tar.xz"),C["archive_members"])
control_members=archive(read(P/"original72-controls.tar.xz"),C["original72_controls"])
need(len(source_members)==90 and len(control_members)==99,"complete source/client/control packets")
del source_members,control_members
A=json.loads(read(P/"ARCHIVES.json"));counts={};total=0
for name,row in sorted(A["archives"].items()):
 M=json.loads(read(P/row["members"]["relative"],row["members"]))
 members=M["files"];seen=set();size=0;raw=read(P/row["archive"]["relative"],row["archive"]);del raw
 with tarfile.open(P/row["archive"]["relative"],mode="r:xz")as tar:
  for m in tar:
   q=Path(m.name);need(m.isfile()and not q.is_absolute()and ".."not in q.parts and m.name in members and m.name not in seen,"exact regular evidence member")
   expected=members[m.name];need(m.size==expected["bytes"],"bounded evidence member")
   stream=tar.extractfile(m);need(stream is not None,"member stream");b=stream.read(m.size+1)
   need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"complete evidence bytes: "+m.name)
   if a.extract:put(O/"extracted"/name/q,b)
   seen.add(m.name);size+=len(b)
 need(seen==set(members)and len(seen)==M["file_count"]==row["files"]and size==M["uncompressed_bytes"]==row["uncompressed_bytes"],"complete evidence inventory")
 counts[name]={"files":len(seen),"bytes":size};total+=size
authority=json.loads(read(P/"AUTHORITIES.json"))
for label,row in authority["jobs"].items():
 s=json.loads(read(P/row["authority"]["relative"],row["authority"]))
 need(s["job_id"]==row["job_id"]and s["exit_code"]==row["expected_exit_code"]and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["cancelled"]and not s["timed_out"],"captured terminal authority: "+label)
 for stream in("stdout","stderr"):
  b=read(P/row[stream]["relative"],row[stream]);need(s["log_bytes"][stream]["seen"]==s["log_bytes"][stream]["stored"]==len(b)and s["log_synced"][stream]and not s["log_truncated"][stream]and s["log_errors"][stream]is None,"complete captured stream: "+label+"/"+stream)
Q=json.loads(read(P/"QUALIFICATION.json"));need(Q["native"]==C["native"]and Q["public_native_equals_qualified_native"]and Q["functions"]==4148 and Q["units"]==44 and Q["external_calls"]==21193,"exact same-image scope")
need(Q["original338"]["total_original_cases"]==338 and Q["original72"]["passed"]==72 and Q["f32_original221_and_ordinary112"]["passed"]==333 and Q["saved204"]["passed"]==204 and Q["messages42"]["passed"]==42,"captured qualification scope")
stable()
report={"schema":"heptatorch.f64-highrank.portable-evidence.r46.v1","status":"PASS_COMPLETE_PACKAGE_AND_ALL_ARCHIVED_BYTES","package_files":len(names),"archives":counts,"archive_files":sum(x["files"]for x in counts.values()),"archive_uncompressed_bytes":total,"source_packet_members":90,"original72_control_members":99,"captured_terminal_jobs":len(authority["jobs"]),"all_package_bytes_and_nine_fields_unchanged":True,"exact_archive_membership_and_bytes":True,"evidence_extracted":a.extract,"numerical_cases_reexecuted":False,"full_pytorch_rewrite_complete":False}
rp=put(O/"REPORT.json",encoded(report));print(json.dumps({"status":report["status"],"report":rp,"files":len(names),"archives":counts,"jobs":len(authority["jobs"])}),flush=True)
