async function reviewAggregateParseCascade(IO,H,inputPin){
 "use strict";
 let checks=0;const reads=[],X={};
 function need(v,m){checks++;if(!v)throw Error("Aggregate cascade: "+m);}
 const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const clone=v=>JSON.parse(JSON.stringify(v));
 const encode=v=>JSON.stringify(v,null,2)+"\n";
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 async function read(pin,role){need(pin&&typeof pin.path==="string"&&/^[a-f0-9]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[a-f0-9]{64}$/.test(pin.sha256),"complete pin "+role);const raw=await IO.read(pin);need(typeof raw==="string"&&same(H.identity(raw),id(pin)),"whole three identities "+role);reads.push({role,pin});return raw;}
 const RI=JSON.parse(await read(inputPin,"review input"));
 need(RI.schema==="heptatorch.aggregate-parse.cascade-review.input.v1"&&Object.keys(RI.roles).length===28,"exact 28 small roles");
 for(const [role,row]of Object.entries(RI.roles)){need(same(id(row.pin),id(row.physical)),"logical/physical identity "+role);X[role]={pin:row.pin,raw:await read(row.physical,role)};}
 const value=role=>JSON.parse(X[role].raw);
 for(const [role,row]of Object.entries(X))if(row.pin.path.endsWith(".json"))need(encode(value(role))===row.raw,"whole encoded JSON "+role);
 const oldMI=value("oldMI"),oldQI=value("oldQI"),oldWI=value("oldWI"),MI=value("newMI"),QI=value("newQI"),WI=value("newWI"),BI=value("batchI"),oldBI=value("oldBatchI"),SI=value("sourceI");
 const MD=value("MD"),QD=value("QD"),WD=value("WD");
 const defs=raw=>{const a=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)];return Object.fromEntries(a.map((v,i)=>[v[1],raw.slice(v.index,i+1<a.length?a[i+1].index:raw.length)]));};
 function program(beforeRole,afterRole,edits,count){
  const before=X[beforeRole].raw,after=X[afterRole].raw;let forward=before,reverse=after;
  for(const e of edits){need(e.before!==e.after&&forward.split(e.before).length===2,"unique full program literal");forward=forward.replace(e.before,e.after);}
  for(const e of edits.slice().reverse()){need(reverse.split(e.after).length===2,"unique inverse program literal");reverse=reverse.replace(e.after,e.before);}
  need(forward===after&&reverse===before,"complete source forward/inverse");
  const old=defs(before),next=defs(after);need(Object.keys(old).length===count&&same(Object.keys(old),Object.keys(next)),"complete definition domain");
  return Object.keys(old).map(name=>{need(old[name]===next[name],"whole unchanged function "+name);return {name,identity:H.identity(old[name])};});
 }
 function fields(beforeRole,afterRole,edits,expected){
  const before=value(beforeRole),after=value(afterRole),forward=clone(before),reverse=clone(after);
  need(same(Object.keys(before).sort(),Object.keys(after).sort())&&edits.length===expected,"complete input field domain");
  const keys=[];
  for(const e of edits){need(JSON.stringify(forward[e.key])===JSON.stringify(e.before)&&JSON.stringify(e.before)!==JSON.stringify(e.after),"entire field preimage and ordered value");forward[e.key]=clone(e.after);keys.push(e.key);}
  for(const e of edits.slice().reverse()){need(JSON.stringify(reverse[e.key])===JSON.stringify(e.after),"entire inverse field");reverse[e.key]=clone(e.before);}
  need(encode(forward)===X[afterRole].raw&&encode(reverse)===X[beforeRole].raw,"complete JSON byte forward/inverse");
  need(new Set(keys).size===keys.length,"unique changed fields");return keys;
 }
 const functions={M:program("oldM","newM",MD.complete_program_literal_edits,13),Q:program("oldQ","newQ",QD.complete_program_literal_edits,17),workflow:program("oldW","newW",WD.complete_program_literal_edits.workflow,15),preflight:program("oldPF","newPF",WD.complete_program_literal_edits.preflight,8)};
 need(MD.complete_program_literal_edits.length===1&&QD.complete_program_literal_edits.length===5&&WD.complete_program_literal_edits.workflow.length===3&&WD.complete_program_literal_edits.preflight.length===3,"one/five/three/three fixed routing edits");
 const fieldKeys={M:fields("oldMI","newMI",MD.whole_input_field_edits,4),Q:fields("oldQI","newQI",QD.whole_input_field_edits,7),outer:fields("oldWI","newWI",WD.whole_input_field_edits,4)};
 for(const [role,doc,pi,ii]of [["M",MD,"newM","newMI"],["Q",QD,"newQ","newQI"],["outer",WD,"newW","newWI"]]){
  need(same(doc.after.program,X[pi].pin)&&same(doc.after.input,X[ii].pin),"exact D after roles "+role);
  need(doc.boundaries.whole_runtime_body_read===false&&doc.boundaries.actual_time_fit===false&&!doc.boundaries.SOURCE_or_native_executed,"finite D scope "+role);
 }
 need(same(WD.after.preflight,X.newPF.pin),"exact PF role");
 let cq=X.oldQComposer.raw;for(const e of WD.authoring_complete_literal_edits){need(cq.split(e.before).length===2,"whole authoring literal");cq=cq.replace(e.before,e.after);}need(cq===X.QComposer.raw,"complete Q authoring succession");
 const makeM=Function(X.MComposer.raw+";return composeAggregateParseMaterializer;")();
 const m=makeM({oldM:X.oldM,oldMI:X.oldMI,batch:X.batch,batchI:X.batchI,helper:X.helper,originalMI:X.originalMI},H);
 need(m.program.raw===X.newM.raw&&m.input.raw===X.newMI.raw,"complete M+MI reconstructed");
 const makeQ=Function(X.QComposer.raw+";return composeAggregateParseQOuter;")();
 const q=makeQ({oldQ:X.oldQ,oldQI:X.oldQI,oldW:X.oldW,oldPF:X.oldPF,oldWI:X.oldWI,oldM:X.oldM,oldMI:X.oldMI,newM:X.newM,newMI:X.newMI,batch:X.batch,batchI:X.batchI,helper:X.helper,sourceI:X.sourceI,donorQI:X.donorQI,donorWI:X.donorWI},H);
 for(const [key,role]of [["Q","newQ"],["QI","newQI"],["W","newW"],["PF","newPF"],["WI","newWI"]])need(q[key].raw===X[role].raw,"complete Q/outer derived output "+key);
 need(same(m.input.runtime_changes,MD.runtime_delta)&&same(q.QI.runtime_changes,QD.runtime_delta)&&same(q.WI.runtime_changes,WD.runtime_delta),"whole path additions/retirements/replacements");
 function roster(doc,expected){
  need(doc.file_count===doc.files.length&&same([doc.file_count,doc.python_count,doc.full_file_bytes],expected),"actual descriptor census");
  const paths=doc.files.map(p=>p.path);need(same(paths,paths.slice().sort())&&new Set(paths).size===paths.length,"complete sorted unique paths");
  let bytes=0,py=0;for(const p of doc.files){need(same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"complete runtime descriptor");bytes+=p.bytes;if(p.path.endsWith(".py"))py++;}
  need(bytes===doc.full_file_bytes&&py===doc.python_count,"full sizes/Python count");return doc.files.filter(p=>p.bytes===0);
 }
 const empty={M:roster(MI,RI.expected.M),Q:roster(QI,RI.expected.Q),outer:roster(WI,RI.expected.outer)};
 need(same(empty.M,oldMI.files.filter(p=>p.bytes===0))&&same(empty.Q,oldQI.files.filter(p=>p.bytes===0))&&same(empty.outer,oldWI.files.filter(p=>p.bytes===0)),"all original empty files retained");
 need(same(BI.stage_rows,oldBI.stage_rows)&&BI.stage_rows.length===9&&BI.process_seconds===oldBI.process_seconds&&BI.process_seconds===600,"complete nine stages and process cap");
 need(same(BI.base_conv,oldBI.base_conv)&&same(BI.original14_limits,oldBI.original14_limits)&&same(BI.qualification,oldBI.qualification),"whole original base/limits/qualification");
 need(X.batch.raw.includes("CAP_SECONDS = 600\n")&&X.batch.raw.includes('READ_STATUS = "PASS_COMPLETE_STOPPED_NINE_SOURCE_STAGES"')&&X.batch.raw.includes('PARSE_REUSE = '+JSON.stringify(X.helper.pin)),"actual complete batch cap/read/helper binding");
 need(same(MI.batch,{program:X.batch.pin,input:X.batchI.pin})&&same(MI.program,X.newM.pin),"M actual new Batch+self");
 need(same(QI.materializer,X.newM.pin)&&same(QI.materializer_input,X.newMI.pin)&&same(QI.source_batch_program,X.batch.pin)&&same(QI.source_batch_input,X.batchI.pin),"Q actual M/Batch");
 need(same(WI.programs.cold,X.newQ.pin)&&same(WI.programs.workflow,X.newW.pin)&&same(WI.programs.preflight,X.newPF.pin)&&same(WI.inputs.cold,X.newQI.pin),"outer actual Q/PF/self");
 for(const [next,previous]of [[MI,oldMI],[QI,oldQI],[WI,oldWI]])need(same(next.retained_files,previous.retained_files)&&next.retained_files.length===68,"whole original68 retained");
 need(same(MI.final_source,oldMI.final_source)&&same(MI.original_object_input,oldMI.original_object_input)&&same(MI.source82_before,oldMI.source82_before)&&same(MI.source82_after,oldMI.source82_after)&&same(MI.client14,oldMI.client14),"SOURCE/O/all82/all14 untouched");
 need(same(MI.final_source.input,X.sourceI.pin)&&same(MI.source82_before,SI.source82)&&same(MI.client14,SI.client14)&&same(MI.final_census,{functions:4397,blocks:44504,instructions:207471,units:64,external_calls:24068}),"actual fixed4397 SOURCE");
 need(Object.keys(MI.original14_limits).length===14&&same(MI.original14_limits,oldMI.original14_limits)&&same(QI.limits,oldQI.limits)&&same(MI.original14_limits,QI.limits),"all original fourteen limits");
 need(same(QI.budget,oldQI.budget)&&same(WI.budget,oldWI.budget)&&same(QI.budget,WI.budget),"entire original Q/outer budget");
 const B=QI.budget;
 need(B.phase_count===16&&B.run_phase_cap_sum_seconds===10500&&B.new_run_process_envelope_seconds===11524&&B.independent_complete_reader_seconds===600&&B.new_combined_parent_envelope_seconds===12424,"all original phase/run/read/controller caps");
 need(B.builder_seconds_each===330&&B.tool_seconds_each===120&&B.job_minutes===249&&B.total_step_minutes===247&&B.outer_shell_timeout_seconds===12514&&B.outer_shell_kill_after_seconds===30&&B.execution_step_margin_seconds===236&&same(B.step_minutes,[10,10,1,5,211,5,5]),"all original cold/tool/step/job caps");
 for(const key of ["emission_roles","priority_roles","required_success_whole_roles","actual_context","post_capture","component_derivation","retained_files","qualification","build_scope","source_provider","source_runtime"])need(JSON.stringify(WI[key])===JSON.stringify(oldWI[key]),"whole original outer contract "+key);
 need(same([WI.emission_roles.length,WI.priority_roles.length,WI.required_success_whole_roles.length],[536,209,25])&&WI.console_bytes===2097152&&X.newWI.pin.bytes<1048576,"whole role/console/WI gates");
 need(same(QI.unchanged_original_objects,oldQI.unchanged_original_objects)&&same(QI.build_scope,oldQI.build_scope),"whole object equality domain and cold scope");
 need(MI.source_profile===RI.expected.source_profile&&SI.profile===RI.expected.source_profile,"no HIA component selection change");
 for(const [rows,funcs]of [[MD.complete_functions,functions.M],[QD.complete_functions,functions.Q],[WD.complete_functions.workflow,functions.workflow],[WD.complete_functions.preflight,functions.preflight]]){
  need(rows.length===funcs.length,"whole function mapping census");
  for(let i=0;i<rows.length;i++){need(rows[i].name===funcs[i].name,"whole function order");if(rows[i].identity)need(same(rows[i].identity,funcs[i].identity),"whole mapped identity");else need(rows[i].unchanged===true&&same(rows[i].before,funcs[i].identity)&&same(rows[i].after,funcs[i].identity),"whole mapped before/after identity");}
 }
 const unique=new Map(reads.map(r=>[r.pin.blob_sha,r.pin]));
 return {schema:"heptatorch.aggregate-parse.cascade-review.finding.v1",status:"PASS_COMPLETE_SMALL_IDENTITY_CASCADE_ONLY",checks,whole_reads:reads.length,whole_bytes:reads.reduce((n,r)=>n+r.pin.bytes,0),unique_blobs:unique.size,unique_bytes:[...unique.values()].reduce((n,p)=>n+p.bytes,0),input:inputPin,complete_reads:reads,complete_unchanged_functions:functions,whole_input_field_edits:fieldKeys,complete_program_literal_edits:{M:1,Q:5,workflow:3,preflight:3},runtime:{M:RI.expected.M,Q:RI.expected.Q,outer:RI.expected.outer},runtime_deltas:{M:m.input.runtime_changes,Q:q.QI.runtime_changes,outer:q.WI.runtime_changes},empty_files:empty,original_limits:MI.original14_limits,source_census:MI.final_census,whole_budget:B,roles:{all:536,priority:209,required_whole:25,console_bytes:2097152},actual_interfaces:{Batch_bind_slots:5,Batch_run_read_arguments:3,source_stages:9,final_stage_index:8,M_bind_slots:8,M_run_read_arguments:10,whole_function_bodies_unchanged:true,complete_original_Conv_and_final_SOURCE_read_paths_preserved:true,complete_cold_and_independent_read_functions_preserved:true},boundaries:{whole_runtime_bodies_read:false,whole_SOURCE_replayed:false,old_CLOSED_entry_replayed:false,actual_CPython_or_native_run:false,actual_performance_fit:false,fixture_created:false,workflow_created:false,ref_or_Actions_changed:false,BN_NLL_Gather_integrated:false,new_child_helper_semantics_reviewed_here:false}};
}
