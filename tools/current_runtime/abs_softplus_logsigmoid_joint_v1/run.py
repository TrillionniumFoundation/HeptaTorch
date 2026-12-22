"""Restore Joint3892 and recheck its frozen observations and complete native products."""
import argparse,hashlib,json,os,signal,stat,subprocess,sys,time
from pathlib import Path,PurePosixPath
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
HANDOFF_PIN={"bytes":10656,"sha256":"1f1a17dec1edc89043ff336b0b03a5b2d361208d4d5291bd65f9021d04b347ad"}
QUALIFICATION_PIN={"bytes":28849,"sha256":"d781c5d72dcd396f39145dd372ad89b5e40aa880ad9bdf9cdfbeb4a879b9815a"}
READER_PIN={"bytes":40017,"sha256":"d55557374a2050007e55901309ccc8d0bbe51c4e01e33ee625fc81cf72c0e058"}
IMAGE_PIN={"bytes":14442496,"sha256":"aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f"}
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(name):
 p=PurePosixPath(name)
 assert name and str(p)==name and not p.is_absolute() and "\\" not in name
 assert all(part not in (".","..") for part in p.parts)
 return name
def physical(path):
 s=path.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink()
 return {key:str(getattr(s,key)) for key in FIELDS}
def read(path,expected=None):
 before=physical(path);raw=path.read_bytes();assert physical(path)==before and len(raw)==int(before["st_size"])
 if expected is not None:assert pin(raw)=={key:expected[key] for key in ("bytes","sha256")},str(path)
 return raw,before
def save(path,value):
 raw=value if isinstance(value,bytes) else encoded(value);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as stream:assert stream.write(raw)==len(raw);stream.flush();os.fsync(stream.fileno())
 assert path.read_bytes()==raw
 return pin(raw)
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 packet=Path(__file__).resolve().parent;output=args.output.absolute();output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 iraw,iphysical=read(packet/"EXECUTION_INPUTS.json");index=json.loads(iraw)
 assert index["schema"]=="heptatorch.abs-softplus-logsigmoid-joint.public-execution-inputs.v1"
 paths=set();before={}
 for row in index["files"]:
  relative=safe(row["path"]);assert relative not in paths;paths.add(relative)
  path=packet/relative;assert path.resolve(strict=True)==path;raw,current=read(path,row)
  assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_oid"]
  before[relative]={**pin(raw),"physical":current}
 observed=set()
 for path in packet.rglob("*"):
  assert not path.is_symlink()
  if path.is_file():observed.add(path.relative_to(packet).as_posix())
 assert observed==paths|{"EXECUTION_INPUTS.json"}
 assert {"run.py","restore.py","transport.json","replay/replay_joint_saved_v1.py","replay/offline.py","replay/history-plan.json","replay/public-source-pins.json","evidence/scientific-handoff.json","evidence/qualification-summary.json"}.issubset(paths)
 source_pins=json.loads(read(packet/"replay/public-source-pins.json",{"bytes":2957,"sha256":"32360ba2ee74d80f179919edf17892c3cc7db6f3676691c8e9642668825f6187"})[0]);assert len(source_pins)==20
 for relative,want in source_pins.items():read(packet/"replay"/safe(relative),want)
 handoff=json.loads(read(packet/"evidence/scientific-handoff.json",HANDOFF_PIN)[0])
 qualification=json.loads(read(packet/"evidence/qualification-summary.json",QUALIFICATION_PIN)[0])
 assert handoff["status"]=="READY_LIMITED_JOINT_NATIVE_QUALIFICATION"
 assert handoff["private_sdk_included"] is False and handoff["full_PyTorch_rewrite_complete"] is False and handoff["source33_or_original35_or_default_promoted"] is False
 assert qualification["status"]=="PASS_ALL_DECLARED_FIXED_POPULATIONS"
 assert (qualification["numeric_cases"],qualification["numeric_passed"],qualification["numeric_sessions"],qualification["numeric_frames"])==(3892,3892,3893,437266)
 assert qualification["policies_per_population_preserved"] and qualification["new_Torch_capture_for_regressions"] is False
 assert len(qualification["rows"])==14 and all(row["passed"]==row["cases"] for row in qualification["rows"])
 assert tuple(sum(row[k] for row in qualification["rows"]) for k in ("cases","sessions","frames"))==(3892,3893,437266)
 assert sum(row["cases"] for row in qualification["rows"] if row["actual_current12"])==3729
 assert sum(row["cases"] for row in qualification["rows"] if not row["actual_current12"])==163
 assert qualification["mode_protocol_controls"]["counted_as_numerical_cases"] is False
 assert {k:qualification["mode_protocol_controls"][k] for k in ("checks","sessions","frames")}=={"checks":11,"sessions":3,"frames":122}
 restored=output/"restore/restored"
 def original(path):
  assert Path(path).is_absolute()
  return restored/"originals"/path.lstrip("/")
 portable=handoff["portable"]["joint"];checker=portable["reader"];assert {key:checker[key] for key in ("bytes","sha256")}==READER_PIN
 commands=[
  ("restore",[packet/"restore.py","--packet",packet,"--output",output/"restore"],1200),
  ("saved-records",[packet/"replay/replay_joint_saved_v1.py","--restored",restored,"--manifest",output/"restore/manifest.json","--output",output/"saved-records"],1200),
  ("products",[packet/"replay/offline.py","--sha256",checker["sha256"],original(checker["path"]),"--output",output/"products","--image-sha256",IMAGE_PIN["sha256"],"--identity-manifest",output/"restore/product-identity-manifest.json","--historical-inputs",original(portable["historical_inputs"]["path"])],300)]
 terminals=[]
 for name,arguments,timeout in commands:
  control=output/"controls"/name;control.mkdir(parents=True,exist_ok=False);argv=[sys.executable,"-I","-S","-B",*map(str,arguments)]
  save(control/"request.json",{"argv":argv,"cwd":str(output),"stdin_bytes":0,"timeout_seconds":timeout,"new_native_Torch_compiler_allowed":False})
  stamp=time.monotonic();proc=subprocess.Popen(argv,cwd=output,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  save(control/"started.json",{"pid":proc.pid,"started_ns":time.time_ns()});timed_out=False
  try:stdout,stderr=proc.communicate(timeout=timeout)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(proc.pid,signal.SIGTERM)
   try:stdout,stderr=proc.communicate(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);stdout,stderr=proc.communicate()
  save(control/"stdout.bin",stdout);save(control/"stderr.bin",stderr)
  terminal={"name":name,"exit_code":proc.returncode,"timed_out":timed_out,"stdout":pin(stdout),"stderr":pin(stderr),"stdout_EOF":True,"stderr_EOF":True,"process_stopped":True,"seconds":time.monotonic()-stamp}
  save(control/"terminal.json",terminal);terminals.append(terminal);print(json.dumps(terminal,sort_keys=True),flush=True)
  assert proc.returncode==0 and not timed_out and not stderr,(name,terminal)
 def report(name):return json.loads((output/name/"report.json").read_bytes())
 restore=report("restore");replay=report("saved-records");products=report("products")
 assert restore["status"]=="PASS_SELF_CONTAINED_COMPLETE_SCIENTIFIC_RESTORE" and (restore["files"],restore["bytes"])==(96765,2237663503)
 assert restore["all_file_bytes_and_modes_verified"] and restore["all_current_nine_physical_fields_unchanged"] and restore["ancestor_archives_required"] is False
 assert replay["status"]=="PASS_FINAL3892_PARENT_HISTORIES10_AND_MODE_CONTROLS11"
 assert replay["final_numerical"]=={"cases":3892,"sessions":3893,"frames":437266} and replay["mode_controls"]=={"checks":11,"sessions":3,"frames":122}
 assert replay["total_sessions_including_controls"]==3896 and replay["total_frames_including_controls"]==437388
 assert replay["final_modern12_cases"]==3729 and replay["frozen11_cases"]==163
 assert replay["historical_instances_not_added_to_final_coverage"]==4114 and len(replay["parent_history_runs"])==10
 assert replay["complete_saved_wire_replayed"] and replay["all_original_numeric_policies_observers_references_and_comparers_unchanged"]
 assert replay["historical_failure_differences_preserved"] and replay["new_native_Torch_compiler_execution"] is False
 assert products["status"]=="PASS_PORTABLE_INDEPENDENT_ABS_SOFTPLUS_JOINT_SOURCE_AND_66_COLD_PRODUCTS"
 assert (products["input_count"],products["cold_inputs"],products["cold_processes"],products["complete_products"])==(266,37,32,66)
 assert len(products["limits"])==14 and products["functions"]==3847
 assert products["image"]==IMAGE_PIN and products["external_calls"]==32707 and products["headroom"]==61
 proof=products["common_basis_proof"];assert (proof["changed_existing"],proof["added"],proof["unchanged_existing"])==(17,1,3829) and len(proof["whole_moves"])==5
 assert products["complete_runtime_manifest_31_unit_inverse"] and products["original_input_closure_complete"]
 assert products["historical_identity_separate_from_current"] and products["all_inputs_nine_physical_fields_unchanged"]
 assert products["compiler_native_Torch_executed"] is False and products["portable_reader"]==READER_PIN
 for name,want in qualification["products"].items():read(original(want["path"]),want)
 profile=json.loads(read(original(handoff["final_profile"]["path"]),handoff["final_profile"])[0])
 assert profile["modules"]==qualification["modules"] and len(profile["modules"])==12
 for name,want in profile["modules"].items():read(original(profile["bindings"]+"/"+name),want)
 for row in qualification["rows"]:
  if "profile" in row:
   row_profile=json.loads(read(original(row["profile"]["path"]),row["profile"])[0]);assert row_profile["modules"]==qualification["modules"]
   for name,want in row_profile["modules"].items():read(original(row_profile["bindings"]+"/"+name),want)
 handoff_keys=("frontend_composition","independent_three_way_review","source_gate","source_request","source_materializer","cold_report","independent_products","independent_reader","parent_histories","rejected_preparation")
 manifest_sources={row["source"] for row in json.loads(read(output/"restore/manifest.json",restore["manifest"])[0])["files"]}
 auxiliary=json.loads(read(packet/"evidence/handoff-auxiliary-index.json")[0])
 assert auxiliary["schema"]=="heptatorch.abs-softplus-logsigmoid-joint.handoff-auxiliary-inputs.v1"
 auxiliary_rows={row["key"]:row for row in auxiliary["files"]}
 assert len(auxiliary_rows)==len(auxiliary["files"])
 assert set(auxiliary_rows)=={key for key in handoff_keys if handoff[key]["path"] not in manifest_sources}
 for key in handoff_keys:
  want=handoff[key]
  if key in auxiliary_rows:
   row=auxiliary_rows[key]
   assert row["source"]==want["path"] and {k:row[k]for k in("bytes","sha256")}=={k:want[k]for k in("bytes","sha256")}
   read(packet/safe(row["path"]),want)
  else:
   read(original(want["path"]),want)
 source_gate=json.loads(read(original(handoff["source_gate"]["path"]),handoff["source_gate"])[0]);assert source_gate["limits"]==products["limits"]
 identity_rows=json.loads(read(output/"restore/restoration-current-identities.json",restore["current_identities"])[0])["files"];assert len(identity_rows)==96765
 for row in identity_rows:
  _,current=read(restored/safe(row["path"]),row);assert current==row["physical"]
 for relative,row in before.items():
  _,current=read(packet/relative,row);assert current==row["physical"]
 assert read(packet/"EXECUTION_INPUTS.json")==(iraw,iphysical)
 save(output/"packet-inputs-before-after.json",{"files":before,"all_current_bytes_and_nine_physical_fields_unchanged":True})
 result={
  "schema":"heptatorch.abs-softplus-logsigmoid-joint.complete-public-entry.v1","status":"PASS_COMPLETE_SAVED_JOINT3892_RECORDS_AND_66_PRODUCTS",
  "scientific_files":96765,"scientific_bytes":2237663503,"self_contained_scientific_restore":True,
  "final_numeric_cases":3892,"final_numeric_sessions":3893,"final_numeric_frames":437266,"final_modern12_cases":3729,"frozen11_cases":163,
  "separate_mode_controls":{"checks":11,"sessions":3,"frames":122},"total_sessions_including_controls":3896,"total_frames_including_controls":437388,
  "parent_history_runs":10,"historical_instances_not_added_to_final_coverage":4114,
  "all_original_numeric_policies_observers_references_and_comparers_unchanged":True,"historical_failures_and_original_differences_preserved":True,
  "product_input_closure":266,"complete_products":66,"units":31,"cold_processes":32,"cold_inputs":37,"limits_unchanged":14,
  "functions":3847,"changed_existing_functions":17,"added_functions":1,"unchanged_existing_functions":3829,"whole_function_moves":5,
  "external_calls":32707,"external_call_headroom":61,"complete_runtime_manifest_31_unit_inverses":True,"final_current12_modules_bound":True,
  "final_native_image":IMAGE_PIN,"all_current_bytes_and_nine_physical_fields_unchanged":True,"historical_physical_identities_separate_from_current":True,
  "new_native_execution":False,"new_Torch_execution":False,"new_compiler_linker_execution":False,"saved_record_recheck_is_not_new_native_capture":True,
  "full_PyTorch_rewrite_complete":False,"all17_full_contract_gates_remain_open":True,"source33_original35_default_promoted":False,
  "private_operator_SDK_excluded":True,"packet_files_verified":len(before)+1,
  "restore_report":pin((output/"restore/report.json").read_bytes()),"saved_records_report":pin((output/"saved-records/report.json").read_bytes()),
  "product_report":pin((output/"products/report.json").read_bytes()),"terminals":terminals,"seconds":time.monotonic()-started}
 save(output/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
