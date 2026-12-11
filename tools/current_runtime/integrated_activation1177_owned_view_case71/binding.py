#!/usr/bin/env python3
"""Exact source-only identity bridge and one original eight-case batch."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT=HERE.parent/"integrated_activation1052_mixed_ownership1173"
CROSS=HERE.parent/"integrated_activation1173_cross_ops_mixed_v2"
CANDIDATE=HERE.parent/"integrated_activation1177_owned_view"
COLD=ROOT.parent/"integrated-owned-view1177/cold-v1"
SOURCE="3d93d169de26d3727d8b6477ecb98c516437d0df5d2c59fa26d7f4f24f244861"
PROJECT="6c7bd9641810c2bc647323897928267073343c654f2fedc1b553297160d3022b"
CONTRACT="5608f4b4a4d3aab5bea28203759783910a09ea68abccc91128281c5a7753fd4a"
PARENT_CONTRACT="578f0a79d6a12ccfef1cc5993f3ed3a69a9482c0bacace3273680843cd07347f"
CROSS_CONTRACT="27b89a57034aa35201a06c09302513dd66885c975ebe5b21b52258d08caa8b9b"
CROSS_GATE="2966ab3346766e3dcb8ea01a5077c50532165e021c19fb8a7f96a612b521d49b"
CROSS_CASES="05f0f5d69f0421c9f46941e5e1a941fbac1f824f92982cefc821964826a667fa"
EXTRAS={"binding.py","run_case71.py","read_case71.py","source_controls.py","binding-derivation.json","reader-derivation.json",
        "target-contract.json","frozen-reference.jsonl","reference-origin.json","README.md"}
EDITS=[
 ('SOURCE = "ec7e4d09a7ad2a04e7615122721ef02bcafab1bb6b669d328aa6c00db3cc2a62"','SOURCE = "'+SOURCE+'"'),
 ('FUNCTIONS = 1173','FUNCTIONS = 1177'),
 ('CANDIDATE_PROJECT = "b7278936f2c75c05f90c5dc088ee97d0f11ff0b0ccab39ea1334b48ac1d92a28"','CANDIDATE_PROJECT = "'+PROJECT+'"'),
 ('CANDIDATE_CONTRACT = "ef7656f8918d81371122cd69b5679cc3067274aa0d655a9f8f02818b3abc802d"','CANDIDATE_CONTRACT = "'+CONTRACT+'"'),
 ('candidate_path = HERE.parent / "integrated_activation1173"','candidate_path = HERE.parent / "integrated_activation1177_owned_view"')]
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
READS={}
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"regular complete source")
 raw=path.read_bytes();z=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"unchanged full source bytes")
 record=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode));spelling=str(path.resolve())
 need(spelling not in READS or READS[spelling]==record,"one complete source identity during verification")
 READS[spelling]=record
 return raw
def load(path,name,pin):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def transformed(raw):
 s=raw.decode()
 for before,after in EDITS:
  need(s.count(before)==1,"one complete exact identity edit");s=s.replace(before,after)
 return s.encode()
def verify(expected_contract=None,overrides=None):
 overrides={} if overrides is None else overrides
 def current(name):return overrides[name] if name in overrides else read(HERE/name)
 raw=current("source-contract.json");need(expected_contract is None or sha(raw)==expected_contract,"entire external source contract")
 own=json.loads(raw);old_raw=read(PARENT/"source-contract.json",PARENT_CONTRACT);old=json.loads(old_raw)
 need(set(own)==set(old),"unchanged base contract field set")
 need(set(own["inputs"])==set(old["inputs"])|EXTRAS,"all original and explicitly added source roles")
 for name,pin in own["inputs"].items():need(sha(current(name))==pin,"complete source input "+name)
 expected=dict(old,candidate_source_sha256=SOURCE,candidate_functions=1177,
  candidate_project_sha256=PROJECT,candidate_contract_sha256=CONTRACT,inputs=own["inputs"])
 need(own==expected,"only exact declared candidate source identity fields change")
 proof=json.loads(current("binding-derivation.json"))
 need(proof["parent_contract_utf8"].encode()==old_raw and proof["parent_contract_sha256"]==PARENT_CONTRACT
  and proof["edits"]==[dict(before=a,after=b) for a,b in EDITS],"complete original declaration and edit table")
 for name,pin in old["inputs"].items():
  previous=read(PARENT/name,pin)
  if name=="qualify.py":
   need(previous==proof["parent_qualifier_utf8"].encode() and current(name)==transformed(previous),"entire original admission identity inverse")
  else:need(current(name)==previous,"all original fixture, gate, comparator and reader inputs unchanged")
 reader_proof=json.loads(current("reader-derivation.json"))
 old_reader=read(Path(reader_proof["original_path"]),"51c8cb275ada40dd2f6424b6af731f2ca3e04f09c484cdc4a8c98a177bc35258")
 reader=current("read_case71.py")
 need(old_reader==reader_proof["original_utf8"].encode() and sha(reader)==reader_proof["derived_sha256"],
  "complete original and target reader sources")
 restored=reader.decode()
 for edit in reversed(reader_proof["changes"]):
  at=edit["new_start"];need(restored[at:at+len(edit["after"])]==edit["after"],"reader exact inverse slice")
  restored=restored[:at]+edit["before"]+restored[at+len(edit["after"]):]
 need(restored.encode()==old_reader,"entire original reader restored")
 for block in reader_proof["unchanged_complete_blocks"]:
  text=block["utf8"]
  need(old_reader.decode().count(text)==reader.decode().count(text)==1 and sha(text.encode())==block["sha256"],
   "whole original helper and12567-member reference-reader blocks unchanged")
 cross=json.loads(read(CROSS/"source-contract.json",CROSS_CONTRACT))
 need(cross["inputs"]["gate.py"]==CROSS_GATE and cross["inputs"]["cases.py"]==CROSS_CASES,"exact original cross predicates")
 for name,pin in cross["inputs"].items():read(CROSS/name,pin)
 cases=load(CROSS/"cases.py","owned1177_source_only_original4014",CROSS_CASES)
 full=cases.cases();oracle=json.loads(read(CROSS/"oracle-contract.json",cross["inputs"]["oracle-contract.json"]))
 need(len(full)==4014 and sha(data(full))==cross["generated_cases_sha256"]==oracle["generated_cases_sha256"],"all4014 original ordered case bytes")
 need(oracle==cases.contract(),"entire original cross oracle contract")
 refs=[json.loads(line) for line in current("frozen-reference.jsonl").splitlines()]
 target=json.loads(current("target-contract.json"));origin=json.loads(current("reference-origin.json"))
 selected=full[64:72]
 need(target==dict(schema="heptatorch.owned1177.original-cross-batch71.v1",indices=list(range(64,72)),
  cases=8,primary_failure_index=71,native_processes=1,batch_first=64,
  backward_successes=sum(x["backward_rounds"] for x in selected),
  saved_version_refusals=sum(int(x.get("expected_backward_refusal",False)) for x in selected),
  original_generated_cases_sha256=cross["generated_cases_sha256"],selected_cases_sha256=sha(data(selected)),
  frozen_reference_sha256=sha(current("frozen-reference.jsonl")),cross_source_contract_sha256=CROSS_CONTRACT,
  entire_original_gate_sha256=CROSS_GATE,entire_original_cases_sha256=CROSS_CASES,
  main4014_qualification_claimed=False),"one exact original native008 batch, no denominator substitution")
 need(len(refs)==8 and [r["spec"] for r in refs]==selected and all(set(r)=={"spec","expected"} for r in refs)
  and all(r["expected"]["index"]==r["spec"]["index"] for r in refs),"all complete previous real-reference rows preserved")
 need(origin["original_failure_sha256"]=="150531df11c74d068063d4123aef2861d9b308a8bc0a70d27844adf28085c3f8"
  and origin["old_qualification_transferred"] is False and origin["indices"]==target["indices"],
  "old failed source observations are not qualification")
 original_reference=read(Path(origin["old_reference_path"]),origin["old_reference_sha256"])
 original_failure=json.loads(read(Path(origin["old_failure_path"]),origin["original_failure_sha256"]))
 need(len(original_reference)==origin["old_reference_bytes"]
  and original_failure["status"]=="FAIL" and original_failure["index"]==original_failure["completed_cases"]==71,
  "complete actual previous failed-run origin")
 lines=original_reference.splitlines(keepends=True)
 need(len(lines)==72 and b"".join(lines[64:72])==current("frozen-reference.jsonl"),"full exact original reference slice")
 need(read(CANDIDATE/"source-contract.json",CONTRACT) and read(CANDIDATE/"project.py",PROJECT),"fixed new candidate source")
 return dict(own=own,target=target,refs=refs,cases=selected,cross=cross,oracle=oracle)
def verify_cold_records(chain,terminal,pair,expected_native,pins,pair_sha):
 need(type(expected_native) is str and len(expected_native)==64 and set(expected_native)<=set("0123456789abcdef")
  and expected_native!="0"*64 and len(pins)==2 and all(type(p) is str and len(p)==64 for p in pins),
  "one complete native and exactly two complete receipt identities")
 need(chain["status"]=="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY"
  and chain["source_sha256"]==SOURCE and chain["project_sha256"]==PROJECT
  and chain["source_contract_sha256"]==CONTRACT and chain["functions"]==1177
  and chain["native_sha256"]==expected_native and chain["pair_report_sha256"]==pair_sha
  and chain["build_sha256"]==pins,"all exact owned1177 source and actual cold identities")
 need(terminal["job_id"]=="1a262bab16d-10ced-5f2e" and terminal["state"]=="succeeded" and terminal["exit_code"]==0
  and all(terminal[k] is True for k in ("output_complete","output_durable","terminal_publication_confirmed"))
  and terminal["timed_out"] is terminal["cancelled"] is terminal["automatic_retry"] is False
  and terminal["log_synced"]=={"stdout":True,"stderr":True}
  and terminal["log_truncated"]=={"stdout":False,"stderr":False}
  and terminal["log_errors"]=={"stdout":None,"stderr":None},"authoritative unique cold completed and durable")
 need(pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and pair["source_sha256"]==SOURCE
  and pair["functions"]==1177 and pair["native_sha256"]==expected_native and pair["build_sha256"]==pins,"both exact actual builds")
 need(chain["native_runtime_executed"] is chain["Torch_executed"] is chain["automatic_retry"]
  is chain["numerical_qualification_transferred"] is False and len(chain["processes"])==1,
  "cold source/build success is not numerical qualification")
 stage=chain["processes"][0]
 need(stage["name"]=="two-cold-build-pair" and stage["exit_code"]==0
  and stage["stdout_EOF"] is stage["stderr_EOF"] is True and stage["timed_out"] is False,
  "complete original actual build stage and EOF")
 return True
def cold(expected_native,bind=read):
 need(type(expected_native) is str and len(expected_native)==64 and set(expected_native)<=set("0123456789abcdef")
  and expected_native!="0"*64,"one exact actual new ELF required")
 need(not(COLD/"failure.json").exists(),"failed unique cold cannot admit native")
 chain=json.loads(bind(COLD/"chain.json"));terminal=json.loads(bind(COLD/"authoritative-terminal.json"))
 pair_raw=bind(COLD/"two-cold/report.json");pair=json.loads(pair_raw)
 builds=[COLD/"two-cold"/("native-%d"%i) for i in (1,2)]
 pins=[sha(bind(p/"build.json")) for p in builds]
 verify_cold_records(chain,terminal,pair,expected_native,pins,sha(pair_raw))
 for p in builds:bind(p/"heptatorch",expected_native)
 source=json.loads(bind(COLD/"source-readback.json",chain["source_readback_sha256"]))
 controls=json.loads(bind(COLD/"two-cold/source-controls.json",chain["source_controls_sha256"]))
 need(source["status"]=="PASS_FRESH_COMPLETE_SOURCE_READBACK_ONLY" and source["source_sha256"]==SOURCE
  and source["source_contract_sha256"]==CONTRACT and source["functions"]==1177
  and source["native_execution_performed"] is False,"entire source-only inverse admission")
 need(controls["status"]=="PASS_SOURCE_CONTROLS_ONLY" and controls["source_sha256"]==SOURCE
  and controls["functions"]==1177 and controls["corrupted_candidates"]==807
  and controls["production_refusals"]==1614 and controls["inherited111_executions"]==1
  and controls["all_inputs_unchanged"] is True,"all807 production source counterexamples preserved")
 for stage in chain["processes"]:
  for stream in ("stdout","stderr"):
   raw=bind(COLD/"coordinator-logs"/(stage["name"]+"."+stream),stage[stream+"_sha256"])
   need(len(raw)==stage[stream+"_bytes"],"complete actual cold stdout and stderr")
 return dict(builds=[str(p) for p in builds],build_sha256=pins,chain=chain,terminal=terminal,
             pair_report_sha256=sha(pair_raw),native_sha256=expected_native)
