(async function reviewInstalledSourceContextRepair(IO,H) {
"use strict";
const DP = {
  "path": "continuation/installed_profile_source_context_v1/complete-caller-derivation.json",
  "blob_sha": "61aede78aef286c7f95f0101901a115459b1248b",
  "bytes": 16732,
  "sha256": "26198295724ed6d0df7cdde30bff4f88341954e6465e4013ec8272335436465e"
};
const checks=[],whole=[];
const canonical=x=>x&&typeof x==="object"?(Array.isArray(x)?x.map(canonical):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])]))):x;
const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
function need(v,m){if(!v)throw Error(m);checks.push(m);}
function pin3(x){return {blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256};}
async function get(pin,label){const raw=await IO.read(pin);need(same(H.identity(raw),pin3(pin)),"whole "+label);whole.push({role:label,pin});return raw;}
function functions(raw){const all=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)],m={};for(let i=0;i<all.length;i++)m[all[i][1]]=raw.slice(all[i].index,all[i+1]?.index??raw.length);return m;}
const D=JSON.parse(await get(DP,"caller derivation"));
const C=JSON.parse(await get(D.issue.capture,"closed original capture"));
need(C.run===51713476124&&C.job===159862915832&&C.head==="11d3efe610c1c6584f2e31ac846cc951d878b03a"&&
 C.original_job_conclusion==="failure"&&C.log_GET_count===1,"original failed job identity without any new log access");
need(same(C.terminal,D.issue.terminal),"exact complete captured terminal descriptor");
const manifest=JSON.parse(await get(C.terminal.manifest,"original terminal part manifest"));
need(same(manifest.parts,C.terminal.parts)&&same(manifest.whole_identity,C.terminal.identity),"complete original terminal part roster");
let terminal="",offset=0;
for(let i=0;i<manifest.parts.length;i++){
 const x=manifest.parts[i];need(x.ordinal===i&&x.byte_offset===offset,"contiguous terminal part "+i);
 const raw=await get(x.pin,"original terminal part "+i);terminal+=raw;offset+=x.pin.bytes;
}
need(same(H.identity(terminal),C.terminal.identity),"complete physical terminal reconstruction");
const decoderRaw=await get(D.issue.decoder,"fixed whole-role decoder");
const decoder=Function(decoderRaw+";return decoderFactory")()(H);
const decoded=decoder.decode(terminal,"OWNED_LEAF");
need(decoded.rows.length===56&&decoded.binary.length===0&&decoded.indexes.length===3&&decoded.missing.length===213,
 "56 complete text roles, three INDEX_ONLY, 213 missing; no missing contents reconstructed");
const roleMap=new Map(decoded.rows.map(x=>[x.role,x]));
const reports={};
for(const [role,pin] of Object.entries(D.issue.whole_observed_reports)){
 const raw=await get(pin,"complete original observed "+role),row=roleMap.get(role);
 need(!!row&&raw===row.raw&&same(H.identity(raw),row.identity),"original observed report is exact captured bytes "+role);
 reports[role]=JSON.parse(raw);
}
const fail=reports["functional-report"],stop=reports["stage-functional-runner.json"],summary=reports["workflow-summary"];
need(fail.status==="FAIL"&&fail.cases.length===0&&fail.passed_cases===0&&fail.native_processes_observed===0&&
 fail.actual_Torch_execution===false&&fail.error.type==="ValueError"&&
 fail.error.message===D.issue.error,"actual failure happened before all ordinary smoke native cases or Torch");
need(fail.error.traceback.includes("functional_smoke.py")&&fail.error.traceback.includes("loader.open_profile")&&
 fail.error.traceback.includes("_read_full_profile")&&fail.error.traceback.includes("module.read_profile")&&
 fail.error.traceback.includes("verify_source")&&fail.error.traceback.includes("sys.version_info"),
 "complete actual call stack reaches strict integrated SOURCE assertion");
need(same(stop.argv.slice(1,3),["-I","-B"])&&!stop.argv.includes("-S")&&
 stop.argv[3].endsWith("/continuation/integrated_operator_profile_v1/python-v1/functional_smoke.py"),
 "actual ordinary smoke command lacks -S");
need(stop.started===true&&stop.exit_code===1&&stop.timeout_seconds===600&&
 stop.stdout_EOF===true&&stop.stderr_EOF===true&&stop.cleanup_errors.length===0&&
 stop.running_descendants_after_cleanup.length===0,"complete original smoke failure supervisor proves process stopped");
need(same(summary.phases.slice(0,4),["python-source","build","read","install"].map(label=>({label,status:"PASS"})))&&
 summary.phases[4].label==="functional"&&summary.phases[4].status==="FAIL"&&
 summary.actual_fixed_Torch52===false&&summary.actual_public_Heaviside52===false,
 "recorded prior source/build/read/install success and no later Torch52/public52 execution");
need(same(decoded.indexes.map(x=>x.role).sort(),D.issue.indexed_reports_not_reconstructed.slice().sort()),
 "three indexed large reports explicitly remain unavailable as whole bodies");

const interfaceEntries=Object.entries(D.exact_interfaces_read);
const settled=await Promise.allSettled(interfaceEntries.map(async ([label,pin])=>({label,pin,raw:await IO.read(pin)})));
const raw={};
for(let i=0;i<settled.length;i++){
 if(settled[i].status!=="fulfilled")throw settled[i].reason;
 const x=settled[i].value;
 need(same(H.identity(x.raw),pin3(x.pin)),"whole fixed interface "+x.label);
 whole.push({role:x.label,pin:x.pin});raw[x.label]=x.raw;
}
const before=raw.current_caller,after=await get(D.after_carrier,"complete one-literal candidate caller");
const oldFn=await get(D.complete_function_before,"complete original command function");
const newFn=await get(D.complete_function_after,"complete candidate command function");
const l=D.sole_literal;
need(l.count===1&&l.before.length>0&&l.after.length>0,"one complete nonempty literal");
need(before.split(l.before).length-1===1&&before.replace(l.before,l.after)===after,"whole caller exact forward");
need(after.split(l.after).length-1===1&&after.replace(l.after,l.before)===before,"whole caller exact inverse");
need(H.identity(after).bytes===H.identity(before).bytes-11&&D.byte_delta===-11,"only eleven-byte site override removed");
need(oldFn.replace(l.before,l.after)===newFn&&newFn.replace(l.after,l.before)===oldFn,
 "whole command function exact forward and inverse");
const b=functions(before),a=functions(after),original=functions(raw.actual_caller);
need(Object.keys(b).length===16&&same(Object.keys(b),Object.keys(a)),"all sixteen original complete definitions");
const unchanged=Object.keys(b).filter(k=>b[k]===a[k]),changed=Object.keys(b).filter(k=>b[k]!==a[k]);
need(same(unchanged,D.unchanged_complete_definitions)&&unchanged.length===15&&
 same(changed,["profile_phase_command"]),"fifteen full definitions unchanged; only command builder differs");
need(b.profile_phase_command===oldFn&&a.profile_phase_command===newFn&&
 oldFn===original.profile_phase_command,"actual old and inherited86 complete command function are identical");
need(oldFn===D.complete_before_function&&newFn===D.complete_after_function,"complete function texts in derivation match physical files");
need(oldFn.includes('def entry(role, site=False):')&&
 oldFn.includes('flags = ["-I", "-B"] if site else ["-I", "-S", "-B"]')&&
 oldFn.includes('return entry("functional", site=True)')&&newFn.includes('return entry("functional")')&&
 !newFn.includes('site=True'),"existing default branch now supplies genuine -I -S -B for the same ordinary smoke entry");
need(b.phase_command===a.phase_command&&b.check_phase===a.check_phase&&
 b.profile_check_phase===a.profile_check_phase&&b.verify_stopped_phases===a.verify_stopped_phases&&
 b.run_workflow===a.run_workflow,"all actual stage API, checking, timeout, stop, failure-retention and execution bodies untouched");
const fi=functions(raw.current_F64_installed),ofi=functions(raw.original_F64_installed);
need(fi.stage_command===ofi.stage_command&&fi.stage_command.includes('common=[interpreter,"-I","-S","-B"]')&&
 fi.stage_command.includes('if label=="installed-functional":\n        return common+'),
 "both old and current F64 installed ordinary smoke already use actual -S and require no repair");
const smokeOld=functions(raw.original_smoke),smokeNew=functions(raw.current_smoke);
need(same(Object.keys(smokeOld),Object.keys(smokeNew))&&Object.keys(smokeOld).every(k=>smokeOld[k]===smokeNew[k]),
 "all ordinary smoke complete definitions unchanged across profile binding");
need(raw.original_smoke.includes("no Torch execution.")&&raw.current_smoke.includes("actual_Torch_execution=False")&&
 !/^import torch\b/m.test(raw.current_smoke)&&!/^from torch\b/m.test(raw.current_smoke),
 "ordinary three-case script is distinct from the site-enabled Torch reference program");
const imports=raw.current_smoke.split("\n").filter(x=>/^(import |from )/.test(x));
need(same(imports,["import argparse","import hashlib","import importlib","import json","from pathlib import Path","import struct","import sys","import traceback"]),
 "complete ordinary smoke imports are standard-library modules");
need(smokeNew.main.includes('with loader.open_profile(installation, profile=PROFILE) as profile:')&&
 smokeNew.main.includes("for case in CASES:")&&smokeNew.run_case.includes("record[\"checks\"]")&&
 smokeNew.run_case.includes("read_transport"),"same installed factory, exact original cases, comparisons and complete native transport");
const ow=functions(raw.original_wrapper),nw=functions(raw.current_wrapper);
for(const name of ["_read_full_profile","_validate_binding","_installation","open_profile"])
 need(ow[name]===nw[name],"original/current complete installed reader preserved "+name);
need(nw._read_full_profile.includes('repository, input_path, INPUT["sha256"], profile_root, profile=PROFILE')&&
 nw.open_profile.includes('_same(before, current)'),"unchanged whole producer call and install/current complete result equality");
need(raw.source_controls.includes('sys.version_info[:2] == (3, 12)')&&
 raw.source_controls.includes('sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode')&&
 raw.source_controls.includes(D.issue.error),"actual strict CPython3.12 -I -S -B SOURCE assertion is preserved");
const producer=functions(raw.producer);
need(producer.read_profile.includes("source = read_source(")&&producer.source_value.includes("controls_module.verify_source("),
 "unchanged actual complete profile reader continues into genuine SOURCE verification");
need(D.boundary.arbitrary_site_enabled_public_open_profile_support_added===false&&
 D.boundary.CPython_executed===false&&D.boundary.numerical_or_full_PyTorch_qualification===false,
 "explicit caller-only scope without general site-enabled public-loader support or execution qualification");
const unique=new Map(whole.map(x=>[x.pin.blob_sha,x.pin]));
return {
 schema:"heptatorch.installed-profile-source-context.caller-repair-static-review.v1",
 status:"PASS_COMPLETE_ONE_LITERAL_CALLER_REPAIR_SOURCE_ONLY",
 derivation:DP,
 candidate:D.after_carrier,
 intended_target:D.intended_target,
 actual_precursor:{capture:D.issue.capture,run:C.run,job:C.job,head:C.head,
  terminal_identity:C.terminal.identity,whole_text_roles:56,indexed_roles:decoded.indexes.map(x=>x.role),missing_roles:213,
  actual_smoke_failure:fail.error.message,actual_smoke_started_native_processes:0,actual_smoke_cases:0,
  original_functional_process_stopped:true,original_later_Torch52_not_executed:true},
 complete_checks:checks,check_count:checks.length,
 whole_inputs:{logical_count:whole.length,logical_bytes:whole.reduce((s,x)=>s+x.pin.bytes,0),
  unique_count:unique.size,unique_bytes:[...unique.values()].reduce((s,x)=>s+x.bytes,0),files:whole},
 change:{literal_count:1,byte_delta:-11,complete_definitions:16,unchanged_complete_definitions:unchanged,
  changed_complete_definitions:changed,exact_forward_inverse:true},
 finite_contract:{
  ordinary_smoke_flags_before:["-I","-B"],ordinary_smoke_flags_after:["-I","-S","-B"],
  actual_existing_case_count:3,Torch_reference_site_process_changed:false,
  current_F64_installed_stage_requires_no_change:true,full_SOURCE_assertions_changed:false,
  wrapper_or_public_session_factory_changed:false,producer_or_profile_source_changed:false,
  original_numeric_metadata_version_Owner_transport_comparisons_changed:false,
  original_timeouts_stops_and_failure_retention_changed:false,
  same_runtime_function_and_cli_arguments_except_interpreter_site_flag:true},
 handoff:D.integration_contract,
 exclusions:{CPython_executed:false,no_HIA_Torch_or_new_numeric_execution:true,
  no_new_protocol_or_memory_population:true,no_new_Actions_GET_or_refs:true,
  whole_indexed_reports_not_reconstructed:true,new_workflow_identity_cascade_not_part_of_this_component:true,
  general_site_enabled_public_loader_support:false,native_numeric_or_full_PyTorch_qualification:false}
};
})
