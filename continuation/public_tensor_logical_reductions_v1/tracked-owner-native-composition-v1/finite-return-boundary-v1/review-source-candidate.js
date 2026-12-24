async function runFiniteReturnSourceReview(H,IO,G,I) {
  const checks=[], bodies=new Map();
  function need(ok,name) {if(!ok) throw Error("finite-return hosted review: "+name); checks.push({name,pass:true});}
  function same(a,b) {if(typeof a!==typeof b) return false;if(a===null||b===null||typeof a!=="object")return Object.is(a,b);if(Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a),y=Object.keys(b);return x.length===y.length&&x.every((k,i)=>k===y[i]&&same(a[k],b[k]));}
  function clone(x){return JSON.parse(JSON.stringify(x));}
  async function read(p){const raw=await IO.read(p);const id=H.identity(raw);need(id.blob_sha===p.blob_sha&&id.bytes===p.bytes&&id.sha256===p.sha256,"whole3:"+p.path);bodies.set(p.blob_sha,{path:p.path,...id});return raw;}
  const D=JSON.parse(await read(I.derivations)),C=JSON.parse(await read(I.closure));
  const text={};
  for(const [name,p] of Object.entries(I.payloads))text[name]=await read(p);
  for(const name of ["source_program","stopped_reader","emitter","workflow"]){
    const d=D[name],before=await read(d.before),after=await read(d.after);
    let value=before;
    for(let n=0;n<d.edits.length;n++){const e=d.edits[n];need(typeof e.old==="string"&&e.old.length>0&&typeof e.new==="string"&&e.new.length>0&&value.split(e.old).length-1===e.count,"forward-count:"+name+":"+n);value=value.split(e.old).join(e.new);}
    need(value===after,"full-forward:"+name);
    for(let n=d.edits.length-1;n>=0;n--){const e=d.edits[n];need(value.split(e.new).length-1===e.count,"inverse-count:"+name+":"+n);value=value.split(e.new).join(e.old);}
    need(value===before,"full-inverse:"+name);
  }
  need(D.source_program.edits.length===3&&D.stopped_reader.edits.length===7&&D.emitter.edits.length===3&&D.workflow.edits.length===1,"four-routes-exact-edit-counts");
  const oldRaw=await read(D.input.before),old=JSON.parse(oldRaw),current=JSON.parse(text.input);
  function apply(value,op,inverse=false){let q=value;for(const k of op.path.slice(0,-1))q=q[k];const key=op.path.at(-1);
    if(op.operation==="replace"){need(same(q[key],inverse?op.after:op.before),"JSON-replace:"+op.path.join("/")+":"+inverse);q[key]=clone(inverse?op.before:op.after);}
    else if(op.operation==="add"){if(inverse){need(same(q[key],op.after),"JSON-delete:"+key);delete q[key];}else{need(!(key in q),"JSON-add:"+key);q[key]=clone(op.after);}}
    else if(op.operation==="append"){if(inverse){need(q[key].length===op.before_length+op.values.length&&same(q[key].slice(op.before_length),op.values),"JSON-unappend:"+key);q[key]=q[key].slice(0,op.before_length);}else{need(q[key].length===op.before_length,"JSON-append:"+key);q[key].push(...clone(op.values));}}
    else throw Error("unknown JSON operation");
  }
  let value=clone(old);for(const op of D.input.operations)apply(value,op);
  need(JSON.stringify(value,null,2)+"\n"===text.input,"complete-input-forward-bytes");
  for(const op of [...D.input.operations].reverse())apply(value,op,true);
  need(JSON.stringify(value,null,2)+"\n"===oldRaw,"complete-input-inverse-bytes");
  need(D.input.operations.length===15,"fifteen-complete-input-operations");
  need(current.files.length===1025&&current.complete_file_count===1025&&current.complete_python_count===371,"current999-and366");
  need(current.files.filter(p=>p.path.endsWith(".py")).length===371,"exact-complete-Python-census");
  need(same(current.files.slice(0,996),old.files),"all996-original-inputs-ordered-byte-identities");
  need(current.full_file_bytes===138620737&&current.full_file_bytes===current.files.reduce((n,p)=>n+p.bytes,0),"all1025-full-file-bytes-current-not-ancestor");
  need(current.control_count===91&&current.control_names.length===91&&same(current.control_names.slice(0,81),old.control_names)&&same(current.control_names.slice(81),I.boundary_controls),"all81-ordered-plus10-actual-return-controls");
  for(const key of ["activation_guard","original_source_program","original_source_input","original_seven_helpers","driver_derivation","plans","original_case_sources"])need(same(current[key],old[key]),"unchanged-original-interface:"+key);
  need(same(current.programs.driver,old.programs.driver)&&current.original_seven_helpers.length===7&&Object.keys(current.plans).length===8&&Object.keys(current.numeric_fixtures).length===8,"original-driver-seven-helpers-eight-families");
  const helperBefore=await read(D.helper.before);need(helperBefore===text.helper&&D.helper.whole_byte_identity_unchanged===true,"complete-actual-return-helper-unchanged");
  const parser=JSON.parse(await read(I.parser));
  need(parser.rows.length===18&&same(parser.rows.map((r,n)=>r.kind==="tuple"?n:null).filter(n=>n!==null),[1,11,13,15,16]),"eighteen-recipes-five-tuple-ordinals");
  need(same(parser.rows.filter(r=>r.kind==="tuple").map(r=>r.value),[[],[true,0],[0,true],[1,true],[0,false]]),"tuple-recipes-preserve-bool-versus-int");
  for(const mark of ['TUPLE_ORDINALS = (1, 11, 13, 15, 16)','base.encode(returned) == saved_raw','base.encode(normalized) == saved_raw','same_value(stored, normalized)','same_value(returned, before)','kind in (dict, list, tuple)','id(value) not in active','type(key) is str','math.isfinite(value)','path in expected and same_value(value, expected[path])','tuple_field_count=20'])need(text.helper.includes(mark),"actual-helper:"+mark);
  for(const name of I.boundary_controls)need(text.helper.includes(name),"real-helper-control:"+name);
  need(text.source.includes('old_report = original.run(root, old_input, ORIGINAL_INPUT, output/"original-f58")')&&text.source.includes("original_return = old_report")&&text.source.includes("base, old_input, original_return, old_raw, parser_value)"),"actual-old-run-return-and-complete-saved-bytes-consumed");
  need(text.source.indexOf("original_return = old_report")<text.source.indexOf("boundary.source_boundary_controls(")&&text.source.indexOf('report["controls"].extend(copy.deepcopy(boundary_controls))')>text.source.indexOf('"current-finite-actual-child-argv-contract"'),"new10-after-original81");
  need(text.source.includes('output/"source-primary.json"')&&text.source.includes('complete_original55_return_json_boundary'),"full-primary-plus-boundary-proof-retained");
  for(const row of I.protected_source_regions){need(same(H.identity(row.body),row.identity),"source-region-identity:"+row.name);need(text.source.split(row.body).length-1===1,"source-region-full-unchanged:"+row.name);}
  for(const row of I.protected_gate_regions){need(same(H.identity(row.body),row.identity),"reader-region-identity:"+row.name);need(text.gate.split(row.body).length-1===1,"reader-region-full-unchanged:"+row.name);}
  need(I.protected_source_regions.length===14&&I.protected_gate_regions.length===9,"fourteen-source-nine-reader-full-regions");
  need(text.gate.includes('type(proof["tuple_field_count"]) is int')&&text.gate.includes('json.dumps(proof["tuple_fields"],sort_keys=True,allow_nan=False)')&&text.gate.includes("validate_reports(report,old,I,old_input,facts,old_fact)")&&text.gate.includes("rejection_controls(report,old,I,old_input,facts,old_fact,exit_value)"),"independent-complete-report-typed-boundary-and-original-refusals");
  need(!text.gate.includes('canonical_gate')&&text.gate.includes("PASS_ACTUAL_FINITE_RETURN_BOUNDARY_SOURCE_ONLY"),"independent-SOURCE-reader-no-old-canonical-success-transfer");
  const W=JSON.parse(text.wrapper);
  need(W.source_only===true&&W.native_execution_enabled===false&&W.actual_CPython===false&&W.actual_native===false&&W.actual_Torch===false&&W.old_Z_failure_reclassified===false&&W.canonical_native_environment_repair_claimed===false&&W.full_PyTorch_qualification===false,"standalone-SOURCE-only-no-unexecuted-qualification");
  need(W.files.length===W.complete_file_count&&W.files.length===1028&&W.files.filter(p=>p.path.endsWith(".py")).length===W.complete_Python_file_count&&W.complete_Python_file_count===373,"wrapper1028-and368");
  need(same(W.files.slice(0,1025),current.files)&&same(W.finite_source_input,I.payloads.input),"wrapper-complete-source-prefix-and-current-input");
  need(W.expected_controls===91&&W.expected_stopped_rejection_controls===8&&W.original_tuple_paths===20&&W.expected_source_inputs===1025&&W.expected_source_Python===371,"runtime91-8-20-1025-371-contract");
  need(W.source_timeout_seconds===600&&W.gate_timeout_seconds===120&&W.kill_after_seconds===30&&W.console_budget_bytes===2097152,"600-120-30-and-single2MiB-bounds");
  need(same(W.complete_stopped_console_roles,I.console_roles)&&I.console_roles.length===13,"all13-complete-console-roles-ordered");
  for(const r of I.console_roles)need(text.emitter.includes(JSON.stringify(r.role)+", "+JSON.stringify(r.path)),"emitter-role:"+r.role);
  need(text.emitter.includes("module.LIMIT == 2 * 1024 * 1024")&&text.emitter.split("module.emit_complete_or_index(scope, roles, sys.stdout.buffer)").length-1===1&&text.emitter.includes('index["partial_JSON_payload_emitted"] is False'),"original-single-budget-complete-or-index-framing");
  await read(W.programs.original_emitter);await read(current.original_source_program);await read(current.original_source_input);await read(current.programs.driver);await read(current.driver_derivation);await read(current.fixture_derivations);
  for(const row of current.original_seven_helpers)await read(row.pin);
  for(const [key,p] of Object.entries(current.plans)){await read(p);await read(current.numeric_fixtures[key]);}
  const CD=JSON.parse(await read(D.complete_program_table_repair));
  for(const route of CD.code_routes){let v=await read(route.before);const original=v;for(const e of route.edits){need(v.split(e.old).length-1===e.count,"core-code-forward-count:"+route.role);v=v.split(e.old).join(e.new);}need(v===await read(route.after),"core-code-forward:"+route.role);for(const e of [...route.edits].reverse()){need(v.split(e.new).length-1===e.count,"core-code-inverse-count:"+route.role);v=v.split(e.new).join(e.old);}need(v===original,"core-code-inverse:"+route.role);}
  for(const route of CD.JSON_routes){const a=await read(route.before),b=await read(route.after);let v=JSON.parse(a);for(const op of route.operations)apply(v,op);need(JSON.stringify(v,null,2)+"\n"===b,"core-JSON-forward:"+route.role);for(const op of [...route.operations].reverse())apply(v,op,true);need(JSON.stringify(v,null,2)+"\n"===a,"core-JSON-inverse:"+route.role);}
  function constant(raw,name){const m=new RegExp("^"+name+" = json.loads\\(r'''([\\s\\S]*?)'''\\)","m").exec(raw);need(m!==null,"complete-Python-JSON-constant:"+name);return JSON.parse(m[1]);}
  const S=JSON.parse(await read(current.canonical_fixture)),vraw=await read(S.programs.package_verifier),N=constant(vraw,"NATIVE_FIXED");
  const common=JSON.parse(await read(N.fixture)),component=JSON.parse(await read(S.runtime_loading_component));
  let ancestorGroups=0;
  for(const r of component.complete_code_routes){const a=await read(r.before),b=await read(r.after);let v=a;
    for(const e of r.edits){need(v.split(e.old).length-1===e.count,"complete-ancestor-forward-count:"+r.after.path+":"+ancestorGroups);v=v.split(e.old).join(e.new);ancestorGroups++;}
    need(v===b,"complete-ancestor-forward-bytes:"+r.after.path);
    for(const e of [...r.edits].reverse()){need(v.split(e.new).length-1===e.count,"complete-ancestor-inverse-count:"+r.after.path);v=v.split(e.new).join(e.old);}
    need(v===a,"complete-ancestor-inverse-bytes:"+r.before.path);
  }
  need(component.complete_code_routes.length===4&&ancestorGroups===97,"all-four-complete-ancestor-routes97-groups");
  const originalFixture=JSON.parse(await read(CD.JSON_routes.find(r=>r.role==="fixture").before));
  const expectedTable=common.programs,roleNames=["prepare","build","gate","archive","original_archive_helper","original_archive_parent"];
  function tableAgainstCommon(table){if(table===null||typeof table!=="object"||Array.isArray(table)||!same(Object.keys(table).sort(),[...roleNames].sort()))throw Error("complete-role-domain");
    for(const role of roleNames){const p=table[role];if(!p||typeof p!=="object"||!same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])||typeof p.path!=="string"||!Number.isSafeInteger(p.bytes)||p.bytes<=0||!/^[0-9a-f]{40}$/.test(p.blob_sha)||!/^[0-9a-f]{64}$/.test(p.sha256)||!same(p,expectedTable[role]))throw Error("complete-role-pin:"+role);}return true;}
  need(tableAgainstCommon(N.programs)&&tableAgainstCommon(S.native_build_programs)&&tableAgainstCommon(component.native_build_programs),"complete-common-verifier-canonical-component-six-role-table");
  const vbefore=await read(CD.code_routes.find(r=>r.role==="verifier").before),oldN=constant(vbefore,"NATIVE_FIXED");
  const mutations=[{name:"original-three-role-table",value:clone(oldN.programs)}];
  for(const role of roleNames){const missing=clone(expectedTable);delete missing[role];mutations.push({name:"missing-role:"+role,value:missing});const wrong=clone(expectedTable);wrong[role].sha256="0".repeat(64);mutations.push({name:"wrong-complete-pin:"+role,value:wrong});}
  const extra=clone(expectedTable);extra.undeclared_archive=clone(expectedTable.archive);mutations.push({name:"extra-role",value:extra});
  for(const m of mutations){let failed=false;try{tableAgainstCommon(m.value);}catch(e){failed=true;}need(failed,"actual-full-JSON-predicate-refuses:"+m.name);}
  need(mutations.length===14&&same(N.fixture,S.common_build_fixture)&&same(N.fixture,S.build_fixture),"fourteen-hosted-refusals-and-one-complete-common-fixture");
  need(S.files.length===975&&S.complete_fixed_file_count===975&&S.complete_fixed_Python_file_count===367&&same(S.files.slice(0,967),originalFixture.files),"repaired-canonical975-367-retains-original967");
  const registry=new Map(current.files.map(p=>[p.path,p])),sr=new Map(S.files.map(p=>[p.path,p]));
  need(S.files.every(p=>same(registry.get(p.path),p)),"all975-canonical-pins-in-current1025-SOURCE");
  for(const p of [N.fixture,N.source_guard,N.admission_input,N.activation_guard,...Object.values(N.programs)])need(same(sr.get(p.path),p),"six-table-fixed-source-registry:"+p.path);
  need(vraw.includes('current_build["programs"]==NATIVE_FIXED["programs"]')&&same(constant(vraw,"FIXED"),constant(vbefore,"FIXED")),"strict-original-whole-program-comparison-and-all-original-FIXED-preserved");
  for(const k of ["runtime","qualifier","verifier","stage_package","source_controls"])need(same(component[k],S.programs[({runtime:"runtime_candidate",qualifier:"qualifier",verifier:"package_verifier",stage_package:"stage_package",source_controls:"source_controls"})[k]]),"component-entire-current-role:"+k);
  const qraw=await read(S.programs.qualifier),pub=constant(qraw,"PUBLIC");need(same(pub.package_verifier,S.programs.package_verifier)&&same(pub,S.qualifier_public_contract),"complete-qualifier-PUBLIC-current-verifier");
  const runtime=await read(S.programs.runtime_candidate);need(runtime.includes(JSON.stringify({bytes:S.programs.qualifier.bytes,sha256:S.programs.qualifier.sha256})),"runtime-whole-qualifier-bytes-and-SHA-binding");
  const composition={schema:"heptatorch.public-logical.complete-finite-composition.v1",status:"ADMITTED_SOURCE_AND_BUILD_ONLY_PENDING_THIS_FINITE_SUITE",profile:S.profile_contract.runtime_profile,admission_schema:S.profile_contract.admission_schema,source_report_schema:"heptatorch.public-logical.canonical-admission-source.v1",source_report_status:"PASS_ACTUAL_COMPLETE_LOGICAL_CANONICAL_SOURCE_ONLY",canonical_fixture:current.canonical_fixture,runtime:S.programs.runtime_candidate,initializer:S.programs.initializer,functional:S.programs.logical_reductions,component:S.runtime_loading_component,common_build_fixture:S.common_build_fixture,owner_source:S.owner_source,owner_component:S.owner_component,complete_core_unit_inputs:S.complete_core_unit_inputs,logical_frontend_component:S.logical_frontend_component,floating_owner_ancestor:S.floating_owner_ancestor,tracked_metadata_source:S.tracked_metadata_source,tracked_refusal_whole_call_scope:S.whole_public_refusal_owner_scope,source_control_contract:S.source_control_contract,staging_contract:{original_roles:26,additional_roles:4,logical_module_filename:"logical_reductions.py"},numerical_qualification_transferred:false};
  need(same(composition,current.expected_current_composition),"entire-current-composition-produced-from-complete-canonical-fields");
  const index=JSON.parse(await read(current.fixture_derivations));need(same(Object.keys(index.routes),Object.keys(current.numeric_fixtures))&&same(index.current_numeric_fixtures,current.numeric_fixtures)&&tableAgainstCommon(index.complete_six_role_common_programs),"eight-route-index-exact-full-composition-targets");
  const totals={reference:0,cold:0,native:0,reference_children:0};
  for(const [key,pin] of Object.entries(current.numeric_fixtures)){
    const raw=await read(pin),V=JSON.parse(raw),R=JSON.parse(await read(index.routes[key])),a=await read(R.before),A=JSON.parse(a);
    need(R.after.blob_sha===pin.blob_sha&&same(R.before, index.original_held_numeric_fixtures[key])&&same(R.before_key_order,Object.keys(A))&&same(R.after_key_order,Object.keys(V)),"numeric-whole-route-and-key-order:"+key);
    let v=clone(A);
    for(const x of R.changes){need(Object.hasOwn(v,x.field)===x.before_present&&(!x.before_present||same(v[x.field],x.before)),"numeric-forward-field:"+key+":"+x.field);if(x.after_present)v[x.field]=clone(x.after);else delete v[x.field];}
    need(same(v.files,A.files),"all-original-numeric-files-before-append:"+key);v.files.push(...clone(R.appended_files));v=Object.fromEntries(R.after_key_order.map(k=>[k,v[k]]));need(JSON.stringify(v,null,2)+"\n"===raw,"numeric-complete-forward-bytes:"+key);
    v.files=clone(A.files);for(const x of [...R.changes].reverse()){need(Object.hasOwn(v,x.field)===x.after_present&&(!x.after_present||same(v[x.field],x.after)),"numeric-inverse-field:"+key+":"+x.field);if(x.before_present)v[x.field]=clone(x.before);else delete v[x.field];}v=Object.fromEntries(R.before_key_order.map(k=>[k,v[k]]));need(JSON.stringify(v,null,2)+"\n"===a,"numeric-complete-inverse-bytes:"+key);
    const oldV=JSON.parse(await read(old.numeric_fixtures[key]));
    need(same(V.files.slice(0,979),oldV.files)&&V.files.length===988&&V.complete_file_count===988&&V.complete_python_count===369&&V.files.every(p=>same(registry.get(p.path),p)),"all988-numeric-pins-and-original979-prefix:"+key);
    need(same(V.composition,composition)&&same(V.public_source_fixture,current.canonical_fixture)&&tableAgainstCommon(V.native_build_programs),"whole-numeric-composition-and-six-role-table:"+key);
    for(const role of roleNames)need(same(V.programs[role],expectedTable[role]),"numeric-complete-six-role-program:"+key+":"+role);
    for(const name of I.runtime_consumer_fields)need(same(V[name],S[name]),"numeric-all-original-consumer-fields:"+key+":"+name);
    for(const role of I.runtime_consumer_programs)need(same(V.programs[role],S.programs[role]),"numeric-all-original-public-programs:"+key+":"+role);
    need(same(V.programs.driver,current.programs.driver)&&V.child_timeout_seconds===600&&V.native_children===2&&V.reference_children===1&&V.default_admitted_composition===null&&V.composition_is_expectation_pending_current_context===true,"unchanged-numeric-driver-and600-2-1-default-HELD:"+key);
    const plan=JSON.parse(await read(current.plans[key]));
    need(plan.operation===V.operation&&plan.family===V.family&&plan.native_reference_comparisons===V.native_reference_comparisons&&plan.native_cold_consistency_checks===V.native_cold_consistency_checks&&plan.whole_public_refusal_owner_equality_required===true&&plan.tracked_refusal_rows_may_not_be_omitted===true,"original-finite-population-and-whole-Owner-refusal:"+key);
    totals.reference+=plan.native_reference_comparisons;totals.cold+=plan.native_cold_consistency_checks;totals.native+=plan.native_children;totals.reference_children+=plan.reference_children;
  }
  need(same(totals,{reference:1680,cold:840,native:16,reference_children:8}),"all-original-eight-family-1680-840-16-8-limits");
  need(same(Object.keys(current.numeric_fixtures),["any/logical147","any/public_f64_192","any/half264","any/public_parser","all/logical147","all/public_f64_192","all/half264","all/public_parser"]),"entire-eight-family-original-order");
  const wf=text.workflow,job=wf.slice(wf.indexOf("jobs:"),wf.indexOf("    steps:"));
  need(!job.includes("runner.")&&!job.includes("env:"),"no-disallowed-job-runner-context");
  need((wf.match(/      - name:/g)||[]).length===5&&(wf.match(/uses: actions\/upload-artifact@/g)||[]).length===1,"five-steps-one-full-artifact");
  need(wf.includes("contents: read")&&!wf.includes("contents: write")&&wf.includes("cancel-in-progress: false"),"SOURCE-read-only-no-cancel");
  need(wf.includes("ref: \${{ github.sha }}")&&wf.includes("path: .canonical-source")&&wf.includes("persist-credentials: false"),"current-exact-checkout-canonical-root");
  need(wf.includes('task_root="$GITHUB_WORKSPACE/.canonical-source"')&&wf.includes('task_scope="$RUNNER_TEMP/heptatorch-logical-finite-return-source-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"'),"actual-job-scope-shell-bound");
  need(wf.includes("timeout --signal=TERM --kill-after=30s 600s /usr/bin/python3.12 -I -S -B")&&wf.includes("timeout --signal=TERM --kill-after=30s 120s /usr/bin/python3.12 -I -S -B"),"actual-timeout-and-isolated-CPython-argv");
  for(const name of ["source","input","helper","gate","wrapper","emitter"])need(wf.includes(I.payloads[name].path)&&wf.includes(I.payloads[name].sha256),"workflow-whole-program-pin:"+name);
  need(wf.includes("include-hidden-files: true")&&wf.includes("if-no-files-found: error")&&wf.includes("retention-days: 7")&&wf.includes("compression-level: 6"),"complete-untruncated-artifact-retention");
  const all=[...W.files,I.payloads.wrapper,I.payloads.workflow];
  need(same(C.records.map(r=>r.pin),all)&&C.complete_paths===1030&&C.existing===997&&C.new_payload_targets===33,"full1004-physical-checkout-closure");
  need(new Set(all.map(p=>p.path)).size===1030,"all-paths-unique");
  const operational=new Map(I.all_operational.map(p=>[p.path,p]));let existing=0,absent=0;
  for(let n=0;n<C.records.length;n++){
    const row=C.records[n],p=row.pin;
    need(typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").some(x=>x===".."||x==="."||x==="")&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"closed-path-pin:"+n);
    const entry=await G.readPath(C.tree,p.path);
    if(operational.has(p.path)){need(row.state==="NEW_IMMUTABLE_BLOB_TARGET_ABSENT"&&row.tree_entry===null&&entry===null&&same(p,operational.get(p.path)),"absent-new-target:"+p.path);absent++;}
    else{need(row.state==="EXISTING_EXACT_CURRENT_TREE_BLOB"&&entry&&entry.type==="blob"&&entry.mode==="100644"&&entry.sha===p.blob_sha&&same(entry,row.tree_entry),"existing-exact-tree:"+p.path);existing++;}
    need(C.checkout_patterns.some(x=>x.endsWith("/")?p.path.startsWith(x.slice(1)):p.path===x.slice(1)),"complete-checkout-pattern:"+n);
  }
  need(existing===997&&absent===33,"complete-tree-census997-plus33");
  const binary=current.files.filter(p=>p.path.endsWith(".bin")),zero=current.files.filter(p=>p.bytes===0);
  need(binary.length===23&&binary.reduce((n,p)=>n+p.bytes,0)===131192&&zero.length===1&&zero[0].blob_sha==="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"&&zero[0].sha256==="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","all23-binary-pins-and-one-exact-zero-input-retained");
  need(C.hosted_binary_bytes_claimed===false&&C.actual_CPython_source_whole_binary_validation_required===true,"binary-actual-checkout-validation-pending-not-lossy-hosted-claim");
  const whole=Array.from(bodies.values());
  return {schema:"heptatorch.logical-finite-return-source.hosted-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_CANDIDATE_REVIEW_ONLY",checks,check_count:checks.length,whole_text_bodies:whole,unique_whole_text_body_count:whole.length,unique_whole_text_bytes:whole.reduce((n,p)=>n+p.bytes,0),complete_tree_paths:1030,existing_tree_inputs:997,new_operational_targets:33,source_inputs:1025,source_Python:371,source_control_count:91,original_SOURCE_controls:55,retained_current_SOURCE_controls:26,new_actual_return_SOURCE_controls:10,stopped_rejection_controls:8,whole_original_tuple_paths:20,full_file_bytes:current.full_file_bytes,complete_common_program_roles:roleNames,actual_hosted_whole_table_refusals:14,repaired_canonical_inputs:975,repaired_canonical_Python:367,unadmitted_old_native_execution_contract_not_transferred:true,actual_CPython:false,actual_native:false,actual_Torch:false,hosted_binary_complete_reads_claimed:false,old_Z_failure_reclassified:false,native_environment_blocker_fixed:false,numeric_qualification:false,full_PyTorch_qualification:false};
}

