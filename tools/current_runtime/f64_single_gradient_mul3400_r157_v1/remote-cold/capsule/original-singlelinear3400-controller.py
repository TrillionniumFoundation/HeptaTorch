#!/usr/bin/env python3
"""Independently rebuild exactly the admitted singlelinear3400 image on the remote host."""
import argparse,hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(p,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(raw)
 need(p.read_bytes()==raw,"whole create-only derived output");return pin(raw)
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--packet",type=Path,required=True);parser.add_argument("--packet-sha256",required=True);a=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked source and native build")
 raw=a.packet.read_bytes();need(pin(raw)["sha256"]==a.packet_sha256,"whole frozen remote packet");D=json.loads(raw);R=Path(D["root"])
 original=module(R/"cold/original-cold.py","singlelinear3400_original_file_reader");read=original.read
 inputs={str(a.packet):pin(raw)}
 for name,row in D["files"].items():
  p=R/name;need(pin(read(p))==row["pin"] and read(p)==row["text"].encode(),"whole immutable staged input "+name);inputs[str(p)]=row["pin"]
 P=module(R/"cold/process.py","singlelinear3400_original_process");phases={}
 result=dict(schema="heptatorch.f64-singlelinear3400.remote-paired-cold.r156.v1",status="FAIL_RETAINED",native_application_executed=False,Torch_executed=False,default_runtime_promoted=False,previous_numerical_qualification_transferred=False)
 try:
  for name,want in D["external_inputs"].items():need(pin(read(name))==want,"entire fixed external parent/tool");inputs[name]=want
  def phase(name,script,args,deadline):
   logs=R/"processes"/name;logs.mkdir(parents=True,exist_ok=False);argv=[sys.executable,"-I","-S","-B",str(script),*map(str,args)]
   save(logs/"request.json",dict(argv=argv,cwd=str(R),timeout_seconds=deadline));t=P.execute(argv,logs,deadline,cwd=R,mirror_stderr=True);save(logs/"receipt.json",t);phases[name]=t
   for channel in ("stdout","stderr"):need(pin(read(logs/("runner."+channel)))==dict(bytes=t[channel+"_bytes"],sha256=t[channel+"_sha256"]),"whole actual child stream")
   need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups","execution_error","resource_violation")),"all original exact-PID/EOF/cleanup predicates "+name)
  old=read(R/"source/original-local-config.json");cfg=old.decode();before=D["local_parent_path"];after=D["parent_path"]
  need(cfg.count(before)==1 and after not in cfg,"one exact source parent relocation");derived=cfg.replace(before,after,1).encode();need(derived.decode().replace(after,before,1).encode()==old,"whole original source-config inverse")
  source_cfg=R/"source/config.json"
  with source_cfg.open("xb") as f:f.write(derived)
  save(R/"source-config-inverse.json",dict(original=pin(old),effective=pin(derived),before=before,after=after,count=1,whole_original_inverse=True))
  phase("source",R/"source/compose.py",["--config",source_cfg,"--config-sha256",pin(derived)["sha256"],"--output",R/"source-out"],300)
  proof_raw=read(R/"source-out/source-admission.json");proof=json.loads(proof_raw)
  need(proof["source"]==D["expected_source"] and pin(read(R/"source-out/aggregate.hepta"))==D["expected_source"],"complete identical candidate source")
  for key,want in D["expected_source_artifacts"].items():need(proof[key]==want and pin(read(R/"source-out"/(key.replace("_","-")+".json")))==want,"complete identical function proof "+key)
  old_cold_raw=read(R/"cold/original-local-config.json");old_cold=json.loads(old_cold_raw);cold=json.loads(old_cold_raw)
  cold.update(output=str(R/"paired"),source=str(R/"source-out/aggregate.hepta"),source_report=str(R/"source-out/source-admission.json"),source_report_pin=pin(proof_raw),parent=D["parent_path"],source_producer=str(R/"source/compose.py"),builder=str(R/"cold/builder"),supervisor=str(R/"cold/process.py"),compiler=D["compiler"],linker=D["linker"])
  for name in cold["source_artifacts"]:cold["source_artifacts"][name]["path"]=str(R/"source-out"/(name.replace("_","-")+".json"))
  edits=[dict(key=k,before=old_cold[k],after=v) for k,v in cold.items() if old_cold[k]!=v]
  inverse=json.loads(json.dumps(cold))
  for row in edits:inverse[row["key"]]=row["before"]
  need((json.dumps(inverse,sort_keys=False,indent=2)+"\n").encode()==old_cold_raw,"whole original native configuration inverse")
  config=R/"cold/config.json";config_pin=save(config,cold)
  save(R/"cold-config-inverse.json",dict(original=pin(old_cold_raw),effective=config_pin,edits=edits,whole_original_inverse=True,all_original_frozen_files_and_tool_builder_pins_unchanged=True))
  phase("paired-cold",R/"cold/cold.py",["--config",config,"--config-sha256",config_pin["sha256"]],2400)
  paired_raw=read(R/"paired/report.json");paired=json.loads(paired_raw)
  need(paired["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and paired["source"]==D["expected_source"] and paired["native"]==D["expected_native"] and paired["partition_units"]==29 and paired["product_count"]==94,"same complete expected source and image")
  expected=json.loads(read(R/"expected-local-products.json"))
  need(len(expected)==94,"whole fixed local product population")
  for label in ("native-first","native-second"):
   actual=original.inventory(R/"paired"/label)
   need(actual==expected==json.loads(read(R/"paired"/(label+"-products.json"))),"all94 complete cross-host product bytes and modes "+label)
  need(all(pin(read(path))==want for path,want in inputs.items()),"all complete packet/parent/tool inputs reread")
  result.update(status="PASS_IDENTICAL_SINGLELINEAR3400_SOURCE_TWO_COLD_BUILDS_AND_ALL94_LOCAL_PRODUCTS",source=D["expected_source"],native=D["expected_native"],paired_report=pin(paired_raw),source_report=pin(proof_raw),functions=3400,units=29,products_per_build=94,whole_original_native_configuration_inverse=True,complete_products_and_modes_match_both_local_builds=True,all_inputs_unchanged=True)
 except BaseException:result["error"]=traceback.format_exc()
 result["processes"]=phases;result["inputs"]=inputs;save(R/"report.json",result);print(json.dumps({k:result.get(k) for k in ("status","source","native","functions","error")}),flush=True)
 return int(result["status"]!="PASS_IDENTICAL_SINGLELINEAR3400_SOURCE_TWO_COLD_BUILDS_AND_ALL94_LOCAL_PRODUCTS")
if __name__=="__main__":raise SystemExit(main())
