(async function reviewF64LeafInstallation(read, identity) {
"use strict";
const P={"manifest":{"path":"tools/f64_leaf_profile_v1/runtime-input.json","blob_sha":"28ae3e12fc2426a799acacdbeb8e5aa300372c07","bytes":49473,"sha256":"a46eff2a966d05c9e638ca674f0dd8788d1143be932bc5ce04d23513e1405619"},"derivation":{"path":"tools/f64_leaf_profile_v1/complete-derivation.json","blob_sha":"84ed5ead2ee556d1e2d9db8638ef233e4a099562","bytes":23536,"sha256":"6beaf6c68d5ac60c173f8ce26d34fe97e57b3cc807e4ecd0a958473a308962f1"},"readme":{"path":"tools/f64_leaf_profile_v1/README.md","blob_sha":"f65c0aba21f7ed48b14388afddac163225fb27e7","bytes":7267,"sha256":"ee4c09152facfc28051bdc77578e95de96cdadc237f685e218a3628f489a3ac4"}};
const checks=[],facts=[],raws=new Map();
const S=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const C=v=>v&&typeof v==="object"?(Array.isArray(v)?v.map(C):Object.fromEntries(Object.keys(v).sort().map(k=>[k,C(v[k])]))):v;
const same=(a,b)=>JSON.stringify(C(a))===JSON.stringify(C(b));
function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}

async function whole(p,domain){
 let raw=raws.get(p.blob_sha);
 if(raw===undefined){raw=await read(p);raws.set(p.blob_sha,raw);}
 need(typeof raw==="string"&&same(identity(raw),S(p)),"whole "+domain+":"+p.path);
 if(!facts.some(x=>x.domain===domain&&x.path===p.path))facts.push({domain,path:p.path,...S(p)});
 return raw;
}
async function all(rows,domain){
 for(let a=0;a<rows.length;a+=8){
  const batch=rows.slice(a,a+8),v=await Promise.allSettled(batch.map(p=>read(p)));
  for(let i=0;i<batch.length;i++){need(v[i].status==="fulfilled","read "+domain+":"+batch[i].path);raws.set(batch[i].blob_sha,v[i].value);await whole(batch[i],domain);}
 }
}
function defs(raw){const a=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/gm)];return Object.fromEntries(a.map((m,i)=>[m[1],raw.slice(m.index,i+1<a.length?a[i+1].index:raw.length)]));}
function constant(raw,name,next){const a=raw.indexOf(name+" = ");need(a>=0,"constant "+name);const b=raw.indexOf(next,a);need(b>a,"constant end "+name);return JSON.parse(raw.slice(a+name.length+3,b));}
const M=JSON.parse(await whole(P.manifest,"evidence")),D=JSON.parse(await whole(P.derivation,"evidence"));
await whole(P.readme,"evidence");
need(M.profile===D.profile&&M.profile==="operator-inputs-gc-f64-leaf-version-v1","exact F64 profile");
need(M.package==="heptatorch_f64_leaf"&&M.package===D.package,"independent public package");
need(same(D.runtime,P.manifest),"derivation runtime binding");
need(M.file_count===77&&M.python_count===33&&M.full_file_bytes===19864692,"77/33 exact runtime");
need(M.files.length===77&&new Set(M.files.map(p=>p.path)).size===77,"unique runtime paths");
need(M.files.filter(p=>p.path.endsWith(".py")).length===33&&M.files.reduce((s,p)=>s+p.bytes,0)===19864692,"derived runtime census");
await all(M.files,"current");
need(M.retained.files.length===68&&M.retained.file_count===68&&M.retained.files.reduce((s,p)=>s+p.bytes,0)===17070606&&M.retained.full_file_bytes===17070606,"68 retained source files");
await all(M.retained.files,"retained");

const byPath=new Map(M.files.map(p=>[p.path,p]));
for(const [role,p]of Object.entries(M.programs))need(byPath.has(p.path)&&same(byPath.get(p.path),p),"program "+role);
need(same(D.source_profile.program,M.producer.program)&&same(D.source_profile.input,M.producer.input),"exact producer pair");
const I=JSON.parse(raws.get(M.producer.input.blob_sha)),B=raws.get(M.producer.program.blob_sha);
need(I.file_count===69&&I.python_count===26&&I.full_file_bytes===19677054,"complete fixed F64 producer census");
for(const p of I.files)need(byPath.has(p.path)&&same(byPath.get(p.path),p),"original producer dependency "+p.path);
need(same(I.retained_files,M.retained.files)&&I.retained_commit===M.retained.commit&&I.retained_tree===M.retained.tree,"complete original retained binding");
need(same(I.after_runtime,M.producer.source_runtime)&&I.after_runtime.blob_sha==="2c1c2528057d9e90086b905391c501222f7ac6af","exact repaired runtime");
need(same(I.after_counts,{functions:4230,blocks:43453,instructions:199759})&&same(I.after_counts,M.producer.source_counts),"exact runtime counts");
need(M.producer.source_units===53&&M.producer.external_calls===22463&&I.external_calls===22463,"53 units and22463 calls");
need(Object.keys(I.unchanged_objects).length===44&&M.producer.unchanged_original_objects===44,"44 original objects");
need(Object.keys(I.limits).length===14&&same(I.limits,M.producer.all_original_limits)&&same(I.budgets,M.producer.all_original_budgets),"all14 limits and phase budgets");
need(same(I.client14,M.complete_client14)&&same(I.qualification,M.qualification)&&same(I.qualification,D.qualification),"original14 and complete qualification");
need(I.known_unresolved_semantics.only_two_unreachable_blocks_removed_no_reachable_body_or_ABI_change===false,"reachable leaf change explicit");
for(const text of ['len(report["cold_builds"]) == 2','report["all108_tool_processes_stopped"] is True','report["all114_product_instances_read"] is True','report["all44_original_objects_exact_each"] is True','report["all57_products_equal"] is True','report["physical_relocations_each"] == 22463'])need(defs(B).read_profile.includes(text),"fixed reader retains "+text);

need(D.routes.length===6&&D.route_count===6&&D.literal_edit_count===14&&D.routes.reduce((n,r)=>n+r.edits.length,0)===14,"six routes fourteen literal edits");
const old={},fresh={};
for(const r of D.routes){
 const before=await whole(r.before,"predecessor"),after=await whole(r.after,"current");
 old[r.name]=before;fresh[r.name]=after;
 let f=before;
 for(const e of r.edits){need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string"&&e.after.length>0&&Number.isInteger(e.count)&&e.count>0,"nonempty exact literal "+r.name);need(f.split(e.before).length-1===e.count,"forward count "+r.name);f=f.split(e.before).join(e.after);}
 need(f===after,"whole forward "+r.name);
 let inv=after;for(const e of [...r.edits].reverse()){need(inv.split(e.after).length-1===e.count,"inverse count "+r.name);inv=inv.split(e.after).join(e.before);}
 need(inv===before,"whole inverse "+r.name);
 const a=defs(before),b=defs(after);
 const actual={unchanged:Object.keys(a).filter(k=>a[k]===b[k]).map(name=>({name,...identity(a[name])})),changed:Object.keys(a).filter(k=>a[k]!==b[k]),added:Object.keys(b).filter(k=>!(k in a)),removed:Object.keys(a).filter(k=>!(k in b))};
 need(same(actual,D.complete_definition_comparisons[r.name]),"complete definition comparison "+r.name);
 need(actual.added.length===0&&actual.removed.length===0,"original definition population "+r.name);
}
need(D.routes.find(r=>r.name==="client").edits.length===1&&fresh.client===old.client.replace('PROFILE = "operator-inputs-gc-775ed"','PROFILE = "'+M.profile+'"'),"client only exact profile constant");
need(same(Object.keys(defs(old.client)),Object.keys(defs(fresh.client)))&&Object.keys(defs(old.client)).every(k=>defs(old.client)[k]===defs(fresh.client)[k]),"all original client functions and classes whole");
const AFTER=constant(fresh.client,"AFTER","\n\n\ndef need");
need(Object.keys(AFTER).length===14&&same(AFTER,constant(old.client,"AFTER","\n\n\ndef need")),"all14 complete loader identities unchanged");
for(const [name,pin]of Object.entries(AFTER))need(same(pin,I.client14[name]),"profile and loader client member "+name);
const R=constant(fresh.wrapper,"READER","\nINPUT = "),PI=constant(fresh.wrapper,"INPUT","\nREADER_SCHEMA");
need(same(R,M.producer.program)&&same(PI,M.producer.input),"wrapper frozen full reader and input");
const programs=constant(fresh.installer,"PROGRAMS","\n\n\ndef need");
need(same(programs,{"__init__.py":M.programs.init,"_client.py":M.programs.client,"_profile.py":M.programs.wrapper}),"all installed package program descriptors");

const F=constant(fresh.source_controls,"FIXED","\n\n\ndef need"),OF=constant(old.source_controls,"FIXED","\n\n\ndef need");
need(same(F.program,M.programs.client)&&same(F.legacy_import,OF.legacy_import)&&same(F.client14,OF.client14),"original SOURCE inputs only loader binding changed");
for(const p of [F.legacy_import,...Object.values(F.client14)])need(byPath.has(p.path)&&same(byPath.get(p.path),p),"complete SOURCE fixed dependency "+p.path);
const legacy=raws.get(F.legacy_import.blob_sha),start=legacy.indexOf("def verify_imported_client_modules("),end=legacy.indexOf("def existing_bodies(",start);
need(start>=0&&end>start&&fresh.client.split(legacy.slice(start,end)).length-1===1,"original two complete import functions");
function caseNames(raw){const a=raw.indexOf("        expected_names = ["),z=raw.indexOf("]\n        need",a);need(a>=0&&z>a,"complete existing SOURCE names");return raw.slice(a,z+1);}
need(caseNames(fresh.source_controls)===caseNames(old.source_controls)&&[...caseNames(fresh.source_controls).matchAll(/"([^"]+)"/g)].length===21,"all original21 SOURCE controls");
const a=old.functional.indexOf("CASES = "),z=old.functional.indexOf("def need(",a);
need(fresh.functional.includes(old.functional.slice(a,z)),"three original cases and transport roster whole");
for(const name of ["read_transport","run_case"])need(defs(fresh.functional)[name]===defs(old.functional)[name],"original functional body "+name);
need(fresh.functional.split('"heptatorch_f64_leaf"').length-1===2&&!fresh.functional.includes('"heptatorch_profiles"'),"functional independent installed package");
need(fresh.wrapper.includes('root / "heptatorch_f64_leaf" / name')&&fresh.installer.includes('package_root = output / "heptatorch_f64_leaf"'),"writer and reader package directory");
need(fresh.wrapper.includes('INSTALL_SCHEMA = "heptatorch.f64-leaf-profile.python-installation.v1"')&&fresh.installer.includes("schema=api.INSTALL_SCHEMA"),"distinct same installation schema");
for(const k of ["_read_full_profile","_validate_binding","open_profile"])need(defs(fresh.wrapper)[k]===defs(old.wrapper)[k],"original complete wrapper gate "+k);
need(fresh.client.includes('expected_sha256=self._binary["sha256"]'),"explicit receipt SHA session argument");
need(M.entry_contracts.session_binary_override_allowed===false&&M.entry_contracts.session_expected_sha256_override_allowed===false,"factory overrides excluded");

await whole(D.unchanged_native_regression.program,"associated-unchanged-gate");
await whole(D.unchanged_native_regression.input,"associated-unchanged-gate");
need(D.unchanged_native_regression.ordinary_cases===28&&D.unchanged_native_regression.ordinary_backward_attempts===46&&D.unchanged_native_regression.old_None_refusals_per_image===2,"separate original28/46/before2 retained");
need(D.unchanged_native_regression.native_gate_invoked_by_installer===false&&D.unchanged_native_regression.numeric_qualification_transferred===false,"installation does not substitute numerical gate");
for(const key of ["native_numeric_qualification","full_PyTorch_qualification","historical_qualification_transferred","default_profile_changed","actual_native_application_executed","actual_Torch"])need(M.qualification[key]===false,"unchanged qualification "+key);
return {schema:"heptatorch.f64-leaf-profile.python-hosted-review.v1",status:"PASS_COMPLETE_LITERAL_AND_RUNTIME_REVIEW_ACTUAL_EXECUTION_PENDING",
profile:M.profile,package:M.package,manifest:P.manifest,derivation:P.derivation,readme:P.readme,
static_assertions:checks.length,checks,complete_reads:facts,complete_read_count:facts.length,complete_read_bytes:facts.reduce((s,p)=>s+p.bytes,0),
runtime:{files:M.file_count,python_files:M.python_count,bytes:M.full_file_bytes,retained_files:M.retained.file_count,retained_bytes:M.retained.full_file_bytes},
cases:{unchanged_SOURCE:21,unchanged_functional:3,separate_native_cases:28,separate_native_backward_attempts:46,before_refusals_per_image:2},
execution:{hosted_complete_identity_and_literal_replay:true,actual_CPython:false,actual_profile_build:false,actual_native:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false,refs_written:false,job_logs_or_artifacts_read:false}};
})
