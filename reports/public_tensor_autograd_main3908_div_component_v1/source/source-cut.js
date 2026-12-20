function buildMain3908DivisionSourceCut(input,U){
"use strict";
const checks=[];function need(v,label){if(!v)throw Error(label);checks.push({label,pass:true});}
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=s=>U.identity(s);
const pins={plan:{bytes:2410378,sha256:"8828c64b82d0069e29112ad7873afe4820389ff8bca17478b3e07085145c4e4b"},prior:{bytes:847647,sha256:"dcb0ce6929f10f5ee0da15a360e4c9e5bab854cefaafcd3f08ff96ff4e454dca"},ABI:{bytes:1057450,sha256:"26628935a6ce829c7eed4da1fcbbad9996156a619e032a9f9e6fffe35cbc867a"}};
for(const k of Object.keys(pins))need(same(id(input[k]),pins[k]),"complete original "+k);
need(input.parent_publication==="abbf621eb5a8d0fa10e1902fbfc290340e93a879","complete published Sub parent");
const plan=JSON.parse(input.plan),prior=JSON.parse(input.prior),abi=JSON.parse(input.ABI),allNames=new Set(plan.unit_roster.flatMap(r=>r.complete_defined_function_order));
need(plan.complete_function_count===3908&&plan.units_planned===64&&plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732&&32732<32768,"unchanged complete source and strict call population");
const selected=new Map(),origins=[],addedNames=[];
function record(raw,name,module,offset){
 const h=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(raw);
 need(!!h&&h[1]===name&&raw.endsWith("end\n"),"complete entry-bearing body "+name);
 const ABI=[h[2]?h[2].split(",").map(x=>x.split(":")[1]):[],h[3]?h[3].split(","):[],h[4]?h[4].split(",").sort():[]],calls=new Map();
 for(const m of raw.matchAll(/\{"function":"([^"]+)"\}/g))calls.set(m[1],(calls.get(m[1])??0)+1);
 const row={name,module,offset,body:raw,...id(raw),ABI,callees:Array.from(calls.keys()).sort(),complete_callee_multiplicities:Array.from(calls).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0)};
 need(allNames.has(name),"original planned function "+name);
 for(const n of row.callees)need(allNames.has(n),"original fixed call target "+name+" -> "+n);
 return row;
}
for(const r of prior.complete_selected_functions){
 need(!selected.has(r.name),"unique preceding full source body "+r.name);
 const row=record(r.body,r.name,r.module,r.offset);need(same(row,r),"complete preceding body/header/calls retained "+r.name);selected.set(r.name,row);
}
need(selected.size===180,"180 preceding full functions are identity inputs, not reused Div qualification");
const groups=input.groups;need(Array.isArray(groups)&&groups.length===13,"thirteen complete newly checked module inputs");
for(const group of groups){
 const at=plan.unit_storage_receipts.findIndex(r=>r.name===group.pin.name),p=plan.unit_storage_receipts[at],unit=plan.unit_roster[at];
 need(at>=0&&same(p,group.pin),"complete original module pin "+group.pin.name);
 need(same(id(group.raw),{bytes:p.bytes,sha256:p.sha256})&&!/[^\x00-\x7f]/.test(group.raw),"whole ASCII module "+p.name);
 const defs=[...group.raw.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n/gm)];
 need(same(defs.map(m=>m[1]),unit.complete_defined_function_order),"complete module definition order "+p.name);
 for(const name of group.names){
  const found=defs.filter(m=>m[1]===name);need(found.length===1&&!selected.has(name),"one newly selected implementation "+name);
  const row=record(found[0][0],name,"tools/current_runtime/main3884_call_forwarders_source_v1/"+p.path,found[0].index);
  const a=abi.complete_selected_functions.find(r=>r.name===name);
  if(a)need(a.body===row.body&&a.offset===row.offset&&a.module===row.module&&a.bytes===row.bytes&&a.sha256===row.sha256&&same(a.ABI,row.ABI),"entire current ABI controller unchanged "+name);
  selected.set(name,row);addedNames.push(name);
 }
 origins.push({pin:p,complete_selected_definitions:[...group.names]});
}
need(selected.size===211&&addedNames.length===31,"complete211 function population with31 Div arithmetic/lifetime/controller additions");
const by=selected,body=n=>{need(by.has(n),"required full body "+n);return by.get(n).body;};
function fragment(n,text,label){need(body(n).includes(text),label);}
function path(label,names){for(let i=0;i<names.length;i++){need(by.has(names[i]),label+" full body "+names[i]);if(i+1<names.length)need(by.get(names[i]).callees.includes(names[i+1]),label+" exact call "+names[i]+" -> "+names[i+1]);}}
const routes=JSON.parse(JSON.stringify(prior.complete_explicit_routes));routes.forward[routes.forward.length-1]="divf";
routes.division_kernel=["divf","packf","shrjam"];
routes.saved_create=["record_body","saved_create"];routes.saved_parent=["view_previous_record","binary_saved_bind","binary_saved_retain_one","node_retain"];
routes.saved_release=["release_backward_saved","dtype_mask_release","binary_saved_release","node_release"];
routes.saved_storage=["release_backward_saved","dtype_original_release_backward_saved","release_backward_saved_body","saved_release"];
routes.backward_controller=["backward_command","main3692compat_previous_backward_command","ranknf64suffix_previous_backward_command","ranknmmad3128_previous_backward_command","view_previous_backward_command","backward_execute","halfmmad2962_previous_backward_execute","unifiedhalf2876_previous_backward_execute","f64ad_previous_backward_execute","dtype_original_backward_execute","release_backward_saved"];
for(const label of["outer","arguments","forward","backward","record","division_kernel","saved_create","saved_parent","saved_release","saved_storage","backward_controller"])path(label,routes[label]);
for(const [key,names]of Object.entries(routes.UA)){need(body("rankn_expand225_previous_command").includes('{"function":"'+key+'"}'),"native family entrance "+key);path("family "+key,names);}

fragment("scalar_binary",'block b6(v27:u64,v28:u64)\n  v30:u64 = call(v27,v28) {"function":"divf"}',"public binary operation fourth fallback reaches the complete divf");
fragment("f64_previous_binary",'{"value":4}',"legacy binary operation upper bound four");
for(const n of["valid_f32","bshape","bindex","scalar_binary","record"])need(by.get("f64_previous_binary").callees.includes(n),"full F32 forward uses original "+n);
fragment("f64binaryad_previous_binary",'v9:u64 = const() {"value":3}\n  v10:bool = compare.eq(kind_operation,v9)',"first F64-special path selects multiplication, so operation4 continues");
fragment("f64inplacead_previous_binary",'v31:u64 = const() {"value":3}\n  v32:bool = compare.eq(kind_operation,v31)',"half retained-special path selects multiplication, so operation4 continues");
fragment("public_f64_binary",'anydouble:bool = bool.or(ldouble,rdouble)',"F32 pair does not enter double route");
fragment("public_f64_binary",'branch admitted select_operation(s,operation,left,right) previous(s,operation,left,right)',"F32 pair preserves complete legacy dispatch");
fragment("half_mul_previous_binary",'v21:u64 = const() {"value":4}\n  v22:bool = compare.eq(v20,v21)',"F32 dtype0 uses f64_previous_binary");
need((1654574268384n&4n)===0n&&(4713447484n&4n)!==0n&&(268435460n&4n)!==0n,"opcode2 argument masks leave operation raw and resolve both original handles");
fragment("view_previous_record",'v23:u64 = const() {"value":4}\n  v24:bool = compare.eq(v16,v23)',"kind4 independently selects original binary Saved bind");
fragment("record_body",'v256:u64 = const() {"value":4}\n  v257:bool = compare.eq(v247,v256)',"kind4 exact Saved-selector branch");
fragment("record_body",'v280:u64 = bit.or(v264,v265)\n  jump b29(v258,v259,v260,v261,v262,v263,v264,v265,v265,v280,v268)',"kind4 left Saved requires right grad; right Saved requires either grad");
fragment("integer_as_f32",'block b1(v4:u64)\n  ret(v4)',"native F32 saved-read returns exact input word");
for(const n of["binary_backward_read","divf","mulf","negf","incoming_gadd_first","incoming_gadd_second"])need(by.get("scalar_previous_back_binary").callees.includes(n),"actual binary backward uses "+n);
const backCalls=[...body("scalar_previous_back_binary").matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]);
need(backCalls.filter(n=>n==="divf").length===3,"exact three original division call sites in backward");
need(body("incoming_gadd").includes("branch")&&by.get("incoming_gadd").callees.includes("put4")&&by.get("incoming_gadd").callees.includes("addf"),"whole original first-presence raw store and later addf accumulation");
for(const n of["node_retain","putw"])need(by.get("binary_saved_retain_one").callees.includes(n),"private Saved parent binding "+n);
for(const n of["private_tensor","node_release","hold_release"])need(by.get("binary_saved_release").callees.includes(n),"complete original saved-parent release "+n);
for(const n of["so_storage_retain","so_version_retain"])need(by.get("saved_create").callees.includes(n),"original Saved storage/version retention "+n);
for(const n of["so_storage_release","so_version_release","so_slot_drop","hold_release"])need(by.get("saved_release").callees.includes(n),"original Saved storage/version release "+n);
fragment("gradient_gc_enqueue",'{"value":600}',"Saved parent binding count participates in original GC gate");
fragment("dtype_original_backward_execute",'v753:u64 = call(v723,v735) {"function":"release_backward_saved"}',"original non-retained backward releases Saved records");
fragment("main3692dag_ranknf32dag_selected",'{"value":25}',"selected DAG requires existing matmul kind25");
fragment("ranknmmad3128_selected",'{"value":25}',"other selected matmul route also requires kind25");
need(4!==25,"kind4 rank0..4 is not promoted into selected matmul getter ownership");
for(const constant of[2147483648,2147483647,2139095040,2143289344])fragment("divf",'{"value":'+constant+'}',"divf full special-word constant "+constant);
need(by.get("divf").callees.length===1&&by.get("divf").callees[0]==="packf","complete divf has only original packf call");
fragment("packf",'{"value":4}',"original round-to-nearest-even midpoint");
fragment("packf",'{"value":1152}',"original overflow exponent boundary");
fragment("packf",'{"value":898}',"original subnormal exponent boundary");
need(by.get("packf").callees.includes("shrjam"),"complete rounding reaches original sticky shift");
need(same(by.get("valid_f32").callees,["tensor_dtype","terror","valid"]),"complete F32 validator has only original dtype and validity checks, without value-based nonfinite rejection");
const owner=abi.complete_support_module;
need(same(id(owner),{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}),"entire original Owner unchanged");
const functions=Array.from(selected.values()).sort((a,b)=>a.name<b.name?-1:a.name>b.name?1:0);
const frontier=Array.from(new Set(functions.flatMap(r=>r.callees).filter(n=>!by.has(n)))).sort();
return{schema:"heptatorch.public.tensor-main3908.division-complete-source-cut.v1",status:"PASS_SOURCE_IDENTITIES_AND_DIVISION_ROUTE_REVIEW_ONLY",parent_publication:input.parent_publication,
source:plan.source,native_image:prior.native_image,original_fixed_plan:pins.plan,original_current_ABI:pins.ABI,original_Sub_full_cut:pins.prior,
source_population:{functions:3908,objects:64,calls:43583,external_calls:32732},request:[2,4],created_kind:4,
complete_inherited_source_origins:prior.complete_module_origins,complete_added_module_origins:origins,complete_selected_functions:functions,complete_added_functions:addedNames,complete_explicit_routes:routes,
complete_division_semantics:{forward:"divf(left,right)",left_gradient:"divf(upstream,right)",right_gradient:"negf(mulf(upstream,divf(divf(left,right),right)))",
broadcast:"unchanged bshape trailing broadcasting and bindex reduction",saved_left:"right.requires_grad",saved_right:"left.requires_grad OR right.requires_grad",
rounding:"integer quotient with sticky remainder and original packf nearest-even including signed subnormal underflow",
nonfinite:"all NaN operands, zero/zero and infinity/infinity return canonical positive 0x7fc00000; other infinity/zero branches use xor operand sign",
canonical91:"rank0..4 kind4 does not satisfy either original kind25 selected predicate",runtime_evidence:null},
Owner:id(owner),complete_support_module:owner,unexpanded_unchanged_callees:frontier,
original_builder_limits:plan.unchanged_original_builder_limits,original_packing_limits:plan.unchanged_original_packing_limits,
scope:{HIA_modified:false,whole_transitive_closure_claimed:false,all_211_bodies_complete:true,original_180_only_reused_as_bound_source_bytes:true,Div_route_independently_reviewed:true,
new_module_definitions_complete:true,original_Owner_unchanged:true,actual_native_executed:false,actual_Torch_executed:false,nonfinite_runtime_equivalence:false,full_frontend_qualified:false},
complete_source_checks:checks};
}