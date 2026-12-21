function generateSingleMutbuf(I,U,G){
const need=(ok,m)=>{if(!ok)throw Error(m);};
function identity(raw){return {blob_sha:G(raw,U),...U.identity(raw)};}
function parse(raw){const starts=[...raw.matchAll(/^fn ([A-Za-z0-9_]+)\(/gm)];return starts.map((m,i)=>({name:m[1],offset:m.index,end:i+1<starts.length?starts[i+1].index:raw.length,body:raw.slice(m.index,i+1<starts.length?starts[i+1].index:raw.length)})).filter(x=>!x.body.split("\n")[0].endsWith(" external()"));}
need(identity(I.complete_unit).blob_sha===I.unit.blob_sha&&U.identity(I.complete_unit).bytes===I.unit.bytes&&U.identity(I.complete_unit).sha256===I.unit.sha256,"complete fixed current3997 unit");
const defs=parse(I.complete_unit),run=defs.find(x=>x.name==="mse_f64_v1_run"),caller=defs.find(x=>x.name==="mse_f64_v1_backward");need(run&&caller,"both full current functions");
const before=run.body,edits=[];let after=before;
const outputs=new Set(["start","loop","pop","ready","apply","policy","release","consume","complete"]);
for(const line of before.split("\n")){
let next=line;
if(/^(fn |block )/.test(line))next=next.replace(/([A-Za-z0-9_]+)_s:mutbuf,\1_o:mutbuf/g,(m,p)=>{need(outputs.has(p),"known carried parameter");return p+"_s:mutbuf";});
else if(/^  (jump |branch )/.test(line))next=next.replace(/\(([A-Za-z0-9_]+)_s,\1_o,/g,(m,p)=>{need(outputs.has(p),"known forwarded parameter");return "("+p+"_s,";});
else if(line.includes("call(apply_o,"))next=next.replace("call(apply_o,","call(apply_s,");
else if(line.includes("call(consume_o,"))next=next.replace("call(consume_o,","call(consume_s,");
else if(line.includes("call(complete_o,"))next=next.replace("call(complete_o,","call(complete_s,");
if(next!==line){need(line.length>0&&after.split(line).length===2,"unique complete line");after=after.replace(line,next);edits.push({before:line,after:next});}}
need(!/\b[A-Za-z0-9_]+_o\b/.test(after),"all redundant mutable aliases removed");
let inverse=after;for(const e of [...edits].reverse()){need(inverse.split(e.after).length===2,"unique inverse complete line");inverse=inverse.replace(e.after,e.before);}need(inverse===before,"complete run inverse");
const callBefore='  v52:u64 = call(run_s,run_s,run_trace,run_work,run_grads,run_marks,run_node,run_retain,run_expected) {"function":"mse_f64_v1_run"}';
const callAfter='  v52:u64 = call(run_s,run_trace,run_work,run_grads,run_marks,run_node,run_retain,run_expected) {"function":"mse_f64_v1_run"}';
need(caller.body.split(callBefore).length===2,"one exact same-SSA caller");
const callerAfter=caller.body.replace(callBefore,callAfter);need(callerAfter.replace(callAfter,callBefore)===caller.body,"complete caller inverse");
const calls=defs.flatMap(d=>d.body.split("\n").filter(x=>x.includes('"function":"mse_f64_v1_run"')).map(line=>({caller:d.name,line})));need(calls.length===1&&calls[0].caller===caller.name&&calls[0].line===callBefore,"unit complete direct caller census");
function abi(body){const h=/^fn ([A-Za-z0-9_]+)\(([^]*)\) -> \(([^]*)\) effects\(([^]*)\) entry\(([^]*)\)$/.exec(body.split("\n")[0]);need(h,"full header");return {parameters:h[2].split(",").map(x=>{const [name,type]=x.split(":");return{name,type};}),results:h[3].split(","),effects:h[4].split(","),entry:h[5]};}
const replacements=[{name:run.name,source_unit:I.unit,offset:run.offset,end:run.end,complete_before:before,complete_after:after,before_identity:identity(before),after_identity:identity(after),before_ABI:abi(before),after_ABI:abi(after),edits,whole_inverse_equal:true},{name:caller.name,source_unit:I.unit,offset:caller.offset,end:caller.end,complete_before:caller.body,complete_after:callerAfter,before_identity:identity(caller.body),after_identity:identity(callerAfter),before_ABI:abi(caller.body),after_ABI:abi(callerAfter),edits:[{before:callBefore,after:callAfter}],whole_inverse_equal:true}];
let unitAfter=I.complete_unit;for(const r of replacements){need(unitAfter.split(r.complete_before).length===2,"one complete function placement");unitAfter=unitAfter.replace(r.complete_before,r.complete_after);}
let unitInverse=unitAfter;for(const r of [...replacements].reverse())unitInverse=unitInverse.replace(r.complete_after,r.complete_before);need(unitInverse===I.complete_unit,"entire unit inverse");
return {schema:"heptatorch.mse3997.single-mutbuf-function-component.v1",source_only:true,status:"SOURCE_COMPONENT_PENDING_ALL_IMAGE_CALLER_CENSUS_AND_FULL_GRAPH",parent_unit:I.unit,private_function:run.name,replacements,additions:[],moves:[],complete_local_unit_after_identity:identity(unitAfter),local_definition_count:defs.length,local_caller_census:calls,semantic_scope:{caller_same_SSA_required:true,buffer_roles_before:["state","trace_in_same_state_arena"],buffer_role_after:"same_state_arena",trace_offsets_and_scalar_operands_unchanged:true,all_operation_order_and_results_unchanged:true,compiler_changed:false,compiler_limits_changed:false,numerical_algorithm_changed:false},qualification:{SOURCE_component_only:true,whole_graph_pending:true,CPython_executed:false,native_executed:false,actual_failure_stdout_decoded:false},complete_local_unit_after:unitAfter};}