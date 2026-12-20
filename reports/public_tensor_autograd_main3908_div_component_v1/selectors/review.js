function reviewDivBackwardSelectors(input,U,T,G){
"use strict";
const checks=[],need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok)throw Error(label);};
const id=raw=>U.identity(raw),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function whole(raw,pin,label){need(typeof raw==="string",label+": whole text");const got=id(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256,label+": bytes/SHA256");need(G.gitBlob(T.encode(raw))===pin.blob_sha,label+": Git blob");return raw;}
const map=input.fixed_input;
need(map.schema==="heptatorch.public.tensor-main3908.division-backward-selector-input.v1","fixed selector schema");
need(map.parent_publication==="abbf621eb5a8d0fa10e1902fbfc290340e93a879","published complete Sub parent");
const plan=JSON.parse(whole(input.complete_plan,map.plan,"original complete 64-unit plan"));
const abi=JSON.parse(whole(input.complete_current_ABI,map.current_ABI,"complete current221 ABI"));
const cut=JSON.parse(whole(input.complete_source_cut,map.source_cut,"existing complete211 Div source cut"));
need(plan.units_planned===64&&plan.complete_function_count===3908&&plan.total_native_defined_functions===3936&&plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732,"fixed unchanged actual source population");
need(cut.scope.HIA_modified===false&&cut.scope.all_211_bodies_complete===true&&cut.scope.actual_native_executed===false,"primary source-only boundary");
need(same(map.selected_functions,["halfclone2806_selected","halfmmad2962_selected","unifiedhalf2876_selected","ranknf64suffix_chain","ranknf64prefix_previous_ranknf64suffix_chain","ranknf64prefix_chain","ranknf64suffix_local","dtype_backward_admit"]),"exact eight supplemental definitions");
need(map.modules.length===6&&Object.keys(input.complete_modules).length===6,"six exact complete source modules");
const definitions={},origins=[];
for(const pin of map.modules){
 const raw=whole(input.complete_modules[pin.name],pin,"module "+pin.name);
 need(!/[^\x00-\x7f]/.test(raw),"module "+pin.name+": exact ASCII offsets");
 const n=plan.unit_storage_receipts.findIndex(p=>p.name===pin.name);
 need(n>=0&&same(plan.unit_storage_receipts[n],pin),"module "+pin.name+": complete plan storage row");
 const row=plan.unit_roster[n],matches=[...raw.matchAll(/^fn ([^(\s]+)\([^\n]*\)[^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n/gm)];
 need(matches.length===row.functions&&same(matches.map(m=>m[1]),row.complete_defined_function_order),"module "+pin.name+": every full definition in original order");
 need(same(row.source,id(raw)),"module "+pin.name+": original roster identity");
 const selected=matches.filter(m=>map.selected_functions.includes(m[1]));
 for(const m of selected){
  need(!definitions[m[1]],"unique complete definition "+m[1]);
  const body=m[0],header=body.slice(0,body.indexOf("\n")),h=/^fn ([^(]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)$/.exec(header);
  need(!!h,"complete typed entry header "+m[1]);
  const typed=[h[2]?h[2].split(",").map(s=>s.split(":")[1]):[],h[3]?h[3].split(","):[],h[4]?h[4].split(",").sort():[]];
  need(typed[0][0]==="mutbuf"&&typed[0].slice(1).every(x=>x==="u64")&&same(typed[1],["u64"])&&same(typed[2],["read","trap","write"]),"unchanged typed selector/admit ABI "+m[1]);
  definitions[m[1]]={name:m[1],module:row.path,offset:m.index,body,...id(body),ABI:typed,complete_calls:[...body.matchAll(/call\([^\n]*\) \{"function":"([^"]+)"\}/g)].map(x=>x[1]),source_module:pin};
 }
 origins.push({complete_original_storage:pin,complete_original_roster:row,complete_definition_names:matches.map(m=>m[1])});
}
need(same(Object.keys(definitions).sort(),[...map.selected_functions].sort()),"all eight bodies received without declarations");
const D=n=>definitions[n].body,has=(n,text)=>need(D(n).includes(text),n+": "+text);
has("halfclone2806_selected",'v8:u64 = const() {"value":576}');
has("halfclone2806_selected",'v10:u64 = call(inspect_s,v9) {"function":"getw"}');
has("halfclone2806_selected",'v13:bool = compare.le(v11,v12)');
has("halfclone2806_selected",'v19:u64 = const() {"value":5}\n  v20:bool = compare.eq(v10,v19)\n  v21:u64 = const() {"value":6}\n  v22:bool = compare.eq(v10,v21)\n  v23:bool = bool.or(v20,v22)');
has("halfclone2806_selected",'v24:bool = bool.and(v13,v18)\n  v25:bool = bool.and(v24,v23)');
has("halfmmad2962_selected",'v1:u64 = call(start_s,start_node) {"function":"halfclone2806_selected"}');
has("halfmmad2962_selected",'branch v3 operation(start_s,start_node) no()');
has("halfmmad2962_selected",'block no()\n  v13:u64 = const() {"value":0}\n  ret(v13)');
has("unifiedhalf2876_selected",'selected:u64 = call(start_s,start_node) {"function":"halfclone2806_selected"}');
has("unifiedhalf2876_selected",'branch found validate(start_s,start_node) no()');
has("unifiedhalf2876_selected",'block no()\n  zero:u64 = const() {"value":0}\n  ret(zero)');
has("ranknf64suffix_chain",'"function":"ranknf64prefix_previous_ranknf64suffix_chain"');
has("ranknf64suffix_chain",'"function":"ranknf64prefix_chain"');
for(const name of ["ranknf64prefix_previous_ranknf64suffix_chain","ranknf64prefix_chain"]){
 has(name,'v1:u64 = call(start_s,start_node) {"function":"ranknf64suffix_local"}\n  v2:u64 = const() {"value":1}\n  v3:bool = compare.eq(v1,v2)\n  branch v3 parent(start_s,start_node) zero()');
}
has("ranknf64suffix_local",'v18:u64 = const() {"value":14}\n  v19:bool = compare.eq(v11,v18)\n  v20:u64 = const() {"value":15}\n  v21:bool = compare.eq(v11,v20)\n  v22:bool = bool.or(v19,v21)');
has("ranknf64suffix_local",'v66:u64 = const() {"value":4}\n  v67:bool = compare.gt(v8,v66)\n  v68:u64 = const() {"value":64}\n  v69:bool = compare.le(v8,v68)');
has("ranknf64suffix_local",'v90:bool = bool.and(v22,v65)\n  v91:bool = bool.and(v90,v67)\n  v92:bool = bool.and(v91,v69)');
has("ranknf64suffix_local",'branch v98 parent(fields_s,fields_node,v14,v17) zero()');
has("ranknf64suffix_local",'block zero()\n  v144:u64 = const() {"value":0}\n  ret(v144)');
const dtype=abi.complete_selected_functions.filter(f=>f.name==="dtype_backward_admit");
need(dtype.length===1&&dtype[0].body===D("dtype_backward_admit")&&dtype[0].offset===definitions.dtype_backward_admit.offset&&same(dtype[0].ABI,definitions.dtype_backward_admit.ABI),"complete dtype admission equals current221 original body/offset/ABI");
has("dtype_backward_admit",'v13:u64 = call(v9,v10) {"function":"tensor_dtype"}\n  v14:u64 = const() {"value":0}\n  v15:bool = compare.ne(v13,v14)\n  branch v15 b3(v9) b4(v9,v10,v11)');
has("dtype_backward_admit",'v42:u64 = call(v38,v40) {"function":"tensor_dtype"}\n  v43:u64 = call(v38,v39) {"function":"tensor_dtype"}\n  v44:bool = compare.ne(v42,v43)');
const C=Object.fromEntries(cut.complete_selected_functions.map(f=>[f.name,f]));
for(const [n,edges] of [
 ["backward_execute",["halfmmad2962_selected","halfmmad2962_previous_backward_execute"]],
 ["halfmmad2962_previous_backward_execute",["unifiedhalf2876_selected","unifiedhalf2876_previous_backward_execute"]],
 ["unifiedhalf2876_previous_backward_execute",["tensor_dtype","f64ad_previous_backward_execute"]],
 ["f64ad_previous_backward_execute",["dtype_backward_admit","dtype_original_backward_execute"]]
]){
 need(!!C[n],"primary cut complete controller "+n);
 for(const edge of edges)need(C[n].body.includes('"function":"'+edge+'"'),"unchanged controller edge "+n+" -> "+edge);
}
need(C.unifiedhalf2876_previous_backward_execute.body.includes('v5:u64 = const() {"value":4}\n  v6:bool = compare.eq(v4,v5)\n  branch v6 native(classify_s,classify_node,classify_seed,classify_retain) legacy(classify_s,classify_node,classify_seed,classify_retain)'),"F32 dtype0 takes original legacy branch");
const exclusions=[];
for(let rank=0;rank<=4;rank++)for(const kind of [4,7]){
 const dtype=0,halfEligible=(rank<=4&&(dtype===5||dtype===6)),suffixEligible=((kind===14||kind===15)&&rank>4&&rank<=64);
 need(!halfEligible&&!suffixEligible,"SOURCE predicate substitution: F32 rank"+rank+" kind"+kind);
 exclusions.push({dtype,rank,kind,half_required_dtype_5_or_6:false,suffix_required_rank_gt4:false,suffix_required_kind14_or15:false,meaning:"source conjunction exclusion only; no native execution"});
}
return{
 schema:"heptatorch.public.tensor-main3908.division-backward-selectors-source-review.v1",
 status:"PASS_COMPLETE_SOURCE_ONLY",parent_publication:map.parent_publication,
 complete_input_pins:map,complete_module_origins:origins,
 complete_eight_definitions:map.selected_functions.map(n=>definitions[n]),
 complete_lowrank_source_exclusions:exclusions,
 exact_source_conclusions:[
 "F32 dtype0 makes halfclone2806_selected zero; both half selectors take their original no branches.",
 "Both ranknf64suffix_chain alternatives require ranknf64suffix_local(root); its complete conjunction requires rank>4 and kind14/15. Div kind4 and summed kind7 rank0..4 fail those mandatory conditions.",
 "The original dtype0 legacy backward path retains dtype_backward_admit, explicit seed dtype equality, history checks and dtype_original_backward_execute.",
 "The appendix does not erase history/validation failures or claim successful backward execution; all original controller predicates remain."
 ],
 scope:{supplement_only:true,HIA_modified:false,primary_211_body_cut_unchanged:true,candidate_API_profile_fixture_unchanged:true,complete_transitive_closure_claimed:false,source_predicate_substitution:true,native_executed:false,Torch_executed:false,actual_division_qualified:false},
 complete_source_checks:checks
};
}