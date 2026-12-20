function deriveSubtractionContractsAndWorkflows(input,U){
"use strict";
const N="tools/public_tensor_autograd_main3908_frontend_v1/",T="tests/public_tensor_autograd_main3908_frontend_v1/",R="tests/public_tensor_autograd_main3908_reference_v1/",W=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml",S=".github/workflows/hia-public-autograd-gradient-warning-source.yml";
const parent=input.complete_parent_sources,phase=input.complete_phase_A,files={...phase.files},ledger={};
for(const [p,row]of Object.entries(phase.complete_file_derivations))ledger[p]={parent_identity:row.parent_identity,current_identity:row.current_identity,complete_edits:row.complete_edits,whole_forward_and_inverse:row.whole_forward_and_inverse};
const need=(v,m)=>{if(!v)throw Error(m)},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),json=v=>JSON.stringify(v,null,2)+"\n";
function raw(p){const s=p in files?files[p]:parent[p];need(typeof s==="string","whole source "+p);return s;}
function record(p,value,edits){need(typeof parent[p]==="string","complete parent "+p);let f=parent[p],r=value;for(const e of edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"forward "+p+" "+e.label);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}for(const e of [...edits].reverse()){need(r.slice(e.offset,e.offset+e.after.length)===e.after,"inverse "+p+" "+e.label);r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);}need(f===value&&r===parent[p],"whole reverse and forward "+p);files[p]=value;ledger[p]={parent_identity:U.identity(parent[p]),current_identity:U.identity(value),complete_edits:edits,whole_forward_and_inverse:true};}
function whole(p,value,label){const before=parent[p];need(typeof before==="string","metadata beforeimage "+p);let a=0,b=0;while(a<before.length&&a<value.length&&before[a]===value[a])a++;while(b<before.length-a&&b<value.length-a&&before[before.length-1-b]===value[value.length-1-b])b++;record(p,value,before===value?[]:[{label,offset:a,before:before.slice(a,b?before.length-b:before.length),after:value.slice(a,b?value.length-b:value.length)}]);}
function replace(p,before,after,label){const s=parent[p],a=s.indexOf(before);need(a>=0&&s.indexOf(before,a+1)<0,"unique replacement "+p+" "+label);record(p,s.slice(0,a)+after+s.slice(a+before.length),[{label,offset:a,before,after}]);}
function updateEarlierChecker(obj,key,path){need(obj[key]&&obj[key].source_checker,"earlier full checker "+key);obj[key].subtraction_parent_source_checker=obj[key].source_checker;obj[key].source_checker=U.identity(raw(path));obj[key].subtraction_beforeimage_adapter=true;}
need(phase.status==="SOURCE_ONLY_NO_EXECUTION"&&phase.native_executed===false&&phase.Torch_executed===false&&phase.CPython_executed===false,"source-only complete phase A");
const fixture=JSON.parse(raw(T+"autograd-fixtures.json")),spec=JSON.parse(raw(N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json")),counts=phase.current_population;
need(fixture.cases.length===56&&fixture.cases.reduce((n,r)=>n+r.actions.length,0)===734&&fixture.host_rejections.length===26&&counts.captures===402&&counts.native_refusals===7,"whole planned population56/734/402");
need(raw(R+"fixtures.json")===raw(T+"autograd-fixtures.json"),"complete native/reference fixture equality");
const sub={source_only:true,source_extension:U.identity(raw(N+"sub-extension.json")),source_checker:U.identity(raw(T+"sub_source.py")),parent_abs_publication:"083f40522eb8d0913e22e1f9e035ec594739596e",complete_original48_cases_preserved:true,complete_original8_baseline_preserved:true,additional_cases:8,additional_actions:126,additional_captures:68,additional_grad_actions:25,additional_host_refusals:6,additional_native_shape_refusals:1,additional_methods:["Tensor.sub","Tensor.__sub__","Runtime._sub"],complete_original_methods_by_class:{Tensor:30,Runtime:40,NativeError:2},unchanged_class_methods_including_NativeError_pairs:72,new_class_methods_including_NativeError_pairs:75,native_command:[2,2],recorded_graph_kind:2,actual_forward:"scalar_binary operation2 -> subf -> addf",actual_backward:"scalar_previous_back_binary kind2 -> incoming_gadd_first / negf -> incoming_gadd_second",first_order_F32_only:true,rank_domain:[0,1,2,3,4],trailing_broadcast_enforced_by_unchanged_HIA:true,unchanged_Owner_and_HIA:true,cache_matmul_and_retain_grad_domain_unchanged:true,original_native_refusals_and_resource_limits_unchanged:true,actual_raw_values_and_zero_signs_preserved:true,metadata_failure_releases_new_result_without_replacing_primary_exception:true,warning_capture_policy_and_helpers_unchanged:true,original_strict_empty_stderr_unchanged:true,native_executed:false,Torch_executed:false,CPython_executed:false,numeric_qualified:false};
const ref=JSON.parse(parent[R+"source-contract.json"]),oldRef=JSON.parse(parent[R+"source-contract.json"]);
for(const p of Object.keys(ref.complete_reference_files))ref.complete_reference_files[p]=U.identity(raw(p));
ref.fixture=U.identity(raw(R+"fixtures.json"));
Object.assign(ref.finite_population,{cases:56,actions:734,captures:402,semantic_refusals:7,native_host_only_boundaries:26});
updateEarlierChecker(ref,"absolute_value_extension",T+"abs_source.py");
ref.subtraction_extension={...sub,exact_same_fixture:ref.fixture,same_pinned_Torch_and_original_eleven_predicates:true};
for(const k of ["complete_original_sources","pinned_Torch","reference_execution","public_fields","local_gradient_warning_observation","negation_extension"])need(same(ref[k],oldRef[k]),"all original reference obligations "+k);
need(same(ref.complete_reference_files[R+"warning_controls.py"],oldRef.complete_reference_files[R+"warning_controls.py"]),"complete warning controls unchanged");
whole(R+"source-contract.json",json(ref),"complete reference pins and56 fixture, every original warning/numeric/process predicate retained");
const pkg=JSON.parse(parent[N+"package-contract.json"]),oldPkg=JSON.parse(parent[N+"package-contract.json"]);
for(const rel of Object.keys(pkg.installed_package)){const p=N+"package/"+rel;if(p in files)pkg.installed_package[rel]=U.identity(files[p]);}
pkg.planned_captures_per_image=402;pkg.planned_total_cases=56;pkg.planned_total_actions=734;pkg.application_gate_status="PENDING_ORIGINAL48_PLUS_SUB8_AND_BASELINE8_COMPLETE_CURRENT3908_GATE";
updateEarlierChecker(pkg,"absolute_value_extension",T+"abs_source.py");pkg.subtraction_extension=sub;
need(same(pkg.negation_extension,oldPkg.negation_extension)&&pkg.installed_files===11,"complete old package domain and installed11 population retained");
whole(N+"package-contract.json",json(pkg),"whole installed API/profile and source-only subtraction plan");
const readme=[
"# Native Tensor and first-order Autograd on main3908",
"",
"The explicit main3908 Tensor API provides Tensor.sub(other) and left - right for two live Tensor operands in the same Runtime. They send the existing F32 subtraction request to the original native HIA service. The same API retains creation, addition, multiplication, sum, ReLU, negation, absolute value, and the previously bounded matmul and retained-gradient interfaces.",
"",
"    left = runtime.tensor([[1.0], [-2.0]], requires_grad=True)",
"    right = runtime.tensor([[0.5, -1.0, 2.0]], requires_grad=True)",
"    difference = left - right",
"    equivalent = left.sub(right)",
"    loss = difference.sum()",
"    loss.backward()",
"    left_gradient = left.grad",
"    right_gradient = right.grad",
"    left.grad = None",
"    right.grad = None",
"    # Both held gradient Tensors remain independently owned until closed.",
"    left_gradient.close()",
"    right_gradient.close()",
"    loss.close()",
"    equivalent.close()",
"    difference.close()",
"    right.close()",
"    left.close()",
"",
"The new finite domain is CPU F32, ranks zero through four, Tensor operands, and ordinary first-order gradients. Shape and trailing-dimension broadcasting are enforced by the native service. Python does not compute forward values, gradients, shape broadcasting or a fallback. This addition does not accept scalar operands or alpha and does not add a reverse-scalar operator. Nonfinite-value and higher-order behavior remain outside this new finite qualification.",
"",
"The public request is [2, 2, left_handle, right_handle], and its tracked graph record is kind2. The original backward route sends the upstream contribution to the left operand and its native sign inversion to the right, using the original broadcast reduction indices. Every actual binary32 value retains its zero sign. Expected signed-zero bytes are explicit where needed; actual values are never normalized.",
"",
"All 72 pre-existing method definitions remain byte-identical: 30 Tensor methods, 40 Runtime methods including both grad definitions, and two NativeError methods including pairs. The three additions use the existing lock, queued-finalizer drain, same-Owner checks, adoption, metadata and release paths. If metadata fails, the new result is released and a cleanup failure is attached without replacing the original exception. Public91, public92, existing retained matmul, Session closure and the request journal remain unchanged. A subtraction result does not become a new matmul operand or retain_grad target.",
"",
"The complete planned gate preserves all 48 Autograd cases and eight ordinary Tensor baseline cases and appends eight subtraction cases to each independent cold image. Each side now has 56 cases, 734 actions, 402 captures including the two returned-lifetime observations, 138 explicit grad reads, seven native refusals, and 26 host-only refusals. The eight new cases cover method/operator orientation, signed-zero forward values and seeds, rank2/rank3 broadcasting, untracked rank4 values, empty dimensions, shared parents, repeated backward and cleared held gradients, incompatible shapes with complete Owner rollback, and release/GC before backward.",
"",
"The same whole fixture feeds the pinned Torch process and the pure complete-value comparison. All eleven original reference provenance predicates and strict empty-stderr custody remain mandatory. The warning repair still performs each actual Tensor.grad read, permits only the precisely specified intentional non-leaf warning, records the complete warning, and restores filters. Its policy, three helpers and 14,030-byte control file are unchanged; no additional intentional non-leaf warning is introduced by these eight cases.",
"",
"The package binds the existing main3908 source and image, original 64 units, 132 paired cold products, 130 runtime build children, eight linker children, original ELF/stack readers, and 32,732 external call rows. No native source, Owner, compiler, image, default profile or resource limit changes here. The complete original221 interfaces and separate326/getw proof remain. The subtraction source layer binds180 complete functions from34 whole modules plus the entire original Owner; its310 unexpanded callees remain explicit.",
"",
"This package is SOURCE_ONLY. Complete new source, native application and pinned-reference evidence must be produced and received before the added scope can qualify. Historical failures and all older source layers are preserved; this source package claims no new native or Torch execution.",
""
].join("\n");
whole(N+"README.md",readme,"document ordinary native Tensor subtraction and explicit pending56-case domain");
const integration=[
"# Subtraction integration and immutable source boundaries",
"",
"Production starts from the complete published Abs afterimages at 083f40522eb8d0913e22e1f9e035ec594739596e. The component API/profile/fixture bytes are reused without alteration. The source checker first binds the actual subtraction package and complete56 fixture, then exposes exact full Abs beforeimages. Abs and Neg perform their original source checks on those verified beforeimages before the original21-source and326/getw lineage runs. The physical receipts always describe the actual installed files; historical text is not represented as a new physical read.",
"",
"The new sub-extension.json includes every component beforeimage and exact forward/inverse edit, all180 complete selected HIA functions,34 whole-module origins, and the complete original Owner. Each body is compared at its exact byte offset in the original native64 plan. Direct-call names and multiplicities are explicit, including the original first-contribution incoming_gadd write. Unexpanded successors remain listed, and no whole transitive closure or native execution is claimed.",
"",
"The original48 cases, baseline8, six native refusals and20 host-only boundaries remain complete. Eight subtraction cases append126 actions,68 captures,25 grad reads, one native shape refusal and six host-only refusals. The planned per-side population is56 cases/734 actions/402 captures/138 grad reads, with seven native refusals and26 host-only boundaries. Both images consume the same fixture as the pinned Torch reference; all actual binary32 bytes, original shape/stride/dtype fields, Owner rollback and held-gradient lifecycle checks remain.",
"",
"All72 original class methods including NativeError.pairs are retained, and only Tensor.sub, Tensor.__sub__ and Runtime._sub are added. The additions do not widen matmul or retain_grad provenance. Every original warning helper, policy, strict empty-stderr predicate and the full14,030-byte controls file remains unchanged. The original eleven getw controls still test all326 sites and their exact refusal branches.",
"",
"Exactly eleven installed files and nine fixed helper sources remain. The original native/dtype/build/resource inputs and all workflow commands are unchanged. The main46-step workflow changes only its complete source-pin dictionary; the shared three-step warning workflow changes only main3908 source pins and preserves the complete main3777 variant. No workflow, native process, Torch process or archive is executed while preparing this source package.",
"",
"Complete beforeimages and reversible edits are retained for all changed consumers, contracts and workflow maps. The large lineage retains the entire original parent lineage and all21 historical rows, and appends this stage to the affected current rows. Bounded text pieces reconstruct its entire UTF8/SHA/Git identity; they are a source storage mechanism rather than a reduced report.",
""
].join("\n");
whole(N+"INTEGRATION.md",integration,"document exact Sub-to-Abs-to-Neg layering and unchanged workflow execution");
const lineage=JSON.parse(parent[N+"source-derivations.json"]),oldLineage=JSON.parse(parent[N+"source-derivations.json"]);
const keys=Object.keys(lineage.current3908_integration.complete_file_rebindings);need(keys.length===21,"all21 historical names");let changed=0;
for(const name of keys){const row=lineage.current3908_integration.complete_file_rebindings[name],path=row.path;if(path in files&&files[path]!==row.complete_current){need(row.complete_current===parent[path]&&same(row.current_identity,U.identity(parent[path])),"whole current Abs history beforeimage "+name);const d=ledger[path];need(d&&same(d.parent_identity,row.current_identity)&&same(d.current_identity,U.identity(files[path])),"whole exact current history edits "+path);row.complete_edits.push(...d.complete_edits);row.complete_current=files[path];row.current_identity=U.identity(files[path]);changed++;}}
need(lineage.complete_parent_source_derivations===oldLineage.complete_parent_source_derivations&&same(keys,Object.keys(lineage.current3908_integration.complete_file_rebindings)),"entire old parent and21 histories preserved");
updateEarlierChecker(lineage,"negation_extension",T+"neg_source.py");updateEarlierChecker(lineage,"absolute_value_extension",T+"abs_source.py");
lineage.subtraction_extension={...sub,exact_abs_parent_lineage:U.identity(parent[N+"source-derivations.json"]),explicit_verified_beforeimages:true,changed_current_history_rows:changed,complete_original_gradient_warning_policy_preserved:true,unchanged_warning_control_file:U.identity(parent[R+"warning_controls.py"])};
need(same(lineage.local_gradient_warning_observation,oldLineage.local_gradient_warning_observation),"entire historical warning repair preserved");
{
 const path=N+"source-derivations.json";let working=parent[path];const edits=[];
 const embedded=(value,indent)=>JSON.stringify(value,null,2).replace(/\n/g,"\n"+" ".repeat(indent));
 function patchValue(a,b,label){if(a===b)return;const pos=working.indexOf(a);need(pos>=0&&working.indexOf(a,pos+1)<0,"unique complete lineage value "+label);let prefix=0,suffix=0;while(prefix<a.length&&prefix<b.length&&a[prefix]===b[prefix])prefix++;while(suffix<a.length-prefix&&suffix<b.length-prefix&&a[a.length-1-suffix]===b[b.length-1-suffix])suffix++;const e={label,offset:pos+prefix,before:a.slice(prefix,suffix?a.length-suffix:a.length),after:b.slice(prefix,suffix?b.length-suffix:b.length)};need(working.slice(e.offset,e.offset+e.before.length)===e.before,"lineage value coordinate");working=working.slice(0,e.offset)+e.after+working.slice(e.offset+e.before.length);edits.push(e);}
 for(const name of keys)patchValue(embedded(oldLineage.current3908_integration.complete_file_rebindings[name],6),embedded(lineage.current3908_integration.complete_file_rebindings[name],6),"whole current historical source row "+name);
 for(const name of ["negation_extension","absolute_value_extension"])patchValue('  "'+name+'": '+embedded(oldLineage[name],2),'  "'+name+'": '+embedded(lineage[name],2),"whole preceding source extension "+name);
 need(working.endsWith("\n}\n"),"exact root lineage EOF");const at=working.length-3,tail=',\n  "subtraction_extension": '+embedded(lineage.subtraction_extension,2)+"\n}\n";
 edits.push({label:"append explicit source-only Sub lineage",offset:at,before:"\n}\n",after:tail});working=working.slice(0,at)+tail;
 need(working===json(lineage),"whole independently serialized lineage equals all exact field edits");
 record(path,working,edits);
}
const contract=JSON.parse(parent[N+"contract.json"]),oldContract=JSON.parse(parent[N+"contract.json"]);
for(const p of Object.keys(contract.production_files))if(p in files)contract.production_files[p]=U.identity(files[p]);
contract.production_files[N+"sub-extension.json"]=U.identity(raw(N+"sub-extension.json"));
contract.production_files[T+"sub_source.py"]=U.identity(raw(T+"sub_source.py"));
for(const rel of Object.keys(contract.installed_package)){const p=N+"package/"+rel;if(p in files)contract.installed_package[rel]=U.identity(files[p]);}
contract.autograd_fixture=ref.fixture;contract.reference_contract=U.identity(raw(R+"source-contract.json"));contract.source_derivations=U.identity(raw(N+"source-derivations.json"));
Object.assign(contract.planned_finite_application,{autograd_cases_per_side:56,fixture_actions_per_side:734,public_captures_per_side:402,host_only_rejections_per_side:26,appended_cases_per_side:40,native_validation_refusals_per_side:[5,2,5,2,2,10,2],additional_sub_shape_Owner_rollback_required:true,source_scope:"CPU F32 rank0..4 creation/add/sub/sum/mul/relu/neg/abs, abs contiguous zero-offset; source-owned tracked public32 matmul; unchanged public57/91/92/93 and canonical publication"});
Object.assign(contract.planned_reference,{complete_cases:56,complete_actions:734,complete_captures:402,actual_exception_classes:Array(7).fill("RuntimeError"),reference_contract:contract.reference_contract});
contract.canonical_publication_scope.created_node_operations=spec.autograd_contract.created_node_operations;
updateEarlierChecker(contract,"negation_extension",T+"neg_source.py");updateEarlierChecker(contract,"absolute_value_extension",T+"abs_source.py");
contract.local_gradient_warning_observation.reference_contract=contract.reference_contract;
contract.subtraction_extension={...sub,exact_abs_parent_reference_contract:U.identity(parent[R+"source-contract.json"]),exact_current_reference_fixture:ref.fixture};
for(const k of ["source","native","Owner","unchanged_native_limits","unchanged_public_frame_limits","planned_original_baseline","planned_original_builds","planned_complete_execution","complete_original_dtype_files","dependency_checkouts","process_owner","environment","qualification_seconds","cleanup_seconds"])need(same(contract[k],oldContract[k]),"complete old build/process/resource obligation "+k);
need(same(contract.local_gradient_warning_observation.policy,oldContract.local_gradient_warning_observation.policy)&&same(contract.local_gradient_warning_observation.source_controls,oldContract.local_gradient_warning_observation.source_controls),"entire strict warning policy and original control source");
whole(N+"contract.json",json(contract),"complete56 source pins and same original numeric/Owner/resource obligations");
const wm=[...parent[W].matchAll(/^(\s*)pins = (\{.*\})$/gm)].filter(m=>N+"contract.json" in JSON.parse(m[2]));
need(wm.length===1,"single complete main workflow pin dictionary");const m=wm[0],oldPins=JSON.parse(m[2]),nextPins={...oldPins};
for(const [p,pin]of Object.entries(contract.production_files))if(p in oldPins||p===N+"sub-extension.json"||p===T+"sub_source.py")nextPins[p]=pin;
for(const p of Object.keys(oldPins))if(p in files&&p!==W&&p!==S)nextPins[p]=U.identity(files[p]);
need(N+"contract.json" in oldPins,"whole main contract pinned");nextPins[N+"contract.json"]=U.identity(raw(N+"contract.json"));
replace(W,m[0],m[1]+"pins = "+JSON.stringify(nextPins),"all46 original workflow steps; only exact updated source dictionary");
const sm=[...parent[S].matchAll(/^(\s*)variants = (\{.*\})$/gm)];need(sm.length===1,"single shared warning variants dictionary");
const q=sm[0],oldVariants=JSON.parse(q[2]),variants=JSON.parse(q[2]);need(Object.keys(variants).length===2&&variants.main3777&&variants.main3908,"two original warning variants");
for(const p of Object.keys(variants.main3908.pins)){const full=p.startsWith(R)?p:R+p;variants.main3908.pins[p]=U.identity(raw(full));}
need(same(variants.main3777,oldVariants.main3777),"complete original main3777 warning variant unchanged");
replace(S,q[0],q[1]+"variants = "+JSON.stringify(variants),"only main3908 whole pins, exact shared warning commands and main3777");
need(files[W].replace(m[1]+"pins = "+JSON.stringify(nextPins),m[0])===parent[W],"whole46-step workflow inverse");
need(files[S].replace(q[1]+"variants = "+JSON.stringify(variants),q[0])===parent[S],"whole3-step warning workflow inverse");
const newOnly=Object.keys(files).filter(p=>!(p in parent));
need(same(newOnly,[N+"sub-extension.json",T+"sub_source.py"]),"exact new two source files");
need(raw(R+"warning_controls.py")===parent[R+"warning_controls.py"],"original14030 warning controls unmodified");
return {schema:"heptatorch.public.sub-complete-integration-source.v1",status:"PASS_COMPLETE_SUBTRACTION_INTEGRATION_SOURCE_DERIVATION_ONLY",files,complete_file_derivations:ledger,complete_production_roster:Object.entries(files).map(([path,value])=>({path,...U.identity(value)})),exact_new_paths:newOnly,unchanged21_history_names:keys,changed_history_rows:changed,planned_population:{cases_per_side:56,actions_per_side:734,captures_per_side:402,baseline_cases_per_side:8,native_refusals_per_side:7,original_native_refusals_per_side:6,host_rejections_per_side:26,original48_cases_preserved:true,additional_sub_cases:8,additional_sub_actions:126,additional_sub_captures:68,explicit_grad_actions_per_side:138},warning_policy_functions_and_controls_changed:false,main_workflow_pin_count_before:Object.keys(oldPins).length,main_workflow_pin_count_after:Object.keys(nextPins).length,warning_workflow_main3777_changed:false,workflow_bodies_changed:false,native_executed:false,Torch_executed:false,CPython_executed:false,workflow_dispatched:false,refs_written:false};
}