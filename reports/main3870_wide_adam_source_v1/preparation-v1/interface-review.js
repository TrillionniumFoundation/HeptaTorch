function reviewWideAdam3870PublicationInterfaces(input,identity){
"use strict";
const checks=[];
function need(ok,label){if(!ok)throw new Error(label);checks.push({label,passed:true});}
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const pin=r=>({bytes:r.bytes,sha256:r.sha256});
const files=Object.fromEntries(input.production_roster.map(r=>[r.path,r])),NS="tools/current_runtime/main3870_wide_adam_source_v1",PF="tools/current_runtime/main3870_wide_adam_preflight_v1";
need(input.production_roster.length===105&&Object.keys(files).length===105,"102 source plus two preflight controllers and one unique workflow");
for(const row of input.production_roster)need(/^[0-9a-f]{40}$/.test(row.blob_sha)&&row.bytes>0&&/^[0-9a-f]{64}$/.test(row.sha256),"full immutable production "+row.path);
for(const [name,raw] of Object.entries(input.complete_scripts))need(same(identity(raw),pin(files[name])),"complete exact production script "+name);
const lock=JSON.parse(input.source_lock),manifest=JSON.parse(input.manifest_raw),wf=JSON.parse(input.workflow_raw),steps=wf.jobs.source_preflight.steps;
need(Object.keys(lock.files).length===101,"source-lock covers every other complete source file");
for(const [name,want] of Object.entries(lock.files))need(same(want,pin(files[NS+"/"+name])),"source lock complete "+name);
need(Object.keys(manifest.inputs).length===107&&manifest.complete_inputs===107&&manifest.input_bytes===51207501,"107 whole preflight inputs");
for(const [name,want] of Object.entries(manifest.inputs)){
 const row=files[name]||input.parent_parts.find(r=>r.path===name);
 need(!!row&&same(want,pin(row)),"frozen actual input path "+name);
}
need(same(manifest.limits,input.original_limits),"all five original report/transport limits unchanged");
need(steps.length===7&&wf.jobs.source_preflight["timeout-minutes"]===30&&wf.permissions.contents==="read","bounded seven-step source workflow");
const checkout=new Set(steps[0].with["sparse-checkout"].split("\n"));
for(const name of [...Object.keys(manifest.inputs),PF+"/verify.py",PF+"/input-pins.json"])need(checkout.has("/"+name),"exact sparse input "+name);
need(checkout.size===109&&steps[0].with["persist-credentials"]===false,"complete source checkout only");
need(steps[2].run.includes(NS+"/prepare.py --producer-root")&&steps[2].run.includes("/prepared")&&!steps[2].run.includes("--compiler")&&!steps[2].run.includes("--linker"),"prepare-only Python CLI");
need(steps[4].if==="${{ always() }}"&&steps[5].if==="${{ always() }}"&&steps[6].if.startsWith("always()"),"failure export and complete artifact remain always");
need(steps.every(s=>!s["continue-on-error"]),"source failure remains job failure");
const prepare=input.complete_scripts[NS+"/prepare.py"],compose=input.complete_scripts[NS+"/compose.py"],partition=input.complete_scripts[NS+"/partition.py"],build=input.complete_scripts[NS+"/build_portable.py"],verify=input.complete_scripts[PF+"/verify.py"];
need(prepare.includes("source_report, source_parts = C.compose(parent_path, source_dir, package)")&&compose.includes("return report, parts"),"compose returns complete report plus parts exact calling convention");
need(prepare.includes("part.main()")&&partition.includes("def main():"),"original partition main same-process entry");
need(prepare.includes("finally:\n            sys.argv = original_argv")&&prepare.includes("status = part.build.main(build_argv)")&&build.includes("def main(argv=None):"),"sys.argv finally and original argv-accepting check-only");
need(prepare.includes('"--check-only"')&&prepare.includes('build_report["processes"] == []')&&prepare.includes('build_report["units"] == []'),"no native children during source check-only");
for(const token of ['"--runtime"','"--rng"','"--owners"','"--name"','"--prefix"','"--output"'])need(prepare.includes(token)&&partition.includes(token),"actual partition option "+token);
need(prepare.includes('partition_dir / row["path"]')&&prepare.includes('HERE / row["path"]')&&prepare.includes('independent_dir / (row["name"] + ".hepta")'),"all63 whole output paths match original builder materialization");
need(build.includes('(out / (entry["name"] + ".hepta")).write_bytes(raw)')&&build.includes('(out / "runtime.hepta").write_bytes(runtime)'),"original whole source outputs are read at actual paths");
for(const key of ["status","source_sha256","functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports"])need(build.includes('"'+key+'"'),"original full source-checker field "+key);
for(const key of ["compiler_executed","runtime_executed","all_frozen_unit_identities_and_ABIs_reparsed","complete_source_call_sites","predicted_external_source_call_sites","original_global_prediction_accepted"])need(partition.includes('"'+key+'"')&&verify.includes('partition["'+key+'"]'),"actual partition proof field "+key);
need(partition.includes("external_calls < 32768")&&partition.includes("external_calls == 39504")&&partition.includes("len(groups) + 2 <= build.LIMITS"),"original strict source prediction and64 objects");
need(build===input.original_build,"complete correct-Owner original build_portable unchanged");
for(const key of ["SOURCE","PARENT","OWNER","RNG","COMPONENT","FACTS","DONORS"])need(compose.includes(key+" = "),"whole source composer "+key);
need(compose.includes("len(done) == 3898")&&compose.includes("highest <= 2047")&&compose.includes('len(support["owners"]["imports"]) == 21'),"all scoped functions original SSA and21 Owner imports");
need(compose.includes('after["signatures"][name] == before["signatures"][name]')&&compose.includes('restored == old'),"all original ABI and complete c55d inverse");
need(compose.includes("PART_LIMIT = 900000")&&compose.includes("piece.decode(\"utf-8\", \"strict\")")&&compose.includes("bytes(assembled) == raw"),"complete report retained and bounded UTF8 lossless sidecars");
need(verify.includes('read((output / name).parent / piece["path"])')&&verify.includes('bytes(assembled) == raws[name]'),"source-admission and prepare indexes resolve relative to the correct complete report directory");
need(verify.includes('manifest["complete_inputs"] == 107')&&verify.includes('manifest["input_bytes"] == 51207501'),"preflight exact input census");
need(verify.includes("manifest[\"Python_source_count\"]")&&manifest.Python_source_count===12,"compile12 fixed Python sources without executing fixture/oracle code");
for(const name of ["need","identity","unique","decode","physical","read","write","context","export","main"]){
 function body(raw,key){const at=raw.indexOf("def "+key+"(");need(at>=0,"complete definition "+key);let end=raw.indexOf("\n\ndef ",at+1);if(end<0)end=raw.indexOf('\n\nif __name__',at+1);return raw.slice(at,end<0?raw.length:end);}
 const old=body(input.original_verify,name).replaceAll("main3777","main3870").replaceAll("MAIN3777","MAIN3870").replaceAll("hia-main3870-source-preflight","hia-main3870-wide-adam-source-preflight");
 need(body(verify,name)===old,"complete original physical/codec/EOF helper preserved "+name);
}
function reverse(derivation){
 let value=derivation.complete_after??derivation.complete_new??derivation.after;
 for(const e of [...derivation.edits].reverse()){
   if(e.whole){need(value===e.after,"whole intermediate after "+e.label);value=e.before;}
   else{need(value.split(e.after).length===2,"one inverse edit "+e.label);if(Number.isInteger(e.offset))need(value.slice(e.offset,e.offset+e.after.length)===e.after,"coordinate inverse "+e.label);value=value.replace(e.after,e.before);}
 }
 need(value===(derivation.complete_original??derivation.before),"complete original derivation inverse");
}
reverse(input.verify_derivation);reverse(input.partition_derivation);
need(input.workflow_derivation.complete_after===input.workflow_raw&&input.workflow_derivation.complete_before===input.original_workflow,"whole workflow ledger binds full old/new");
need(same(JSON.parse(input.workflow_derivation.complete_before).jobs.source_preflight.steps,input.workflow_derivation.complete_original_steps)&&same(steps,input.workflow_derivation.complete_current_steps),"all old and new steps retained completely");
need(manifest.actual_native_image===null&&manifest.Python_executed===false&&manifest.native_executed===false&&manifest.qualification==="HOLD","unexecuted actual qualification stays null/false");
return {schema:"heptatorch.wide3870.complete-publication-interface-review.v1",status:"PASS_COMPLETE_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,production_files:105,preflight_inputs:107,workflow_steps:7,source:manifest.source,Owner_source:manifest.Owner_source,native_image:null,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,scope:"complete source and API interfaces only; no actual Python or native execution",qualification:"HOLD"};
}