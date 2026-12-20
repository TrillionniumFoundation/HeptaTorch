function composeSqrtIntegrationMetadata(input,U){
"use strict";
const {N,T,R,W,S}=input.paths,B=input.complete_parent_sources,phase=input.complete_phase_A,A={},ledger={},checks=[];
const need=(v,l)=>{checks.push({label:l,pass:!!v});if(!v)throw Error(l);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),json=v=>JSON.stringify(v,null,2)+"\n";
need(input.source_parent_publication==="60f9b939a655307a00fe84bac2ac17e4fd583602","whole real published Square27 source parent");
need(input.component_publication===null||/^[0-9a-f]{40}$/.test(input.component_publication),"component publication recorded only when actually known; fixed Ready remains explicit");
for(const p of input.phase_A_order){need(typeof phase.files[p]==="string","complete deterministic phaseA source "+p);A[p]=phase.files[p];if(phase.complete_file_derivations[p])ledger[p]=phase.complete_file_derivations[p];}
need(eq(Object.keys(A),Object.keys(phase.files)),"all phaseA dictionary positions were reserved in fixed order");
function raw(p){const s=Object.prototype.hasOwnProperty.call(A,p)?A[p]:B[p];need(typeof s==="string","complete source "+p);return s;}
function record(p,after,edits){let f=B[p],r=after;need(typeof f==="string","whole parent source "+p);for(const e of edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"whole forward "+p+" "+e.label);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}for(const e of [...edits].reverse()){need(r.slice(e.offset,e.offset+e.after.length)===e.after,"whole inverse "+p+" "+e.label);r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);}need(f===after&&r===B[p],"all text recovered "+p);A[p]=after;ledger[p]={parent_identity:U.identity(B[p]),current_identity:U.identity(after),complete_edits:edits,whole_forward_and_inverse:true};}
function whole(p,after,label){const before=B[p];need(typeof before==="string","whole metadata before "+p);let i=0,j=0;while(i<before.length&&i<after.length&&before[i]===after[i])i++;while(j<before.length-i&&j<after.length-i&&before[before.length-1-j]===after[after.length-1-j])j++;record(p,after,before===after?[]:[{label,offset:i,before:before.slice(i,j?before.length-j:before.length),after:after.slice(i,j?after.length-j:after.length)}]);}
function replace(p,b,a,label){const s=B[p];need(s.split(b).length===2,"unique whole metadata dictionary "+label);const at=s.indexOf(b);record(p,s.slice(0,at)+a+s.slice(at+b.length),[{label,offset:at,before:b,after:a}]);}
function earlier(obj,key,path){need(obj[key]&&obj[key].source_checker,"complete existing source checker "+key);obj[key].sqrt_parent_source_checker=obj[key].source_checker;obj[key].source_checker=U.identity(raw(path));obj[key].sqrt_beforeimage_adapter=true;}
const fixture=JSON.parse(raw(T+"/autograd-fixtures.json")),spec=JSON.parse(raw(N+"/package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"));
const acts=fixture.cases.flatMap(c=>c.actions),census={cases:fixture.cases.length,actions:acts.length,captures:acts.filter(a=>a.expected!=null).length+2,grad_actions:acts.filter(a=>a.op==="grad").length,native_refusals:acts.filter(a=>"native_status"in a).length,host_refusals:fixture.host_rejections.length};
need(eq(census,{cases:80,actions:1036,captures:558,grad_actions:191,native_refusals:8,host_refusals:38}),"complete80/1036/558/191 source population");
need(raw(T+"/autograd-fixtures.json")===raw(R+"/fixtures.json"),"same complete native and reference fixture bytes");
const sqrt={source_only:true,source_extension:U.identity(raw(N+"/sqrt-extension.json")),source_checker:U.identity(raw(T+"/sqrt_source.py")),...input.complete_sqrt_metadata};
need(sqrt.parent_Square_publication===input.source_parent_publication
     &&sqrt.component_publication===input.component_publication
     &&eq(sqrt.native_command,[3,11])&&sqrt.recorded_graph_kind===11
     &&sqrt.complete_original72_cases_preserved===true
     &&sqrt.unchanged_class_methods===79&&sqrt.new_class_methods===81
     &&sqrt.complete_current_HIA_bodies===279&&sqrt.complete_current_modules===42
     &&sqrt.native_executed===false&&sqrt.Torch_executed===false&&sqrt.CPython_executed===false,
     "fixed complete Sqrt metadata and source-only boundaries");
const ref=JSON.parse(B[R+"/source-contract.json"]),oldRef=JSON.parse(B[R+"/source-contract.json"]);
for(const p of Object.keys(ref.complete_reference_files))ref.complete_reference_files[p]=U.identity(raw(p));
ref.fixture=U.identity(raw(R+"/fixtures.json"));Object.assign(ref.finite_population,{cases:80,actions:1036,captures:558,semantic_refusals:8,native_host_only_boundaries:38});
earlier(ref,"absolute_value_extension",T+"/abs_source.py");earlier(ref,"subtraction_extension",T+"/sub_source.py");earlier(ref,"division_extension",T+"/div_source.py");earlier(ref,"square_extension",T+"/square_source.py");ref.sqrt_extension={...sqrt,exact_same_fixture:ref.fixture,same_pinned_Torch_and_original_eleven_predicates:true};
for(const k of["complete_original_sources","pinned_Torch","reference_execution","public_fields","local_gradient_warning_observation","negation_extension"])need(eq(ref[k],oldRef[k]),"complete original reference obligation "+k);
need(eq(ref.complete_reference_files[R+"/warning_controls.py"],oldRef.complete_reference_files[R+"/warning_controls.py"]),"complete14030 warning controls pin unchanged");
whole(R+"/source-contract.json",json(ref),"all reference source pins,80 fixture and unchanged original predicates");
const pkg=JSON.parse(B[N+"/package-contract.json"]),oldPkg=JSON.parse(B[N+"/package-contract.json"]);
for(const rel of Object.keys(pkg.installed_package)){const p=N+"/package/"+rel;if(p in A)pkg.installed_package[rel]=U.identity(A[p]);}
pkg.planned_captures_per_image=558;pkg.planned_total_cases=80;pkg.planned_total_actions=1036;pkg.application_gate_status="PENDING_ORIGINAL72_PLUS_SQRT8_AND_BASELINE8_COMPLETE_CURRENT3908_GATE";
earlier(pkg,"absolute_value_extension",T+"/abs_source.py");earlier(pkg,"subtraction_extension",T+"/sub_source.py");earlier(pkg,"division_extension",T+"/div_source.py");earlier(pkg,"square_extension",T+"/square_source.py");pkg.sqrt_extension=sqrt;
need(eq(pkg.negation_extension,oldPkg.negation_extension)&&pkg.installed_files===11,"original package and installed11 complete domain preserved");
whole(N+"/package-contract.json",json(pkg),"complete installed API/profile and independent source-only Sqrt plan");
whole(N+"/README.md",input.complete_README,"ordinary native Sqrt API and exact pending80-case scope");
whole(N+"/INTEGRATION.md",input.complete_INTEGRATION,"complete Sqrt/Square/Div/Sub/Abs/Neg lineage and fixed workflow boundaries");
const lineage=JSON.parse(B[N+"/source-derivations.json"]),oldLineage=JSON.parse(B[N+"/source-derivations.json"]),keys=Object.keys(lineage.current3908_integration.complete_file_rebindings);need(keys.length===21,"all21 original source rows");let changed=0;
for(const name of keys){const row=lineage.current3908_integration.complete_file_rebindings[name],path=row.path;if(path in A&&A[path]!==row.complete_current){need(row.complete_current===B[path]&&eq(row.current_identity,U.identity(B[path])),"whole current published Square source "+name);const d=ledger[path];need(d&&eq(d.parent_identity,row.current_identity)&&eq(d.current_identity,U.identity(A[path])),"precise complete row edits "+path);row.complete_edits.push(...d.complete_edits);row.complete_current=A[path];row.current_identity=U.identity(A[path]);changed++;}}
need(lineage.complete_parent_source_derivations===oldLineage.complete_parent_source_derivations&&eq(keys,Object.keys(lineage.current3908_integration.complete_file_rebindings)),"entire historical parent and exact21 names retained");
earlier(lineage,"negation_extension",T+"/neg_source.py");earlier(lineage,"absolute_value_extension",T+"/abs_source.py");earlier(lineage,"subtraction_extension",T+"/sub_source.py");earlier(lineage,"division_extension",T+"/div_source.py");earlier(lineage,"square_extension",T+"/square_source.py");
lineage.sqrt_extension={...sqrt,exact_Square_parent_lineage:U.identity(B[N+"/source-derivations.json"]),explicit_verified_beforeimages:true,changed_current_history_rows:changed,complete_original_gradient_warning_policy_preserved:true,unchanged_warning_control_file:U.identity(B[R+"/warning_controls.py"])};
need(eq(lineage.local_gradient_warning_observation,oldLineage.local_gradient_warning_observation),"entire historical warning repair preserved");
{
 const p=N+"/source-derivations.json";let work=B[p];const es=[],embedded=(v,n)=>JSON.stringify(v,null,2).replace(/\n/g,"\n"+" ".repeat(n));
 function patch(b,a,label){if(b===a)return;need(work.split(b).length===2,"unique full lineage value "+label);const at=work.indexOf(b);let i=0,j=0;while(i<b.length&&i<a.length&&b[i]===a[i])i++;while(j<b.length-i&&j<a.length-i&&b[b.length-1-j]===a[a.length-1-j])j++;const e={label,offset:at+i,before:b.slice(i,j?b.length-j:b.length),after:a.slice(i,j?a.length-j:a.length)};work=work.slice(0,e.offset)+e.after+work.slice(e.offset+e.before.length);es.push(e);}
 for(const name of keys)patch(embedded(oldLineage.current3908_integration.complete_file_rebindings[name],6),embedded(lineage.current3908_integration.complete_file_rebindings[name],6),"entire current historical source row "+name);
 for(const key of["negation_extension","absolute_value_extension","subtraction_extension","division_extension","square_extension"])patch('  "'+key+'": '+embedded(oldLineage[key],2),'  "'+key+'": '+embedded(lineage[key],2),"complete preceding source extension "+key);
 need(work.endsWith("\n}\n"),"whole original lineage EOF");const at=work.length-3,tail=',\n  "sqrt_extension": '+embedded(lineage.sqrt_extension,2)+"\n}\n";es.push({label:"append independent SOURCE-only Sqrt lineage",offset:at,before:"\n}\n",after:tail});work=work.slice(0,at)+tail;need(work===json(lineage),"complete structured and exact-text lineage agree");record(p,work,es);
}
const contract=JSON.parse(B[N+"/contract.json"]),oldContract=JSON.parse(B[N+"/contract.json"]);
for(const p of Object.keys(contract.production_files))if(p in A)contract.production_files[p]=U.identity(A[p]);
contract.production_files[N+"/sqrt-extension.json"]=U.identity(raw(N+"/sqrt-extension.json"));contract.production_files[T+"/sqrt_source.py"]=U.identity(raw(T+"/sqrt_source.py"));
for(const rel of Object.keys(contract.installed_package)){const p=N+"/package/"+rel;if(p in A)contract.installed_package[rel]=U.identity(A[p]);}
contract.autograd_fixture=ref.fixture;contract.reference_contract=U.identity(raw(R+"/source-contract.json"));contract.source_derivations=U.identity(raw(N+"/source-derivations.json"));
Object.assign(contract.planned_finite_application,{autograd_cases_per_side:80,fixture_actions_per_side:1036,public_captures_per_side:558,host_only_rejections_per_side:38,appended_cases_per_side:64,native_validation_refusals_per_side:[5,2,5,2,2,10,2,2],source_scope:"CPU F32 rank0..4 creation/add/sub/div/square/sqrt/sum/mul/relu/neg/abs, abs contiguous zero-offset; source-owned tracked public32 matmul; unchanged public57/91/92/93 and canonical publication"});
Object.assign(contract.planned_reference,{complete_cases:80,complete_actions:1036,complete_captures:558,actual_exception_classes:Array(8).fill("RuntimeError"),reference_contract:contract.reference_contract});
contract.canonical_publication_scope.created_node_operations=spec.autograd_contract.created_node_operations;
earlier(contract,"negation_extension",T+"/neg_source.py");earlier(contract,"absolute_value_extension",T+"/abs_source.py");earlier(contract,"subtraction_extension",T+"/sub_source.py");earlier(contract,"division_extension",T+"/div_source.py");earlier(contract,"square_extension",T+"/square_source.py");contract.local_gradient_warning_observation.reference_contract=contract.reference_contract;
contract.sqrt_extension={...sqrt,exact_Square_parent_reference_contract:U.identity(B[R+"/source-contract.json"]),exact_current_reference_fixture:ref.fixture};
for(const k of["source","native","Owner","unchanged_native_limits","unchanged_public_frame_limits","planned_original_baseline","planned_original_builds","planned_complete_execution","complete_original_dtype_files","dependency_checkouts","process_owner","environment","qualification_seconds","cleanup_seconds"])need(eq(contract[k],oldContract[k]),"complete original source/build/process/resource obligation "+k);
need(eq(contract.local_gradient_warning_observation.policy,oldContract.local_gradient_warning_observation.policy)&&eq(contract.local_gradient_warning_observation.source_controls,oldContract.local_gradient_warning_observation.source_controls),"strict warning policy and all controls unchanged");
need(eq(contract.production_files[N+"/source-derivations.json"],contract.source_derivations),"both complete current lineage pins agree");
whole(N+"/contract.json",json(contract),"all80-case source pins with original Owner/numeric/resource constraints");
const wm=[...B[W].matchAll(/^(\s*)pins = (\{.*\})$/gm)].filter(m=>N+"/contract.json"in JSON.parse(m[2]));need(wm.length===1,"single entire main workflow pin map");const m=wm[0],oldPins=JSON.parse(m[2]),nextPins={...oldPins};
for(const[p,pin]of Object.entries(contract.production_files))if(p in oldPins||p===N+"/sqrt-extension.json"||p===T+"/sqrt_source.py")nextPins[p]=pin;
for(const p of Object.keys(oldPins))if(p in A&&p!==W&&p!==S)nextPins[p]=U.identity(A[p]);
need(N+"/contract.json"in oldPins,"original main contract pin");nextPins[N+"/contract.json"]=U.identity(raw(N+"/contract.json"));
replace(W,m[0],m[1]+"pins = "+JSON.stringify(nextPins),"only source pin map; all52 original main workflow steps unchanged");
const sm=[...B[S].matchAll(/^(\s*)variants = (\{.*\})$/gm)];need(sm.length===1,"single shared warning variants map");const q=sm[0],oldVariants=JSON.parse(q[2]),variants=JSON.parse(q[2]);need(Object.keys(variants).length===2&&variants.main3777&&variants.main3908,"both unchanged warning variants");
for(const p of Object.keys(variants.main3908.pins)){const full=p.startsWith(R+"/")?p:R+"/"+p;variants.main3908.pins[p]=U.identity(raw(full));}
need(eq(variants.main3777,oldVariants.main3777),"whole main3777 variant unchanged");replace(S,q[0],q[1]+"variants = "+JSON.stringify(variants),"only main3908 source pins; original three warning steps unchanged");
need(A[W].replace(m[1]+"pins = "+JSON.stringify(nextPins),m[0])===B[W]&&A[S].replace(q[1]+"variants = "+JSON.stringify(variants),q[0])===B[S],"whole workflow bodies and all steps reverse exactly");
need(raw(R+"/warning_controls.py")===B[R+"/warning_controls.py"],"original14030 controls text unchanged");
const newOnly=Object.keys(A).filter(p=>!(p in B));need(eq(newOnly,[N+"/sqrt-extension.json",T+"/sqrt_source.py"]),"exact two independent new source files");
const unused={};for(const[p,row]of Object.entries(ledger)){need(p in A,"no orphan full edit ledger");unused[p]=row;}
return {schema:"heptatorch.public.sqrt-complete-integration-source.v1",status:"PASS_COMPLETE_SQRT_INTEGRATION_SOURCE_DERIVATION_ONLY",source_parent_publication:input.source_parent_publication,files:A,complete_file_derivations:ledger,complete_production_roster:Object.entries(A).map(([path,text])=>({path,...U.identity(text)})),exact_new_paths:newOnly,unchanged21_history_names:keys,changed_history_rows:changed,complete_source_checks:checks,planned_population:census,baseline_cases_per_side:8,complete_new_HIA_source_bodies:279,whole_source_modules:42,warning_policy_functions_and_controls_changed:false,main_workflow_pin_count_before:Object.keys(oldPins).length,main_workflow_pin_count_after:Object.keys(nextPins).length,warning_workflow_main3777_changed:false,workflow_bodies_changed:false,native_executed:false,Torch_executed:false,CPython_executed:false,workflow_dispatched:false,refs_written:false,nonfinite_runtime_equivalence_qualified:false};
}