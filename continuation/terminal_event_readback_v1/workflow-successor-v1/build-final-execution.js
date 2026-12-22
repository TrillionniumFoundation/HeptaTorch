function buildPermuteFixed27Execution(I,B,H){
"use strict";
const F={"before":{"path":"tools/public_tensor_f64_view_numerics_v1/execution.json","blob_sha":"066c550a08d7720e19645a6a912e98ee72cab80f","bytes":6702,"sha256":"27e74a39de90e1c2abe844029dffa4d338462e374c93929da1282782f685240b"},"source":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","blob_sha":"7f8e2e77406cd0925cc71ea0693cbb59f61d9331","bytes":249213,"sha256":"47b011ef46c7a6a9811d0d373b8715dec0acd4701d1fa70c19a13266667825f5"},"snapshot":{"commit":"1ebef4628e0cc59b9d06803c79077cc79edc4188","tree":"3066307b75dedd0e2131e470cb7dca6aae06e018","parent":"a3e88128f2cc0e6d618b337997c08f779e798d29"},"basis":{"diagnostic":{"path":"tests/public_tensor_permute_native_v1/diagnostic.py","blob_sha":"ec4f1387d2146b428ff4e43f4f9fff87b0ed22b8","bytes":103276,"sha256":"829cf1fd09376a921ec826fdc274ff50aab67e76d8383602eb21da0024682bcf"},"reference_profile":{"path":"tests/public_tensor_permute_native_v1/reference_profile.py","blob_sha":"178a9d03d5d36722298d5c54aae029a4ae51556e","bytes":5750,"sha256":"3c384f090826a0f6b26d2485112f384bbd9387063a3b7183ff5ffe4c16332f51"},"population":{"path":"tests/public_tensor_permute_native_v1/case-plan.json","blob_sha":"0331ce37c9771e7ed0e8114c33f13d624578c44e","bytes":59730,"sha256":"d0256297db5d9fa50a2f69850c53c2b50705c8077f0d3adee9fcbbd9731b3991"},"layout_reader":{"path":"tests/public_tensor_permute_native_v1/layout_window_binding.py","blob_sha":"824b380c9c07e47bfb23a0fbd2c71f46b49aeb85","bytes":10433,"sha256":"3989c2a4ad7c670dd0e2c0ee85506aba3104e321996f39cc1b06fe64e576767a"},"permute_component":{"path":"continuation/f64_permute_v1/r8-source-rebase-v1/rebased-function-component.json","blob_sha":"7ae3ccb310372dc6c1bd2b383052c59956ff43d9","bytes":81427,"sha256":"7d7d1a0a81ab81a6702605c930163cc8603189759e4462f4e504b51196613d07"}},"production":{"worker":{"path":"tests/public_tensor_permute_native_v1/permute_worker.py","blob_sha":"c14943a9ee550ee9edc3f27c08778e9020527e28","bytes":28036,"sha256":"3daf5ac3efd952a81a6bd7578d6ade95c75ab9e74a1bac519471dbfab9b85cfd"},"supervisor":{"path":"tests/public_tensor_permute_native_v1/permute_run.py","blob_sha":"6f5e82d18f35ed3e7a512b827bd2bf9a17c2ea06","bytes":43814,"sha256":"bda4ef04934f7953c176e94ef739e3a8c94f5b3a73360d750e3ee5b78fb0519c"}},"counts":{"reference_cases":27,"native_per_cold":27,"comparisons":54,"processes":3,"permute_calls_per_cold":30,"as_strided_calls_per_cold":4,"clone_calls_per_cold":1,"backward_calls_per_cold":19,"retain_calls_per_cold":24,"mutations_per_cold":1,"expected_refusals_per_cold":5}},checks=[];
function need(v,name){if(!v)throw Error(name);checks.push({name,passed:true,classification:"SOURCE_DECLARATION_BINDING"});}
function sorted(v){if(Array.isArray(v))return v.map(sorted);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])]));return v;}
function eq(a,b){return JSON.stringify(sorted(a))===JSON.stringify(sorted(b));}
function three(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function pinOnly(p){return {path:p.path,...three(p)};}
const roles=["before_view","source","native","template","public","scalar","public_runtime","public_spec","component","diagnostic","reference_profile","population","layout_reader","worker","supervisor","unit41","unit54","unit55"];
need(I.schema==="heptatorch.permute.fixed27.final-execution-input.v1","exact final execution builder input");
need(eq(I.source_snapshot,F.snapshot),"only the actual independently read SOURCE snapshot");
need(eq(Object.keys(I.inputs).sort(),[...roles].sort())&&eq(Object.keys(B).sort(),[...roles].sort()),"all18 complete physical input roles");
for(const role of roles){
 const p=I.inputs[role];
 need(p&&Object.keys(p).sort().join("|")==="blob_sha|bytes|path|sha256"&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").includes("..")&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>0,"complete physical input pin "+role);
 need(eq(H.identity(B[role]),three(p)),"whole source input identity "+role);
}
need(eq(I.inputs.before_view,F.before),"exact immutable original R8 view declaration");
need(eq(I.inputs.source,F.source),"exact fully composed and published permute SOURCE contract");
for(const [role,p]of Object.entries(F.basis))need(eq(I.inputs[role==="permute_component"?"component":role],p),"exact authored executable basis "+role);
for(const role of ["worker","supervisor"])need(eq(I.inputs[role],F.production[role]),"exact complete published execution source "+role);
const old=JSON.parse(B.before_view),P=JSON.parse(B.public),E=JSON.parse(B.scalar),S=JSON.parse(B.source),N=JSON.parse(B.native),Spec=JSON.parse(B.public_spec),component=JSON.parse(B.component),plan=JSON.parse(B.population);
need(old.schema==="heptatorch.f64-view.nonzero-five.execution-source.v1"&&old.process_seconds===600,"original fixed-custody declaration basis");
need(I.inputs.public.path==="tools/public_tensor_training_f64_mse_reductions_v1/contract.json"&&I.inputs.scalar.path==="tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json","canonical actual public and scalar parent declarations");
need(eq(P.source_contract,I.inputs.source)&&eq(P.native_contract,I.inputs.native),"whole actual public source/native contracts");
need(eq(P.candidate_source,S.source)&&eq(N.candidate_source,S.source)&&eq(E.candidate_source,S.source),"same actual full source byte/SHA pair in P/N/scalar");
need(eq(N.source_contract,I.inputs.source)&&N.native_execution_enabled===false&&S.native_execution_enabled===false,"native template points to exact all64 SOURCE without granting execution");
need(S.complete_units.length===64&&eq(S.permute_component,I.inputs.component),"all64 unit population and exact six-body component");
need(eq(E.public_installation_contract,I.inputs.public)&&eq(E.native_contract,I.inputs.native),"whole actual scalar parent binds P and N");
need(eq(E.runtime_profile,P.f64_mse_scalar_broadcast)&&eq(E.runtime_profile,Spec.f64_mse_scalar_broadcast),"whole scalar arithmetic profile preserved in E/P/Spec");
need(eq(E.basis_files.observer_contract,old.observers_contract),"all original low-level observer sources stay fixed");
need(eq(P.runtime_source,I.inputs.public_runtime)&&eq(P.installed_package["heptatorch/tensors.py"],I.inputs.public_runtime)&&eq(P.production_files[I.inputs.public_runtime.path],I.inputs.public_runtime),"actual complete public Runtime installed and declared");
need(eq(P.installed_package["heptatorch/profiles/training-source-spec.json"],I.inputs.public_spec)&&eq(P.production_files[I.inputs.public_spec.path],I.inputs.public_spec),"actual complete Spec installed and declared");
need(eq(P.native_template,I.inputs.template)&&eq(P.installed_package["heptatorch/profiles/training-native-source-contract.json"],I.inputs.template)&&eq(P.production_files[I.inputs.template.path],I.inputs.template),"same immutable installed native template");
need(B.native===B.template&&eq(three(I.inputs.native),three(I.inputs.template))&&I.inputs.native.path!==I.inputs.template.path,"canonical native and immutable installed template are whole identical bodies at distinct paths");
need(Spec.source_only===true&&eq(Spec.source,S.source)&&eq(Spec.native_contract_template,{path:"profiles/training-native-source-contract.json",identity:{bytes:I.inputs.template.bytes,sha256:I.inputs.template.sha256}}),"actual whole Spec binds source and exact native template");
const basis={...F.basis,permute_source_contract:I.inputs.source,permute_unit41:I.inputs.unit41,permute_unit54:I.inputs.unit54,permute_unit55:I.inputs.unit55,native_template:I.inputs.template,public_runtime:I.inputs.public_runtime,public_spec:I.inputs.public_spec};
for(const n of [41,54,55]){const p=I.inputs["unit"+n];need(S.complete_units.filter(x=>eq(pinOnly(x),p)).length===1,"actual whole unit belongs uniquely to published all64 source "+n);}
need(component.schema==="heptatorch.native-permute.complete-function-component.v1"&&component.public_opcode===116&&component.complete_additions.length===0,"frozen original six-body116 component");
const names=["f64permview_source_v1","f64permview_valid_v1","f64permview_relation_v1","f64permview_accumulate_v1","sd_permute_tensor","to_command"];
need(eq(component.complete_replacements.map(x=>x.name),names),"all six whole authored functions");
const spans=component.complete_replacements.map(r=>{
 const role=r.placement.role,unit=B[role],body=r.complete_after;
 need(typeof unit==="string"&&unit.split(body).length===2,"one complete after body in actual current unit "+r.name);
 need(eq(H.identity(body),r.after),"all three whole after-function identities "+r.name);
 const at=unit.indexOf(body),start=H.identity(unit.slice(0,at)).bytes,end=start+H.identity(body).bytes;
 need(unit.split("\n").filter(line=>line.startsWith("fn "+r.name+"(")).length===1,"one complete current function declaration "+r.name);
 return {name:r.name,unit_role:"permute_"+role,start,end,whole_body:r.after};
});
need(plan.cases.length===27&&eq(plan.population,{cases:27,successful_cases:22,expected_local_refusals:5,reference_collectors:1,native_cold_collectors:2,planned_cross_execution_case_comparisons:54}),"complete unchanged27 plan population");
const edits={schema:"heptatorch.permute.fixed27.execution-source.v1",public_installation_contract:I.inputs.public,parent_scalar_execution:I.inputs.scalar,source_publication_commit:F.snapshot.commit,candidate_source:S.source,native_contract:I.inputs.native,runtime_profile:E.runtime_profile,counts:F.counts,production_files:F.production,basis_files:basis};
const D={};
for(const key of Object.keys(old)){
 if(key==="actual_view_body")D.actual_permute_bodies=spans;
 else D[key]=Object.prototype.hasOwnProperty.call(edits,key)?edits[key]:old[key];
 if(key==="runtime_profile")D.permute_profile=S.permute_profile;
}
need(Object.keys(D.basis_files).length===12&&eq(D.basis_files,F.basis)===false,"all12 final exact executable basis roles joined");
for(const key of ["numeric_qualified","full_PyTorch_qualified","included_in_core61","old_populations_replaced","old_image_qualification_transferred","actual_CPython","actual_native","actual_Torch"])need(D[key]===false,"no inherited or fabricated qualification "+key);
need(D.process_seconds===600&&eq(D.terminal_statuses,old.terminal_statuses)&&eq(D.preserved_populations,old.preserved_populations),"all original process limits and independent-population interpretation preserved");
const expectedKeys=Object.keys(old).flatMap(k=>k==="actual_view_body"?["actual_permute_bodies"]:k==="runtime_profile"?["runtime_profile","permute_profile"]:[k]);
need(eq(Object.keys(D),expectedKeys),"only the declared schema/map/span/profile successor fields exist");
const inverse={};
for(const key of Object.keys(old)){
 const currentKey=key==="actual_view_body"?"actual_permute_bodies":key;
 if(key==="actual_view_body"){need(eq(D[currentKey],spans),"complete span inverse before");inverse[key]=old[key];}
 else if(Object.prototype.hasOwnProperty.call(edits,key)){need(eq(D[key],edits[key]),"complete declaration field inverse "+key);inverse[key]=old[key];}
 else inverse[key]=D[key];
}
need(eq(D.permute_profile,S.permute_profile),"entire new source-owned permute profile");
const beforeRaw=JSON.stringify(inverse,null,2)+"\n";
need(beforeRaw===B.before_view,"whole original view declaration restored exactly");
const content=JSON.stringify(D,null,2)+"\n",output={path:"tools/public_tensor_permute_native_v1/execution.json",...H.identity(content),content};
return {schema:"heptatorch.permute.fixed27.final-execution-return.v1",status:"SOURCE_ONLY_FINAL_ACTUAL_IMAGE_BINDING_COMPLETE_NATIVE_EXECUTION_PENDING",inputs:I,output,complete_declaration:D,complete_inverse:{...H.identity(beforeRaw),content:beforeRaw},complete_top_level_edits:Object.entries(edits).map(([key,after])=>({key,before:old[key],after})),complete_span_replacement:{before:old.actual_view_body,after:spans},whole_new_profile:S.permute_profile,checks,check_count:checks.length,actual_CPython:false,actual_native:false,actual_Torch:false,numeric_qualification:false,refs_written:false};
}