#!/usr/bin/env python3
"""Prepare independent guard-observer v2; retain all228 failed predecessor sources and all213 ancestors; execute no Tensor."""
from pathlib import Path
import ast,base64,hashlib,importlib.util,itertools,json,math,os,stat,sys,types,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
P=T/"tensor_where_fixed48_qualification_v1";PRIOR=T/"tensor_where_promotion_fixed48_qualification_v1";Q=T/"tensor_where_promotion_fixed48_qualification_v2"
REF=B/"where162-fixed48-reference-v1"
O=B/"where1487-fixed48-qualification-preparation-v2"
PAYLOAD=C/"scope-where1487-fixed48-qualification-inputs-zlib-v2.json"
PREPARATION_BOUND=True
PAYLOAD_SHA='2ea2138e2e6b1289ef3621dfbf7f8c340cbace1fd05eabccfba86b42991b1816'
PARENT="7693e9a53f04467731cec550c6f42eb75d55749a72107935287fbd92510379cc"
CONTRACT='f1ff22fb3465c235850cea3758d7d42695f0b4a72e461768ca5de0e213a1c76a'
DECODED_BYTES=1568165
DECODED_SHA='c755a6bc2c47b9a82805dc8406671995c4333794a2d4eb75ea561a82b17ef89e'
COMPRESSED_BYTES=291383
COMPRESSED_SHA='36e8a14e26af9743d1076478c7815d7b215de08cba00b18ae59fe35b1b36f849'
BUILD_INPUT_COUNT=34
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file "+str(p))
 raw=p.read_bytes();b=p.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode,x.st_nlink)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(h is None or sha(raw)==h),"whole stable pinned input "+str(p))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==row,"one immutable input");WATCH[str(p)]=row
 return raw
def write(p,raw,mode=0o644):
 p.parent.mkdir(exist_ok=True,parents=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(mode);need(p.read_bytes()==raw,"entire source write")
def module(p,name,pin=None):
 raw=read(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 need(PREPARATION_BOUND is True,"inactive own1487 cold/contract bindings are not frozen")
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated unoptimized observer")
 need(not Q.exists()and not O.exists(),"create-only independent finite where preparation")
 packed=json.loads(read(PAYLOAD,PAYLOAD_SHA))
 need(set(packed)=={"schema","codec","bytes","sha256","compressed_bytes","compressed_sha256","data_base64"}
      and packed["schema"]=="heptatorch.where1487.complete-source-preparation-transport.v1"
      and packed["codec"]=="zlib-base64"and packed["bytes"]==DECODED_BYTES
      and packed["sha256"]==DECODED_SHA,"entire fixed decoded preparation input identity")
 compressed=base64.b64decode(packed["data_base64"],validate=True)
 need(len(compressed)==packed["compressed_bytes"]==COMPRESSED_BYTES
      and sha(compressed)==packed["compressed_sha256"]==COMPRESSED_SHA,"whole compressed input")
 decoder=zlib.decompressobj();data_raw=decoder.decompress(compressed,DECODED_BYTES+1)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
      and len(data_raw)==packed["bytes"]and sha(data_raw)==packed["sha256"],
      "one complete bounded zlib stream, exact decoded bytes and full SHA")
 data=json.loads(data_raw);oldraw=read(P/"source-contract.json",PARENT);old=json.loads(oldraw)
 need(data["schema"]=="heptatorch.where1487.complete213-source-preparation-input.v1"
      and data["parent_root"]==str(P)and data["root"]==str(Q)and data["output"]==str(O)
      and data["parent_contract_sha256"]==PARENT and data["previous_complete_files"]==213,
      "exact entire213-source predecessor and independent finite where output")
 need({p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==set(old["local_inputs"])|{"source-contract.json"},
      "complete preceding source census without extra or omitted source")
 originals={};modes={}
 for name,row in old["local_inputs"].items():
  raw=read(P/name,row["sha256"]);mode=stat.S_IMODE((P/name).stat().st_mode)
  need(len(raw)==row["bytes"]and mode==row["mode"],"whole original source size and physical mode")
  originals[name]=raw;modes[name]=mode
 need(len(originals)+1==213 and stat.S_IMODE((P/"source-contract.json").stat().st_mode)==420,
      "complete preceding213 files and exact contract mode")
 immediate=data["immediate_previous"]
 need(immediate==dict(root=str(PRIOR),contract_sha256="696523846d1d69a22d84b8fc429c80b95bb336925df2bf47cfc11b37dfbf529e",
      complete_files=228,contract_bytes=43680,contract_mode=420,
      revision_file="protocol-guard-successor-derivation.json"),"entire failed228 immediate predecessor identity")
 prior_raw=read(PRIOR/"source-contract.json",immediate["contract_sha256"]);prior=json.loads(prior_raw)
 need(len(prior_raw)==immediate["contract_bytes"]
      and stat.S_IMODE((PRIOR/"source-contract.json").stat().st_mode)==420
      and len(prior["local_inputs"])==227,"exact prior228 contract bytes/mode/census")
 need({p.relative_to(PRIOR).as_posix()for p in PRIOR.rglob("*")if p.is_file()}==set(prior["local_inputs"])|{"source-contract.json"},
      "complete original failed228 source directory without extra or omitted files")
 prior_files={};prior_modes={}
 for name,row in prior["local_inputs"].items():
  raw=read(PRIOR/name,row["sha256"]);mode=stat.S_IMODE((PRIOR/name).stat().st_mode)
  need(len(raw)==row["bytes"]and mode==row["mode"],"whole prior228 bytes and mode: "+name)
  prior_files[name]=raw;prior_modes[name]=mode
 prior_files["source-contract.json"]=prior_raw;prior_modes["source-contract.json"]=420
 files=dict(originals);changes=data["changes"]
 need(set(changes)==set(data["replacements"])=={"admit.py","gate.py","qualify.py","build_binding.py",
      "cases.py","source_controls.py","README.md","record-schema.md",
      "fixed48-scope-plan.json","fixed48-descriptor-request-plan.json"}
      and set(changes)<=set(originals),"only ten declared whole-file changes")
 for name,row in changes.items():
  source=data["replacements"][name];after=source["text"].encode();before=originals[name]
  need(len(after)==source["bytes"]==row["derived_bytes"]
       and sha(after)==source["sha256"]==row["derived_sha256"]
       and len(before)==row["original_bytes"]and sha(before)==row["original_sha256"]
       and source["mode"]==modes[name],"complete before/after bytes and mode: "+name)
  need(row["origin"]=="before-promotion48/"+name and row["origin"]not in files,
       "separate complete unchanged predecessor body")
  forward=before.decode()
  for edit in row["edits"]:
   need(forward.count(edit["before"])==edit["count"],"complete forward occurrence: "+name)
   forward=forward.replace(edit["before"],edit["after"],edit["count"])
  need(forward.encode()==after,"whole new file reproduced: "+name)
  restored=after.decode()
  for edit in reversed(row["edits"]):
   need(restored.count(edit["after"])==edit["count"],"complete inverse occurrence: "+name)
   restored=restored.replace(edit["after"],edit["before"],edit["count"])
  need(restored.encode()==before,"whole preceding file restored: "+name)
  files[name]=after;files[row["origin"]]=before;modes[row["origin"]]=modes[name]
 need(sorted(set(originals)-set(changes))==data["unchanged_original_names"],
      "all202 unchanged preceding local files explicitly preserved")
 files["before-promotion48/source-contract.json"]=oldraw;modes["before-promotion48/source-contract.json"]=420
 need(set(data["additional"])=={"promotion-successor-derivation.json",
      "evidence/source13ff0-original-H.json","evidence/source13ff0-report.json",
      "evidence/own1487-cold-original-H.json","before-protocol-guard/gate.py",
      "before-protocol-guard/README.md","before-protocol-guard/promotion-successor-derivation.json",
      "before-protocol-guard/source-contract.json","protocol-guard-successor-derivation.json",
      "evidence/native149be-original-H.json","evidence/native149be-failure.json"},
      "exact eleven complete source/cold/failed-native/history files")
 for name,row in data["additional"].items():
  raw=row["text"].encode()
  need(name not in files and len(raw)==row["bytes"]and sha(raw)==row["sha256"]and row["mode"]==(420 if name=="before-protocol-guard/source-contract.json"else 384),
       "complete new fixed source/history bytes and exact preserved mode")
  files[name]=raw;modes[name]=row["mode"]
 lineage=json.loads(files["promotion-successor-derivation.json"])
 need(lineage["files"]==changes and lineage["previous_contract_sha256"]==PARENT
      and lineage["previous_complete_files"]==213 and lineage["previous_root"]==str(P),
      "whole predecessor inverse object")
 source=data["contract"];contract_raw=source["text"].encode()
 need(len(contract_raw)==source["bytes"]and sha(contract_raw)==source["sha256"]==CONTRACT
      and source["mode"]==420,"whole presealed new finite235-file contract")
 contract=json.loads(contract_raw)
 need(len(files)==data["local_inputs"]==234 and len(files)+1==data["complete_source_files"]==235
      and contract["local_inputs"]=={name:dict(bytes=len(raw),sha256=sha(raw),mode=modes[name])for name,raw in sorted(files.items())},
      "all234 complete source byte/mode bindings and one contract")
 guard=json.loads(files["protocol-guard-successor-derivation.json"])
 need(guard["schema"]=="heptatorch.where1487.complete228-protocol-guard-inverse.v1"
      and guard["previous_root"]==str(PRIOR)and guard["previous_complete_files"]==228
      and guard["previous_contract_sha256"]==immediate["contract_sha256"]
      and guard["planned_local_sources"]==234 and guard["planned_complete_sources"]==235
      and set(guard["files"])=={"gate.py","README.md","promotion-successor-derivation.json"}
      and guard["failed_job"]=="1a270c7ccf0-10ced-149be",
      "exact complete228 observer revision and original failed job")
 need(files["before-protocol-guard/source-contract.json"]==prior_raw
      and set(guard["previous_complete_projection"])==set(prior_files),
      "whole228 prior contract and every original path retained")
 for name,row in guard["previous_complete_projection"].items():
  origin=("before-protocol-guard/source-contract.json"if name=="source-contract.json"
          else "before-protocol-guard/"+name if name in guard["files"]else name)
  raw=prior_files[name]
  need(row==dict(origin=origin,bytes=len(raw),sha256=sha(raw),
        git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
        mode=prior_modes[name])and files[origin]==raw and modes[origin]==prior_modes[name],
        "all228 original complete bytes/Git/modes preserved: "+name)
 for name,row in guard["files"].items():
  before=files[row["origin"]];after=files[name]
  need(before==prior_files[name]and len(before)==row["original_bytes"]and sha(before)==row["original_sha256"]
       and len(after)==row["derived_bytes"]and sha(after)==row["derived_sha256"]
       and row["mode"]==modes[name]==prior_modes[name],"whole228 changed endpoints: "+name)
  forward=before.decode();restored=after.decode()
  for e in row["edits"]:
   need(forward.count(e["before"])==e["count"],"complete228 forward occurrence: "+name)
   forward=forward.replace(e["before"],e["after"],e["count"])
  for e in reversed(row["edits"]):
   need(restored.count(e["after"])==e["count"],"complete228 inverse occurrence: "+name)
   restored=restored.replace(e["after"],e["before"],e["count"])
  need(forward.encode()==after and restored.encode()==before,"whole228 change fully reversible: "+name)
 need(contract["guard_observer_revision"]["full_inverse_sha256"]==sha(files["protocol-guard-successor-derivation.json"])
      and contract["guard_observer_revision"]["previous_contract_sha256"]==immediate["contract_sha256"]
      and contract["guard_observer_revision"]["original_native_failed"]is True,
      "contract binds complete guard inverse and failed predecessor; no inherited PASS")
 for name in("native.py","observer.py","arena.py","arena_controls.py","wire/protocol.py","wire/owner_client.py"):
  need(files[name]==originals[name],"whole transport/physical observer/arena support unchanged: "+name)
 # Before creating Q/O, read every actual source-proof dependency and cold
 # input completely. This does not execute any historical SOURCE controls.
 pre=data["source_preflight"]
 def pinned(row):
  raw=read(row["path"],row["sha256"]);need(len(raw)==row["bytes"],"complete preflight bytes "+row["path"]);return raw
 proof=json.loads(pinned(pre["source_proof"]));build=json.loads(pinned(pre["build_report"]))
 need(proof["source_sha256"]==contract["candidate"]["source_sha256"]and proof["functions"]==1487
      and len(proof["inputs"])==pre["source_input_count"]==583,"all583 actual where source inputs")
 for path,row in proof["inputs"].items():
  need(len(read(path,row["sha256"]))==row["bytes"],"complete frozen transitive source preflight")
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["functions"]==1487
      and build["source_sha256"]==contract["candidate"]["source_sha256"]
      and build["native_sha256"]==contract["candidate"]["native_sha256"]
      and len(build["inputs"])==pre["build_input_count"]==BUILD_INPUT_COUNT,"all actual independent own1487 cold inputs")
 for path,row in build["inputs"].items():
  need(len(read(path,row["sha256"]))==row["bytes"],"complete frozen cold input preflight")
 for role,name in(("source","source13ff0-original-H.json"),("cold","own1487-cold-original-H.json")):
  authority=json.loads(files["evidence/"+name])
  need(authority["schema"]=="heptatorch.original-H-authority.v1"
       and authority["request"]==contract["actual_"+role+"_request"],"entire original actual source/cold request")
 observed=pinned(pre["reference_observations"]);refreport=json.loads(pinned(pre["reference_report"]))
 need(pre["reference_observations"]["path"]==str(REF/"observations.jsonl")
      and pre["reference_report"]["path"]==str(REF/"report.json")
      and refreport["counts"]=={"observed":48,"success":45,"rejected":3,
       "by_operation":{"where.self":{"success":45,"rejected":3}},
       "by_stage":{"construction:condition":1,"operator":47}},"original entire45 successes and three refusals stay unchanged")
 Q.mkdir();O.mkdir()
 for name,raw in files.items():write(Q/name,raw,modes[name])
 write(Q/"source-contract.json",contract_raw,420)
 for name,raw in files.items():
  if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
 admit=module(Q/"admit.py","where48_prepare_local",sha(files["admit.py"]))
 actual,ledger=admit.verify_local(CONTRACT);need(actual==contract,"complete new235 local source verifier")
 recipes=admit.module(Q/"cases.py","where48_prepare_projection",sha(files["cases.py"]),ledger)
 bound=recipes.bind(observed,verify_observation=False)
 plan=json.loads(files["fixed48-scope-plan.json"])
 need(bound["plan"]==plan["plan"]and bound["entries"]==plan["entries"],"all48 exact original/projection/scope bindings")
 gate=admit.module(Q/"gate.py","where48_prepare_gate",sha(files["gate.py"]),ledger)
 need(gate.ACTIONS=={"where.self":1}and gate.ROLES==("condition","self","other")and len(gate.SNAPSHOT_FIELDS)==17,
      "finite where operation and every original complete observation field")
 need(gate.ARENA_SOURCE["original_gate_full_inverse"]is True
      and gate.ARENA_SOURCE["numerical_or_native_sources_changed"]is False,
      "complete original descriptor arena source proof retained")
 admit.finish_inputs(ledger)
 for p,(raw,mode)in WATCH.items():
  need(read(p,sha(raw))==raw and stat.S_IMODE(Path(p).stat().st_mode)==mode,"all original bytes/modes unchanged")
 report=dict(status="PASS_COMPLETE_WHERE1487_FIXED48_SOURCE_PREPARATION_ONLY",source_contract_sha256=CONTRACT,
  files=len(files)+1,previous_complete_files=213,whole_file_changes=sorted(changes),whole_inverse=True,
  immediate_previous_complete_files=228,complete_immediate_previous_inverse=True,
  immediate_previous_changed_files=sorted(guard["files"]),original_native_failed_job="1a270c7ccf0-10ced-149be",
  original_native_failed_evidence_preserved=True,strict_noAD_reader_unchanged=True,
  explicit_AD_guard_roles=["gradient","gradient-result"],full20_raw_witness_equality_unchanged=True,
  all_python_compile=True,original_native_capture_unchanged=True,unchanged_native_capture_sha256=sha(files["native.py"]),
  original_arena_unchanged=True,whole_source_preflight_inputs=583,whole_build_preflight_inputs=BUILD_INPUT_COUNT,
  scope_plan=bound["plan"],original_reference_cases=48,original_reference_success=45,
  numerical_comparisons_planned=45,broadcast_refusals_planned=2,promotion_domain_refusals_planned=0,
  reference_only_constructor_cases=1,all48_upstream_compatible=False,full_upstream_contract_qualified=False,
  protocol_transactions_planned=83,protocol_refusals_planned=82,protocol_acceptances_planned=1,late_transactions_included=8,
  changed_observer_source_positive_required=90,changed_observer_source_refusals_required=18,
  original_parent_controls_rerun=False,original_reference_negative_controls_rerun=False,
  source_controls_not_yet_executed=True,native_executed=False,Torch_executed=False,HIA_interpreted=False)
 write(O/"report.json",js(report));write(O/"source-manifest.json",js(contract["local_inputs"]))
 write(O/"input-inventory.json",js({p:dict(bytes=len(raw),sha256=sha(raw),mode=mode)for p,(raw,mode)in WATCH.items()}))
 write(O/"prepare.py",read(Path(__file__)))
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
