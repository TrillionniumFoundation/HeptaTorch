function generateView44PublicCore(I,U,G){
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error("view44 public core: "+label);checks.push(label);};
const J=v=>JSON.stringify(v,null,2)+"\n",cp=v=>JSON.parse(JSON.stringify(v));
const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const pair=p=>({bytes:p.bytes,sha256:p.sha256}),ident=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
const py=v=>v===null?"None":v===true?"True":v===false?"False":Array.isArray(v)?"["+v.map(py).join(",")+"]":typeof v==="object"?"{"+Object.entries(v).map(([k,x])=>JSON.stringify(k)+":"+py(x)).join(",")+"}":JSON.stringify(v);
const fixed={
 parent_public:"ebd68363c97240fe714bf376aee670ea227e620a",
 parent_runtime:"6205fabaee6be9c4ce015424640de128fce3c664",
 parent_spec:"4722133319772b360ccf2ac816658386dfba4cc9",
 parent_pending:"02aef70d4ff1161852ed3949a7ce25593be8ec03",
 parent_admit:"39b19373a83393fdc570dd066ff170ea743cc35c",
 parent_backend:"3c49a641042bfbcf5d96a13e7fb2569d27435028",
 parent_installer:"d3e174757b15033e952c3632e96d340bf139d4e7",
 parent_native_template:"8d84d5349480b27fe3309d23fc2d3202db459cdc"
};
const roles=[...Object.keys(fixed),"new_native","new_source","consumer_map"],R={},pins={};
need(I.schema==="heptatorch.mse-scalar-view44.public-core-input.v1","input schema");
need(Array.isArray(I.inputs)&&I.inputs.length===roles.length,"exact eleven whole inputs");
for(const row of I.inputs){
 need(roles.includes(row.role)&&!Object.hasOwn(R,row.role),"unique whole role");
 need(typeof row.complete_utf8==="string"&&typeof row.path==="string"&&row.path[0]!=="/"&&!row.path.split("/").includes(".."),"complete relative input");
 const p=ident(row.complete_utf8);
 need(same(p,{blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256}),"whole physical input "+row.role);
 if(fixed[row.role])need(p.blob_sha===fixed[row.role],"fixed current scalar parent "+row.role);
 R[row.role]=row.complete_utf8;pins[row.role]={path:row.path,...p};
}
const P=JSON.parse(R.parent_public),S=JSON.parse(R.parent_spec),N0=JSON.parse(R.parent_native_template);
const N=JSON.parse(R.new_native),SC=JSON.parse(R.new_source),M=JSON.parse(R.consumer_map);
const q={gate_schema:M.interfaces.native_gate.schema,gate_status:M.interfaces.native_gate.status,build_status:M.interfaces.build.status};
const oldQ={gate_schema:"heptatorch.unified4005.lowlevel-actual-gate.v1",gate_status:"PASS_UNIFIED4005_LOWLEVEL_NATIVE_GATE_ONLY",build_status:"PASS_UNIFIED4005_TWO_COLD_AND_OWNED_ENTRY_PREPARATION"};
need(Object.values(q).every(v=>typeof v==="string"&&v&&!/PENDING|<|>/.test(v)),"complete declared actual report protocol");
need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.actual_native_image===null,"immutable disabled new native template");
need(same(N.candidate_source,SC.source)&&!same(N.candidate_source,N0.candidate_source),"distinct complete new view44 source");
need(same(N.source_contract,pins.new_source)&&same(M.source_contract,pins.new_source)&&same(M.native_contract,pins.new_native),"exact complete source/native map identities");
need(same(M.source,SC.source)&&same(M.complete_counts,SC.complete_counts)&&same(M.qualification_only_counts,SC.qualification_only_counts),"map source and whole counts");
need(same(S.source,P.candidate_source)&&same(S.source,N0.candidate_source),"whole parent source agreement");
need(N.profile==="main3908-unified-f64-mse-scalar-view44-native-v1","new isolated native profile");
need(pins.new_native.path==="tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/contract.json"&&pins.new_source.path==="tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json","exact new SOURCE/native namespaces");
const counts=SC.complete_counts,probe=SC.qualification_only_counts,newSource=N.candidate_source;
const fields={candidate_core_functions:"core_functions",native_defined_functions:"native_definitions",global_exports:"global_exports",all_calls:"all_calls",external_calls:"external_calls",objects:"objects",changed_units:"changed_units",whole_unchanged_units:"whole_unchanged_units"};
for(const[nk,sk]of Object.entries(fields))need(N.source_population[nk]===counts[sk],"native/main count "+nk);
need(counts.core_functions===4005&&counts.objects===64&&probe.core_functions===4005&&probe.objects===64,"same inline function/object population");
need(N.source_population.qualification_only_external_calls===probe.external_calls&&N.source_population.qualification_only_all_calls===probe.all_calls,"complete probe counts");
need(counts.external_calls<32768&&probe.external_calls<32768&&N.strict_external_call_limit===32768,"unchanged strict global limit");
need(same(N.packing_strategy,SC.packing_strategy)&&same(N.packing_limits,{blocks:2560,functions:256,instructions:8192}),"whole packing and original hard limits");
need(same(N.regression_population,N0.regression_population),"all original low-level regression declarations preserved");
const oldNativePath=P.native_contract.path,newNativePath=pins.new_native.path;
const oldRoot=oldNativePath.slice(0,-14),newRoot=newNativePath.slice(0,-14);
need(oldNativePath.endsWith("/contract.json")&&newNativePath.endsWith("/contract.json")&&oldRoot!==newRoot,"separate native namespace");
const files=[];
function literal(role,before){
 const edits=[];let raw=before;
 const replace=(a,b,n=1)=>{
  if(a===b)return;
  need(typeof a==="string"&&a&&typeof b==="string"&&raw.split(a).length-1===n,"exact literal "+role+" "+a.slice(0,65));
  edits.push({before:a,after:b,occurrences:n});raw=raw.split(a).join(b);
 };
 return{replace,finish:path=>{
  let inverse=raw;
  for(const e of [...edits].reverse()){need(inverse.split(e.after).length-1===e.occurrences,"exact inverse cardinality "+role);inverse=inverse.split(e.after).join(e.before);}
  need(inverse===before,"whole inverse "+role);
  const row={role,method:"literal",before:{path,...ident(before),complete_utf8:before},after:{path,...ident(raw),complete_utf8:raw},literal_edits:edits};
  files.push(row);return row;
 }};
}
const admit=literal("admit",R.parent_admit);
admit.replace("_COMMON = "+JSON.stringify(pair(N0.local_inputs["common.py"])),"_COMMON = "+JSON.stringify(pair(N.local_inputs["common.py"])));
admit.replace("_SOURCE = "+JSON.stringify(S.source),"_SOURCE = "+JSON.stringify(newSource));
admit.replace('root = repository / "'+oldRoot+'"','root = repository / "'+newRoot+'"');
admit.replace('spec["schema"] == '+JSON.stringify(N0.schema),'spec["schema"] == '+JSON.stringify(N.schema));
admit.replace('spec["profile"] == '+JSON.stringify(N0.profile),'spec["profile"] == '+JSON.stringify(N.profile));
for(const key of ["candidate_core_functions","external_calls","qualification_only_external_calls","all_calls","native_defined_functions","global_exports"])admit.replace('spec["source_population"]["'+key+'"] == '+N0.source_population[key],'spec["source_population"]["'+key+'"] == '+N.source_population[key]);
const packingLine=R.parent_admit.split("\n").find(x=>x.includes('and spec["packing_strategy"] == '));
need(packingLine&&packingLine.endsWith(","),"preserve complete packing argument separator");
admit.replace(packingLine,packingLine.slice(0,packingLine.indexOf("== ")+3)+py(N.packing_strategy)+",");
for(const key of Object.keys(q))admit.replace(JSON.stringify(oldQ[key]),JSON.stringify(q[key]));
admit.replace("relocations == "+P.qualification_only_counts.external_calls+" < 32768","relocations == "+probe.external_calls+" < 32768");
admit.replace("actual_ELF_relocation_rows_per_cold="+P.source_population.external_calls,"actual_ELF_relocation_rows_per_cold="+counts.external_calls);
admit.replace("all_source_call_sites="+P.source_population.all_calls,"all_source_call_sites="+counts.all_calls);
const admitRow=admit.finish(pins.parent_admit.path);
const backend=literal("backend",R.parent_backend);
backend.replace("_SOURCE = "+JSON.stringify(S.source),"_SOURCE = "+JSON.stringify(newSource));
backend.replace('specification.get("profile") != '+JSON.stringify(N0.profile),'specification.get("profile") != '+JSON.stringify(N.profile));
backend.replace('proof.get("actual_ELF_relocation_rows_per_cold") != '+P.source_population.external_calls,'proof.get("actual_ELF_relocation_rows_per_cold") != '+counts.external_calls);
backend.replace('proof.get("all_source_call_sites") != '+P.source_population.all_calls,'proof.get("all_source_call_sites") != '+counts.all_calls);
const backendRow=backend.finish(pins.parent_backend.path);
const templateRow={role:"native_template",method:"whole-native-template-copy",before:{...pins.parent_native_template,complete_utf8:R.parent_native_template},after:{path:pins.parent_native_template.path,...ident(R.new_native),complete_utf8:R.new_native},before_source:P.native_contract,after_source:pins.new_native};
files.push(templateRow);
const spec=cp(S),jsonEdits=[];
function field(path,value){
 let o=spec;for(const k of path.slice(0,-1)){need(o&&typeof o==="object"&&Object.hasOwn(o,k),"existing Spec parent "+path.join("."));o=o[k];}
 const key=path.at(-1),present=Object.hasOwn(o,key),before=present?cp(o[key]):null;
 if(present&&same(before,value))return;
 jsonEdits.push({path,before_present:present,before,after:cp(value)});o[key]=cp(value);
}
field(["profile"],N.profile);field(["source"],newSource);
field(["native_contract_template","identity"],pair(templateRow.after));field(["helper_sources","admit","identity"],pair(admitRow.after));
field(["optimizer_sources","_optimizer/runtime.py"],pair(backendRow.after));
field(["new_population"],{...counts,probe_all_calls:probe.all_calls,probe_external_calls:probe.external_calls});
field(["packing_strategy"],N.packing_strategy);field(["complete_lowlevel_interface"],pins.consumer_map);
for(const k of ["f64_mse_mean","f64_mse_reductions","f64_mse_scalar_broadcast"])field([k,"source"],newSource);
field(["publication","own_MSE_source_contract"],pins.new_source);
field(["publication","view44_SOURCE"],{parent_source_contract:P.source_contract,complete_interface:pins.consumer_map,source_interface:M.source_interface,own_HIA_publication:null,qualification_transferred:false});
let inverse=cp(spec);for(const e of [...jsonEdits].reverse()){let o=inverse;for(const k of e.path.slice(0,-1))o=o[k];need(same(o[e.path.at(-1)],e.after),"Spec exact field inverse");if(e.before_present)o[e.path.at(-1)]=e.before;else delete o[e.path.at(-1)];}
need(J(inverse)===R.parent_spec,"whole original Spec writer/inverse");
const specRaw=J(spec),specRow={role:"spec",method:"JSON-fields",before:{...pins.parent_spec,complete_utf8:R.parent_spec},after:{path:pins.parent_spec.path,...ident(specRaw),complete_utf8:specRaw},field_edits:jsonEdits};files.push(specRow);
const runtime=literal("runtime",R.parent_runtime);
runtime.replace("_SPEC = "+JSON.stringify(pair(pins.parent_spec)),"_SPEC = "+JSON.stringify(pair(specRow.after)));
runtime.replace('spec["profile"] == '+JSON.stringify(N0.profile),'spec["profile"] == '+JSON.stringify(N.profile));
runtime.replace('spec["source"] == '+JSON.stringify(S.source),'spec["source"] == '+JSON.stringify(newSource));
runtime.replace('self._proof["actual_ELF_relocation_rows_per_cold"] == '+P.source_population.external_calls,'self._proof["actual_ELF_relocation_rows_per_cold"] == '+counts.external_calls);
runtime.replace('self._proof["all_source_call_sites"] == '+P.source_population.all_calls,'self._proof["all_source_call_sites"] == '+counts.all_calls);
const runtimeRow=runtime.finish(pins.parent_runtime.path);
const pending0=JSON.parse(R.parent_pending),pending={...pending0,profile:N.profile,spec:pair(specRow.after)};
need(pending0.activation===null&&pending0.native===null,"original profile remains pending");
const pendingRaw=J(pending);files.push({role:"pending",method:"JSON-fields",before:{...pins.parent_pending,complete_utf8:R.parent_pending},after:{path:pins.parent_pending.path,...ident(pendingRaw),complete_utf8:pendingRaw},field_edits:["profile","spec"].map(k=>({path:[k],before_present:true,before:pending0[k],after:pending[k]}))});
const installer=literal("installer",R.parent_installer);
installer.replace(JSON.stringify(oldNativePath),JSON.stringify(newNativePath));
installer.replace('proof["actual_ELF_relocation_rows_per_cold"]=='+P.source_population.external_calls,'proof["actual_ELF_relocation_rows_per_cold"]=='+counts.external_calls);
installer.replace('proof["all_source_call_sites"]=='+P.source_population.all_calls,'proof["all_source_call_sites"]=='+counts.all_calls);
installer.finish(pins.parent_installer.path);
need(files.length===7&&new Set(files.map(x=>x.after.path)).size===7,"seven exact canonical core successors");
need(spec.schema===S.schema&&pending.schema===pending0.schema&&spec.optimizer_public_profile===S.optimizer_public_profile,"unchanged compatibility schemas");
need(same(spec.scope,S.scope),"public numerical scope unchanged");
for(const k of ["f64_mse_mean","f64_mse_reductions","f64_mse_scalar_broadcast"])need(same(spec[k],{...S[k],source:newSource}),"only complete source identity changes in "+k);
need(runtimeRow.literal_edits.every(e=>e.before.startsWith("_SPEC = ")||e.before.startsWith('spec["profile"]')||e.before.startsWith('spec["source"]')||e.before.startsWith('self._proof[')),"Runtime only identity/admission edits");
return{schema:"heptatorch.mse-scalar-view44.public-core-successor.v1",status:"SOURCE_ONLY_EXACT_IMAGE_BOUND_UNEXECUTED",inputs:roles.map(role=>({role,...pins[role]})),parent_public:pins.parent_public,report_protocol:q,source:newSource,source_population:counts,probe_population:probe,native_contract:pins.new_native,source_contract:pins.new_source,consumer_map:pins.consumer_map,complete_files:files,checks:checks.length,complete_checks:checks,canonical_paths_not_modified:true,actual_CPython:false,actual_native:false,actual_Torch:false,qualification:false};
}
