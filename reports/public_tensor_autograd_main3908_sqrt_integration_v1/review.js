function reviewSqrtCompleteIntegration(input,U){
"use strict";
const {N,T,R,W,S}=input.fixed.paths,B=input.before,A=input.after,L=input.ledger,checks=[];
const need=(v,label)=>{checks.push({label,pass:!!v});if(!v){const e=Error(label);e.complete_checks=checks.slice();throw e;}},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=x=>U.identity(x);
function now(p){const s=p in A?A[p]:B[p];need(typeof s==="string","complete current source "+p);return s;}
function apply(raw,edits,reverse,label){for(const e of reverse?[...edits].reverse():edits){const b=reverse?e.after:e.before,a=reverse?e.before:e.after;need(Number.isSafeInteger(e.offset)&&e.offset>=0&&raw.slice(e.offset,e.offset+b.length)===b,"exact coordinate "+label+"/"+e.label);raw=raw.slice(0,e.offset)+a+raw.slice(e.offset+b.length);}return raw;}
need(input.fixed.source_parent_publication==="60f9b939a655307a00fe84bac2ac17e4fd583602"&&input.fixed.component_publication==="c6dbfbe1766835ad4a71713d53676f4e7d4f3340","two real published complete SOURCE predecessors");
need(Object.keys(A).length===29&&Object.keys(B).length===29,"29 current production and28 parent plus warning control");
need(eq(Object.keys(A),input.fixed.current_source_order)&&eq(Object.keys(B),input.fixed.parent_source_order),"complete fixed source order");
const newPaths=[N+"/sqrt-extension.json",T+"/sqrt_source.py"];
need(eq(Object.keys(A).filter(p=>!(p in B)),newPaths),"only two new Sqrt files");
let editCount=0;
for(const[p,s]of Object.entries(A)){
 need(eq(id(s),{bytes:input.fixed.current_sources[p].bytes,sha256:input.fixed.current_sources[p].sha256}),"complete current source identity "+p);
 if(!(p in B))continue;
 const d=L[p];need(d&&eq(d.parent_identity,id(B[p]))&&eq(d.current_identity,id(s))&&d.whole_forward_and_inverse===true,"whole before/after ledger "+p);
 need(apply(B[p],d.complete_edits,false,p)===s&&apply(s,d.complete_edits,true,p)===B[p],"whole exact text forward/reverse "+p);editCount+=d.complete_edits.length;
}
need(Object.keys(L).length===27&&editCount===113,"all27 old paths and113 precise source edits");
const component=input.component,cut=input.cut,API=N+"/package/heptatorch/tensors.py",PROFILE=N+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json";
for(const[p,key]of [[API,"API"],[PROFILE,"profile"],[T+"/autograd-fixtures.json","fixture"],[R+"/fixtures.json","fixture"]])need(A[p]===component.complete_after[key]&&B[p]===component.complete_before[key],"unchanged complete component candidate and real parent "+p);
const fixture=JSON.parse(A[T+"/autograd-fixtures.json"]),parent=JSON.parse(B[T+"/autograd-fixtures.json"]),acts=fixture.cases.flatMap(c=>c.actions),added=fixture.cases.slice(72).flatMap(c=>c.actions);
const population={cases:fixture.cases.length,actions:acts.length,captures:acts.filter(a=>a.expected!=null).length+2,grad:acts.filter(a=>a.op==="grad").length,host:fixture.host_rejections.length,native:acts.filter(a=>"native_status"in a).length};
need(eq(population,{cases:80,actions:1036,captures:558,grad:191,host:38,native:8}),"entire80/1036/558/191/38/8 census");
need(eq(fixture.cases.slice(0,72),parent.cases)&&eq(fixture.host_rejections.slice(0,35),parent.host_rejections),"all72 old cases and35 host refusals unchanged");
for(const k of Object.keys(parent))if(!["cases","host_rejections"].includes(k))need(eq(fixture[k],parent[k]),"entire inherited fixture field "+k);
need(added.length===91&&added.filter(a=>a.expected!=null).length===46&&added.filter(a=>a.op==="grad").length===15&&added.filter(a=>a.op==="sqrt").length===9,"exact eight new finite source cases");
need(eq(acts.filter(a=>"native_status"in a).map(a=>a.native_status),[5,2,5,2,2,10,2,2])&&added.every(a=>!("native_status"in a)),"all eight native refusals exact and unchanged");
need(eq(fixture.host_rejections.slice(35),[{name:"closed_sqrt_method",type:"RuntimeError"},{name:"sqrt_extra_argument",type:"TypeError"},{name:"sqrt_out_keyword",type:"TypeError"}]),"three exact host refusal types");
function zeroTokens(raw){let i=0,n=0;while(i<raw.length){if(raw[i]==='"'){i++;while(i<raw.length){if(raw[i]==="\\"){i+=2;continue;}if(raw[i++]==='"')break;}continue;}if(raw[i]==="-"||/[0-9]/.test(raw[i])){const m=raw.slice(i).match(/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/);if(!m)throw Error("JSON token");if(m[0]==="-0.0")n++;i+=m[0].length;}else i++;}return n;}
need(zeroTokens(B[T+"/autograd-fixtures.json"])===102&&zeroTokens(A[T+"/autograd-fixtures.json"])===114,"all numeric negative-zero lexemes retained;12 appended");
function methods(s,name){const at=s.indexOf("class "+name),afterHeader=s.indexOf("\n",at)+1,tail=s.slice(afterHeader),nextTop=tail.search(/^\S/m),body=nextTop<0?tail:tail.slice(0,nextTop),matches=[...body.matchAll(/^    def ([A-Za-z_]\w*)\(/gm)],out={};for(let i=0;i<matches.length;i++){const m=matches[i],key=m[1]+":"+Object.keys(out).filter(k=>k.startsWith(m[1]+":")).length;let e=i+1<matches.length?matches[i+1].index:body.length;const following=body.slice(m.index,e);out[key]=following.replace(/\n    @[^\n]*\n?$/,"").trimEnd();}return out;}
const methodCensus={},wanted={NativeError:[1,1],Tensor:[35,36],Runtime:[43,44]};
for(const[name,[oldCount,newCount]]of Object.entries(wanted)){
 const old=methods(B[API],name),current=methods(A[API],name);need(Object.keys(old).length===oldCount&&Object.keys(current).length===newCount,"direct class method census "+name);
 for(const k of Object.keys(old))need(old[k]===current[k],"whole original direct method "+name+"."+k);
 methodCensus[name]={before:oldCount,after:newCount};
}
const decode=s=>s.slice(s.indexOf("def _decode("),s.indexOf("\ndef _module(",s.indexOf("def _decode(")));
need(decode(A[API])===decode(B[API])&&decode(A[API]).includes("    def pairs(items):"),"whole separate _decode.pairs unchanged");
need(A[API].includes("record, = self._exchange_locked([(3, 11, value._handle)])")&&!methods(A[API],"Runtime")["_sqrt:0"].includes("_matmul_operand")&&!methods(A[API],"Runtime")["_sqrt:0"].includes("_grad_acquires"),"one original native request; no eligibility widening");
const ext=JSON.parse(A[N+"/sqrt-extension.json"]),oldExt=JSON.parse(B[N+"/square-extension.json"]),profile=JSON.parse(A[PROFILE]),h=ext.complete_current_HIA_source;
need(ext.parent_Square_publication===input.fixed.source_parent_publication&&ext.complete_parent_API===B[API]&&ext.complete_parent_profile===B[PROFILE]&&ext.complete_parent_fixture===B[T+"/autograd-fixtures.json"],"whole projected Square beforeimages");
need(eq(ext.current_API_identity,id(A[API]))&&eq(ext.current_profile_identity,id(A[PROFILE]))&&eq(ext.current_fixture_identity,id(A[T+"/autograd-fixtures.json"])),"complete current physical identity triple");
need(eq(ext.complete_profile_extension,profile.sqrt_extension)&&eq(ext.domain,{dtype:"F32",ranks:[0,1,2,3,4],public_methods:["sqrt"],request:[3,11],created_graph_kind:11,first_order_only:true,operands:"one live same-Runtime Tensor object",native_shape_and_layout:true,sqrt_output_becomes_matmul_operand:false,sqrt_output_becomes_retain_grad_target:false,Python_numerical_or_gradient_fallback:false}),"fixed complete original native operation domain");
need(eq(h.complete_selected_functions,cut.complete_selected_functions)&&eq(h.complete_explicit_routes,cut.complete_explicit_routes)&&eq(h.complete_direct_call_edges,cut.complete_direct_call_edges)&&eq(h.complete_branch_evidence,cut.complete_branch_evidence)&&h.complete_support_module===cut.complete_support_module,"complete fixed original HIA source evidence unchanged");
need(h.complete_selected_functions.length===279&&h.complete_module_origins.length===42&&h.complete_direct_call_edges.length===343&&eq(h.original_current_ABI,oldExt.complete_current_HIA_source.original_current_ABI),"279 bodies42 modules343 edges and original ABI identity");
need(h.finite_backward==="divf(g,mulf(1073741824,rounded_output_word))"&&ext.zero_input_backward_qualified===false&&ext.nonfinite_runtime_or_Torch_equivalence_qualified===false,"ordered rounded-output derivative and explicit unsupported actual scopes");
const guard=A[T+"/sqrt_source.py"];
for(const s of ['retained == dict(Tensor=35, Runtime=43, NativeError=1)','current_class_method_count=81','len(fixture["cases"]) == 80 and len(fixture["host_rejections"]) == 38','native_refusals=8, new_cases=8, new_actions=91, new_captures=46, grad_actions=191)','len(sqrt_actions) == 9','hia["scope"]["whole_source_modules"] == 42','complete_HIA_bodies=279, complete_module_bindings=42','expected_method = '+JSON.stringify(methods(A[API],"Runtime")["_sqrt:0"].trim())])
 need(guard.includes(s),"actual guard exact interface "+s.slice(0,100));
for(const file of ["square_source.py","div_source.py","sub_source.py","abs_source.py","neg_source.py","source_lineage.py"]){
 const s=A[T+"/"+file];need(s.includes("sqrt=None")&&s.includes('sqrt["schema"] == "heptatorch.public.sqrt-verified-beforeimages.v1"')&&s.includes('sqrt["source_extension_identity"] == contract["sqrt_extension"]["source_extension"]'),"current guard accepts only verified top layer "+file);
 need(s.includes('sqrt["complete_parent_API"].encode("ascii", "strict")')&&s.includes('sqrt["complete_parent_profile"].encode("ascii", "strict")'),"complete parent API/profile projection "+file);
 if(file!=="source_lineage.py")need(s.includes('sqrt["complete_parent_fixture"].encode("ascii", "strict")'),"complete parent fixture projection "+file);
}
for(const file of ["check.py","getw_source_controls.py"]){
 const s=A[T+"/"+file],lines=s.split("\n").filter(l=>/square=square\)/.test(l));need(lines.length===0,"no forgotten old highest-layer call "+file);
 need(s.indexOf("sqrt = sqrt_guard.bind(")<s.indexOf("square = square_guard.bind(")&&s.includes("neg_guard, sqrt=sqrt)")&&s.includes("division=division, square=square, sqrt=sqrt)"),"top guard before original layers "+file);
}
need(A[T+"/getw_source_controls.py"].includes('name="original_selected_lookup_reproduces_KeyError"')&&A[T+"/getw_source_controls.py"].includes('name="complete_actual_fixed_lineage_accepts"')&&(A[T+"/getw_source_controls.py"].match(/^    reject\("/gm)||[]).length===9&&A[T+"/source_lineage.py"].includes("sites == 326"),"all11 getw controls and326 sites unchanged");
const observer=A[T+"/observe.py"],reader=A[T+"/readback.py"],reference=A[R+"/reference.py"];
need(observer.includes('elif op == "sqrt":\n                value = objects[action["input"]].sqrt()')&&reference.includes('elif op == "sqrt":\n                value = objects[action["input"]].sqrt()'),"native and real pinned reference invoke sqrt");
need(reader.includes('cursor.take((3, 11, roles[action["input"]]), label)')&&reader.includes('cursor.query(handle, action["expected"], label + "/sqrt-metadata")'),"independent wire reader exact command then complete metadata");
need(reader.includes("len(host) == 38")&&reader.includes("for row in host[35:38]:")&&reader.includes('wanted_refusals == [5, 2, 5, 2, 2, 10, 2, 2]'),"exact full host/native refusal census");
function topFunction(s,name){const at=s.indexOf("def "+name+"(");if(at<0)return null;const ends=[s.indexOf("\ndef ",at+1),s.indexOf("\nclass ",at+1)].filter(x=>x>=0);return s.slice(at,ends.length?Math.min(...ends):s.length);}
let warningBodies=0;for(const p of [R+"/reference.py",R+"/read.py"])for(const n of ["verify_gradient_access","observed_gradient","read_gradient_access"]){const b=topFunction(B[p],n);if(b!==null){need(topFunction(A[p],n)===b,"complete warning helper unchanged "+p+"/"+n);warningBodies++;}}
need(warningBodies===4&&now(R+"/warning_controls.py")===B[R+"/warning_controls.py"],"four whole warning helper occurrences and unchanged14030 controls");
const contract=JSON.parse(A[N+"/contract.json"]),oldContract=JSON.parse(B[N+"/contract.json"]),ref=JSON.parse(A[R+"/source-contract.json"]),oldRef=JSON.parse(B[R+"/source-contract.json"]),pkg=JSON.parse(A[N+"/package-contract.json"]),oldPkg=JSON.parse(B[N+"/package-contract.json"]);
for(const[p,pin]of Object.entries(contract.production_files))need(p in A||p in B?eq(pin,id(now(p))):eq(pin,oldContract.production_files[p]),"complete current or unchanged production pin "+p);
for(const[p,pin]of Object.entries(ref.complete_reference_files))need(p in A||p in B?eq(pin,id(now(p))):eq(pin,oldRef.complete_reference_files[p]),"complete current or unchanged reference pin "+p);
for(const rel of Object.keys(contract.installed_package)){const p=N+"/package/"+rel;need(p in A?eq(contract.installed_package[rel],id(A[p]))&&eq(pkg.installed_package[rel],id(A[p])):eq(contract.installed_package[rel],oldContract.installed_package[rel])&&eq(pkg.installed_package[rel],oldPkg.installed_package[rel]),"whole installed package pin "+rel);}
need(Object.keys(contract.installed_package).length===11&&pkg.installed_files===11&&Object.keys(profile.helper_sources).length===9,"installed11/helpers9 unchanged");
for(const k of ["source","native","Owner","unchanged_native_limits","unchanged_public_frame_limits","planned_original_baseline","planned_original_builds","planned_complete_execution","complete_original_dtype_files","dependency_checkouts","process_owner","environment","qualification_seconds","cleanup_seconds"])need(eq(contract[k],oldContract[k]),"whole original process/Owner/build/resource obligation "+k);
for(const k of ["complete_original_sources","pinned_Torch","reference_execution","public_fields","local_gradient_warning_observation","negation_extension"])need(eq(ref[k],oldRef[k]),"whole original reference obligation "+k);
need(eq(ref.finite_population,{cases:80,actions:1036,captures:558,semantic_refusals:8,native_host_only_boundaries:38})&&eq(ref.fixture,id(A[R+"/fixtures.json"]))&&eq(contract.autograd_fixture,ref.fixture),"entire native/reference census and identical complete fixture");
need(pkg.planned_total_cases===80&&pkg.planned_total_actions===1036&&pkg.planned_captures_per_image===558&&contract.planned_finite_application.autograd_cases_per_side===80&&contract.planned_reference.complete_cases===80&&contract.planned_reference.complete_actions===1036&&contract.planned_reference.complete_captures===558,"all package/native/reference population gates");
const referenceCommon=id(A[R+"/common.py"]);for(const p of [R+"/reference.py",R+"/read.py",R+"/run.py"])need(A[p].includes(referenceCommon.sha256)&&!A[p].includes(id(B[R+"/common.py"]).sha256),"actual common importer current complete pin "+p);
const lineage=JSON.parse(A[N+"/source-derivations.json"]),oldLineage=JSON.parse(B[N+"/source-derivations.json"]),rows=lineage.current3908_integration.complete_file_rebindings,oldRows=oldLineage.current3908_integration.complete_file_rebindings;
need(eq(Object.keys(rows),Object.keys(oldRows))&&Object.keys(rows).length===21&&lineage.complete_parent_source_derivations===oldLineage.complete_parent_source_derivations,"all21 historical names and full original parent preserved");
for(const[name,row]of Object.entries(rows)){need(row.complete_parent===oldRows[name].complete_parent&&eq(row.parent_identity,oldRows[name].parent_identity),"whole original history source "+name);need(apply(row.complete_parent,row.complete_edits,false,name)===row.complete_current&&apply(row.complete_current,row.complete_edits,true,name)===row.complete_parent,"all complete historical forward/reverse "+name);need(eq(id(row.complete_current),row.current_identity)&&(row.path in A?row.complete_current===A[row.path]:row.complete_current===oldRows[name].complete_current),"whole current historical source "+name);}
need(eq(contract.source_derivations,id(A[N+"/source-derivations.json"]))&&eq(contract.production_files[N+"/source-derivations.json"],contract.source_derivations)&&eq(contract.reference_contract,id(A[R+"/source-contract.json"])),"whole lineage and reference contract pins");
for(const [p,key]of [[W,"pins"],[S,"variants"]]){const changes=L[p].complete_edits;need(changes.length===1&&changes[0].before.includes(key+" = ")&&changes[0].after.includes(key+" = ")&&apply(A[p],changes,true,p)===B[p],"only whole workflow pin dictionary changed "+p);}
const wm=[...A[W].matchAll(/^(\s*)pins = (\{.*\})$/gm)].filter(m=>N+"/contract.json"in JSON.parse(m[2]));need(wm.length===1,"one whole main source pin map");
for(const[p,pin]of Object.entries(JSON.parse(wm[0][2])))if(p in A||p in B)need(eq(pin,id(now(p))),"whole main workflow pin "+p);
const vs=raw=>JSON.parse([...raw.matchAll(/^\s*variants = (\{.*\})$/gm)][0][1]),newV=vs(A[S]),oldV=vs(B[S]);need(eq(newV.main3777,oldV.main3777),"entire main3777 warning variant unchanged");
for(const[p,pin]of Object.entries(newV.main3908.pins))need(eq(pin,id(now(p.startsWith(R+"/")?p:R+"/"+p))),"current3908 warning source pin "+p);
function steps(raw){const start=raw.indexOf("\n    steps:\n");need(start>=0,"complete actual workflow steps block");return raw.slice(start).split("\n").filter(l=>/^      -(?: |$)/.test(l));}
need(steps(A[W]).length===52&&eq(steps(A[W]),steps(B[W]))&&steps(A[S]).length===3&&eq(steps(A[S]),steps(B[S])),"all52 main and3 shared workflow steps retained, including six split entries");
need(Object.values(ext).filter(v=>typeof v==="boolean").every(v=>v===false),"extension actual/qualification flags all false");
return {schema:"heptatorch.public.sqrt-complete-integration-review.v1",status:"PASS_COMPLETE_INTEGRATION_SOURCE_ONLY",complete_checks:checks,check_count:checks.length,complete_production_identities:Object.entries(A).map(([path,s])=>({path,...id(s)})),complete_edit_count:editCount,complete_existing_path_count:27,new_paths:newPaths,population,method_census:methodCensus,whole_historical_rows:21,warning_helper_occurrences:warningBodies,main_workflow_steps:52,shared_workflow_steps:3,scope:{SOURCE_only:true,component_numerical_controls_rerun:false,original_72_cases_unchanged:true,original_8_baseline_unchanged:true,HIA_or_Owner_modified:false,Python_executed:false,native_executed:false,Torch_executed:false,actual_payload_or_log_read:false,START_created:false,refs_written:false,full_frontend_qualified:false,nonfinite_actual_qualified:false,zero_input_backward_qualified:false}};
}