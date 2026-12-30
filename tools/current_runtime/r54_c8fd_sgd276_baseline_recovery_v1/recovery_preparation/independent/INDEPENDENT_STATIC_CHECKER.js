function verifyBaselineRecoveryPreparation(A,B){
"use strict";
const need=(v,m)=>{if(!v)throw Error(m);},parse=raw=>JSON.parse(raw),pin=raw=>B.pin(raw);
const sort=v=>Array.isArray(v)?v.map(sort):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])])):v;
const exact=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
const enc=v=>JSON.stringify(sort(v))+"\n";
const loc=parse(A.locator),q=parse(A.request),launch=parse(A.launch),build=parse(A.build),comp=parse(A.composition),cold=parse(A.cold),contract=parse(A.contract),controller=A.controller;
const fixedMatch=controller.match(/FIXED=json.loads\(r'''([\s\S]*?)'''\)/);need(fixedMatch,"complete controller FIXED");const fixed=parse(fixedMatch[1]);
need(exact(pin(controller),{bytes:q.controller.bytes,sha256:q.controller.sha256})&&q.controller.path===fixed.controller_path,"whole selected controller");
need(q.schema===fixed.schema&&q.root===fixed.root&&q.candidate_original===fixed.candidate_original&&exact(q.resource,fixed.resource)&&exact(q.original_native_locations,fixed.original_native_locations),"exact complete fixed request");
need(pin(enc(q.rows)).bytes===fixed.rows_encoding.bytes&&pin(enc(q.rows)).sha256===fixed.rows_encoding.sha256,"complete ordered245 row encoding");
need(launch.host==="desktop"&&launch.executable==="/usr/bin/python3"&&launch.cwd==="/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1"&&exact(launch.args,["-I","-S","-B",q.controller.path])&&launch.stdin===A.request,"whole actual planned H argv and stdin");
need(launch.timeout_seconds===185&&launch.memory_max_bytes===1073741824&&launch.nice===19&&!Object.hasOwn(launch,"cpu_quota_percent"),"explicit bounded recovery launch");
need(exact(q.resource,{cpu_seconds:150,wall_alarm_seconds:180,link_timeout_seconds:120,memory_max_bytes:1073741824,outer_timeout_seconds:185}),"proposed recovery guards and original link120");
need(exact(pin(A.build),fixed.original_build)&&exact(pin(A.composition),fixed.original_composition),"whole original build and source index");
need(q.rows.length===245&&loc.proposed_copy_plan.all_files.length===245,"all245 rows");
const roles={},original=new Map(),target=new Set(),inverse=[];
for(let i=0;i<245;i++){
 const r=q.rows[i],p=loc.proposed_copy_plan.all_files[i],rel=p.proposed.path.slice(loc.proposed_copy_plan.root.length+1);
 need(r.role===p.role&&exact(r.original,p.original)&&r.relative===rel&&p.proposed.path===loc.proposed_copy_plan.root+"/"+rel,"full row mapping "+i);
 need(p.proposed.bytes===r.original.bytes&&p.proposed.sha256===r.original.sha256,"unchanged target byte identity "+i);
 need(!original.has(r.original.path)&&!target.has(r.relative),"unique paths");original.set(r.original.path,r);target.add(r.relative);roles[r.role]=(roles[r.role]??0)+1;
 inverse.push({role:r.role,original:r.original,proposed:{path:loc.proposed_copy_plan.root+"/"+r.relative,bytes:r.original.bytes,sha256:r.original.sha256},action:r.role==="original_native_image"?"UNBOUND_MISSING_BOTH_RECORDED_ORIGINAL_LOCATIONS":"copy_complete_original_bytes"});
}
need(exact(inverse,loc.proposed_copy_plan.all_files),"complete245 inverse back to original proposed migration");
need(exact(roles,{original_source:110,original_composition_index:1,original_build_report:1,original_object:64,original_compiler_stderr:64,original_tool:2,original_link_request:1,original_link_stderr:1,original_native_image:1}),"complete population");
const sources=Object.fromEntries(q.rows.filter(r=>r.role==="original_source").map(r=>{const rel=r.relative.slice("candidate/".length);need(r.relative==="candidate/"+rel&&r.original.path===q.candidate_original+"/"+rel,"complete source suffix");return[rel,{bytes:r.original.bytes,sha256:r.original.sha256}];}));
need(exact(sources,comp.files)&&Object.keys(sources).length===110,"all110 original composition sources");
need(Object.keys(build.inputs).length===70&&build.units.length===64&&build.processes.length===65&&Object.keys(build.limits).length===14,"full original70/64/65/14");
for(const[path,p]of Object.entries(build.inputs)){const r=original.get(path);need(r&&r.role!=="original_native_image"&&exact({bytes:r.original.bytes,sha256:r.original.sha256},p),"every literal original build input included");}
const coldSources=Object.fromEntries(cold[0].all110_source_rows.map(r=>{need(r.path.startsWith(q.candidate_original+"/"),"original cold source prefix");return[r.path.slice(q.candidate_original.length+1),{bytes:r.bytes,sha256:r.sha256}];}));const coldInputs=Object.fromEntries(cold[0].all70_recorded_input_rows.map(r=>[r.path,{bytes:r.bytes,sha256:r.sha256}]));
need(exact(cold[0].recorded65_processes,build.processes)&&exact(coldSources,comp.files)&&exact(coldInputs,build.inputs)&&exact(cold[0].complete64_recorded_units,build.units),"entire recorded first cold relationship");
const byTarget=new Map(q.rows.map(r=>[r.relative,r]));
for(let i=0;i<64;i++){const u=build.units[i],p=build.processes[i],r=byTarget.get("native/"+u.name+".o"),s=byTarget.get("native/"+u.name+".stderr");need(r&&s&&u.name===p.name&&r.original.bytes===u.object_bytes&&r.original.sha256===u.object_sha256&&r.original.bytes===p.stdout_bytes&&r.original.sha256===p.stdout_sha256,"all64 complete object outputs");need(s.original.bytes===0&&s.original.sha256===pin("").sha256,"all64 original empty stderr");}
for(const p of build.processes)need(p.started===true&&p.exit_code===0&&p.stdout_EOF===true&&p.stderr_EOF===true&&p.stderr_bytes===0&&p.stderr_sha256===pin("").sha256,"all65 recorded complete terminals");
const link=build.processes[64];need(link.name==="link"&&link.input_bytes===fixed.original_request.bytes&&link.input_sha256===fixed.original_request.sha256&&link.stdout_bytes===fixed.original_native.bytes&&link.stdout_sha256===fixed.original_native.sha256,"original full link input/output");
need(build.native_bytes===16764928&&build.native_sha256==="b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6"&&build.native_bytes<=build.limits.image_bytes,"exact original baseline ELF");
for(const[name,p]of Object.entries(fixed.asset_pins)){need(Object.hasOwn(q.assets,name)&&exact(pin(q.assets[name].whole_utf8),p),"whole original asset "+name);}
need(exact(pin(contract.complete_original_wire_constructor.whole_utf8),{bytes:contract.complete_original_wire_constructor.bytes,sha256:contract.complete_original_wire_constructor.sha256})&&A.builder.includes(contract.complete_original_wire_constructor.whole_utf8),"complete original linker wire constructor bytes");
need(exact(pin(contract.whole_original_V_build.whole_utf8),{bytes:contract.whole_original_V_build.bytes,sha256:contract.whole_original_V_build.sha256})&&q.assets["verify.py"].whole_utf8.includes(contract.whole_original_V_build.whole_utf8),"complete original V.build function bytes");
const frozen=parse(q.assets["FROZEN_INPUTS.json"].whole_utf8);need(exact(frozen.limits,build.limits)&&exact(comp.limits,build.limits),"all14 unchanged limits");
for(const r of q.rows.filter(x=>x.role==="original_tool")){const name=r.original.path.split("/").at(-1);need(exact({bytes:r.original.bytes,sha256:r.original.sha256},frozen.toolchain[name]),"both original toolchain images");}
need(controller.includes('need(payload==reconstructed and pin(payload)==FIXED["original_request"]')&&controller.includes('pin(stdout)==FIXED["original_native"]')&&controller.includes('bound=V.build('),"complete request equality and independent original build verifier retained");
need(A.builder.includes('timeout=120)')&&controller.includes('timeout=FIXED["resource"]["link_timeout_seconds"]')&&fixed.resource.link_timeout_seconds===120,"original per-link120 timeout");
need(controller.match(/subprocess\.Popen\(/g)?.length===1&&controller.match(/image,process=run_original_linker\(/g)?.length===1,"one explicit recovery linker call");
return{schema:"r54.sgd276.exact-baseline-recovery-independent-static-review.v1",status:"PASS_COMPLETE_PREPARED_RECOVERY_STATIC_RELATION_ONLY",original_files_whole_Git_read:9,prepared_files_whole_Git_read:5,source_files:110,original_build_inputs:70,original_objects:64,original_recorded_processes:65,original_limits:14,complete_mapping_rows:245,complete_forward_and_reverse_metadata_relation:true,whole_original_V_build_module:pin(q.assets["verify.py"].whole_utf8),exact_controller:pin(controller),exact_request:pin(A.request),exact_launch:pin(A.launch),original_native:fixed.original_native,link_timeout_seconds:120,recovery_bounds:q.resource,one_new_linker_planned:true,new_compilation_planned:false,native276_executed:false,AST_executed:false,H_controller_installed:false,H_process_started:false,full_SGD_qualification:null,full_SOURCE_admission:null};
}