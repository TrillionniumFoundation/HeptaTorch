function generateTerminalEventCore(I,bodies,H) {
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error("terminal event core: "+label);checks.push(label);};
const J=v=>JSON.stringify(v,null,2)+"\n",cp=v=>JSON.parse(JSON.stringify(v));
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const p=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const id=raw=>H.identity(raw);
const exact=(raw,p)=>{const a=id(raw);return a.blob_sha===p.blob_sha&&a.bytes===p.bytes&&a.sha256===p.sha256;};
const expected={r9_core:"2c49600ee1a64c01f350e90bb6c71ec9bd11ea74",r9_checker:"e7e55c143d950dcb35149167eefa5cdb5234533b",checker_plan:"442b8afc30c2522cd8e7f177be185887d489ed7b",event_component:"d9eb9010685c15e49b88bf9a5b05fe0933db823f"};
const pins={},R={};
need(I.schema==="heptatorch.public.terminal-event-core-input.v1","input schema");
need(I.inputs.length===4,"four fixed complete input files");
for(const r of I.inputs){need(Object.hasOwn(expected,r.role)&&!Object.hasOwn(R,r.role),"unique fixed input role");
 const raw=bodies[r.path];need(typeof raw==="string"&&exact(raw,r)&&r.blob_sha===expected[r.role],"whole immutable input "+r.role);
 pins[r.role]=p(r);R[r.role]=JSON.parse(raw);}
const C0=R.r9_core,K0=R.r9_checker,E=R.event_component,L=R.checker_plan,C=cp(C0),K=cp(K0);
need(C.schema==="heptatorch.mse-scalar-view44.public-core-successor.v1"&&C.complete_files.length===7,"seven original core files");
need(K.schema==="heptatorch.mse-scalar-view44.public-checker-successor.v1"&&K.complete_files.length===1,"one original checker");
need(E.schema==="heptatorch.public.runtime.complete-terminal-event-readback-component.v1"&&E.canonical_parent_commit==="733e7584fff786672a54113f47311aba4a550fc0","exact component schema and production parent");
need(E.intended_production_path==="tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/tensors.py","exact runtime path");
need(E.before.blob_sha==="5d6cc8a6ac7b5b23e36173f5656c37974866fb8b"&&E.after.blob_sha==="49f9113ece098da52cabaa15c5c8dd61de3b093d","exact R9 and repaired runtime");
need(exact(E.complete_before,E.before)&&exact(E.complete_after,E.after),"both complete component source identities");
need(E.unique_literal_edits.length===1,"one runtime edit only");
const e=E.unique_literal_edits[0];
need(e.before==='events = proof.pop("complete_request_events")'&&e.after==='events = proof["complete_request_events"]'&&e.count===1&&e.source_byte_offset===28923,"exact original producer line and position");
need(E.complete_before.split(e.before).length===2&&E.complete_after.split(e.after).length===2,"one forward and inverse literal");
need(E.complete_before.indexOf(e.before)===e.source_byte_offset,"fixed complete source literal offset");
need(E.complete_before.replace(e.before,e.after)===E.complete_after&&E.complete_after.replace(e.after,e.before)===E.complete_before,"complete runtime forward and inverse");
need(E.original_journal_bytes_and_history_validation_unchanged===true&&E.original_consumer_complete_object_equality_unchanged===true&&E.all_source_native_image_and_numerical_commands_unchanged===true,"original journal consumer and native invariants");
need(E.actual_CPython===false&&E.actual_native===false&&E.actual_Torch===false&&E.numeric_qualification===false,"candidate evidence remains source only");
const runtime=C.complete_files.filter(r=>r.role==="runtime");
need(runtime.length===1,"one runtime role");
const row=runtime[0];
need(row.method==="permute-functional-then-literal"&&row.after.complete_utf8===E.complete_before&&exact(row.after.complete_utf8,row.after),"whole actual R9 runtime in core");
const beforeRuntime=cp(row);
row.method="permute-functional-then-literal-then-owner-event-retention";
row.after={path:row.after.path,...id(E.complete_after),complete_utf8:E.complete_after};
row.owner_event_retention_component=cp(pins.event_component);
C.owner_event_retention_component=cp(pins.event_component);
C.owner_event_retention_parent_core=cp(pins.r9_core);
C.inputs.push({role:"owner_event_retention_component",...pins.event_component});
C.parent_original_checks=C0.checks;C.parent_original_complete_checks=cp(C0.complete_checks);
for(const a of C0.complete_files.filter(r=>r.role!=="runtime"))need(equal(a,C.complete_files.find(r=>r.role===a.role)),"complete unchanged core role "+a.role);
need(equal(row.before,beforeRuntime.before)&&equal(row.literal_edits,beforeRuntime.literal_edits)&&equal(row.functional_component,beforeRuntime.functional_component)&&equal(row.functional_after,beforeRuntime.functional_after),"all original six-function and five-identity derivations retained");
for(const key of ["source","source_population","probe_population","source_contract","native_contract","consumer_map","report_protocol","permute_profile","permute_profile_declaration","permute_runtime_component"])need(equal(C[key],C0[key]),"unchanged whole source/native declaration "+key);
const kr=K.complete_files[0],old=kr.after.complete_utf8;
need(kr.role==="checker"&&kr.method==="literal"&&kr.literal_edits.length===7,"exact seven-edit original checker derivation");
need(exact(old,L.before)&&exact(old,kr.after)&&L.before.blob_sha==="242630ab4992d6ee5734ff32310af71b23e6ed57","whole actual R9 checker");
need(L.schema==="heptatorch.public.owner-event-checker-literal-plan.v1"&&L.complete_edits.length===4,"exact four checker extensions");
function apply(raw,edits,inverse){
 for(const edit of inverse?[...edits].reverse():edits){const from=inverse?edit.after:edit.before,to=inverse?edit.before:edit.after;
  need(typeof from==="string"&&from.length>0&&typeof to==="string"&&edit.occurrences===1&&raw.split(from).length===2,"unique sequential checker "+(inverse?"inverse":"forward"));
  raw=raw.replace(from,to);}
 return raw;
}
const next=apply(old,L.complete_edits,false);
need(exact(next,L.after)&&L.after.blob_sha==="4fe792a5e26af729c02d1be38391ee2fcba84aed","exact complete extended checker");
need(apply(next,L.complete_edits,true)===old,"whole R9 checker inverse");
kr.literal_edits.push(...cp(L.complete_edits));
kr.after={path:kr.after.path,...id(next),complete_utf8:next};
need(kr.literal_edits.length===11&&apply(kr.before.complete_utf8,kr.literal_edits,false)===next,"all eleven checker edits from original scalar");
need(apply(next,kr.literal_edits,true)===kr.before.complete_utf8&&exact(kr.before.complete_utf8,kr.before),"whole original scalar checker inverse");
function functions(raw){const m=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)],out={};
 for(let i=0;i<m.length;i++){need(!Object.hasOwn(out,m[i][1]),"unique checker function");
  out[m[i][1]]=raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length);}
 return out;}
const F0=functions(old),F1=functions(next),correspondence=[];
need(Object.keys(F1).length===Object.keys(F0).length+1&&!Object.hasOwn(F0,"owner_event_retention_inverse")&&Object.hasOwn(F1,"owner_event_retention_inverse"),"exactly one new verification helper");
for(const name of Object.keys(F0)){need(Object.hasOwn(F1,name),"all old checker functions remain");
 const changed=F0[name]!==F1[name];need(changed===(name==="replay_view44_identity_successor"),"only replay function extended "+name);
 correspondence.push({name,changed,before:id(F0[name]),after:id(F1[name]),whole_unchanged:!changed});}
need(F0.permute_runtime_functional_inverse===F1.permute_runtime_functional_inverse,"whole original permutation inverse remains byte-identical");
K.parent_complete_function_correspondence=cp(K0.complete_function_correspondence);
K.complete_function_correspondence=correspondence;
K.added_function={name:"owner_event_retention_inverse",...id(F1.owner_event_retention_inverse),complete_utf8:F1.owner_event_retention_inverse};
K.owner_event_retention_component=cp(pins.event_component);
K.owner_event_retention_parent_checker=cp(pins.r9_checker);
K.owner_event_retention_checker_plan=cp(pins.checker_plan);
K.inputs.push({role:"owner_event_retention_component",...pins.event_component},{role:"owner_event_retention_checker_plan",...pins.checker_plan});
K.parent_original_checks=K0.checks;K.parent_original_complete_checks=cp(K0.complete_checks);
for(const item of [C,K]){need(item.actual_CPython===false&&item.actual_native===false&&item.actual_Torch===false&&item.qualification===false,"current declaration remains source only");}
const finalChecks=cp(checks);C.checks=checks.length;C.complete_checks=finalChecks;K.checks=checks.length;K.complete_checks=cp(finalChecks);
return{schema:"heptatorch.public.terminal-event-core-generation.v1",status:"SOURCE_ONLY_UNEXECUTED",inputs:cp(I.inputs),core:C,checker:K,
 runtime:{path:row.after.path,...id(E.complete_after)},checker_source:{path:kr.after.path,...id(next)},
 complete_runtime_derivation_before:beforeRuntime,complete_runtime_derivation_after:cp(row),
 actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false,checks:checks.length,complete_checks:checks};
}