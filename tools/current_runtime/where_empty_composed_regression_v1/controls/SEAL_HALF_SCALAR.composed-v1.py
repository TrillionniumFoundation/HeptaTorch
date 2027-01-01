#!/usr/bin/env python3
"""Seal one complete completed model process and every original payload, without rerunning a model."""
import argparse,base64,gzip,hashlib,io,json,os,resource,signal,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 a=p.stat();b=p.read_bytes();z=p.stat()
 av=(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns);zv=(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns);assert av==zv and len(b)==a.st_size
 return b,dict(zip(("device","inode","bytes","mtime_ns","ctime_ns"),av))
p=argparse.ArgumentParser();a=p.parse_args()
started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(90);os.nice(19-os.nice(0))
case=ROOT/"actual/boundary-half-tensor-float-scalar-composed-v1";process=ROOT/"actual/process-composed-half-scalar"
report_raw,_=read(case/"REPORT.json");report=json.loads(report_raw)
assert report["inputs"]["new_runtime"]=={"bytes":15676925,"sha256":"7cd235d71e46c6745a6ed085716cd7dca081fc17fb0b2cb305f42b636af55cd3"}
assert report["inputs"]["complete_two_function_composition"]=={"bytes":38626,"sha256":"d254018f584841250077e2326ee6013ca199a580883c04dc83ec47882b0c8910"}
assert set(x.name for x in case.iterdir())==set(report["files"])|{"REPORT.json"} and all(x.is_file() and not x.is_symlink() for x in case.iterdir())
assert set(x.name for x in process.iterdir())=={"REQUEST.json","TERMINAL.json","stdout.original.log","stderr.original.log"}
bodies={};rows=[]
for role,directory in (("case",case),("process",process)):
 for file in sorted(directory.iterdir()):
  assert file.is_file() and not file.is_symlink()
  body,identity=read(file);name=role+"/"+file.name;row={"path":name,**pin(body),"input_identity":identity}
  if role=="case" and file.name in report["files"]:
   expected=report["files"][file.name];assert pin(body)==expected["stored"],name
   assert len(body)<=24*1024*1024
   decoded=gzip.decompress(body) if expected["compression"]=="gzip" else body
   assert len(decoded)<=64*1024*1024 and pin(decoded)==expected["decoded"],name
   row.update(decoded=pin(decoded),compression=expected["compression"],complete_original_payload_verified=True)
  bodies[name]=body;rows.append(row)
request=json.loads(bodies["process/REQUEST.json"]);terminal=json.loads(bodies["process/TERMINAL.json"]);stdout=json.loads(bodies["process/stdout.original.log"])
assert pin(bodies["process/stdout.original.log"])==terminal["stdout"] and pin(bodies["process/stderr.original.log"])==terminal["stderr"]
assert terminal["stderr"]["bytes"]==0 and terminal["returncode"]==0 and terminal["wait_returned"] is True and terminal["stdout_eof"] is True and terminal["stderr_eof"] is True and terminal["process_group_absent"] is True and terminal["timed_out"] is False
assert request["argv"]==terminal["argv"] and request["argv"][-1]==str(ROOT/"controls/CHECK_HALF_SCALAR_BOUNDARY.composed-v1.py") and request["argv"][1:4]==["-I","-S","-B"]
assert request["program"]==report["program"]==pin((ROOT/"controls/CHECK_HALF_SCALAR_BOUNDARY.composed-v1.py").read_bytes())
assert stdout["report"]==pin(report_raw) and stdout["status"]==report["status"]=="PASS_ORIGINAL_ROUND_F16_PUBLIC_HALF_SCALAR_BOUNDARY"
assert len(report["versions"])==2 and report["versions"][0]["frame"]["header"]==[200,2,0,0]
assert report["versions"][1]["frame"]["first_trap"]is None and report["versions"][1]["frame"]["header"][:2]==[200,0]
assert report["versions"][1]["round_f16_call_count"]==1 and report["versions"][1]["round_f16_returns"]==[{"function":"round_f16","result":[16640]}]
assert all(x["input_storage_descriptor_version_intervals_preserved"]is True for x in report["versions"])
assert report["primitive_name_in_old_definitions"]is True and report["primitive_name_in_candidate_definitions"]is True
assert report["original_call_free_provider"]["added_names"]==["round_f16"] and report["original_call_free_provider"]["source_profile_functions"]==4484
assert report["versions"][1]["derived_exact_binary16_values_and_geometry_equal"]is True and report["versions"][1]["output_drop_and_input_retention"]is True and report["actual_new_Torch_execution"]is False
assert report["cpu_seconds"]<=90 and report["wall_seconds"]<=120 and terminal["child_user_cpu_seconds"]+terminal["child_system_cpu_seconds"]<=90 and terminal["wall_seconds"]<=150
steps=[]
def walk(value):
 if isinstance(value,dict):
  if "end_steps"in value:steps.append(value["end_steps"])
  for child in value.values():walk(child)
 elif isinstance(value,list):
  for child in value:walk(child)
walk(report);assert steps and max(steps)<=20000000
buf=io.BytesIO()
with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name,body in sorted(bodies.items()):
  info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,body)
archive=buf.getvalue();assert len(archive)<=128*1024*1024
with zipfile.ZipFile(io.BytesIO(archive)) as z:
 assert z.namelist()==sorted(bodies) and len(z.namelist())==len(set(z.namelist()))
 for name,body in sorted(bodies.items()):assert z.read(name)==body
 assert z.testzip() is None
out=ROOT/"transport/half-scalar-original-provider-v3";out.mkdir(parents=True,exist_ok=False);parts=[]
for i,offset in enumerate(range(0,len(archive),196608)):
 part=archive[offset:offset+196608];data={"schema":"heptatorch.lossless-evidence-zip-part.v1","index":i,"offset":offset,"decoded":pin(part),"whole_archive":pin(archive),"data_base64":base64.b64encode(part).decode()}
 name="PART%03d.json"%i;raw=enc(data);(out/name).write_bytes(raw);parts.append({"file":name,**pin(raw),"decoded":pin(part),"offset":offset})
rebuilt=b"".join(base64.b64decode(json.loads((out/x["file"]).read_bytes())["data_base64"],validate=True) for x in parts);assert rebuilt==archive
index={"schema":"heptatorch.complete-original-positive-boundary-transport.v1","status":"PASS_COMPLETE_CASE_AND_PROCESS_BODY_CUSTODY","kind":"half-scalar-original-provider","archive":pin(archive),"parts":parts,"files":rows,"files_count":len(rows),"original_report":pin(report_raw),"original_terminal":pin(bodies["process/TERMINAL.json"]),"decoded_member_bytes":sum(x["bytes"] for x in rows),"all_original_files_and_inner_gzip_bodies_verified":True,"all_zip_members_crc_and_exact_body_verified":True,"all_part_json_base64_whole_reassembly_equal":True,"whole_report_request_stdout_terminal_role_binding":True,"actual_original_case_status":report["status"],"actual_original_case_CPU_seconds":report["cpu_seconds"],"actual_original_case_wall_seconds":report["wall_seconds"],"actual_terminal_child_CPU_seconds":terminal["child_user_cpu_seconds"]+terminal["child_system_cpu_seconds"],"actual_terminal_wall_seconds":terminal["wall_seconds"],"model_executed_by_this_sealer":False,"cgroup_or_hard_resource_qualification":False,"native_or_full_SOURCE_qualification":False,"sealer_program":pin(Path(__file__).read_bytes()),"sealer_wall_seconds":time.monotonic()-started,"sealer_CPU_seconds":time.process_time()-cpu}
raw=enc(index);(out/"INDEX.json").write_bytes(raw);signal.alarm(0);print(json.dumps({"status":index["status"],"kind":"half-scalar-original-provider","index":pin(raw),"parts":parts,"archive":pin(archive),"files_count":len(rows),"report":pin(report_raw)}),flush=True)
