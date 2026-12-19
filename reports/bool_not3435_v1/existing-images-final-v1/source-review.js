function reviewBool25ExistingImagesWorkflow(input,generated,U){
 const rows=[],id=x=>U.identity(x),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function check(ok,name,details=null){rows.push({name,pass:!!ok,details});if(!ok)throw Error("Bool25 existing-image final source: "+name);}
 const NS="tests/bool_not25_existing_images3435_v1",WF=".github/workflows/hia-bool-not3435-existing-images-native25.yml";
 const files=Object.fromEntries(generated.files.map(r=>[r.path,r.content])),p=JSON.parse(input.prepared_raw),old=JSON.parse(input.workflow_raw);
 const get=n=>files[NS+"/"+n],c=JSON.parse(get("contract.json")),w=JSON.parse(files[WF]),s=w.jobs.native.steps;
 check(generated.files.length===30&&Object.keys(files).length===30,"all29 application files and one new workflow");
 for(const r of generated.files)check(same(id(r.content),{bytes:r.bytes,sha256:r.sha256}),"whole output identity: "+r.path);
 for(const[n,raw]of Object.entries(p.complete_prepared_files))check(get(n)===raw,"complete already-reviewed prepared source unchanged: "+n);
 check(get("receipt-admission.json")===input.admission_raw&&get("original-diagnostic.json")===input.diagnostic_raw,"both complete real original inputs preserved byte-for-byte");
 const ad=JSON.parse(input.admission_raw),d=JSON.parse(input.diagnostic_raw);
 check(ad.receipt_terminal_success===true&&ad.receipt_run.id===50425922428&&ad.receipt_run.attempt===1&&ad.receipt_run.head==="40667f56ca2256d2e3e948b3762fa4a9be974c05","actual successful fixed receiving tuple");
 check(ad.receipt_artifact.id===17287460441&&same(ad.receipt_artifact.zip,{bytes:10862752,sha256:"e349f377d26846e67cdd94ed6238b15fc318cdac6aff8bb783245050fbe85a06"}),"actual finalized whole receipt output artifact");
 check(ad.whole_receipt_report_received_on_this_host===false&&ad.whole_receipt_ZIP_received_on_this_host===false,"small stdout reception is not relabelled as whole receipt/artifact reception");
 check(same(ad.receipt_report,{bytes:22309,sha256:"8fd62b87e048f8b49bf172600445a5cc307b44a8d056de948c12e058219563a5"}),"authentic complete receipt report remains a required future materialization");
 check(same(ad.diagnostic,id(input.diagnostic_raw))&&d.complete_differing_fields.length===1&&d.complete_differing_fields[0].field==="logical_bytes_hex","complete actual archived single-field diagnostic");
 for(const key of ["planned_population","reference","supervision_seconds","source_gate_timeout_seconds","archive","original_stage_inputs","producer_inputs","original69_ABI","source","source_functions"])
  check(same(c[key],p.complete_contract_template[key]),"entire original contract clause preserved: "+key);
 check(c.candidate_native===null&&c.actual_native_run===null&&c.actual_reference_run===null&&c.qualification==="HOLD"&&c.runtime_qualified===false,"new actual execution identities and qualification remain unset");
 check(c.workflow_integration.status==="SOURCE_AND_WORKFLOW_FROZEN_APPLICATION_EXECUTION_PENDING"&&c.workflow_integration.new_3435_workflow_triggered===false,"source/workflow prepared without a dispatched run");
 check(Object.keys(c.local_inputs).length===28,"all noncontract application inputs fixed");
 for(const[n,pin]of Object.entries(c.local_inputs))check(same(id(get(n)),pin),"complete actual/local contract pin: "+n);
 const L=generated.complete_contract_workflow_status_derivation;
 const before=get("contract.json").replace(L.after_text,L.before_text);
 check(get("contract.json").split(L.after_text).length===2&&same(id(before),L.before)&&same(id(get("contract.json")),L.after)&&before.indexOf(L.before_text)===L.at,"complete single contract status edit and full inverse");
 check(s.length===12&&w.jobs.native["runs-on"]===old.jobs.native["runs-on"]&&w.jobs.native["timeout-minutes"]===360&&same(w.jobs.native.defaults,old.jobs.native.defaults),"original Ubuntu shell and full job time bound");
 check(!("env"in w.jobs.native)&&!s.some(x=>x["continue-on-error"]),"step-scoped runner expressions and original error propagation");
 check(same(w.permissions,{contents:"read",actions:"read"}),"only read permissions including fixed original artifact");
 check(same(w.on.push.branches,old.on.push.branches)&&same(w.on.push.paths,[NS+"/**",WF]),"only new isolated namespace and new workflow trigger paths");
 check(w.concurrency["cancel-in-progress"]===false&&w.concurrency.group.includes("existing-images"),"new noncancelling isolated concurrency group");
 check(s[0]["with"]["sparse-checkout"]===NS+"\ntools/current_runtime/current_f32_small_reduce_validation_v1/common.py\n"+WF+"\n","current application checkout has all required exact local sources");
 check(s[1]["with"].ref==="3ae87b3da2f15b868b42129f029454540bf30716"&&s[1]["with"].path===".source/bool3435-original"&&s[1]["with"]["persist-credentials"]===false,"immutable original source-only checkout");
 check(same(s[2],old.jobs.native.steps[3]),"whole fixed seventeen-input reference checkout unchanged");
 const sourceNames=Object.keys(generated.complete_source_only_assets);
 check(sourceNames.length===7&&sourceNames.filter(x=>x.endsWith(".hepta")).length===5&&s[1]["with"]["sparse-checkout"]===sourceNames.map(x=>"/"+x).join("\n")+"\n","only four parent pieces and three original Bool composer assets");
 const pins=JSON.parse(s[3].run.match(/^expected = (.+)$/m)[1]);
 check(Object.keys(pins).length===54,"complete54 source pins before executing any application source");
 for(const[n,raw]of Object.entries(files))if(n!==WF)check(same(pins[n],id(raw)),"workflow pins entire final local source: "+n);
 for(const[n,pin]of Object.entries(generated.complete_source_only_assets))check(same(pins[".source/bool3435-original/"+n],pin),"workflow pins immutable whole source asset: "+n);
 for(const[n,pin]of Object.entries(c.original_stage_inputs))check(same(pins[".toolchain/affinity3434-reference-base/"+n],pin),"workflow pins original reference/transport source: "+n);
 check(s[3].run.includes('compile(raw, str(path), "exec", dont_inherit=True, optimize=0)')&&s[3].run.includes("states[0]")&&s[3].run.includes("path.resolve(strict=True) != path"),"full original ordinary-file stable read and compile predicates preserved");
 check(s[4].run.includes(NS+'/stage.py --baseline "$GITHUB_WORKSPACE/.toolchain/affinity3434-reference-base" --output "$BOOL3435_NOT25_ROOT/staged-repository"'),"exact two-argument original independent staging interface");
 check(s[5].run.includes('G.C.stage(supervisor, staged, root, "source-admission", argv, 900)')&&s[5].run.includes('root / "source-admission/source-admission.json"'),"original900-second source supervisor and exact report path");
 check(s[5].run.includes("native_images_built_in_this_workflow=False")&&!s[5].run.includes("actual_bool3435_gate_and_application_share_this_workflow=True"),"workflow source context distinguishes historical build from new application");
 check(s[6].run===input.complete_reconstruction_run&&s[6]["timeout-minutes"]===15,"whole bounded source-only reconstruction implementation");
 const sourceExpected=JSON.parse(s[6].run.match(/^expected=(.+)$/m)[1]);
 check(same(sourceExpected,generated.complete_source_only_assets)&&s[6].run.includes('source,report=M.compose(parent_path,parent_pin["sha256"])'),"exact original composer API and seven independently pinned inputs");
 check(s[6].run.includes('source_pin=dict(bytes=11275915,sha256="b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72")')&&s[6].run.includes("assert (output/\"aggregate.hepta\").read_bytes()==source"),"whole exact3435 reconstructed source and full output readback");
 check(s[7].env.GH_TOKEN==="$"+"{{ secrets.GITHUB_TOKEN }}"&&s[7]["timeout-minutes"]===15&&s[7].run.includes(NS+'/receipt_materialize.py" --output "$BOOL3435_NOT25_ROOT/received-receipt"'),"fixed receipt reader gets only its real token and output argument");
 check(get("receipt_materialize.py").includes('root = output / "complete-members" / "actual"')&&get("image_binding.py").includes('receipt_root.parents[1] / "materialization-report.json"'),"materializer output and image binder parent path agree");
 check(get("receipt_materialize.py").includes('receipt = G.parse(reads.bind(root / "report.json", admission["receipt_report"]))')&&get("image_binding.py").includes('receipt_raw = reads.bind(receipt_root / "report.json", admission["receipt_report"])'),"complete22309B original report is independently read twice before image execution");
 check(get("receipt_materialize.py").includes("MAX_ZIP = 512 << 20")&&get("receipt_materialize.py").includes("MAX_MEMBER = 64 << 20")&&get("receipt_materialize.py").includes("MAX_EXPANDED = 512 << 20")&&get("receipt_materialize.py").includes("MAX_FILES = 1024"),"all prepared complete archive bounds unchanged");
 check(s[8].if==="always() && steps.bool_not25_source.outcome == 'success' && steps.bool_not25_reuse_source.outcome == 'success' && steps.bool_not25_receipt.outcome == 'success'","application requires all three actual source and receipt gates");
 for(const flag of ["receipt-root","source-file","private-root","output"])check(s[8].run.includes("--"+flag+" ")&&get("run.py").includes('"'+flag+'"'),"exact application CLI argument: "+flag);
 check(s[8].run.includes("--receipt-root \"$BOOL3435_NOT25_ROOT/received-receipt/complete-members/actual\"")&&s[8].run.includes("--source-file \"$BOOL3435_NOT25_ROOT/reconstructed-source/aggregate.hepta\""),"application consumes this complete materialization and this source");
 check(s.slice(9).every(x=>x.if==="always()"),"all complete failure archives/uploads/identity remain unconditional");
 check(s[9].run.includes(NS+'/archive.py --root "$BOOL3435_NOT25_ROOT" --private-root "$BOOL3435_NOT25_PRIVATE" --output "$BOOL3435_NOT25_ARTIFACT"'),"original complete private/source/actual archive invocation");
 for(const key of ["if-no-files-found","include-hidden-files","retention-days","compression-level"])check(s[10]["with"][key]===old.jobs.native.steps[19]["with"][key],"unchanged complete upload policy: "+key);
 check(s[10].uses===old.jobs.native.steps[19].uses&&s[11].env.NATIVE_ARTIFACT_ID.includes(s[10].id),"same immutable upload action and actual resulting artifact identity");
 for(const r of generated.complete_derived_step_ledgers){
   const back=JSON.parse(JSON.stringify(r.complete_current));
   for(const e of r.complete_field_edits.slice().reverse()){check(same(back[e.key],e.after),"whole current step field "+r.original_index+"/"+e.key);if(e.existed)back[e.key]=e.before;else delete back[e.key];}
   check(same(back,old.jobs.native.steps[r.original_index]),"whole original step object inverse "+r.original_index);
   check(same(r.complete_current,s[r.new_index]),"whole emitted derived step "+r.original_index);
 }
 const runs=s.filter(x=>x.run).map(x=>x.run).join("\n");
 check(!runs.includes("--phase cold")&&!runs.includes('native_build.py"')&&!runs.includes(".toolchain/hepta")&&!runs.includes(".toolchain/public32-fixed-base"),"no new compiler linker or old image build launch");
 return {schema:"heptatorch.bool25.existing-images.final-workflow-source-review.v1",status:"PASS_EXACT_SOURCE_INTERFACES_AND_ACTUAL_INPUT_BINDINGS_ONLY",
 complete_checks:rows,total_checks:rows.length,complete_files:generated.files.map(({path,bytes,sha256})=>({path,bytes,sha256})),
 complete_new_workflow:id(files[WF]),source: c.source,actual_receipt_artifact:ad.receipt_artifact,
 original_failure_reclassified:false,complete_receipt_report_or_ZIP_read_by_this_review:false,
 Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}