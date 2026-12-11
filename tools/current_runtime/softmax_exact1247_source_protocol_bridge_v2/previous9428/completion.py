#!/usr/bin/env python3
"""Read only the original successful SOURCE9428, its entire logs and frozen outputs."""
import json,re,stat
from pathlib import Path
SCHEMA="heptatorch.exact1247.actual-source-completion.v1"
STAGES=(("local46-controls",1800),("all-physical-compiler-units",3600),("whole800-source-seal",5400))
def paths(p):
 out=p.SOURCE_OUT
 result={"controller":p.CONTROLLER,"terminal":out/"authoritative-terminal.json","output":out/"authoritative-output.json","report":out/"report.json","controls":out/"local-controls/report.json","compiler":out/"compiler-preflight/report.json","seal":out/"sealed/report.json","proof":out/"sealed/aggregate.source-proof.json","inputs":out/"sealed/source-input-manifest.json","aggregate":out/"sealed/aggregate.hepta","canonical":out/"sealed/canonical800.hepta"}
 for stage,_ in STAGES:
  for suffix in ("process.json","stdout","stderr"):result[stage+"/"+suffix]=out/"logs"/(stage+"."+suffix)
 return result
def unwrap(p,raw):
 value=json.loads(raw)
 if type(value) is dict and "content" in value:
  p.need(set(value)=={"content","structuredContent","isError"} and value["isError"] is False and value["structuredContent"] is None,"entire actual original H tool envelope")
  p.need(type(value["content"]) is list and len(value["content"])==1,"one complete original tool text")
  row=value["content"][0];p.need(set(row)=={"type","text"} and row["type"]=="text" and type(row["text"]) is str,"original tool JSON text");value=json.loads(row["text"])
 p.need(type(value) is dict and value["job_id"]==p.SOURCE_JOB,"exact original successful job identity");return value
def validate_report(p,report):
 p.need(type(report) is dict and report["status"]==p.SOURCE_STATUS,"actual complete SOURCE9428 result")
 p.need(report["source_sha256"]==p.SOURCE and report["project_sha256"]==p.PROJECT and report["source_contract_sha256"]==p.CONTRACT and type(report["functions"]) is int and report["functions"]==p.FUNCTIONS,"all actual producer identities and census")
 p.need(type(report["blocks"]) is int and report["blocks"]>0 and type(report["compiler_units"]) is int and report["compiler_units"]>0,"actual dynamically observed source and compiler denominators")
 p.need(report["whole_actual_to_original800_source_chain_verified"] is True and report["inherited984_controls_deferred_to_single_combined_cold"] is True,"source-only complete inverse with inherited controls accurately deferred")
 p.need(type(report["combined_cold_variants"]) is int and report["combined_cold_variants"]==1030 and type(report["combined_cold_refusals"]) is int and report["combined_cold_refusals"]==2060,"exact later cold denominators")
 p.need(type(report["original111_executions_in_this_source_stage"]) is int and report["original111_executions_in_this_source_stage"]==0 and type(report["original111_executions_in_combined_cold"]) is int and report["original111_executions_in_combined_cold"]==1,"no inherited control credit transferred from source stage")
 p.need(report["native_runtime_executed"] is False and report["numerical_qualification_transferred"] is False,"explicit no native execution or inherited numerical credit")
 p.need(type(report["processes"]) is list and len(report["processes"])==3,"all three original source-only stages")
 for row,(stage,budget) in zip(report["processes"],STAGES,strict=True):
  p.need(row["stage"]==stage and type(row["exit_code"]) is int and row["exit_code"]==0 and row["timeout_seconds"]==budget and row["timed_out"] is False and row["stdout_EOF"] is True and row["stderr_EOF"] is True and row["stderr_bytes"]==0,"actual successful bounded stage "+stage)
 return report
def verify_manifest(p,manifest,values,bind=None):
 p.need(type(manifest) is dict and set(manifest)=={"schema","source_job_id","source_sha256","project_sha256","source_contract_sha256","functions","documents","native_executed","numerical_qualification_transferred"},"complete explicit completion manifest")
 p.need(manifest["schema"]==SCHEMA and manifest["source_job_id"]==p.SOURCE_JOB and manifest["source_sha256"]==p.SOURCE and manifest["project_sha256"]==p.PROJECT and manifest["source_contract_sha256"]==p.CONTRACT and type(manifest["functions"]) is int and manifest["functions"]==p.FUNCTIONS,"one exact completed source identity")
 p.need(manifest["native_executed"] is False and manifest["numerical_qualification_transferred"] is False,"completion cannot grant numerical credit")
 expected=paths(p);rows=manifest["documents"];p.need(type(rows) is dict and set(rows)==set(expected),"all complete actual documents")
 raw={}
 for role,path in expected.items():
  item=rows[role];p.need(type(item) is dict and set(item)=={"path","bytes","sha256"} and item["path"]==str(path) and type(item["bytes"]) is int and item["bytes"]>=0 and type(item["sha256"]) is str and re.fullmatch("[0-9a-f]{64}",item["sha256"]) is not None,"exact complete original document locator")
  content=p.read(path,item["sha256"]);p.need(len(content)==item["bytes"],"entire original document length")
  p.need(path not in values or values[path]==content,"one complete document identity");values[path]=content;raw[role]=content
  if bind is not None:p.need(bind(path,item["sha256"])==content,"all completion inputs captured by original binder")
 p.need(p.sha(raw["controller"])==p.CONTROLLER_SHA,"whole original SOURCE controller")
 terminal=unwrap(p,raw["terminal"]);output=unwrap(p,raw["output"])
 p.need(terminal["automatic_retry"] is False,"original job had no implicit retry")
 stdout=p.parent().validate_terminal(terminal,output,p.SOURCE_JOB)
 report=validate_report(p,json.loads(raw["report"]))
 emissions=[]
 for line in stdout.splitlines():
  try:value=json.loads(line)
  except json.JSONDecodeError:continue
  if value==report:emissions.append(value)
 p.need(len(emissions)==1,"the same actual successful H process emitted the entire exact final report")
 for row,(stage,_) in zip(report["processes"],STAGES,strict=True):
  p.need(json.loads(raw[stage+"/process.json"])==row,"entire actual stage process receipt")
  for stream in ("stdout","stderr"):
   data=raw[stage+"/"+stream];p.need(len(data)==row[stream+"_bytes"] and p.sha(data)==row[stream+"_sha256"],"all actual stage log bytes and hashes")
 controls=json.loads(raw["controls"]);compiler=json.loads(raw["compiler"]);seal=json.loads(raw["seal"]);proof=json.loads(raw["proof"]);inputs=json.loads(raw["inputs"])
 p.need(p.sha(raw["controls"])==report["local_controls_sha256"] and p.sha(raw["compiler"])==report["compiler_report_sha256"] and p.sha(raw["seal"])==report["seal_report_sha256"] and p.sha(raw["proof"])==report["source_proof_sha256"] and p.sha(raw["inputs"])==report["source_input_manifest_sha256"],"all complete reports exactly bound by actual final report")
 p.need(controls["status"]=="PASS_LOCAL_COMPLETE_SOURCE_REFUSALS_ONLY" and controls["source_sha256"]==p.SOURCE and controls["functions"]==p.FUNCTIONS and controls["corrupted_candidates"]==46 and controls["production_refusals"]==92 and controls["actual_model_receipt_refusals"]==32 and controls["all_four_same_source_model_receipts_verified"] is True and controls["complete_source_inverse_positive"] is True and controls["original_parser_and_global_SSA_positive"] is True,"all original46/92 and32 source predicates")
 p.need(compiler["source_sha256"]==p.SOURCE and compiler["functions"]==p.FUNCTIONS and type(compiler["units"]) is int and compiler["units"]==report["compiler_units"]==len(compiler["processes"])==compiler["original_parser_partition_report"]["units"] and all(type(r["exit_code"]) is int and r["exit_code"]==0 and r["stderr_bytes"]==0 for r in compiler["processes"]),"all actual compiler units, without invented fixed unit count")
 p.need(seal["status"]=="PASS_COMPLETE_SOFTMAX_EXACT_F32_SOURCE_TO_ORIGINAL800_ONLY" and seal["source_sha256"]==p.SOURCE and seal["source_contract_sha256"]==p.CONTRACT and seal["project_sha256"]==p.PROJECT and seal["functions"]==p.FUNCTIONS and seal["canonical800_source_sha256"]==p.CANONICAL and seal["complete_proof_sha256"]==p.sha(raw["proof"]) and seal["source_input_manifest_sha256"]==p.sha(raw["inputs"]),"entire original source seal identity")
 p.need(seal["native_executed"] is False and seal["compiler_executed"] is False and seal["numerical_qualification_transferred"] is False,"original source sealer boundary")
 p.validate_original(proof)
 p.need(type(inputs) is dict and type(seal["source_input_files"]) is int and len(inputs)==seal["source_input_files"]==report["complete_source_files"],"exact actual complete source census")
 p.need(str(p.PARENT_SOURCE) in inputs and inputs[str(p.PARENT_SOURCE)]["sha256"]==p.PARENT_SOURCE_SHA,"original SOURCE9428 physical parent binding")
 p.need(p.sha(raw["aggregate"])==p.SOURCE and p.sha(raw["canonical"])==p.CANONICAL,"entire actual sealed source and canonical bytes")
 p.need(all(p.read(path)==content for path,content in values.items()),"all completion inputs unchanged")
 return dict(report=report,proof=proof,inputs=inputs)
def verify(p,values,bind=None):
 path=p.HERE/"source-completion.json";content=p.read(path)
 p.need(path in values and values[path]==content,"completion manifest is a fixed local contract input")
 return verify_manifest(p,json.loads(content),values,bind)
