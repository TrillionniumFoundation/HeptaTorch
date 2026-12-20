async function reviewMain3908Resource7(input, readBlobRawString, U) {
"use strict";
const checks=[], reads=[], need=(v,name,detail)=>{if(!v)throw Error(name);checks.push({name,pass:true,...(detail===undefined?{}:{detail})});};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function read(pin,label) {
 need(pin&&/^[a-f0-9]{40}$/.test(pin.blob_sha)&&/^[a-f0-9]{64}$/.test(pin.sha256)&&Number.isSafeInteger(pin.bytes),label+" complete pin");
 const raw=await readBlobRawString(pin.blob_sha);
 need(typeof raw==="string"&&same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),label+" entire raw identity");
 reads.push({role:label,...pin});return raw;
}
need(input.schema==="heptatorch.main3908.resource7.complete-source-review-inputs.v1","exact fixed input schema");
need(input.parent==="5d19332f36bbc7b6a8193c1098c64d0bc96ec287"&&input.native_executed===false,"fixed source-only parent");
const material={},files={};
for(const r of input.complete_code_sources)material[r.role]=await read(r,r.role);
for(const r of input.production_files)files[r.path]=await read(r,"production "+r.path);
const get=name=>{const path=input.namespace+"/"+name;need(Object.hasOwn(files,path),"complete production "+name);return files[path];};
const model=JSON.parse(get("source-model.json"));
need(model.schema==="heptatorch.main3908.resource7.complete-source-binding-model.v1"&&
 same(model.source,{bytes:12839315,sha256:"b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"})&&
 same(model.canonical_source,{bytes:2664217,sha256:"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"})&&
 model.current_all_domain_equivalence_claimed===false&&model.native_executed===false,"whole model scope");
const generate=new Function(material.deriver+"\nreturn deriveMain3908ExplicitAdapters;")();
let exactEdits=0,unchanged=0;
for(const key of ["adapter","qualify"]){
 const ci=JSON.parse(material[key+"_input"]),expected=material[key+"_derivation"];
 const before=Object.values(ci.originals)[0];
 need(before.raw===material["original_"+key],"full fixed original "+key);
 const got=generate(ci,U);
 need(JSON.stringify(got,null,2)+"\n"===expected,"whole source derivation "+key);
 const row=got.complete_derivations[0];
 need(row.whole_original_inverse===true&&got.files[input.namespace+"/"+key+".py"]===get(key+".py"),"whole source output/inverse "+key);
 for(const e of row.complete_edits)need(e.global_inverse===true&&e.coordinate_inverse===true,"both exact inverses "+key+" "+e.kind);
 exactEdits+=row.complete_edits.length;unchanged+=row.complete_unchanged_blocks.length;
}
need(exactEdits===23&&unchanged===10,"all adapter and qualifier edits/unchanged blocks");
need(get("sources.json")===material.original_sources,"complete original resource source manifest");
const fixed=JSON.parse(material.original_sources);
for(const row of input.complete_original_recipes){
 const raw=await read(row,"complete original recipe "+row.path);
 need(fixed.files[row.path].bytes===row.bytes&&fixed.files[row.path].sha256===row.sha256,"original manifest binds complete recipe "+row.path);
 material[row.role]=raw;
}
let plan=JSON.parse(await read(input.current_plan,"complete original main3908 plan"));
need(same(plan.source,model.source)&&plan.units_planned===64&&plan.complete_function_count===3908&&
 plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732,"exact original main3908 counts, not dptr");
const units=plan.unit_roster,receipts=plan.unit_storage_receipts;
need(units.length===64&&receipts.length===64,"all original unit identities");
plan=null;
const expectedNames=Object.keys(model.complete_current_bodies),gotBodies={},forwarders={},moduleRows=[];
need(expectedNames.length===59&&Object.keys(model.canonical_complete_bodies).length===59&&model.complete_module_cuts.length===34,"exact complete resource body population");
const fn=/^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)/gms;
for(const cut of model.complete_module_cuts){
 const matching=receipts.filter(r=>r.name===cut.module.name),planned=units.filter(r=>r.name===cut.module.name);
 need(matching.length===1&&planned.length===1&&same(matching[0],cut.module),"whole module receipt "+cut.module.name);
 const raw=await read(cut.module,"whole current module "+cut.module.name);
 need(raw.length===U.identity(raw).bytes,"ASCII unit offsets "+cut.module.name);
 const defined=[...raw.matchAll(fn)];
 need(same(defined.map(m=>m[2]),planned[0].complete_defined_function_order),"all actual unit declaration order "+cut.module.name);
 for(const [name,row]of Object.entries(cut.selected)){
  const matches=defined.filter(m=>m[2]===name);
  need(matches.length===1&&matches[0][1]===row.body&&matches[0].index===row.module_offset,"whole actual resource body/offset "+name);
  need(same(U.identity(row.body),{bytes:row.bytes,sha256:row.sha256})&&same(row,model.complete_current_bodies[name]),"whole body model and cut equality "+name);
  need(!Object.hasOwn(gotBodies,name),"unique actual resource body "+name);
  need(same([...row.body.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]),row.calls),"all actual body calls "+name);
  gotBodies[name]=row.body;
 }
 for(const m of defined)if(/^main3884calls_getw_[0-9]+$/.test(m[2]))forwarders[m[2]]=m[1];
 moduleRows.push({name:cut.module.name,source:{bytes:cut.module.bytes,sha256:cut.module.sha256},selected:Object.keys(cut.selected)});
}
need(same(Object.keys(gotBodies).sort(),expectedNames.slice().sort()),"all fifty-nine current bodies linked to actual complete units");
let canonicalRaw=await read(input.canonical_source,"complete canonical800 historical source");
const historical={},allNames=[];
for(const m of canonicalRaw.matchAll(fn)){allNames.push(m[2]);if(Object.hasOwn(model.canonical_complete_bodies,m[2]))historical[m[2]]=m[1];}
need(allNames.length===800&&new Set(allNames).size===800&&Object.keys(historical).length===59,"complete canonical800 inventory and selected originals");
canonicalRaw=null;
const relations=[],counts={identical:0,getw_forwarding_only:0,extended:0};
for(const row of model.complete_comparisons){
 const name=row.name,actual=gotBodies[name],old=historical[name];
 need(typeof actual==="string"&&typeof old==="string"&&same(U.identity(actual),row.actual)&&same(U.identity(old),row.canonical),"complete actual and historical comparison "+name);
 const oldRow=model.canonical_complete_bodies[name];
 need(old===oldRow.body&&same(U.identity(old),{bytes:oldRow.bytes,sha256:oldRow.sha256}),"complete canonical body bytes "+name);
 const names=[...new Set([...actual.matchAll(/\{"function":"(main3884calls_getw_[0-9]+)"\}/g)].map(m=>m[1]))].sort();
 need(same(names,row.forwarders.slice().sort()),"complete forwarding name set "+name);
 let normalized=actual;
 for(const f of names){
  const full="fn "+f+"(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {\"function\":\"getw\"}\n  ret(v2)\nend\n";
  need(forwarders[f]===full,"whole actual single-call forwarding body "+f);
  normalized=normalized.split('{"function":"'+f+'"}').join('{"function":"getw"}');
 }
 need((actual===old)===row.byte_equal&&(normalized===old)===row.forward_equal,"whole precisely stated relationship "+name);
 const kind=actual===old?"identical":normalized===old?"getw_forwarding_only":"extended";counts[kind]++;
 relations.push({name,actual:row.actual,canonical:row.canonical,relationship:kind,forwarders:names});
}
need(same(counts,{identical:34,getw_forwarding_only:6,extended:19}),"complete source relationship denominator");

const originalR4=JSON.parse(model.original_R4_obligations.raw),budget=JSON.parse(model.original_R3_budget.raw);
need(same(U.identity(model.original_R4_obligations.raw),{bytes:model.original_R4_obligations.pin.bytes,sha256:model.original_R4_obligations.pin.sha256})&&
 same(U.identity(model.original_R3_budget.raw),{bytes:model.original_R3_budget.pin.bytes,sha256:model.original_R3_budget.pin.sha256}),"both complete original resource obligation files");
need(Object.keys(originalR4.functions).length===37&&Object.keys(budget.source_sha256).length===10,"original thirty-seven/ten obligation populations");
const wrappers={typed_descriptor:["scalar_previous_typed_descriptor","04cfe7f40cf76c7370c5cbab816341b354bf955195affcd56bbebd517c1a25c5","41358513e833d2299683cdfe003221a15671f3562c65989a88059f74151710e8"],incoming_mark_preserve_targets:["scalar_previous_incoming_mark_preserve_targets","8c4c0237279b24a1ce676535fe8f81884b7951d15dc1df7760731f904ae55fa7","c45e68298da075eb7d81533230b54e7f0b0340a007d5a35cbc57d0f05476d619"]};
for(const [name,pin]of Object.entries(budget.source_sha256)){
 if(!wrappers[name])need(U.identity(historical[name]).sha256===pin,"complete original R3 source guard "+name);
 else{
  const [alias,wrapperPin,aliasPin]=wrappers[name],body=historical[name],aliased=historical[alias];
  need(U.identity(body).sha256===wrapperPin&&U.identity(aliased).sha256===aliasPin,"complete original R3 wrapper/alias "+name);
  const token="fn "+alias+"(",old="fn "+name+"(";
  need(aliased.split(token).length===2&&U.identity(aliased.replace(token,old)).sha256===pin,"whole original R3 declaration inverse "+name);
  if(name==="typed_descriptor")need(same([...body.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]),["terror","scalar_previous_typed_descriptor"]),"original R3 typed wrapper calls");
  else need(!body.includes('{"function":"alloc"}'),"original R3 marker no allocation");
 }
}
const adapter=get("adapter.py"),qualify=get("qualify.py"),helper=get("source.py");
function method(raw,name){
 const token="    def "+name+"(",start=raw.indexOf(token);need(start>=0,"whole original adapter method "+name);
 const rest=raw.slice(start+token.length),next=rest.search(/^(?:    def |def |if __name__)/m);
 return raw.slice(start,next<0?raw.length:start+token.length+next);
}
const stable=["bind","plain","derive","package_checks","r4_driver","backward_driver","r3_driver"];
for(const name of stable)need(method(adapter,name)===method(material.original_adapter,name),"unchanged whole adapter method "+name);
need(method(adapter,"owners").replace("'main3908-resource7-'","'current800-resource7-'")===method(material.original_adapter,"owners"),"whole Owner derivation except explicit profile label");
const oldR3=method(material.original_adapter,"r3_budget_proof"),newR3=method(adapter,"r3_budget_proof");
const a=oldR3.indexOf("        facts = []"),b=oldR3.indexOf("        target = case.out");
need(newR3.includes(oldR3.slice(a,b)),"entire actual F32/op0/op44/live/reachable predicate unchanged");
const caseStart=material.original_qualify.indexOf("                if args.prepare_only:\n                    require(actual"),caseEnd=material.original_qualify.indexOf("            except BaseException",caseStart);
need(caseStart>=0&&caseEnd>caseStart&&qualify.includes(material.original_qualify.slice(caseStart,caseEnd)),"entire original case/frame/EOF/Owner/OOM qualification block unchanged");
const constantsStart=material.original_qualify.indexOf("CASES = {"),constantsEnd=material.original_qualify.indexOf("\ndef sha(");
need(qualify.includes(material.original_qualify.slice(constantsStart,constantsEnd)),"all seven case names and four complete reference identities unchanged");
for(const [raw,label]of [[adapter,"adapter"],[qualify,"parent"]]){
 for(const token of ["context=", "proof_sink=proofs.append", "proofs[0]['functions'] == 3908", "proofs[0]['units'] == 64",
                      "'same candidate repository in context"])need(raw.includes(token),"explicit actual provider interface "+label+" "+token);
 need(raw.includes("CURRENT_RESOURCE_SHA = '"+input.production_files.find(r=>r.path.endsWith("/source.py")).sha256+"'"),"whole new helper pin "+label);
}
need(adapter.includes("self.current = _candidate")&&adapter.includes("proofs[0] == self.current_build_proof"),"no old profile override; full provider proof equal for all recipes");
need(adapter.includes("self.original_adapter.Adapter.r4_obligation(historical, self.canonical_hia, name, old_pin)")&&
 adapter.includes("'complete_historical_canonical800_source_proof'"),"complete unchanged R4 guard applies only to canonical800");
need(adapter.includes("current = self.source_helper.actual_obligation(parsed, name, pin, self.fusion_source_path_proof)")&&
 adapter.includes("(target/(name+'.hepta')).write_bytes(body)"),"current R3 guards and files use real current bodies");
need(qualify.includes("'--candidate-context',str(args.candidate_context)")&&
 qualify.includes("proof['complete_candidate_build_admission']==proofs[0]")&&
 qualify.includes("proof['candidate_context']==str(args.candidate_context)"),"outer and inner complete context/proof contract");
for(const token of [
 "process.execute(command,directory,900,cwd=repo,mirror_stderr=True)",
 "case['original_limit_restored'] is True",
 "require(not set(opcodes).intersection((115,116,117,118,119))",
 "require(3 not in opcodes",
 "require(report['cases']==7"
])need(qualify.includes(token),"unchanged actual resource gate "+token);
for(const token of [
 'old_raw, old = canonical(bind)',
 'previous_proof = historical.prove(old_raw, bind)',
 '"current_all_domain_resource_equivalence_claimed": False',
 '"historical_bodies_substituted_for_actual_execution": False',
 '"original_numeric_budget_owner_and_recovery_predicates_still_required": True',
 'identity(source) == SOURCE',
 'len(value["complete_current_bodies"]) == 59',
 'counts == {"identical": 34, "getw_forwarding_only": 6, "extended": 19}',
 'parsed.get(target) == expected'
])need(helper.includes(token),"complete current/historical source boundary "+token);
need(material.original_owner_r4.includes('need(dtype in (0, 1, 2, 3), "dtype-code", node=i)'),"full unchanged original actual Owner dtype restriction");
const caseRows=[];
for(const [key,names]of [
 ["original_driver_r4",["entry_guards_and_relative_tokens","saved_scalar_and_temporary_lifetime","result_allocation_oom_recovery"]],
 ["original_driver_backward",["backward_private_preserve_allocation_oom_recovery"]],
 ["original_driver_r3",["tail_release_reuse","preserve_capacity_oom_recovery","tail_then_saved_error_prefix"]]
]){
 const raw=material[key];need(typeof raw==="string","whole original case source "+key);
 for(const name of names){
  need(raw.includes(name),"original case exists "+name);
  caseRows.push({case:name,original_source:U.identity(raw),actual_executed:false});
 }
}
need(caseRows.length===7,"seven retained original resource cases");
return {
 schema:"heptatorch.main3908.resource7.complete-source-interface-review.v1",
 status:"PASS_COMPLETE_SOURCE_INTERFACE_ONLY",
 complete_checks:checks,checks:checks.length,
 complete_fresh_reads:reads,
 production_files:input.production_files,
 exact_source_edits:exactEdits,unchanged_complete_top_level_blocks:unchanged,
 complete_unchanged_adapter_methods:stable,complete_current_module_bindings:moduleRows,
 complete_body_relationships:relations,relationship_counts:counts,
 complete_original_cases:caseRows,
 current_source:model.source,canonical_source:model.canonical_source,
 native_build_envelope_fabricated:false,old_profile_globals_monkeypatched:false,
 current_all_domain_resource_equivalence_claimed:false,
 original_numeric_resource_and_Owner_predicates_modified:false,
 original_actual_F32_op0_op44_and_reachability_predicates_unchanged:true,
 original_native_cases_required:7,original_allocation_limit_recoveries_required:3,
 native_executed:false,CPython_executed:false,Torch_executed:false,
 resource7_runtime_qualified:false,complete_original35_runtime_qualified:false
};
}
