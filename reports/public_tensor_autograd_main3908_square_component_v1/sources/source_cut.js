function composeMain3908SquareSourceCut(input,U,T,G){
"use strict";
const checks=[];function need(v,label){if(!v)throw Error(label);checks.push({label,pass:true});}
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=s=>U.identity(s);
function bound(raw,p,label){need(typeof raw==="string",label+" complete raw");const x=id(raw);need(x.bytes===p.bytes&&x.sha256===p.sha256,label+" complete bytes SHA");need(G.gitBlob(T.encode(raw))===p.blob_sha,label+" complete Git");return raw;}
const S=JSON.parse(input.selection);
need(S.schema==="heptatorch.public.tensor-main3908.square-source-selection.v1","exact source selection");
need(S.Div_publication===null&&S.logical_Div_ready==="b14fc408073ca56b5da9b80cf6c91045bae62d80","logical parent only, no invented publication");
const plan=JSON.parse(bound(input.plan,S.plan,"plan")),abi=JSON.parse(bound(input.ABI,S.current_ABI,"current ABI")),div=JSON.parse(bound(input.Div_cut,S.Div_cut,"Div source cut"));
bound(input.Owner,S.Owner,"unchanged complete Owner");
need(plan.units_planned===64&&plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732&&plan.predicted_external_call_sites<32768,"unaltered current source population and strict gate");
need(same(plan.source,div.source)&&same(abi.source,div.source),"source identities agree");
need(input.Owner===abi.complete_support_module&&input.Owner===div.complete_support_module,"entire original Owner common to all sources");
need([...input.Owner.matchAll(/^fn [^\n]+\bentry\(/gm)].length===10,"all ten Owner definitions remain complete");
const inherited=new Map();
for(const row of [...abi.complete_selected_functions,...div.complete_selected_functions]){
 if(inherited.has(row.name))need(inherited.get(row.name).body===row.body,"same complete inherited body "+row.name);
 else inherited.set(row.name,row);
}
function header(body,name){
 const h=body.slice(0,body.indexOf("\n")),m=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)$/.exec(h);
 need(!!m&&m[1]===name,"typed real definition header "+name);
 const args=m[2]?m[2].split(",").map(x=>{const a=/^[A-Za-z_][A-Za-z0-9_]*:([A-Za-z_][A-Za-z0-9_]*)$/.exec(x);need(!!a,"typed argument "+name+" "+x);return a[1];}):[];
 const results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(",").sort():[];
 need(results.every(x=>/^[A-Za-z_][A-Za-z0-9_]*$/.test(x))&&effects.every(x=>/^[A-Za-z_][A-Za-z0-9_]*$/.test(x)),"ASCII result effect tokens "+name);
 return {header:h,ABI:[args,results,effects],entry:m[5]};
}
const modules={},origins=[];
need(S.module_pins.length===38&&new Set(S.module_pins.map(p=>p.name)).size===38,"exact selected module population");
for(const p of S.module_pins){const original=plan.unit_storage_receipts.find(x=>x.name===p.name);need(!!original&&same(original,p),"complete fixed module pin "+p.name);const raw=bound(input.modules[p.name],p,"module "+p.name);need(/^[\x00-\x7f]*$/.test(raw),"whole ASCII HIA module "+p.name);modules[p.path]=raw;origins.push(p);}
const selected=[],seen=new Set(),added=[];
for(const e of S.selected_functions){
 need(!seen.has(e.name),"unique selected function "+e.name);seen.add(e.name);
 const raw=modules[e.module_path];need(typeof raw==="string","selected module available "+e.name);
 const matches=[...raw.matchAll(new RegExp("^fn "+e.name+"\\([^\\n]*\\bentry\\([^\\n]*$","gm"))];need(matches.length===1,"one complete definition not external "+e.name);
 const start=matches[0].index,end=raw.indexOf("\nend\n",start);need(end>=start&&start===e.offset,"exact complete source offset "+e.name);
 const body=raw.slice(start,end+5);need(same(id(body),{bytes:e.bytes,sha256:e.sha256}),"whole original function identity "+e.name);
 const hp=header(body,e.name),u=plan.unit_roster.find(x=>x.path===e.module_path);
 need(!!u&&u.complete_defined_function_order.includes(e.name),"original unit roster includes definition "+e.name);
 const old=inherited.get(e.name);if(old){need(old.body===body,"inherited original complete body unchanged "+e.name);if(old.ABI)need(same(old.ABI,hp.ABI),"inherited typed ABI unchanged "+e.name);}else added.push(e.name);
 const mult={};for(const m of body.matchAll(/"function":"([^"]+)"/g))mult[m[1]]=(mult[m[1]]||0)+1;
 selected.push({name:e.name,module:"tools/current_runtime/main3884_call_forwarders_source_v1/"+e.module_path,offset:start,body,...id(body),...hp,callees:Object.keys(mult).sort(),complete_callee_multiplicities:Object.keys(mult).sort().map(n=>[n,mult[n]])});
}
need(selected.length===234&&added.length===15,"complete square route selection and new source bodies");
const by=Object.fromEntries(selected.map(x=>[x.name,x])),edgeRows=[];
function chain(role,ns){for(let i=1;i<ns.length;i++){need(!!by[ns[i-1]]&&!!by[ns[i]],role+" full endpoint "+i);need(by[ns[i-1]].callees.includes(ns[i]),role+" original direct call "+ns[i-1]+" -> "+ns[i]);edgeRows.push({role,from:ns[i-1],to:ns[i]});}}
for(const k of ["outer","arguments","parameterized","unary","backward","accumulation","record","saved_create","saved_storage","saved_release","backward_controller"])chain(k,S.complete_routes[k]);
for(const [k,v]of Object.entries(S.complete_routes.UA)){chain("UA."+k,v);chain("UA bridge."+k,[S.complete_routes.outer.at(-1),v[0]]);}
const snippets={
public3:["softmin_protocol_previous_command",'v465:u64 = const() {"value":3}\n  v466:bool = compare.eq(v458,v465)\n  branch v466 b27(', '"function":"native_parameterized_elu_unary"'],
f32selector:["half_sign_previous_unary",'uc_squareop:u64 = const() {"value":16}\n  uc_issquare:bool = compare.eq(uc_os,uc_squareop)\n  branch uc_issquare unified_square_native', 'uc_ysn:u64 = call(uc_ssn,uc_xsn) {"function":"opt_in_square_f32"}'],
forward:["opt_in_square_f32",'squared:u64 = call(w,w) {"function":"mulf"}','value:u64 = select(nan,quieted,squared)','op2:u64 = const() {"value":51}','rr:u64 = call(sr2,yr2,op2,xr2,zr2) {"function":"record"}'],
backward:["leaky_relu_previous_apply_node",'square_op:u64 = const() {"value":51}','is_square:bool = compare.eq(v5,square_op)','branch square2 square_backward','rs:u64 = call(ss,ys) {"function":"opt_in_square_f32_backward"}'],
orderedGradient:["opt_in_square_f32_gradient_word",'two:u64 = const() {"value":1073741824}','tx:u64 = call(two,xo) {"function":"mulf"}','product:u64 = call(gm,tm) {"function":"mulf"}','word:u64 = const() {"value":4290772992}'],
savedInput:["record_body",'square_saves_input:bool = compare.eq(v357,square_op)','unary_saves_input:bool = bool.or(square_saves_input,abs_saves_input)','"function":"saved_create"','"function":"node_retain"'],
firstWrite:["incoming_gadd",'v143:bool = compare.eq(v141,v142)\n  branch v143 b13','v169:u64 = call(v144,v152,v148) {"function":"put4"}','v181:u64 = call(v180,v174) {"function":"addf"}'],
canonicalRoot:["main3692dag_ranknf32dag_selected",'v8:u64 = const() {"value":25}\n  v9:bool = compare.eq(v7,v8)'],
canonicalGetter:["gradient_get_public",'v6:u64 = const() {"value":4}','"function":"ranknmmad3128_previous_gradient_get_public"'],
nonfinite:["opt_in_square_strided_gradient_word",'branch both priority(s,y,index,g,x) ordinary(g,x)','"function":"native_gradient_mul_priority"','"function":"opt_in_square_f32_gradient_word"']
};
for(const [role,[name,...parts]]of Object.entries(snippets))for(let i=0;i<parts.length;i++)need(by[name].body.includes(parts[i]),"complete source branch "+role+" "+i);
const nonfiniteEdges=[["native_gradient_mul_priority","native_gradient_mul_axis_order"],["native_gradient_mul_priority","native_gradient_axis_coordinate"],["native_gradient_mul_priority","half_mul_float_priority"],["native_gradient_mul_axis_order","native_gradient_mul_compare_axes"]];
for(const pair of nonfiniteEdges)chain("original nonfinite priority",pair);
const callees=Array.from(new Set(selected.flatMap(x=>x.callees))).sort(),unexpanded=callees.filter(n=>!by[n]);
return{
schema:"heptatorch.public.tensor-main3908.square-complete-source-cut.v1",status:"PASS_COMPLETE_SELECTED_SOURCE_ONLY",
logical_Div_ready:S.logical_Div_ready,Div_publication:null,source:div.source,native_image:div.native_image,
original_fixed_plan:S.plan,original_current_ABI:S.current_ABI,original_Div_full_cut:S.Div_cut,
source_population:S.source_population,request:S.public_request,created_kind:S.created_kind,
complete_module_origins:origins,complete_selected_functions:selected,additional_complete_function_names:added,
complete_explicit_routes:S.complete_routes,complete_direct_call_edges:edgeRows,
Owner:abi.Owner,complete_support_module:input.Owner,unexpanded_unchanged_callees:unexpanded,
original_builder_limits:plan.unchanged_original_builder_limits,original_packing_limits:plan.unchanged_original_packing_limits,
finite_forward:"mulf(x,x)",finite_backward:"mulf(g,mulf(0x40000000,x))",
scope:{HIA_modified:false,whole_transitive_closure_claimed:false,all_selected_bodies_complete:true,all_module_bytes_verified:true,all_prior_function_bodies_unchanged:true,original_Owner_unchanged:true,actual_native_executed:false,actual_Torch_executed:false,nonfinite_runtime_equivalence:false,full_frontend_qualified:false},
complete_source_checks:checks
};
}