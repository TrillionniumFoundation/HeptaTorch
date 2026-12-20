async function recoverTensor3908Final436(tools,load,store){
 "use strict";const guard="T3908RECV:LAST436_ONCE";
 if(load(guard))throw Error("Last436 single attempt already recorded; read-only recovery only.");
 const U=new Function(load("R1071:identity"))(),parseJSON=new Function(load("R1071:json"))();
 const input=parseJSON(load("T3908RECV:last436-actual-input")).value,prefix=input.output_prefix;
 const codec=new Function(load("R1071:codec"))(),UTF8=new Function(load("R1071:utf8")+";return createStrictUtf8;")()();
 const sha=new Function(load("R1071:streamsha")+";return createStreamingSHA256;")()();
 const Strict=new Function(load("T3908RECV:source:strict12")+";return createShort32FailureReceiver;")()(U.identity,codec,parseJSON,sha);
 const git=raw=>new Function("return ("+load("R1071:git-code")+");")()(raw,U);
 function exact(raw,p){const q=U.identity(raw);if(q.bytes!==p.bytes||q.sha256!==p.sha256)throw Error("whole immutable source/input "+p.blob_sha);}
 exact(load("T3908RECV:last436-program"),input.program);
 exact(load("T3908RECV:last436-START"),input.execution_start);
 exact(load("T3908RECV:last436-original-line"),input.original_line);
 for(const[k,p]of Object.entries(input.dependencies))exact(k==="strict12"?load("T3908RECV:source:strict12"):load("R1071:"+k),p);
 const io=[],published=[];
 const tracked={};
 for(const name of ["mcp__codex_apps__github_fetch_blob","mcp__codex_apps__github_create_blob"]){
  tracked[name]=async args=>{
   const row={ordinal:io.length,tool:name,status:"STARTED",request:name.endsWith("create_blob")?
    {repository_full_name:args.repository_full_name,encoding:args.encoding,complete_input_identity:U.identity(args.content),expected_git_blob_sha:git(args.content)}:args};
   io.push(row);store("T3908RECV:last436-IO",io);
   try{const response=await tools[name](args);row.status="COMPLETE_TOOL_RESPONSE";row.complete_tool_response=response;
    store("T3908RECV:last436-IO",io);return response;
   }catch(e){row.status=name.endsWith("create_blob")?"UNKNOWN_CREATE_OUTCOME":"THROWN_READ_ERROR";
    row.complete_exception={name:e.name,message:e.message,stack:e.stack};store("T3908RECV:last436-IO",io);throw e;}
  };
 }
 const root=JSON.parse(load("R1071:root-tools")),get=k=>k==="identityCode"?load("R1071:identity"):k==="gitBlobShaCode"?load("R1071:git-code"):k==="repo"?"TrillionniumFoundation/HeptaTorch":load(k);
 const saveWith=new Function("tools","load","store",root.freeze_source+";return rootFreeze;")(tracked,get,store);
 async function save(path,raw){
  store("T3908RECV:last436-complete-save-intent",{path,raw,identity:U.identity(raw),expected_git_blob_sha:git(raw)});
  const row=await saveWith(prefix+"/"+path,raw,"T3908RECV:LAST436_FREEZE");published.push(row);store("T3908RECV:last436-publication",published);return row;
 }
 const terminalSave=new Function("tools","load","store",root.freeze_source+";return rootFreeze;")(tools,get,store);
 store(guard,{status:"STARTED_EXPLICIT_NEW_SINGLE436_REDECODE",START:input.execution_start});
 let out;
 try{
  const rows=Strict.records(load("T3908RECV:last436-original-line"));if(rows.length!==1)throw Error("exact single original JSON record");
  rows[0].line=input.original_line_number;
  const p=input.original_file.complete_parts[0],v=rows[0].value;
  if(input.original_file.ordinal!==10||input.original_file.path!=="workflow-context.json"||p.start!==0||p.end!==436
    ||p.chunk_count!==1||p.encoded_characters!==352||v.original_member!=="tensor-baseline/workflow-context.json.part-0")throw Error("fixed last original436-byte stream");
  const d=Strict.decodeChunks(rows,p.member,p.role,p.raw_identity,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304});
  store("T3908RECV:last436-decoded-complete-byte-array",Array.from(d.bytes));
  const chars="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let base64="";
  for(let i=0;i<d.bytes.length;i+=3){const a=d.bytes[i],b=d.bytes[i+1]||0,c=d.bytes[i+2]||0;
   base64+=chars[a>>>2]+chars[((a&3)<<4)|(b>>>4)]+(i+1<d.bytes.length?chars[((b&15)<<2)|(c>>>6)]:"=")+(i+2<d.bytes.length?chars[c&63]:"=");}
  store("T3908RECV:last436-decoded-complete-base64",base64);
  if(git(base64)!=="171eeb326ca00e3dd2ad365a753fe20055051175")throw Error("same exact Git blob intended by first failed GET");
  const part=await save("original/workflow-context.part-0.base64",base64),raw=UTF8.decode(d.bytes);
  exact(raw,input.original_file.complete_identity);const plain=await save("original/workflow-context.json",raw),context=parseJSON(raw).value;
  const expected={GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_SHA:"ba964ac3f2253999718dddbaacbc9ef7a310a905",
   GITHUB_REF:"refs/heads/hia/continuation-20261215",GITHUB_RUN_ID:"50558465958",GITHUB_RUN_ATTEMPT:"1",GITHUB_JOB:"receive",
   GITHUB_WORKFLOW_REF:"TrillionniumFoundation/HeptaTorch/.github/workflows/hia-public-tensor3908-original-report-receive.yml@refs/heads/hia/continuation-20261215"};
  if(Object.keys(context).length!==7||Object.entries(expected).some(([k,v])=>context[k]!==v))throw Error("complete original receiver context fields");
  out={schema:"heptatorch.tensor3908.final436-original-recovery.v1",status:"PASS_EXACT_FINAL436_ORIGINAL_METADATA_ONLY",
   original_single_attempt_failure:input.original_failure,prior_readonly404:input.original_404,
   original_whole_log:input.original_log,original_line:input.original_line,line_number:input.original_line_number,
   complete_original_file:input.original_file,complete_transport_proof:d.proof,complete_original_context:context,
   actual_redecode_scope:{streams:1,chunks:1,raw_bytes:436,encoded_characters:352,redecoding_this_single_stream_disclosed:true,other_manifest_or_metadata_streams_decoded:0},
   canonical_base64:part,complete_plain_original:plain,complete_publication:published,
   first_attempt_status_unchanged:"FAIL_SINGLE_METADATA_RECEIPT_ATTEMPT",original_receiver_status_unchanged:"failure",
   original_ZIP_read:false,native_reexecuted:false,Torch_reexecuted:false,window2_started:false};
 }catch(e){out={schema:"heptatorch.tensor3908.final436-original-recovery.v1",status:"FAIL_SEPARATE_LAST436_ATTEMPT",
  complete_error:{name:e.name,message:e.message,stack:e.stack},complete_durable_publication:published,
  original_failure_retained:true,original_ZIP_read:false,native_reexecuted:false,window2_started:false};}
 const raw=JSON.stringify(out,null,2)+"\n";store("T3908RECV:last436-complete-result",raw);
 store(guard,{status:out.status,START:input.execution_start});
 const ioRaw=JSON.stringify({schema:"heptatorch.tensor3908.final436-complete-IO.v1",complete_events:io,final_IO_and_result_publication_separately_bound:true},null,2)+"\n";
 store("T3908RECV:last436-complete-IO",ioRaw);
 const ioPin=await terminalSave(prefix+"/complete-IO.json",ioRaw,"T3908RECV:LAST436_FREEZE");
 const resultPin=await terminalSave(prefix+"/complete-result.json",raw,"T3908RECV:LAST436_FREEZE");
 store("T3908RECV:last436-pin:IO",ioPin);store("T3908RECV:last436-pin:result",resultPin);
 return {status:out.status,result:resultPin,IO:ioPin,publication:published,error:out.complete_error||null};
}