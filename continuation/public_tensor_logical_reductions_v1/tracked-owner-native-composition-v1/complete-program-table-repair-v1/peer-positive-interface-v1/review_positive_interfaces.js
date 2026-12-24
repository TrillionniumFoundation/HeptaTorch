async function reviewSixRolePositiveInterfaces(H,IO,inputPin){
 const checks=[],files=[],F={};function check(x,label){if(!x)throw Error("six-role positive peer: "+label);checks.push({label,status:"PASS"});}
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}function encode(v){return JSON.stringify(v,null,2)+"\n";}
 async function read(role,pin){const raw=await IO.read(pin),actual=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])check(actual[k]===pin[k],"whole "+role+" "+k);files.push({role,pin,actual});F[role]=raw;return raw;}
 function defs(raw){const a=raw.split("\n"),o={};for(let i=0;i<a.length;i++){const m=a[i].match(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/);if(!m)continue;let j=i+1;while(j<a.length&&(!a[j].trim()||/^\s/.test(a[j])))j++;o[m[1]]=a.slice(i,j).join("\n")+"\n";}return o;}
 function literal(role,name){const m=F[role].match(new RegExp("^"+name+" = json.loads\\(r'''(.*)'''\\)$","m"));check(!!m,"whole literal "+role+" "+name);return JSON.parse(m[1]);}
 const I=JSON.parse(await read("input",inputPin));for(const [role,pin]of Object.entries(I.files))await read(role,pin);
 const C=JSON.parse(F.source_input),oldC=JSON.parse(F.old_source_input),S=JSON.parse(F.canonical_fixture),component=JSON.parse(F.component),common=JSON.parse(F.common_fixture),W=JSON.parse(F.wrapper_input),old55=JSON.parse(F.original55_input),index=JSON.parse(F.route_index),oldExecution=JSON.parse(F.old_execution);
 const V=defs(F.verifier),V0=defs(F.old_verifier),source=defs(F.source),activation=defs(F.activation),driver=defs(F.driver),gate=defs(F.source_gate),gate0=defs(F.old_source_gate),binding=defs(F.binding);
 check(same(Object.keys(V),Object.keys(V0))&&Object.keys(V).length===10,"all ten strict original verifier definitions");
 for(const name of Object.keys(V))check(V[name]===V0[name],"entire strict original verifier function "+name);
 const fixed=literal("verifier","NATIVE_FIXED"),oldFixed=literal("old_verifier","NATIVE_FIXED"),roles=["prepare","build","gate","archive","original_archive_helper","original_archive_parent"];
 check(same(Object.keys(fixed.programs),roles)&&same(fixed.programs,common.programs),"actual fixed complete common six-role table");
 check(same(S.native_build_programs,fixed.programs)&&same(component.native_build_programs,fixed.programs),"all three complete repeated six-role tables agree");
 check(same(S.common_build_fixture,I.files.common_fixture)&&same(fixed.fixture,I.files.common_fixture)&&same(component.common_fixture,I.files.common_fixture),"all repaired predicates consume same complete original common fixture");
 for(const role of ["prepare","build","gate"])check(same(oldFixed.programs[role],fixed.programs[role]),"shared original role unchanged "+role);
 for(const t of ['I["native_build_programs"]==NATIVE_FIXED["programs"]','current_build["programs"]==NATIVE_FIXED["programs"]','component["native_build_programs"]==NATIVE_FIXED["programs"]'])check(V.verify.includes(t),"whole original strict equality retained "+t);
 check(same(C.canonical_fixture,I.files.canonical_fixture)&&same(S.programs.package_verifier,I.files.verifier)&&same(S.runtime_loading_component,I.files.component),"real finite caller binds repaired fixture verifier component");
 const call=[source.run.indexOf('S = decode(read(I["canonical_fixture"]))'),source.run.indexOf('verifier = source_module(read(S["programs"]["package_verifier"])'),source.run.indexOf('verifier.verify(S, read)'),source.run.indexOf('activation.current_composition(S, I["canonical_fixture"], binding)')];
 check(call.every((p,i)=>p>=0&&(i===0||p>call[i-1])),"actual positive SOURCE verifies repaired fixture before entire composition");
 check(V.verify.includes("return proof,original_loading_base,runtime_raw")&&source.run.includes("relation, original_runtime, current_runtime = verifier.verify(S, read)"),"actual three-value verifier return and consumer agree");
 check(source.run.includes('original_runtime == read(S["runtime_base"])')&&source.run.includes('current_runtime == read(S["programs"]["runtime_candidate"])'),"actual returned runtime bytes both fully checked");
 check(activation.current_composition===I.expected_composition_function,"entire current composition calculator unchanged");
 const expected={schema:"heptatorch.public-logical.complete-finite-composition.v1",status:"ADMITTED_SOURCE_AND_BUILD_ONLY_PENDING_THIS_FINITE_SUITE",profile:S.profile_contract.runtime_profile,admission_schema:S.profile_contract.admission_schema,source_report_schema:"heptatorch.public-logical.canonical-admission-source.v1",source_report_status:"PASS_ACTUAL_COMPLETE_LOGICAL_CANONICAL_SOURCE_ONLY",canonical_fixture:I.files.canonical_fixture,runtime:S.programs.runtime_candidate,initializer:S.programs.initializer,functional:S.programs.logical_reductions,component:S.runtime_loading_component,common_build_fixture:S.common_build_fixture,owner_source:S.owner_source,owner_component:S.owner_component,complete_core_unit_inputs:S.complete_core_unit_inputs,logical_frontend_component:S.logical_frontend_component,floating_owner_ancestor:S.floating_owner_ancestor,tracked_metadata_source:S.tracked_metadata_source,tracked_refusal_whole_call_scope:S.whole_public_refusal_owner_scope,source_control_contract:S.source_control_contract,staging_contract:{original_roles:26,additional_roles:4,logical_module_filename:"logical_reductions.py"},numerical_qualification_transferred:false};
 check(same(expected,C.expected_current_composition),"independently reconstructed entire current expected composition");
 check(source.run.includes('binding.ADMITTED_COMPOSITION is None')&&source.run.includes('driver.ADMITTED_COMPOSITION is driver.SOURCE is driver.CURRENT_CONTEXT is'),"real SOURCE caller retains default unadmitted globals");
 check(!same(oldExecution.composition,expected)&&!same(oldExecution.canonical_fixture,I.files.canonical_fixture),"old native declaration cannot transfer new composition");
 check(S.admitted_composition===null&&S.native_execution_enabled===false&&C.admitted_composition===null&&C.current_native_context_executed===false,"canonical and finite inputs remain SOURCE-only");
 const profile=JSON.parse(F.source_profile);check(profile.native_constructor_enabled===false&&profile.native_admission===null&&profile.scope.no_native_admitted_composition_created===true,"runtime profile grants no native admission");
 check(same(C.files.slice(0,999),oldC.files)&&C.files.length===1025&&C.complete_file_count===1025&&C.files.filter(p=>p.path.endsWith(".py")).length===371&&C.complete_python_count===371,"original999 prefix and new1025/371 metadata");
 check(C.files.reduce((n,p)=>n+p.bytes,0)===C.full_file_bytes&&C.full_file_bytes===138620737,"new complete descriptor byte census");
 check(C.control_count===91&&same(C.control_names,oldC.control_names)&&C.control_names.length===91&&same(C.programs.source_controls,I.files.source),"all91 names and actual source body unchanged");
 const keys=Object.keys(C.numeric_fixtures);check(keys.length===8&&same(keys,Object.keys(index.routes))&&same(keys,Object.keys(C.plans)),"eight actual ordered family route keys");
 const joins=["candidate","component","runtime_loading_component","common_build_fixture","source_construction","union_source_inputs","complete_core_unit_inputs","owner_source","owner_component","profile_contract","public_contract","values_source","public_binding","native_observer","original_journal","fixed_reference","private_boundary","original_roles","logical_frontend_component","tracked_metadata_source"],programs=["runtime_candidate","qualifier","package_verifier","initializer","stage_package","bind_public_package","logical_reductions"],familyResults=[];

 for(const key of keys){
  const pin=I.files["numeric:"+key],N=JSON.parse(F["numeric:"+key]),route=JSON.parse(F["route:"+key]),nr=F["numeric:"+key];
  check(same(pin,C.numeric_fixtures[key])&&same(pin,index.current_numeric_fixtures[key])&&same(route.after,pin),"full caller and route after pin "+key);
  check(same(route.before,old55.numeric_fixtures[key])&&same(I.files["route:"+key],index.routes[key]),"actual SOURCE route receives original55 before and new after "+key);
  check(same(N.composition,expected)&&same(N.public_source_fixture,I.files.canonical_fixture),"whole new composition and canonical pin "+key);
  for(const f of joins)check(same(N[f],S[f]),"actual consumer canonical field "+key+" "+f);
  for(const f of programs)check(same(N.programs[f],S.programs[f]),"actual consumer program "+key+" "+f);
  check(same(N.native_build_programs,fixed.programs),"whole six-role native table "+key);
  for(const role of roles)check(same(N.programs[role],fixed.programs[role]),"complete common role "+key+" "+role);
  check(N.files.length===988&&N.complete_file_count===988&&N.complete_python_count===369&&same(N.plan,C.plans[key])&&N.child_timeout_seconds===600&&N.native_children===2&&N.reference_children===1,"current fixture census and original finite bounds "+key);
  check(encode(N)===nr,"actual current fixture JSON serialization "+key);
  const before=JSON.parse(nr);before.files=before.files.slice(0,route.retained_original_files);
  for(const ch of [...route.changes].reverse()){check(Object.hasOwn(before,ch.field)===ch.after_present&&(!ch.after_present||same(before[ch.field],ch.after)),"complete numeric inverse field "+key+" "+ch.field);if(ch.before_present)before[ch.field]=ch.before;else delete before[ch.field];}
  check(Object.keys(before).length===route.before_key_order.length&&route.before_key_order.every(k=>Object.hasOwn(before,k)),"closed complete original key set "+key);
  const beforeRaw=encode(Object.fromEntries(route.before_key_order.map(k=>[k,before[k]]))),beforeIdentity=H.identity(beforeRaw);
  for(const f of ["blob_sha","bytes","sha256"])check(beforeIdentity[f]===route.before[f],"whole original inverse identity "+key+" "+f);
  const forward=JSON.parse(beforeRaw);for(const ch of route.changes){check(Object.hasOwn(forward,ch.field)===ch.before_present&&(!ch.before_present||same(forward[ch.field],ch.before)),"complete numeric forward field "+key+" "+ch.field);if(ch.after_present)forward[ch.field]=ch.after;else delete forward[ch.field];}
  check(same(forward.files,JSON.parse(beforeRaw).files),"complete original input order before append "+key);forward.files.push(...route.appended_files);
  check(Object.keys(forward).length===route.after_key_order.length&&route.after_key_order.every(k=>Object.hasOwn(forward,k)),"closed complete final key set "+key);
  check(encode(Object.fromEntries(route.after_key_order.map(k=>[k,forward[k]])))===nr,"whole actual numeric forward bytes "+key);
  check(route.retained_original_files===692&&route.appended_files.length===296&&same(N.files.slice(692),route.appended_files),"original692 plus new296 exact order "+key);
  familyResults.push({key,fixture:pin,route:I.files["route:"+key],original_fixture:route.before,complete_original_inverse_identity:beforeIdentity,original_before_body_derived_from_full_route_not_remote_reread:true,complete_original_inverse_and_current_forward_verified:true,whole_composition_equal:true,actual20_canonical_joins_and7_program_joins:true,all6_common_roles_equal:true,actual_native_executed:false});
 }
 const gf=literal("source_gate","FIXED");
 check(same(gf.finite_input,I.files.source_input)&&same(gf.finite_source,I.files.source)&&same(gf.original_return_boundary,I.files.return_helper),"actual stopped gate binds final source input source body and original return helper");
 check(same(W.finite_source_input,I.files.source_input)&&same(W.programs.source_controls,I.files.source)&&same(W.programs.source_gate,I.files.source_gate)&&same(W.programs.post_stop_emitter,I.files.emitter),"actual workflow manifest fixed primary interface pins");
 check(W.files.length===1028&&W.complete_file_count===1028&&W.files.filter(p=>p.path.endsWith(".py")).length===373&&W.complete_Python_file_count===373,"complete current wrapper1028/373 metadata");
 check(W.expected_source_inputs===1025&&W.expected_source_Python===371&&W.expected_controls===91&&W.expected_stopped_rejection_controls===8,"wrapper exactly matches actual SOURCE and original8 stopped refusals");
 const wm=new Map(W.files.map(p=>[p.path,p]));check([...C.files,I.files.source_input,I.files.source_gate,I.files.emitter].every(p=>same(wm.get(p.path),p)),"all actual SOURCE dependencies have exact same pins in stopped-reader wrapper registry");
 check(W.source_only===true&&W.native_execution_enabled===false&&W.source_timeout_seconds===600&&W.gate_timeout_seconds===120&&W.kill_after_seconds===30&&W.console_budget_bytes===2097152,"original SOURCE-only deadlines and single total console budget");
 for(const fn of ["need","identity","wanted","decode","whole","original_fact","validate_exit","write_complete","main"])check(gate[fn]===gate0[fn],"complete original stopped gate function unchanged "+fn);
 const countEdits=[["999","1025"],["366","371"],["1000","1026"]];
 let oldValidate=gate0.validate_reports,oldRejections=gate0.rejection_controls;
 for(const [a,b]of countEdits){oldValidate=oldValidate.split(a).join(b);oldRejections=oldRejections.split(a).join(b);}
 check(oldValidate===gate.validate_reports,"entire original report validator changes only exact current census literals");
 check(oldRejections===gate.rejection_controls,"all eight original rejection programs unchanged except exact census refusal text");
 for(const t of ['original_numeric_driver_unchanged=True','original_f58_fixture_bytes_retained=True','current_eight_fixtures_complete_derived=True'])check(gate.run.includes(t),"accurate final ancestry/current output statement "+t);
 check(!gate.run.includes("original_numeric_driver_and_eight_fixtures_unchanged"),"ambiguous original-current fixture statement removed");
 const wf=F.workflow;
 check(wf.split("\n").filter(l=>/^      - name:/.test(l)).length===5,"all original five workflow steps");
 check(!/^    env:/m.test(wf),"no job-level runner-context environment declaration");
 check(wf.includes("permissions:\n  contents: read")&&wf.includes("cancel-in-progress: false"),"read-only noncancelling original workflow permission");
 for(const p of [I.files.source,I.files.source_input,I.files.return_helper,I.files.source_gate,I.files.wrapper_input,I.files.emitter])check(wf.includes(p.sha256+"  "+p.path),"actual workflow checksum pins "+p.path);
 check(wf.includes('--input-sha256 "'+I.files.source_input.sha256+'"')&&wf.includes('--input-sha256 "'+I.files.wrapper_input.sha256+'"'),"all actual CLI digest bindings current");
 check(wf.includes('task_root="$GITHUB_WORKSPACE/.canonical-source"')&&wf.includes('task_scope="$RUNNER_TEMP/heptatorch-logical-finite-return-source-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"')&&gate.run.includes('root == Path(os.environ["GITHUB_WORKSPACE"])/".canonical-source"'),"real child and stopped reader share exact canonical root and scope");
 check(wf.includes('600s /usr/bin/python3.12 -I -S -B')&&wf.includes('120s /usr/bin/python3.12 -I -S -B')&&wf.includes("--kill-after=30s"),"actual original full-source and gate flags and deadlines");
 check(wf.includes('--output "$task_scope/controls"')&&gate.run.includes('whole(scope/"controls/source-report.json",REPORT_LIMIT)')&&gate.run.includes('whole(scope/"controls/original-f58/source-report.json",REPORT_LIMIT)'),"actual full current and original report paths match");
 check(wf.split("if: always()").length-1===3&&wf.includes("include-hidden-files: true")&&wf.includes("compression-level: 6")&&wf.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"),"gate emitter and full archive all retain original always paths");
 check(F.emitter.includes("emit_complete_or_index")&&W.complete_stopped_console_roles.length===13,"unchanged original single-budget framing and13 roles");
 return {schema:"heptatorch.complete-six-program-table.positive-interface-peer.v1",status:"PASS_REPAIRED_STATIC_POSITIVE_INTERFACE_CHAIN_ACTUAL_CPYTHON_PENDING",passed_predicates:checks.length,complete_inputs:files,whole_input_count:files.length,whole_input_bytes:files.reduce((n,r)=>n+r.actual.bytes,0),complete_checks:checks,
 prior_causal_peer:I.causal_peer,original_three_vs_six_dictionary_contradiction_corrected:true,all_ten_original_verifier_definitions_byteequal:true,all_original_strict_table_predicates_preserved:true,
 exact_six_role_program_table:fixed.programs,expected_composition_identity:H.identity(encode(expected)),complete_eight_family_joins:familyResults,
 complete_current_composition_function:{identity:H.identity(activation.current_composition),source:activation.current_composition},
 complete_real_finite_positive_caller:{identity:H.identity(source.run),source:source.run},
 complete_original_strict_verifier:{identity:H.identity(V.verify),source:V.verify},
 exact_SOURCE_boundary:{original55:55,unchanged_current26:26,return_boundary10:10,total91:91,original_stopped_refusals:8,source_inputs:1025,source_python:371,source_declared_bytes:138620737,wrapper_inputs:1028,wrapper_python:373,source_seconds:600,gate_seconds:120,kill_after_seconds:30,console_limit_bytes:2097152,roles:13},
 old_native_execution_contract_transferred:false,new_native_constructor_admitted:false,current322_methods_reexecuted_by_this_reviewer:false,complete_1025_payloads_reread:false,
 conclusion:"The unchanged real finite SOURCE caller now receives a consistent six-role table and entire expected composition through all eight complete derived fixtures; final stopped gate and workflow bindings agree. Full actual CPython execution and any native continuation remain separate requirements.",
 actual_CPython:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false,SOURCE_qualification:false,native_qualification:false,numerical_qualification:false,full_PyTorch_qualification:false};
}

