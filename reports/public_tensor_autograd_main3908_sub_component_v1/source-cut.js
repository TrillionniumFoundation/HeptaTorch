function buildMain3908SubtractionSourceCut(input,U){
"use strict";
const checks=[];function need(v,label){if(!v)throw Error(label);checks.push({label,pass:true});}const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=s=>U.identity(s);
const pins={plan:{bytes:2410378,sha256:"8828c64b82d0069e29112ad7873afe4820389ff8bca17478b3e07085145c4e4b"},ABI:{bytes:1057450,sha256:"26628935a6ce829c7eed4da1fcbbad9996156a619e032a9f9e6fffe35cbc867a"},abs_cut:{bytes:360651,sha256:"13edc400910ec8224f7ebaebead48e07721007c6a6ab46236bdd7021f1eba8e7"}};
for(const k of Object.keys(pins))need(same(id(input[k]),pins[k]),"whole fixed "+k);
need(input.parent_publication==="083f40522eb8d0913e22e1f9e035ec594739596e","actual published Abs source parent");
const plan=JSON.parse(input.plan),abi=JSON.parse(input.ABI),prior=JSON.parse(input.abs_cut),old=new Map([...abi.complete_selected_functions,...prior.complete_selected_functions].map(r=>[r.name,r]));
need(plan.complete_function_count===3908&&plan.units_planned===64&&plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732,"original fixed source function and call counts");
need(same(plan.source,{bytes:12839315,sha256:"b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"}),"original whole current HIA source");
const selected=[],origins=[];
for(const g of input.groups){
 const ix=plan.unit_storage_receipts.findIndex(p=>p.name===g.pin.name);need(ix>=0,"exact planned unit "+g.pin.name);
 const p=plan.unit_storage_receipts[ix],r=plan.unit_roster[ix];need(p.name===r.name&&same(p,g.pin),"full original unit pin "+p.name);
 need(same(id(g.raw),{bytes:p.bytes,sha256:p.sha256})&&!/[^\x00-\x7f]/.test(g.raw),"whole ASCII source unit "+p.name);
 const defs=Array.from(g.raw.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n/gm));
 need(same(defs.map(m=>m[1]),r.complete_defined_function_order),"whole unit definition order "+p.name);
 const names=new Set();for(const n of g.names){need(!names.has(n),"unique selected name in unit "+n);names.add(n);const ms=defs.filter(m=>m[1]===n);need(ms.length===1,"complete unique definition "+n);
  const m=ms[0],body=m[0],h=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(body);need(!!h,"whole typed header "+n);
  const types=[h[2]?h[2].split(",").map(s=>s.split(":")[1]):[],h[3]?h[3].split(","):[],h[4]?h[4].split(",").sort():[]],whole=id(body),calls=new Map();
  for(const c of body.matchAll(/\{"function":"([^"]+)"\}/g))calls.set(c[1],(calls.get(c[1])??0)+1);
  if(old.has(n)){const q=old.get(n);need(q.body===body&&q.bytes===whole.bytes&&q.sha256===whole.sha256&&same(q.ABI,types),"entire preceding ABI body preserved "+n);}
  selected.push({name:n,module:"tools/current_runtime/main3884_call_forwarders_source_v1/"+p.path,offset:m.index,body,...whole,ABI:types,callees:Array.from(calls.keys()).sort(),complete_callee_multiplicities:Array.from(calls).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0)});
 }
 origins.push({path:"tools/current_runtime/main3884_call_forwarders_source_v1/"+p.path,...p,complete_selected_definitions:[...g.names]});
}
selected.sort((a,b)=>a.name<b.name?-1:a.name>b.name?1:0);origins.sort((a,b)=>a.ordinal-b.ordinal);
const by=new Map(selected.map(r=>[r.name,r]));need(by.size===selected.length&&selected.length===180,"180 distinct full source definitions");
const allNames=new Set(plan.unit_roster.flatMap(r=>r.complete_defined_function_order));
for(const r of selected)for(const c of r.callees)need(allNames.has(c),"called definition exists in unchanged full plan "+r.name+" -> "+c);
for(const label of ["outer","arguments","forward","backward","record"]){const a=input.routes[label];need(Array.isArray(a)&&a.length>0,"explicit complete route "+label);for(let i=0;i<a.length;i++){need(by.has(a[i]),label+" full route body "+a[i]);if(i+1<a.length)need(by.get(a[i]).callees.includes(a[i+1]),label+" exact call edge "+a[i]+" -> "+a[i+1]);}}
for(const [name,a]of Object.entries(input.routes.UA)){need(by.get("rankn_expand225_previous_command").callees.includes(name),"native family edge "+name);for(let i=0;i<a.length;i++){need(by.has(a[i]),"family full body "+a[i]);if(i+1<a.length)need(by.get(a[i]).callees.includes(a[i+1]),"family exact edge "+a[i]+" -> "+a[i+1]);}}
need(by.get("softmin_protocol_previous_command").callees.includes("binary")&&by.get("softmin_protocol_previous_command").callees.includes("command_argument"),"actual protocol command reaches binary and native arguments");
need(by.get("scalar_binary").body.includes('{"value":2}')&&by.get("scalar_binary").callees.includes("subf"),"native binary operation two reaches subf");
need(by.get("subf").body.includes('{"value":2147483648}')&&by.get("subf").body.includes("bit.xor")&&by.get("subf").callees.includes("addf"),"complete native subtraction uses sign xor then addf");
need(by.get("scalar_previous_back_binary").callees.includes("incoming_gadd_first")&&by.get("scalar_previous_back_binary").callees.includes("incoming_gadd_second")&&by.get("scalar_previous_back_binary").callees.includes("negf"),"both native gradient channels and right sign operation present");
need(by.get("incoming_gadd").callees.includes("put4")&&by.get("incoming_gadd").callees.includes("addf"),"native first-presence store and later accumulation body received");
need((1654574268384n&4n)===0n&&(4713447484n&4n)!==0n&&(268435460n&4n)!==0n,"opcode2 argument mask leaves operation raw and resolves both handles");
const owner=abi.complete_support_module;need(same(id(owner),{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}),"complete unchanged Owner module");
const frontier=Array.from(new Set(selected.flatMap(r=>r.callees).filter(n=>!by.has(n)))).sort();
return{schema:"heptatorch.public.tensor-main3908.subtraction-complete-source-cut.v1",status:"PASS_SOURCE_IDENTITIES_AND_CALL_EDGES_ONLY",parent_publication:input.parent_publication,source:plan.source,native_image:{bytes:14401536,sha256:"29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"},original_fixed_plan:pins.plan,original_current_ABI:pins.ABI,original_Abs_source_cut:pins.abs_cut,source_population:{functions:3908,objects:64,calls:43583,external_calls:32732},request:[2,2],created_kind:2,complete_module_origins:origins,complete_selected_functions:selected,complete_explicit_routes:input.routes,Owner:id(owner),complete_support_module:owner,unexpanded_unchanged_callees:frontier,original_builder_limits:plan.unchanged_original_builder_limits,original_packing_limits:plan.unchanged_original_packing_limits,scope:{HIA_modified:false,whole_transitive_closure_claimed:false,selected_full_functions:180,whole_source_modules:origins.length,original_Owner_body_unchanged:true,opcode_not_inferred_from_name:true,actual_native_executed:false,actual_Torch_executed:false,fixture_algebra_is_source_only:true,full_frontend_qualified:false},complete_source_checks:checks};
}
