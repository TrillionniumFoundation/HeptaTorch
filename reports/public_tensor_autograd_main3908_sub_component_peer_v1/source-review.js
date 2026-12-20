function reviewMain3908SubSource(input, raws, U, G) {
"use strict";
const checks=[], bindings=[], routeEdges=[], anchors=[], methods=[];
function same(a,b){if(Object.is(a,b))return true;if(!a||!b||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>same(x,b[i]));if(typeof a==="object"){const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return same(ak,bk)&&ak.every(k=>same(a[k],b[k]));}return false;}
function need(ok,label,detail){const row={ordinal:checks.length,label,pass:!!ok};if(detail!==undefined)row.detail=detail;checks.push(row);if(!ok)throw Error(label);}
const id=s=>U.identity(s),read=a=>{need(typeof raws[a]==="string","whole source present "+a);return raws[a];},json=a=>JSON.parse(read(a));
function includes(body,quote,label,name){const at=body.indexOf(quote);need(at>=0,label,{function:name,quote,offset:at});anchors.push({function:name,label,offset:at,quote});}
function hia(raw,name){const starts=[...raw.matchAll(new RegExp("^fn "+name+"\\([^\\n]*\\bentry\\([^\\n]*$","gm"))];need(starts.length===1,"unique full HIA definition "+name,{matches:starts.length});const start=starts[0].index,end=raw.indexOf("\nend\n",start);need(end>=start,"complete HIA end "+name);return{body:raw.slice(start,end+5),offset:start};}
function abi(body){const h=/^fn [^(]+\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\([^\n]*\)\n/.exec(body);need(!!h,"typed HIA header");return[h[1]?h[1].split(",").map(v=>v.slice(v.indexOf(":")+1)):[],h[2]?h[2].split(","):[],h[3]?h[3].split(",").sort():[]];}
function calls(body){const m=new Map();for(const r of body.matchAll(/\bcall\([^)]*\) \{"function":"([^"]+)"\}/g))m.set(r[1],(m.get(r[1])||0)+1);return [...m].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0);}
function pyMethods(raw){const ls=raw.split("\n"),out=[],used={};let cls="",off=0;for(let i=0;i<ls.length;i++){const cm=/^class ([A-Za-z_][A-Za-z_0-9]*)/.exec(ls[i]);if(cm)cls=cm[1];const dm=/^    def ([A-Za-z_][A-Za-z_0-9]*)\(/.exec(ls[i]);if(dm){let j=i+1;while(j<ls.length&&(ls[j].trim()===""||/^ {5}/.test(ls[j])))j++;const base=cls+"."+dm[1],n=used[base]||0;used[base]=n+1;out.push({key:base+"#"+n,name:dm[1],class:cls,offset:off,body:ls.slice(i,j).join("\n").trimEnd()+"\n"});}off+=ls[i].length+1;}return out;}
try {
 need(input.schema==="heptatorch.main3908.subtraction-independent-source-input.v1","fixed independent input schema");
 need(input.parent_publication==="083f40522eb8d0913e22e1f9e035ec594739596e","actual published Abs parent");
 need(input.sources.length===53,"all fifty-three complete source objects");
 const seen=new Set();
 for(const p of input.sources){need(!seen.has(p.alias),"unique input alias "+p.alias);seen.add(p.alias);const raw=read(p.alias),got=id(raw);need(got.bytes===p.bytes&&got.sha256===p.sha256,"whole UTF8 identity "+p.alias,{expected:{bytes:p.bytes,sha256:p.sha256},actual:got});need(G(raw,U)===p.blob_sha,"whole Git blob identity "+p.alias);bindings.push({alias:p.alias,blob_sha:p.blob_sha,...got});}
 need(Object.keys(raws).length===53,"no additional input body");
 const ready=json("ready"),roster=json("roster"),cut=json("source-cut"),map=json("source-map"),plan=json("plan"),priorABI=json("current-ABI"),abs=json("abs-cut"),comp=json("composition");
 need(ready.parent_publication===input.parent_publication&&cut.parent_publication===input.parent_publication&&map.parent_publication===input.parent_publication,"same actual parent in all component sources");
 need(Array.isArray(ready.publication.production_paths_modified)&&ready.publication.production_paths_modified.length===0&&Array.isArray(roster.production_paths_modified)&&roster.production_paths_modified.length===0,"component remains reports-only");
 for(const [field,alias] of [["API","api-after"],["profile","profile-after"],["fixture","fixture-after"],["additions","new-cases"],["complete_unchanged_baseline","baseline"]]){const p=input.sources.find(x=>x.alias===alias);need(same(ready.component[field],{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"candidate whole identity in Ready "+field);}
 for(const alias of ["api-after","profile-after","fixture-after","new-cases","composition","source-cut","source-map","zero-history","author-history"]){const p=input.sources.find(x=>x.alias===alias);need(roster.files.some(x=>x.blob_sha===p.blob_sha&&x.bytes===p.bytes&&x.sha256===p.sha256),"whole roster entry "+alias);}
 need(plan.complete_function_count===3908&&plan.units_planned===64&&plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732,"fixed current source counts");
 need(same(cut.source,plan.source)&&same(cut.source,priorABI.source),"complete current source identity");
 need(same(cut.original_builder_limits,plan.unchanged_original_builder_limits)&&same(cut.original_packing_limits,plan.unchanged_original_packing_limits),"all original builder and packing bounds unchanged");
 need(cut.original_builder_limits.objects===64&&cut.original_builder_limits.object_bytes===1048576&&cut.original_builder_limits.stack_bytes===8388608&&cut.original_builder_limits.stack_path_bytes===8384512,"original object and stack bounds");
 need(cut.complete_module_origins.length===34&&map.groups.length===34&&cut.complete_selected_functions.length===180,"complete selected population");
 const functionByName=new Map(),moduleByPath=new Map();
 for(let k=0;k<34;k++){
  const g=map.groups[k],origin=cut.complete_module_origins[k],raw=read("module-"+String(k).padStart(2,"0"));
  const st=plan.unit_storage_receipts.find(x=>x.path===g.pin.path),ro=plan.unit_roster.find(x=>x.path===g.pin.path);
  need(!!st&&!!ro&&same(st,g.pin),"fixed complete module storage pin "+k);
  need(same(id(raw),ro.source)&&same(id(raw),{bytes:g.pin.bytes,sha256:g.pin.sha256}),"whole original module identity "+k);
  const originBase={...origin};delete originBase.complete_selected_definitions;
  need(same(originBase,g.pin)&&same(origin.complete_selected_definitions,g.names),"whole origin and selected name list "+k);
  moduleByPath.set(g.pin.path,raw);
  for(const name of g.names){
   need(!functionByName.has(name),"unique selected name "+name);
   const f=cut.complete_selected_functions.find(x=>x.name===name);need(!!f,"complete selected body exists "+name);
   const extracted=hia(raw,name);
   need(f.module==="tools/current_runtime/main3884_call_forwarders_source_v1/"+g.pin.path,"fixed full module path "+name);
   need(extracted.offset===f.offset&&extracted.body===f.body,"whole function raw body and offset "+name);
   need(same(id(f.body),{bytes:f.bytes,sha256:f.sha256}),"whole selected function identity "+name);
   need(same(abi(f.body),f.ABI),"complete typed ABI "+name);
   const cc=calls(f.body);need(same(cc,f.complete_callee_multiplicities)&&same(cc.map(r=>r[0]),f.callees),"all call multiplicities "+name);
   functionByName.set(name,f);bindings.push({function:name,module:f.module,offset:f.offset,bytes:f.bytes,sha256:f.sha256,ABI:f.ABI,complete_callee_multiplicities:cc});
  }
 }
 need(functionByName.size===180,"all one hundred eighty complete functions");
 const priorMap=new Map([...priorABI.complete_selected_functions,...abs.complete_selected_functions].map(x=>[x.name,x]));
 let existing=0;
 for(const f of cut.complete_selected_functions){const before=priorMap.get(f.name);if(before){need(before.body===f.body&&same(before.ABI,f.ABI),"existing full selected body preserved "+f.name);existing++;}}
 const extraPin=plan.unit_storage_receipts.find(x=>x.path==="units/main_callforward_3908_v1_44.hepta");
 const extraRaw=read("module-lifecycle-44");
 need(same(id(extraRaw),{bytes:extraPin.bytes,sha256:extraPin.sha256}),"supplemental whole lifecycle module44 exact original plan");
 moduleByPath.set(extraPin.path,extraRaw);
 const support=cut.complete_support_module;
 need(typeof support==="string"&&support===priorABI.complete_support_module&&same(id(support),abs.Owner),"whole original Owner support exact");
 need(same(id(support),cut.Owner)&&same(cut.Owner,plan.unit_roster.find(x=>x.name==="owners").source),"complete original Owner identity and plan binding");
 const supplement=["retained_publish_original","public_node","ranknshared3230_previous_gradient_assign","rankngrad3227_previous_gradient_assign","ranknmmad3128_previous_gradient_assign","unifiedhalf2876_previous_gradient_assign","f64ad_previous_gradient_assign","gradient_unbind","gradient_reference_release","ua2019_gradient_binding"];
 for(const name of supplement){const f=priorABI.complete_selected_functions.find(x=>x.name===name);need(!!f,"unchanged supplemental ABI body "+name);const path=f.module.replace("tools/current_runtime/main3884_call_forwarders_source_v1/",""),raw=moduleByPath.get(path);need(typeof raw==="string","supplement is in the thirty-four component modules or explicit lifecycle module44 "+name);const ex=hia(raw,name);need(ex.body===f.body&&ex.offset===f.offset&&same(id(ex.body),{bytes:f.bytes,sha256:f.sha256}),"independent whole-module supplemental binding "+name);functionByName.set(name,f);}
 const routes=cut.complete_explicit_routes;
 const connected=[routes.outer,...Object.values(routes.UA),routes.arguments,routes.forward,routes.backward,routes.record];
 for(let k=0;k<connected.length;k++)for(let j=0;j+1<connected[k].length;j++){const from=connected[k][j],to=connected[k][j+1],f=functionByName.get(from);need(!!f&&f.callees.includes(to),"complete current route edge "+from+" -> "+to);routeEdges.push({from,to,body_identity:{bytes:f.bytes,sha256:f.sha256}});}
 const body=n=>{need(functionByName.has(n),"focused current function "+n);return functionByName.get(n).body;};
 const quote=(n,q,label)=>includes(body(n),q,label,n);
 quote("softmin_protocol_previous_command",'v422:u64 = const() {"value":2}\n  v423:bool = compare.eq(v415,v422)',"public command two selects the binary branch");
 quote("softmin_protocol_previous_command",'v451:u64 = call(v426,v431,v432,v433) {"function":"binary"}',"public binary receives operation and both converted nodes in order");
 quote("scalar_previous_command_argument",'v23:u64 = const() {"value":4713447484}',"second public argument mask fixed");
 quote("scalar_previous_command_argument",'v45:u64 = const() {"value":268435460}',"third public argument mask fixed");
 need((4713447484n&4n)===4n&&(268435460n&4n)===4n&&(1654574268384n&4n)===0n,"opcode2 converts left/right public handles and leaves scalar operation unchanged");
 quote("scalar_binary",'v12:u64 = const() {"value":2}\n  v13:bool = compare.eq(v8,v12)',"binary operation two");
 quote("scalar_binary",'v20:u64 = call(v15,v16) {"function":"subf"}',"left minus right operand order");
 quote("subf",'bit.xor',"subf flips right sign bit before original addf");
 quote("subf",'"function":"addf"',"subf uses original addf");
 quote("addf",'v63:u64 = bit.and(v55,v56)\n  v64:u64 = const() {"value":2147483648}\n  v65:u64 = bit.and(v63,v64)',"both zero addition preserves negative zero only when both inputs negative");
 quote("addf",'block b24()\n  v244:u64 = const() {"value":0}\n  ret(v244)',"opposite nonzero exact cancellation returns positive zero");
 quote("f64_previous_binary",'"function":"valid_f32"',"F32 operands validated natively");
 quote("f64_previous_binary",'"function":"bshape"',"native trailing broadcast selection");
 quote("f64_previous_binary",'v109:bool = compare.lt(v108,v106)',"forward loop bounded by output numel; empty output performs no bindex");
 quote("f64_previous_binary",'v135:u64 = call(v111,v132,v133) {"function":"scalar_binary"}',"scalar arithmetic feeds complete output word");
 quote("f64_previous_binary",'v139:u64 = call(v120,v126,v121,v122,v123) {"function":"record"}',"native operation recorded with both parents");
 quote("record_body",'v34:u64 = const() {"value":40}\n  v35:u64 = int.add.wrap(v33,v34)\n  v36:u64 = call(v27,v35,v29) {"function":"putw"}',"tracked operation kind stored without Python inference");
 quote("record_body",'v158:u64 = call(v110,v113) {"function":"node_retain"}',"tracked left parent retained");
 quote("record_body",'v173:u64 = call(v161,v165) {"function":"node_retain"}',"tracked right parent retained even when shared");
 quote("history_original_record",'v73:u64 = const() {"value":0}\n  v74:u64 = call(v57,v72,v73) {"function":"putw"}',"untracked result clears recorded kind and parents");
 quote("partial_apply_node_gradient",'v17:u64 = const() {"value":1}\n  v18:bool = compare.ge(v15,v17)\n  v19:u64 = const() {"value":4}\n  v20:bool = compare.le(v15,v19)',"kind2 takes ordinary binary backward interval1..4");
 quote("back_binary",'v6:u64 = const() {"value":3}',"wrapped-scalar alternate requires kind3");
 quote("scalar_previous_back_binary",'v33:bool = compare.lt(v32,v31)',"backward loop skips every element for empty output");
 quote("scalar_previous_back_binary",'v183:u64 = call(v169,v172,v179,v182) {"function":"incoming_gadd_first"}',"left contribution goes to first incoming edge");
 quote("scalar_previous_back_binary",'v225:u64 = const() {"value":2}\n  v226:bool = compare.eq(v206,v225)',"kind2 selects right negation");
 quote("scalar_previous_back_binary",'v255:u64 = call(v239) {"function":"negf"}',"right incoming gradient is sign-flipped");
 quote("scalar_previous_back_binary",'v366:u64 = call(v352,v356,v363,v365) {"function":"incoming_gadd_second"}',"right contribution goes to second incoming edge");
 quote("incoming_gadd",'v143:bool = compare.eq(v141,v142)',"incoming presence byte distinguishes first write");
 quote("incoming_gadd",'v169:u64 = call(v144,v152,v148) {"function":"put4"}',"first incoming contribution stores the original full binary32 word");
 quote("incoming_gadd",'v181:u64 = call(v180,v174) {"function":"addf"}',"later incoming contribution uses original F32 addition");
 quote("gradient_accumulate",'v204:bool = compare.ne(v186,v203)',"existing bound gradient is distinct from first population");
 quote("gradient_accumulate",'v226:u64 = call(v225,v214) {"function":"scalar_add_preserving_bits"}',"existing gradient accumulated with original bit-preserving scalar addition");
 quote("gradient_get_public",'"function":"main3722retain_selected"',"getter discriminates selected retained domain");
 quote("ranknmmad3128_selected",'v8:u64 = const() {"value":25}',"selected matmul predicate requires kind25");
 quote("main3692dag_ranknf32dag_selected",'v8:u64 = const() {"value":25}',"selected DAG root requires kind25");
 quote("main3692dag_ranknf32dag_graph",'"function":"main3692dag_ranknf32dag_selected"',"DAG graph checks selected root first");
 quote("ranknmmad3128_previous_gradient_get_public",'"function":"publish_tensor"',"ordinary getter publishes original gradient binding");
 quote("retained_publish_original",'public_word:u64 = select(already_public,previous_public_word,v163)',"already-public canonical gradient does not acquire another public reference");
 quote("retained_publish_original",'ret(v167)',"canonical gradient returns original public token");
 quote("gradient_unbind",'"function":"gradient_reference_release"',"clear releases private binding only");
 need(!/const\(\) \{"value":200\}/.test(body("gradient_unbind")),"clear does not write the independently owned public-reference word200");
 const ownerStep=hia(support,"step_impl").body;
 includes(ownerStep,'branch ok commit(old,next,n,rw_ordinary) refusal(os,oo,old,next,sl,po,hs,hp,er,rw_ordinary)',"ordinary status selects transaction commit or refusal","Owner.step_impl");
 includes(ownerStep,'space10:u64 = const() {"value":3}',"allocation retry requires exact status3, not shape status2","Owner.step_impl");
 includes(ownerStep,'_ = owner.drop(trialf)',"refusal drops failed trial","Owner.step_impl");
 includes(ownerStep,'ret(originalf,resultf)',"ordinary refusal returns unchanged original Owner","Owner.step_impl");
 const before={API:read("api-before"),profile:read("profile-before"),fixture:read("fixture-before"),baseline:read("baseline")};
 const after={API:read("api-after"),profile:read("profile-after"),fixture:read("fixture-after"),baseline:read("baseline")};
 need(same(comp.complete_before,before)&&same(comp.complete_after,after),"composition full before and after images exactly match independent whole inputs");
 need(comp.complete_edits.length===9,"exact nine component edits");
 const forward={...before};
 for(const [i,e]of comp.complete_edits.entries()){need(same(id(forward[e.file]),e.before_whole),"coordinate edit full before "+i);need(forward[e.file].slice(e.offset,e.offset+e.before.length)===e.before,"exact before text at coordinate "+i);forward[e.file]=forward[e.file].slice(0,e.offset)+e.after+forward[e.file].slice(e.offset+e.before.length);need(same(id(forward[e.file]),e.after_whole),"coordinate edit full after "+i);}
 need(same(forward,after),"all complete afterimages reconstructed");
 const reverse={...after};
 for(let i=comp.complete_edits.length-1;i>=0;i--){const e=comp.complete_edits[i];need(reverse[e.file].slice(e.offset,e.offset+e.after.length)===e.after,"inverse exact after text "+i);reverse[e.file]=reverse[e.file].slice(0,e.offset)+e.before+reverse[e.file].slice(e.offset+e.after.length);need(same(id(reverse[e.file]),e.before_whole),"inverse whole before "+i);}
 need(same(reverse,before),"all complete beforeimages restored");
 const oldMethods=pyMethods(before.API),newMethods=pyMethods(after.API),newMap=new Map(newMethods.map(m=>[m.key,m]));
 need(oldMethods.length===72&&newMethods.length===75,"72 original methods and exactly3 additions");
 for(const m of oldMethods){need(newMap.has(m.key)&&newMap.get(m.key).body===m.body,"entire original method unchanged "+m.key);methods.push({method:m.key,before:id(m.body),after:id(newMap.get(m.key).body),unchanged:true});}
 const added=newMethods.filter(m=>!oldMethods.some(x=>x.key===m.key));
 need(same(added.map(m=>m.class+"."+m.name),["Tensor.sub","Tensor.__sub__","Runtime._sub"]),"only the three intended methods added");
 const sub=newMap.get("Runtime._sub#0").body,operator=newMap.get("Tensor.__sub__#0").body,tm=newMap.get("Tensor.sub#0").body;
 includes(sub,'with self._lock:\n            self._check_open()\n            self._drain_locked()\n            self._require_tensor(left)\n            self._require_tensor(right)',"runtime lock, open, pending release and both Owner checks precede frame","Runtime._sub");
 includes(sub,'self._exchange_locked([(2, 2, left._handle, right._handle)])',"exact one native subtraction request","Runtime._sub");
 includes(sub,'self._metadata_locked(result)',"result metadata validated before return","Runtime._sub");
 includes(sub,'except BaseException as primary:\n                try:\n                    result.close()', "failed metadata closes newly adopted result","Runtime._sub");
 includes(sub,'primary.add_note("sub metadata failure cleanup: "',"cleanup failure is attached without masking primary","Runtime._sub");
 need(!sub.includes("_grad_acquires")&&!sub.includes("_matmul_operand")&&!sub.includes("torch")&&!sub.includes("numpy"),"new method does not infer selected ownership or use a math fallback");
 includes(operator,'if not isinstance(other, Tensor):\n            return NotImplemented',"unsupported operator operand uses Python NotImplemented","Tensor.__sub__");
 includes(tm,'return self._live()._sub(self, other)',"live wrapper delegates directly to owned runtime","Tensor.sub");
 const op=json("profile-before"),np=json("profile-after"),projected=JSON.parse(read("profile-after"));
 delete projected.subtraction_extension;delete projected.domain.sub;
 projected.autograd_contract.metadata_dtype_origin=op.autograd_contract.metadata_dtype_origin;
 projected.autograd_contract.ordinary_operations=projected.autograd_contract.ordinary_operations.filter(x=>x!=="sub");
 projected.autograd_contract.created_node_operations=projected.autograd_contract.created_node_operations.filter(x=>x!==2);
 need(same(projected,op),"all profile fields except explicit subtraction delta unchanged");
 need(np.domain.ranks.length===5&&same(np.domain.ranks,[0,1,2,3,4])&&np.domain.dtype===op.domain.dtype&&np.domain.input_response_body_bytes===1048576,"source-owned low-rank F32 and original frame cap preserved");
 need(np.autograd_contract.Python_gradient_math===false&&np.autograd_contract.higher_order_autograd===false&&np.full_frontend_qualified===false,"source-only and first-order qualification boundaries preserved");
 need(after.API.includes(np.schema)&&after.API.includes(np.profile),"candidate loads same source-owned schema and profile");
 need(after.API.includes(id(after.profile).sha256)&&after.API.includes(String(id(after.profile).bytes)),"candidate hard pins complete new profile");
 const z=json("zero-history");
 need(z.complete_after===read("new-cases")&&same(id(z.complete_after),z.after)&&same(id(z.complete_before),z.before),"complete original signed-zero authoring correction retained");
 need(z.actual_native_executed===false&&z.actual_Torch_executed===false,"authoring correction is not an execution result");
 const boundary=ready.immutable_execution_boundary;
 need(boundary.source_only===true&&boundary.Python_compile_executed===false&&boundary.native_or_HIA_executed===false&&boundary.Torch_executed===false&&boundary.actual_log_or_payload_reads===0&&boundary.full_frontend_qualified===false,"Ready keeps all actual qualification false");
 return {schema:"heptatorch.main3908.subtraction-independent-source-review.v1",status:"PASS_INDEPENDENT_SUB_COMPONENT_SOURCE_ONLY",source_only:true,checks:checks.length,complete_checks:checks,complete_input_and_function_bindings:bindings,complete_current_route_edges:routeEdges,complete_focused_source_anchors:anchors,complete_old_method_preservation:methods,summary:{whole_source_objects:53,whole_native_modules:35,selected_functions:180,supplemental_lifecycle_functions:supplement.length,old_methods_unchanged:72,new_methods:3,complete_forward_inverse_edits:9,prior_selected_functions_exact:existing,tracked_sub_kind:2,untracked_result_kind:0,canonical_grad_extra_releases:0},limitations:{whole_transitive_kernel_proof:false,original_unexpanded_existing_callees:cut.unexpanded_unchanged_callees.length,Python_compile_executed:false,native_HIA_executed:false,Torch_executed:false,actual_payload_reads:0,actual_job_log_reads:0,full_frontend_qualified:false,consumer_integration_not_reviewed_here:true}};
} catch(error){return{schema:"heptatorch.main3908.subtraction-independent-source-review.v1",status:"FAIL_INDEPENDENT_SOURCE_REVIEW",source_only:true,error:{name:error.name,message:error.message,stack:error.stack},checks:checks.length,complete_checks:checks,complete_input_and_function_bindings:bindings,complete_current_route_edges:routeEdges,complete_focused_source_anchors:anchors,complete_old_method_preservation:methods};}
}