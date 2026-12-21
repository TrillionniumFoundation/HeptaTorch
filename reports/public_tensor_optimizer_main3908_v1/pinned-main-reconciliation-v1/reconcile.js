function createMainOptimizerReconciliation(U,G) {
return async function reconcile(fixed,readWhole,onCapture) {
"use strict";
const checks=[],raw={},pins={},reads=[];
const need=(v,l)=>{if(!v)throw Error("main optimizer reconciliation: "+l);checks.push(l);};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const id=s=>({blob_sha:G(s,U),...U.identity(s)});
function check(s,p,l){const i=id(s);need(i.bytes===p.bytes&&i.sha256===p.sha256&&i.blob_sha===p.blob_sha,"whole identity "+l);}
need(fixed.schema==="heptatorch.optimizer.main-reconciliation-input.v1","fixed schema");
need(fixed.fixed_main_commit==="d0256238ad1bfcdb74e3a1b572975f4e2e4bc780","fixed main commit");
need(fixed.optimizer3924_publication==="16dcd48c6f5a58fcfd2dc81f234ea73c3157be76","fixed own3924 source publication");
for(const r of fixed.sources){
 need(!Object.hasOwn(raw,r.role),"unique role "+r.role);
 const s=await readWhole(r.pin);need(typeof s==="string","complete SOURCE text "+r.role);check(s,r.pin,r.role);
 raw[r.role]=s;pins[r.role]=r.pin;reads.push(r);
}
const ix=JSON.parse(raw.planIndex);
need(ix.ordered_parts.length===4&&!ix.logical_output.git_blob_created,"four physical SOURCE pieces; logical aggregate not fetched");
const joined=ix.ordered_parts.map((p,n)=>{need(p.ordinal===n,"piece ordinal "+n);check(raw["plan:"+n],p,"piece "+n);return raw["plan:"+n];}).join("");
check(joined,ix.logical_output,"complete reassembled SOURCE plan");
const plan=JSON.parse(joined),sc=JSON.parse(raw.sourceContract),nc=JSON.parse(raw.nativeContract);
const names=plan.complete_grouping.flat();
need(names.length===3924&&new Set(names).size===3924,"3924 complete unique core names");
need(plan.unit_roster.length===64&&plan.complete_grouping.length===62,"64 complete units");
need(plan.total_call_sites===43728&&plan.predicted_external_call_sites===32638,"43728 calls and32638 external");
need(sc.complete_counts.core_functions===3924&&sc.complete_counts.all_calls===43728&&sc.complete_counts.external_calls===32638,"complete source contract counts");
need(nc.strict_external_call_limit===32768&&32638<32768,"strict original external limit");
need(eq(sc.source,nc.candidate_source),"same complete own aggregate");
need(sc.native_execution_enabled===false&&nc.native_execution_enabled===false,"static SOURCE templates do not grant native");
for(const r of reads.filter(x=>x.role.startsWith("unit:"))){
 const name=r.role.slice(5),p=sc.complete_units.find(x=>x.name===name),q=plan.unit_roster.find(x=>x.name===name);
 need(!!p&&!!q&&p.blob_sha===r.pin.blob_sha&&eq(q.source,{bytes:r.pin.bytes,sha256:r.pin.sha256}),"unit whole plan/contract "+name);
}
function getBody(s,name){
 const mark="fn "+name+"(",a=s.indexOf(mark),b=s.indexOf("\nend\n",a);
 need(a>=0&&(a===0||s[a-1]==="\n")&&b>a&&s.indexOf(mark,a+mark.length)<0,"complete unique function "+name);
 return s.slice(a,b+5);
}
function provider(name){
 const r=plan.unit_roster.filter(x=>x.name.startsWith("main_callforward_3908_v1_")&&x.complete_defined_function_order.includes(name));
 need(r.length===1,"unique core provider "+name);return r[0];
}
function own(name){const p=provider(name);return {unit:p.name,pin:pins["unit:"+p.name],body:getBody(raw["unit:"+p.name],name)};}
function signature(s){
 const m=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(s);
 if(!m)throw Error("complete typed function header");
 const ps=m[2]?m[2].split(",").map(x=>x.split(":")):[];
 return {name:m[1],parameter_text:m[2],names:ps.map(x=>x[0]),parameters:ps.map(x=>x[1]),results:m[3].split(","),effects:m[4].split(","),entry:m[5]};
}
const targets={};
for(const n of ["getr","getw","putw","reply_error"]){targets[n]=own(n);need(provider(n).exports.includes(n),"exported actual core target "+n);}
function validateForwarder(text){
 const s=signature(text),ls=text.split("\n");
 if(ls.length!==6||ls[1]!=="block "+s.entry+"("+s.parameter_text+")"||ls[4]!=="end"||ls[5]!=="")throw Error("exact one-block forwarder shape");
 const c=/^  (\w+):(\w+) = call\(([^)]*)\) \{"function":"(\w+)"\}$/.exec(ls[2]);
 if(!c||c[3]!==s.names.join(",")||ls[3]!=="  ret("+c[1]+")"||!targets[c[4]])throw Error("exact forwarder operand/callee/return");
 const t=signature(targets[c[4]].body);
 if(!eq(s.parameters,t.parameters)||!eq(s.results,t.results)||!eq(s.effects,t.effects)||s.results.length!==1||c[2]!==s.results[0])throw Error("forwarder typed ABI");
 return {name:s.name,target:c[4],parameters:s.parameters,results:s.results,effects:s.effects};
}
const forwards={};
for(const n of ["main3884calls_getw_39","main3884calls_getw_34","main3884calls_getw_50","main3884calls_getw_20","main3884calls_getw_36","main3884calls_getw_14","state_copy60200_getr","state_copy60200_getw","state_copy60200_putw","state_copy60200_reply_error"]){
 const o=own(n),f=validateForwarder(o.body);need(f.name===n,"whole one-call forwarder "+n);
 const imp=provider(n).imports[f.target],abi=[f.parameters,f.results,[...f.effects].sort()];
 need(eq(imp,abi),"whole forwarder actual import ABI "+n);
 forwards[n]={...o,...f,identity:id(o.body)};
}
function project(s){
 const edits=[];
 for(const m of s.matchAll(/\{"function":"(\w+)"\}/g))if(forwards[m[1]])edits.push({at:m.index,before:m[0],after:'{"function":"'+forwards[m[1]].target+'"}',forwarder:m[1]});
 let out=s;for(const e of [...edits].reverse())out=out.slice(0,e.at)+e.after+out.slice(e.at+e.before.length);
 let shift=0;for(const e of edits){e.after_at=e.at+shift;shift+=e.after.length-e.before.length;}
 let reverse=out;
 for(const e of [...edits].reverse()){
  if(reverse.slice(e.after_at,e.after_at+e.after.length)!==e.after)throw Error("complete inverse coordinate");
  reverse=reverse.slice(0,e.after_at)+e.before+reverse.slice(e.after_at+e.after.length);
 }
 if(reverse!==s)throw Error("complete projection inverse");
 return {text:out,edits};
}
const adam=[];
for(const r of reads.filter(x=>/^(main67Dir|main66Dir|main65Dir):/.test(x.role))){
 const n=r.role.split(":")[1].replace(/\.hepta$/,""),m=getBody(raw[r.role],n),o=own(n),p=project(o.body);
 need(eq(signature(m),signature(o.body)),"whole typed signature "+n);
 need(p.text===m,"whole Adam projection "+n);
 adam.push({name:n,main_pin:r.pin,own_pin:o.pin,own_unit:o.unit,classification:m===o.body?"WHOLE_BYTE_EQUAL":"EXACT_LOCAL_FORWARDER_PROJECTION",main_body:m,own_body:o.body,main_identity:id(m),own_identity:id(o.body),edits:p.edits,whole_inverse_equal:true});
}
const exact=adam.filter(x=>x.classification==="WHOLE_BYTE_EQUAL").length;
need(adam.length===27&&exact===16,"27 selected Adam bodies16 identical11 only verified forwarders");
const sgd=[];
for(const role of ["typedSgdDir:numeric-kernels.hepta","typedSgdDir:numeric-changes.hepta"]){
 for(const match of raw[role].matchAll(/^fn (\w+)\(/gm)){
  const n=match[1],m=getBody(raw[role],n),p=plan.unit_roster.filter(x=>x.name.startsWith("main_callforward_3908_v1_")&&x.complete_defined_function_order.includes(n));
  if(!p.length){need(!names.includes(n),"absent from complete core names "+n);sgd.push({name:n,classification:"ABSENT_FROM_COMPLETE3924_PLAN",main_pin:pins[role],main_body:m,own_body:null});}
  else {const o=own(n),norm=project(o.body);need(m!==o.body&&m!==norm.text,"substantive typedSGD change "+n);sgd.push({name:n,classification:"SUBSTANTIVE_SOURCE_DIFFERENCE",main_pin:pins[role],own_pin:o.pin,main_body:m,own_body:o.body});}
 }
}
need(sgd.filter(x=>x.own_body===null).length===12&&sgd.filter(x=>x.own_body!==null).length===4,"12 new4 changed typedSGD bodies");

const protocol=JSON.parse(raw["typedSgdDir:protocol.json"]);
need(protocol.opcode===72&&protocol.optimizer_kind===3&&protocol.request_mode===1,"typedSGD captured mode boundary");
need(eq(protocol.scope.dtypes,["Half","BFloat16"])&&protocol.scope.rank_min===5&&protocol.scope.rank_max===64,"Half/BFloat16 rank5..64 declared domain");
need(Object.keys(protocol.optimizer_exception.error_codes).join(",")==="1,2,3,4","captured error codes1..4");
need(protocol.compatibility.decoder.includes("rejects new error codes 3 and 4"),"new decoder obligation");
need(protocol.compatibility.mode0.includes("complete rollback")&&protocol.exception_order.dampening.includes("remain observable"),"atomic versus progressive failure distinction");
const stateBodies=["optimizer_config60201_validate","optimizer_config60201_apply","optimizer_state60202_command"].map(name=>({name,...own(name)}));
const state=stateBodies[2].body;
need(state.includes('v239:u64 = call(s_231,v237) {"function":"tensor_dtype"}\n  v240:u64 = const() {"value":0}\n  v241:bool = compare.eq(v239,v240)'),"state import parameter is dtype0");
need(state.includes('v327:u64 = call(s_312,node_320) {"function":"tensor_dtype"}\n  v328:u64 = const() {"value":0}\n  v329:bool = compare.eq(v327,v328)'),"state import all values dtype0");
need(state.indexOf("block beginValidate(")<state.indexOf("block retainBegin(")&&state.indexOf("block retainBegin(")<state.indexOf("block releaseBegin(")&&state.indexOf("block releaseBegin(")<state.indexOf("block writeBegin("),"validate retain release write source order");
function has(role,text,label){need(raw[role].includes(text),label);}
has("mainPublicDir:optim.py",'__all__ = ["SGD"]',"main publicSGD only");
need(!/^class AdamW\b/m.test(raw["mainPublicDir:optim.py"]),"main noAdamW class");
has("mainPublicDir:optim.py",'commands.append((9, handle, bits))',"main direct9");
has("mainPublicDir:optim.py",'if metadata.dtype is not float32:',"main F32 parameter");
has("mainPublicDir:optim.py",'if len(metadata.shape) > 4:',"main rank0..4 parameter");
has("mainPublicDir:optim.py",'a parameter occurs more than once in the optimizer',"main duplicate refusal");
has("mainPublicDir:optim.py",'plain native SGD has no per-parameter optimizer state',"main empty state");
has("mainPublicDir:optim.py",'self._session.native.request(commands)',"main one mutation frame");
has("mainPublicDir:_native.py",'HTOPT066',"main generic optimizer wire066");
has("own:protocol",'HTOPT067',"own explicit067");
has("own:runtime",'if (dtype, width) != (0, 4):',"own public F32 boundary");
has("own:runtime",'actual_ELF_relocation_rows_per_cold") != 32638',"own3924 preciseELF");
has("own:runtime",'all_source_call_sites") != 43728',"own3924 precisecalls");
has("own:loading",'if key == "step" else 0',"own non-step state cast fixedF32");
has("own:stateio",'if (facts["dtype_code"], facts["dtype_width"]) != (0, 4):',"own imported state F32 boundary");
has("own:owned",'for index, group in enumerate(groups):',"own per-group order");
has("own:owned",'[(72, self._handles[index])]','own per-group owned step');
has("own:owned",'progress["completed_groups"].append(index)',"own committed prior-group progress");
has("own:state",'MutableMapping',"own writable state map");
has("own:options",'warnings.warn',"own duplicate warning");
function method(text,name){
 const mark="    def "+name+"(",a=text.indexOf(mark);if(a<0)throw Error("missing method "+name);
 const m=/\n    (?:def |@)/.exec(text.slice(a+mark.length));return m?text.slice(a,a+mark.length+m.index+1):text.slice(a);
}
const stateDict=method(raw["own:owned"],"state_dict"),membership=method(raw["own:owned"],"_membership_locked"),begin=method(raw["own:runtime"],"begin_locked");
need(stateDict.includes("_membership_locked")&&!stateDict.includes("_run_transactions_locked")&&!stateDict.includes("_group_transaction_locked")&&!stateDict.includes("configure_locked")&&!stateDict.includes("_native_locked"),"state_dict no pending config/state sync");
need(membership.includes("begin_locked")&&begin.includes("_drain_locked"),"state read may drain prior pending releases; not I/O-free");
has("Makefile","original current default remains3844","same function count does not identify default image");
has("mainSGDtest",'"full_optimizer_contract_qualified": False',"main bounded suite disclaims full optimizer qualification");
const legacy=JSON.parse(raw["legacy67Dir:candidate.json"]);
need(!eq(legacy.source,sc.source),"legacy67 different aggregate/source");
need(nc.actual_native_image===null,"own native identity remains unqualified template");
const controls=[],sample=forwards.main3884calls_getw_39.body;
for(const [name,s] of [
 ["argument-order",sample.replace("call(v0,v1)","call(v1,v0)")],
 ["returned-value",sample.replace("ret(v2)","ret(v1)")],
 ["callee-ABI",sample.replace('"function":"getw"','"function":"putw"')],
 ["additional-effect",sample.replace("  ret(v2)","  v3:u64 = call(v0,v1) {\"function\":\"getw\"}\n  ret(v2)")]
]){
 let refusal=null;try{validateForwarder(s);}catch(e){refusal=e.message;}
 need(refusal!==null,"NON_NATIVE exact projection refusal "+name);controls.push({name,scope:"NON_NATIVE_SOURCE_TEXT",candidate:s,refusal});
}
const findings=[
 {id:"public-scope",evidence:["mainPublicDir:optim.py","mainPublicDir:_native.py","mainSGDtest"],conclusion:"Pinned main public optim.py exposes plain F32 rank0..4 SGD only. Lower Adam/HTOPT067 source is a separate capability layer.",integration:"Preserve continuation's stateful SGD/AdamW interface; do not replace it with the narrower main object."},
 {id:"adam-reuse",evidence:"all27 complete before/after bodies and actual exported forwarder providers below",conclusion:"16 selected bodies are byte-identical;11 differ only in whole verified one-call forwarders. No selected Adam numerical body requires a duplicate merge.",limitation:"Not a full recursive closure, machine execution, or numerical comparison."},
 {id:"typed-public-state-gap",evidence:["own:runtime","own:stateio","own:loading","optimizer_state60202_command"],conclusion:"F64/mixed public use remains blocked by typed parameter/state admission and F32-only60202 import, despite existing lower F64 Adam kernels.",integration:"Derive a typed60202 successor, per-parameter moment types and independent step-type policy; preserve exact shapes, incarnation, distinct-node rules, retained state, Owner rollback and Version behavior. Extend publication/membership/load60018 and prove mixed per-group order on a newly bound64-object image."},
 {id:"separate-typed-sgd",evidence:"complete12 absent and4 changed bodies plus protocol below",conclusion:"Main includes a distinct Half/BFloat16 rank5..64 SGD-options SOURCE component absent from own3924.",integration:"Admit separately with captured mode1 error sequencing and decoder codes3/4, full aggregate/DFS/ABI/call budget and actual image checks. Do not assert inclusion in default main image from repository presence."},
 {id:"failure-boundaries",evidence:["mainPublicDir:optim.py","own:owned"],conclusion:"Main plain SGD commits all groups in one mutation frame; own stateful optimizers commit ordered groups separately and record earlier acknowledgements.",integration:"Preserve and test each documented boundary; never substitute semantics silently."},
 {id:"legacy-regression",evidence:["legacy67Dir:candidate.json","legacy67Dir:run_all.py"],conclusion:"Existing scalar67 legacy regression controller binds another source/native pair.",integration:"Reuse complete case/reference/readback programs only with explicit exact-current64 admission; do not transfer old-image qualification."},
 {id:"read-purity",evidence:["own:owned","own:runtime"],conclusion:"state_dict performs no pending configuration or state synchronization, but membership may drain existing deferred native releases.",integration:"Do not describe it as native-I/O-free."}
];
const result={
 schema:"heptatorch.optimizer.main-reconciliation-result.v1",status:"PASS_BOUNDED_SOURCE_ASSESSMENT",
 fixed_main_commit:fixed.fixed_main_commit,optimizer3924_publication:fixed.optimizer3924_publication,
 complete_reads:reads,read_count:reads.length,read_bytes:reads.reduce((n,x)=>n+x.pin.bytes,0),
 whole_own_units_read:reads.filter(x=>x.role.startsWith("unit:")).length,
 complete_plan_functions:names.length,checks,check_count:checks.length,
 adam_census:{selected:27,whole_byte_equal:16,local_forwarder_only:11},
 complete_adam_comparisons:adam,complete_forwarders:Object.values(forwards),complete_exported_targets:targets,
 complete_typed_sgd_comparisons:sgd,typed_sgd_protocol:protocol,
 complete_state_boundaries:stateBodies,complete_read_methods:{stateDict,membership,begin},
 old_regression_candidate:legacy,explicit_NON_NATIVE_controls:controls,findings,
 scope:fixed.scope,qualification:fixed.qualification,
 actual_operations:{CPython:0,Torch:0,native:0,original_payload:0,original_joblogs:0,CI:0,refs:0},production_delta:[]
};
const text=JSON.stringify(result,null,2)+"\n";
if(onCapture)await onCapture("complete-result",text);
return text;
};
}
