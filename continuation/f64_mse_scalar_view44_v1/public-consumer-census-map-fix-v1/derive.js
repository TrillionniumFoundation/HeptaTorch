async function derivePublicConsumerCensusR3(I,read,capture){
"use strict";
const J=v=>JSON.stringify(v,null,2)+"\n",cp=v=>JSON.parse(JSON.stringify(v));
const checks=[],need=(ok,label)=>{if(!ok)throw Error("public map R3: "+label);checks.push(label);};
need(I.schema==="heptatorch.view44.public-consumer-census-map-input.v1","fixed input schema");
need(typeof read==="function"&&typeof capture==="function","whole read and precomparison capture callbacks");
const raws={},pins={};
for(const p of I.inputs){
 need(typeof p.role==="string"&&!Object.hasOwn(raws,p.role),"unique whole input role");
 const raw=await read(p);await capture("whole_input/"+p.role,raw);raws[p.role]=raw;pins[p.role]={path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};
}
const H=(0,eval)("("+raws.identity+")")();
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=raw=>H.identity(raw),pin=(path,raw)=>({path,...id(raw)});
for(const p of I.inputs)need(same(id(raws[p.role]),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"complete three-identity input "+p.role);
need(I.source_publication_commit==="b11e8d39617f984c315b982740a847a0bcb55af1","existing real source publication retained");
need(pins.current_public.blob_sha==="efd5cf88e28829e9deb44bcbd947b4dac9e65f5c"&&pins.current_core.blob_sha==="dc2b2fcb39a375abd97b61fe5270e4dd6362caed","actual current whole beforeimages");
need(pins.old_map.blob_sha==="dadefd621669e7055eb8e72abb04057b4bfb9d23"&&pins.new_map.blob_sha==="f1b795e8c987db4a3337b5067ad4d008ddffc60a","exact before/after consumer map");
need(pins.current_checker.blob_sha==="3bd8408c2e2940f9b4c6fe031fdcdc4b04f2e7ac","unchanged actual Python checker");
const U={identity:r=>{const p=id(r);return {bytes:p.bytes,sha256:p.sha256};}},G=r=>id(r).blob_sha;
const coreFn=(0,eval)("("+raws.core_generator+")"),contractFn=(0,eval)("("+raws.contract_generator+")");
const C0=JSON.parse(raws.current_core),P0=JSON.parse(raws.current_public),F0=JSON.parse(raws.current_manifest),M0=JSON.parse(raws.old_map),M1=JSON.parse(raws.new_map);
const plainPin=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
need(same(C0.consumer_map,pins.old_map)&&same(P0.source_native_consumer_map,pins.old_map),"current core/public bind complete old map");
need(same(M1.source_contract,M0.source_contract)&&same(M1.native_contract,M0.native_contract)&&same(M1.source,M0.source),"source/native/source identity unchanged");
need(same(M1.source_contract,pins.source)&&same(M1.native_contract,pins.native),"whole actual S/N bindings unchanged");
const changedMap=Object.keys(M1).filter(k=>!Object.hasOwn(M0,k)||!same(M0[k],M1[k]));
need(same(changedMap,["consumer_checker","canonical_before_after_bindings","consumer_inverse_census_correction"]),"only declared consumer/map correction fields");
need(Object.keys(M0).every(k=>Object.hasOwn(M1,k)),"no source/native map fields removed");
need(same(M0.consumer_checker,pins.old_consumer)&&same(M1.consumer_checker,pins.new_consumer),"complete consumer before/after binds");
const oldLine="replacements=6,additions=0,exact_edits=10,unchanged_body_moves=1";
const newLine="replacements=8,additions=0,exact_edits=12,unchanged_body_moves=1";
need(raws.old_consumer.split(oldLine).length===2,"one original inverse-census expression");
need(raws.old_consumer.replace(oldLine,newLine)===raws.new_consumer,"whole sole consumer expression correction");
need(raws.new_consumer.replace(newLine,oldLine)===raws.old_consumer,"whole consumer expression inverse");
need(same(M1.consumer_inverse_census_correction.complete_actual_census,{replacements:8,additions:0,exact_edits:12,unchanged_body_moves:1}),"actual cumulative census retained");
need(M1.consumer_inverse_census_correction.source_and_native_contracts_unchanged===true&&M1.consumer_inverse_census_correction.qualification_granted===false,"correction grants no qualification");
const R={parent_public:raws.parent_public,new_native:raws.native,new_source:raws.source,consumer_map:raws.old_map};
for(const row of C0.complete_files)R["parent_"+row.role]=row.before.complete_utf8;
const coreInput0={schema:"heptatorch.mse-scalar-view44.public-core-input.v1",inputs:C0.inputs.map(p=>({...p,complete_utf8:R[p.role]}))};
const core0=coreFn(coreInput0,U,G),coreRaw0=J(core0);await capture("baseline_core_original_return",coreRaw0);
need(coreRaw0===raws.current_core,"original generator reproduces entire current core proof");
const contractInput=(coreRaw,mapRaw)=>({schema:"heptatorch.mse-scalar-view44.public-contract-input.v1",inputs:[
 {role:"parent_public",...C0.parent_public,complete_utf8:raws.parent_public},
 {role:"core_component",...pin(F0.core_component.path,coreRaw),complete_utf8:coreRaw},
 {role:"checker_component",...F0.checker_component,complete_utf8:raws.checker_component},
 {role:"consumer_map",...pin(C0.consumer_map.path,mapRaw),complete_utf8:mapRaw},
 {role:"source_contract",...C0.source_contract,complete_utf8:raws.source}
]});
const contract0=contractFn(contractInput(coreRaw0,raws.old_map),U,G),contractRaw0=J(contract0);await capture("baseline_contract_original_return",contractRaw0);
need(contract0.complete_output_files.find(r=>r.role==="public_contract").complete_utf8===raws.current_public,"original generator reproduces current entire public contract");
need(contract0.complete_output_files.find(r=>r.role==="identity_successor").complete_utf8===raws.current_manifest,"original generator reproduces current entire identity manifest");
const coreInput1=cp(coreInput0),mi=coreInput1.inputs.findIndex(p=>p.role==="consumer_map");
coreInput1.inputs[mi]={role:"consumer_map",...pins.new_map,complete_utf8:raws.new_map};
const core1=coreFn(coreInput1,U,G),coreRaw1=J(core1);await capture("successor_core_original_return",coreRaw1);
const contract1=contractFn(contractInput(coreRaw1,raws.new_map),U,G),contractRaw1=J(contract1);await capture("successor_contract_original_return",contractRaw1);
const F1row=contract1.complete_output_files.find(r=>r.role==="identity_successor"),P1row=contract1.complete_output_files.find(r=>r.role==="public_contract");
const P1=JSON.parse(P1row.complete_utf8),F1=JSON.parse(F1row.complete_utf8);
need(same(core1.complete_files.map(r=>r.role),C0.complete_files.map(r=>r.role)),"same seven complete core roles in original order");
const changedRoles=core1.complete_files.filter((r,i)=>r.after.complete_utf8!==C0.complete_files[i].after.complete_utf8).map(r=>r.role);
need(same(changedRoles,["spec","runtime","pending"]),"only three core identity afterimages change");
const r0=Object.fromEntries(C0.complete_files.map(r=>[r.role,r])),r1=Object.fromEntries(core1.complete_files.map(r=>[r.role,r]));
for(const role of Object.keys(r0)){
 need(same(r0[role].before,r1[role].before),"original complete scalar beforeimage unchanged "+role);
 if(!changedRoles.includes(role))need(same(r0[role],r1[role]),"whole untouched core body and inverse "+role);
}
const S0=JSON.parse(r0.spec.after.complete_utf8),S1=JSON.parse(r1.spec.after.complete_utf8),normalizedSpec=cp(S1);
normalizedSpec.complete_lowlevel_interface=S0.complete_lowlevel_interface;normalizedSpec.publication.view44_SOURCE.complete_interface=S0.publication.view44_SOURCE.complete_interface;
need(J(normalizedSpec)===r0.spec.after.complete_utf8,"Spec exactly two complete-map field replacements");
need(same(S1.complete_lowlevel_interface,pins.new_map)&&same(S1.publication.view44_SOURCE.complete_interface,pins.new_map),"both Spec complete map bindings exact");
const specPair=p=>({bytes:p.bytes,sha256:p.sha256});
const specLine0="_SPEC = "+JSON.stringify(specPair(r0.spec.after)),specLine1="_SPEC = "+JSON.stringify(specPair(r1.spec.after));
need(r0.runtime.after.complete_utf8.split(specLine0).length===2&&r0.runtime.after.complete_utf8.replace(specLine0,specLine1)===r1.runtime.after.complete_utf8,"Runtime only exact _SPEC line changes");
const pending=JSON.parse(r1.pending.after.complete_utf8);
need(same(pending.spec,specPair(r1.spec.after))&&pending.activation===null&&pending.native===null,"pending Spec agrees and activation remains null");
pending.spec=JSON.parse(r0.pending.after.complete_utf8).spec;
need(J(pending)===r0.pending.after.complete_utf8,"pending only Spec identity inverse");
for(const k of ["candidate_source","source_contract","native_contract","native_template","source_population","qualification_only_counts","packing_strategy","scope","preserved_parent_obligations","new_reductions_population","original_dtype","f64_mse_mean","f64_mse_reductions","f64_mse_scalar_broadcast","activation","qualification","R2_original_afterimages","loan_original_afterimages","scalar_original_afterimages","view44_original_afterimages","source_parents"])
 need(same(P0[k],P1[k]),"complete current public obligation retained "+k);
const changedPublic=Object.keys(P1).filter(k=>!same(P0[k],P1[k]));
need(same(changedPublic,["source_native_consumer_map","runtime_source","installed_package","production_files","basis_files","current_SOURCE_interface","view44_identity_successor"]),"only seven public identity-bearing fields change");
need(!Object.hasOwn(P1.production_files,P1.native_contract.path)&&!Object.hasOwn(P1.basis_files,P1.native_contract.path),"active canonical native contract excluded from immutable source");
need(same(F0.complete_original_afterimages,F1.complete_original_afterimages)&&same(F0.parent_public_contract,F1.parent_public_contract)&&same(F0.checker_component,F1.checker_component),"complete unchanged historical alias and checker layer");
need(core0.checks===149&&core1.checks===149&&contract0.checks===95&&contract1.checks===95,"original generator check counts preserved");
const changedFiles=[
 ...changedRoles.map(role=>({role,path:r1[role].after.path,before:plainPin(r0[role].after),after:plainPin(r1[role].after),raw:r1[role].after.complete_utf8,before_raw:r0[role].after.complete_utf8})),
 {role:"core",path:F1.core_component.path,before:plainPin(F0.core_component),after:plainPin(F1.core_component),raw:coreRaw1,before_raw:raws.current_core},
 {role:"identity_successor",path:P1.view44_identity_successor.path,before:plainPin(P0.view44_identity_successor),after:plainPin(P1.view44_identity_successor),raw:F1row.complete_utf8,before_raw:raws.current_manifest},
 {role:"public_contract",path:pins.current_public.path,before:pins.current_public,after:plainPin(P1row),raw:P1row.complete_utf8,before_raw:raws.current_public}
];
const swaps=[];
function add(a,b){if(a!==b&&!swaps.some(x=>x.before===a))swaps.push({before:a,after:b});}
for(const [a,b] of [[pins.old_map,pins.new_map],...changedFiles.map(r=>[r.before,r.after])]){
 add(a.blob_sha,b.blob_sha);add(a.sha256,b.sha256);
 if(a.bytes!==b.bytes){add('"bytes": '+a.bytes,'"bytes": '+b.bytes);add('\\"bytes\\": '+a.bytes,'\\"bytes\\": '+b.bytes);}
}
const inverseRows=[];
for(const r of changedFiles){
 let forward=r.before_raw;const edits=[];
 for(const e of swaps){const occurrences=forward.split(e.before).length-1;if(occurrences){edits.push({...e,occurrences});forward=forward.split(e.before).join(e.after);}}
 need(forward===r.raw,"entire current-to-successor literal forward "+r.role);
 let inverse=r.raw;
 for(const e of [...edits].reverse()){need(inverse.split(e.after).length-1===e.occurrences,"exact reverse cardinality "+r.role);inverse=inverse.split(e.after).join(e.before);}
 need(inverse===r.before_raw,"entire successor-to-current literal inverse "+r.role);
 inverseRows.push({role:r.role,before:r.before,after:r.after,literal_edits:edits});
 await capture("production/"+r.role,r.raw);
}
const unchangedInstalled=Object.entries(P1.installed_package).filter(([name,p])=>same(P0.installed_package[name],p));
need(Object.keys(P1.installed_package).length===23&&unchangedInstalled.length===20,"twenty whole current installed members unchanged");
const prefix=I.output_prefix;
need(prefix==="continuation/f64_mse_scalar_view44_v1/public-consumer-census-map-fix-v1","bounded evidence namespace");
const productionRoster={schema:"heptatorch.public-map-only.changed-production-roster.v1",status:"SOURCE_ONLY",canonical_before_ref:I.canonical_before_ref,source_publication_commit:I.source_publication_commit,source_and_native_unchanged:true,files:changedFiles.map(r=>({role:r.role,...r.after,before:r.before})),unchanged_checker:pins.current_checker,unchanged_complete_current_installed:unchangedInstalled.map(([name,p])=>({name,...p})),no_new_history_layer:true,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false};
const rosterRaw=J(productionRoster),rosterPin=pin(prefix+"/changed-production-roster.json",rosterRaw);
await capture("production_roster",rosterRaw);
const interface0=JSON.parse(raws.current_interface),interface1=cp(interface0);
interface1.canonical_before_ref=I.canonical_before_ref;
interface1.public_contract=plainPin(P1row);interface1.spec=plainPin(r1.spec.after);interface1.runtime=plainPin(r1.runtime.after);interface1.pending_profile=plainPin(r1.pending.after);
interface1.lowlevel_consumer_map=pins.new_map;interface1.public_source_interface=cp(P1.current_SOURCE_interface);
interface1.production_roster=rosterPin;interface1.core_component=F1.core_component;interface1.identity_successor=P1.view44_identity_successor;
interface1.source_publication=I.source_publication_commit;
interface1.downstream_execution_metadata_owner="Root; rebind exact public identities to the unchanged existing source publication.";
const interfaceRaw=J(interface1),interfacePin=pin(prefix+"/consumer-interface.json",interfaceRaw);
await capture("consumer_interface",interfaceRaw);
const inverse={schema:"heptatorch.public-map-only.complete-current-literal-inverse.v1",classification:"SOURCE_ONLY_COMPLETE_WHOLE_TEXT",baseline_core_generated_exact:true,baseline_public_generated_exact:true,whole_source_inputs:cp(pins),complete_files:inverseRows,source_and_native_unchanged:true,Runtime_only_SPEC_changed:true,checker_unchanged:pins.current_checker,original_core_generators:[pins.core_generator,pins.contract_generator],source_publication_commit:I.source_publication_commit,all_original_gates_unchanged:true,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false};
const inverseRaw=J(inverse),inversePin=pin(prefix+"/complete-current-identity-inverse.json",inverseRaw);await capture("complete_inverse",inverseRaw);
return {schema:"heptatorch.public-map-only.complete-source-replay.v1",status:"PASS_FINITE_COMPLETE_SOURCE_IDENTITY_SUCCESSOR_ONLY",inputs:I.inputs.map(p=>({role:p.role,...plainPin(p)})),source_publication_commit:I.source_publication_commit,original_generator_checks:{baseline_core:core0.checks,baseline_contract:contract0.checks,successor_core:core1.checks,successor_contract:contract1.checks},checks:checks.length,complete_checks:checks,complete_raw_returns:[
 {role:"baseline_core_original_return",...id(coreRaw0)},{role:"baseline_contract_original_return",...id(contractRaw0)},
 {role:"successor_core_original_return",...id(coreRaw1)},{role:"successor_contract_original_return",...id(contractRaw1)}
],production:changedFiles.map(r=>({role:r.role,...r.after,before:r.before})),changed_production_roster:rosterPin,consumer_interface:interfacePin,complete_current_inverse:inversePin,unchanged_checker:pins.current_checker,whole_unchanged_current_installed_members:20,installed_members:23,no_new_history_layer:true,Runtime_numerical_methods_changed:false,source_and_native_unchanged:true,all_original_populations_preserved:true,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false,ref_write:false};
}
