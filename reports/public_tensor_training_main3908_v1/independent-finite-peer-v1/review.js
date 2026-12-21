"use strict";
function createUnifiedTrainingFinitePeer(U){
 if(!U||typeof U.identity!=="function")throw Error("whole UTF8 triple identity helper required");
 const same=(a,b)=>!!a&&!!b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const pair=(a,b)=>!!a&&!!b&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function review(F,B){
  const checks=[],bindings=[],inverse_rows=[],sections=[];
  function need(ok,label){checks.push({ordinal:checks.length,label,passed:!!ok});if(!ok){const e=Error(label);e.complete_source_review_failure={checks,bindings,inverse_rows,sections};throw e;}}
  function whole(p,label){need(p&&typeof p.blob_sha==="string"&&typeof B[p.blob_sha]==="string","complete body available: "+label);const raw=B[p.blob_sha];need(same(U.identity(raw),p),"whole three-field identity: "+label);bindings.push({label,pin:{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}});return raw;}
  const I=JSON.parse(whole(F.author_input,"final author input")),R=JSON.parse(whole(F.production_roster,"final production roster"));
  const source=new Map();for(const p of I.source_inputs){need(!source.has(p.path),"unique source path: "+p.path);source.set(p.path,p);}
  const current=new Map();need(I.scope==="SOURCE_ONLY"&&I.production_paths.length===64&&R.paths.length===64&&R.files===64,"fixed 64-file SOURCE-only package");
  for(let i=0;i<64;i++){const row=R.paths[i],p=source.get(row.path);need(row.path===I.production_paths[i],"fixed production order "+i);need(row.before===null&&same(row.after,p),"new path and exact declared source "+i);current.set(row.path,whole(row.after,row.path));}
  const P="tools/public_tensor_training_main3908_v1/",T="tests/public_tensor_training_main3908_v1/";
  const raw=p=>{need(current.has(p),"complete current production path "+p);return current.get(p);};
  const obj=p=>JSON.parse(raw(p));
  function bind(p,label){need(p&&source.has(p.path)&&same(p,source.get(p.path)),"exact source-input pin: "+label);if(current.has(p.path))need(same(U.identity(current.get(p.path)),p),"exact current bytes: "+label);}
  function reconstruct(pin,label){
   const index=JSON.parse(whole(pin,label+" index"));need(index.scope==="SOURCE_ONLY"&&index.logical_whole_blob_created===false&&index.encoding==="ordered-utf8-concatenation"||index.scope==="SOURCE_ONLY"&&index.logical_whole_blob_created===false&&!index.encoding,"bounded physical-only ledger "+label);
   let result="",offset=0;for(let i=0;i<index.parts.length;i++){const p=index.parts[i];need(p.ordinal===i&&p.offset===offset&&p.bytes<=600000,"ordered bounded part "+label+" "+i);const r=whole(p,label+" part "+i);result+=r;offset+=p.bytes;}
   need(offset===index.whole.bytes&&same(U.identity(result),index.whole),"complete reconstructed ledger "+label);
   const value=JSON.parse(result);need(value.rows.length===index.rows&&value.rows.reduce((n,r)=>n+r.complete_edits.length,0)===index.complete_edits,"complete ledger row/edit census "+label);
   return{index,value};
  }
  function inverse(row,label){
   need(typeof row.before.complete_utf8==="string"&&typeof row.after.complete_utf8==="string","complete before/after bodies "+label);
   need(same(U.identity(row.before.complete_utf8),row.before)&&same(U.identity(row.after.complete_utf8),row.after),"whole before/after identities "+label);
   let x=row.before.complete_utf8;for(let i=0;i<row.complete_edits.length;i++){const e=row.complete_edits[i];need(e.ordinal===i&&Number.isSafeInteger(e.offset)&&e.offset>=0&&x.slice(e.offset,e.offset+e.before.length)===e.before,"forward coordinate "+label+" "+i);x=x.slice(0,e.offset)+e.after+x.slice(e.offset+e.before.length);}
   need(x===row.after.complete_utf8,"complete forward result "+label);
   for(let i=row.complete_edits.length-1;i>=0;i--){const e=row.complete_edits[i];need(x.slice(e.offset,e.offset+e.after.length)===e.after,"inverse coordinate "+label+" "+i);x=x.slice(0,e.offset)+e.before+x.slice(e.offset+e.after.length);}
   need(x===row.before.complete_utf8,"complete reverse result "+label);
   if(row.current)need(current.get(row.path)===row.after.complete_utf8,"current full afterimage "+label);
   inverse_rows.push({label,path:row.path,before:U.identity(row.before.complete_utf8),after:U.identity(row.after.complete_utf8),edits:row.complete_edits.length,forward_equal:true,reverse_equal:true});
  }
  const L=reconstruct(I.public_ledger,"public"),Aledger=reconstruct(I.auto_ledger,"automatic");
  need(L.index.rows===14&&L.index.complete_edits===42&&Aledger.index.rows===9&&Aledger.index.complete_edits===130,"final 23 complete derivations / 172 edits");
  for(const [name,data]of [["public",L.value],["automatic",Aledger.value]]){for(const row of data.rows)inverse(row,name+":"+row.path);for(const row of data.unchanged_complete_files){need(current.has(row.path)&&same(U.identity(current.get(row.path)),row.whole_before_and_after),"unchanged complete original: "+row.path);}}
  const fix=JSON.parse(whole(I.source_join_correction,"whole SOURCE join correction"));
  inverse({...fix,path:T+"check_source.py",current:true},"SOURCE main8 plus probe2 join");
  need(fix.complete_edits.length===1,"one exact SOURCE census correction");
  const cascade=JSON.parse(whole(I.complete_final_fix_cascade,"whole final metadata cascade"));
  need(cascade.rows.length===3&&cascade.peer_suggestion_applied_exactly===true,"exact three metadata rows and accepted peer repair");
  for(const row of cascade.rows)inverse(row,"final metadata:"+row.path);
  const finding=JSON.parse(whole(I.peer_cumsum_correction,"original full cumsum finding"));
  need(raw(P+"package/heptatorch/tensors.py")===finding.suggested_after.complete_utf8,"final Runtime is exact independently proposed afterimage");
  need(finding.exact_forward_reverse===true||finding.exact_forward_reverse.forward===true,"original cumsum finding preserves exact inverse");
  const failed=whole(I.source_join_failure,"complete original author join failure");
  need(failed.length>0,"original SOURCE failure retained, not native execution");


  const C=obj(P+"contract.json"),A=obj(P+"activation/contract.json"),S=obj(P+"package/heptatorch/profiles/training-source-spec.json"),N=obj(P+"package/heptatorch/profiles/training-native-source-contract.json"),X=obj(P+"basis/unified-source-native-interface.json"),pending=obj(P+"package/heptatorch/profiles/training-runtime.json");
  need(pair(C.candidate_source,I.expected.source)&&pair(S.source,I.expected.source)&&pair(N.candidate_source,I.expected.source)&&pair(X.source,I.expected.source),"single exact new aggregate across all four contracts");
  need(Object.keys(S.new_population).length===10&&Object.keys(X.counts).length===8,"complete main8 plus explicit probe2 census");
  for(const[k,v]of Object.entries(I.expected.counts))need(C.source_population[k]===v&&X.counts[k]===v&&S.new_population[k]===v,"whole main census "+k);
  need(S.new_population.probe_all_calls===44413&&S.new_population.probe_external_calls===31819&&X.qualification_probe_counts.all_calls===44413&&X.qualification_probe_counts.external_calls===31819,"both exact probe counts");
  need(N.strict_external_call_limit===32768&&N.packing_limits.functions===256&&N.packing_limits.blocks===2560&&N.packing_limits.instructions===8192,"new strategy preserves real compiler/relocation limits");
  need(S.native_image===null&&S.source_only===true&&N.native_execution_enabled===false&&N.actual_native_image===null&&N.actual_source_qualification===null,"SOURCE and native template remain inactive");
  need(pending.activation===null&&pending.native===null&&pair(pending.spec,source.get(P+"package/heptatorch/profiles/training-source-spec.json")),"pending Runtime profile is not admission");
  for(const k of ["actual_native_qualified","actual_Module_Torch_qualified","actual_Optimizer_Torch_qualified","full_Optimizer_qualified","full_Module_qualified","full_training_qualified","old_image_qualification_transferred"])need(C[k]===false,"qualification is explicitly false: "+k);
  need(S.old_image_qualification_transferred===false&&N.qualification.old_image_qualification_transferred===false&&A.native_qualification_granted===false,"no old-image qualification transfer");
  need(eq(A.activation_changes,["native_execution_enabled","actual_source_qualification","status"])&&eq(C.activation.native_contract_only_activation_fields,A.activation_changes),"only three ephemeral native activation fields");
  bind(C.runtime_source,"Runtime");bind(C.complete_lowlevel_interface,"lowlevel interface");bind(C.native_template,"immutable native template");
  need(same(C.native_contract,C.native_template)&&!Object.hasOwn(C.production_files,C.native_contract.path)&&!Object.hasOwn(C.basis_files,C.native_contract.path),"activated root contract excluded from frozen current SOURCE maps");
  for(const map of [C.production_files,C.basis_files])for(const[path,p]of Object.entries(map)){need(p.path===undefined||path===p.path,"key/path "+path);bind({...p,path},path);}
  need(Object.keys(C.installed_package).length===23,"complete 23 installed files");
  for(const[name,p]of Object.entries(C.installed_package)){need(p.path===P+"package/"+name,"installed relative path "+name);bind(p,"installed "+name);}
  for(const[name,p]of Object.entries(S.helper_sources))need(pair(p.identity,source.get(P+"package/heptatorch/"+p.path)),"whole same Runtime helper "+name);
  need(Object.keys(S.optimizer_sources).length===11,"one eleven-source optimizer");
  for(const[name,p]of Object.entries(S.optimizer_sources))need(pair(p,source.get(P+"package/heptatorch/"+name)),"same Runtime optimizer "+name);
  for(const map of [A.local_inputs,A.dependencies])for(const[name,p]of Object.entries(map))bind(p,"automatic "+name);
  need(eq(C.population_order,["optimizer","linear","cumsum","training"])&&eq(A.complete_population_order,C.population_order),"four ordered families");
  let cases=0;for(const[k,n]of Object.entries({optimizer:30,linear:70,cumsum:30,training:5})){const r=C.populations[k];need(r.count===n&&r.names.length===n&&eq(r.names,I.expected.populations[k])&&A.complete_population_counts[k]===n,"complete ordered cases "+k);cases+=n;}
  need(cases===135&&C.actual_gate.exact_comparisons===270&&C.actual_gate.supervised_processes===12&&C.actual_gate.native_workers===8&&C.actual_gate.reference_workers===4,"135 per cold / 270 comparisons / twelve fresh family processes");
  need(C.actual_gate.family_process_isolation===true&&C.actual_gate.complete_saved_case_before_next_case===true&&C.actual_gate.strict_stderr===true,"fresh families, complete per-case persistence, strict stderr");
  need(C.actual_gate.lowlevel_prerequisite.two_cold_compiles===130&&C.actual_gate.lowlevel_prerequisite.probe_compiles===2&&C.actual_gate.lowlevel_prerequisite.native_cases===110&&C.actual_gate.lowlevel_prerequisite.Owner_cases===17&&C.actual_gate.lowlevel_prerequisite.exact_reference_comparisons===82,"complete independent lowlevel gates retained");


  function section(path,name,indent=0){
   const s=raw(path),a=s.split("\n"),head=" ".repeat(indent)+"def "+name+"(",k=a.findIndex(x=>x.startsWith(head));
   need(k>=0,"complete selected definition exists "+path+":"+name);let j=k+1;for(;j<a.length;j++)if(a[j].trim()&&!a[j].trimStart().startsWith("#")&&a[j].search(/\S/)<=indent)break;
   const text=a.slice(k,j).join("\n")+"\n";sections.push({path,name,indent,source:source.get(path),definition:U.identity(text),complete_utf8:text});return text;
  }
  function clauses(s,items,label){for(const item of items)need(s.includes(item),"source branch "+label+": "+item);}
  const RP=P+"package/heptatorch/tensors.py",clone=section(RP,"_clone",4),cs=section(RP,"_cumsum",4),post=section(RP,"_postcondition",4),record=section(RP,"_record_postcondition_failure",4),loader=section(RP,"_load",4);
  clauses(clone,["before[\"dtype_code\"] not in (0, 4)","before[\"strides\"] != tuple(reversed(expected))","[(18, value._handle)]","self._postcondition(source_after == before","after[\"storage\"] != before[\"storage\"]","after[\"version_handle\"] != before[\"version_handle\"]","after[\"version\"] == 0","after[\"storage_offset\"] == 0","after[\"storage_numel\"] == after[\"numel\"]","except BaseException as primary:","primary.add_note("],"clone independent ownership and failure preservation");
  clauses(cs,["type(dim) is not int","OverflowError","[(193, 1, 1, value._handle, dim, 0, 0, 0)]","self._postcondition(fact[\"shape\"]","result._cumsum_grad","except BaseException as primary:","primary.add_note("],"corrected cumsum post-success relation");
  need(!cs.includes("_need(fact["),"old cumsum non-poisoning check removed exactly");
  clauses(post,["self._record_postcondition_failure(error","raise error"],"postcondition original exception");
  clauses(record,["self._broken = True","self._errors.append(","rollback_claimed=False","self._save_failure(\"FAIL_NATIVE_REPLY_OR_COMMIT_POSTCONDITION\", error)"],"poison and complete source failure recording");
  clauses(loader,["activation[\"status\"] == \"ADMITTED_UNIFIED3960_LOWLEVEL_TRAINING_UNEXECUTED\"","self._proof = admitter.admit(","self._proof[\"Training_application_qualified\"] is False","self._proof[\"actual_ELF_relocation_rows_per_cold\"] == 31812","canonical_proof =","_identity(canonical_proof) == activation[\"complete_admission\"]","self._session = self._wire.Session("],"Runtime exact independent image admission");
  const inst=section(P+"install.py","install"),admit=section(P+"package/heptatorch/_training_admit.py","admit");
  clauses(inst,["dtype_before=old.finish(ctx)","proof=A.admit(","active[\"activation\"] is None and active[\"native\"] is None","os.replace(temporary,target)","primary.add_note(\"complete installation report persistence also failed:"],"installer old custody/new gate/last init/failure");
  need(inst.indexOf("dtype_before=old.finish(ctx)")<inst.indexOf("proof=A.admit(")&&inst.indexOf("proof=A.admit(")<inst.indexOf("candidates=[]")&&inst.indexOf("installed={}")<inst.indexOf("os.replace(temporary,target)"),"admission before any new installed bytes; init published last");
  const def=section(T+"training_cases.py","scenario");
  clauses(def,["policy[\"before\"] = default_call(\"observe\")","policy[\"configured\"] = default_call(\"configure\", \"float32\")","result = _scenario(B, name)","finally:","policy[\"restored\"] = default_call(\"restore\", policy[\"before\"])","if primary is None:","primary.add_note(\"scalar default restoration also failed:"],"actual default query/configure/restore and secondary failure");
  for(const[path,name,indent]of [[T+"run.py","main",0],[T+"readback.py","bind_scalar_default",0],[T+"readback.py","bind_clone",0],[T+"readback.py","compare_population",0],[P+"activation/common.py","validate_official",0],[P+"activation/common.py","validate_qualification",0],[P+"activation/common.py","active_contract",0],[P+"activation/reports.py","apply_original_native_gate",0],[P+"activation/activate.py","consume",0]])section(path,name,indent);
  const rt=raw(RP),lines=rt.split("\n"),methodGroups=[];
  for(let i=0;i<lines.length;i++){const m=/^class ([A-Za-z_][A-Za-z_0-9]*)/.exec(lines[i]);if(!m)continue;let j=i+1;for(;j<lines.length;j++)if(lines[j].trim()&&!lines[j].startsWith(" ")&&!lines[j].startsWith("#"))break;const names=lines.slice(i+1,j).filter(x=>/^    def /.test(x)).map(x=>/^    def ([^(]+)\(/.exec(x)[1]);methodGroups.push({class:m[1],methods:names,count:names.length});}
  need(eq(methodGroups.map(x=>[x.class,x.count]),[["NativeError",1],["Tensor",53],["Generator",12],["Runtime",92]]),"158 direct methods including NativeError; nested global pairs excluded");
  need(methodGroups.find(x=>x.class==="Tensor").methods.filter(x=>x==="grad").length===2,"getter and setter occurrences both retained");

function scan(s){
 const lines=s.split("\n"),jobs=[];let job=null,inSteps=false,step=null;
 for(let i=0;i<lines.length;i++){
  const line=lines[i];let m=/^  ([a-z_][a-z_0-9]*):$/.exec(line);
  if(m&&i>lines.indexOf("jobs:")){job={name:m[1],steps:[],runs:[]};jobs.push(job);inSteps=false;step=null;}
  if(job&&line==="    steps:"){inSteps=true;continue;}
  if(job&&inSteps&&/^      -(?: |$)/.test(line)){
   step={first_line:i+1,name:line.replace(/^      - name: /,""),lines:[]};job.steps.push(step);
  }
  if(job&&inSteps&&step)step.lines.push(line);
  if(job&&/^        run: \|[+-]?$/.test(line)){
    let j=i+1,body=[];
    for(;j<lines.length;j++){if(lines[j]!==""&&!lines[j].startsWith("          "))break;body.push(lines[j]===""?"":lines[j].slice(10));}
    while(body.length&&body[body.length-1]==="")body.pop();
    const raw=body.join("\n")+"\n";
    job.runs.push({line:i+1,name:step?.name,characters:raw.length,pin:U.identity(raw),complete_run:raw});
  }
 }
 return jobs;
}
  const wf=raw(I.workflow.path),beforeWF=whole(I.workflow_parent,"complete parent workflow"),old=scan(beforeWF),now=scan(wf);
  need(eq(now.map(x=>[x.name,x.steps.length]),[["source",3],["native",42],["source_receipts",5],["source_admission",5]]),"complete actual workflow job/step sequence 3/42/5/5");
  const n=now.find(x=>x.name==="native"),o=old.find(x=>x.name==="native"),retained=[];
  for(const i of [...Array(28).keys(),36,37,38,39]){const a=o.steps[i].lines.join("\n"),b=n.steps[i].lines.join("\n");need(a===b,"complete unchanged original workflow step "+i);retained.push({index:i,name:n.steps[i].name,identity:U.identity(b)});}
  const runs=now.flatMap(x=>x.runs.map(r=>({job:x.name,...r})));need(runs.length===40&&Math.max(...runs.map(x=>x.characters))===20886,"all40 complete run scalars / exact maximum20886");
  for(const r of runs)need(r.characters<=21000,"complete run limit "+r.job+":"+r.line);
  need(wf.includes(I.public_contract.sha256)&&wf.includes(I.activation_contract.sha256),"final public/automatic contract identities actually consumed by workflow");
  const notes=[];
  for(const row of F.manual_review){const complete_sources=row.paths.map(path=>{need(current.has(path),"whole manually reviewed source "+path);return{path,...U.identity(current.get(path))};});notes.push({...row,complete_sources});}
  for(const p of F.native_basis)whole(p,"complete native interface basis "+p.label);
  const family=JSON.parse(whole(I.family_isolation,"complete family isolation derivation"));
  whole(I.census_history,"original complete author method-census correction");
  need(F.reviewer_role==="SOURCE/native template author; independent public frontend reviewer, not public frontend author","honest authorship boundary");
  return{
   schema:"heptatorch.unified3960.public-finite-independent-source-review.v1",
   status:"PASS_FINITE_SOURCE_REVIEW_NO_NATIVE_QUALIFICATION",
   reviewer_role:F.reviewer_role,
   author_input:F.author_input,production_roster:F.production_roster,
   original_cumsum_finding:I.peer_cumsum_correction,
   accepted_cumsum_after:source.get(RP),
   qualifications:{SOURCE_review:true,CPython_executed:false,native_executed:false,Torch_executed:false,old_scope_restarted:false,refs_written:false,HIA_math_requalified:false},
   complete_checks:checks,checks:checks.length,complete_body_bindings:bindings,
   production_paths:I.production_paths,complete_inverse_rows:inverse_rows,
   final_derivations:{public:L.index,automatic:Aledger.index},
   complete_selected_definitions:sections,
   direct_class_method_census:methodGroups,
   manual_code_review:notes,
   workflow:{jobs:now.map(x=>({name:x.name,steps:x.steps.map(s=>({first_line:s.first_line,name:s.name,complete_step:s.lines.join("\n")}))})),original32_complete_steps:retained,complete_run_scalars:runs},
   population:{order:C.population_order,complete_populations:C.populations,processes:12,comparisons:270},
   family_isolation_source:family,
   closed_findings:[{finding:I.peer_cumsum_correction,exact_after:source.get(RP),repair:"only global _need to self._postcondition; complete condition and cleanup preserved",actual_execution_claimed:false},{finding:I.source_join_failure,repair:I.source_join_correction,complete_metadata_cascade:I.complete_final_fix_cascade,actual_execution_claimed:false}],
   limits:{external_strict:32768,main_external:31812,probe_external:31819,functions_per_object:256,blocks_per_object:2560,instructions_per_object:8192,source_contract_unchanged:true},
   remaining_actual_gates:"Exact same-run SOURCE receipts, fresh compiler/session/runtime tools, two-cold own3960 ELF/stack/Owner/reference admission, installation, and complete public270 comparison remain unexecuted by this review."
  };
 }
 return Object.freeze({review});
}
