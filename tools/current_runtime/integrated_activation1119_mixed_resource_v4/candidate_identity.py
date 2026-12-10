#!/usr/bin/env python3
"""Bind an explicit source-only candidate to the one authoritative final1119 cold pair."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
COLD=ROOT.parent/"integrated-activation1119/cold-v1"
SOURCE="a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17"
PROJECT="133597d8e6b774081b44d72bc9b7631991539a7c833ec7d4c8b78e40bca97bf0"
CONTRACT="027193c3e00baaf07470d8e9b0ec78eb7d1fa103940d2c84c5c1e12686be839a"
JOB="1a260f365c8-10ced-507f"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(p.is_file() and not p.is_symlink() and a.st_nlink==1,"regular single-link complete cold evidence")
 raw=p.read_bytes();b=p.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"entire stable cold evidence bytes")
 return raw
def verify_records(chain,terminal,pair,expected_native,build_shas,pair_sha):
 need(type(expected_native) is str and re.fullmatch("[0-9a-f]{64}",expected_native) is not None
  and expected_native!="0"*64,"one explicit independently supplied actual native digest")
 need(chain["status"]=="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY"
  and chain["source_sha256"]==SOURCE and chain["project_sha256"]==PROJECT
  and chain["source_contract_sha256"]==CONTRACT and chain["functions"]==1119
  and chain["native_sha256"]==expected_native and chain["pair_report_sha256"]==pair_sha
  and chain["build_sha256"]==build_shas and len(build_shas)==2,"entire formal candidate and actual pair identities")
 need(terminal["job_id"]==JOB and terminal["state"]=="succeeded" and terminal["exit_code"]==0
  and terminal["output_complete"] is True and terminal["output_durable"] is True
  and terminal["terminal_publication_confirmed"] is True and terminal["timed_out"] is False
  and terminal["cancelled"] is False and terminal["automatic_retry"] is False
  and terminal["log_synced"]=={"stdout":True,"stderr":True}
  and terminal["log_truncated"]=={"stdout":False,"stderr":False}
  and terminal["log_errors"]=={"stdout":None,"stderr":None},"authoritative complete unique cold process terminal")
 need(pair["status"]=="PASS_TWO_COLD_BUILDS_ONLY" and pair["source_sha256"]==SOURCE
  and pair["functions"]==1119 and pair["native_sha256"]==expected_native
  and pair["build_sha256"]==build_shas,"both actual cold receipt and image identities")
 need(chain["native_runtime_executed"] is False and chain["Torch_executed"] is False
  and chain["automatic_retry"] is False and chain["numerical_qualification_transferred"] is False
  and len(chain["processes"])==1,"cold success has no native qualification or automatic retry")
 p=chain["processes"][0]
 need(p["name"]=="two-cold-build-pair" and p["exit_code"]==0 and p["stdout_EOF"] is True
  and p["stderr_EOF"] is True and p["timed_out"] is False,"actual complete independent cold stage")
 return True
def verify_seal(path):
 current=read(Path(path));proof=json.loads(read(HERE/"candidate-seal-derivation.json"))
 need(proof["schema"]=="heptatorch.final1119.cold-identity-seal-derivation.v1"
  and proof["derived_sha256"]==sha(current),"whole final candidate sealer identity")
 restored=current.decode()
 for e in reversed(proof["changes"]):
  i=e["offset"];need(restored[i:i+len(e["after"])]==e["after"],"complete candidate sealer inverse slice")
  restored=restored[:i]+e["before"]+restored[i+len(e["after"]):]
 need(restored.encode()==read(HERE/"seal.py",proof["original_sha256"])==proof["original_utf8"].encode(),
  "entire original source sealer recovered")
 return True
def bind_candidate(identity,expected_native):
 need(not (COLD/"failure.json").exists(),"failed unique cold chain cannot admit any native gate")
 chain_raw=read(COLD/"chain.json");terminal_raw=read(COLD/"authoritative-terminal.json")
 chain=json.loads(chain_raw);terminal=json.loads(terminal_raw)
 pair_raw=read(COLD/"two-cold/report.json");pair=json.loads(pair_raw)
 builds=[COLD/"two-cold"/("native-%d"%i) for i in (1,2)]
 receipts=[read(p/"build.json") for p in builds];pins=[sha(b) for b in receipts]
 verify_records(chain,terminal,pair,expected_native,pins,sha(pair_raw))
 files={}
 for p in builds:
  image=read(p/"heptatorch",expected_native);files[str(p/"heptatorch")]=dict(bytes=len(image),sha256=sha(image))
  b=read(p/"build.json");files[str(p/"build.json")]=dict(bytes=len(b),sha256=sha(b))
 source=json.loads(read(COLD/"source-readback.json",chain["source_readback_sha256"]))
 controls=json.loads(read(COLD/"two-cold/source-controls.json",chain["source_controls_sha256"]))
 need(source["status"]=="PASS_FRESH_COMPLETE_SOURCE_READBACK_ONLY" and source["source_sha256"]==SOURCE
  and source["source_contract_sha256"]==CONTRACT and source["functions"]==1119
  and source["native_execution_performed"] is False,"complete fresh whole800 source readback")
 need(controls["status"]=="PASS_SOURCE_CONTROLS_ONLY" and controls["corrupted_candidates"]==396
  and controls["production_refusals"]==792 and controls["inherited111_executions"]==1,"complete native source rejection controls")
 for p in chain["processes"]:
  for stream in ("stdout","stderr"):
   path=COLD/"coordinator-logs"/(p["name"]+"."+stream);b=read(path,p[stream+"_sha256"])
   need(len(b)==p[stream+"_bytes"],"full actual stage log length")
   files[str(path)]=dict(bytes=len(b),sha256=sha(b))
 need(identity["candidate_directory"]==str(HERE.parent/"integrated_activation1119")
  and identity["source_sha256"]==SOURCE and identity["project_sha256"]==PROJECT
  and identity["contract_sha256"]==CONTRACT and identity["functions"]==1119,
  "exact earlier source-only candidate declaration")
 need(identity["native_sha256"] is None or identity["native_sha256"]==expected_native,
  "earlier source declaration is explicitly unbound or the exact actual image")
 bound=dict(identity,native_sha256=expected_native)
 receipt=dict(schema="heptatorch.final1119.authoritative-actual-cold-identity-binding.v1",
  status="PASS_COMPLETE_ACTUAL_COLD_IDENTITY_BINDING_ONLY",source_sha256=SOURCE,native_sha256=expected_native,
  functions=1119,source_only_declared_native_sha256=identity["native_sha256"],
  source_only_unknown_native_is_not_qualification=True,build_directories=[str(p) for p in builds],build_sha256=pins,
  chain_sha256=sha(chain_raw),terminal_sha256=sha(terminal_raw),pair_report_sha256=sha(pair_raw),
  exact_chain=chain,exact_authoritative_terminal=terminal,actual_files=files,
  native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 return bound,receipt
