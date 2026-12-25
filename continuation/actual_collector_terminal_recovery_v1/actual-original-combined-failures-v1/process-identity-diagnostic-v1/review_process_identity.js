async function reviewLegacyProcess(IO,H){
 const PINS={"workflow":{"path":".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml","blob_sha":"f6784c72120604d90e6c84c8808146055db9d99e","bytes":216378,"sha256":"98316cf7d8e1b1f5d0080c5116c4deca98ce4e8b8fac0708300f2e4a071af22a"},"custody":{"path":"tests/pinned_reference_custody.py","blob_sha":"bd8f02a22ebee134580e87781352fe9f00a06598","bytes":52536,"sha256":"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"},"supervisor":{"path":"tests/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"process_common":{"path":"tests/main3908_cumsum_autograd_f32_v1/forward224/common.py","blob_sha":"436d7e91f68eba887a4d08d98d54336997254819","bytes":9931,"sha256":"369c4d1b6572d980123e26a0ce728c8de08d1b523f7aaddf93a3feda6791fc7d"},"sub_common":{"path":"tests/public_tensor_f64_sub_v1/common.py","blob_sha":"a2f580ce7d3aa6c8fa4739ecbbf331f3bea39a37","bytes":23631,"sha256":"08a94a676705323e0ccd901251064f92a14a384c6f02db520dc36322ec7fc69b"},"training_runner":{"path":"tests/public_tensor_training_f64_mse_reductions_v1/original_gates/training_run.py","blob_sha":"ea05953bcc466207aadb3ef389837cc9ff37ded0","bytes":23402,"sha256":"fbb61d44f82dbc2855dd3e634c8fe14aa0291e94d1e777b3e06e7317f2d2094a"},"training_worker":{"path":"tests/public_tensor_training_f64_mse_reductions_v1/original_gates/training_worker.py","blob_sha":"4188e8b397b4cf7cd31879870049c4aa364698d1","bytes":13921,"sha256":"aa5614dbcaadf4fbfcf517adf317ffd27ec9e469a41df36af51ed49f9c544bf1"},"sub12_runner":{"path":"tests/public_tensor_f64_sub_v1/run.py","blob_sha":"27f0824d595ea6551215d5d45d669cc3de2c62a6","bytes":11569,"sha256":"7d133f8dc960b5df065ecb84619cc03b88ecf803224ca0734066d1bf23634520"},"sub12_worker":{"path":"tests/public_tensor_f64_sub_v1/worker.py","blob_sha":"b3aa211d72e06f768e9d5ceffa43a22c3e44d302","bytes":8763,"sha256":"322370b76631528c4706e6bd0376c90a9e6388938c6842882ee69b0eca216882"},"sub18_runner":{"path":"tests/public_tensor_f64_sub_one_sided_v1/run.py","blob_sha":"4bb50d3f13f48868d13db60f9c38b55b52dae7e5","bytes":12516,"sha256":"913dd09799c1284f3ff9ab017682a4ab801eef3aa6ac10d2e462fd4f54360ea3"},"sub18_worker":{"path":"tests/public_tensor_f64_sub_one_sided_v1/worker.py","blob_sha":"83e08f4c38ae152796b8d0e867d0a3fedce07274","bytes":8773,"sha256":"bf46d8c15d6080f91fdc56b498188d28a7fff7c319d30b498a8c8e2ec61d012b"},"mse20_runner":{"path":"tests/public_tensor_mse_binary_queue_v1/run.py","blob_sha":"44c66005e8c7d08c1cc1273c1706de9257394121","bytes":12564,"sha256":"8e66a0a0e7c237686c3a5530d35e4816ece8a6882147c3aed53d1c5071062774"},"mse20_worker":{"path":"tests/public_tensor_mse_binary_queue_v1/worker.py","blob_sha":"8e4c322930ace283f1a0c2d7e6e34049b0f3bc41","bytes":9696,"sha256":"09960d3f55e280adcaf89fa8b3452611e0713e9fea289661d28a3457ec0b7285"},"oracle":{"path":"tests/pytorch_oracle.py","blob_sha":"14c26ef34b885b0e1ab3c7059effe0c6db1ca2b8","bytes":61783,"sha256":"ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"},"private_reference":{"path":"tests/main3908_cumsum_autograd_f32_v1/public/private_reference.py","blob_sha":"ff5f4eb33a672b33b258a35b85bdfbe6e60b8b66","bytes":6860,"sha256":"de03220a969f9799c41465351dc82be5ef52253813f64266a8546a6b876d2f62"},"visible_observation":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-original-combined-failures-v1/root-visible-failure-observation.json","blob_sha":"cd1a4cbe865a7562f5a454271c404e3f090fd68d","bytes":27993,"sha256":"5aa254b1595f6d01e841c52c619afa5fe55e3495dc1a8e542529269552408086"},"capture":{"path":"continuation/actual_collector_terminal_recovery_v1/activation-v940/8812648aa82c594cd7b40044734fc4c21b5e5039/159923686463/capture.json","blob_sha":"80cab33d824c50583face28ccd0d4e28004461a7","bytes":16733,"sha256":"b12619e4c06f0a36839e97259d8c083e720735bc87b5c5922513aa03fc8b2c06"},"terminal_manifest":{"path":"continuation/actual_collector_terminal_recovery_v1/activation-v940/8812648aa82c594cd7b40044734fc4c21b5e5039/159923686463/complete-terminal.txt.complete-manifest.json","blob_sha":"5ec419ecfa5fb435bae1ecfc1e8165d645872dc3","bytes":6625,"sha256":"b1090eb869e747b5ff8ce4f18eb632f71cbb73439c0ea70c6f12b53ec376f20b"},"strict_codec":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"}};
 const checks=[],whole=[];
 function need(ok,name){if(!ok)throw Error("legacy diagnostic: "+name);checks.push(name);}
 function stable(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(stable).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";}
 function same(a,b,name){need(stable(a)===stable(b),name);}
 const roles=Object.keys(PINS),got=await Promise.allSettled(roles.map(r=>IO.read(PINS[r]))),raw={};
 for(let i=0;i<roles.length;i++){if(got[i].status!=="fulfilled")throw got[i].reason;const r=roles[i],s=got[i].value;need(typeof s==="string","whole UTF8 "+r);same(H.identity(s),{blob_sha:PINS[r].blob_sha,bytes:PINS[r].bytes,sha256:PINS[r].sha256},"complete 3ID "+r);raw[r]=s;whole.push({role:r,...PINS[r]});}
 const codec=Function(raw.strict_codec+";return createStoppedDiagnosticSourceDecoder")()(H);
 function parsed(r){const d=codec.parseBody(raw[r]);need(d&&d.value&&Array.isArray(d.unsafe_integer_lexemes),"strict JSON "+r);return d;}
 const op=parsed("visible_observation"),cp=parsed("capture"),mp=parsed("terminal_manifest"),O=op.value,C=cp.value,M=mp.value;
 same([O.run,O.job,O.head],[51730739643,159923686463,"8812648aa82c594cd7b40044734fc4c21b5e5039"],"exact actual run job head");
 same([C.run,C.job,C.head],[O.run,O.job,O.head],"capture matches visible observation");
 same(O.capture,PINS.capture,"whole original capture pin");
 same(C.terminal.manifest,PINS.terminal_manifest,"whole terminal manifest pin");
 same(M.whole_identity,C.terminal.identity,"terminal manifest entire identity");
 same(O.terminal.identity,C.terminal.identity,"root observer binds same entire terminal");
 same(C.terminal.parts,M.parts,"all14 terminal part descriptors");
 need(M.parts.length===14&&M.whole_identity.bytes===5511621,"known complete terminal layout; terminal bodies not replayed");
 same(O.original_failure_steps,C.original_failure_steps,"actual failure step metadata complete");
 same(O.original_failure_steps.map(x=>x.number),[47,54,55,56,66],"five failure step numbers;66 outside this diagnostic");
 need(O.traceback_count===8&&O.complete_visible_tracebacks.length===8,"eight retained complete traceback excerpts");
 for(const t of O.complete_visible_tracebacks){
  need(t.last_line-t.first_line+1===t.original_timestamped_lines.length,"whole contiguous traceback lines "+t.first_line);
  same(t.original_timestamped_lines.map(x=>x.replace(/^\d{4}-\d\d-\d\dT\S+Z /,"")).join("\n"),t.text,"timestamp stripping is exact "+t.first_line);
  need(t.text.startsWith("Traceback (most recent call last):\n")&&/^(?:ValueError|AssertionError):/m.test(t.text),"complete traceback through error "+t.first_line);
 }
 const traces=O.complete_visible_tracebacks;
 need(traces.filter(x=>x.text.includes("whole original strict process tree optimizer/a")).length===1,"single native optimizer/a gate traceback");
 need(traces.filter(x=>x.text.includes("complete process identity and only explicit environment updates")).length===3,"same reference initialization gate in three workers");
 need(traces.filter(x=>x.text.includes("complete original normal process/EOF/cleanup")).length===3,"three parent stopped-process rejections");
 need(O.scope.underlying_process_receipt_bodies_not_yet_reviewed===true&&O.scope.environment_key_mismatch_not_determined===true,"retained observation explicitly leaves receipt mismatch unknown");
 function def(s,n){const a=s.split("\n"),i=a.findIndex(x=>x.startsWith("def "+n+"("));need(i>=0,"full function start "+n);let j=i+1;while(j<a.length&&!/^(?:def |class |if __name__)/.test(a[j]))j++;return a.slice(i,j).join("\n");}
 function has(s,t,n){need(s.includes(t),n);}
 function ordered(s,ts,n){let q=-1;for(const t of ts){const i=s.indexOf(t,q+1);need(i>q,n+" / "+t.slice(0,50));q=i;}}
 const begin=def(raw.private_reference,"begin"),finish=def(raw.private_reference,"finish"),read=def(raw.private_reference,"read"),actual=def(raw.custody,"actual_process"),identity=def(raw.custody,"identity"),record=def(raw.custody,"record_reference"),environment=def(raw.process_common,"environment"),checkProcess=def(raw.process_common,"check_process");
 const expression='receipt["actual_process"]==actual and actual==dict(initial,environment=dict(initial["environment"],**ENVIRONMENT_UPDATES))';
 has(begin,expression,"exact unchanged two-conjunct full process identity assertion");
 has(raw.private_reference,'ENVIRONMENT_UPDATES={"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}',"only four explicit initialization values");
 ordered(begin,["initial=custody.actual_process(script)",'initial["environment"]==custody.BASE_ENVIRONMENT',"os.environ.update(ENVIRONMENT_UPDATES)","capture=custody.begin_torch_capture(folder)","fixed=runpy.run_path(","sys.argv=original;custody.finish_torch_capture(capture)",'and all(type(v) is bool and v for v in prov["checks"].values())',"torch.backends.cpu.get_cpu_capability()","receipt=custody.record_reference(env[\"producer\"],folder,torch,prov,False)","actual=custody.actual_process(script)",expression,"wheel=custody.capture_wheel_entities(","C.save(folder/\"binding.json\",binding)"],"reference initialization ordering");
 need(!begin.includes("custody.begin("),"alternate original non-isolated begin is not called");
 has(record,"process = actual_process(Path(sys.argv[0]))","receipt uses restored original script argv0");
 ordered(record,["process = actual_process(Path(sys.argv[0]))","observed == provenance['observed']","receipt = {'schema':","(out/'reference-inputs.json').write_text(","return receipt"],"reference receipt is saved before returning");
 has(actual,"argv=list(sys.orig_argv)","original process uses real orig_argv");
 has(actual,"environment=dict(os.environ) if include_environment else None","original full environment already captured; no added field proposed");
 has(actual,"python=identity(sys.executable),script=identity(script)","original executable and script identities");
 has(identity,"dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))","original file identity exact four fields");
 has(raw.custody,"FLAGS=('isolated','no_site','no_user_site','ignore_environment','dont_write_bytecode','optimize')","six exact original flags");
 has(raw.custody,"BASE_ENVIRONMENT={'PATH':'/bin:/usr/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8'}","original three-key baseline");
 has(read,'actual==dict(initial,environment=dict(initial["environment"],**ENVIRONMENT_UPDATES))',"reader repeats full transition predicate");
 has(finish,'actual==state["binding"]["actual_process"]',"finish repeats full stable process predicate");
 has(environment,'bool(sys.flags.no_site) is (not torch)',"source/native and reference site domains explicit");
 has(raw.supervisor,"env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}","supervisor supplies only original BASE3");
 has(raw.supervisor,"start_new_session=True","real fresh subprocess session");
 has(raw.supervisor,"termination_method='exact-PID-starttime-and-pidfd-signals'","original exact process cleanup retained");
 has(raw.supervisor,"(directory / 'runner.json').write_text(","original supervisor complete receipt persistence");
 has(raw.training_runner,'populations=("optimizer","linear","cumsum","training")',"optimizer is first training family");
 has(raw.training_runner,'for label in ("a","b","reference"):',"native a is first training process");
 has(raw.training_runner,'[sys.executable,"-I","-S","-B"]',"training native actual no-site argv");
 has(raw.training_runner,'S.execute(argv,process_root,600,cwd=ROOT)',"training native uses exact600 original supervisor");
 const trainingGate=raw.training_runner.slice(raw.training_runner.indexOf('                C.need(receipt["started"] is True'),raw.training_runner.indexOf('                for channel in ("stdout","stderr"):',raw.training_runner.indexOf('                C.need(receipt["started"] is True')));
 need(trainingGate.includes('"whole original strict process tree "+population+"/"+label)'),"complete exact step47 strict gate extracted");
 for(const text of ['receipt["exit_code"]==0','receipt["stdout_EOF"] is True','receipt["stderr_EOF"] is True','not receipt["forced_cleanup"]','not receipt.get("timed_out")','not receipt.get("execution_error")','not receipt["cleanup_errors"]','not receipt["running_descendants_after_cleanup"]','not receipt["terminated_process_groups"]'])has(trainingGate,text,"training gate retains "+text);
 const callerRows=[];
 for(const [name,step]of [["sub12",54],["sub18",55],["mse20",56]]){
  const r=raw[name+"_runner"],w=raw[name+"_worker"];
  has(r,'for label in ("reference","a","b"):',name+" starts reference before either native");
  has(r,'[str(a.reference_python),"-I","-B"]',name+" reference has real site-enabled isolated argv");
  has(r,'[sys.executable,"-I","-S","-B"]',name+" native remains no-site");
  has(r,'M["supervisor"].execute(argv,directory,timeout,cwd=C.ROOT)',name+" uses original full supervisor");
  has(r,'C.check_process(env,directory,receipt,argv,timeout,C.ROOT)',name+" full process verification retained");
  ordered(w,['reference=modules["private_reference"].begin(env,out,Path(__file__))','backend=B.TorchBackend(torch)','def persist(',name==="mse20"?'modules["observer"].observe(':'modules["sub"].observe('],name+" numerical loop follows successful begin");
  has(w,'backend=reference=None;primary=None;reference_finish_entered=False',name+" reference state assigned only after successful begin");
  has(w,'if reference is not None and not reference_finish_entered:',name+" no fictitious successful binding on failed begin");
  callerRows.push({step,runner:PINS[name+"_runner"],worker:PINS[name+"_worker"],first_backend:"reference",reference_flags:["-I","-B"],native_flags:["-I","-S","-B"],numeric_observe_reached_in_this_failed_reference:false,evidence_kind:"observed traceback plus unchanged source ordering"});
 }
 for(const s of ['saved["exit_code"]==0','saved["stdout_EOF"] is True','saved["stderr_EOF"] is True','not saved["forced_cleanup"]','not saved.get("timed_out")','not saved.get("execution_error")','not saved.get("error")','saved["cleanup_errors"]==[]','saved["running_descendants_after_cleanup"]==[]','saved["terminated_process_groups"]==[]'])has(checkProcess,s,"shared process gate retains "+s);
 const w=raw.workflow;
 for(const path of [".native-active",".frontend"]){has(w,"path: "+path,"actual current checkout "+path);}
 need((w.match(/ref: \$\{\{ github.sha \}\}/g)||[]).length===2,"both current source roots use actual same head");
 for(const t of ['--repository "$GITHUB_WORKSPACE/.native-active"','--reference-python "$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12"'])has(w,t,"actual CLI context "+t);
 has(raw.sub_common,'return dict(producer=ROOT,inputs=inputs',"Sub12 producer is immutable frontend ROOT");
 has(raw.sub_common,'sys.modules["common"]=sys.modules[__name__]',"original private helper gets explicit caller adapter");
 has(raw.sub_common,'private_reference explicitly imports its C adapter',"caller adapter binding is explicit in original source");
 has(raw.sub_common,'len(raw)<=1<<24',"original save member cap16MiB");
 need(!raw.oracle.includes("os.environ"),"no direct os.environ access in pinned oracle source; imports still unreviewed for effects");
 has(raw.oracle,"if __name__ == '__main__':\n    main()","runpy custom name does not execute standalone270");
 need(op.unsafe_integer_lexemes.length===0&&cp.unsafe_integer_lexemes.length===0&&mp.unsafe_integer_lexemes.length===0,"all parsed visible-evidence integers exact safe values; quoted originals unchanged");
 return {
  schema:"heptatorch.original-combined-process-identity-source-diagnostic.v1",
  status:"STATIC_CONTRACT_AND_RETAINED_TRACEBACK_DIAGNOSIS_ONLY",
  fixed_run:{run:O.run,job:O.job,head:O.head,tree:"910e2e0c1085f76f3f922fd57d1c28e54b491277",workflow_path:O.workflow_path},
  source_origin:{fixed_tree_paths_verified_during_authoring:15,content_identities_replayed_here:true,live_Git_metadata_replayed_here:false},
  retained_evidence:{capture:PINS.capture,terminal_manifest:PINS.terminal_manifest,root_visible_observation:PINS.visible_observation,terminal_identity:M.whole_identity,whole_terminal_rebuilt_by_this_small_entry:false,traceback_excerpt_bodies:traces.filter(x=>!x.text.includes('File "<stdin>"')),unreviewed_failure_step66:true},
  step47:{observed_error:"whole original strict process tree optimizer/a",phase:"first native process in original optimizer family",argv_flags:["-I","-S","-B"],timeout_seconds:600,cwd:"same-head .frontend",native_repository_argument:"same-head .native-active",reference_label_not_reached_by_original_order:true,receipt_predicate_failed:true,which_predicate_failed:null,complete_receipt_body_read:false,child_numeric_progress_not_determined:true,not_attributed_to_steps54_56_reference_initialization:true,complete_strict_gate_source:trainingGate},
  steps54_55_56:{callers:callerRows,observed_error:"complete process identity and only explicit environment updates",failed_conjunction:expression,receipt_equals_second_actual:null,second_actual_equals_expected:null,mismatching_field_or_environment_key:null,previous_checks_source_order_implication:["initial cwd/BASE3/six flags passed","original11 provenance checks passed","AVX2 and single-thread predicates passed","record_reference returned after its strict source/metadata checks and receipt write"],these_implications_do_not_replace_original_receipt_readback:true,original_identity_fields:["schema","name","pid","ppid","argv","cwd","python","script","flags","python_runtime","platform","environment"],original_file_identity_fields:["path","bytes","sha256","mode"],initial_environment:{PATH:"/bin:/usr/bin",LANG:"C.UTF-8",LC_ALL:"C.UTF-8"},explicit_updates:{ATEN_CPU_CAPABILITY:"avx2",OMP_NUM_THREADS:"1",MKL_NUM_THREADS:"1",OPENBLAS_NUM_THREADS:"1"},expected_environment_key_count:7,source_persistence_order:{written_before_failed_gate:"private-reference-custody/reference-inputs.json",binding_writer_after_failed_gate:"private-reference-custody/binding.json",initial_and_second_actual_not_independently_saved_before_gate:true,installed_wheel_capture_after_failed_gate:true},actual_files_absence_not_claimed_without_readback:true},
  complete_relevant_functions:{private_begin:begin,private_finish:finish,private_stopped_reader:read,custody_identity:identity,custody_actual_process:actual,custody_record_reference:record,caller_environment:environment,caller_process_reader:checkProcess},
  recommendation:{production_code_changed:false,deterministic_environment_repair_justified:false,next_source_only_candidate:"Persist the four identity values already computed at the same original failure boundary: initial, receipt.actual_process, second actual, and the exact original expected expression; keep the original complete assertion unchanged.",no_new_environment_sampling:true,no_environment_key_whitelist_expansion:true,no_normalization_or_field_dropping:true,no_step47_change:true,step47_required_existing_evidence:["original135/processes/optimizer/a/runner.json","original135/processes/optimizer/a/process.json","original135/processes/optimizer/a/runner.stdout","original135/processes/optimizer/a/runner.stderr","original135/optimizer/a/report.json if actually produced"],reference_required_existing_evidence:["each original reference process intent/runner/complete-return/complete-failure when retained","private-reference-custody/reference-inputs.json","initial and second actual only if a complete original record actually exists; never reconstruct them from expected values"]},
  scope:{strict_code_identity_review:true,actual_process_receipt_or_numeric_payload_review:false,no_new_GET_of_Actions_logs_or_artifacts:true,no_native_or_Python_execution:true,no_new_case_or_protocol_or_memory_population:true,no_environment_key_cause_claim:true,no_numeric_or_whole_PyTorch_qualification:true,no_refs_or_workflow_changes:true,prior_smoke_and_gzip_patch_authorship_disclosed:true},
  original_programs:whole,
  accounting:{checks:checks.length,whole_files:whole.length,whole_bytes:whole.reduce((s,p)=>s+p.bytes,0)},
  checks
 };
}
