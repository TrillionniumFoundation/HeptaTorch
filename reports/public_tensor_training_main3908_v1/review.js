"use strict";
async function reviewUnifiedTraining3960(I,U,G,readWhole,onCapture){
 const checks=[],reads=[],raws=new Map(),unique=new Map();
 const need=(v,label,detail=null)=>{checks.push({label,passed:!!v,detail,scope:"SOURCE_ONLY"});if(!v)throw Error("unified training SOURCE: "+label);};
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const equal=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const pair=p=>({bytes:p.bytes,sha256:p.sha256});
 const text=p=>{const raw=raws.get(p.path);need(typeof raw==="string","whole SOURCE available "+p.path);need(equal(id(raw),{blob_sha:p.blob_sha,...pair(p)}),"complete SOURCE identity "+p.path);return raw;};
 const json=p=>JSON.parse(text(p));
 const P="tools/public_tensor_training_main3908_v1",T="tests/public_tensor_training_main3908_v1";
 function methods(s){
   const lines=s.split("\n"),out=[],count={};let cls=null;
   for(let i=0;i<lines.length;i++){
    const c=/^class ([A-Za-z_]\w*)\b/.exec(lines[i]);if(c)cls=c[1];else if(/^\S/.test(lines[i]))cls=null;
    const m=/^    def ([A-Za-z_]\w*)\(/.exec(lines[i]);if(!m||!cls)continue;
    let j=i+1;for(;j<lines.length;j++)if(/^(?:class |def |    def |    @)/.test(lines[j]))break;
    const stem=cls+"."+m[1],n=count[stem]=(count[stem]||0)+1;
    out.push({key:stem+"#"+n,body:lines.slice(i,j).join("\n")});
   }return out;
 }
 function contains(raw,terms,label){for(const s of terms)need(raw.includes(s),label+": "+s);}
 function parseParts(pin,schema){
   const manifest=json(pin);need(manifest.schema===schema&&manifest.encoding==="ordered-utf8-concatenation"&&manifest.logical_whole_blob_created===false,"complete bounded SOURCE part schema "+pin.path);
   let raw="",offset=0;for(let n=0;n<manifest.parts.length;n++){const p=manifest.parts[n];need(p.ordinal===n&&p.offset===offset&&p.bytes>0&&p.bytes<=600000,"ordered complete SOURCE part "+n);const part=text(p);raw+=part;offset+=p.bytes;}
   need(equal(id(raw),manifest.whole),"whole reconstructed SOURCE identity without aggregate GET "+pin.path);
   return {manifest,value:JSON.parse(raw)};
 }
 function exactBody(row,key){const r=row[key];need(typeof r.complete_utf8==="string"&&equal(id(r.complete_utf8),{blob_sha:r.blob_sha,...pair(r)}),"full "+key+" body "+row.label);return r.complete_utf8;}
 function inverse(row){
   let raw=exactBody(row,"before");const before=raw,after=exactBody(row,"after");
   row.complete_edits.forEach((e,n)=>{need((e.ordinal===undefined||e.ordinal===n)&&Number.isSafeInteger(e.offset)&&e.offset>=0&&raw.slice(e.offset,e.offset+e.before.length)===e.before,"forward coordinate "+row.label+"/"+n);raw=raw.slice(0,e.offset)+e.after+raw.slice(e.offset+e.before.length);});
   need(raw===after,"whole forward "+row.label);
   for(const e of [...row.complete_edits].reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"reverse coordinate "+row.label+"/"+e.offset);raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}
   need(raw===before,"whole reverse "+row.label);
   if(row.current)need(raws.get(row.path)===after,"current full afterimage "+row.path);
   return {label:row.label,path:row.path,before:id(before),after:id(after),edits:row.complete_edits.length,whole_forward:true,whole_inverse:true};
 }
 let report;
 try{
  need(I.schema==="heptatorch.training-unified.complete-finite-review-input.v1"&&I.scope==="SOURCE_ONLY","fixed finite SOURCE input");
  const paths=new Set();for(const p of I.source_inputs){need(!paths.has(p.path)&&p.path&&!p.path.includes("..")&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=800000,"complete unique bounded SOURCE pin "+p.path);paths.add(p.path);if(!unique.has(p.blob_sha))unique.set(p.blob_sha,p);}
  const ordered=[...unique.values()];
  for(let start=0;start<ordered.length;start+=4){
   const batch=ordered.slice(start,start+4),settled=await Promise.allSettled(batch.map(p=>readWhole(p)));
   for(let n=0;n<batch.length;n++){const p=batch[n],v=settled[n];need(v.status==="fulfilled","whole read returned "+p.path);need(typeof v.value==="string"&&equal(id(v.value),{blob_sha:p.blob_sha,...pair(p)}),"whole readback identity "+p.path);reads.push({ordinal:reads.length,pin:p,complete:true});unique.set(p.blob_sha,v.value);}
  }
  for(const p of I.source_inputs)raws.set(p.path,unique.get(p.blob_sha));
  const C=json(I.public_contract),A=json(I.activation_contract),M=json(I.interface),N=json(A.dependencies.native_template);

  need(equal(C.candidate_source,I.expected.source)&&equal(M.source,I.expected.source)&&equal(N.candidate_source,I.expected.source),"one exact3960 source across public/native interfaces");
  need(equal(C.source_population,I.expected.counts)&&equal(M.counts,I.expected.counts)&&equal(M.qualification_probe_counts,I.expected.probe_counts),"distinct complete main and Owner-probe populations");
  need(C.source_population.core_functions===3960&&C.source_population.native_definitions===3988&&C.source_population.external_calls===31812&&M.qualification_probe_counts.external_calls===31819,"new3960/3988/64 graph, no old image census");
  need(equal(C.packing_strategy,M.packing_strategy)&&equal(N.packing_strategy,M.packing_strategy)&&N.packing_limits.functions===256&&N.packing_limits.blocks===2560&&N.packing_limits.instructions===8192,"new complete whole-function packing");
  need(C.immutable_bounds.strict_external_calls===32768&&C.immutable_bounds.objects===64&&C.immutable_bounds.stack_bytes===8388608&&C.immutable_bounds.image_bytes===16777216,"original strict native limits unchanged");
  need(C.native_execution_enabled===false&&C.actual_native_qualification===null&&C.actual_Torch_qualification===null&&C.full_training_qualified===false&&C.full_Optimizer_qualified===false&&C.old_image_qualification_transferred===false,"SOURCE package cannot grant public or image qualification");
  need(N.native_execution_enabled===false&&N.actual_source_qualification===null&&N.actual_native_image===null&&N.native_qualification===null,"exact Aux SOURCE native template unchanged");
  const prod=Object.fromEntries(I.production_paths.map(p=>[p,raws.get(p)]));need(Object.keys(prod).length===64&&Object.values(prod).every(r=>typeof r==="string"),"all64 complete new production files");
  for(const [path,p]of Object.entries(C.production_files))need(prod[path]===text({path,...p}),"contract exact production "+path);
  for(const [path,p]of Object.entries(C.basis_files))need(raws.get(path)===text({path,...p}),"complete inherited dependency "+path);
  need(Object.keys(C.installed_package).length===23,"one complete23-file public installation");
  for(const [name,p]of Object.entries(C.installed_package))need(p.path===P+"/package/"+name&&prod[p.path]===text(p),"installed identity "+name);
  const spec=json(C.installed_package["heptatorch/profiles/training-source-spec.json"]),pending=json(C.installed_package["heptatorch/profiles/training-runtime.json"]);
  need(equal(spec.new_population,{...M.counts,probe_all_calls:M.qualification_probe_counts.all_calls,probe_external_calls:M.qualification_probe_counts.external_calls})&&equal(spec.source,M.source)&&equal(spec.packing_strategy,M.packing_strategy)&&spec.native_image===null&&spec.source_only===true&&pending.activation===null&&pending.native===null,"SOURCE-only same-image install descriptor");
  need(text(C.installed_package["heptatorch/profiles/training-native-source-contract.json"])===text(A.dependencies.native_template),"immutable installed native template equals canonical SOURCE");
  const L=parseParts(I.public_ledger,"heptatorch.training-unified.complete-source-derivation-parts.v1"),AL=parseParts(I.auto_ledger,"heptatorch.training-unified.complete-automatic-source-parts.v1");
  const derivations=L.value.rows.map(inverse),automatic=AL.value.rows.map(inverse);
  need(derivations.length===14&&derivations.reduce((n,r)=>n+r.edits,0)===42,"all14 public derivations and42 edits");
  need(automatic.length===9&&automatic.reduce((n,r)=>n+r.edits,0)===130,"all9 activation derivations and130 edits");
  for(const row of L.value.unchanged_complete_files)need(text({path:row.path,...row.whole_before_and_after})===prod[row.path],"whole unchanged inherited file "+row.path);
  const runtimeRow=L.value.rows.find(r=>r.label==="complete F64 Runtime to same-image training Runtime"),before=methods(runtimeRow.before.complete_utf8),after=methods(runtimeRow.after.complete_utf8);
  need(before.length===154&&after.length===158,"154 parent methods,158 current; lexical census, actual AST gate mandatory");
  const b=new Map(before.map(r=>[r.key,r.body])),a=new Map(after.map(r=>[r.key,r.body]));
  const added=["Tensor.clone#1","Runtime._clone#1","Tensor.cumsum#1","Runtime._cumsum#1"],changed=["Tensor.__init__#1","Tensor.retain_grad#1","Runtime._retain_grad#1","Runtime._matmul#1","Runtime._sum#1","Runtime._as_strided#1","Runtime._view#1","Runtime._load#1"];
  need(equal(after.filter(r=>b.has(r.key)).map(r=>r.key),before.map(r=>r.key))&&equal(after.filter(r=>!b.has(r.key)).map(r=>r.key).sort(),added.sort()),"ordered original methods and exactly four added");
  before.forEach(r=>need(changed.includes(r.key)?a.get(r.key)!==r.body:a.get(r.key)===r.body,"complete original class body "+r.key));
  const bridge=L.value.rows.find(r=>r.label==="typed optimizer bridge same Owner exact3960 admission");
  need(equal(methods(bridge.before.complete_utf8),methods(bridge.after.complete_utf8)),"every original typed Backend class method unchanged");
  const clone=a.get("Runtime._clone#1");
  contains(clone,['self._metadata_locked(value)','self._metadata_locked(result)','[(18, value._handle)]','source_after == before','after["storage"] != before["storage"]','after["version_handle"] != before["version_handle"]','after["version"] == 0','after["storage_offset"] == 0','after["storage_numel"] == after["numel"]','non-contiguous preserve_format is not qualified','primary.add_note('],"complete native18 layout/ownership/cleanup boundary");
  need(!clone.includes("numpy")&&!clone.includes("math."),"clone has no Python tensor numerical backend");

  const run=prod[T+"/run.py"],worker=prod[T+"/worker.py"],reader=prod[T+"/readback.py"],observe=prod[T+"/observe.py"],cases=prod[T+"/training_cases.py"],backend=prod[T+"/backends.py"];
  need(equal(C.population_order,["optimizer","linear","cumsum","training"]),"exact family order");
  for(const name of C.population_order)need(equal(C.populations[name].names,I.expected.populations[name])&&C.populations[name].count===I.expected.populations[name].length,"complete names "+name);
  need(equal(C.population_order.map(p=>C.populations[p].count),[30,70,30,5])&&C.actual_gate.supervised_processes===12&&C.actual_gate.exact_comparisons===270&&C.actual_gate.family_process_isolation===true,"all135 cases,270 comparisons,twelve fresh processes");
  contains(run,['for population in populations:','for label in ("a","b","reference"):','"--population",population','S.execute(argv','H.supervise(S','whole population result is physically confirmed before its successor','len(report["processes"])==12','count==270'],"fresh family process ordering");
  contains(worker,['a.population','B.NativeBackend','B.TorchBackend'],"one fresh backend per worker");
  contains(reader,['len(report["cases"])==len(report["case_outputs"])==len(expected)','[row["id"] for row in report["cases"]]==expected','C.whole(path,fact["identity"])[1]==fact','all seven physical readback fields','complete durable case progression without hidden continuation'],"strict saved reference/native census");
  contains(observe,['receipt = persist(ordinal,name,value)','COMPLETE_CASE_SAVED','C.whole(receipt["path"],receipt["identity"])[1] == receipt','expected[ordinal] == name'],"full save before next case");
  contains(cases,['default_call("configure", "float32")','default_call("restore", policy["before"])','finally:','primary.add_note('],"per-case scalar dtype primary/restoration policy");
  contains(backend,['[(60080,codes[dtype])]','[(60081,)]','self.torch.set_default_dtype('],"real native and Torch default dtype commands");
  need(!run.includes('inputs.read(C.relative(a.repository.resolve(strict=True),native_pin["path"]),native_pin)')&&run.includes('template_contract=template'),"activated canonical contract uses exact three-field admission");
  const checker=prod[T+"/check_source.py"];
  need(checker.includes("changed_units=58,whole_unchanged_units=6),")&&checker.includes('interface["qualification_probe_counts"]==dict(core_functions=3960,')&&!checker.includes("whole_unchanged_units=6,probe_all_calls"),"main and probe census separately strict");
  const history=json(I.census_history);need(history.old_equality===false&&history.actual_Python===false&&history.actual_native===false&&history.whole_inverse===true,"original SOURCE census error and correction preserved");
  need(checker.includes('source["new_population"]==dict(interface["counts"],')&&checker.includes('probe_all_calls=interface["qualification_probe_counts"]["all_calls"]')&&checker.includes('probe_external_calls=interface["qualification_probe_counts"]["external_calls"]'),"exact complete main-plus-probe source descriptor join");
  const join=json(I.source_join_correction),failed=json(I.source_join_failure);
  inverse({...join,label:"SOURCE census join correction",path:T+"/check_source.py",current:true});
  need(failed.status==="FAIL_COMPLETE_FINITE_SOURCE_REVIEW"&&failed.error.message.includes("SOURCE-only same-image install descriptor")&&join.failure_classification==="AUTHOR_FOUND_SOURCE_CONSUMER_FIELD_JOIN_MISMATCH"&&join.actual_CPython===false,"complete original join failure retained without actual claim");
  const cp=json(I.peer_cumsum_correction);
  inverse({label:"independent cumsum postcondition repair",path:P+"/package/heptatorch/tensors.py",current:true,before:cp.before,after:cp.suggested_after,complete_edits:[cp.edit]});
  need(cp.edit.before.replace('_need(fact["shape"]','self._postcondition(fact["shape"]')===cp.edit.after&&a.get("Runtime._cumsum#1")===cp.edit.after.trimEnd()+"\n","only cumsum relation uses original failure recorder");
  need(a.get("Runtime._record_postcondition_failure#1").includes("self._broken = True")&&a.get("Runtime._record_postcondition_failure#1").includes("self._save_failure("),"unchanged Runtime original poison and complete failure journal");
  const fixCascade=json(I.complete_final_fix_cascade);fixCascade.rows.forEach(inverse);
  need(fixCascade.public_collector_bytes_unchanged===true&&fixCascade.actual_Python===false&&fixCascade.actual_native===false,"complete final pin cascade remains SOURCE only");
  need(equal(C.typed_policy,{SGD_parameter_dtypes:[0],AdamW_parameter_dtypes:[0,4],moment_dtype:"parameter",scalar_step_dtypes:[0,4],cast_opcode:60018,import_opcode:60202,Python_tensor_arithmetic:false}),"all typed optimizer policies retained");
  need(C.pinned_Torch_source_tag==="v2.15.0"&&equal(C.pinned_Torch_source_files.map(r=>r.path),["torch/optim/optimizer.py","torch/optim/sgd.py","torch/optim/adam.py","torch/optim/adamw.py"]),"same complete official Torch2.15 sources");
  for(const p of Object.values(A.local_inputs))text(p);for(const p of Object.values(A.dependencies))text(p);
  need(A.schema==="heptatorch.training-unified.same-run-activation-contract.v1"&&A.workflow===I.workflow.path&&A.source_kind==="training3960joint"&&equal(A.source,C.candidate_source)&&A.native_image===null&&A.native_qualification_granted===false,"exact automatic activation boundary");
  need(equal(A.activation_changes,["native_execution_enabled","actual_source_qualification","status"])&&A.original_source_steps===3&&A.original_source_minutes===15&&A.original_native_steps===42&&A.original_native_minutes===360,"only three ephemeral fields and original step/time bounds");
  const common=text(A.local_inputs["common.py"]),ar=text(A.local_inputs["reports.py"]),activate=text(A.local_inputs["activate.py"]),controls=text(A.local_inputs["controls.py"]);
  contains(common,['ctx["run_attempt"]','ctx["commit"]','EXACT_OFFICIAL_RUN_ATTEMPT_HEAD_WORKFLOW','COMPLETE_SINGLE_PAGE_FIXED_JOB_POPULATION','NATIVE_HAS_NOT_RUN_BEFORE_ADMISSION','ONLY_THREE_ACTIVATION_FIELDS','COMPLETE_ACTIVATION_INVERSE'],"complete official context and immutable IO");
  contains(ar,['checker.validate_contract(source)','COMPLETE_NEW_PACKING_INVERSES_ABI_SSA_TYPED_CALLS_AND_ORIGINAL_DFS','B.source_admission(candidate','value.get("full_training_qualified") is False','value.get("family_process_isolation") is True','seven physical fields and absolute repository prefix; all content fields exact'],"complete same-run report and original source predicates");
  contains(activate,['os.replace(temporary, target)','PACKAGE_SOURCE_TEMPLATE_REMAINS_UNCHANGED','native_qualification_granted','OPTIMIZER_NATIVE_CONTRACT_SHA256','verify_original_official'],"only ephemeral activation before new build");
  contains(controls,['def historical_reference_controls(','def reference_controls(','"family_process_isolation": True','"actual_HTTP_requests": 0','for population in order:','reader.saved_cases(','ctx["source_kind"] == "training3960joint"'],"offline controls retain full historical reproducer");
  const exporterRow=AL.value.rows.find(r=>r.label==="one exact SOURCE transport whitelist addition");
  need(exporterRow.complete_edits.length===1&&exporterRow.after.complete_utf8.includes('"training3960joint": ("hia-public-training3960-native.yml", "hia-training3960-source")'),"one exact transport workflow/artifact addition");
  need(text(A.dependencies.exporter_controls)===raws.get("tools/ci/source_receipts_v3/controls.py"),"whole original offline transport controls unchanged");

  const wg=text(A.local_inputs["workflow.js"]),derive=new Function(wg+";return deriveUnifiedTrainingAutomaticWorkflow;")();
  const wf=derive(text(I.workflow_parent),I.workflow_parent,I.workflow_input,U,G);
  need(wf.after.complete_utf8===text(I.workflow)&&wf.original_dtype_steps_whole_unchanged===32&&wf.max_run_characters===20886&&wf.complete_run_scalar_census.every(r=>r.characters<=21000),"whole workflow regeneration,32 unchanged steps and eachrun<=21000");
  need(equal(wf.populations,{source:3,native:42,source_receipts:5,source_admission:5}),"complete SOURCE/export/admission/native interface");
  const install=prod[P+"/install.py"],toolchain=prod[P+"/toolchain.py"],admit=prod[P+"/package/heptatorch/_training_admit.py"];
  contains(install,['set(installed)==set(spec["installed_package"])','PASS_TRAINING_UNIFIED_INSTALLATION_NEW_IMAGE_ADMITTED_UNEXECUTED','template_contract='],"same-image complete installation");
  contains(toolchain,['SESSION_LABELS','RUNTIME_LABELS','427','12','4','6','main3908_unified_training_native_v1'],"original toolchain dimensions and exact image-specific common");
  contains(admit,['3988','31812','44405','130','82','8388608','32768'],"complete new-image actual ELF/stack/process admission mandatory");
  const signatures={};for(const path of I.production_paths)signatures[path]=id(raws.get(path));
  report={schema:"heptatorch.training-unified.complete-finite-SOURCE-review.v1",status:"PASS_COMPLETE_FINITE_SOURCE_ONLY",source:I.expected.source,
   complete_checks:checks,checks:checks.length,complete_reads:reads,source_role_count:I.source_inputs.length,unique_source_reads:reads.length,
   complete_production:signatures,complete_public_derivations:derivations,complete_automatic_derivations:automatic,
   complete_runtime_method_names:after.map(r=>r.key),complete_population_names:I.expected.populations,
   workflow:{identity:id(wf.after.complete_utf8),complete_checks:wf.complete_checks,complete_run_scalar_census:wf.complete_run_scalar_census,populations:wf.populations,original32_steps_unchanged:true},
   family_isolation:json(I.family_isolation),execution_scope:{actual_CPython:false,actual_native:false,actual_Torch:false,actual_HTTP:false,refs_written:false,
      generated_CPython_boundary_models:20,generated_CPython_reader_models:27,generated_CPython_activation_controls:true,
      actual_CPython_controls_executed_here:false,all_native_and_reference_qualification_pending:true}};
  if(onCapture)await onCapture(JSON.stringify(report)+"\n");
  return report;
 }catch(error){report={schema:"heptatorch.training-unified.complete-finite-SOURCE-review.v1",status:"FAIL_COMPLETE_FINITE_SOURCE_REVIEW",complete_checks:checks,complete_reads:reads,error:{name:error.name,message:error.message,stack:error.stack},actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};if(onCapture)await onCapture(JSON.stringify(report)+"\n");throw error;}
}
