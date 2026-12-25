async function reviewParseReuseQOuter(IO,H){
"use strict";
const RI_PIN={"path":"continuation/main64_source_batch_parse_reuse_v1/cascade-authoring-v1/review-input.json","blob_sha":"14c9760ba202b201f3e05cca2abbe1fb3a88d8b9","bytes":7402,"sha256":"663c28d3bebc369a0e0590cb0ddcbbe967e3b6c92ab3fbae441a5d1226168216"};
let checks=0;
const need=(ok,message)=>{checks++;if(!ok)throw new Error(message);};
const canon=x=>Array.isArray(x)?x.map(canon):(x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x);
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const encode=x=>JSON.stringify(x,null,2)+"\n",clone=x=>JSON.parse(JSON.stringify(x));
const complete=new Map(),logical=[];
async function read(p){
 const key=p.blob_sha+":"+p.bytes+":"+p.sha256;logical.push(p);
 if(complete.has(key)){const v=complete.get(key);need(same(H.identity(v.raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"cached whole identity "+p.path);return v.raw;}
 const raw=await IO.read(p);
 need(same(H.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole three-identity input "+p.path);
 complete.set(key,{pin:p,raw});return raw;
}
const riRaw=await read(RI_PIN),RI=JSON.parse(riRaw);
need(RI.schema==="heptatorch.main64.parse-reuse-cold-cascade.review-input.v1","exact review input");
const jobs=[...Object.entries(RI.inputs).map(([k,p])=>["input:"+k,p]),["predecessor-ready",RI.predecessor_ready],["parse-reuse-ready",RI.parse_reuse_ready],["deriver",RI.deriver],...Object.entries(RI.after).map(([k,p])=>["after:"+k,p]),...Object.entries(RI.derivations).map(([k,p])=>["derivation:"+k,p])];
const bodies={};
for(let at=0;at<jobs.length;at+=8){
 const slice=jobs.slice(at,at+8),results=await Promise.allSettled(slice.map(async([key,p])=>({key,p,raw:await read(p)})));
 for(let i=0;i<results.length;i++){need(results[i].status==="fulfilled","complete selected role "+slice[i][0]);const v=results[i].value;bodies[v.key]={pin:v.p,raw:v.raw};}
}
const X=Object.fromEntries(Object.keys(RI.inputs).map(k=>[k,bodies["input:"+k]]));
const P=k=>JSON.parse(X[k].raw),A=k=>bodies["after:"+k],J=k=>JSON.parse(A(k).raw);
const QD=JSON.parse(bodies["derivation:Q"].raw),WD=JSON.parse(bodies["derivation:outer"].raw);
const derived=Function(bodies.deriver.raw+";return composeParseReuseQOuter")()(X,H);
for(const k of ["Q","QI","W","PF","WI"]){need(derived[k].raw===A(k).raw,"complete independently rederived "+k);need(same(derived[k].pin,RI.after[k]),"all rederived identities "+k);}
function defs(raw){const m=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)];return Object.fromEntries(m.map((v,i)=>[v[1],raw.slice(v.index,i+1<m.length?m[i+1].index:raw.length)]));}
function programs(before,after,rows,mapping,count){
 let forward=before,inverse=after;
 for(const row of rows){need(forward.split(row.before).length===2,"one whole before literal "+row.name);forward=forward.replace(row.before,row.after);}
 for(const row of [...rows].reverse()){need(inverse.split(row.after).length===2,"one whole after literal "+row.name);inverse=inverse.replace(row.after,row.before);}
 need(forward===after&&inverse===before,"entire program forward and inverse");
 const a=defs(before),b=defs(after);need(Object.keys(a).length===count&&same(Object.keys(a),Object.keys(b)),"complete function population");
 need(mapping.length===count,"complete function identity table");
 for(const row of mapping){need(a[row.name]===b[row.name],"entire original function "+row.name);need(same(H.identity(a[row.name]),row.before)&&same(row.before,row.after)&&row.unchanged===true,"function identity "+row.name);}
 need(before.slice(before.indexOf("\ndef "))===after.slice(after.indexOf("\ndef ")),"all executable function suffix unchanged");
}
programs(X.oldQ.raw,A("Q").raw,QD.complete_program_literal_edits,QD.complete_original_function_map,17);
programs(X.oldW.raw,A("W").raw,WD.programs[0].complete_literal_edits,WD.programs[0].complete_original_function_map,15);
programs(X.oldPF.raw,A("PF").raw,WD.programs[1].complete_literal_edits,WD.programs[1].complete_original_function_map,8);
need(QD.complete_program_literal_edits.length===5&&WD.programs.every(r=>r.complete_literal_edits.length===3),"only 5 plus3 plus3 header changes");
function input_inverse(beforeRaw,afterRaw,rows,unchanged,n){
 const before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw),forward=clone(before),reverse=clone(after);
 need(rows.length===n&&same(Object.keys(before),Object.keys(after)),"all original input keys and exact changed-field count");
 need(same(unchanged,Object.keys(before).filter(k=>!rows.some(r=>r.key===k))),"complete unchanged-field inventory");
 for(const row of rows){need(same(row.before,before[row.key])&&same(row.after,after[row.key]),"whole before/after field "+row.key);forward[row.key]=clone(row.after);}
 for(const row of [...rows].reverse())reverse[row.key]=clone(row.before);
 for(const key of unchanged)need(same(before[key],after[key]),"unchanged complete field "+key);
 need(encode(forward)===afterRaw&&encode(reverse)===beforeRaw,"complete JSON all bytes forward and inverse");
}
input_inverse(X.oldQI.raw,A("QI").raw,QD.complete_input_top_level_field_edits,QD.unchanged_input_fields,9);
input_inverse(X.oldWI.raw,A("WI").raw,WD.complete_input_top_level_field_edits,WD.unchanged_input_fields,6);
const qi=J("QI"),wi=J("WI"),mi=P("newMI"),oldMI=P("oldMI"),bi=P("batchI"),fi=P("sourceI");
for(const [key,D] of [["Q",QD],["outer",WD]]){
 need(same(D.authoring,RI.deriver),"deriver pin "+key);
 need(same(D.actual_authorities.batch,RI.inputs.batch)&&same(D.actual_authorities.batch_input,RI.inputs.batchI)&&same(D.actual_authorities.helper,RI.inputs.helper),"whole real cache authority "+key);
 need(same(D.actual_authorities.materializer,RI.inputs.newM)&&same(D.actual_authorities.materializer_input,RI.inputs.newMI),"whole real materializer authority "+key);
}
const c=(raw,key)=>{const matches=[...raw.matchAll(new RegExp("^"+key+" = ([^\\n]+)$","gm"))];need(matches.length===1,"single constant "+key);return JSON.parse(matches[0][1]);};
const qRaw=A("Q").raw,wRaw=A("W").raw,pfRaw=A("PF").raw;
for(const [key,value] of Object.entries({MATERIALIZER:RI.inputs.newM,MATERIALIZER_INPUT:RI.inputs.newMI,SOURCE_BATCH:RI.inputs.batch,SOURCE_BATCH_INPUT:RI.inputs.batchI})){need(same(c(qRaw,key),value),"actual Q role "+key);}
for(const [key,role] of [["FINAL_SOURCE_PROGRAM","program"],["FINAL_SOURCE_INPUT","input"],["FINAL_SOURCE_DERIVATION","derivation"],["FINAL_SOURCE_READY","ready"]])need(same(c(qRaw,key),mi.final_source[role]),"unchanged final source "+role);
need(c(qRaw,"PROFILE")==="main64-shared-ua-entry-public-source-v1","same actual shared profile");
need(same(mi.batch,{program:RI.inputs.batch,input:RI.inputs.batchI})&&same(mi.program,RI.inputs.newM),"actual M batch constants and self");
need(same(qi.materializer,RI.inputs.newM)&&same(qi.materializer_input,RI.inputs.newMI)&&same(qi.source_batch_program,RI.inputs.batch)&&same(qi.source_batch_input,RI.inputs.batchI),"whole Q input actual M and B roles");
for(const raw of [wRaw,pfRaw]){need(same(c(raw,"COLD"),RI.after.Q)&&same(c(raw,"COLD_INPUT"),RI.after.QI),"whole caller to actual Q/input");need(c(raw,"SOURCE_PROFILE")===qi.profile,"caller exact profile");}
const mblock=s=>{const a=s.indexOf("BATCH = "),b=s.indexOf("\nFINAL_SOURCE =",a);need(a>=0&&b>a,"whole multiline M batch role");return s.slice(a,b);};
const oldmb=mblock(X.oldM.raw),newmb=mblock(X.newM.raw);
need(X.oldM.raw.replace(oldmb,newmb)===X.newM.raw&&X.newM.raw.replace(newmb,oldmb)===X.oldM.raw,"adjacent M exactly its authorized batch literal");
need(X.oldM.raw.slice(X.oldM.raw.indexOf("\ndef "))===X.newM.raw.slice(X.newM.raw.indexOf("\ndef ")),"all adjacent M functions unchanged");
for(const field of Object.keys(oldMI))if(!["program","batch","files","file_count","python_count","full_file_bytes"].includes(field))need(same(oldMI[field],mi[field]),"whole preserved M field "+field);
const structural=[
 [qRaw,"len(binding) == 8"],[qRaw,"len(binding[2]) == 5"],[qRaw,"len(binding[2][2]) == 15"],
 [qRaw,'len(batch_binding[2]["stage_rows"]) == 9'],
 [qRaw,'M.read_source(*binding, output, output / "observing-source")'],
 [qRaw,'binding[4][4][8][0]["read_status"]'],
 [qRaw,'candidate_root"] == str(output / "shared-ua-entry/source82")'],
 [qRaw,'(label, P.builder_argv(interpreter, output / "observing-source/source82"'],
 [X.newM.raw,'batch.checked_read(batch_binding, parent_output,'],
 [X.newM.raw,'parent_output / "source-cascade", 8)'],
 [X.newM.raw,'independent_batch_report_recomputed"] is True'],
 [wRaw,'str(scope / "build/shared-ua-entry/client14")'],
 [wRaw,'and len(W["required_success_whole_roles"]) == 25'],
 [pfRaw,'len(W["required_success_whole_roles"]) == 25']
];
for(const [raw,token] of structural)need(raw.includes(token),"preserved real ordinary interface "+token);
need(bi.stage_rows.length===9&&bi.stage_rows[8].name==="shared-ua-entry"&&same(bi.stage_rows[8].program,qi.final_source_program)&&same(bi.stage_rows[8].input,qi.final_source_input),"complete ninth stage authority");
need(X.batch.raw.includes("def parse_reuse_policy():")&&X.batch.raw.includes("unit_parse_reuse=parse_reuse_policy()"),"actual Batch explicit static policy");
need(X.helper.raw.includes("regex.M")&&X.helper.raw.includes("finally:"),"sealed helper flags and cleanup bytes preserved");
for(const key of ["source82_before","source82_after","client14","source_runtime","manifest_runtime","final_census","final_census_paths","original14_limits","compiler","linker","retained_files","retained_commit","retained_tree","qualification"])need(same(oldMI[key],mi[key]),"complete physical SOURCE and retained field "+key);
need(same(fi.source82,mi.source82_before)&&same(fi.client14,mi.client14)&&Object.keys(fi.source82).length===82&&Object.keys(fi.client14).length===14,"complete unchanged source82/client14 descriptors");
need(same(qi.budget,P("oldQI").budget)&&same(wi.budget,P("oldWI").budget)&&same(qi.budget,wi.budget),"whole budgets, no scalar-only approximation");
for(const [key,value] of Object.entries({PHASE_COUNT:16,RUN_PHASE_SECONDS:10500,RUN_SECONDS:11524,READ_SECONDS:600,CONTROLLER_SECONDS:12424}))need(c(qRaw,key)===value,"unchanged Q budget constant "+key);
for(const raw of [wRaw,pfRaw]){need(c(raw,"EXECUTION_STEP_MINUTES")===211&&c(raw,"JOB_MINUTES")===249&&same(c(raw,"PHASE_SECONDS"),{run:11524,read:600})&&c(raw,"CONTROLLER_SECONDS")===12424,"complete actual outer budget constants");}
need(qi.budget.outer_shell_timeout_seconds===12514&&qi.budget.outer_shell_kill_after_seconds===30&&qi.budget.total_step_minutes===247&&qi.budget.execution_step_margin_seconds===236,"all outer stop margins");
need(same(qi.limits,P("oldQI").limits)&&Object.keys(qi.limits).length===14&&same(qi.retained_files,P("oldQI").retained_files)&&qi.retained_files.length===68,"all14 limits and retained68");
need(same(qi.build_scope,P("oldQI").build_scope)&&same(qi.unchanged_original_objects,P("oldQI").unchanged_original_objects)&&Object.keys(qi.unchanged_original_objects).length===23,"whole original-object map and SOURCE counts");
need(qi.build_scope.functions===4397&&qi.build_scope.units===64&&qi.build_scope.external_calls===24068&&qi.build_scope.tool_processes_per_build===65&&qi.build_scope.products_per_build===68,"exact current source and whole products");
for(const key of ["emission_roles","priority_roles","required_success_whole_roles","actual_context","post_capture","qualification","component_derivation","build_scope","source_provider","source_runtime"])need(same(wi[key],P("oldWI")[key]),"whole original outer field "+key);
need(wi.emission_roles.length===536&&wi.priority_roles.length===209&&wi.required_success_whole_roles.length===25&&wi.console_bytes===2097152,"actual role populations and original console gate");
for(const [kind,v,D] of [["Q",qi,QD],["outer",wi,WD]]){
 const map=new Map();
 for(const p of v.files){need(!map.has(p.path),"unique actual runtime path "+kind+" "+p.path);map.set(p.path,p);need(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"complete runtime identity "+kind+" "+p.path);}
 need(v.files.length===v.file_count&&v.files.filter(p=>p.path.endsWith(".py")).length===v.python_count&&v.files.reduce((n,p)=>n+p.bytes,0)===v.full_file_bytes,"complete runtime descriptor counts "+kind);
 for(const p of [RI.inputs.batch,RI.inputs.batchI,RI.inputs.helper,RI.inputs.newM,RI.inputs.newMI,RI.inputs.sourceI])need(same(map.get(p.path),p),"runtime admits actual required identity "+kind+" "+p.path);
 const zeros=v.files.filter(p=>p.bytes===0);
 need(zeros.length===2&&zeros.every(p=>p.blob_sha==="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"&&p.sha256==="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),"both physical empty capsule members retained "+kind);
 need(same(D.runtime_union.changes,kind==="Q"?derived.QI.runtime_changes:derived.WI.runtime_changes),"entire retired/added/replaced identity map "+kind);
}
need(A("WI").pin.bytes<1048576,"original outer input1MiB gate satisfied by fixed file");
need(wi.files.every(p=>p.bytes<=33554432),"every declared runtime body within original32MiB per-file cap");
need(wi.budget.actual_runtime_pending===true&&wi.budget.actual_duration_pending===true,"pending actual runtime explicitly retained");
need(qi.file_count===877&&qi.python_count===131&&qi.full_file_bytes===103609001&&wi.file_count===900&&wi.python_count===148&&wi.full_file_bytes===104544737,"computed exact final runtime totals");
const sourceOnly={CPython_executed:false,full_runtime_bodies_read:false,large_SOURCE_or_closed_entry_replayed:false,actual_600_second_fit:false,actual_same_output_observed:false,actual_heap_bound:false,actual_cold_build:false,native_or_numerical_qualification:false,Actions_or_closed_logs_accessed:false,refs_written:false};
return {schema:"heptatorch.main64.parse-reuse-cold-cascade.author-review.v1",status:"PASS_COMPLETE_SMALL_SOURCE_BINDING_REVIEW_ONLY",profile:qi.profile,checks,unique_whole_inputs:complete.size,whole_input_bytes:[...complete.values()].reduce((n,v)=>n+v.pin.bytes,0),logical_reads:logical.length,read_inputs:[...complete.values()].map(v=>v.pin).sort((a,b)=>(a.path+"\0"+a.blob_sha)<(b.path+"\0"+b.blob_sha)?-1:(a.path+"\0"+a.blob_sha)>(b.path+"\0"+b.blob_sha)?1:0),review_input:RI_PIN,complete_programs:{Q:RI.after.Q,outer:RI.after.W,preflight:RI.after.PF,unchanged_function_counts:{Q:17,outer:15,preflight:8},complete_header_literal_counts:{Q:5,outer:3,preflight:3}},complete_inputs:{Q:RI.after.QI,outer:RI.after.WI,changed_complete_top_level_fields:{Q:9,outer:6}},all_forward_inverse_program_and_input_bytes:true,exact_runtime:{Q:{files:qi.file_count,python:qi.python_count,bytes:qi.full_file_bytes},outer:{files:wi.file_count,python:wi.python_count,bytes:wi.full_file_bytes},two_zero_byte_descriptors_preserved:true},runtime_changes:{Q:derived.QI.runtime_changes,outer:derived.WI.runtime_changes},actual_materializer:RI.inputs.newM,actual_materializer_input:RI.inputs.newMI,parse_reuse:{batch:RI.inputs.batch,input:RI.inputs.batchI,helper:RI.inputs.helper,policy_report_present:true,all_original_fresh_reads_and_report_recomputation_retained:true,root_component_review_not_replayed:true},source_unchanged:{profile:qi.profile,source_program:qi.final_source_program,source_input:qi.final_source_input,census:mi.final_census,source82:82,client14:14,original_object_names:Object.keys(qi.unchanged_original_objects).sort(),retained:68,limits:qi.limits},role_counts:{emission:536,priority:209,required_whole:25,console_bytes:2097152},complete_budget:qi.budget,qualification:sourceOnly,review_scope:"Complete selected small predecessor/candidate programs, inputs, exact source derivations and descriptor unions only; no old closed entry, physical SOURCE, compiler, linker or numerical execution."};
}
