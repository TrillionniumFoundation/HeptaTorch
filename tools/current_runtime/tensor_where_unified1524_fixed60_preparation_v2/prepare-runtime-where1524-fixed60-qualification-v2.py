#!/usr/bin/env python3
"""Prepare fixed60 on actual own1524; preserve all247 ancestor sources and both actual corpora; no Tensor execution."""
from pathlib import Path
import ast,base64,hashlib,importlib.util,itertools,json,math,os,stat,sys,types,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
P=T/"tensor_where_unified1493_fixed48_qualification_v1";Q=T/"tensor_where_unified1524_fixed60_qualification_v2"
REF=B/"where162-fixed48-reference-v1"
O=B/"where1524-fixed60-qualification-preparation-after-failed16030-v2"
PAYLOAD=C/"runtime-where1524-fixed60-qualification-inputs-zlib-v2.json"
PREPARATION_BOUND=True
PAYLOAD_SHA='62001b4bb604857648052422af53e156e25be8b5f2b30818b45cdd98a2f4b79e'
PARENT='ef5c01a5689f39a2bdffc5674b12123798c7e5c8dcffbf18e60ae9a468b1de86'
CONTRACT='f3c70753216c8c67eff0eceb4531b5e18ac03748e306100c73cb6f3d6cfa78e0'
DECODED_BYTES=3524337
DECODED_SHA='0bc99cdaba000f8cc1669ba6c492577eb15cb573e3bbf89364861dc99a8e28e5'
COMPRESSED_BYTES=865259
COMPRESSED_SHA='c1274fb319cf9424c08b21bdd06c7254235b6ad64c8c288ccc59160e25f79321'
BUILD_INPUT_COUNT=35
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
 need(PREPARATION_BOUND is True,"exact actual1524 source/cold and dual-reference bindings required")
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
      "original isolated unoptimized observer")
 need(not Q.exists()and not O.exists()and not Q.is_symlink()and not O.is_symlink(),
      "create-only independent unified1524 qualification source")
 packed=json.loads(read(PAYLOAD,PAYLOAD_SHA))
 need(set(packed)=={"schema","codec","bytes","sha256","compressed_bytes","compressed_sha256","data_base64"}
      and packed["schema"]=="heptatorch.where1524.complete-source-preparation-transport.v1"
      and packed["codec"]=="zlib-base64"and packed["bytes"]==DECODED_BYTES
      and packed["sha256"]==DECODED_SHA,"entire fixed decoded preparation identity")
 compressed=base64.b64decode(packed["data_base64"],validate=True)
 need(base64.b64encode(compressed).decode()==packed["data_base64"]
      and len(compressed)==packed["compressed_bytes"]==COMPRESSED_BYTES
      and sha(compressed)==packed["compressed_sha256"]==COMPRESSED_SHA,"whole canonical compressed input")
 decoder=zlib.decompressobj();data_raw=decoder.decompress(compressed,DECODED_BYTES+1)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
      and len(data_raw)==packed["bytes"]and sha(data_raw)==packed["sha256"],
      "one complete bounded compressed stream")
 data=json.loads(data_raw);oldraw=read(P/"source-contract.json",PARENT);old=json.loads(oldraw)
 need(data["schema"]=="heptatorch.where1524.complete247-source-preparation-input.v1"
      and data["parent_root"]==str(P)and data["root"]==str(Q)and data["output"]==str(O)
      and data["parent_contract_sha256"]==PARENT and data["previous_complete_files"]==247,
      "exact entire247 predecessor and independent output namespace")
 need({p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==set(old["local_inputs"])|{"source-contract.json"},
      "complete previous247 source directory without extra files")
 originals={};modes={}
 for name,row in old["local_inputs"].items():
  raw=read(P/name,row["sha256"]);mode=stat.S_IMODE((P/name).stat().st_mode)
  need(len(raw)==row["bytes"]and mode==row["mode"],"whole247 original bytes and mode "+name)
  originals[name]=raw;modes[name]=mode
 need(len(originals)==246 and stat.S_IMODE((P/"source-contract.json").stat().st_mode)==420,
      "complete247 population and exact contract mode")
 files=dict(originals);changes=data["changes"]
 need(set(changes)==set(data["replacements"])=={"admit.py","qualify.py","build_binding.py","cases.py","source_controls.py","README.md"}
      and set(changes)<=set(originals),"only declared complete admission/build/dual-projection/entry changes")
 for name,row in changes.items():
  spec=data["replacements"][name];after=spec["text"].encode();before=originals[name]
  need(len(after)==spec["bytes"]==row["derived_bytes"]and sha(after)==spec["sha256"]==row["derived_sha256"]
       and len(before)==row["original_bytes"]and sha(before)==row["original_sha256"]
       and spec["mode"]==modes[name],"whole before/after bytes and unchanged mode "+name)
  need(row["origin"]=="before-unified1524/"+name and row["origin"]not in files,
       "unique complete original source copy")
  forward=before.decode();restored=after.decode()
  for edit in row["edits"]:
   need(forward.count(edit["before"])==edit["count"],"complete247 forward occurrence "+name)
   forward=forward.replace(edit["before"],edit["after"],edit["count"])
  for edit in reversed(row["edits"]):
   need(restored.count(edit["after"])==edit["count"],"complete247 inverse occurrence "+name)
   restored=restored.replace(edit["after"],edit["before"],edit["count"])
  need(forward.encode()==after and restored.encode()==before,"whole changed module endpoints "+name)
  files[name]=after;files[row["origin"]]=before;modes[row["origin"]]=modes[name]
 need(sorted(set(originals)-set(changes))==data["unchanged_original_names"]
      and len(data["unchanged_original_names"])==240,"all240 unchanged original local files retained")
 files["before-unified1524/source-contract.json"]=oldraw;modes["before-unified1524/source-contract.json"]=420
 need(set(data["additional"])==set(('evidence/reference12-complete-custody-root-review.json', 'evidence/reference12-original-H.json', 'evidence/reference12-semantic-root-review.json', 'evidence/unified1524-cold-original-H.json', 'evidence/unified1524-cold-root-review.json', 'evidence/unified1524-source-original-H.json', 'evidence/unified1524-source-report.json', 'evidence/unified1524-source-root-review.json', 'fixed60-scope-plan.json', 'reference/conversion12/frozen-recipes.py', 'reference/conversion12/official-wheel-members.json', 'reference/conversion12/original-inputs.json', 'unified1524-successor-derivation.json')),"exact thirteen current lineage/reference/evidence bodies")
 for name,row in data["additional"].items():
  raw=row["text"].encode()
  need(name not in files and len(raw)==row["bytes"]and sha(raw)==row["sha256"]and row["mode"]==384,
       "whole additional source identity and mode")
  files[name]=raw;modes[name]=row["mode"]
 lineage=json.loads(files["unified1524-successor-derivation.json"])
 need(lineage["schema"]=="heptatorch.where1524.complete247-source-inverse.v1"
      and lineage["files"]==changes and lineage["previous_contract_sha256"]==PARENT
      and lineage["previous_complete_files"]==247 and lineage["previous_root"]==str(P),
      "complete whole247 predecessor inverse")
 original_full={**old["local_inputs"],"source-contract.json":dict(bytes=len(oldraw),sha256=PARENT,mode=420)}
 need(set(lineage["complete_predecessor_projection"])==set(original_full),"all247 original projection rows")
 for name,row in original_full.items():
  origin=("before-unified1524/source-contract.json"if name=="source-contract.json"
          else changes[name]["origin"]if name in changes else name)
  need(lineage["complete_predecessor_projection"][name]==dict(origin=origin,**row)
       and len(files[origin])==row["bytes"]and sha(files[origin])==row["sha256"]and modes[origin]==row["mode"],
       "whole source predecessor recovered exactly "+name)
 source=data["contract"];contract_raw=source["text"].encode();contract=json.loads(contract_raw)
 need(len(contract_raw)==source["bytes"]and sha(contract_raw)==source["sha256"]==CONTRACT
      and source["mode"]==420 and len(files)==data["local_inputs"]==266
      and len(files)+1==data["complete_source_files"]==267,
      "whole presealed265 contract and complete local population")
 need(contract["local_inputs"]=={name:dict(bytes=len(raw),sha256=sha(raw),mode=modes[name])for name,raw in sorted(files.items())},
      "all264 current complete source bindings")
 for name in("gate.py","native.py","observer.py","arena.py","arena_controls.py",
             "wire/protocol.py","wire/owner_client.py","fixed48-scope-plan.json","fixed48-descriptor-request-plan.json",
             "protocol-guard-successor-derivation.json","promotion-successor-derivation.json"):
  need(files[name]==originals[name],"complete original numerical/Owner/guard source unchanged "+name)
 need(contract["guard_observer_revision"]==old["guard_observer_revision"]
      and contract["previous_finite_scope"]=={k:old[k]for k in("fixed_reference","native_scope","mutation_proxy")}
      and contract["fixed_reference"]["corpora"]["fixed48"]==old["fixed_reference"]
      and contract["fixed_reference"]["cases"]==60 and contract["fixed_reference"]["successful"]==57
      and contract["native_scope"]["numerical_cases"]==57
      and contract["native_scope"]["matching_broadcast_refusals"]==2
      and contract["native_scope"]["reference_only_constructor_cases"]==1,
      "whole original guard/finite48/reference/proxy retained plus separately frozen twelve")
 pre=data["source_preflight"]
 def pinned(row):
  raw=read(row["path"],row["sha256"])
  need(len(raw)==row["bytes"],"complete preflight bytes "+row["path"]);return raw
 proof=json.loads(pinned(pre["source_proof"]));build=json.loads(pinned(pre["build_report"]))
 need(proof["source_sha256"]==contract["candidate"]["source_sha256"]and proof["functions"]==1524
      and len(proof["inputs"])==pre["source_input_count"]==96,
      "all96 actual unified1524 source inputs")
 for path,row in proof["inputs"].items():
  need(len(read(path,row["sha256"]))==row["bytes"],"whole current transitive source input")
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["functions"]==1524
      and build["source_sha256"]==contract["candidate"]["source_sha256"]
      and build["native_sha256"]==contract["candidate"]["native_sha256"]
      and len(build["inputs"])==pre["build_input_count"]==BUILD_INPUT_COUNT,
      "whole actual own1524 cold inputs")
 for path,row in build["inputs"].items():
  need(len(read(path,row["sha256"]))==row["bytes"],"whole current compiler input")
 for role,name in(("source","unified1524-source-original-H.json"),("cold","unified1524-cold-original-H.json")):
  authority=json.loads(files["evidence/"+name]);expected=contract["actual_bindings"][role]
  need(set(authority)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"}
       and authority["schema"]=="heptatorch.original-H-authority.v1"
       and authority["job_id"]==expected["job_id"]and authority["request"]==expected["request"]
       and sha(files["evidence/"+name])==expected["authority_sha256"],
       "entire current original SOURCE/cold authority and request")
 observed=pinned(pre["reference_observations"]);refreport=json.loads(pinned(pre["reference_report"]))
 need(pre["reference_observations"]["path"]==str(REF/"observations.jsonl")
      and pre["reference_report"]["path"]==str(REF/"report.json")
      and refreport["counts"]=={"observed":48,"success":45,"rejected":3,
       "by_operation":{"where.self":{"success":45,"rejected":3}},
       "by_stage":{"construction:condition":1,"operator":47}},
      "entire original48 reference and both true broadcast rejections unchanged")
 Q.mkdir();O.mkdir()
 for name,raw in files.items():write(Q/name,raw,modes[name])
 write(Q/"source-contract.json",contract_raw,420)
 for name,raw in files.items():
  if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
 admit=module(Q/"admit.py","where1524_prepare_local",sha(files["admit.py"]))
 actual,ledger=admit.verify_local(CONTRACT);need(actual==contract,"complete new265 local admission")
 reference,bound=admit.reference_binding(contract,ledger)
 plan=json.loads(files["fixed60-scope-plan.json"])
 need(bound["plan"]==plan["plan"]and bound["entries"]==plan["entries"]
      and bound["origins"]==plan["origins"]and len(bound["original"])==60
      and bound["plan"]["original48_plan"]==json.loads(files["fixed48-scope-plan.json"])["plan"],
      "all original48 plus separate12 complete reference/projection/scope bindings")
 gate=admit.module(Q/"gate.py","where1524_prepare_unchanged_gate",sha(files["gate.py"]),ledger)
 need(gate.ACTIONS=={"where.self":1}and gate.ROLES==("condition","self","other")and len(gate.SNAPSHOT_FIELDS)==17,
      "unchanged wire162 three inputs and all17 fields")
 need(gate.ARENA_SOURCE["original_gate_full_inverse"]is True
      and gate.ARENA_SOURCE["numerical_or_native_sources_changed"]is False,
      "original complete descriptor arena source unchanged")
 admit.finish_inputs(ledger)
 for p,(raw,mode)in WATCH.items():
  need(read(p,sha(raw))==raw and stat.S_IMODE(Path(p).stat().st_mode)==mode,"all original input bytes/modes unchanged")
 report=dict(status="PASS_COMPLETE_WHERE1524_FIXED60_SOURCE_PREPARATION_ONLY",source_contract_sha256=CONTRACT,
  files=len(files)+1,previous_complete_files=247,whole_file_changes=sorted(changes),whole_inverse=True,
  unchanged_original_local_files=240,complete_previous_source_inverse=True,
  original_failed149be_evidence_preserved=True,original_native14d96_not_rerun=True,
  all_python_compile=True,original_native_capture_unchanged=True,unchanged_native_capture_sha256=sha(files["native.py"]),
  original_gate_17field_observer_unchanged=True,complete_dual_reference_cases_inverse=True,original_arena_unchanged=True,
  whole_source_preflight_inputs=96,whole_build_preflight_inputs=BUILD_INPUT_COUNT,
  scope_plan=bound["plan"],original_reference_cases=48,original_reference_success=45,
  separate_reference_cases=12,separate_reference_success=12,complete_reference_admission=reference,
  numerical_comparisons_planned=57,broadcast_refusals_planned=2,reference_only_constructor_cases=1,
  all48_upstream_compatible=False,all60_upstream_compatible=False,full_upstream_contract_qualified=False,
  protocol_transactions_planned=83,protocol_refusals_planned=82,protocol_acceptances_planned=1,late_transactions_included=8,
  changed_observer_source_positive_required=114,changed_observer_source_refusals_required=18,
  original_parent_controls_rerun=False,original_reference_negative_controls_rerun=False,
  source_controls_not_yet_executed=True,native_executed=False,Torch_executed=False,HIA_interpreted=False,
  native_qualification_transferred=False,fill163_numerical_qualification_claimed=False,leaf164_numerical_qualification_claimed=False)
 write(O/"report.json",js(report));write(O/"source-manifest.json",js(contract["local_inputs"]))
 write(O/"input-inventory.json",js({p:dict(bytes=len(raw),sha256=sha(raw),mode=mode)for p,(raw,mode)in WATCH.items()}))
 write(O/"prepare.py",read(Path(__file__)))
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
