function reviewNegationSourcePackage(data,U) {
 const N="tools/public_tensor_autograd_main3908_frontend_v1/",T="tests/public_tensor_autograd_main3908_frontend_v1/",R="tests/public_tensor_autograd_main3908_reference_v1/",W=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml";
 const p=data.complete_parent_sources,o=data.complete_result,f=o.files,c=data.context,checks=[];
 function need(value,label){checks.push({ordinal:checks.length,label,pass:!!value});if(!value){const e=Error(label);e.complete_source_failure={schema:"heptatorch.public.neg-source-review-failure.v1",complete_checks:checks};throw e;}}
 function eq(a,b){if(Object.is(a,b))return true;if(typeof a!==typeof b||a===null||b===null)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>eq(x,b[i]));if(typeof a==="object"){const ka=Object.keys(a),kb=Object.keys(b);return ka.length===kb.length&&ka.every(k=>Object.hasOwn(b,k)&&eq(a[k],b[k]));}return false;}
 function id(raw){return U.identity(raw);}
 function same(a,b,label){need(eq(a,b),label);}
 function unchangedFields(before,after,except,label){same(Object.keys(after).filter(k=>!except.includes(k)),Object.keys(before).filter(k=>!except.includes(k)),label+"/keys");for(const k of Object.keys(before))if(!except.includes(k))same(after[k],before[k],label+"/"+k);}
 function inverse(before,after,edits,label){let current=before;for(const [j,e]of edits.entries()){need(Number.isSafeInteger(e.offset)&&e.offset>=0&&current.slice(e.offset,e.offset+e.before.length)===e.before,label+"/forward-coordinate/"+j);current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);}same(current,after,label+"/whole-forward");current=after;for(const [j,e]of [...edits].reverse().entries()){need(current.slice(e.offset,e.offset+e.after.length)===e.after,label+"/reverse-coordinate/"+j);current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);}same(current,before,label+"/whole-reverse");}
 function methodMap(raw,name){const start=raw.indexOf("class "+name+":");need(start>=0,"class/"+name);let end=raw.indexOf("\nclass ",start+1);if(end<0)end=raw.length;const part=raw.slice(start,end),lines=part.split("\n"),out={},seen={};for(let i=0;i<lines.length;i++){const m=/^    def ([A-Za-z0-9_]+)\(/.exec(lines[i]);if(!m)continue;let j=i+1;for(;j<lines.length;j++){if(lines[j].trim()===""||lines[j].trimStart().startsWith("#"))continue;const spaces=lines[j].match(/^ */)[0].length;if(spaces<=4)break;}const ordinal=seen[m[1]]||0;seen[m[1]]=ordinal+1;out[m[1]]=(out[m[1]]||[]);out[m[1]].push(lines.slice(i,j).join("\n").trimEnd());}return out;}
 function topDef(raw,name){const token="def "+name+"(",at=raw.indexOf(token);need(at>=0&&raw.indexOf(token,at+token.length)<0,"one-top-definition/"+name);const tail=raw.slice(at);const end=tail.slice(1).search(/\n(?=def |class |if __name__)/);return(end<0?tail:tail.slice(0,end+1)).trimEnd();}
 need(o.status==="PASS_COMPLETE_NEG_SOURCE_DERIVATION_ONLY","source-only generation status");
 need(Object.keys(f).length===23&&Object.keys(p).length===21&&Object.keys(o.complete_file_derivations).length===21,"23 outputs/21 complete beforeimages");
 const prodByPath=Object.fromEntries(data.production_roster.files.map(x=>[x.path,x]));
 let editCount=0;
 for(const[path,raw]of Object.entries(f)){
  const row=prodByPath[path];need(row&&row.bytes===id(raw).bytes&&row.sha256===id(raw).sha256,"whole-production/"+path);
  if(path in p){const d=o.complete_file_derivations[path];same(d.parent_identity,id(p[path]),"before-identity/"+path);same(d.current_identity,id(raw),"after-identity/"+path);inverse(p[path],raw,d.complete_edits,"complete-edits/"+path);editCount+=d.complete_edits.length;}
  else need([N+"neg-extension.json",T+"neg_source.py"].includes(path),"only-two-new-sources/"+path);
 }
 need(editCount===53,"exact53 sequential source edits");
 const oldAPI=p[N+"package/heptatorch/tensors.py"],api=f[N+"package/heptatorch/tensors.py"];
 const originalMethodCounts={};
 for(const name of ["Tensor","Runtime"]){
  const before=methodMap(oldAPI,name),after=methodMap(api,name);
  for(const [key,bodies]of Object.entries(before))same(after[key],bodies,"all-original-methods/"+name+"/"+key);
  const expected=name==="Tensor"?["__neg__","neg"]:["_neg"];
  same(Object.keys(after).filter(k=>!(k in before)).sort(),expected,"only-added-methods/"+name);
  originalMethodCounts[name]=Object.values(before).reduce((n,a)=>n+a.length,0);
 }
 const tm=methodMap(api,"Tensor"),rm=methodMap(api,"Runtime");
 need(tm.neg[0].endsWith("return self._live()._neg(self)")&&tm.__neg__[0].endsWith("return self.neg()"),"method/operator share live-owner path");
 const required=['with self._lock:','self._check_open()','self._drain_locked()','self._require_tensor(value)','record, = self._exchange_locked([(3, 6, value._handle)])','result = self._adopt_locked(record)','self._metadata_locked(result)','return result','except BaseException as primary:','result.close()','primary.add_note('];
 let at=-1;for(const item of required){const next=rm._neg[0].indexOf(item,at+1);need(next>at,"new-native-operation-order/"+item);at=next;}
 need(!rm._neg[0].includes("_matmul_operand")&&!rm._neg[0].includes("_grad_acquires")&&!rm._neg[0].includes("retain_grad")&&!rm._neg[0].includes("_cache"),"no new cache/ownership eligibility mutation");
 const spec=JSON.parse(f[N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"]),oldSpec=JSON.parse(p[N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"]);
 unchangedFields(oldSpec,spec,["domain","autograd_contract","negation_extension"],"profile");
 unchangedFields(oldSpec.domain,spec.domain,["neg"],"profile/domain");
 unchangedFields(oldSpec.autograd_contract,spec.autograd_contract,["ordinary_operations","created_node_operations","metadata_dtype_origin"],"profile/autograd");
 same(spec.autograd_contract.created_node_operations,[...oldSpec.autograd_contract.created_node_operations,6],"only new graphkind6");
 same(spec.autograd_contract.ordinary_operations,[...oldSpec.autograd_contract.ordinary_operations,"neg"],"only new ordinary neg operator");
 need(spec.negation_extension.first_order_only===true&&spec.autograd_contract.higher_order_autograd===false,"no higher-order qualification");
 need(spec.negation_extension.neg_results_not_matmul_operands&&spec.negation_extension.neg_results_not_new_retain_grad_targets,"neg output eligibility stays closed");
 const fxRaw=f[T+"autograd-fixtures.json"],fx=JSON.parse(fxRaw),oldFx=JSON.parse(p[T+"autograd-fixtures.json"]);
 same(f[R+"fixtures.json"],fxRaw,"whole native/reference fixture exactly identical");
 need(oldFx.cases.length===32&&fx.cases.length===40,"original32 and new8");
 for(let i=0;i<32;i++)same(fx.cases[i],oldFx.cases[i],"complete-old-case/"+i);
 same(fx.host_rejections.slice(0,16),oldFx.host_rejections,"all16 old host boundaries");
 unchangedFields(oldFx,fx,["cases","host_rejections","negation_extension"],"fixture-metadata");
 same(fx.host_rejections.slice(16).map(x=>x.name),["closed_neg_method","closed_neg_operator"],"two closed interfaces");
 need(fx.cases.reduce((n,x)=>n+x.actions.length,0)===508&&fx.host_rejections.length===18,"40/508/18 population");
 need(fx.cases.reduce((n,x)=>n+x.actions.filter(a=>a.expected!==undefined&&a.expected!==null).length,0)+2===277,"275 action captures plus2 original returned-lifetime captures");
 same(fx.cases.flatMap(x=>x.actions.filter(a=>"native_status"in a).map(a=>a.native_status)),[5,2,5,2,2,10],"six complete native refusals unchanged");
 const added=fx.cases.slice(32),addedActions=added.flatMap(x=>x.actions);
 need(addedActions.length===100&&addedActions.filter(a=>a.expected!=null).length===57,"new100 actions/57 captures");
 need(addedActions.some(a=>a.op==="backward"&&a.seed)&&addedActions.some(a=>a.op==="retain_grad")&&addedActions.some(a=>a.op==="clear"),"explicit seed/retain/clear actually present");
 const neg=addedActions.filter(a=>a.op==="neg");need(neg.length===12&&new Set(neg.map(a=>a.method)).size===2,"all12 real neg operations use both APIs");
 const ranks=[...new Set(neg.map(a=>a.expected.shape.length))].sort();same(ranks,[0,1,2,3,4],"new neg ranks0..4");
 need(addedActions.some(a=>a.values&&a.values.some(v=>Object.is(v,-0)))&&fxRaw.includes("-0.0"),"negativezero input preserved in full JSON source");
 const baseline=JSON.parse(c.baseline);need(baseline.cases.length===8,"whole original8 baseline retained");
 const extension=JSON.parse(f[N+"neg-extension.json"]);
 same(extension.baseline_fixture_identity,id(c.baseline),"whole baseline pin");
 same(extension.complete_parent_API,oldAPI,"extension complete parent API");
 same(extension.complete_parent_profile,p[N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"],"extension complete parent profile");
 same(extension.complete_parent_fixture,p[T+"autograd-fixtures.json"],"extension complete parent fixture");
 same(extension.current_API_identity,id(api),"extension actual API pin");same(extension.current_profile_identity,id(f[N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"]),"extension actual profile pin");same(extension.current_fixture_identity,id(fxRaw),"extension actual fixture pin");
 const h=extension.complete_current_HIA_source,abi=JSON.parse(c.current_ABI),plan=JSON.parse(c.plan);
 same(h.source,plan.source,"HIA source/wholeplan");same(h.source,abi.source,"HIA source/originalABI");same(h.source_plan,id(c.plan),"whole original64 plan pin");
 need(plan.units_planned===64&&plan.total_call_sites===43583&&plan.predicted_external_call_sites===32732,"original64/43583/32732 boundaries");
 const planRows=Object.fromEntries(plan.unit_roster.map(x=>["tools/current_runtime/main3884_call_forwarders_source_v1/"+x.path,x]));
 for(const item of h.complete_module_origins){need(typeof c.modules[item.path]==="string","complete original module/"+item.path);same(id(c.modules[item.path]),{bytes:item.bytes,sha256:item.sha256},"whole modulepin/"+item.path);same(planRows[item.path].source,id(c.modules[item.path]),"original plan row/"+item.path);}
 need(h.complete_module_origins.length===12,"12 full source modules");
 const bodies=[...h.complete_selected_route_bodies,...h.complete_additional_bodies],map=Object.fromEntries(bodies.map(r=>[r.name,r])),oldMap=Object.fromEntries(abi.complete_selected_functions.map(r=>[r.name,r]));
 need(bodies.length===35&&Object.keys(map).length===35&&h.complete_additional_bodies.length===9,"35 exact bodies/9 supplementary sources");
 for(const row of bodies){const module=c.modules[row.module];need(row.offset>=0&&module.slice(row.offset,row.offset+row.bytes)===row.body,"complete original body offset/"+row.name);same(id(row.body),{bytes:row.bytes,sha256:row.sha256},"complete body SHA/"+row.name);same([...new Set([...row.body.matchAll(/\{"function":"([A-Za-z0-9_]+)"\}/g)].map(x=>x[1]))],row.callees,"complete actual callees/"+row.name);need(row.body.startsWith("fn "+row.name+"(")&&row.body.endsWith("end\n"),"complete named body/"+row.name);if(row.name in oldMap)same(row,oldMap[row.name],"whole selected221 row/"+row.name);}
 for(const[a,b]of h.complete_direct_edges)need(map[a]&&map[b]&&map[a].callees.includes(b),"actual-source-edge/"+a+"/"+b);
 need(h.complete_forward_route.length===22&&h.complete_forward_route[20]==="trans64_2448_previous_unary"&&h.complete_forward_route[21]==="native_f32_negative_preserve","actual F32 forward not fallback unary");
 for(let i=1;i<h.complete_forward_route.length;i++)need(h.complete_direct_edges.some(([a,b])=>a===h.complete_forward_route[i-1]&&b===h.complete_forward_route[i]),"whole-forward-route/"+i);
 need(map.native_f32_negative_preserve.body.includes("value:u64 = bit.xor(word,negative_sign_mask)")&&map.back_unary.body.includes('v99:u64 = call(v96) {"function":"negf"}')&&map.back_unary.body.includes("v100:u64 = select(v98,v99,v96)"),"forward and backward use original exact sign-bit operations");
 same([...new Set(bodies.flatMap(r=>r.callees).filter(n=>!(n in map)))].sort(),h.direct_successors_not_expanded,"all129 unexpanded direct successors named");
 need(h.direct_successors_not_expanded.length===129&&!h.complete_transitive_closure_reproved&&!h.original_HIA_modified,"limited selection not whole closure or HIA mutation");
 const bc=JSON.parse(p[N+"contract.json"]),ac=JSON.parse(f[N+"contract.json"]);
 const allowed=["production_files","installed_package","autograd_fixture","reference_contract","source_derivations","planned_finite_application","planned_reference","canonical_publication_scope","negation_extension"];
 unchangedFields(bc,ac,allowed,"complete-contract");
 same(ac.source,h.source,"contract original source");same(ac.native,h.native,"contract original image");same(ac.Owner,h.Owner,"contract original Owner");
 for(const[path,pin]of Object.entries(ac.production_files)){if(path in f)same(pin,id(f[path]),"current contract/source/"+path);else same(pin,bc.production_files[path],"unchanged contract/source/"+path);}
 same(Object.keys(ac.production_files).filter(k=>!(k in bc.production_files)),[N+"neg-extension.json",T+"neg_source.py"],"only two new contract paths");
 for(const[rel,pin]of Object.entries(ac.installed_package)){const path=N+"package/"+rel;if(path in f)same(pin,id(f[path]),"installed exact source/"+rel);else same(pin,bc.installed_package[rel],"all unchanged installed helpers/"+rel);}
 need(Object.keys(ac.installed_package).length===11&&Object.keys(ac.production_files).length===44,"complete11 installed helpers/44 source files");
 same(ac.autograd_fixture,id(fxRaw),"contract current fixture");same(ac.reference_contract,id(f[R+"source-contract.json"]),"contract current reference");same(ac.source_derivations,id(f[N+"source-derivations.json"]),"contract whole derivations");
 const br=JSON.parse(p[R+"source-contract.json"]),ar=JSON.parse(f[R+"source-contract.json"]);
 unchangedFields(br,ar,["fixture","complete_reference_files","finite_population","negation_extension"],"reference-contract");
 same(ar.fixture,id(fxRaw),"reference same exact full fixture");for(const[path,pin]of Object.entries(ar.complete_reference_files))same(pin,id(f[path]),"all complete reference sources/"+path);
 const commonId=id(f[R+"common.py"]);for(const name of ["reference.py","read.py","run.py"]){need(f[R+name].includes(commonId.sha256)&&!f[R+name].includes(id(p[R+"common.py"]).sha256),"all3 exact reference importer hashes/"+name);}
 for(const path of [T+"observe.py",R+"reference.py"]){need(f[path].includes('elif op == "neg":')&&f[path].includes("else objects[action[\"input\"]].neg())")&&f[path].includes('-objects[action["input"]]'),"actual native/reference method and operator/"+path);}
 need(f[T+"readback.py"].includes('cursor.take((3, 6, roles[action["input"]]), label)')&&f[T+"readback.py"].includes('cursor.query(handle, action["expected"], label + "/neg-metadata")'),"pure wire exact request/result/metadata");
 const gp=p[T+"getw_source_controls.py"],gn=f[T+"getw_source_controls.py"];
 need(o.complete_file_derivations[T+"getw_source_controls.py"].complete_edits.length===3,"only3 necessary getw consumer edits");
 for(const literal of ['len(old_rows) == 204 and len(new_rows) == 221','sum(len(item["replacements"]) for item in inverse) == 325','"all326 exact substitutions reach unchanged getw"','before_input = c.identity(c.canonical(inputs))','c.recheck(inputs)'])need(gp.includes(literal)&&gn.includes(literal),"original getw-control predicate/"+literal);
 same([...gp.matchAll(/(?:reject|controls\.append)\((?:"|dict\(name=")([^"]+)/g)].map(m=>m[1]),[...gn.matchAll(/(?:reject|controls\.append)\((?:"|dict\(name=")([^"]+)/g)].map(m=>m[1]),"all original control names and order");
 need((gn.match(/negation=negation/g)||[]).length===2&&gn.includes('neg_guard.bind(c, ROOT, native, package, contract, abi, api, spec, {}, inputs)'),"full source admission before both positive and325-site bind");
 const bl=p[T+"source_lineage.py"],al=f[T+"source_lineage.py"];
 for(const name of ["getw_definition","verify_getw_providers","bind_getw_providers"])same(topDef(al,name),topDef(bl,name),"entire unchanged getw helper/"+name);
 need(al.includes("native, source_plan, inputs, *, negation=None")&&al.includes('current_api = negation["complete_parent_API"].encode("utf-8")')&&al.includes('current_profile = negation["complete_parent_profile"].encode("utf-8")'),"explicit complete verified beforeimage bridge");
 need(f[T+"check.py"].indexOf("negation = neg_guard.bind")<f[T+"check.py"].indexOf("lineage_proof = binder.bind")&&f[T+"check.py"].includes("native, source_plan, inputs, negation=negation)"),"main source checker uses same verified bridge");
 const ol=JSON.parse(p[N+"source-derivations.json"]),nl=JSON.parse(f[N+"source-derivations.json"]);
 unchangedFields(ol,nl,["current3908_integration","negation_extension"],"source-history");
 unchangedFields(ol.current3908_integration,nl.current3908_integration,["complete_file_rebindings"],"source-current-integration");
 const orows=ol.current3908_integration.complete_file_rebindings,nrows=nl.current3908_integration.complete_file_rebindings;same(Object.keys(nrows),Object.keys(orows),"all21 original derivation keys");
 let changed=0;for(const[key,before]of Object.entries(orows)){const after=nrows[key];unchangedFields(before,after,["complete_current","current_identity","complete_edits"],"complete-lineage/"+key);same(after.complete_edits.slice(0,before.complete_edits.length),before.complete_edits,"all original exact edits/"+key);const extra=after.complete_edits.slice(before.complete_edits.length);if(extra.length){changed++;same(extra,o.complete_file_derivations[before.path].complete_edits,"only actual source delta appended/"+key);same(after.complete_current,f[before.path],"whole lineage current source/"+key);}else same(after,before,"whole untouched history/"+key);same(after.current_identity,id(after.complete_current),"whole history identity/"+key);inverse(after.complete_parent,after.complete_current,after.complete_edits,"entire historical two-stage inverse/"+key);}
 need(changed===12&&o.changed_history_rows===12,"exact12 extended histories/all21 kept");
 const bp=JSON.parse(p[N+"package-contract.json"]),ap=JSON.parse(f[N+"package-contract.json"]);unchangedFields(bp,ap,["installed_package","planned_captures_per_image","planned_total_cases","planned_total_actions","application_gate_status","negation_extension"],"package-contract");
 same(ap.installed_package,ac.installed_package,"installed package contract all11 pins");
 need(ap.planned_total_cases===40&&ap.planned_total_actions===508&&ap.planned_captures_per_image===277,"package full planned population");
 const wbefore=p[W],wafter=f[W],wd=o.complete_file_derivations[W];need(wd.complete_edits.length===1,"one whole workflow pin-dictionary edit");
 const allPins=raw=>[...raw.matchAll(/^\s*pins = (\{.*\})$/gm)].map(m=>JSON.parse(m[1]));
 const wpb=allPins(wbefore),wpa=allPins(wafter);need(wpb.length===3&&wpa.length===3,"three complete workflow source dictionaries");
 const ix=wpb.findIndex(x=>N+"contract.json"in x);need(ix>=0,"one correct frontend pins dictionary");for(let i=0;i<3;i++){if(i!==ix)same(wpa[i],wpb[i],"all other whole WF pin dictionaries/"+i);}
 for(const[path,pin]of Object.entries(wpa[ix])){if(path in f)same(pin,id(f[path]),"workflow current pin/"+path);else same(pin,wpb[ix][path],"workflow unchanged prerequisite/"+path);}
 for(const path of Object.keys(wpb[ix]))need(path in wpa[ix],"no dropped workflow input/"+path);
 same(wafter.match(/^      - .+$/gm),wbefore.match(/^      - .+$/gm),"all52 original step labels/order");
 need((wafter.match(/^      - /gm)||[]).length===52,"exact52 workflow steps");
 need(wafter.replace(wd.complete_edits[0].after,wd.complete_edits[0].before)===wbefore,"all full52 workflow blocks unchanged outside exact current pin dictionary");
 const names=added.map(x=>x.name);
 return{schema:"heptatorch.public.tensor-neg-complete-source-review.v1",status:"PASS_COMPLETE_NEG_SOURCE_AND_EXACT_HISTORY_ONLY",
 counts:{checks:checks.length,production_files:23,new_files:2,complete_beforeimages:21,sequential_edits:53,old_history_rows:21,extended_history_rows:12,original_methods:originalMethodCounts,original_cases:32,appended_cases:8,cases_per_side:40,actions_per_side:508,captures_per_side:277,baseline_cases_per_side:8,host_boundaries_per_side:18,native_refusals_per_side:6,original_workflow_steps:52,installed_files:11,current_production_pins:44,HIA_bodies:35,HIA_modules:12,HIA_edges:h.complete_direct_edges.length,unexpanded_direct_successors:129},
 complete_added_case_names:names,complete_original_module_bindings:h.complete_module_origins,complete_production_identities:Object.entries(f).map(([path,raw])=>({path,...id(raw)})),complete_check_results:checks,
 exact_integration_ledger_identity:id(JSON.stringify(o.complete_file_derivations,null,2)+"\n"),
 original_failed_getw_source_run_reclassified:false,prior22file_candidate_superseded:true,
 HIA_or_Owner_changed:false,Python_executed:false,native_executed:false,Torch_executed:false,actual_signed_zero_reference_pass_claimed:false,numeric_qualified:false,higher_order_autograd_claimed:false,full_frontend_qualified:false,refs_written:false};
}