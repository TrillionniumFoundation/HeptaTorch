#!/usr/bin/env python3
"""Check the complete final capsule, execute the unchanged source-only preview checker, and read original metadata only."""
import argparse,ast,hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
BOUND={}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,want=None):
 path=Path(path);before=path.lstat()
 need(path.resolve()==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary whole declared input")
 raw=path.read_bytes();after=path.lstat()
 need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")),"stable complete declared input")
 actual=pin(raw);need(want is None or want==actual,"whole exact declared input")
 need(str(path) not in BOUND or BOUND[str(path)]==actual,"whole input unchanged");BOUND[str(path)]=actual;return raw
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated pure source/config checker")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);a=p.parse_args()
 cfg=json.loads(read(a.config.absolute()));out=Path(cfg["output"]);out.mkdir(exist_ok=False);start=time.monotonic()
 report=dict(schema="heptatorch.broadcast168.complete97-final-source-config-check.r158.v1",status="FAIL",native_executed=False,Torch_executed=False,observer_executed=False,current_private_installation_scanned=False)
 try:
  data={name:read(Path(row["path"]),row["pin"]) for name,row in cfg["inputs"].items()}
  packet=json.loads(data["final"]);preview=json.loads(data["preview"]);parent=json.loads(data["parent"])
  cold_packet=json.loads(data["cold_packet"]);cold_meta=json.loads(data["cold_metadata"]);cold_report=json.loads(data["cold_metadata_report"])
  reference=json.loads(data["reference_small"]);reference_packet=json.loads(data["reference_source"])
  need(packet["root"]=="/data/heptatorch-ng6-broadcast168-native-r158-v1","exact separate native namespace")
  files={name:row["text"].encode() for name,row in packet["files"].items()}
  need(len(files)==97 and len(preview["files"])==88,"complete final and preview populations")
  asts={}
  for name,raw in files.items():
   path=Path(name);row=packet["files"][name]
   need(not path.is_absolute() and ".." not in path.parts and pin(raw)==dict(bytes=row["bytes"],sha256=row["sha256"]),"whole final file")
   if name.endswith(".py"):asts[name]=len(list(ast.walk(ast.parse(raw,filename=name))))
  for name,row in preview["files"].items():need(files[name]==row["text"].encode(),"all88 preview bytes unchanged")
  source_index=json.loads(files["probe/source-index.json"]);C=json.loads(files["probe/runtime-config.json"])
  need(pin(files["probe/source-index.json"])==packet["source_manifest"] and source_index["schema"]=="heptatorch.f64-broadcast168.native-source.r158.v1","complete source manifest")
  actual_probe={name[6:]:pin(raw) for name,raw in files.items() if name.startswith("probe/") and name!="probe/source-index.json"}
  need(source_index["files"]==actual_probe,"complete indexed probe/config census")
  need(source_index["original_engine_byte_identical"] is False and source_index["original_model_byte_identical"] is True and source_index["complete_original_engine_inverse"] is True,"accurate observer metadata")
  need(cold_meta["root"]==C["cold_root"]==cold_packet["root"] and pin(data["cold_metadata"])==cold_report["payload"],"whole actual cold metadata identity")
  need(len(cold_meta["files"])==37 and set(cold_meta["files"])==set(C["cold_files"]),"complete37 original metadata roles")
  for name,row in cold_meta["files"].items():
   need(pin(row["text"].encode())==row["pin"]==C["cold_files"][name]==cold_report["files"][name]["pin"] and row["mode"]==cold_report["files"][name]["mode"],"whole actual original metadata "+name)
  source_names=set(cold_packet["files"])|{"source/config.json","cold/config.json","source-config-inverse.json","cold-config-inverse.json"}
  need(len(source_names)==116 and set(C["cold_source_files"])==set(C["cold_source_pins"])==source_names,"entire116 cold source census")
  for name in source_names:
   row=cold_packet["files"].get(name,cold_meta["files"].get(name))
   need(pin(row["text"].encode())==row["pin"]==C["cold_source_pins"][name],"all complete actual cold source bindings "+name)
  need(C["source"]==cold_packet["expected_source"]==cold_report["source"] and C["native"]==cold_packet["expected_native"]==cold_report["native"],"whole image/source identities")
  need(C["parent"]==cold_packet["external_inputs"][C["arguments"]["parent_source"]],"complete parent source pin")
  need(C["arguments"]["binary"]==C["cold_root"]+"/paired/native-first/heptatorch" and C["arguments"]["build_report"]==C["cold_root"]+"/paired/native-first/build.json","exact physical new native paths")
  need(reference["root"]==reference_packet["root"]==C["reference_root"] and len(reference["files"])==8 and len(C["reference_files"])==11,"entire reference binding census")
  for name,row in reference["files"].items():need(pin(row["text"].encode())==row["pin"]==C["reference_files"][name],"whole existing reference small file "+name)
  outer=json.loads(reference["files"]["actual/report.json"]["text"])
  need(outer["status"]=="PASS_COMPLETE_FIXED_TORCH168_F64_BROADCAST_AND_FULL_CUSTODY" and outer["cases"]==168 and outer["all_inputs_unchanged"],"complete existing reference result")
  need(json.loads(reference["files"]["actual/process/runner.json"]["text"])==outer["process"] and json.loads(reference["files"]["actual/process/request-intent.json"]["text"])==outer["request_intent"],"whole actual reference process/intent")
  need(C["reference_files"]["actual/actual-provenance/native-reference.json"]==outer["actual_native_reference"],"complete large normalized result commitment")
  for label in ("before","after"):need(C["reference_files"]["actual/complete-private-"+label+".json"]=={k:outer[label][k] for k in ("bytes","sha256")}==C["custody"],"full original custody commitment")
  ref_sources={n:row["pin"] for n,row in reference_packet["files"].items() if n!="source-index.json"}
  need(len(ref_sources)==47 and ref_sources==C["reference_source_files"] and C["reference_source_manifest"]==reference_packet["source_manifest"],"all47 reference sources plus exact full index")
  for name,row in reference_packet["files"].items():need(pin(row["text"].encode())==row["pin"],"full original reference source bytes")
  old_config=parent["files"]["probe/runtime-config.json"]["text"].encode();proof=json.loads(files["probe/runtime-config-parent-inverse.json"])
  need(pin(old_config)==proof["original"] and pin(files["probe/runtime-config.json"])==proof["effective"],"whole config inverse endpoints")
  restored=json.loads(files["probe/runtime-config.json"])
  for change in proof["changes"]:
   need(restored[change["key"]]==change["effective"],"entire replacement config field");restored[change["key"]]=change["original"]
  need((json.dumps(restored,indent=2,allow_nan=False)+"\n").encode()==old_config==files["probe/basis-singlemul-runtime-config.json"],"entire original runtime configuration recovered")
  old_checker_path=Path(cfg["inputs"]["original_preview_checker"]["path"])
  spec=importlib.util.spec_from_file_location("whole_original_broadcast_preview_checker",old_checker_path);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
  need(read(old_checker_path)==data["original_preview_checker"],"unchanged whole original checker")
  old.main()
  previous_path=old.ROOT/"preview-source-actual-v1/report.json";previous=json.loads(read(previous_path))
  need(previous["status"]=="PASS_COMPLETE88_PREVIEW_SOURCES_AND_ALL18_WHOLE_OBSERVER_CHAINS" and previous["all_inputs_unchanged"] and previous["files"]==88,"whole original preview source gate actually executed")
  controller_proof=json.loads(files["controller-inverse.json"])
  controller_result=old.roundtrip(files["original-singlemul80-controller.py"],files["controller.py"],controller_proof,"whole final native controller")
  need(files["original-singlemul80-controller.py"]==parent["files"]["controller.py"]["text"].encode(),"complete parent native controller")
  parent_proof=json.loads(files["basis-singlemul80-controller-inverse.json"])
  old.roundtrip(files["original-singlediv80-controller.py"],files["original-singlemul80-controller.py"],parent_proof,"whole original controller ancestor")
  for name in ("model.py","model-derivation.json","derive.py","original277-source-pins.json"):need(files["probe/"+name]==parent["files"]["probe/"+name]["text"].encode(),"whole original observer "+name)
  need("torch" not in sys.modules and not any(name in sys.modules for name in ("binding","engine","model","reader")),"no candidate runtime observer import")
  for path,want in list(BOUND.items()):need(pin(read(Path(path)))==want,"whole final input reread")
  report.update(status="PASS_COMPLETE97_FINAL_SOURCES_CONFIG_AND_UNCHANGED_ORIGINAL_PREVIEW_GATE",files=97,probe_index_files=len(actual_probe),python_ASTs=asts,cold_source_files=116,cold_metadata_files=37,reference_source_files=47,reference_metadata_files=11,small_reference_files_fully_reread=8,large_reference_and_custody_commitments_only_here=True,complete_previous_source_report=pin(read(previous_path)),controller_inverse=controller_result,source_manifest=packet["source_manifest"],source=C["source"],native=C["native"],all88_preview_sources_byte_identical=True,all_inputs_unchanged=True,inputs=BOUND,physical_original277_reread_here=False)
 except BaseException:report["error"]=traceback.format_exc();raise
 finally:
  report["elapsed_seconds"]=time.monotonic()-start
  with (out/"report.json").open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:report[k] for k in ("status","files","probe_index_files","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()
