function deriveAbsContractsAndWorkflows(input,U) {
 const N="tools/public_tensor_autograd_main3908_frontend_v1/",T="tests/public_tensor_autograd_main3908_frontend_v1/",R="tests/public_tensor_autograd_main3908_reference_v1/",W=".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml",S=".github/workflows/hia-public-autograd-gradient-warning-source.yml";
 const parent=input.complete_parent_sources, phase=input.complete_phase_A,files={...phase.files}, ledger={...phase.complete_file_derivations};
 function need(ok,label){if(!ok)throw Error(label);}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function raw(path){const x=path in files?files[path]:parent[path];need(typeof x==="string","complete source "+path);return x;}
 function json(v){return JSON.stringify(v,null,2)+"\n";}
 function record(path,value,edits){
  need(typeof parent[path]==="string","whole parent "+path);
  let f=parent[path];for(const e of edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"forward "+path+" "+e.label);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
  let r=value;for(const e of [...edits].reverse()){need(r.slice(e.offset,e.offset+e.after.length)===e.after,"inverse "+path+" "+e.label);r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);}
  need(f===value&&r===parent[path],"complete two-way "+path);
  files[path]=value;ledger[path]={parent_identity:U.identity(parent[path]),current_identity:U.identity(value),complete_edits:edits,whole_forward_and_inverse:true};
 }
 function whole(path,value,label){
  const before=parent[path];need(typeof before==="string","existing metadata "+path);let p=0,t=0;
  while(p<before.length&&p<value.length&&before[p]===value[p])p++;
  while(t<before.length-p&&t<value.length-p&&before[before.length-1-t]===value[value.length-1-t])t++;
  record(path,value,before===value?[]:[{label,offset:p,before:before.slice(p,before.length-t),after:value.slice(p,value.length-t)}]);
 }
 function replace(path,before,after,label){
  const value=parent[path],p=value.indexOf(before);need(p>=0&&value.indexOf(before,p+1)<0,"unique source edit "+path+" "+label);
  record(path,value.slice(0,p)+after+value.slice(p+before.length),[{label,offset:p,before,after}]);
 }
 need(phase.status==="SOURCE_ONLY_NO_EXECUTION","explicit unchanged phase-A source status");
 need(phase.native_executed===false&&phase.Torch_executed===false&&phase.CPython_executed===false,"no inherited execution");
 const fixture=JSON.parse(raw(T+"autograd-fixtures.json")),spec=JSON.parse(raw(N+"package/heptatorch/profiles/tensor_f32_autograd_main3908_v1.json"));
 const counts=phase.current_population;
 need(fixture.cases.length===48&&fixture.cases.reduce((n,c)=>n+c.actions.length,0)===608&&fixture.host_rejections.length===20&&counts.captures===334,"complete actual planned fixture population");
 need(raw(R+"fixtures.json")===raw(T+"autograd-fixtures.json"),"same complete native/reference fixture raw bytes");
 const abs={
  source_only:true,source_extension:U.identity(raw(N+"abs-extension.json")),source_checker:U.identity(raw(T+"abs_source.py")),
  parent_neg_publication:"536caffa5d1ca10e1e19f432e3444b4488d64042",
  complete_original40_cases_preserved:true,complete_original8_baseline_preserved:true,
  additional_cases:8,additional_actions:100,additional_captures:57,additional_host_refusals:2,
  additional_methods:["Tensor.abs","Tensor.__abs__","Runtime._abs"],
  unchanged_Tensor_and_Runtime_methods:67,unchanged_class_methods_including_NativeError:68,
  new_class_methods_including_NativeError:71,native_command:[3,26],recorded_graph_kind:54,
  actual_forward:"half_sign_previous_unary -> opt_in_abs_f32",
  actual_backward:"leaky_relu_previous_apply_node -> absbackward -> incoming_gadd",
  first_order_F32_only:true,rank_domain:[0,1,2,3,4],zero_offset_required:true,contiguous_required:true,
  unchanged_Owner_and_HIA:true,cache_matmul_and_retain_grad_domain_unchanged:true,
  original_native_refusals_and_resource_limits_unchanged:true,
  actual_raw_values_and_zero_signs_preserved:true,metadata_failure_releases_new_result_without_replacing_primary_exception:true,
  warning_capture_policy_and_helpers_unchanged:true,original_strict_empty_stderr_unchanged:true,
  native_executed:false,Torch_executed:false,CPython_executed:false,numeric_qualified:false
 };
 const ref=JSON.parse(parent[R+"source-contract.json"]),oldRef=JSON.parse(parent[R+"source-contract.json"]);
 for(const path of Object.keys(ref.complete_reference_files))ref.complete_reference_files[path]=U.identity(raw(path));
 ref.fixture=U.identity(raw(R+"fixtures.json"));
 Object.assign(ref.finite_population,{cases:48,actions:608,captures:334,native_host_only_boundaries:20});
 ref.absolute_value_extension={...abs,exact_same_fixture:ref.fixture,same_pinned_Torch_and_original_eleven_predicates:true};
 for(const k of ["complete_original_sources","pinned_Torch","reference_execution","public_fields","local_gradient_warning_observation","negation_extension"])
  need(same(ref[k],oldRef[k]),"complete original reference obligation "+k);
 need(same(ref.complete_reference_files[R+"warning_controls.py"],oldRef.complete_reference_files[R+"warning_controls.py"]),"whole warning controls unchanged");
 whole(R+"source-contract.json",json(ref),"five current reference pins and complete48 fixture, exact warning policy retained");
 const pkg=JSON.parse(parent[N+"package-contract.json"]),oldPkg=JSON.parse(parent[N+"package-contract.json"]);
 for(const rel of Object.keys(pkg.installed_package)){const path=N+"package/"+rel;if(path in files)pkg.installed_package[rel]=U.identity(files[path]);}
 pkg.planned_captures_per_image=334;pkg.planned_total_cases=48;pkg.planned_total_actions=608;
 pkg.application_gate_status="PENDING_ORIGINAL40_PLUS_ABS8_AND_BASELINE8_COMPLETE_CURRENT3908_GATE";
 pkg.absolute_value_extension=abs;
 need(same(pkg.negation_extension,oldPkg.negation_extension)&&pkg.installed_files===11,"whole historical package and installed population retained");
 whole(N+"package-contract.json",json(pkg),"current installed API/profile pins and explicit abs plan");
 const readme=[
 "# Native Tensor and first-order Autograd on main3908",
 "",
 "The explicit main3908 Tensor API includes tensor.neg(), -tensor, tensor.abs() and abs(tensor). The methods use the existing native F32 operators. Python manages the session, Tensor handles and public API; the original HIA service calculates forward values and gradients.",
 "",
 "With the qualified dtype package and this source package installed, an existing Runtime can be used as follows:",
 "",
 "    x = runtime.tensor([-2.0, 1.0], requires_grad=True)",
 "    magnitude = abs(x)",
 "    equivalent = x.abs()",
 "    loss = magnitude.sum()",
 "    loss.backward()",
 "    gradient = x.grad",
 "    x.grad = None",
 "    # gradient remains an independently owned Tensor until it is closed.",
 "    gradient.close()",
 "    loss.close()",
 "    equivalent.close()",
 "    magnitude.close()",
 "    x.close()",
 "",
 "The finite absolute-value domain is CPU F32, ranks zero through four, contiguous storage at offset zero and ordinary first-order gradients. The native unary request is public3/operation26. Its tracked graph record is kind54. All actual input, output and gradient bytes retain their binary32 zero signs. The source fixtures include both zero signs and positive, negative and zero upstream gradients; the new native and Torch outcomes are pending. Nonfinite values and higher-order derivatives are outside this added qualification scope.",
 "",
 "Every one of the 67 existing Tensor and Runtime methods remains byte-identical. Including NativeError.__init__, all 68 pre-existing class methods are retained, and the three abs methods bring the class-method total to 71. The additions reuse the original lock, live-handle and Owner checks, handle adoption, metadata and release paths. A metadata failure releases the newly adopted result and preserves the primary exception if cleanup also fails. Gradient caches, public91 publication, public92 clearing, the request journal and final Owner closure keep their original implementation.",
 "",
 "Absolute value does not widen matmul-operand or retain_grad-target admission. An already admitted tracked matmul result may feed abs, while its established retained-gradient behavior stays intact. The existing negation methods and their eight complete fixture objects are unchanged.",
 "",
 "The planned application gate retains the original 40 Autograd cases and appends eight abs cases to each independently built image: 48 cases, 608 actions and 334 captures per image, including the two original returned-lifetime observations. All eight ordinary Tensor baseline cases, six native refusals, existing process/resource limits and 18 earlier host boundaries remain. Two additional closed-Tensor abs calls must send no frame. New cases cover method/operator equivalence, explicit seeds, both zero signs, empty tensors, tracked and untracked ranks, branch accumulation, released intermediates, held gradients after clearing, multiplication and an already retained matmul result.",
 "",
 "The same complete fixture feeds the pinned Torch reference with all eleven provenance checks. Each explicit gradient action still performs exactly one real Tensor.grad read. The warning repair captures only the precisely specified UserWarning for the recorded non-leaf, requires-grad, unretained None-gradient state, checks every warning record and restores the filters. The policy, observer helpers and standalone warning controls are unchanged; unexpected warnings and nonempty process stderr remain failures.",
 "",
 "Runtime admission binds the original main3908 source, 64 units, both cold builds, all 132 paired products, original ELF and stack readers and 32,732 external call rows. No HIA, Owner, compiler, image or default-profile implementation changes here. The original 221 selected bodies and getw provider repair stay independently bound. The abs source extension binds 92 complete bodies across 21 modules and explicitly lists 203 unexpanded successors; it is a selected source proof, not a new full transitive proof.",
 "",
 "This delivery is SOURCE_ONLY. The complete source, native application and reference workflow must run and its complete evidence must be received before the added numerical scope can pass. Existing failures, canonical current800 behavior and global coverage counts remain unchanged.",
 ""
 ].join("\n");
 whole(N+"README.md",readme,"document complete48 abs API and unchanged warning/lifecycle obligations");
 const integration=[
 "# Absolute value on the existing main3908 Autograd package",
 "",
 "The complete historical package core, original 21 file histories and separate getw-provider repair remain explicit. The new abs layer is composed after the published Neg implementation and the precise local-gradient-warning repair. Every previous source beforeimage and edit is retained.",
 "",
 "abs-extension.json binds the full pre-abs API, profile and 40-case fixture, the exact new identities, all five API edits, the eight additional case names and the complete selected HIA sources. abs_source.py validates these against the actual current files and returns the verified full Neg beforeimages. neg_source.py then performs all existing Neg assertions on those exact beforeimages, and source_lineage.py executes the original 32-case/core checks. Both the positive getw control and the exact 325-call refusal use the same validated abs and Neg layers; the original eleven controls and the required 326-call predicate remain.",
 "",
 "The public methods send public3 operation26. The actual F32 forward dispatch reaches half_sign_previous_unary and opt_in_abs_f32, rejects unsupported geometry, clears the sign bit through the original word helper, preserves the original shape and records kind54 for tracked values. The backward dispatch reaches absbackward, which selects the original word contribution from the saved input and then the unchanged incoming_gadd accumulation and binding paths. The explicit zero-point fixtures preserve upstream zero signs without normalizing actual bytes. Complete selected body offsets, direct calls, ABI signatures and module identities are retained; unexpanded successor names are stated.",
 "",
 "The 40 existing cases and all eight baseline cases stay unchanged. Eight abs cases append 100 actions and 57 captures, yielding 48/608/334 per image. The native observer, exact request/response reader, real Torch reference and pure comparison consume the same full fixture. All original six native refusals, 18 host boundaries and resource gates remain, with two additional zero-frame closed-Tensor abs boundaries. Warning helpers and their complete controls are byte-identical to the warning repair parent; the full warning policy and strict empty-stderr requirement are retained.",
 "",
 "The new Runtime method uses the original lock and Owner checks. New-result metadata failure follows the existing cleanup conventions without replacing the primary error. The original 67 Tensor/Runtime methods plus NativeError.__init__ are unchanged; no higher-order differentiation, Python numeric fallback, expanded matmul provenance or expanded retain_grad target domain is introduced.",
 "",
 "The eleven installed files still include the same nine helpers. The same 132 cold products, 130 runtime build children and eight linker children remain distinct from application counts. The main workflow changes only its complete source pin dictionary. The standalone warning-control workflow also updates only its main3908 pin dictionary while retaining its complete main3777 variant, three steps, CPython commands, resource limits and upload behavior. Original native, dtype, reference, archive and failure steps remain.",
 "",
 "All new execution fields remain pending or false. A source derivation or an earlier image result does not qualify the new abs native or reference calls.",
 ""
 ].join("\n");
 whole(N+"INTEGRATION.md",integration,"document explicit abs-to-Neg-to-original beforeimage layering and pin-only workflows");
 const lineage=JSON.parse(parent[N+"source-derivations.json"]),oldLineage=JSON.parse(parent[N+"source-derivations.json"]);
 const keys=Object.keys(lineage.current3908_integration.complete_file_rebindings);need(keys.length===21,"exact historical21 population");let changed=0;
 for(const historic of keys){
  const row=lineage.current3908_integration.complete_file_rebindings[historic],path=row.path;
  if(path in files&&files[path]!==row.complete_current){
   need(row.complete_current===parent[path]&&same(row.current_identity,U.identity(parent[path])),"exact warning parent current body "+historic);
   const d=ledger[path];need(d&&same(d.parent_identity,row.current_identity)&&same(d.current_identity,U.identity(files[path])),"exact current body ledger "+path);
   row.complete_edits.push(...d.complete_edits);row.complete_current=files[path];row.current_identity=U.identity(files[path]);changed++;
  }
 }
 need(lineage.complete_parent_source_derivations===oldLineage.complete_parent_source_derivations,"entire original parent lineage unchanged");
 need(same(keys,Object.keys(lineage.current3908_integration.complete_file_rebindings)),"historical21 names unchanged");
 lineage.negation_extension.previous_source_checker=oldLineage.negation_extension.source_checker;
 lineage.negation_extension.source_checker=U.identity(raw(T+"neg_source.py"));
 lineage.negation_extension.abs_beforeimage_adapter=true;
 lineage.absolute_value_extension={...abs,exact_warning_parent_lineage:U.identity(parent[N+"source-derivations.json"]),explicit_verified_beforeimages:true,changed_current_history_rows:changed,
  complete_original_gradient_warning_policy_preserved:true,unchanged_warning_control_file:U.identity(parent[R+"warning_controls.py"])};
 need(same(lineage.local_gradient_warning_observation,oldLineage.local_gradient_warning_observation),"complete warning historical lineage preserved");
 whole(N+"source-derivations.json",json(lineage),"append exact abs stage to all affected current histories while preserving original21 and warning repair");
 const contract=JSON.parse(parent[N+"contract.json"]),oldContract=JSON.parse(parent[N+"contract.json"]);
 for(const path of Object.keys(contract.production_files))if(path in files)contract.production_files[path]=U.identity(files[path]);
 contract.production_files[N+"abs-extension.json"]=U.identity(raw(N+"abs-extension.json"));
 contract.production_files[T+"abs_source.py"]=U.identity(raw(T+"abs_source.py"));
 for(const rel of Object.keys(contract.installed_package)){const path=N+"package/"+rel;if(path in files)contract.installed_package[rel]=U.identity(files[path]);}
 contract.autograd_fixture=ref.fixture;contract.reference_contract=U.identity(raw(R+"source-contract.json"));contract.source_derivations=U.identity(raw(N+"source-derivations.json"));
 Object.assign(contract.planned_finite_application,{autograd_cases_per_side:48,fixture_actions_per_side:608,public_captures_per_side:334,host_only_rejections_per_side:20,appended_cases_per_side:32,
  source_scope:"CPU F32 rank0..4 creation/add/sum/mul/relu/neg/abs, abs contiguous zero-offset; source-owned tracked public32 matmul; unchanged public57/91/92/93 and canonical publication"});
 Object.assign(contract.planned_reference,{complete_cases:48,complete_actions:608,complete_captures:334,reference_contract:contract.reference_contract});
 contract.canonical_publication_scope.created_node_operations=spec.autograd_contract.created_node_operations;
 contract.negation_extension.previous_source_checker=oldContract.negation_extension.source_checker;
 contract.negation_extension.source_checker=U.identity(raw(T+"neg_source.py"));
 contract.negation_extension.abs_beforeimage_adapter=true;
 contract.local_gradient_warning_observation.reference_contract=contract.reference_contract;
 contract.absolute_value_extension={...abs,exact_warning_parent_reference_contract:U.identity(parent[R+"source-contract.json"]),exact_current_reference_fixture:ref.fixture};
 for(const k of ["source","native","Owner","unchanged_native_limits","unchanged_public_frame_limits","planned_original_baseline","planned_original_builds","planned_complete_execution","complete_original_dtype_files","dependency_checkouts"])
  need(same(contract[k],oldContract[k]),"entire original obligation "+k);
 need(same(contract.local_gradient_warning_observation.policy,oldContract.local_gradient_warning_observation.policy),"exact original warning policy");
 need(same(contract.local_gradient_warning_observation.source_controls,oldContract.local_gradient_warning_observation.source_controls),"exact warning control bytes");
 whole(N+"contract.json",json(contract),"complete current abs pins and finite48 obligations with original numeric/resource/warning gates");
 const wm=[...parent[W].matchAll(/^(\s*)pins = (\{.*\})$/gm)].filter(m=>N+"contract.json" in JSON.parse(m[2]));
 need(wm.length===1,"one main workflow complete pin dictionary");
 const m=wm[0],oldPins=JSON.parse(m[2]),nextPins={...oldPins};
 for(const [path,pin]of Object.entries(contract.production_files))if(path in oldPins||path===N+"abs-extension.json"||path===T+"abs_source.py")nextPins[path]=pin;
 for(const path of Object.keys(oldPins))if(path in files&&path!==W&&path!==S)nextPins[path]=U.identity(files[path]);
 need(N+"contract.json" in oldPins,"whole main contract bound");nextPins[N+"contract.json"]=U.identity(raw(N+"contract.json"));
 replace(W,m[0],m[1]+"pins = "+JSON.stringify(nextPins),"same complete main workflow and only updated abs source dictionary");
 const sm=[...parent[S].matchAll(/^(\s*)variants = (\{.*\})$/gm)];need(sm.length===1,"one warning workflow variants dictionary");
 const q=sm[0],oldVariants=JSON.parse(q[2]),variants=JSON.parse(q[2]);
 need(Object.keys(variants).length===2&&variants.main3777&&variants.main3908,"same two warning source variants");
 for(const path of Object.keys(variants.main3908.pins)){
  const full=path.startsWith(R)?path:R+path;
  variants.main3908.pins[path]=U.identity(raw(full));
 }
 need(same(variants.main3777,oldVariants.main3777),"complete main3777 warning variant unchanged");
 replace(S,q[0],q[1]+"variants = "+JSON.stringify(variants),"only current3908 warning source pins, complete old variant and all commands unchanged");
 need(files[W].replace(m[1]+"pins = "+JSON.stringify(nextPins),m[0])===parent[W],"whole main workflow inverse including every step");
 need(files[S].replace(q[1]+"variants = "+JSON.stringify(variants),q[0])===parent[S],"whole warning workflow inverse including every step");
 const newOnly=Object.keys(files).filter(p=>!(p in parent));
 need(same(newOnly,[N+"abs-extension.json",T+"abs_source.py"]),"exact two new production files");
 need(raw(R+"warning_controls.py")===parent[R+"warning_controls.py"],"complete warning controls not modified");
 return {
  schema:"heptatorch.public.abs-complete-integration-source.v1",status:"PASS_COMPLETE_ABS_INTEGRATION_SOURCE_DERIVATION_ONLY",
  files,complete_file_derivations:ledger,
  complete_production_roster:Object.entries(files).map(([path,value])=>({path,...U.identity(value)})),
  exact_new_paths:newOnly,unchanged21_history_names:keys,changed_history_rows:changed,
  planned_population:{cases_per_side:48,actions_per_side:608,captures_per_side:334,baseline_cases_per_side:8,original_native_refusals_per_side:6,host_rejections_per_side:20,
   original40_cases_preserved:true,additional_abs_cases:8,additional_abs_actions:100,additional_abs_captures:57,explicit_grad_actions_per_side:113},
  warning_policy_functions_and_controls_changed:false,main_workflow_pin_count_before:Object.keys(oldPins).length,main_workflow_pin_count_after:Object.keys(nextPins).length,
  warning_workflow_main3777_changed:false,workflow_bodies_changed:false,
  native_executed:false,Torch_executed:false,CPython_executed:false,workflow_dispatched:false,refs_written:false
 };
}