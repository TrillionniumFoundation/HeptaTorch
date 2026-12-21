function generateScalarPublicCore(I,U,G){
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error("scalar public core: "+label);checks.push(label);};
const J=v=>JSON.stringify(v,null,2)+"\n",cp=v=>JSON.parse(JSON.stringify(v));
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const pair=p=>({bytes:p.bytes,sha256:p.sha256}),ident=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
const py=v=>v===null?"None":v===true?"True":v===false?"False":Array.isArray(v)?"["+v.map(py).join(",")+"]":typeof v==="object"?"{"+Object.entries(v).map(([k,x])=>JSON.stringify(k)+":"+py(x)).join(",")+"}":JSON.stringify(v);
const fixed={
parent_public:"c955529404ce6ec23e3b4766edf8d018e9cd7c64",
parent_runtime:"0c0fc5bc40aedb3ba469d18a5f966703b66a45af",
parent_spec:"7bf4a19acd2486122d73393de07cb4839d4c87b0",
parent_pending:"f8a3b67c6218105a3e3b305763a549cfcd3746dc",
parent_admit:"a55b0ab1e3a8bb2000def14e4333be16ee14f7c5",
parent_backend:"0c4ad03590f13a72940bd44b4b56738cdf12ce5f",
parent_installer:"13b1dff387a7250ae0bad5752c9726fe117bb685",
parent_native_template:"dbcab5d611e616ff10ea56ff862af84310bd25b9",
functional_runtime:"8088bc71611771965fcf977a5ff23a793f5efda3",
functional_component:"97de037fbf8816bfec0e8a4935a0147ae64a8743",
scalar_function_component:"9329379d80b8899d6726ed50d34a4bbfa502b95a",
scalar_profile_template:"a60d6449149a59b7d7aea3b553a62812650ddeda"};
const roles=[...Object.keys(fixed),"new_native","new_source","consumer_map"];
need(I.schema==="heptatorch.mse-scalar-broadcast.public-core-input.v1","input schema");
need(Array.isArray(I.inputs)&&I.inputs.length===roles.length,"exact fifteen whole input roles");
const R={},pins={};
for(const row of I.inputs){
need(roles.includes(row.role)&&!R[row.role],"unique declared role "+row.role);
need(typeof row.complete_utf8==="string"&&row.path&&row.path[0]!=="/"&&!row.path.split("/").includes(".."),"complete relative input "+row.role);
const p=ident(row.complete_utf8);
need(same(p,{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),"whole physical identity "+row.role);
if(fixed[row.role])need(p.blob_sha===fixed[row.role],"fixed complete parent "+row.role);
R[row.role]=row.complete_utf8;pins[row.role]={path:row.path,...p};
}
const P=JSON.parse(R.parent_public),S=JSON.parse(R.parent_spec),N0=JSON.parse(R.parent_native_template);
const N=JSON.parse(R.new_native),SC=JSON.parse(R.new_source),M=JSON.parse(R.consumer_map),q=I.report_protocol;
need(q&&Object.keys(q).sort().join(",")==="build_status,gate_schema,gate_status","exact low-level report protocol");
need(Object.values(q).every(v=>typeof v==="string"&&v&&!/PENDING|<|>/.test(v)),"no placeholder protocol");
need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.actual_native_image===null,"new immutable disabled template");
need(same(N.candidate_source,SC.source)&&!same(N.candidate_source,N0.candidate_source),"distinct exact new source");
need(same(N.source_contract,pins.new_source)&&same(M.source_contract,pins.new_source)&&same(M.native_contract,pins.new_native),"complete source/native map pins");
need(same(M.source,SC.source)&&same(M.complete_counts,SC.complete_counts)&&same(M.qualification_only_counts,SC.qualification_only_counts),"whole map source and counts");
need(same(S.source,P.candidate_source)&&same(S.source,N0.candidate_source),"parent source identity");
const newSource=N.candidate_source,counts=SC.complete_counts,probe=SC.qualification_only_counts;


const fieldMap={candidate_core_functions:"core_functions",native_defined_functions:"native_definitions",global_exports:"global_exports",all_calls:"all_calls",external_calls:"external_calls",objects:"objects",changed_units:"changed_units",whole_unchanged_units:"whole_unchanged_units"};
for(const[nk,sk]of Object.entries(fieldMap))need(N.source_population[nk]===counts[sk],"native/main count "+nk);
need(N.source_population.qualification_only_external_calls===probe.external_calls&&N.source_population.qualification_only_all_calls===probe.all_calls,"whole probe counts");
need(counts.objects===64&&counts.external_calls<32768&&probe.external_calls<32768&&N.strict_external_call_limit===32768,"unchanged strict global limits");
need(same(N.packing_strategy,SC.packing_strategy)&&same(N.packing_limits,{blocks:2560,functions:256,instructions:8192}),"whole new packing and unchanged hard limits");
const oldNativePath=P.native_contract.path,newNativePath=pins.new_native.path;
need(oldNativePath.endsWith("/contract.json")&&newNativePath.endsWith("/contract.json")&&oldNativePath!==newNativePath,"distinct active canonical native path");
const oldRoot=oldNativePath.slice(0,-14),newRoot=newNativePath.slice(0,-14);
need(newRoot.startsWith("tools/current_runtime/"),"isolated native namespace");
const FC=JSON.parse(R.functional_component),HC=JSON.parse(R.scalar_function_component);
need(FC.before===R.parent_runtime&&FC.after===R.functional_runtime&&FC.edits.length===7,"complete published Runtime functional component");
let rcheck=FC.before;
for(const e of FC.edits){need(rcheck.slice(e.offset,e.offset+e.before.length)===e.before,"functional edit offset");rcheck=rcheck.slice(0,e.offset)+e.after+rcheck.slice(e.offset+e.before.length);}
need(rcheck===FC.after,"seven exact functional edits");
for(const e of [...FC.edits].reverse()){need(rcheck.slice(e.offset,e.offset+e.after.length)===e.after,"functional inverse offset");rcheck=rcheck.slice(0,e.offset)+e.before+rcheck.slice(e.offset+e.after.length);}
need(rcheck===FC.before,"whole original Runtime inverse");
need(HC.replacements.length===5&&HC.additions.length===8&&same(HC.parent.source,S.source)&&same(HC.parent.source_contract,P.source_contract),"five replacements/eight helpers on repaired parent");
const scalarTemplate=JSON.parse(R.scalar_profile_template);
need(scalarTemplate.source===null&&same(scalarTemplate.function_component,pair(pins.scalar_function_component)),"exact pending scalar profile");
const activeProfile={...scalarTemplate,source:cp(newSource)},files=[];
function literal(role,before,label){
const edits=[];let raw=before;
const replace=(a,b,count=1)=>{
if(a===b)return;
need(typeof a==="string"&&a&&typeof b==="string",label+" actual literal edit");
need(raw.split(a).length-1===count,label+" forward cardinality "+a.slice(0,70));
edits.push({before:a,after:b,occurrences:count});raw=raw.split(a).join(b);
};
return{replace,raw:()=>raw,finish:path=>{
let inverse=raw;
for(const e of [...edits].reverse()){need(inverse.split(e.after).length-1===e.occurrences,label+" inverse cardinality");inverse=inverse.split(e.after).join(e.before);}
need(inverse===before,label+" whole inverse");
const row={role,method:"literal",before:{path,...ident(before),complete_utf8:before},after:{path,...ident(raw),complete_utf8:raw},literal_edits:edits};
files.push(row);return row;
}};
}
const packageRoot="tools/public_tensor_training_f64_mse_reductions_v1/package/";


const admit=literal("admit",R.parent_admit,"admit");
admit.replace("_COMMON = "+JSON.stringify(pair(N0.local_inputs["common.py"])),"_COMMON = "+JSON.stringify(pair(N.local_inputs["common.py"])));
admit.replace("_SOURCE = "+JSON.stringify(S.source),"_SOURCE = "+JSON.stringify(newSource));
admit.replace('root = repository / "'+oldRoot+'"','root = repository / "'+newRoot+'"');
admit.replace('spec["schema"] == '+JSON.stringify(N0.schema),'spec["schema"] == '+JSON.stringify(N.schema));
admit.replace('spec["profile"] == '+JSON.stringify(N0.profile),'spec["profile"] == '+JSON.stringify(N.profile));
for(const key of ["candidate_core_functions","external_calls","qualification_only_external_calls","all_calls","native_defined_functions","global_exports"]){
admit.replace('spec["source_population"]["'+key+'"] == '+N0.source_population[key],'spec["source_population"]["'+key+'"] == '+N.source_population[key]);
}
const oldPackingLine=R.parent_admit.split("\n").find(x=>x.includes('and spec["packing_strategy"] == '));
need(oldPackingLine&&oldPackingLine.endsWith(","),"original packing comma");
admit.replace(oldPackingLine,oldPackingLine.slice(0,oldPackingLine.indexOf("== ")+3)+py(N.packing_strategy)+",");
for(const[a,b]of [["heptatorch.unified3997.lowlevel-actual-gate.v1",q.gate_schema],["PASS_UNIFIED3997_LOWLEVEL_NATIVE_GATE_ONLY",q.gate_status],["PASS_UNIFIED3997_TWO_COLD_AND_OWNED_ENTRY_PREPARATION",q.build_status]])admit.replace(JSON.stringify(a),JSON.stringify(b));
admit.replace("relocations == "+P.qualification_only_counts.external_calls+" < 32768","relocations == "+probe.external_calls+" < 32768");
admit.replace("actual_ELF_relocation_rows_per_cold="+P.source_population.external_calls,"actual_ELF_relocation_rows_per_cold="+counts.external_calls);
admit.replace("all_source_call_sites="+P.source_population.all_calls,"all_source_call_sites="+counts.all_calls);
const admitRow=admit.finish(packageRoot+"heptatorch/_training_admit.py");
const backend=literal("backend",R.parent_backend,"Backend");
backend.replace("_SOURCE = "+JSON.stringify(S.source),"_SOURCE = "+JSON.stringify(newSource));
backend.replace('specification.get("profile") != '+JSON.stringify(N0.profile),'specification.get("profile") != '+JSON.stringify(N.profile));
backend.replace('proof.get("actual_ELF_relocation_rows_per_cold") != '+P.source_population.external_calls,'proof.get("actual_ELF_relocation_rows_per_cold") != '+counts.external_calls);
backend.replace('proof.get("all_source_call_sites") != '+P.source_population.all_calls,'proof.get("all_source_call_sites") != '+counts.all_calls);
const backendRow=backend.finish(packageRoot+"heptatorch/_optimizer/runtime.py");
const nativeBeforePath=packageRoot+"heptatorch/profiles/training-native-source-contract.json";
const templateRow={role:"native_template",method:"whole-native-template-copy",
before:{path:nativeBeforePath,...ident(R.parent_native_template),complete_utf8:R.parent_native_template},
after:{path:nativeBeforePath,...ident(R.new_native),complete_utf8:R.new_native},
before_source:P.native_contract,after_source:pins.new_native};
files.push(templateRow);
const spec=cp(S),jsonEdits=[];
function field(path,value){
let o=spec;for(const k of path.slice(0,-1)){need(o&&typeof o==="object"&&Object.hasOwn(o,k),"Spec field parent");o=o[k];}
const key=path[path.length-1],present=Object.hasOwn(o,key),before=present?cp(o[key]):null;
need(!present||!same(before,value),"Spec field changed "+path.join("."));
jsonEdits.push({path,before_present:present,before,after:cp(value)});o[key]=cp(value);
}


field(["profile"],N.profile);field(["source"],newSource);
field(["native_contract_template","identity"],pair(templateRow.after));
field(["helper_sources","admit","identity"],pair(admitRow.after));
field(["optimizer_sources","_optimizer/runtime.py"],pair(backendRow.after));
field(["new_population"],{...counts,probe_all_calls:probe.all_calls,probe_external_calls:probe.external_calls});
field(["packing_strategy"],N.packing_strategy);field(["complete_lowlevel_interface"],pins.consumer_map);
field(["f64_mse_mean","source"],newSource);field(["f64_mse_reductions","source"],newSource);
field(["f64_mse_scalar_broadcast"],activeProfile);
field(["scope","F64_MSE_mean","shape"],"same shape, or one rank0 F64 Tensor broadcast to the other canonical contiguous rank0..4 shape");
field(["scope","F64_MSE_reductions","shape"],"same shape, or one rank0 F64 Tensor broadcast to the other canonical contiguous rank0..4 shape");
field(["scope","F64_MSE_reductions","none_shape"],"the complete broadcast output shape");
field(["scope","F64_MSE_scalar_broadcast"],{dtype:"F64",ranks:[0,1,2,3,4],one_operand_rank0:true,general_nonscalar_broadcasting:false,reductions:["none","mean","sum"],same_Runtime_Owner:true,both_parent_gradient_edges:true,max_numel:16777216,contiguous:true,scalar_gradient:"direct-expanded-MSE-gradient-then-fixed-sum",inherited_operand_graph_validators_unchanged:true,actual_qualification:null});
field(["qualification","actual_F64_MSE_scalar_broadcast_Torch"],null);
field(["publication","own_MSE_source_contract"],pins.new_source);
field(["publication","scalar_broadcast_SOURCE"],{component:pins.scalar_function_component,functional_Runtime:pins.functional_runtime,complete_interface:pins.consumer_map,own_HIA_publication:null,qualification_transferred:false});
let inv=cp(spec);
for(const e of [...jsonEdits].reverse()){let o=inv;for(const k of e.path.slice(0,-1))o=o[k];need(same(o[e.path.at(-1)],e.after),"Spec inverse exact field");if(e.before_present)o[e.path.at(-1)]=e.before;else delete o[e.path.at(-1)];}
need(J(inv)===R.parent_spec,"whole original Spec writer and inverse");
const specRaw=J(spec),specRow={role:"spec",method:"JSON-fields",before:{path:pins.parent_spec.path,...ident(R.parent_spec),complete_utf8:R.parent_spec},after:{path:pins.parent_spec.path,...ident(specRaw),complete_utf8:specRaw},field_edits:jsonEdits};
files.push(specRow);
const runtime=literal("runtime",R.functional_runtime,"Runtime");
runtime.replace("_SPEC = "+JSON.stringify(pair(pins.parent_spec)),"_SPEC = "+JSON.stringify(pair(specRow.after)));
runtime.replace('spec["profile"] == '+JSON.stringify(N0.profile),'spec["profile"] == '+JSON.stringify(N.profile));
runtime.replace('spec["source"] == '+JSON.stringify(S.source),'spec["source"] == '+JSON.stringify(newSource));
runtime.replace('self._proof["actual_ELF_relocation_rows_per_cold"] == '+P.source_population.external_calls,'self._proof["actual_ELF_relocation_rows_per_cold"] == '+counts.external_calls);
runtime.replace('self._proof["all_source_call_sites"] == '+P.source_population.all_calls,'self._proof["all_source_call_sites"] == '+counts.all_calls);
const runtimeRow=runtime.finish(packageRoot+"heptatorch/tensors.py");
runtimeRow.method="functional-runtime-then-literal";
runtimeRow.functional_after={path:pins.functional_runtime.path,...ident(R.functional_runtime)};
runtimeRow.before={path:pins.parent_runtime.path,...ident(R.parent_runtime),complete_utf8:R.parent_runtime};
runtimeRow.functional_component=pins.functional_component;
const pend0=JSON.parse(R.parent_pending),pend={...pend0,profile:N.profile,spec:pair(specRow.after)};
need(pend0.activation===null&&pend0.native===null&&pend.activation===null&&pend.native===null,"pending remains uninstalled");
const pendingRaw=J(pend),pendingRow={role:"pending",method:"JSON-fields",before:{path:pins.parent_pending.path,...ident(R.parent_pending),complete_utf8:R.parent_pending},after:{path:pins.parent_pending.path,...ident(pendingRaw),complete_utf8:pendingRaw},field_edits:["profile","spec"].map(k=>({path:[k],before_present:true,before:pend0[k],after:pend[k]}))};
files.push(pendingRow);
const installer=literal("installer",R.parent_installer,"installer");
installer.replace(JSON.stringify(oldNativePath),JSON.stringify(newNativePath));
installer.replace('proof["actual_ELF_relocation_rows_per_cold"]=='+P.source_population.external_calls,'proof["actual_ELF_relocation_rows_per_cold"]=='+counts.external_calls);
installer.replace('proof["all_source_call_sites"]=='+P.source_population.all_calls,'proof["all_source_call_sites"]=='+counts.all_calls);
installer.finish(pins.parent_installer.path);
need(files.length===7&&new Set(files.map(x=>x.after.path)).size===7,"seven complete core outputs");
need(runtimeRow.after.complete_utf8.includes("_MSE_SCALAR_BROADCAST_COMPONENT = "+JSON.stringify(pair(pins.scalar_function_component))),"Runtime exact scalar component constant");
need(spec.helper_sources.admit.identity.sha256===admitRow.after.sha256&&spec.optimizer_sources["_optimizer/runtime.py"].sha256===backendRow.after.sha256,"whole Spec helper joins");
need(spec.schema===S.schema&&pend.schema===pend0.schema&&spec.optimizer_public_profile===S.optimizer_public_profile,"compatibility schemas and optimizer interface unchanged");
return{schema:"heptatorch.mse-scalar-broadcast.public-core-candidate.v1",status:"SOURCE_ONLY_EXACT_IMAGE_BOUND_UNEXECUTED",inputs:roles.map(role=>({role,...pins[role]})),parent_public:pins.parent_public,report_protocol:q,source:newSource,source_population:counts,probe_population:probe,native_contract:pins.new_native,source_contract:pins.new_source,consumer_map:pins.consumer_map,complete_files:files,scalar_profile:activeProfile,checks:checks.length,complete_checks:checks,canonical_paths_not_modified:true,public_contract_and_checker_pending:true,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false};
}
