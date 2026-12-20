function composeMain3908SqrtSourceCut(input,U,G){
"use strict";
const checks=[];function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=raw=>U.identity(raw);
function bound(raw,p,label){need(typeof raw==="string",label+" whole text");need(same(id(raw),{bytes:p.bytes,sha256:p.sha256}),label+" whole length SHA256");need(G(raw,U)===p.blob_sha,label+" whole Git identity");return raw;}
const S=JSON.parse(input.selection);
need(S.schema==="heptatorch.public.tensor-main3908.sqrt-source-selection.v1","fixed sqrt selection schema");
need(S.logical_Square_Ready==="c9e98ef1871b97e073ceed090569eb81d6003988"&&S.Square_publication==="60f9b939a655307a00fe84bac2ac17e4fd583602","real Square production parent and source Ready");
const plan=JSON.parse(bound(input.plan,S.plan,"current3908 plan")),parent=JSON.parse(bound(input.parent_cut,S.parent_cut,"parent complete Square cut"));
need(parent.status==="PASS_COMPLETE_SELECTED_SOURCE_ONLY","parent selected-source boundary");
need(plan.complete_function_count===3908&&plan.units_planned===64&&plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732&&plan.predicted_external_call_sites<32768,"original strict current source population unchanged");
need(same(plan.source,S.source)&&same(parent.source,S.source)&&same(parent.native_image,S.native_image),"whole source/native identity lineage");
need(same(id(parent.complete_support_module),S.Owner)&&same(parent.Owner,S.Owner),"complete original Owner unchanged");
need([...parent.complete_support_module.matchAll(/^fn [^\n]+\bentry\(/gm)].length===10,"all ten complete original Owner definitions");
need(parent.complete_selected_functions.length===234,"all parent234 full bodies retained");
need(S.module_pins.length===42&&new Set(S.module_pins.map(x=>x.path)).size===42,"exact whole42 original module inputs");
const modules={},origins=[];
for(const p of S.module_pins){const actual=plan.unit_storage_receipts.find(x=>x.name===p.name);need(same(actual,p),"plan full immutable module pin "+p.name);const raw=bound(input.modules[p.name],p,p.name);need(/^[\x00-\x7f]*$/.test(raw),"ASCII offset semantics "+p.name);modules[p.path]=raw;origins.push(p);}
const parentBy=Object.fromEntries(parent.complete_selected_functions.map(x=>[x.name,x])),selected=[],seen=new Set(),added=[];
function header(body,name){const h=body.slice(0,body.indexOf("\n"));const m=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)$/.exec(h);need(!!m&&m[1]===name,"real typed entry definition "+name);const args=m[2]?m[2].split(",").map(x=>{const a=/^[A-Za-z_][A-Za-z0-9_]*:([A-Za-z_][A-Za-z0-9_]*)$/.exec(x);need(!!a,"argument ABI "+name+" "+x);return a[1];}):[];const results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(",").sort():[];need(results.concat(effects).every(x=>/^[A-Za-z_][A-Za-z0-9_]*$/.test(x)),"result/effects ABI "+name);return{header:h,ABI:[args,results,effects],entry:m[5]};}
for(const e of S.selected_functions){need(!seen.has(e.name),"unique complete function "+e.name);seen.add(e.name);const raw=modules[e.module_path];need(typeof raw==="string","full original module available "+e.name);const matches=[...raw.matchAll(new RegExp("^fn "+e.name+"\\([^\\n]*\\bentry\\([^\\n]*$","gm"))];need(matches.length===1&&matches[0].index===e.offset,"unique complete definition at fixed offset "+e.name);const end=raw.indexOf("\nend\n",e.offset);need(end>e.offset,"full function end "+e.name);const body=raw.slice(e.offset,end+5);need(same(id(body),{bytes:e.bytes,sha256:e.sha256}),"whole selected original body "+e.name);const unit=plan.unit_roster.find(x=>x.path===e.module_path);need(!!unit&&unit.complete_defined_function_order.includes(e.name),"fixed actual emitted function roster "+e.name);const hp=header(body,e.name);if(parentBy[e.name]){need(parentBy[e.name].body===body,"complete prior body unchanged "+e.name);need(same(parentBy[e.name].ABI,hp.ABI),"complete prior ABI unchanged "+e.name);}else added.push(e.name);const mult={};for(const m of body.matchAll(/"function":"([^"]+)"/g))mult[m[1]]=(mult[m[1]]||0)+1;selected.push({name:e.name,module:"tools/current_runtime/main3884_call_forwarders_source_v1/"+e.module_path,offset:e.offset,body,...id(body),...hp,callees:Object.keys(mult).sort(),complete_callee_multiplicities:Object.keys(mult).sort().map(n=>[n,mult[n]])});}
need(selected.length===279&&S.complete_selected_function_count===279&&added.length===45&&S.additional_function_count===45,"279 full source bodies with exact45 additions");
for(const p of parent.complete_selected_functions)need(seen.has(p.name),"prior complete function retained "+p.name);
const by=Object.fromEntries(selected.map(x=>[x.name,x])),edges=[];
function chain(role,ns){for(let i=1;i<ns.length;i++){const a=ns[i-1],b=ns[i];need(!!by[a]&&!!by[b],role+" complete endpoints "+i);need(by[a].callees.includes(b),role+" actual direct call "+a+" -> "+b);edges.push({role,from:a,to:b});}}
for(const [role,ns]of Object.entries(S.complete_routes)){if(["UA","canonical","arithmetic","lifetime"].includes(role))continue;chain(role,ns);}
for(const [role,ns]of Object.entries(S.complete_routes.UA)){chain("UA."+role,ns);chain("UA-entry."+role,[S.complete_routes.outer.at(-1),ns[0]]);}
for(const role of ["canonical","arithmetic","lifetime"])for(const n of S.complete_routes[role])need(!!by[n],role+" complete source node "+n);
for(const pair of S.complete_additional_edges)chain("exact branch call",pair);
for(const [role,name,...snippets]of S.complete_branch_evidence)for(let i=0;i<snippets.length;i++)need(by[name].body.includes(snippets[i]),"whole bound body branch "+role+"/"+i);
need(same(S.public_request,[3,11])&&S.created_kind===11,"public3/op11 and legacy node kind11 fixed");
const callees=[...new Set(selected.flatMap(x=>x.callees))].sort(),unexpanded=callees.filter(n=>!by[n]);
return{schema:"heptatorch.public.tensor-main3908.sqrt-complete-source-cut.v1",status:"PASS_COMPLETE_SELECTED_SOURCE_ONLY",
logical_Square_Ready:S.logical_Square_Ready,Square_publication:S.Square_publication,source:S.source,native_image:S.native_image,original_fixed_plan:S.plan,original_parent_cut:S.parent_cut,original_parent_cut_parts:S.parent_cut_parts,source_population:S.source_population,
request:S.public_request,created_kind:S.created_kind,complete_module_origins:origins,complete_selected_functions:selected,additional_complete_function_names:added,complete_explicit_routes:S.complete_routes,complete_additional_edges:S.complete_additional_edges,complete_direct_call_edges:edges,complete_branch_evidence:S.complete_branch_evidence,
Owner:S.Owner,complete_support_module:parent.complete_support_module,unexpanded_unchanged_callees:unexpanded,original_builder_limits:plan.unchanged_original_builder_limits,original_packing_limits:plan.unchanged_original_packing_limits,
finite_forward:"sqrtf(x) via exact original isqrt64 and packf",finite_backward:"divf(g,mulf(1073741824,rounded_output_word))",Saved:"output at descriptor+296; original retained parent node and separate Storage/Version snapshot",original_errors:{released_legacy_graph:10,version_mismatch:6,invalid_Saved:9},
scope:{HIA_modified:false,whole_transitive_closure_claimed:false,all_selected_bodies_complete:true,all_module_bytes_verified:true,all234_prior_function_bodies_unchanged:true,original_Owner_unchanged:true,actual_native_executed:false,actual_Torch_executed:false,nonfinite_runtime_equivalence:false,actual_lifecycle_qualified:false,full_frontend_qualified:false},
complete_source_checks:checks};
}