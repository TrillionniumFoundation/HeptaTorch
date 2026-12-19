function createAdam16OriginalWireReader(U,UTF8,parseJSON){
"use strict";
const need=(v,m)=>{if(!v)throw Error("original Adam16 wire: "+m);};
const pin=b=>({bytes:b.length,sha256:U.digest(b)}),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
const normalize=v=>Array.isArray(v)?v.map(normalize):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,normalize(v[k])])):v;
const same=(a,b)=>JSON.stringify(normalize(a))===JSON.stringify(normalize(b));
function json(raw){const result=parseJSON(raw);need(result.stats.complete_parse&&result.stats.duplicate_keys_rejected,"complete original lossless JSON");return result.value;}
function integer(v){if(typeof v==="number"){need(Number.isSafeInteger(v),"safe integer");return BigInt(v);}need(v&&typeof v.exact_integer==="string"&&Object.keys(v).length===1,"exact original unsigned value");return BigInt(v.exact_integer);}
function u64(bytes,at){need(at>=0&&at+8<=bytes.length,"complete original u64");let n=0n;for(let i=7;i>=0;i--)n=n*256n+BigInt(bytes[at+i]);return n;}
function small(n,maximum,label){need(n>=0n&&n<=BigInt(maximum),label+" bounded exact extent");return Number(n);}
function signature(bytes,at,value){return at>=0&&at+value.length<=bytes.length&&[...value].every((c,i)=>bytes[at+i]===c.charCodeAt(0));}
function requests(bytes){
const out=[];let at=0;
while(at<bytes.length){
const start=at;need(at+16<=bytes.length&&signature(bytes,at,"HTOWNR01"),"whole ordinary Owner request header");
const length=small(u64(bytes,at+8),1048576,"Owner request length");need(length>=32&&at+16+length<=bytes.length,"complete original Owner request body");
const body=bytes.subarray(at+16,at+16+length);need(signature(body,0,"HTORCH03"),"original public request magic");
const count=small(u64(body,8),16383,"public command count");need(count>0&&32+64*count<=body.length&&u64(body,16)===BigInt(body.length)&&u64(body,24)===0n,"entire declared request geometry");
const commands=[];
for(let i=0;i<count;i++){const words=[];for(let j=0;j<8;j++)words.push(u64(body,32+64*i+8*j).toString());commands.push({ordinal:i,opcode:words[0],complete_words:words});}
at+=16+length;out.push({ordinal:out.length,offset:start,bytes:at-start,identity:pin(bytes.subarray(start,at)),body_bytes:length,commands,body_payload_offset:32+64*count});
}
need(at===bytes.length,"whole concatenated request EOF");return out;
}
function responses(bytes){
const out=[];let at=0;
while(at<bytes.length){
const start=at;need(at+16<=bytes.length&&signature(bytes,at,"HTOWNS01"),"whole ordinary Owner response header");
const length=small(u64(bytes,at+8),1048576,"Owner response length");need(length>=32&&at+16+length<=bytes.length,"complete original Owner response body");
const body=bytes.subarray(at+16,at+16+length);
need(signature(body,0,"HTORSP03")&&u64(body,8)===3n,"entire original public response envelope");
const count=small(u64(body,16),32767,"response count"),status=u64(body,24).toString();let cursor=32;const records=[];
for(let i=0;i<count;i++){
need(cursor+32<=body.length,"whole original response record header");
const opcode=u64(body,cursor).toString(),error=u64(body,cursor+8).toString(),value=u64(body,cursor+16).toString(),size=small(u64(body,cursor+24),1048576,"whole record payload");
cursor+=32;need(cursor+size<=body.length,"all original response payload bytes");
const payload=body.subarray(cursor,cursor+size);records.push({ordinal:i,opcode,error,value,payload_bytes:size,payload_identity:pin(payload),complete_payload_hex:hex(payload)});cursor+=size;
}
need(cursor===body.length,"whole original response body EOF");at+=16+length;
out.push({ordinal:out.length,offset:start,bytes:at-start,identity:pin(bytes.subarray(start,at)),body_bytes:length,status,records});
}
need(at===bytes.length,"whole concatenated response EOF");return out;
}
function receive(input){
for(const name of ["request_bytes","response_bytes","stderr_bytes","stdout_after_eof_bytes"])need(input[name] instanceof Uint8Array,"complete binary original "+name);
const report=json(input.report_raw),transport=json(input.transport_raw),journal=json(input.frames_raw),request=requests(input.request_bytes),response=responses(input.response_bytes);
need(Array.isArray(journal),"complete original successful-frame journal");
for(const [key,name]of [["requests","request_bytes"],["responses","response_bytes"],["stderr","stderr_bytes"],["stdout_after_final_response","stdout_after_eof_bytes"]])need(same(transport[key],pin(input[name])),"complete terminal whole stream identity "+key);
need(transport.only_public_protocol_used===true&&transport.process_memory_accessed===false&&report.only_public_protocol_used===true&&report.process_memory_accessed===false&&report.Torch_executed===false,"original observation scope");
need(integer(report.actual_pid)===integer(transport.pid),"same original process identity");
const successful=[],nonzero=[],paired=[];
for(let i=0;i<Math.min(request.length,response.length);i++){
const q=request[i],s=response[i],opcodes=q.commands.map(v=>v.opcode),observed=s.records.map(v=>v.opcode);
const accepted=s.status==="0"&&s.records.every(v=>v.error==="0")&&same(opcodes,observed);
const row={wire_ordinal:i,request:q,response:s,original_issue_would_append_successful_journal:accepted};
paired.push(row);
if(accepted)successful.push(row);
if(s.status!=="0"||s.records.some(v=>v.error!=="0"))nonzero.push(row);
}
need(successful.length===journal.length&&integer(transport.frames)===BigInt(journal.length)&&integer(report.frames)===BigInt(journal.length),"original success-only journal count distinguished from refused wire frames");
for(let i=0;i<journal.length;i++){
const row=journal[i],pair=successful[i];
need(integer(row.frame)===BigInt(i+1)&&integer(row.pid)===integer(transport.pid)&&same(row.opcodes.map(v=>integer(v).toString()),pair.request.commands.map(v=>v.opcode))&&same(row.request,pair.request.identity)&&same(row.response,pair.response.identity),"all original journal records bind full successful wire intervals");
}
const first=nonzero[0]||null;
return {schema:"heptatorch.adam16.actual50498695624.complete-case-wire.v1",status:"PASS_COMPLETE_ORIGINAL_WIRE_INTERPRETATION_ONLY",
original_case_name:report.name,original_case_status:report.status,original_case_error:report.error,complete_original_case_report:report,
complete_original_transport:transport,complete_original_frames_journal:journal,
complete_original_stream_identities:{requests:pin(input.request_bytes),responses:pin(input.response_bytes),stderr:pin(input.stderr_bytes),stdout_after_eof:pin(input.stdout_after_eof_bytes)},
complete_request_frames:request.length,complete_response_frames:response.length,original_successful_journal_frames:journal.length,
unpaired_request_count:request.length-paired.length,unpaired_response_count:response.length-paired.length,
complete_paired_wire_frames:paired,all_native_nonzero_responses:nonzero,first_native_nonzero_response:first,
first_nonzero_complete_request_hex:first?hex(input.request_bytes.subarray(first.request.offset,first.request.offset+first.request.bytes)):null,
first_nonzero_complete_response_hex:first?hex(input.response_bytes.subarray(first.response.offset,first.response.offset+first.response.bytes)):null,
no_host_expected_numeric_values_computed:true,no_observer_or_HIA_executed:true,original_FAILURE_preserved:report.status!=="PASS_PUBLIC_NATIVE_OBSERVATION",
numerical_root_cause_proven:false,unwritten_partial_observation_fields_invented:false,application_qualification:"HOLD"};
}
return Object.freeze({requests,responses,receive});
}