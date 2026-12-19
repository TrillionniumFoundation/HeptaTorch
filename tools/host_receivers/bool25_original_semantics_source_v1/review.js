function reviewBool25OriginalSemanticSources(input,U){
"use strict";
const checks=[];
const need=(v,label)=>{checks.push({label,pass:!!v});if(!v)throw Error(label);};
const stable=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(stable).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";
const same=(a,b,l)=>need(stable(a)===stable(b),l);
const src=n=>{need(!!input.complete_sources[n],"whole source present "+n);return input.complete_sources[n].complete_source;};
need(input.schema==="heptatorch.bool25.original-application-semantic-source-study.input.v1","source-only schema");
const c=JSON.parse(src("contract.json")),r=JSON.parse(input.complete_original_receiver_contract),x=JSON.parse(input.complete_exact_member_exception_receiver_contract);
same(U.identity(src("contract.json")),{bytes:26900,sha256:"36b6035c832ad17a2ab2b5ac78b528c9c7ad508f255dad2d918af7b0681e8720"},"whole fixed original contract");
same(c.source,{bytes:11275915,sha256:"b01d747c89c3fd15930322046b49e1010f1164ba3d8071ad82b9bcc06b9b2e72"},"exact original3435, no later matrix source");
need(r.run_id===50443446004&&r.job_id===155644930832&&r.run_head==="bcd7d37aefcdc01b2b15485387492e7e54957ec5","exact original run job head");
for(const[n,row]of Object.entries(input.complete_sources)){
same(U.identity(row.complete_source),row.identity,"complete source bytes "+n);
need(/^[a-f0-9]{40}$/.test(row.blob),"immutable blob "+n);
const pin=c.local_inputs[n]||c.original_stage_inputs[row.path]||(n==="basis-common.py"?{bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"}:null);
if(n!=="contract.json"){need(pin!==null,"original stage role "+n);same(row.identity,pin,"original complete stage pin "+n);}}
same(x.original_source,r.original_source,"transport exception source unchanged");
same(x.original_application_contract,r.original_application_contract,"transport exception execution contract unchanged");
const staged={};
for(const[p,id]of Object.entries(c.original_stage_inputs))staged["staged-repository/"+p]=id;
staged["staged-repository/tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"]=input.complete_sources["basis-common.py"].identity;
for(const[n,id]of Object.entries(c.local_inputs))staged["staged-repository/tests/bool_not25_existing_images3435_v1/"+n]=id;
staged["staged-repository/tests/bool_not25_existing_images3435_v1/contract.json"]=r.original_application_contract;
same(staged,r.expected_staged_inputs,"complete47 stage population");
need(Object.keys(staged).length===47,"47 fixed staged identities");
function tuple(n,k){const m=new RegExp(k+"\\s*=\\s*\\(([\\s\\S]*?)\\)").exec(src(n));need(!!m,"original tuple "+n+" "+k);return Array.from(m[1].matchAll(/"([^"]+)"/g),q=>q[1]);}
const fields=tuple("qualify.py","TENSOR_FIELDS"),codeFields=tuple("basis-common.py","CODE_FIELDS");
same(fields,["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"],"original14 complete fields");
same(codeFields,["co_argcount","co_posonlyargcount","co_kwonlyargcount","co_nlocals","co_stacksize","co_flags","co_code","co_consts","co_names","co_varnames","co_filename","co_name","co_qualname","co_firstlineno","co_lnotab","co_linetable","co_exceptiontable","co_freevars","co_cellvars"],"all19 original CodeType fields");
for(const[n,t,l]of input.exact_source_claims)need(src(n).includes(t),"exact source branch: "+l);
const fixture=JSON.parse(src("fixtures.json"));need(fixture.cases.length===1,"one fixed case");
const{recipe,plan}=fixture.cases[0],events=plan.complete_noninitial_event_templates;
need(events.length===25,"all25 public events");
for(let i=0;i<events.length;i++)need(events[i].ordinal===i,"public event ordinal "+i);
same(events.filter(e=>e.expected_status).map(e=>({ordinal:e.ordinal,label:e.label,status:e.expected_status})),[{ordinal:9,label:"reject-reserved-word4",status:7},{ordinal:10,label:"reject-Bool-non-not-action",status:7},{ordinal:16,label:"reject-F32-bitwise-not",status:7}],"three original refusals");
same(events.filter(e=>e.release).map(e=>e.release),["f32_input","i64_input","i64_output","bool_input","bool_output"],"all5 original releases");
same([plan.public_commands,plan.public_frames,plan.owner_observations,plan.tensors,plan.refusals,plan.release_references],[25,26,32,5,3,5],"whole planned per-process population");
need(plan.owner_observations===plan.public_frames+2*plan.refusals,"32 committed and before/after Owner reads");
const fromHex=h=>{need(/^(?:[0-9a-f]{2})*$/.test(h),"canonical fixture bytes");return Array.from(h.matchAll(/../g),m=>parseInt(m[0],16));};
const toHex=b=>b.map(v=>v.toString(16).padStart(2,"0")).join("");
function gather(row,width){
const raw=fromHex(row.physical_hex);need(raw.length===row.storage_elements*width,"full fixture extent");
need(row.shape.length===row.strides.length,"shape and stride rank");
const count=row.shape.reduce((a,b)=>a*b,1),out=[];
for(let i=0;i<count;i++){let left=i,at=row.offset*width;for(let j=row.shape.length-1;j>=0;j--){at+=(left%row.shape[j])*row.strides[j]*width;left=Math.floor(left/row.shape[j]);}need(left===0&&at>=0&&at+width<=raw.length,"bounded fixture coordinate "+i);out.push(...raw.slice(at,at+width));}return out;}
const bin=gather(recipe.bool_input,1),bout=gather(recipe.bool_output,1),iin=gather(recipe.i64_input,8),iout=gather(recipe.i64_output,8);
same(toHex(bin),recipe.bool_input_logical_hex,"raw noncanonical Bool gather");
same(toHex(bin.map(v=>v===0?1:0)),recipe.bool_output.logical_hex,"exact Bool truthiness");
same(toHex(bout),recipe.bool_output.logical_hex,"whole transposed output physical placement");
need(bin.includes(2)&&bin.includes(255),"noncanonical input2/255 retained");
same(toHex(iin.map(v=>v^255)),recipe.i64_output.logical_hex,"I64 all64-bit complement without float conversion");
same(toHex(iout),recipe.i64_output.logical_hex,"whole I64 output physical storage");
need(gather(recipe.f32_input,4).length===4,"F32 scalar refusal input retained");
function cut(n,header){
const raw=src(n),token=header+"\n",at=raw.indexOf(token);need(at>=0&&raw.indexOf(token,at+1)<0,"unique contiguous source slice "+n+" "+header);
const rest=raw.slice(at+token.length),m=/^(?:def |class |if __name__)/m.exec(rest),end=m?at+token.length+m.index:raw.length,part=raw.slice(at,end);
return{file:n,source:input.complete_sources[n].identity,utf16_start:at,utf16_end:end,identity:U.identity(part),complete_slice:part};}
const slices=input.exact_source_slices.map(([n,h])=>cut(n,h));
need(Object.values(input.source_only_boundary).filter(v=>typeof v==="boolean").every(v=>!v),"source-only boundary");
return{schema:"heptatorch.bool25.original-application-semantic-source-study.result.v1",status:"PASS_LIMITED_SOURCE_INTERFACES_AND_FIXTURE_MATH_ONLY",fixed_application:input.fixed_application,complete_source_identities:Object.fromEntries(Object.entries(input.complete_sources).map(([n,r])=>[n,{path:r.path,blob:r.blob,identity:r.identity}])),complete_staged_inputs:staged,original_tensor_fields:fields,original_code_fields:codeFields,pure_fixture_math:{source_only:true,bool_input_logical_hex:toHex(bin),bool_output_logical_hex:toHex(bout),bool_output_physical_hex:recipe.bool_output.physical_hex,i64_input_logical_hex:toHex(iin),i64_output_logical_hex:toHex(iout),planned_population:plan,reference_protocol_only_errors_not_synthesized:["reject-reserved-word4","reject-Bool-non-not-action"]},complete_source_slices:slices,complete_checks:checks,check_count:checks.length,actual_archive_received:false,actual_semantics_executed:false,runtime_qualified:false,qualification:"HOLD"};}
