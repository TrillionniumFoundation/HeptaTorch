function reviewLinear3924Consumers(R,C){
"use strict";
const {need,same,pin,contains,chain}=C,S=JSON.parse(R.contract),P=JSON.parse(R.publication_roster),L=JSON.parse(R.source_lock),old=JSON.parse(R.parent_contract);
need(P.files===53&&P.rows.length===53&&new Set(P.rows.map(r=>r.path)).size===53,"all53 unique new production paths");
const byPath={};
for(const row of P.rows){
 need(row.before===null&&row.new_path_absence_requires_Root_tree_verification===true,"explicit new-path Root check remains required "+row.path);
 pin(R["file/"+row.path],row,"complete production file "+row.path);byPath[row.path]=row;
}
need(S.native_execution_enabled===false&&S.runtime_binding===null&&S.actual_native_qualification===null&&S.actual_CPython_source_report===null&&S.actual_Torch_qualification===null&&S.old_image_qualification_transferred===false,"complete SOURCE-only public contract");
need(Object.keys(S.complete_inputs).length===49&&Object.keys(S.installed_package).length===23&&Object.keys(S.production_files).length===39&&Object.keys(S.basis_files).length===19,"complete49 role/23 install/39production/19basis populations");
for(const[name,row]of Object.entries(S.complete_inputs)){pin(R[name],row,"complete contract role "+name);same(C.identity(R["file/"+row.path]),C.identity(R[name]),"role belongs to exact production path "+name);}
for(const group of ["production_files","basis_files"]){
 for(const[path,row]of Object.entries(S[group]))pin(R["file/"+path],row,"whole "+group+" source "+path);
}
for(const[name,row]of Object.entries(S.installed_package)){
 const path="tools/public_tensor_linear_main3908_v1/package/"+name;pin(R["file/"+path],row,"whole installed candidate "+name);
}
need(L.files_count===51&&L.files.length===51&&new Set(L.files.map(r=>r.path)).size===51,"complete51 body source lock");
pin(R.contract,L.contract,"source lock whole contract");
for(const row of L.files){need(!!byPath[row.path],"lock path in complete publication "+row.path);pin(R["file/"+row.path],row,"whole locked source "+row.path);}
const excluded=P.rows.filter(r=>!L.files.some(x=>x.path===r.path)).map(x=>x.path).sort();
same(excluded,[".github/workflows/hia-main3908-linear-source.yml","tools/public_tensor_linear_main3908_v1/source-lock.json"],"only lock and enclosing workflow excluded from self-referential lock");
same(S.complete_original_dtype_files,old.complete_original_dtype_files,"all complete original dtype source pins unchanged");
same(S.original_init,old.original_init,"complete original dtype installed init beforeimage");
same(S.reference_dependencies,old.reference_dependencies,"complete original reference/supervisor source pins");
for(const[name,row]of Object.entries(S.reference_dependencies))pin(R["reference/"+name],row,"whole unchanged reference dependency "+name);
same(S.original_shared_scenarios,old.shared_scenarios,"all27 original Module scenarios remain in order");
function names(raw){const m=/^CASE_NAMES = \(([\s\S]*?)\n\)/m.exec(raw);need(!!m,"literal complete case-name tuple");return [...m[1].matchAll(/"([^"]+)"/g)].map(x=>x[1]);}
same(names(R.original_module_cases),S.original_shared_scenarios,"complete original27 source case tuple");
same(names(R.scenarios),S.new_shared_cases,"complete new17 source case tuple");
same(S.shared_scenarios,[...S.original_shared_scenarios,...S.new_shared_cases],"complete original27 plus new17 exact phase order");
need(S.original_Module_case_count===27&&S.new_shared_case_count===17&&S.total_shared_case_count===44&&S.eventual_native_Torch_comparisons===88,"full44 and two-side88 comparisons");
need(new Set(S.shared_scenarios).size===44,"unique complete44 scenario identities");
same(S.required_native_sides,["a","b"],"both original cold sides remain mandatory");
need(S.actual_gate.process_seconds===600&&S.actual_gate.strict_stderr===true&&S.actual_gate.native_frame_bytes===1048576&&S.actual_gate.original_Owners_per_native_worker===2,"original process600/stderr/oneMiB/twoOwner limits");
const inverses=[];
for(const key of Object.keys(R).filter(k=>k.startsWith("derivation/")).sort()){
 const d=JSON.parse(R[key]),rows=d.rows??[d];
 for(let j=0;j<rows.length;j++){
  const row=rows[j],beforeValue=row.complete_before??row.before,afterValue=row.complete_after??row.after;
  const whole=v=>typeof v==="string"?v:v?.text??v?.complete_text;
  const before=whole(beforeValue),after=whole(afterValue),edits=row.complete_edits??row.edits??(row.complete_edit?[row.complete_edit]:null);
  if(beforeValue&&typeof beforeValue==="object")pin(before,beforeValue,"complete inverse before identity "+key+"/"+j);
  if(afterValue&&typeof afterValue==="object")pin(after,afterValue,"complete inverse after identity "+key+"/"+j);
  need(typeof before==="string"&&typeof after==="string"&&Array.isArray(edits),"complete original inverse fields "+key+"/"+j);
  inverses.push({role:key,index:j,...chain(before,after,edits,"at",key+"/"+j)});
 }
}
const installer=R.installer,worker=R.worker,reader=R.reader,runner=R.runner,regression=R.regression;
contains(installer,['"heptatorch/__init__.py","heptatorch/values.py"',"actual_public_argument_rows=60372","actual_property_observations=658","actual_object_controls=2504","actual_surviving_owner_modes=8","actual_pickle_value_protocol_pairs=684","actual_pickle_type_protocol_pairs=12","dtype_before=old.finish(ctx)","proof=A.admit(","template_contract=template_raw","ADMITTED_OWN3924_LOWLEVEL_MODULE_OPTIMIZER_UNEXECUTED","os.replace(temporary,target)"],"exact installer source prerequisites");
need(installer.indexOf("dtype_before=old.finish(ctx)")<installer.indexOf("proof=A.admit(")&&installer.indexOf("proof=A.admit(")<installer.indexOf("os.replace(temporary,target)"),"original dtype custody and new image admission precede public init replacement");
contains(installer,["primary=sys.exception()","if primary is None:","primary.add_note"],"installer preserves primary failure on report-persistence error");
contains(regression,["len(original_module_cases.CASE_NAMES)!=27","len(linear_cases.CASE_NAMES)!=17","receipt=persist(phase,local,name,observed)","complete.append(","backend.collect()",'physical["st_size"]!=len(raw)',"len(complete)!=44"],"per-case full results and custody");
need(regression.indexOf("receipt=persist(")<regression.indexOf("complete.append(")&&regression.indexOf("complete.append(")<regression.indexOf("backend.collect()"),"full per-case result persists before next-case progress");
contains(worker,["def persist(phase,ordinal,name,value):",'report["cases"].append(value)','report["case_outputs"].append(fact)',"complete=G.observe(backend,Q,L,persist)","len(report[\"case_outputs\"])==44","len(backend.runtimes)==2"],"complete worker prefix and two Owners");
need(worker.indexOf('fact=C.write(out/"cases"')<worker.indexOf('report["cases"].append(value)'),"worker appends completed prefix only after full case write/readback");
contains(worker,["len(provenance[\"checks\"])==11",'str(torch.__version__)=="2.15.0+cpu"','torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"','torch.get_num_threads()==1',"helper.finish_reference(state)","helper.finish_capture(state)","complete_native_failure_window" ].filter(x=>x!=="complete_native_failure_window"),"original fixed Torch provenance/custody");
contains(reader,['magic==b"HTORCH03"',"0<count<=16383 or index==0 and count==0 and size==32",'response==struct.pack("<8s3Q",b"HTORSP03",3,0,0)',"32+64*count<=size","W.parse(response)"],"exact original bootstrap and complete original wire reader");
contains(reader,["op in (41,66)","(command[1]>>24)&255==7","len(values)==1 and values[0].hex()==row[\"state_hex\"]","row[\"bytes\"]==5056","row[\"native_status\"] in (5,6)","len(refusal_bindings)==2 and generator_bindings"],"whole Generator state and expected native-refusal binding");
contains(reader,["code in widths","len(body13)==128 and len(body96)==32","read_count==q[1]","b\"\".join(raw).hex()==row[\"logical_hex\"]","seen13==seen96","two distinct actual Owner journal roots"],"complete tensor dtype/layout/raw logical bytes and original two Owners");
contains(runner,["for label in (\"a\",\"b\",\"reference\")","H.supervise(S,argv,process_root,600,ROOT,bound)","S.execute(argv,process_root,600,cwd=ROOT)",'C.need(raw==b"","original strict empty stderr remains unchanged")',"receipt[\"stdout_EOF\"] is True","not receipt[\"forced_cleanup\"]","not receipt[\"cleanup_errors\"]","not receipt[\"running_descendants_after_cleanup\"]","not receipt[\"terminated_process_groups\"]","len(report[\"complete_comparisons\"])==88","C.need(left==right"],"original supervised complete process and exact88 comparison gate");
contains(runner,["primary=sys.exception()","if primary is None:","primary.add_note","complete_files=files"],"complete success/failure outputs and primary exception remain recoverable");
contains(R.source_checker,["sys.version_info[:2]==(3,12)","sys.flags.isolated and sys.flags.no_site","sys.dont_write_bytecode","not sys.flags.optimize","compile(raw","native_row[\"complete_edits\"],\"offset\"","runtime_row[\"complete_edits\"],\"at\"","ast.literal_eval(assignments[0].value)","actual_real_Runtime_constructed=False","actual_shared_Linear_cases_executed=0","reader_controls.verify","os.fsync(stream.fileno())","primary=sys.exception()"],"future actual isolated CPython SOURCE checker");
contains(R.controls,["isinstance(row,ast.FunctionDef)","ast.get_source_segment(parent_runtime_raw,node)","for name in (\"Runtime\",\"Tensor\",\"NativeError\")","complete unchanged Module definition","ast.fix_missing_locations(tree)","\"ordinary-refusal\",\"bad-ack\",\"unchanged-version\",\"changed-storage\",\"readback-refusal\""],"production AST and explicit NON_NATIVE controls");
contains(R.reader_controls,["R.bind_generator_state(C,row,owners)","R.bind_expected_native_error(C,row,owners)","len(checks)==16","accepted=4,rejected=12","actual_saved_result_read=False"],"sixteen explicit saved-reader models use actual functions");
contains(R.scenarios,["with warnings.catch_warnings(record=True) as emitted:","warnings.simplefilter(\"always\")","w.category is UserWarning and str(w.message) == EMPTY_WARNING","complete_native_failure_window","state_hex","logical_hex","before[\"version\"] + 1"],"complete scenario warnings, whole wire binding and signed words");
need(!/\b(?:subprocess|torch|numpy)\s*\./.test(R.initialization),"initialization does not execute an alternate numerical engine");
const d=name=>JSON.parse(R["derivation/"+name]);
same(d("common").complete_after,R.common,"common derivation final body");
same(d("reader").complete_after,R.reader,"reader derivation final body");
same(d("worker_prefix").complete_after,R.worker,"worker prefix preservation final body");
same(d("scenario").complete_after,R.scenarios,"scenario wire-preservation final body");
same(d("checker_lock").after.complete_text,R.source_checker,"source-lock checker final body");
same(d("init").complete_after,R.package_entry,"joint public entry final body");
for(const row of d("primary_persistence").rows)same(row.after.complete_text,row.path==="install.py"?R.installer:R.runner,"primary exception preservation final "+row.path);
const WF=R.workflow;
need((WF.match(/^      - (?:name:|$)/gm)||[]).length===3,"exact three SOURCE workflow steps");
contains(WF,["actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803","actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","contents: read","persist-credentials: false","if: always()","python3.12 -I -S -B tests/public_tensor_linear_main3908_v1/check_source.py","--contract-sha256 "+C.identity(R.contract).sha256,"--source-lock-sha256 "+C.identity(R.source_lock).sha256],"exact source workflow and full final pins");
need(!WF.includes("run.py")&&!WF.includes("native_gate.py")&&!WF.includes("install.py"),"SOURCE workflow does not execute real native installation or actual collector");
return C.result("consumers",{whole_production:P.rows.map(r=>({path:r.path,blob_sha:r.blob_sha,bytes:r.bytes,sha256:r.sha256,before:null})),whole_inverse_derivations:inverses,scope:{new_paths:53,installed_files:23,original_Module_cases:27,new_Linear_Generator_cases:17,all_cases:44,eventual_exact_comparisons:88,source_workflow_steps:3,source_controls_CPython_executed:false,real_image_prerequisite:"independent own3924 admission",Optimizer_training_collector:"separate pending scope",typed_Linear_and_uniform:false,full_PyTorch_qualification:false},source_control_roles:"Actual production AST extracted by future isolated CPython; current review is full SOURCE inspection only."});
}
