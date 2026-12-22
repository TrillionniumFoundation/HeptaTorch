"use strict";
function createOriginalRetainFailureDecoder(H){
 const MARKER="HEPTATORCH_ORIGINAL_RETAIN_FAILURE_V1 ",PART=32768,FILE_MAX=8*1024*1024,TOTAL_MAX=24*1024*1024;
 const INTEGER=Symbol("exact JSON integer"),ABC="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 function need(v,s){if(!v)throw Error(s);}
 function own(o,k){return Object.prototype.hasOwnProperty.call(o,k);}
 function plain(o){return o!==null&&typeof o==="object"&&!Array.isArray(o)&&!ArrayBuffer.isView(o);}
 function fields(o,names,label){need(plain(o)&&Object.keys(o).sort().join("\0")===names.slice().sort().join("\0"),label);}
 function int(v,label,max){need(Number.isSafeInteger(v)&&v>=0&&v<=(max===undefined?Number.MAX_SAFE_INTEGER:max),label);return v;}
 function bytesIdentity(bytes){return {bytes:bytes.length,sha256:H.digest(bytes),blob_sha:H.gitObjectSha(bytes,"blob")};}
 function identityEqual(a,b){return plain(a)&&plain(b)&&["bytes","sha256","blob_sha"].every(k=>a[k]===b[k]);}
 function pinIdentity(pin){return {bytes:pin.bytes,sha256:pin.sha256,blob_sha:pin.blob_sha};}
 function identity(pin,label){fields(pin,["bytes","sha256","blob_sha"],label+" fields");int(pin.bytes,label+" bytes");need(typeof pin.sha256==="string"&&/^[0-9a-f]{64}$/.test(pin.sha256),label+" SHA256");need(typeof pin.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(pin.blob_sha),label+" Git");return pin;}
 function b64decode(s){
  need(typeof s==="string"&&s.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64 alphabet and padding");
  const padding=s.endsWith("==")?2:s.endsWith("=")?1:0,out=new Uint8Array(s.length/4*3-padding);let at=0;
  for(let i=0;i<s.length;i+=4){const a=ABC.indexOf(s[i]),b=ABC.indexOf(s[i+1]),c=s[i+2]==="="?0:ABC.indexOf(s[i+2]),d=s[i+3]==="="?0:ABC.indexOf(s[i+3]);
   if(i+4===s.length){need(padding!==2||(b&15)===0,"canonical unused four base64 bits");need(padding!==1||(c&3)===0,"canonical unused two base64 bits");}
   const n=(a<<18)|(b<<12)|(c<<6)|d;if(at<out.length)out[at++]=(n>>>16)&255;if(at<out.length)out[at++]=(n>>>8)&255;if(at<out.length)out[at++]=n&255;}
  need(at===out.length,"complete base64 output");return out;
 }
 function b64encode(bytes){const out=[];let chunk="";for(let i=0;i<bytes.length;i+=3){const a=bytes[i],b=i+1<bytes.length?bytes[i+1]:0,c=i+2<bytes.length?bytes[i+2]:0,n=(a<<16)|(b<<8)|c;chunk+=ABC[(n>>>18)&63]+ABC[(n>>>12)&63]+(i+1<bytes.length?ABC[(n>>>6)&63]:"=")+(i+2<bytes.length?ABC[n&63]:"=");if(chunk.length>=65536){out.push(chunk);chunk="";}}out.push(chunk);return out.join("");}
 function utf8(bytes){
  const out=[];let chunk="";
  for(let at=0;at<bytes.length;){const a=bytes[at++];let n=0,min=0,v=a;
   if(a<128){}else if(a>=0xc2&&a<=0xdf){n=1;min=0x80;v=a&31;}else if(a>=0xe0&&a<=0xef){n=2;min=0x800;v=a&15;}else if(a>=0xf0&&a<=0xf4){n=3;min=0x10000;v=a&7;}else throw Error("invalid UTF8 leading byte");
   need(at+n<=bytes.length,"whole UTF8 sequence");for(let i=0;i<n;i++){const b=bytes[at++];need((b&0xc0)===0x80,"UTF8 continuation");v=(v<<6)|(b&63);}
   need(v>=min&&v<=0x10ffff&&!(v>=0xd800&&v<=0xdfff),"canonical UTF8 codepoint");chunk+=String.fromCodePoint(v);if(chunk.length>=8192){out.push(chunk);chunk="";}}
  out.push(chunk);return out.join("");
 }
 function json(raw){
  let at=0;function ws(){while(at<raw.length&&/[ \t\r\n]/.test(raw[at]))at++;}
  function string(){const start=at;need(raw[at++]==='"',"JSON string start");let escaped=false;
   while(at<raw.length){const c=raw[at++];if(escaped){escaped=false;continue;}if(c==="\\"){escaped=true;continue;}if(c==='"')return JSON.parse(raw.slice(start,at));need(c.charCodeAt(0)>=32,"JSON string control");}throw Error("incomplete JSON string");}
  function value(depth){need(depth<=128,"bounded JSON nesting");ws();const c=raw[at];
   if(c==='"')return string();
   if(c==="{"){at++;const o=Object.create(null);ws();if(raw[at]==="}"){at++;return o;}while(true){ws();const k=string();need(!own(o,k),"duplicate JSON key");ws();need(raw[at++]===":","JSON colon");o[k]=value(depth+1);ws();const next=raw[at++];if(next==="}")return o;need(next===",","JSON object delimiter");}}
   if(c==="["){at++;const a=[];ws();if(raw[at]==="]"){at++;return a;}while(true){a.push(value(depth+1));ws();const next=raw[at++];if(next==="]")return a;need(next===",","JSON array delimiter");}}
   for(const [token,v]of [["true",true],["false",false],["null",null]])if(raw.slice(at,at+token.length)===token){at+=token.length;return v;}
   const m=raw.slice(at).match(/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/);need(m!==null,"finite JSON value");at+=m[0].length;
   if(!/[.eE]/.test(m[0])){const b=BigInt(m[0]);if(b>BigInt(Number.MAX_SAFE_INTEGER)||b<BigInt(Number.MIN_SAFE_INTEGER)){const o={complete_json_integer_decimal:m[0]};Object.defineProperty(o,INTEGER,{value:m[0]});return o;}}
   const n=Number(m[0]);need(Number.isFinite(n),"finite JSON number");return n;
  }
  const result=value(0);ws();need(at===raw.length,"complete JSON EOF");return result;
 }
 function scalarEqual(a,b){if(plain(a)&&a[INTEGER]!==undefined)return plain(b)&&b[INTEGER]!==undefined&&BigInt(a[INTEGER])===BigInt(b[INTEGER]);return a===b;}
 function same(a,b){if(a===null||b===null||typeof a!=="object"||typeof b!=="object")return scalarEqual(a,b);if(a[INTEGER]!==undefined||b[INTEGER]!==undefined)return scalarEqual(a,b);if(Array.isArray(a)!==Array.isArray(b))return false;const A=Object.keys(a).sort(),B=Object.keys(b).sort();return A.length===B.length&&A.every((k,i)=>k===B[i]&&same(a[k],b[k]));}
 function word(v,label){let b;if(Number.isSafeInteger(v))b=BigInt(v);else if(plain(v)&&v[INTEGER]!==undefined)b=BigInt(v[INTEGER]);else throw Error(label+" exact integer");need(b>=0n&&b<=18446744073709551615n,label+" u64");return b;}
 function relative(s){return typeof s==="string"&&s.length>0&&!s.startsWith("/")&&!/[\\\0]/.test(s)&&s.split("/").every(x=>x!==""&&x!=="."&&x!=="..");}
 function transport(raw){
  need(typeof raw==="string"&&H.utf8(raw).length<=128*1024*1024,"bounded complete terminal text");
  const result={schema:"heptatorch.original-retain-failure.console-transport.v1",status:"FAIL_COMPLETE_CONSOLE_DECODING",terminal_identity:H.identity(raw),files:[],incomplete_groups:[],errors:[],observed_marker_lines:0};
  const groups=new Map(),lines=raw.split("\n");
  for(let i=0;i<lines.length;i++){const line=lines[i].endsWith("\r")?lines[i].slice(0,-1):lines[i],p=line.indexOf(MARKER);if(p<0)continue;
   const prefix=line.slice(0,p);if(prefix!==""&&!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z $/.test(prefix))continue;
   result.observed_marker_lines++;
   try{const r=json(line.slice(p+MARKER.length));need(plain(r)&&typeof r.role==="string"&&relative(r.role),"ordinary complete record role");need(["BEGIN","PART","END"].includes(r.event),"known complete record event");if(!groups.has(r.role)){need(groups.size<2048,"bounded emitted file count");groups.set(r.role,[]);}groups.get(r.role).push({value:r,line:i+1,complete_line:line});}
   catch(e){result.errors.push({line:i+1,error:String(e.message),complete_line:line});}
  }
  let total=0;
  for(const [role,records]of groups){try{
   need(records.length>=3,"whole BEGIN/PART/END sequence");const begin=records[0].value,end=records[records.length-1].value;
   fields(begin,["event","role","original_member","identity","part_count","part_bytes_bound"],"BEGIN");fields(end,["event","role","original_member","identity","part_count","complete_bytes"],"END");
   need(begin.event==="BEGIN"&&end.event==="END","unique complete outer boundaries");identity(begin.identity,"whole file");identity(end.identity,"whole END");
   need(begin.identity.bytes<=FILE_MAX&&begin.part_bytes_bound===PART,"exact emitted file and part bounds");
   const count=Math.max(1,Math.ceil(begin.identity.bytes/PART));need(begin.part_count===count&&end.part_count===count&&records.length===count+2,"all expected complete parts");
   need(identityEqual(begin.identity,end.identity)&&end.complete_bytes===begin.identity.bytes&&end.original_member===begin.original_member,"whole END equals BEGIN");
   need(begin.original_member===null||(typeof begin.original_member==="string"&&relative(begin.original_member)),"ordinary original member or null");
   total+=begin.identity.bytes;need(total<=TOTAL_MAX,"whole fixed console byte budget");
   const bytes=new Uint8Array(begin.identity.bytes),parts=[];let offset=0;
   for(let n=0;n<count;n++){const row=records[n+1].value;fields(row,["event","role","ordinal","offset_bytes","identity","base64"],"PART");need(row.event==="PART"&&row.role===role&&row.ordinal===n&&row.offset_bytes===offset,"contiguous original part order");identity(row.identity,"part");const piece=b64decode(row.base64);need(piece.length===Math.min(PART,bytes.length-offset)&&piece.length===row.identity.bytes,"exact complete part span");need(identityEqual(bytesIdentity(piece),row.identity),"complete part three identities");bytes.set(piece,offset);parts.push({ordinal:n,offset_bytes:offset,identity:row.identity,terminal_line:records[n+1].line});offset+=piece.length;}
   need(offset===bytes.length&&identityEqual(bytesIdentity(bytes),begin.identity),"entire original file three identities");
   const file={role,original_member:begin.original_member,identity:begin.identity,part_count:count,terminal_line_numbers:records.map(x=>x.line),parts,complete_base64:b64encode(bytes)};
   if(role.endsWith(".json")){file.complete_utf8=utf8(bytes);json(file.complete_utf8);}
   result.files.push(file);
  }catch(e){result.errors.push({role,error:String(e.message)});result.incomplete_groups.push({role,complete_original_console_lines:records.map(x=>({terminal_line:x.line,complete_line:x.complete_line}))});}}
  result.complete_file_count=result.files.length;result.complete_original_bytes=result.files.reduce((n,f)=>n+f.identity.bytes,0);
  if(result.errors.length===0&&result.observed_marker_lines>0)result.status="PASS_COMPLETE_CONSOLE_BYTES_ONLY";
  else if(result.observed_marker_lines===0)result.errors.push({error:"no complete original retain marker records"});
  return result;
 }
 function u64(bytes,at){need(at>=0&&at+8<=bytes.length,"complete u64 word");let v=0n;for(let i=7;i>=0;i--)v=(v<<8n)|BigInt(bytes[at+i]);return v;}
 function magic(bytes,at,s){return at+s.length<=bytes.length&&Array.from(s).every((c,i)=>bytes[at+i]===c.charCodeAt(0));}
 function hex(bytes){const out=[];let s="";for(const b of bytes){s+=b.toString(16).padStart(2,"0");if(s.length>=8192){out.push(s);s="";}}out.push(s);return out.join("");}
 function request(bytes){
  need(bytes.length>=32&&bytes.length<=1048576&&magic(bytes,0,"HTORCH03"),"whole original request magic and size");
  const count=u64(bytes,8);need(count>0n&&count<=16383n&&u64(bytes,16)===BigInt(bytes.length)&&u64(bytes,24)===0n&&32n+64n*count<=BigInt(bytes.length),"original complete request header");
  const words=[];for(let i=0;i<Number(count);i++){const row=[];for(let j=0;j<8;j++)row.push(u64(bytes,32+i*64+j*8).toString());words.push(row);}return words;
 }
 function response(bytes){
  need(bytes.length>=32&&magic(bytes,0,"HTORSP03")&&u64(bytes,8)===3n,"original response header and version");
  const count=u64(bytes,16),status=u64(bytes,24);if(status!==0n){need(count===0n&&bytes.length===32,"complete nonzero response has no records");return {status_decimal:status.toString(),records:[]};}
  need(count<=16383n,"bounded response records");const records=[];let at=32;
  for(let i=0;i<Number(count);i++){need(at+32<=bytes.length,"complete response record header");const opcode=u64(bytes,at),error=u64(bytes,at+8),value=u64(bytes,at+16),size=u64(bytes,at+24);at+=32;need(error===0n&&size<=BigInt(bytes.length-at),"complete successful response record");records.push({opcode_decimal:opcode.toString(),value_decimal:value.toString(),complete_payload_hex:hex(bytes.slice(at,at+Number(size)))});at+=Number(size);}
  need(at===bytes.length,"exact original response EOF");return {status_decimal:"0",records};
 }
 function wire(bytes,kind){
  need(bytes instanceof Uint8Array&&bytes.length<=64*1024*1024,"bounded original wire bytes");
  const expected=kind==="request"?"HTOWNR01":kind==="response"?"HTOWNS01":null;need(expected!==null,"fixed original stream kind");const frames=[];let at=0;
  while(at<bytes.length){need(frames.length<16384&&at+16<=bytes.length&&magic(bytes,at,expected),"complete original wire frame header");const size=u64(bytes,at+8);need(size>=32n&&size<=1048576n&&BigInt(at+16)+size<=BigInt(bytes.length),"complete original wire frame body");
   const end=at+16+Number(size),body=bytes.slice(at+16,end);frames.push({frame:frames.length+1,offset_bytes:at,complete_frame_identity:bytesIdentity(bytes.slice(at,end)),body_identity:bytesIdentity(body),decoded:kind==="request"?{complete_command_words_decimal:request(body)}:response(body)});at=end;}
  need(at===bytes.length,"whole original wire stream EOF");return frames;
 }
 function originalPair(actual,pin,label){fields(pin,["bytes","sha256"],label+" original pair");need(actual.bytes===int(pin.bytes,label+" bytes")&&actual.sha256===pin.sha256,label+" complete original pair");}
 function decode(raw,C){
  const T=transport(raw),result={schema:"heptatorch.original-retain-failure.complete-decoder-return.v1",status:"FAIL_COMPLETE_ORIGINAL_DECODING",console:T,case_key:C.case_key,parser_controls:null,recovery_report_status:null,recovery_error:null,wire_observations:[],interpretation_errors:[],actual_capture_verified:false,original_experiment_reexecuted:false,numerical_qualification:false,qualification_transferred:false};
  try{
   need(T.status==="PASS_COMPLETE_CONSOLE_BYTES_ONLY","complete original console transport must validate");
   need(typeof C.original_input_complete_utf8==="string"&&identityEqual(H.identity(C.original_input_complete_utf8),pinIdentity(C.original_input)),"whole frozen recovery input");
   const I=json(C.original_input_complete_utf8);need(I.schema==="heptatorch.original-retain-failure-input.v1"&&I.repository==="TrillionniumFoundation/HeptaTorch"&&own(I.cases,C.case_key),"fixed original recovery case");
   need(same(I.program,C.reader)&&same(C.workflow,C.expected_recovery_workflow),"exact original reader and recovery workflow pins");
   const spec=I.cases[C.case_key];
   if(C.capture.kind==="actual"){
    need(identityEqual(H.identity(raw),pinIdentity(C.capture.terminal)),"captured complete terminal identity");
    for(const role of ["run","job"]){need(identityEqual(H.identity(C.capture[role+"_metadata_utf8"]),pinIdentity(C.capture[role+"_metadata"])),"whole terminal "+role+" metadata");}
    const run=json(C.capture.run_metadata_utf8),job=json(C.capture.job_metadata_utf8);
    need(run.id===C.capture.run_id&&job.id===C.capture.job_id&&job.run_id===run.id&&run.head_sha===C.capture.head_sha&&job.head_sha===run.head_sha,"exact captured terminal run and job");
    need(run.path===C.workflow.path&&run.status==="completed"&&job.status==="completed","actual complete recovery workflow metadata");
    need(run.id===C.recovery_run_id&&run.head_sha===C.recovery_publish_head,"frozen recovery publication and actual run");
    need(["success","failure","cancelled","timed_out"].includes(job.conclusion),"actual terminal job conclusion");
    result.actual_capture_verified=true;result.actual_capture={run_id:run.id,job_id:job.id,head_sha:run.head_sha,run_conclusion:run.conclusion,job_conclusion:job.conclusion,terminal:C.capture.terminal,run_metadata:C.capture.run_metadata,job_metadata:C.capture.job_metadata};
   }else need(C.capture.kind==="synthetic"&&C.capture.actual_data===false,"explicit synthetic decoder controls only");
   result.synthetic_decoder_input=C.capture.kind==="synthetic";
   const files=new Map(T.files.map(f=>[f.role,f]));
   function jf(role){need(files.has(role),"complete emitted JSON role "+role);const f=files.get(role);need(typeof f.complete_utf8==="string","whole original JSON UTF8");return json(f.complete_utf8);}
   const readback=jf("complete-readback.json");need(readback.schema==="heptatorch.original-retain-failure-readback.v1"&&same(readback.original,spec)&&readback.original_head===I.original_head,"complete original report case and frozen head");
   need(identityEqual(readback.fixed_input,pinIdentity(C.original_input)),"original report complete fixed input identity");
   for(const key of ["native_reexecuted","compiler_reexecuted","Torch_reexecuted","original_expectation_changed","numerical_qualification"])need(readback[key]===false,"original read-only boundary "+key);
   result.recovery_report_status=readback.status;result.recovery_error=readback.error;result.complete_readback_file=files.get("complete-readback.json").identity;
   if(files.has("parser-controls.json")){
    const controls=jf("parser-controls.json");need(controls.status==="PASS_FINITE_PARSER_CONTROLS"&&controls.check_count===35&&Array.isArray(controls.checks)&&controls.checks.length===35,"actual original parser35 result");
    need(controls.synthetic_parser_inputs_only===true&&controls.native_executed===false,"original parser controls separate from native evidence");
    need(same(controls.checks,C.expected_parser_controls)&&same(controls,readback.parser_controls),"exact original 35 parser names, verdicts and full report join");
    result.parser_controls={status:controls.status,check_count:35,complete_file:files.get("parser-controls.json").identity,actual_CPython_result_in_original_recovery_job:C.capture.kind==="actual",original_native_execution:false};
   }else need(readback.status==="FAIL_ORIGINAL_FAILURE_RECOVERY","missing parser report only in retained diagnostic failure");
   const expectedSources=[I.reader_primitives,I.program,I.projection_source,...Object.values(I.original_sources)];
   if(readback.status==="PASS_COMPLETE_ORIGINAL_FAILURE_RECOVERY"){
    need(readback.error===null&&result.parser_controls!==null,"successful recovery has no primary error and all parser controls");
    need(Array.isArray(readback.sources)&&readback.sources.length===expectedSources.length,"all original source bindings retained");
    for(const p of expectedSources){const rows=readback.sources.filter(x=>x.original_path===p.path);need(rows.length===1&&same(rows[0].pin,p)&&identityEqual(rows[0].saved.identity,pinIdentity(p)),"complete original source report binding "+p.path);}
    const run=jf("metadata-run.json"),job=jf("metadata-job.json"),artifact=jf("metadata-artifact.json"),zip=jf("complete-ZIP-identity.json");
    need(run.id===spec.run_id&&run.run_attempt===1&&run.head_sha===I.original_head&&run.path===spec.workflow_path&&run.status==="completed"&&run.conclusion==="failure","original failed experiment run identity");
    need(job.id===spec.job_id&&job.run_id===spec.run_id&&job.head_sha===I.original_head&&job.status==="completed"&&job.conclusion==="failure","original failed experiment job identity");
    need(artifact.id===spec.artifact.id&&artifact.name===spec.artifact.name&&artifact.size_in_bytes===spec.artifact.bytes&&artifact.digest==="sha256:"+spec.artifact.sha256&&artifact.expired===false&&artifact.workflow_run.id===spec.run_id&&artifact.workflow_run.head_sha===I.original_head,"original complete archive metadata");
    identity(zip,"complete original ZIP report");need(zip.bytes===spec.artifact.bytes&&zip.sha256===spec.artifact.sha256&&identityEqual(zip,readback.archive_identity),"whole ZIP reported identity");
    for(const [role,name]of [["run","metadata-run.json"],["job","metadata-job.json"],["artifact","metadata-artifact.json"]]){const rows=readback.metadata.filter(x=>x.role===role);need(rows.length===1&&identityEqual(rows[0].complete_file.identity,files.get(name).identity),"original complete metadata file report join");}
    need(Array.isArray(readback.analyses)&&readback.analyses.length>0,"retained complete original analyses");
   }else need(readback.status==="FAIL_ORIGINAL_FAILURE_RECOVERY"&&typeof readback.error==="string","actual diagnostic failure status and original error preserved");
   for(const cold of ["a","b"]){const name=cold+"-complete-analysis.json";if(!files.has(name))continue;
    const analysis=jf(name);need(analysis.schema==="heptatorch.original-retain-failure-analysis.v1"&&analysis.status==="PASS_ORIGINAL_FAILURE_BYTE_RECOVERY"&&analysis.case_id===spec.case_id,"original complete analysis identity");
    need(readback.analyses.filter(x=>same(x,analysis)).length===1,"original complete analysis equals readback entry");
    for(const key of ["original_expectation_changed","native_reexecuted","numerical_qualification"])need(analysis[key]===false,"original analysis no reexecution or qualification");
    const prefix=cold+"/",roles=[prefix+"failure.json",prefix+"transport/requests.frames.bin",prefix+"transport/responses.frames.bin"],missing=roles.filter(r=>!files.has(r));
    const observation={cold,complete_original_analysis_file:files.get(name).identity,complete_original_wire_verified:false,missing_console_roles:missing,actual_status_decimal:null,expected_status:4,original_owner_before:analysis.target_owner_before,original_owner_after:analysis.target_owner_after,owner_unchanged_reported_by_original_reader:analysis.target_owner_unchanged_proven,owner_raw_bytes_independently_verified:false,original_owner_limitation:analysis.target_owner_limitation};
    result.wire_observations.push(observation);
    if(missing.length){for(const role of missing)need(readback.console_omissions.some(x=>x.role===role),"missing complete wire role explicitly omitted by original reader");continue;}
    for(const role of roles){const file=files.get(role),member=spec.member_prefix+"nested-cases-"+cold+"/cases/"+spec.case_id+"/"+role.slice(prefix.length);need(file.original_member===member,"exact original ZIP member for complete wire evidence");const rows=readback.members.filter(x=>x.role===role);need(rows.length===1&&rows[0].original_member===member&&rows[0].selected_member_CRC_verified===true&&identityEqual(rows[0].complete_file.identity,file.identity),"original complete selected member and CRC report join");}
    const failure=jf(roles[0]),sent=wire(b64decode(files.get(roles[1]).complete_base64),"request"),got=wire(b64decode(files.get(roles[2]).complete_base64),"response");
    need(failure.frames===sent.length&&got.length===sent.length&&failure.complete_events.length===sent.length,"all original frames and events");
    const events=[];for(let n=0;n<sent.length;n++){const event=failure.complete_events[n],s=sent[n],g=got[n];need(event.frame===n+1,"contiguous original event frame");originalPair(s.body_identity,event.request,"request");originalPair(g.body_identity,event.response,"response");need(word(event.status,"event status").toString()===g.decoded.status_decimal,"original event status equals full response");if(own(event,"commands"))need(event.commands===s.decoded.complete_command_words_decimal.length,"original request command count");if(own(event,"pid"))need(event.pid===failure.pid,"original one process identity");
     if(own(event,"complete_records")){need(event.complete_records.length===g.decoded.records.length,"all original response records");for(let j=0;j<event.complete_records.length;j++){const r=event.complete_records[j],d=g.decoded.records[j];need(word(r.opcode,"record opcode").toString()===d.opcode_decimal&&word(r.value,"record value").toString()===d.value_decimal&&r.payload_hex===d.complete_payload_hex,"whole original response record data");}}
     const saved=analysis.complete_decoded_events[n];need(saved.frame===n+1&&saved.label===event.label&&word(saved.actual_status,"analysis status").toString()===g.decoded.status_decimal&&same(saved.expected_status,own(event,"expected_status")?event.expected_status:null),"analysis exact original event");
     need(saved.complete_records.length===g.decoded.records.length&&saved.complete_records.every((r,j)=>word(r.opcode,"saved record opcode").toString()===g.decoded.records[j].opcode_decimal&&word(r.value,"saved record value").toString()===g.decoded.records[j].value_decimal&&r.payload_hex===g.decoded.records[j].complete_payload_hex),"analysis complete original response records");need(identityEqual(saved.request_body,s.body_identity)&&identityEqual(saved.response_body,g.body_identity)&&identityEqual(saved.complete_request_frame,s.complete_frame_identity)&&identityEqual(saved.complete_response_frame,g.complete_frame_identity),"analysis complete frame/body identities");
     need(saved.complete_command_words.length===s.decoded.complete_command_words_decimal.length&&saved.complete_command_words.every((row,i)=>row.length===8&&row.every((v,j)=>word(v,"command word").toString()===s.decoded.complete_command_words_decimal[i][j])),"all original command u64 words");
     events.push({frame:n+1,label:event.label,expected_status:own(event,"expected_status")?event.expected_status:null,actual_status_decimal:g.decoded.status_decimal,complete_command_words_decimal:s.decoded.complete_command_words_decimal,complete_response_records:g.decoded.records,request_body:s.body_identity,response_body:g.body_identity,request_frame:s.complete_frame_identity,response_frame:g.complete_frame_identity});
    }
    need(analysis.complete_decoded_events.length===events.length,"entire original decoded event population");
    const targets=events.filter(x=>x.label===spec.case_id+"/retain-value");need(targets.length===1,"one original retain mismatch event");const target=targets[0],words=target.complete_command_words_decimal;
    need(target.frame===events.length&&words.length===1&&words[0][0]==="57"&&words[0].slice(3).join(",")==="2,0,0,0,0"&&target.expected_status===4&&target.actual_status_decimal!=="4","original terminal retain2 mismatch without changing expected status");
    need(typeof failure.traceback==="string"&&failure.traceback.includes("actual native status "+target.label),"original status-guard traceback");
    need(analysis.terminal_failure.frame===target.frame&&word(analysis.terminal_failure.actual_status,"terminal actual status").toString()===target.actual_status_decimal&&same(analysis.terminal_failure,analysis.complete_decoded_events[target.frame-1]),"original entire terminal analysis matches actual event");
    need(identityEqual(analysis.complete_original_failure,files.get(roles[0]).identity)&&identityEqual(analysis.complete_original_request_stream,files.get(roles[1]).identity)&&identityEqual(analysis.complete_original_response_stream,files.get(roles[2]).identity),"whole original failure and both streams bound to analysis");
    for(const e of events.slice(0,-1))if(e.expected_status!==null)need(word(e.expected_status,"earlier expected status").toString()===e.actual_status_decimal,"all earlier original status expectations");
    const before=failure.complete_owner_snapshots.filter(x=>x.label===target.label+"/before"),after=failure.complete_owner_snapshots.filter(x=>x.label===target.label+"/after");need(before.length===1&&before[0].frame===target.frame-1&&after.length<=1,"original exact before Owner and optional after");
    need(same(analysis.target_owner_before,before[0])&&same(analysis.target_owner_after,after.length?after[0]:null),"complete original before/after observations match analysis");
    if(after.length===0)need(analysis.target_owner_unchanged_proven===null&&typeof analysis.target_owner_limitation==="string","missing after Owner cannot prove rollback");
    else{const equal=["pointer","length","live","pid","identity"].every(k=>same(before[0][k],after[0][k]));need(analysis.target_owner_unchanged_proven===equal,"original whole Owner equality verdict retained");}
    need(analysis.complete_owner_snapshots.length===failure.complete_owner_snapshots.length&&analysis.complete_owner_snapshots.every((row,i)=>same(row.original,failure.complete_owner_snapshots[i])),"every original Owner observation retained");
    for(const row of analysis.complete_owner_snapshots){identity(row.saved_file,"original Owner saved identity");originalPair(row.saved_file,row.original.identity,"original Owner identity pair");need(row.original.path==="owner-cas/"+row.saved_file.sha256+".bin"&&row.original.length===row.saved_file.bytes&&row.original.pid===failure.pid,"original whole Owner content address, length and process");}
    observation.complete_original_wire_verified=true;observation.actual_status_decimal=target.actual_status_decimal;observation.complete_decoded_original_events=events;observation.complete_original_owner_observations=failure.complete_owner_snapshots;observation.original_failure_file=files.get(roles[0]).identity;observation.original_request_stream=files.get(roles[1]).identity;observation.original_response_stream=files.get(roles[2]).identity;
   }
   result.complete_original_files_preserved=true;result.decoder_completed=true;
   if(readback.status==="FAIL_ORIGINAL_FAILURE_RECOVERY")result.status="FAIL_ORIGINAL_DIAGNOSTIC_PRESERVED";
   else if(result.wire_observations.length!==readback.analyses.length||result.wire_observations.some(x=>!x.complete_original_wire_verified))result.status="PASS_COMPLETE_RECOVERY_REPORT_ONLY_MISSING_CONSOLE_WIRES";
   else result.status="PASS_COMPLETE_ORIGINAL_FAILURE_EVIDENCE_DECODED_ONLY";
  }catch(e){result.interpretation_errors.push({error:String(e.message)});}
  return result;
 }
 return {transport,decode,wire,strictJSON:json,base64Encode:b64encode,base64Decode:b64decode,bytesIdentity};
}
