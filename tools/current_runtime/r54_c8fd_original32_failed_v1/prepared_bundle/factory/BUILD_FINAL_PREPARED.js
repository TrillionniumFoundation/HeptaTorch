function buildCurrent32FinalPrepared(binding, bindingGit, dependencies) {
 const B=eval("("+load("byteTools")+")")(),E=eval("("+load("pythonStyleJSON")+")");
 const need=(x,m)=>{if(!x)throw Error(m);},cp=x=>JSON.parse(JSON.stringify(x));
 const pin=s=>B.pin(s),ident=r=>({bytes:r.bytes,sha256:r.sha256}),same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const old=n=>{const raw=load("r54Current32Old:prepared/"+n);need(typeof raw==="string","old prepared "+n);return raw;};
 const draft=n=>{const raw=load("r54Current32DraftFile:"+n);need(typeof raw==="string","draft "+n);return raw;};
 const whole=s=>({...pin(s),whole_utf8:s});
 function replay(x) {
  let s=x.before.whole_utf8;need(same(pin(s),x.before),"inverse before");
  for(const e of x.edits) {
   need(same(pin(s),e.whole_before)&&B.utf8(s).length===s.length,"whole input ASCII");
   const at=s.indexOf(e.before);need(at>=0&&s.indexOf(e.before,at+1)<0&&at===e.offset,"unique exact span");
   s=s.slice(0,at)+e.after+s.slice(at+e.before.length);need(same(pin(s),e.whole_after),"whole forward pin");
  }
  need(s===x.after.whole_utf8&&same(pin(s),x.after),"whole forward endpoint");
  for(const e of [...x.edits].reverse()) {
   need(same(pin(s),e.whole_after)&&s.slice(e.offset,e.offset+e.after.length)===e.after,"whole reverse span");
   s=s.slice(0,e.offset)+e.before+s.slice(e.offset+e.after.length);need(same(pin(s),e.whole_before),"whole reverse pin");
  }
  need(s===x.before.whole_utf8,"whole reverse endpoint");return {before:ident(x.before),after:ident(x.after),edits:x.edits.length,forward:true,reverse:true};
 }
 function from(raw,schema) {return {schema,before:whole(raw),after:whole(raw),edits:[]};}
 function step(x,label,f,t) {
  let s=x.after.whole_utf8;need(f&&f!==t&&s.indexOf(f)>=0&&s.indexOf(f)===s.lastIndexOf(f),"one changed span "+label);
  const at=s.indexOf(f),next=s.slice(0,at)+t+s.slice(at+f.length);
  x.edits.push({label,before:f,after:t,offset:at,whole_before:pin(s),whole_after:pin(next)});x.after=whole(next);return next;
 }
 function append(a,b,schema) {need(a.after.whole_utf8===b.before.whole_utf8,"exact cumulative join");const x={schema,before:cp(a.before),after:cp(b.after),edits:[...cp(a.edits),...cp(b.edits)]};replay(x);return x;}
 function data(beforeRaw,afterValue,fields,schema) {
  const before=JSON.parse(beforeRaw),afterRaw=E(afterValue),restored=cp(afterValue),changes=[];
  for(const field of fields) {
   const parts=field.split("/");let left=before,right=afterValue,rev=restored;
   for(const p of parts.slice(0,-1)){left=left[p];right=right[p];rev=rev[p];}
   const p=parts.at(-1);need(JSON.stringify(left[p])!==JSON.stringify(right[p]),"changed exact metadata field "+field);
   changes.push({path:parts,before:cp(left[p]),after:cp(right[p])});rev[p]=cp(left[p]);
  }
  need(E(restored)===E(before),"closed full metadata inverse");
  return {schema,before:whole(beforeRaw),after:whole(afterRaw),allowed_changes:fields,changes,all_other_fields_unchanged:true,ready:false};
 }
 need(binding&&Object.keys(binding).sort().join(",")==="bytes,path,sha256"&&Number.isInteger(binding.bytes)&&/^[a-f0-9]{64}$/.test(binding.sha256)&&/^[a-f0-9]{40}$/.test(bindingGit),"final exact binder row");
 const H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1";
 const controls=H+"/original32-r54-c8fd-source-v5-controls-v1",out=H+"/original32-r54-c8fd-source-v5-materialization-v1",actual=H+"/original32-r54-c8fd-source-v5-actual-v1";
 need(binding.path.startsWith(H+"/")&&!binding.path.includes("/../"),"fixed final binder location");
 const ex=JSON.parse(draft("WHOLE_EXECUTOR_INVERSE.machine-unbound.json"));replay(ex);
 need(ex.edits.length===6&&ex.before.whole_utf8===old("EXECUTOR.source-v5.py"),"all six published executor edits");
 const exBefore=cp(ex),bindingText=JSON.stringify(ident(binding));
 step(ex,"bind complete genuine current SOURCE and supervised original65 machine","BINDING="+JSON.stringify({bytes:56713,sha256:"c7e14ebde8a22f14ae159d7b09b7fb4598492f55650e6d482f7065b8ee4f9264"}),"BINDING="+bindingText);
 ex.schema="r54.c8fd.original32-executor.whole-current-final-binding.v1";ex.machine_binding_pending=false;ex.ready=false;ex.actual_execution=false;
 const executor=ex.after.whole_utf8;
 const ca=JSON.parse(draft("WHOLE_CALLER_INVERSE.machine-unbound.json"));replay(ca);
 need(ca.edits.length===4&&ca.before.whole_utf8===old("RUN_ORIGINAL32.py"),"all four published caller edits");
 const caBefore=cp(ca);
 step(ca,"whole final executor identity",
 'EXECUTOR=dict(path=str(CONTROLS/"EXECUTOR.source-v5.py"),bytes='+exBefore.after.bytes+',sha256="'+exBefore.after.sha256+'")',
 'EXECUTOR=dict(path=str(CONTROLS/"EXECUTOR.source-v5.py"),bytes='+pin(executor).bytes+',sha256="'+pin(executor).sha256+'")');
 step(ca,"caller requires identical final SOURCE and supervised65 binder",
 'need(X.BINDING==dict(bytes=56713,sha256="c7e14ebde8a22f14ae159d7b09b7fb4598492f55650e6d482f7065b8ee4f9264"),"exact current c8fd binder authority")',
 'need(X.BINDING==dict(bytes='+binding.bytes+',sha256="'+binding.sha256+'"),"exact current c8fd binder authority")');
 ca.schema="r54.c8fd.original32-caller.whole-current-final-binding.v1";ca.machine_binding_pending=false;ca.ready=false;ca.actual_execution=false;
 const caller=ca.after.whole_utf8;
 const exWhole=append(JSON.parse(old("EXECUTOR.source-v5.WHOLE_INVERSE.json")),ex,"r54.c8fd.original32-executor.cumulative-whole-inverse.v1");
 const caWhole=append(JSON.parse(old("CALLER_HELPER_WHOLE_INVERSE.json")),ca,"r54.c8fd.original32-caller.original-helper-cumulative-whole-inverse.v1");
 const eq=JSON.parse(old("UNBOUND_REQUEST.source-v5.json"));eq.binding=cp(binding);
 const eqRaw=E(eq),eqI=data(old("UNBOUND_REQUEST.source-v5.json"),eq,["binding"],"r54.c8fd.original32-executor-request.complete-binding-inverse.v1");
 const oldEqWhole=JSON.parse(old("UNBOUND_REQUEST.source-v5.WHOLE_INVERSE.json"));
 const eqWhole=data(oldEqWhole.before.whole_utf8,eq,["binding"],"r54.c8fd.original32-executor-request.original-v4-whole-inverse.v1");
 const cq=JSON.parse(old("CALLER_UNBOUND_REQUEST.json"));cq.driver={path:controls+"/RUN_ORIGINAL32.py",...pin(caller)};cq.output=actual;
 const cqRaw=E(cq),cqI=data(old("CALLER_UNBOUND_REQUEST.json"),cq,["driver","output"],"r54.c8fd.original32-caller-request.complete-binding-inverse.v1");
 const files={
 "EXECUTOR.source-v5.py":executor,
 "EXECUTOR_INCREMENTAL_INVERSE.json":E(ex),
 "EXECUTOR.source-v5.WHOLE_INVERSE.json":E(exWhole),
 "UNBOUND_REQUEST.source-v5.json":eqRaw,
 "EXECUTOR_REQUEST_INCREMENTAL_INVERSE.json":E(eqI),
 "UNBOUND_REQUEST.source-v5.WHOLE_INVERSE.json":E(eqWhole),
 "ORIGINAL_PLAN.json":old("ORIGINAL_PLAN.json"),
 "RUN_ORIGINAL32.py":caller,
 "CALLER_INCREMENTAL_INVERSE.json":E(ca),
 "CALLER_HELPER_WHOLE_INVERSE.json":E(caWhole),
 "CALLER_UNBOUND_REQUEST.json":cqRaw,
 "CALLER_REQUEST_INCREMENTAL_INVERSE.json":E(cqI)
 };
 const inlineNames=Object.keys(JSON.parse(old("MATERIALIZE_REQUEST.json")).files).sort();
 const expected=Object.fromEntries(inlineNames.map(n=>[n,pin(files[n])]));
 const oldMat=old("MATERIALIZE.py"),mat=from(oldMat,"r54.c8fd.original32-materializer.whole-current-binding-inverse.v1");
 step(mat,"fresh current isolated controls and materialization roots",
 'controls==root/"original32-source-v5-index-schema-controls-v1"and out==root/"original32-source-v5-index-schema-materialization-v1"',
 'controls==root/"original32-r54-c8fd-source-v5-controls-v1"and out==root/"original32-r54-c8fd-source-v5-materialization-v1"');
 const mapStart=mat.after.whole_utf8.indexOf("expected="),mapEnd=mat.after.whole_utf8.indexOf('\nneed(type(q["files"])',mapStart);
 need(mapStart>=0&&mapEnd>mapStart,"whole fixed eight asset manifest");
 step(mat,"all eight whole current controls and derivations",mat.after.whole_utf8.slice(mapStart,mapEnd),"expected="+E(expected).trimEnd());
 step(mat,"all published original executor edits and final binding", 'ir["edits"]==1 and ir["before"]','ir["edits"]=='+exWhole.edits.length+' and ir["before"]');
 step(mat,"all original caller-helper edits and final binding",'cr["edits"]==2 and cr["before"]','cr["edits"]=='+caWhole.edits.length+' and cr["before"]');
 const oldBindingPath=JSON.parse(old("UNBOUND_REQUEST.source-v5.json")).binding.path;
 step(mat,"exact final supervised65 SOURCE binder filename",'"'+oldBindingPath.slice(H.length+1)+'"','"'+binding.path.slice(H.length+1)+'"');
 files["MATERIALIZE.py"]=mat.after.whole_utf8;files["MATERIALIZE_INCREMENTAL_INVERSE.json"]=E(mat);
 const mq=JSON.parse(old("MATERIALIZE_REQUEST.json"));mq.binding=cp(binding);mq.controls=controls;mq.output=out;
 mq.files=Object.fromEntries(inlineNames.map(n=>[n,{...pin(files[n]),utf8:files[n]}]));
 files["MATERIALIZE_REQUEST.json"]=E(mq);
 files["MATERIALIZE_REQUEST_INCREMENTAL_INVERSE.json"]=E(data(old("MATERIALIZE_REQUEST.json"),mq,["binding","controls","output","files"],"r54.c8fd.original32-materialize-request.complete-inverse.v1"));
 const ml=JSON.parse(old("MATERIALIZE_LAUNCH.json"));ml.args[4]=files["MATERIALIZE.py"];ml.stdin=files["MATERIALIZE_REQUEST.json"];ml.idempotency_key="r54-c8fd-original32-materialize-1";
 files["MATERIALIZE_LAUNCH.json"]=E(ml);
 files["MATERIALIZE_LAUNCH_INCREMENTAL_INVERSE.json"]=E(data(old("MATERIALIZE_LAUNCH.json"),ml,["args/4","stdin","idempotency_key"],"r54.c8fd.original32-materialize-launch.complete-inverse.v1"));
 const al=JSON.parse(old("PREPARED_ACTUAL_LAUNCH.json"));al.request_template=cq;al.process_start.args[3]=cq.driver.path;al.process_start.stdin=cqRaw;al.process_start.idempotency_key="r54-c8fd-original32-actual-1";
 files["PREPARED_ACTUAL_LAUNCH.json"]=E(al);
 files["PREPARED_ACTUAL_LAUNCH_INCREMENTAL_INVERSE.json"]=E(data(old("PREPARED_ACTUAL_LAUNCH.json"),al,["request_template","process_start/args/3","process_start/stdin","process_start/idempotency_key"],"r54.c8fd.original32-prepared-actual-launch.complete-inverse.v1"));
 const reviewed=[];for(const n of Object.keys(files).filter(n=>n.includes("INVERSE"))){const v=JSON.parse(files[n]);reviewed.push({name:n,...(v.edits?replay(v):{before:ident(v.before),after:ident(v.after),fields:v.allowed_changes,forward:true,reverse:true})});}
 const originalExecutor=old("EXECUTOR.source-v5.py"),originalCaller=old("RUN_ORIGINAL32.py");
 const region=(s,a,b)=>{need(s.indexOf(a)>=0&&s.indexOf(a)===s.lastIndexOf(a)&&s.indexOf(b,s.indexOf(a))>s.indexOf(a),"unique preserved region");return s.slice(s.indexOf(a),s.indexOf(b,s.indexOf(a)));};
 const stages=region(executor,"STAGES={","\ndef prepare_case")+"\n";
 need(stages===region(originalExecutor,"STAGES={","\ndef prepare_case")+"\n","all STAGES verbatim");
 const reader=region(caller,"def stable_read(r):","\ndef alarm_handler")+"\n";
 need(reader===region(originalCaller,"def stable_read(r):","\ndef alarm_handler")+"\n","whole nine-field stable reader");
 for(const [a,b]of [["class NoEffects:","\ndef directory_state"],["class Graph:","\nclass Variant:"],["def frame_chain():","\ndef error_record"],[' elif number==25:',' elif number==26:'],[' elif number==29:',' elif number==31:'],[' elif number==31:',' elif number==32:']])need(region(executor,a,b)===region(originalExecutor,a,b),"whole preserved executor "+a);
 need(caller.slice(0,2131)===originalCaller.slice(0,2131)&&files["MATERIALIZE.py"].slice(0,2131)===caller.slice(0,2131),"entire original common helper prefix");
 const finalRows=Object.fromEntries(Object.entries(files).map(([n,s])=>[n,pin(s)]));
 const review={schema:"r54.c8fd.original32-final-preparation-static-review.v1",status:"PASS_WHOLE_STATIC_PREPARATION_ACTUAL_ORIGINAL32_NOT_EXECUTED",binding:{...binding,git_blob:bindingGit},dependencies:cp(dependencies),controls_directory:controls,materialization_directory:out,actual_output_namespace:actual,complete_replayed_inverse_rows:reviewed,all8_inline_asset_pins_match:true,controls:finalRows,original_plan:pin(files["ORIGINAL_PLAN.json"]),original32_ids:Array.from({length:32},(_,i)=>i+1),original_stage_table_unchanged:pin(stages),stable_reader_whole_unchanged:pin(reader),unchanged_original_executor_regions:["NoEffects","Graph","frame_chain","case25","case29","case30","case31"],other_source_changes:load("r54Current32DraftFile:PRESERVATION.machine-unbound.json")?JSON.parse(load("r54Current32DraftFile:PRESERVATION.machine-unbound.json")):null,current_machine_late_control_review:load("r54Current32LateMachineReview"),helper_prefix_whole_unchanged_bytes:2131,materialization_resource:mq.resource,separate_actual_verification_resource:cq.resource,source_record_resources_unchanged:{timeout_seconds:180,memory_max_bytes:2147483648},Python_AST_executed:false,host_process_started:false,original32_executed:false,repository_ref_changed:false,two_templates_and_launch_unbound:true,ready:false,full_SOURCE_admission:null,full3043_qualification:null,full_PyTorch_qualification:null};
 files["PREPARATION_REVIEW.json"]=E(review);
 files["README.md"]="# Current c8fd SOURCE and supervised65: original32 prepared controls\n\nThis delivery prepares the complete original 32 controls for the current c8fd SOURCE and genuinely supervised original65 machine endpoint. It does not start the binder, SOURCE, compiler, native image or semantic models. The fixed binder is "+binding.path+" ("+binding.bytes+" bytes, SHA-256 "+binding.sha256+").\n\n## Complete preserved controls\n\nThe original 9,232-byte plan, all 32 IDs and ordering, all original STAGES text, NoEffects, Graph dependency rebinding, frame_chain, late-input controls and the complete 1,377-byte nine-field stable reader remain unchanged. The previously reviewed six executor edits retain the exact current runner identity and only two complete current refusal messages. Case14 injects the same complete canonical bytes at a distinct path, preventing a no-op mutation. The final change adds only the exact current binder identity. Caller changes remain fixed identities and isolated paths.\n\nThe executor incremental inverse contains "+ex.edits.length+" complete edits; its cumulative original inverse contains "+exWhole.edits.length+". The caller incremental inverse contains "+ca.edits.length+" complete edits; its cumulative original helper inverse contains "+caWhole.edits.length+". Every inverse includes complete before/after source, exact offsets and intermediate pins. All eleven source/metadata inverse records were replayed in both directions. The materializer retains both AST checks, six complete JSON documents, strict create-only writes, eight final whole reads and the two unbound refusals. The original shared 2,131-byte helper prefix is unchanged.\n\n## Exact machine interaction\n\nCase29 still targets an actual original object in the supervised cold build directory during replay_complete_machine. Case30 still mutates the complete recorded stack-path proof only after the real replay has returned its proof dictionary and namespace.R.units_decoded is 64. The actual readonly module and all seven of its whole inverse edits were reviewed. These static observations do not claim a fresh readonly binder or original32 execution.\n\n## Locations and budgets\n\n- Controls: "+controls+"\n- Materialization: "+out+"\n- First actual output: "+actual+"\n\nMaterialization retains 15 CPU / 30 alarm / 35 outer seconds / 512 MiB. Original32 retains 900 CPU / 1200 alarm / 1210 outer seconds / 2 GiB. SOURCE receipts retain 180 seconds / 2 GiB. Both request templates and the prepared actual launch are ready:false. The genuine current contract and historical SOURCE receipt must be explicitly bound before execution; no old result is relabeled as current. Previous output directories remain intact. No main reference is modified.\n";
 need(Object.keys(files).length===22,"exact original prepared file population");
 need(JSON.parse(files["MATERIALIZE_LAUNCH.json"]).stdin===files["MATERIALIZE_REQUEST.json"]&&JSON.parse(files["MATERIALIZE_LAUNCH.json"]).args[4]===files["MATERIALIZE.py"],"entire actual materialize launch binding");
 need(same(pin(files["ORIGINAL_PLAN.json"]),{bytes:9232,sha256:"996651898285fd39e67dadff9c217264e8bcc3871ec969c7a5f453b3add9561b"})&&same(pin(reader),{bytes:1377,sha256:"6bf1f205a5980d9e76492fbc30d077602a41ea9720c2becade836a93be05fd6d"})&&same(pin(stages),{bytes:2386,sha256:"7980576e056fd567ebbc0e41d526bb2f68cc615d62a334d447878c4de9a5a8d0"}),"complete frozen plan/reader/stages");
 return {files,review,controls,materialization:out,actual,binding,inline_names:inlineNames,materialize_launch:ml,original32_draft_checkpoint:{executor:ident(exBefore.after),caller:ident(caBefore.after)},materialize_inverse:mat,whole_inverse_counts:{executor:ex.edits.length,executor_cumulative:exWhole.edits.length,caller:ca.edits.length,caller_cumulative:caWhole.edits.length,materializer:mat.edits.length}};
}