async function replayView44CanonicalIdentityFix(I,readWhole,U,G){
"use strict";
const checks=[],seen=new Map(),observed=[];
const need=(ok,label)=>{if(!ok)throw Error("view44 canonical identity fix: "+label);checks.push(label);};
const J=x=>JSON.stringify(x,null,2)+"\n";
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
const pin=p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const ident=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
async function whole(p,role){
 need(p&&typeof p.path==="string"&&p.path[0]!=="/"&&!p.path.split("/").includes(".."),"physical relative role "+role);
 if(seen.has(p.blob_sha)){
  const raw=seen.get(p.blob_sha);need(eq(id(raw),ident(p)),"cached whole identity "+role);return raw;
 }
 const raw=await readWhole(pin(p));
 need(typeof raw==="string"&&eq(id(raw),ident(p)),"complete raw identity "+role);
 seen.set(p.blob_sha,raw);observed.push({role,...pin(p)});return raw;
}
need(I.schema==="heptatorch.mse-view44-canonical-identity-fix.replay-input.v1","fixed recipe schema");
need(I.before_ref==="a375aac656b46d61963e5279f89e0b099be7c804","actual immutable current before ref");
need(I.generators.core.blob_sha==="51ed97f01738798f2fb5a5a961878a0b086e4392"&&I.generators.contract.blob_sha==="dddb849795374cbb5f2e5f796a2f48cd173e1385","reuse two original full generators");
need(I.checker_component.blob_sha==="81e59d1e6ef9e3d136edcc9899e870fde1758d1f","unchanged checker component");
const coreProgram=await whole(I.generators.core,"core_generator"),contractProgram=await whole(I.generators.contract,"public_generator");
const coreInputs=[];
for(const p of I.core_inputs)coreInputs.push({...p,complete_utf8:await whole(p,"core_input:"+p.role)});
need(coreInputs.length===11&&new Set(coreInputs.map(p=>p.role)).size===11,"exact eleven physical core inputs");
const coreFn=new Function("return ("+coreProgram+");")();
const core=coreFn({schema:"heptatorch.mse-scalar-view44.public-core-input.v1",inputs:coreInputs},U,G);
const coreRaw=J(core);
need(eq(id(coreRaw),ident(I.expected_core)),"complete regenerated core identity");
need(coreRaw===await whole(I.expected_core,"expected_complete_core"),"complete regenerated core raw equality");
const byInput=Object.fromEntries(coreInputs.map(p=>[p.role,p]));
const checkerRaw=await whole(I.checker_component,"unchanged_complete_checker");
const contractInputs=[
 {...pin(byInput.parent_public),role:"parent_public",complete_utf8:byInput.parent_public.complete_utf8},
 {...pin(I.expected_core),role:"core_component",complete_utf8:coreRaw},
 {...pin(I.checker_component),role:"checker_component",complete_utf8:checkerRaw},
 {...pin(byInput.consumer_map),role:"consumer_map",complete_utf8:byInput.consumer_map.complete_utf8},
 {...pin(byInput.new_source),role:"source_contract",complete_utf8:byInput.new_source.complete_utf8}
];
const contractFn=new Function("return ("+contractProgram+");")();
const result=contractFn({schema:"heptatorch.mse-scalar-view44.public-contract-input.v1",inputs:contractInputs},U,G);
const resultRaw=J(result);
need(eq(id(resultRaw),I.expected_complete_contract_return),"whole generated public-return identity, without duplicate publication");
const produced=new Map(core.complete_files.map(x=>[x.after.path,{role:x.role,raw:x.after.complete_utf8,pin:pin(x.after)}]));
produced.set(I.expected_core.path,{role:"core_component",raw:coreRaw,pin:pin(I.expected_core)});
for(const row of result.complete_output_files){
 need(!produced.has(row.path),"unique generated path "+row.path);
 produced.set(row.path,{role:row.role,raw:row.complete_utf8,pin:pin(row)});
}
const oldPraw=await whole(I.before_public,"actual_current_public");
const oldP=JSON.parse(oldPraw);
need(I.before_public.blob_sha==="7ef88abb6309978cd3a88e13eb87e4f706db3817","whole actual current public beforeimage");
const oldCoreRaw=await whole(I.before_core,"actual_current_core_component"),oldCore=JSON.parse(oldCoreRaw);
need(I.before_core.blob_sha==="25ae54ded4069bd02737d94fb40206cf183255b0","whole actual current core proof beforeimage");
need(oldCore.complete_files.length===7&&core.complete_files.length===7,"same seven core roles");
const oldByRole=Object.fromEntries(oldCore.complete_files.map(x=>[x.role,x]));
for(const row of core.complete_files){
 const old=oldByRole[row.role];
 need(old&&old.before.complete_utf8===row.before.complete_utf8&&eq(pin(old.before),pin(row.before)),"same whole original scalar ancestor "+row.role);
 need(old.after.path===row.after.path,"same canonical core path "+row.role);
}
const newPentry=produced.get(I.before_public.path),newP=JSON.parse(newPentry.raw);
need(eq(newPentry.pin,result.public_contract),"actual new public body");
need(newP.schema===oldP.schema&&newP.status===oldP.status&&newP.runtime_source_profile===oldP.runtime_source_profile,"same public schemas/status/profile");
need(core.source_population.core_functions===4005&&core.source_population.objects===64,"unchanged core/object populations");
need(eq(newP.current_SOURCE_interface.checker,oldP.current_SOURCE_interface.checker),"whole public checker unchanged");
need(eq(newP.view44_original_afterimages,oldP.view44_original_afterimages),"no additional history layer or changed scalar aliases");
const preserved=["preserved_parent_obligations","new_reductions_population","activation","qualification","scope","public_identity_successor","R2_original_afterimages","loan_identity_successor","loan_original_afterimages","scalar_identity_successor","scalar_original_afterimages","scalar_runtime_component"];
for(const key of preserved)need(eq(newP[key],oldP[key]),"whole original obligation unchanged "+key);
need(newP.native_execution_enabled===false&&newP.actual_native_qualification===null&&newP.actual_Torch_qualification===null&&newP.old_image_qualification_transferred===false,"no qualification transfer");
need(!Object.hasOwn(newP.production_files,newP.native_contract.path)&&!Object.hasOwn(newP.basis_files,newP.native_contract.path),"active canonical native contract excluded from SOURCE maps");
const changed=[],lineEdits=[];
need(Array.isArray(I.changed_paths)&&new Set(I.changed_paths.map(x=>x.after.path)).size===I.changed_paths.length,"unique final changed-path roster");
for(const row of I.changed_paths){
 const value=produced.get(row.after.path);
 need(value&&eq(value.pin,row.after)&&value.raw===await whole(row.after,"after:"+row.role),"complete new published body "+row.role);
 const before=await whole(row.before,"before:"+row.role);
 need(row.before.path===row.after.path&&before!==value.raw,"actual same-path changed body "+row.role);
 if(oldByRole[row.role])need(before===oldByRole[row.role].after.complete_utf8,"actual current core beforeimage "+row.role);
 if(row.role==="public_contract")need(before===oldPraw,"actual current public beforeimage");
 if(row.role==="core_component")need(before===oldCoreRaw,"actual current derivation beforeimage");
 if(row.after.path.endsWith(".py")){
  const a=before.split("\n"),b=value.raw.split("\n");
  need(a.length===b.length,"identity-only Python line population "+row.role);
  const edits=[];
  for(let i=0;i<a.length;i++)if(a[i]!==b[i])edits.push({line:i+1,before:a[i],after:b[i]});
  const forward=[...a];for(const e of edits){need(forward[e.line-1]===e.before,"whole-line forward "+row.role);forward[e.line-1]=e.after;}
  need(forward.join("\n")===value.raw,"complete Python forward "+row.role);
  const reverse=[...b];for(const e of [...edits].reverse()){need(reverse[e.line-1]===e.after,"whole-line inverse "+row.role);reverse[e.line-1]=e.before;}
  need(reverse.join("\n")===before,"complete Python inverse "+row.role);
  lineEdits.push({role:row.role,before:row.before,after:row.after,edits});
 }
 changed.push({role:row.role,before:row.before,after:row.after});
}
const changedSet=new Set(changed.map(x=>x.after.path));
for(const row of core.complete_files)need(changedSet.has(row.after.path)||row.after.complete_utf8===oldByRole[row.role].after.complete_utf8,"all core differences recorded");
need(changedSet.has(I.before_public.path)&&changedSet.has(I.expected_core.path)&&changedSet.has(result.identity_successor.path),"all new declaration/proof paths recorded");
const unchanged=[];
for(const row of result.complete_output_files.filter(x=>x.role.startsWith("historical_"))){
 const matches=row.role==="historical_public"?oldP.source_parents.original_scalar_broadcast_public:Object.values(oldP.view44_original_afterimages).map(x=>x.physical).find(x=>x.path===row.path);
 need(matches&&eq(pin(row),matches)&&!changedSet.has(row.path),"unchanged historical physical alias "+row.role);
 unchanged.push(pin(row));
}
need(unchanged.length===9,"all nine historical aliases unchanged and omitted");
const installed=Object.entries(newP.installed_package).filter(([name,p])=>eq(p,oldP.installed_package[name]));
need(Object.keys(newP.installed_package).length===23&&installed.length===17,"same 23 members, 17 original bodies unchanged");
const beforeManifest=JSON.parse(await whole(I.before_identity_successor,"actual_current_identity_successor"));
const afterManifest=JSON.parse(produced.get(result.identity_successor.path).raw);
need(eq(beforeManifest.parent_public_contract,afterManifest.parent_public_contract)&&eq(beforeManifest.complete_original_afterimages,afterManifest.complete_original_afterimages)&&eq(beforeManifest.checker_component,afterManifest.checker_component),"same exact identity/history structure");
return{
 schema:"heptatorch.mse-view44-canonical-identity-fix.finite-replay.v1",
 status:"SOURCE_ONLY_COMPLETE_GENERATION_AND_CURRENT_BEFOREIMAGE_MATCH",
 before_ref:I.before_ref,checks:checks.length,complete_checks:checks,
 original_generators:I.generators,complete_input_reads:observed,
 regenerated_core:I.expected_core,complete_generated_contract_return:I.expected_complete_contract_return,
 changed_production:changed,complete_python_identity_edits:lineEdits,
 unchanged_checker:newP.current_SOURCE_interface.checker,unchanged_historical_aliases:unchanged,
 unchanged_installed_members:installed.map(([role,p])=>({role,...p})),
 public_contract:result.public_contract,identity_successor:result.identity_successor,
 source_contract:newP.source_contract,native_template:newP.native_template,
 source:newP.candidate_source,main:newP.source_population,probe:newP.qualification_only_counts,
 numerical_methods_changed:false,history_layer_added:false,
 actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false,ref_write:false
};
}