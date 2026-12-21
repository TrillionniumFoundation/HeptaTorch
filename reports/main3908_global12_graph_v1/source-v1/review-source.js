function reviewGlobalStage12GraphSource(I,R,U,G){
"use strict";
const checks=[],need=(v,label)=>{checks.push({ordinal:checks.length,label,pass:!!v});if(!v)throw Error("Global12 SOURCE: "+label);},pin=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),simple=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
need(I.schema==="heptatorch.main3908.global1071.stage12-graph-fixed-SOURCE-input.v1"&&!I.execution_enabled&&!I.actual819_read,"fixed SOURCE input");
for(const[n,p]of Object.entries(I.complete_sources))need(same(pin(R.sources[n]),simple(p)),"whole source "+n);
for(const[n,p]of Object.entries(I.complete_derivations))need(same(pin(R.derivations[n]),simple(p)),"whole inverse "+n);
need(same(pin(R.first_failure),simple(I.complete_first_control_failure)),"entire first control error");
const s=R.sources,q=JSON.parse(s.production_profile),o=JSON.parse(s.recovery_profile),plan=JSON.parse(s.stage_plan),prior=JSON.parse(s.previous_terminal),pi=JSON.parse(s.previous_input),pg=JSON.parse(s.previous_GO),pending=JSON.parse(s.pending);
need(q.execution_enabled===false&&q.only_stage===12,"separate disabled caller");
const roles={U:"identity",G:"git",UTF8:"utf8",json_types:"json_types",lossless_json:"lossless_json",capture_codec:"capture_codec",capture:"capture",graph:"graph",original_io:"original_io",state:"state",publisher:"publisher",original_loader:"original_loader",caller:"caller",loader:"loader",late_binder:"binder"};
need(Object.keys(q.complete_programs).sort().join(",")===Object.keys(roles).sort().join(","),"exact program set");
for(const[k,n]of Object.entries(roles))need(same(q.complete_programs[k],simple(I.complete_sources[n])),"complete program "+k);
need(same(q.original_limits,o.original_limits)&&same(q.original_state_storage_limits,o.new_storage_limits),"all original data and state limits unchanged");
need(Object.keys(q.original_programs_unchanged).sort().join(",")===Object.keys(o.complete_local_sources).sort().join(","),"all original local sources");
for(const[k,p]of Object.entries(o.complete_local_sources))need(same(q.original_programs_unchanged[k],simple(p)),"unchanged original "+k);
for(const[k,p]of Object.entries(o.complete_transport_dependencies))need(same(simple(p),simple(I.complete_sources[k])),"unchanged transport "+k);
need(plan.stages===301&&plan.complete_stages.length===301,"whole original301 stages");const row=plan.complete_stages[12];
need(row.index===12&&row.phase==="reference"&&row.profile==="f32step16"&&row.first_original_read===82&&row.next_original_read===94,"fixed12 boundary");
need(same(row.complete_original_operations.map(x=>x.file_ordinal),Array.from({length:12},(_,i)=>815+i)),"whole12 exact originals");
for(let i=0;i<12;i++)need(row.complete_original_operations[i].ordinal===82+i&&row.complete_original_operations[i].maximum_original_part_bytes===675000&&row.complete_original_operations[i].whole_file_buffer_allowed===true,"original operation "+i);
need(row.complete_original_operations[2].identity.bytes===13179663&&row.complete_original_operations[3].identity.bytes===13179663&&row.requires_prior_timeout_reaccess===true&&row.original_case_payload_reads===0,"both private snapshots and separate819 permission");
need(prior.status==="PASS_COMPLETE_SEMANTIC_SEGMENT_ONLY"&&prior.stage_index===11&&prior.next_stage_index===12&&prior.logical_complete_originals===82&&prior.next_phase==="reference","real completed stage11");
need(prior.complete_actual_input.blob_sha===I.complete_sources.previous_input.blob_sha&&prior.complete_Root_GO.blob_sha===I.complete_sources.previous_GO.blob_sha&&pg.complete_bare_input.blob_sha===I.complete_sources.previous_input.blob_sha,"prior full input and GO");
need(pi.source_publication===q.original_source_publication&&pi.stage_index===11&&prior.old_scope_status==="FAIL_COMPLETE_GLOBAL_RESULT_STORAGE"&&prior.old_executor_restarted===false,"published predecessor and original failure retained");
need(pending.execute_actual_saved_original_bytes===false&&pending.permit_new_scope_read_of_old_timeout819===false&&pending.caller_source_publication===null,"new input remains pending");
for(const n of ["caller","loader","binder"])need(typeof new Function("return ("+s[n]+");")()==="function","whole syntax "+n);
const required={
caller:["primary.return_present=true;primary.complete_original_return=result;savePrimary();","primary.throw_present=true;primary.complete_original_throw=e;savePrimary();","complete_original_typed_journal:journal.snapshot()","outcome_pending:!r.return_present&&!r.throw_present","key===\"identityCode\"?identitySource","checkPublication(captureProof,request)","checkPublication(postProof,request)","graph.confirmPublication(postDurable,postProof)","journal=null;released=true","final_tail_remote_publication_claimed:false"],
loader:["verify(identityRaw,bootstrap.U","f4052da9c30ab032f11ed01bcba6f736aa319ff8","2f2eb5ae69f6835ae47c2d9e442bf3ce97b134c4","bd99b1b38c8b248e9603256def81f1db52a5b2e9","source_callback_origin","identitySource:identityRaw","prepareOriginal:factory(raws.original_loader)"],
original_controller:["maximum_events:4096","268435456","45000","row.requires_prior_timeout_reaccess&&go.permit_new_scope_read_of_old_timeout819","const result=await dependencies.advance"],
original_engine:["complete-private-before.json","complete-private-after.json","R.reviewProfile(profile","MAX_RESULT=16777216"],
graph:["object_bytes:675000","whole_git_bytes:33554432","original_values_released_only_after_complete_readback_and_commit"],
publisher:["args.expected_sha===P.parent","args.force===false","checkCompleteTreeDelta26","identityCode"]};
for(const[n,parts]of Object.entries(required))for(const part of parts)need(s[n].includes(part),"fixed API "+n+"/"+part);
need(!s.caller.includes("JSON.stringify(")&&!s.caller.includes("C.pack("),"no monolithic new capture packing");
const inverses=[];for(const[n,raw]of Object.entries(R.derivations)){const d=JSON.parse(raw),edits=d.complete_edits||(d.complete_edit?[d.complete_edit]:[]);need(typeof d.before==="string"&&typeof d.after==="string"&&edits.length>0,"full images "+n);let w=d.before;
for(const e of edits){const at=e.character_offset??e.offset;need(w.slice(at,at+e.before.length)===e.before,"forward interval "+n);w=w.slice(0,at)+e.after+w.slice(at+e.before.length);}need(w===d.after,"whole forward "+n);
for(const e of edits.slice().reverse()){const at=e.character_offset??e.offset;need(w.slice(at,at+e.after.length)===e.after,"inverse interval "+n);w=w.slice(0,at)+e.before+w.slice(at+e.after.length);}need(w===d.before,"whole inverse "+n);inverses.push({name:n,edits:edits.length,before:pin(d.before),after:pin(d.after)});}
need(JSON.parse(R.derivations.final_boundaries).after===s.caller&&JSON.parse(R.derivations.control_large).after===s.controls,"final afterimages exact");
const fail=JSON.parse(R.first_failure);need(fail.complete_stack.startsWith("TypeError:")&&fail.message.includes("utf8")&&fail.actual_tools===0&&fail.lost_local_test_environment_after_throw===true,"original unexpected TypeError and honest control-state limit");
const bind=new Function("return ("+s.binder+");")(),params={authorization:"ROOT_REVIEWED_GLOBAL_STAGE12_BOUNDED_GRAPH_V2",explicit_new_scope_819_authorized:true,execution_id:"global12-graph-nonnative-binding",caller_source_publication:"a".repeat(40)},out=bind(pending,params);
need(out.execute_actual_saved_original_bytes===true&&out.permit_new_scope_read_of_old_timeout819===true&&out.previous_terminal.blob_sha===I.complete_sources.previous_terminal.blob_sha,"pure explicit late binder");
for(const[n,p]of [["missing-decision",{...params,authorization:null}],["819-refused",{...params,explicit_new_scope_819_authorized:false}],["missing-publication",{...params,caller_source_publication:null}],["same-pending",{...params,execution_id:pending.execution_id}]]){let no=false;try{bind(pending,p);}catch{no=true;}need(no,"pure binder refuses "+n);}
const ctl=JSON.parse(s.expected_controls);need(ctl.status==="PASS_EXPLICIT_NON_NATIVE_ONLY"&&ctl.checks===78&&ctl.cases===17&&ctl.complete_checks.every(x=>x.pass),"complete author78 finite controls");
need(ctl.actual_original_reads===0&&ctl.original819_GETs===0&&ctl.actual_Git_tool_calls===0&&ctl.actual_ref_writes===0,"NON_NATIVE controls do not promote actual scope");
return{schema:"heptatorch.main3908.global1071.stage12-graph-SOURCE-review.v1",status:"PASS_COMPLETE_BOUNDED_STAGE12_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_inverses:inverses,production_files:6,original_programs_changed:0,complete_stage:row,prior_terminal:simple(I.complete_sources.previous_terminal),actual_original_or819_reads:0,actual_original_loader_Plan_engine_calls:0,actual_GO_START_ref_actions:0,global_qualification:"HOLD"};
}
