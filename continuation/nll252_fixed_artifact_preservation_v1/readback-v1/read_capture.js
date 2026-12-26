function createFixedControlArtifactReadback(H) {
"use strict";
const SOURCE={"program":{"path":"continuation/nll252_fixed_artifact_preservation_v1/preserve_artifact.py","blob_sha":"1475a28a52cc6cbd8163d615e75babe02cd52357","bytes":46845,"sha256":"038d1ced5325dfeeedba5e4fcf8a6ccfd4f91a84ddf6cf91f0958f3e318ad207"},"input":{"path":"continuation/nll252_fixed_artifact_preservation_v1/input.json","blob_sha":"84371bfcf2fb5ae2ee015da49640d0ed3cd67012","bytes":5541,"sha256":"1a7fb249f859902085899ee48c241516d78597f5e0cfd76f8f80d8167cf174c8"},"tests":{"path":"continuation/nll252_fixed_artifact_preservation_v1/test_preserve_artifact.py","blob_sha":"95bb335696e8fe8e32cd82871b33bd3d70765517","bytes":9664,"sha256":"a2168aa01d8f1e98a8b747ae384b3114134690ce3142df1c9761eed28ed6c51b"},"workflow":{"path":".github/workflows/hia-nll252-fixed-artifact-preservation.yml","blob_sha":"0df009dc7b421cba01374d18d81e3ce0ed07a150","bytes":11328,"sha256":"ee267ed54540ed85df0eff62a1e32fe1820e4ebf267055c9063c7cfe76e6d386"},"original_transport":{"path":"continuation/actual_nll252_control_source_readback_v1/actual-run51854646639-job160315310151/root-original-plain-readback-v1/bodies/11-TRANSPORT.json/0000.utf8.txt","blob_sha":"2a2da3b76439adfbb7cd2513bd8160b42ee5f224","bytes":6353,"sha256":"793b6512806ee5828aef87c2232e2bfcd7f7495c9700726ffb5146ca319b9ec1"},"original_emitter":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py","blob_sha":"64e56fb15d933d104233e480540e03350797e108","bytes":17618,"sha256":"f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"}};
const LIBRARIES={"strict_integer_codec":{"blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"},"gzip_decoder":{"blob_sha":"004596938dc3331a1357e644cb56e78acadb3e8a","bytes":10717,"path":"continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/read_common_profile.js","sha256":"31f87d8ad87cacbaa458e03754d320d323df27479d3a54d965202ea7bc0aa29f"},"console_decoder":{"blob_sha":"530240b2e16903718fa0d9f3b27ac82278c58690","bytes":6160,"path":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/decode_complete_console.js","sha256":"7494f9a8de06d4a5ad8a1c657ae858261901ba52acc7dda97c556e0f3da7f6a6"}};
const FIXED={"repository":"TrillionniumFoundation/HeptaTorch","target":{"run_id":51854646639,"job_id":160315310151,"run_attempt":1,"head_sha":"cd4adaa41fc2beef457808b97828b4003c0c4d51","branch":"hia/continuation-20261215","workflow_path":".github/workflows/hia-nll252-control-source-extraction.yml","job_name":"source-control-extraction","conclusion":"failure","workflow_name":"HIA NLL original control source extraction"},"artifact":{"id":17881670740,"name":"nll252-control-source-51854646639-1","bytes":465349,"sha256":"bc4d628e76d0ea468742efe2c63070041b541d5a330f43d999c6209d8a0caa3e"},"original_transport":{"path":"continuation/actual_nll252_control_source_readback_v1/actual-run51854646639-job160315310151/root-original-plain-readback-v1/bodies/11-TRANSPORT.json/0000.utf8.txt","blob_sha":"2a2da3b76439adfbb7cd2513bd8160b42ee5f224","bytes":6353,"sha256":"793b6512806ee5828aef87c2232e2bfcd7f7495c9700726ffb5146ca319b9ec1"},"original_emitter":{"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py","blob_sha":"64e56fb15d933d104233e480540e03350797e108","bytes":17618,"sha256":"f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"},"expected_files":[{"path":"TRANSPORT.json","blob_sha":"2a2da3b76439adfbb7cd2513bd8160b42ee5f224","bytes":6353,"sha256":"793b6512806ee5828aef87c2232e2bfcd7f7495c9700726ffb5146ca319b9ec1"},{"path":"diagnostics/ADMISSION.json","blob_sha":"ed32a4f39d4d0dcf0883c68955573d57a1e23787","bytes":17516,"sha256":"58c314373b42d7f46534d5ebdfeb7de19e0201c0b1c0b11f0d1d27d7863569e9"},{"path":"diagnostics/SUPERVISION.json","blob_sha":"a87cb9f3ba1cbf12c37b0483ccfe3a6ed6e38cbe","bytes":2936,"sha256":"f0784a711060f3a40041db9a571c8679625bba8fc228bc27826c7a3280d2dfe2"},{"path":"diagnostics/extractor.stderr","blob_sha":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},{"path":"diagnostics/extractor.stdout","blob_sha":"cf59e46dcfaffe1c7651f32c39b27b4bac8f2763","bytes":352,"sha256":"e140da6b896f0230157e64306a75475c0a727f866ef13fcc099dc41af5f5a10d"},{"path":"selected/EXTRACTION.json","blob_sha":"cd404edef868ce49ddc7aecb7fdbffff75a2e23b","bytes":80828,"sha256":"5c8bfe8fedaf0feff2193f25f430bf64d05e953c8a3c6a79027bfe1fe83a81a2"},{"path":"selected/QUALIFICATION_INDEX.json","blob_sha":"7eb4d0b6e6566902ab491d2cb87760ef6b06aad3","bytes":5571,"sha256":"5701b34aab02c58e1c7766fb1c917109c2a40155e5625cf198f4a5a98788bba2"},{"path":"selected/SOURCE_METADATA.json","blob_sha":"90d1c347ca3591df10217d2b6157bd9b02ed3c3a","bytes":2608709,"sha256":"99055c95d1adc82c5822e9f4f90db49a5952bdf0c980c1fff1701986a3e9c6e0"},{"path":"selected/controls/CONTROL_SEMANTIC_LOCK.json","blob_sha":"cf6bd6885f2be850f3e8ba0b30e65f9075ed13c4","bytes":275874,"sha256":"cc95411fbaee935c1f00cfc3143a3239184fbb71c4ec65a9895234ff08496234"},{"path":"selected/controls/PLAN.json","blob_sha":"a9649dffdee858e5af1dacb707041fd2cac24d11","bytes":276644,"sha256":"1e6917c43801a7be33d50e6cbcccbd1080c71045c699891e9db876bff065a1f3"},{"path":"selected/controls/comparator.py","blob_sha":"940be8fbbba9eb0cd87d248145a7f1d0d5b4f3d9","bytes":3279,"sha256":"5d1b0d0ee8ef12d32259c05d891f17409c853344dd7a96efb521032f6603f05c"},{"path":"selected/controls/worker.py","blob_sha":"8684cb5d211d521802e6dad4088b57e7b5c7c726","bytes":10564,"sha256":"e0dfde0c2f167045fdcbd330e326f86f51cce6477b89b47e00c2c8aca395c4d8"}],"limits":{"physical_part_bytes":400000,"packet_and_console_bytes":2097152,"API_response_bytes":2097152,"stream_block_bytes":65536,"work_seconds":1200,"socket_seconds":30,"storage_redirects":4,"original_file_count":12,"original_total_bytes":3288626}};

const PREFIX="fixed-control-artifact/",LIMIT=2097152,PIECE=400000,SCHEMA="heptatorch.fixed-control-artifact-original-preservation.v1";
const STAT=["st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"];
const METHODS=["test_complete_files_empty_and_parts","test_path_policy","test_duplicate_member","test_symlink_encryption_and_method","test_crc_failure","test_archive_identity_failure","test_member_identity_and_size_failure","test_storage_headers_and_URL_gate"];
function need(ok,message){if(!ok)throw Error("fixed-Control-artifact-readback: "+message);}
function object(x){return x!==null&&typeof x==="object"&&!Array.isArray(x);}
function same(a,b){
 if(typeof a!==typeof b)return false;if(Object.is(a,b))return true;
 if(a===null||b===null||typeof a!=="object"||Array.isArray(a)!==Array.isArray(b))return false;
 const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
 return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
}
function keys(x,ks,label){need(object(x)&&same(Object.keys(x).sort(),ks.slice().sort()),label+": exact fields");}
function integer(x,lo,hi,label){need(typeof x==="number"&&Number.isSafeInteger(x)&&!Object.is(x,-0)&&x>=lo&&x<=hi,label+": safe integer");return x;}
function exactInteger(x,label){
 if(typeof x==="number")return BigInt(integer(x,Number.MIN_SAFE_INTEGER,Number.MAX_SAFE_INTEGER,label));
 keys(x,["__exact_decimal_integer__"],label);need(typeof x.__exact_decimal_integer__==="string"&&/^-?(?:0|[1-9][0-9]*)$/.test(x.__exact_decimal_integer__),label+": exact decimal");
 return BigInt(x.__exact_decimal_integer__);
}
function id(x,max=Number.MAX_SAFE_INTEGER){
 need(object(x)&&typeof x.blob_sha==="string"&&/^[0-9a-f]{40}$/.test(x.blob_sha)&&typeof x.sha256==="string"&&/^[0-9a-f]{64}$/.test(x.sha256),"complete three identities");
 integer(x.bytes,0,max,"identity bytes");return{blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256};
}
function exactID(x,max=Number.MAX_SAFE_INTEGER){keys(x,["blob_sha","bytes","sha256"],"exact identity");return id(x,max);}
function equalID(a,b){return same(id(a),id(b));}
function relative(p,label){need(typeof p==="string"&&p.length>0&&!p.startsWith("/")&&!p.includes("\\")&&!p.includes("\0")&&p.split("/").every(x=>x!==""&&x!=="."&&x!=="..")&&H.utf8(p).length<=4096,label+": relative path");return p;}
function absolute(p,label){need(typeof p==="string"&&p.startsWith("/")&&!p.includes("\\")&&!p.includes("\0")&&p.slice(1).split("/").every(x=>x!==""&&x!=="."&&x!==".."),label+": absolute path");return p;}
function physical(v,p,mode,label){
 keys(v,STAT,label);for(const k of STAT)exactInteger(v[k],label+"."+k);
 const m=exactInteger(v.st_mode,label+".mode");
 need((m&61440n)===32768n&&(mode===null||(m&4095n)===BigInt(mode))&&exactInteger(v.st_nlink,label+".nlink")===1n&&exactInteger(v.st_size,label+".size")===BigInt(p.bytes),label+": recorded regular single-link complete file");
 for(const k of ["st_dev","st_ino","st_uid","st_gid"])need(exactInteger(v[k],label+"."+k)>=0n,label+": nonnegative identifier");
}
function fact(v,p,path,mode,label){keys(v,["path","blob_sha","bytes","sha256","physical"],label);need(v.path===path&&equalID(v,p),label+": exact path and identity");physical(v.physical,p,mode,label+".physical");}
async function whole(IO,pin,inventory,max=1048576){
 id(pin,max);relative(pin.path,"immutable input");const raw=await IO.read(pin);
 need(typeof raw==="string"&&equalID(H.identity(raw),pin),"whole immutable input "+pin.path);
 inventory.set(pin.path+":"+pin.blob_sha,{path:pin.path,...id(pin)});return raw;
}
function untimestamp(s){return s.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"").replace(/\r$/,"");}

function allowedRole(role){return typeof role==="string"&&role.startsWith(PREFIX)&&/^(?:parts\/[0-9a-f]{40}\.utf8|MANIFEST\.json|RECEIPT\.json|FAILURE\.json)$/.test(role.slice(PREFIX.length));}
function collectPackets(terminal,codec){
 const groups=[],byRole=new Map(),payload=[],finite=[];let active=null,wireBytes=0,partCount=0,lastPiece="",phase=0;
 for(const rawLine of terminal.split("\n")){
  const line=untimestamp(rawLine);
  if(line.startsWith("{")&&line.includes('"heptatorch.fixed-control-artifact.finite.v1"')){
   const parsed=codec.parseBody(line);need(parsed.unsafe_integer_lexemes.length===0,"finite result safe integers");
   finite.push({value:parsed.value,raw:line+"\n",identity:H.identity(line+"\n")});
  }
  if(!line.startsWith("OWNED_LEAF-"))continue;
  const match=/^OWNED_LEAF-(COMPLETE|PART|INDEX_ONLY|MISSING) (.*)$/.exec(line);need(match,"recognized packet kind");
  const parsed=codec.parseBody(match[2]),v=parsed.value,kind=match[1];
  need(object(v)&&allowedRole(v.role),"fixed role only");
  need(kind==="COMPLETE"||kind==="PART","no INDEX or MISSING substitution");
  need(parsed.unsafe_integer_lexemes.length===0,"safe wire integers");
  for(let j=0;j<line.length;j++)need(line.charCodeAt(j)<128,"packet ASCII");
  wireBytes+=H.utf8(line+"\n").length;need(wireBytes<=LIMIT,"whole2MiB packet budget");
  if(kind==="COMPLETE"){
   need(!active||active.parts_seen===active.header.parts,"complete prior role before next header");need(!byRole.has(v.role),"one header per role");
   const name=v.role.slice(PREFIX.length),max=(name==="RECEIPT.json"||name==="FAILURE.json")?65536:PIECE;
   if(v.encoding===undefined)keys(v,["role","identity","parts"],"raw header");
   else{keys(v,["role","identity","parts","encoding","encoded_identity","compression_level","gzip_mtime"],"gzip header");
    need(v.encoding==="gzip"&&v.compression_level===9&&v.gzip_mtime===0,"original gzip9/mtime0");exactID(v.encoded_identity,LIMIT);}
   exactID(v.identity,max);const encoded=v.encoding===undefined?v.identity:v.encoded_identity;
   integer(v.parts,1,Math.max(1,Math.ceil(LIMIT/24576)),"part count");need(v.parts===Math.max(1,Math.ceil(encoded.bytes/24576)),"original24576 splitting");
   if(name.startsWith("parts/")){need(phase===0&&name>lastPiece,"strict ordered physical parts");lastPiece=name;}
   else if(name==="MANIFEST.json"){need(phase===0&&lastPiece!=="","manifest after pieces");phase=1;}
   else if(name==="RECEIPT.json"){need(phase===1,"receipt after manifest");phase=2;}
   else{need(groups.length===0&&phase===0,"failure sole role");phase=3;}
   active={role:v.role,header:v,parts_seen:0,wire_bytes:0,lines:[]};groups.push(active);byRole.set(v.role,active);
  }else{
   keys(v,["role","index","bytes","sha256","base64"],"PART");need(active&&active.role===v.role&&active.parts_seen<active.header.parts,"noninterleaved part");
   integer(v.index,0,active.header.parts-1,"part index");need(v.index===active.parts_seen,"strict ordinal/nonduplicate");
   const wire=active.header.encoding===undefined?active.header.identity:active.header.encoded_identity,expected=wire.bytes===0?0:Math.min(24576,wire.bytes-v.index*24576);
   integer(v.bytes,0,24576,"part bytes");need(v.bytes===expected&&typeof v.sha256==="string"&&/^[0-9a-f]{64}$/.test(v.sha256),"part declared size/hash");
   need(typeof v.base64==="string"&&v.base64.length===4*Math.ceil(v.bytes/3)&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(v.base64),"canonical base64 part");
   const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
   if(v.base64.endsWith("=="))need((a.indexOf(v.base64[v.base64.length-3])&15)===0,"two-pad zero bits");
   else if(v.base64.endsWith("="))need((a.indexOf(v.base64[v.base64.length-2])&3)===0,"one-pad zero bits");
   active.parts_seen++;active.wire_bytes+=v.bytes;partCount++;
  }
  active.lines.push(line);if(v.role!==PREFIX+"RECEIPT.json")payload.push(line);
 }
 need(finite.length<=1,"one actual finite result");const complete=groups.filter(g=>g.parts_seen===g.header.parts);
 for(const g of complete){const wire=g.header.encoding===undefined?g.header.identity:g.header.encoded_identity;need(g.wire_bytes===wire.bytes,"complete encoded length");}
 const payloadRaw=payload.length?payload.join("\n")+"\n":"";
 return{groups,byRole,wireBytes,partCount,phase,finite:finite[0]||null,all_groups_complete:complete.length===groups.length,
  payload_packet_bytes:H.utf8(payloadRaw).length,payload_packet_identity:H.identity(payloadRaw),
  decoder_input:complete.flatMap(g=>g.lines).join("\n")+(complete.length?"\n":"")};
}
async function capturedTerminal(IO,capturePin,I,codec,inventory){
 const T=I.target;
 keys(T,["repository","ref","head_sha","run_id","job_id","run_attempt","workflow_path","workflow_name","job_name","capture_prefix"],"new target");
 need(T.repository==="TrillionniumFoundation/HeptaTorch"&&T.ref==="refs/heads/hia/continuation-20261215"&&/^[0-9a-f]{40}$/.test(T.head_sha)&&T.workflow_path===SOURCE.workflow.path&&T.workflow_name==="Preserve fixed NLL Control artifact originals"&&T.job_name==="preserve-fixed-control-artifact"&&["push","workflow_dispatch"].includes(I.event),"exact new storage CI");
 integer(T.run_id,1,Number.MAX_SAFE_INTEGER,"run");integer(T.job_id,1,Number.MAX_SAFE_INTEGER,"job");need(T.run_attempt===1,"one first attempt");
 need(typeof T.capture_prefix==="string"&&T.capture_prefix.endsWith("/"+T.head_sha+"/"+T.job_id+"/"),"exact capture head/job prefix");relative(T.capture_prefix.slice(0,-1),"capture prefix");
 need(capturePin.path===T.capture_prefix+"capture.json","exact registered capture");
 const raw=await whole(IO,capturePin,inventory),cap=codec.parseBody(raw).value;
 need(cap.schema==="heptatorch.actual-completed-job.capture.v1"&&cap.run===T.run_id&&cap.job===T.job_id&&cap.head===T.head_sha&&cap.run_attempt===T.run_attempt&&cap.workflow_path===T.workflow_path&&cap.job_name===T.job_name&&cap.status==="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION"&&cap.qualification_claimed===false&&cap.log_GET_count===1&&cap.maximum_log_GETs===1&&cap.observed_run_status==="completed","sole complete new capture authority");
 need(typeof cap.original_run_conclusion==="string"&&typeof cap.original_job_conclusion==="string"&&Array.isArray(cap.original_failure_steps),"complete actual conclusion fields");
 need(object(cap.intent),"fixed one-GET intent pin");
 need(cap.intent.path===T.capture_prefix+"capture-intent.json","exact capture intent placement");
 const intentRaw=await whole(IO,cap.intent,inventory),intent=codec.parseBody(intentRaw).value;
 validateCaptureIntent(intent,T,I.event,cap);
 const terminal=cap.terminal;need(terminal&&terminal.storage==="complete-UTF8-parts"&&Array.isArray(terminal.parts),"complete terminal physical parts");
 id(terminal.identity,I.reader_limits.terminal_bytes);need(terminal.parts.length>0&&terminal.parts.length<=I.reader_limits.terminal_parts,"bounded terminal parts");
 need(terminal.manifest.path.startsWith(T.capture_prefix),"manifest in exact capture");
 const mr=await whole(IO,terminal.manifest,inventory),m=codec.parseBody(mr).value;
 need(m.schema==="heptatorch.complete-UTF8-physical-parts.v1"&&equalID(m.whole_identity,terminal.identity)&&same(m.parts,terminal.parts)&&m.whole_forward_join_verified===true&&m.partial_body_not_substituted===true,"whole terminal manifest");
 let offset=0;const chunks=[],seen=new Set();
 for(let n=0;n<terminal.parts.length;n++){const r=terminal.parts[n];id(r.pin,PIECE);need(r.ordinal===n&&r.byte_offset===offset&&r.pin.path.startsWith(T.capture_prefix)&&!seen.has(r.pin.path),"distinct ordered terminal part");
  seen.add(r.pin.path);chunks.push(await whole(IO,r.pin,inventory,PIECE));offset+=r.pin.bytes;}
 const text=chunks.join("");chunks.length=0;need(offset===terminal.identity.bytes&&equalID(H.identity(text),terminal.identity),"entire raw terminal before normalization");
 return{raw:text,capture:cap,intent,intent_raw:intentRaw,terminal_identity:id(terminal.identity),manifest_pin:terminal.manifest};
}
const CRC_TABLE=Uint32Array.from({length:256},(_,n)=>{
 let value=n;for(let bit=0;bit<8;bit++)value=((value>>>1)^((value&1)?0xedb88320:0))>>>0;
 return value;
});
function crc32(input){
 let value=0xffffffff;
 for(const byte of input)value=(CRC_TABLE[(value^byte)&255]^(value>>>8))>>>0;
 return (value^0xffffffff)>>>0;
}

function logical(desc,expected,rows,parts,G,used,scope){
 keys(desc,["logical_path","original_identity","encoding","encoded_identity","parts","original_bytes_not_reserialized"],"logical descriptor");
 relative(desc.logical_path,"logical path");need(desc.logical_path===expected.path&&equalID(desc.original_identity,expected)&&desc.original_bytes_not_reserialized===true,"original whole logical identity");
 exactID(desc.original_identity,2608709);exactID(desc.encoded_identity,4*Math.ceil(2608709/3));
 need(["utf-8","base64"].includes(desc.encoding)&&Array.isArray(desc.parts)&&desc.parts.length>0,"explicit logical encoding/parts");
 const strings=[];let offset=0;
 for(let n=0;n<desc.parts.length;n++){
  const r=desc.parts[n];keys(r,["index","encoded_offset","encoded_bytes","physical"],"logical piece");
  integer(r.encoded_offset,0,desc.encoded_identity.bytes,"piece offset");integer(r.encoded_bytes,0,PIECE,"piece bytes");
  need(r.index===n&&r.encoded_offset===offset&&object(r.physical)&&same(parts.get(r.physical.path),r.physical),"exact complete physical descriptor");
  const b=rows.get(r.physical.path);need(b&&typeof b.raw==="string"&&equalID(b.identity,r.physical.identity)&&b.identity.bytes===r.encoded_bytes,"full physical body");
  if(desc.encoded_identity.bytes!==0)need(r.encoded_bytes>0,"no empty piece in nonempty body");
  else need(n===0&&desc.parts.length===1&&r.encoded_bytes===0,"one actual empty piece");
  strings.push(b.raw);used.add(r.physical.path);offset+=r.encoded_bytes;
 }
 const encoded=strings.join("");strings.length=0;need(offset===desc.encoded_identity.bytes&&equalID(H.identity(encoded),desc.encoded_identity),"all ordered encoded bytes");
 let bytes,body;
 if(desc.encoding==="utf-8"){need(!encoded.includes("\0"),"producer NUL text uses base64");bytes=H.utf8(encoded);body={encoding:"utf8",raw:encoded};}
 else{need(encoded.length===4*Math.ceil(desc.original_identity.bytes/3),"canonical base64 logical length");bytes=G.decodeBase64(encoded);body={encoding:"base64",base64:encoded};}
 need(equalID(H.identity(bytes),expected),"all original bytes and three identities");
 return{path:desc.logical_path,role:PREFIX+"original/"+desc.logical_path,identity:id(expected),bytes_preserved:true,original_bytes_not_reserialized:true,
  immutable_Git_blob_created:false,...body,crc32:crc32(bytes).toString(16).padStart(8,"0")};
}
function apiPaths(){
 const b="/repos/TrillionniumFoundation/HeptaTorch/actions/";
 return{run:b+"runs/51854646639/attempts/1",jobs:b+"runs/51854646639/attempts/1/jobs?per_page=100&page=1",job:b+"jobs/160315310151",artifact:b+"artifacts/17881670740",archive:b+"artifacts/17881670740/zip"};
}
function utc(s){
 need(typeof s==="string","UTC string");const m=/^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d{1,9}))?Z$/.exec(s);need(m,"whole UTC timestamp");
 const ms=Date.parse(m[1]+"Z");need(Number.isSafeInteger(ms)&&new Date(ms).toISOString().slice(0,19)===m[1],"valid exact UTC date");
 return BigInt(ms)*1000000n+BigInt((m[2]||"").padEnd(9,"0"));
}
function validateAPIs(values,M,API){
 const T=FIXED.target,A=FIXED.artifact,{run,jobs,job,artifact}=values;keys(values,["run","jobs","job","artifact"],"four complete APIs");
 need(run.id===T.run_id&&run.run_attempt===1&&run.head_sha===T.head_sha&&run.head_branch===T.branch&&run.name===T.workflow_name&&run.status==="completed"&&run.conclusion==="failure"&&run.event==="push","exact original failed run");
 need([T.workflow_path,T.workflow_path+"@"+T.branch,T.workflow_path+"@refs/heads/"+T.branch].includes(run.path)&&run.repository.full_name===FIXED.repository&&run.head_repository.full_name===FIXED.repository,"original workflow and repository");
 need(exactInteger(run.repository.id,"repository id")>0n&&same(run.head_repository.id,run.repository.id),"nonfork repository ids");
 need(jobs.total_count===1&&Array.isArray(jobs.jobs)&&jobs.jobs.length===1,"one complete attempt-specific job");
 for(const k of ["id","run_id","head_sha","head_branch","workflow_name","name","status","conclusion","started_at","completed_at","steps"])need(same(jobs.jobs[0][k],job[k]),"attempt and direct complete job agree "+k);
 need(job.id===T.job_id&&job.run_id===T.run_id&&job.head_sha===T.head_sha&&job.head_branch===T.branch&&job.workflow_name===T.workflow_name&&job.name===T.job_name&&job.status==="completed"&&job.conclusion==="failure","exact original failed job");
 need(artifact.id===A.id&&artifact.name===A.name&&artifact.expired===false&&artifact.size_in_bytes===A.bytes&&artifact.digest==="sha256:"+A.sha256,"exact artifact size/digest/liveness");
 const ar=artifact.workflow_run;
 need(ar.id===T.run_id&&ar.head_sha===T.head_sha&&ar.head_branch===T.branch&&same(ar.repository_id,run.repository.id)&&same(ar.head_repository_id,run.head_repository.id)&&artifact.archive_download_url==="https://api.github.com"+apiPaths().archive,"exact artifact original association");
 const created=utc(artifact.created_at);
 need(utc(run.run_started_at)<=created&&created<=utc(run.updated_at)&&utc(job.started_at)<=created&&created<=utc(job.completed_at),"artifact within original attempt");
 const binding={repository:FIXED.repository,...T,artifact:{...A},metadata_only_does_not_grant_numerical_qualification:true};
 need(same(M.metadata_binding,binding),"recorded metadata binding exact");
 const J=M.HTTP_journal,paths=apiPaths();need(Array.isArray(J)&&J.length>=6&&J.length<=9,"four metadata, one endpoint, one-to-four storage requests");
 const names=["run","jobs","job","artifact"];
 for(let n=0;n<4;n++){const r=J[n];keys(r,["method","api_path","authorization_host","status","complete","response_identity"],"metadata HTTP record");
  need(r.method==="GET"&&r.api_path===paths[names[n]]&&r.authorization_host==="api.github.com"&&r.status===200&&r.complete===true&&equalID(r.response_identity,API[n].identity),"complete fixed API GET");}
 keys(J[4],["method","api_path","authorization_host","status","complete"],"archive endpoint");
 need(same(J[4],{method:"GET",api_path:paths.archive,authorization_host:"api.github.com",status:302,complete:true}),"one exact archive redirect");
 for(let n=5;n<J.length;n++){const r=J[n],last=n===J.length-1;
  keys(r,last?["method","storage_host","authorization_sent","signed_URL_saved","status","complete","downloaded_bytes","original_archive_verified"]:["method","storage_host","authorization_sent","signed_URL_saved","status"],"storage record");
  need(r.method==="GET"&&typeof r.storage_host==="string"&&/^[a-z0-9.-]+$/.test(r.storage_host)&&[".blob.core.windows.net",".actions.githubusercontent.com",".githubusercontent.com"].some(s=>r.storage_host.endsWith(s))&&r.authorization_sent===false&&r.signed_URL_saved===false,"unauthenticated storage host record");
  if(last)need(r.status===200&&r.complete===true&&r.downloaded_bytes===A.bytes&&r.original_archive_verified===true,"one entire archive body");
  else need([301,302,303,307,308].includes(r.status),"bounded intermediate storage redirect");
 }
 need(M.archive_endpoint_requests===1&&M.archive_body_requests===1,"exact endpoint/body once counts");
 return{complete_API_bodies:4,original_failed_run_preserved:true,archive_endpoint_requests:1,archive_body_requests:1,ZIP_body_independently_read_here:false};
}

function validateManifest(M,I,rows,G,codec,originalTransport,parsedJSON){
 keys(M,["schema","status","original_target","original_artifact","original_transport","current_context","fixed_inputs","metadata_binding","archive","ZIP_audit","original_files","original_file_count","original_bytes","complete_API_records","physical_parts","HTTP_journal","archive_endpoint_requests","archive_body_requests","storage","qualification"],"complete manifest");
 need(M.schema===SCHEMA+".manifest"&&M.status==="ALL_TWELVE_ORIGINAL_BYTES_VERIFIED"&&same(M.original_target,FIXED.target)&&same(M.original_artifact,FIXED.artifact)&&same(M.original_transport,SOURCE.original_transport)&&M.original_file_count===12&&M.original_bytes===3288626,"fixed complete manifest domain");
 const C=M.current_context,T=I.target;
 keys(C,["GITHUB_REPOSITORY","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_EVENT_NAME","GITHUB_WORKSPACE"],"new actual context");
 need(C.GITHUB_REPOSITORY===T.repository&&C.GITHUB_SHA===T.head_sha&&C.GITHUB_RUN_ID===String(T.run_id)&&C.GITHUB_RUN_ATTEMPT===String(T.run_attempt)&&C.GITHUB_JOB===T.job_name&&C.GITHUB_EVENT_NAME===I.event,"actual new preservation context");
 const workspace=absolute(C.GITHUB_WORKSPACE,"workspace"),scope=workspace+"/fixed-control-artifact-preservation-"+T.run_id+"-"+T.run_attempt,repository=workspace+"/preservation-package";
 const inputPins=[SOURCE.input,SOURCE.program,SOURCE.original_transport,SOURCE.original_emitter];
 need(Array.isArray(M.fixed_inputs)&&M.fixed_inputs.length===4,"four complete producer inputs");
 for(let n=0;n<4;n++)fact(M.fixed_inputs[n],inputPins[n],repository+"/"+inputPins[n].path,null,"fixed physical input "+n);
 need(same(M.storage,{physical_part_bytes:PIECE,complete_local_parts:true,Git_blobs_already_created:false,original_bytes_not_reserialized:true,binary_encoding:"canonical-base64"}),"exact storage policy");
 need(same(M.qualification,{old_console_status:"FAIL_SOURCE_RETURN",old_console_2MiB_gate_unchanged:true,original_executables_run:false,native_numeric_SOURCE_PyTorch_qualification:false}),"unchanged old failure/qualification");
 need(Array.isArray(M.physical_parts)&&M.physical_parts.length>0,"complete physical roster");
 const parts=new Map();
 for(const p of M.physical_parts){
  keys(p,["path","identity","physical"],"physical part");exactID(p.identity,PIECE);
  need(p.path==="parts/"+p.identity.blob_sha+".utf8"&&!parts.has(p.path),"unique part path from complete identity");
  const row=rows.get(p.path);need(row&&typeof row.raw==="string"&&equalID(row.identity,p.identity),"actual complete part");
  physical(p.physical,p.identity,256,"recorded readonly part");parts.set(p.path,p);
 }
 const actualParts=[...rows.keys()].filter(p=>p.startsWith("parts/")).sort();need(same(actualParts,[...parts.keys()].sort()),"all and only manifest physical bodies");
 need(Array.isArray(M.original_files)&&M.original_files.length===12&&Array.isArray(M.complete_API_records)&&M.complete_API_records.length===4,"twelve originals and four APIs");
 const used=new Set(),originals=[];
 for(let n=0;n<12;n++)originals.push(logical(M.original_files[n],FIXED.expected_files[n],rows,parts,G,used,scope));
 need(originals.reduce((s,r)=>s+r.identity.bytes,0)===3288626,"all original bytes census");
 const prior=originals.find(r=>r.path==="TRANSPORT.json");need(prior.encoding==="utf8"&&prior.raw===originalTransport,"original complete failed TRANSPORT bytes");
 const priorValue=codec.parseBody(prior.raw);
 need(priorValue.value.status==="FAIL_SOURCE_RETURN"&&priorValue.value.source_extraction_complete===true&&priorValue.value.console_complete===false&&priorValue.value.original_whole_file_packet_limit_bytes===LIMIT,"original failed console remains failed");
 parsedJSON.push({path:"TRANSPORT.json",identity:prior.identity,unsafe_integer_lexemes:priorValue.unsafe_integer_lexemes});
 const API=[],values={},names=["run","jobs","job","artifact"];
 for(let n=0;n<4;n++){
  const d=M.complete_API_records[n],name="metadata/"+names[n]+".json";exactID(d.original_identity,LIMIT);
  const row=logical(d,{path:name,...id(d.original_identity)},rows,parts,G,used,scope);need(row.encoding==="utf8","API complete UTF8 original");
  const parsed=codec.parseBody(row.raw);values[names[n]]=parsed.value;
  parsedJSON.push({path:name,identity:row.identity,unsafe_integer_lexemes:parsed.unsafe_integer_lexemes});API.push(row);
 }
 need(same([...used].sort(),[...parts.keys()].sort()),"no omitted or orphan physical part");

 const expectedArchive={...id(M.archive),bytes:FIXED.artifact.bytes,sha256:FIXED.artifact.sha256};need(equalID(M.archive,expectedArchive),"recorded complete archive size and SHA256");
 fact(M.archive,expectedArchive,scope+"/original-artifact.zip",256,"recorded whole archive");
 const Z=M.ZIP_audit;keys(Z,["archive","audit","originals"],"ZIP audit");need(same(Z.archive,M.archive),"same archive after all member reads");
 const a=Z.audit;
 keys(a,["total_entries","regular_files","directory_entries","declared_uncompressed_bytes","complete_central_directory_record_stream_sha256","all_original_names_types_duplicates_and_ancestors_checked","all_member_CRC_and_size_checked","CRC_checked_members","CRC_checked_bytes","selected_files","selected_original_bytes","unselected_content_not_published"],"whole ZIP audit fields");
 integer(a.total_entries,12,15,"ZIP entries");integer(a.directory_entries,0,3,"directory records");
 need(a.regular_files===12&&a.total_entries===12+a.directory_entries&&a.declared_uncompressed_bytes===3288626&&/^[0-9a-f]{64}$/.test(a.complete_central_directory_record_stream_sha256)&&a.all_original_names_types_duplicates_and_ancestors_checked===true&&a.all_member_CRC_and_size_checked===true&&a.CRC_checked_members===a.total_entries&&a.CRC_checked_bytes===3288626&&a.selected_files===12&&a.selected_original_bytes===3288626&&a.unselected_content_not_published===true,"recorded complete original ZIP audit");
 need(Array.isArray(Z.originals)&&Z.originals.length===12,"all original physical facts");
 const offsets=new Set();
 for(let n=0;n<12;n++){
  const v=Z.originals[n],expected=FIXED.expected_files[n],r=originals[n];
  keys(v,["zip_member","original_identity","recovered_path","recovered_physical","zip_entry","original_bytes_retained"],"original member fact");
  need(v.zip_member===expected.path&&equalID(v.original_identity,expected)&&v.recovered_path===scope+"/selected/"+expected.path&&v.original_bytes_retained===true,"complete original physical placement");
  physical(v.recovered_physical,expected,256,"original recovered physical");
  const e=v.zip_entry;keys(e,["path","directory","bytes","compressed_bytes","compression","CRC32","external_attr","flags","header_offset"],"ZIP entry");
  need(e.path===expected.path&&e.directory===false&&e.bytes===expected.bytes&&[0,8].includes(e.compression)&&typeof e.CRC32==="string"&&/^[0-9a-f]{8}$/.test(e.CRC32)&&e.CRC32===r.crc32,"whole original bytes/CRC independently recomputed");
  integer(e.compressed_bytes,0,FIXED.artifact.bytes,"compressed bytes");integer(e.external_attr,0,4294967295,"ZIP attrs");integer(e.flags,0,65535,"ZIP flags");integer(e.header_offset,0,FIXED.artifact.bytes-1,"ZIP header");
  need((e.flags&1)===0&&[0,32768].includes((Math.floor(e.external_attr/65536))&61440)&&!offsets.has(e.header_offset),"regular unencrypted unique header");offsets.add(e.header_offset);
 }
 const apiCheck=validateAPIs(values,M,API);
 return{originals,API,parts,scope,apiCheck,ZIP_recorded_audit:a,all_twelve_original_bytes_recomputed:true,all_four_API_bodies_recomputed:true,ZIP_archive_body_retrieved_in_this_readback:false};
}
function validateReceipt(R,M,manifestRow,framing){
 keys(R,["schema","status","original_target","original_artifact","manifest","original_file_count","original_bytes","physical_part_count","payload_packet_bytes","console_limit_bytes","old_console_failure_unchanged","original_executables_run","native_numeric_SOURCE_PyTorch_qualification"],"complete receipt");
 need(R.schema===SCHEMA+".receipt"&&R.status==="PASS_FIXED_ARTIFACT_ORIGINAL_BYTES_ONLY"&&same(R.original_target,FIXED.target)&&same(R.original_artifact,FIXED.artifact)&&equalID(R.manifest,manifestRow.identity)&&R.original_file_count===12&&R.original_bytes===3288626&&R.physical_part_count===M.physical_parts.length&&R.payload_packet_bytes===framing.payload_packet_bytes&&R.console_limit_bytes===LIMIT&&R.old_console_failure_unchanged===true&&R.original_executables_run===false&&R.native_numeric_SOURCE_PyTorch_qualification===false,"exact receipt and payload wire count");
 need(framing.phase===2&&framing.all_groups_complete&&framing.wireBytes<=LIMIT,"complete ordered success packet EOF");
}
function validateFinite(row){
 if(!row)return{present:false,complete_pass:false};
 const v=row.value;keys(v,["schema","status","program","methods","tests_run","failures","errors","skipped","expected_failures","unexpected_successes","production_archive_downloaded","original_code_executed","native_numeric_SOURCE_PyTorch_qualification"],"finite result");
 need(v.schema==="heptatorch.fixed-control-artifact.finite.v1"&&same(v.program,SOURCE.program)&&same(v.methods,METHODS)&&["PASS_EIGHT_FINITE_CHECKS","INCOMPLETE"].includes(v.status)&&v.production_archive_downloaded===false&&v.original_code_executed===false&&v.native_numeric_SOURCE_PyTorch_qualification===false,"fixed finite domain");
 for(const k of ["tests_run","failures","errors","skipped","expected_failures","unexpected_successes"])integer(v[k],0,k==="tests_run"?8:Number.MAX_SAFE_INTEGER,"finite "+k);
 const ok=v.tests_run===8&&["failures","errors","skipped","expected_failures","unexpected_successes"].every(k=>v[k]===0);
 need((v.status==="PASS_EIGHT_FINITE_CHECKS")===ok,"actual finite success iff all8/no skip/xfail");
 return{present:true,complete_pass:ok,value:v,raw:row.raw,identity:row.identity};
}

function validateCaptureIntent(v,T,event,cap){
 keys(v,["schema","repository","run","job","head","workflow_path","job_name","prefix","maximum_log_GETs","qualification_claimed","run_metadata","job_metadata","interrupted_after_intent_requires_transport_stop_without_retry"],"complete one-GET intent");
 need(v.schema==="heptatorch.actual-completed-job.one-GET-intent.v1"&&v.repository===T.repository&&v.run===T.run_id&&v.job===T.job_id&&v.head===T.head_sha&&v.workflow_path===T.workflow_path&&v.job_name===T.job_name&&v.prefix===T.capture_prefix&&v.maximum_log_GETs===1&&v.qualification_claimed===false&&v.interrupted_after_intent_requires_transport_stop_without_retry===true,"fixed current capture intent");
 const r=v.run_metadata,j=v.job_metadata;
 need(r.id===T.run_id&&r.head_sha===T.head_sha&&r.head_branch==="hia/continuation-20261215"&&r.name===T.workflow_name&&r.path===T.workflow_path&&r.event===event&&r.run_attempt===T.run_attempt&&r.status==="completed"&&r.repository.full_name===T.repository&&r.head_repository.full_name===T.repository,"whole current run metadata");
 need(j.id===T.job_id&&j.run_id===T.run_id&&j.head_sha===T.head_sha&&j.head_branch==="hia/continuation-20261215"&&j.workflow_name===T.workflow_name&&j.name===T.job_name&&j.run_attempt===T.run_attempt&&j.status==="completed"&&Array.isArray(j.steps),"whole current job metadata");
 need(r.conclusion===cap.original_run_conclusion&&j.conclusion===cap.original_job_conclusion&&same(j.steps.filter(s=>s.conclusion==="failure"),cap.original_failure_steps),"capture conclusions and complete failure steps match intent");
}
function validateRegistration(R,I){
 need(R.schema==="heptatorch.actual-fixed-Control-artifact-preservation-target.v1"&&R.status==="REGISTERED_REAL_TARGET"&&same(R.target,I.target)&&R.repository===I.target.repository&&R.ref===I.target.ref,"registered exact target");
 const T=I.target;
 need(same(R.spec,{run:T.run_id,job:T.job_id,head:T.head_sha,workflow_path:T.workflow_path,job_name:T.job_name,prefix:T.capture_prefix}),"registered exact spec6");
 for(const k of ["program","input","tests","workflow"])need(same(R[k],SOURCE[k]),"registered source pin "+k);
 need(same(R.original_Control_target,FIXED.target)&&same(R.original_artifact,FIXED.artifact)&&same(R.once_download_intent,I.download_intent)&&R.maximum_log_GETs===1&&R.maximum_original_reader_invocations===1&&R.old_Control_log_and_reader_remain_CLOSED===true&&R.original_Control_FAIL_SOURCE_RETURN_unchanged===true,"fixed artifact and once boundary");
 const r=R.observed_run_metadata,j=R.observed_job_metadata;
 need(r.id===T.run_id&&r.head_sha===T.head_sha&&r.name===T.workflow_name&&r.path===T.workflow_path&&r.event===I.event&&r.run_attempt===1&&r.head_branch==="hia/continuation-20261215","registered run");
 need(j.id===T.job_id&&j.run_id===T.run_id&&j.head_sha===T.head_sha&&j.name===T.job_name&&j.workflow_name===T.workflow_name&&j.run_attempt===1,"registered job");
 need(R.activation_publication.commit===T.head_sha,"registered activation");
}
function validateDownloadIntent(D){
 need(D.schema==="heptatorch.root.fixed-Control-artifact-one-download-intent.v1"&&D.status==="RESERVED_FOR_SINGLE_REVIEWED_WORKFLOW_ACTIVATION_NO_AUTOMATIC_RERUN"&&same(D.original_target,FIXED.target)&&same(D.artifact,FIXED.artifact)&&same(D.program,SOURCE.program)&&same(D.input,SOURCE.input)&&same(D.workflow,SOURCE.workflow),"original once reservation");
 need(D.maximum_archive_endpoint_GETs_across_this_root_task===1&&D.maximum_archive_body_streams_across_this_root_task===1&&D.counts_are_pre_activation_not_claims_about_later_execution===true&&D.on_attempted_or_unknown_download==="CLOSED_NO_AUTOMATIC_RETRY_OR_WORKFLOW_RERUN"&&D.old_Control_log_and_entry_CLOSED===true&&D.old_Power_or_other_CLOSED_calls_permitted===false&&D.qualification_granted===false,"unchanged once limits");
}
function validateInput(I,C){
 keys(I,["schema","reader_program","source","libraries","original_target","original_artifact","expected_originals","transport_limits","reader_limits","registered_target","download_intent","target","event","capture","actual_execution_claimed"],"reader input");
 need(I.schema==="heptatorch.fixed-Control-artifact-readback.input.v1"&&I.capture===null&&I.actual_execution_claimed===false&&same(I.source,SOURCE)&&same(I.libraries,LIBRARIES)&&same(I.original_target,FIXED.target)&&same(I.original_artifact,FIXED.artifact)&&same(I.expected_originals,FIXED.expected_files),"fixed reader input");
 need(same(I.transport_limits,{packet_bytes:LIMIT,console_bytes:LIMIT,physical_part_bytes:PIECE,manifest_bytes:PIECE,receipt_bytes:65536})&&same(I.reader_limits,{terminal_bytes:33554432,terminal_parts:128}),"unchanged complete transport limits");
 need(C.schema===SCHEMA+".input"&&same(C.fixed,FIXED)&&same(C.program,SOURCE.program)&&same(C.qualification_boundary,{old_console_failure_unchanged:true,original_executables_never_run:true,native_numeric_SOURCE_PyTorch_qualification:false}),"whole producer input");
 need(C.limits.selected_member_bytes===2608709&&C.limits.selected_total_bytes===3288626&&C.limits.max_zip_members===15&&C.limits.max_zip_uncompressed_bytes===3288626&&C.limits.max_selected_files===12&&C.limits.part_bytes===PIECE&&C.limits.work_seconds===1200&&C.limits.receipt_bytes===65536&&C.limits.api_response_bytes===LIMIT,"fixed producer limits");
 need(I.target!==null&&I.registered_target!==null&&I.download_intent!==null&&["push","workflow_dispatch"].includes(I.event),"bound target required");
}

async function read(IO,inputPin,capturePin){
 need(IO&&typeof IO.read==="function","read-only immutable IO");
 const inventory=new Map(),inputRaw=await whole(IO,inputPin,inventory);
 const strictRaw=await whole(IO,LIBRARIES.strict_integer_codec,inventory);
 const codec=Function(strictRaw+";return createStoppedDiagnosticSourceDecoder;")()(H),parsedInput=codec.parseBody(inputRaw),I=parsedInput.value;
 need(parsedInput.unsafe_integer_lexemes.length===0&&I.target!==null,"safe complete bound input");
 const sourceNames=Object.keys(SOURCE),results=await Promise.allSettled(sourceNames.map(k=>whole(IO,SOURCE[k],inventory)));
 const sourceRaw={};for(let n=0;n<results.length;n++){if(results[n].status!=="fulfilled")throw results[n].reason;sourceRaw[sourceNames[n]]=results[n].value;}
 const C=codec.parseBody(sourceRaw.input).value;validateInput(I,C);
 const selfRaw=await whole(IO,I.reader_program,inventory);
 need(selfRaw.includes("function createFixedControlArtifactReadback(H)")&&selfRaw.includes("const SOURCE="),"whole supplied reader source");
 const registeredRaw=await whole(IO,I.registered_target,inventory),R=codec.parseBody(registeredRaw).value;validateRegistration(R,I);
 const reservationRaw=await whole(IO,I.download_intent,inventory),reservation=codec.parseBody(reservationRaw).value;validateDownloadIntent(reservation);
 const libraryResults=await Promise.allSettled([whole(IO,LIBRARIES.gzip_decoder,inventory),whole(IO,LIBRARIES.console_decoder,inventory)]);
 for(const v of libraryResults)if(v.status!=="fulfilled")throw v.reason;
 const G=Function("return ("+libraryResults[0].value+"\n)")()(H),D=Function(libraryResults[1].value+";return decoderFactory;")()(H,G);
 const captured=await capturedTerminal(IO,capturePin,I,codec,inventory),framing=collectPackets(captured.raw,codec);
 captured.raw="";
 const decoded=D.decode(framing.decoder_input,"OWNED_LEAF");framing.decoder_input="";
 for(const g of framing.groups)g.lines.length=0;
 need(decoded.indexes.length===0&&decoded.missing.length===0&&decoded.binary.length===0,"all physical pieces and manifest/receipt are whole UTF8");
 const rows=new Map();
 for(const r of decoded.rows){need(r.role.startsWith(PREFIX)&&!rows.has(r.role.slice(PREFIX.length)),"one whole body per role");rows.set(r.role.slice(PREFIX.length),r);}
 const finite=validateFinite(framing.finite);
 need(framing.wireBytes+(finite.present?finite.identity.bytes:0)<=LIMIT,"complete packet plus finite stdout within unchanged2MiB");
 const parsedJSON=[],getJSON=path=>{
  const row=rows.get(path);need(row&&typeof row.raw==="string","required whole JSON "+path);
  const parsed=codec.parseBody(row.raw);parsedJSON.push({path,identity:row.identity,unsafe_integer_lexemes:parsed.unsafe_integer_lexemes});return parsed.value;
 };
 let manifest=null,restored=null,receipt=null,failure=null;
 if(rows.has("MANIFEST.json")){manifest=getJSON("MANIFEST.json");restored=validateManifest(manifest,I,rows,G,codec,sourceRaw.original_transport,parsedJSON);}
 if(rows.has("RECEIPT.json")){need(restored!==null,"receipt requires all originals and APIs");receipt=getJSON("RECEIPT.json");validateReceipt(receipt,manifest,rows.get("MANIFEST.json"),framing);}
 if(rows.has("FAILURE.json")){
  need(rows.size===1&&framing.phase===3,"standalone explicit failure");failure=getJSON("FAILURE.json");
  need(failure.schema===SCHEMA+".receipt"&&["FAIL_FIXED_ARTIFACT_PRESERVATION","FAIL_CONSOLE_LIMIT"].includes(failure.status)&&failure.old_console_failure_unchanged===true&&failure.native_numeric_SOURCE_PyTorch_qualification===false,"preserved explicit storage failure");
  if(failure.status==="FAIL_CONSOLE_LIMIT")need(failure.original_bytes_verified===true&&failure.console_complete===false&&failure.unchanged_console_limit_bytes===LIMIT&&failure.no_INDEX_fallback===true,"unchanged overbudget failure");
  else need(failure.complete===false&&failure.original_executables_run===false&&typeof failure.error==="string","explicit incomplete storage error");
 }
 const job=captured.intent.job_metadata;
 const requiredSteps=["Check out only the fixed preservation inputs","Verify five complete identities before imports or execution","Check finite transport cases and preserve one exact artifact","Retain the original archive members and complete new diagnostics"];
 const stepSuccess=requiredSteps.every(name=>{const matched=job.steps.filter(s=>s.name===name);return matched.length===1&&matched[0].status==="completed"&&matched[0].conclusion==="success";});
 const stoppedSuccess=captured.capture.original_run_conclusion==="success"&&captured.capture.original_job_conclusion==="success"&&captured.capture.original_failure_steps.length===0&&stepSuccess;
 const complete=restored!==null&&receipt!==null&&finite.complete_pass&&stoppedSuccess&&framing.all_groups_complete&&failure===null;
 const rawBodies=[];
 for(const [path,r]of rows){
  const physical=path.startsWith("parts/");
  rawBodies.push({path:(physical?"physical/":"transport/")+path,role:r.role,logical_path:path,identity:id(r.identity),encoding:"utf8",raw:r.raw,
   domain:physical?"returned_physical_piece":"returned_manifest_or_receipt",wire_encoding:r.wire_encoding||"raw",encoded_identity:r.encoded_identity||null,
   bytes_preserved:true,identity_does_not_imply_published_blob:true});
 }
 if(restored){
  for(const b of restored.originals)rawBodies.push({...b,path:"originals/"+b.path,logical_path:b.path,domain:"original_artifact_file"});
  for(const b of restored.API)rawBodies.push({...b,path:"current_API/"+b.path.slice("metadata/".length),logical_path:b.path,domain:"complete_current_API_body"});
 }
 if(finite.present)rawBodies.push({path:"current-finite-result.json",role:"finite-result",identity:finite.identity,encoding:"utf8",raw:finite.raw,domain:"actual_finite_result",bytes_preserved:true,identity_does_not_imply_published_blob:true});
 const availability=FIXED.expected_files.map(p=>({path:p.path,expected_identity:id(p),availability:restored?"WHOLE_ORIGINAL_BYTES":"NOT_RECONSTRUCTED",body_verified:restored!==null}));
 return{
  schema:"heptatorch.fixed-Control-artifact-complete-readback.v1",
  status:complete?"PASS_COMPLETE_FIXED_ARTIFACT_ORIGINAL_BYTES_READBACK":"INCOMPLETE_FIXED_ARTIFACT_ORIGINAL_BYTES_READBACK",
  input:{path:inputPin.path,...id(inputPin)},program:I.reader_program,target:I.target,registered_target:I.registered_target,download_intent:I.download_intent,
  capture:{path:capturePin.path,...id(capturePin)},capture_intent:captured.capture.intent,complete_terminal:captured.terminal_identity,terminal_manifest:captured.manifest_pin,
  source:SOURCE,libraries:LIBRARIES,whole_inputs:[...inventory.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),
  original_target:FIXED.target,original_artifact:FIXED.artifact,
  actual_conclusions:{run:captured.capture.original_run_conclusion,job:captured.capture.original_job_conclusion,failure_steps:captured.capture.original_failure_steps,all_four_steps_success:stepSuccess},
  finite_result:finite.present?{value:finite.value,identity:finite.identity,complete_pass:finite.complete_pass}:finite,
  framing:{packet_bytes:framing.wireBytes,payload_packet_bytes:framing.payload_packet_bytes,payload_packet_identity:framing.payload_packet_identity,part_count:framing.partCount,role_count:framing.groups.length,whole_body_count:rows.size,complete_EOF:framing.all_groups_complete,packet_limit:LIMIT,physical_body_limit:PIECE,complete_application_stream_bound_enforced_by_fixed_workflow:true,all_stderr_bytes_independently_separated_from_job_log:false},
  manifest,receipt,failure,availability,
  restored:restored?{original_files:restored.originals.map(b=>({path:b.path,identity:b.identity,crc32:b.crc32,encoding:b.encoding})),complete_API_bodies:restored.API.map(b=>({path:b.path,identity:b.identity})),original_count:12,original_bytes:3288626,API_count:4,recorded_ZIP_audit:restored.ZIP_recorded_audit,api_check:restored.apiCheck}:null,
  raw_bodies:rawBodies,raw_body_count:rawBodies.length,exact_json_integer_lexemes:parsedJSON,
  qualification:{complete_fixed_original_storage_only:complete,all_original_bytes_verified:restored!==null,old_Control_console_status:"FAIL_SOURCE_RETURN",old_console_2MiB_gate_unchanged:true,original_executables_run:false,old_252_qualification_transferred:false,native_numeric_SOURCE_PyTorch_qualification:false,new_population:false,ZIP_archive_or_live_physical_files_independently_read_here:false,source_reported_ZIP_checks_distinct_from_console_original_bytes:true},
  invocation:{this_new_reader_called:true,old_reader_or_CLOSED_entry_called:false,Actions_log_or_archive_API_called:false,root_must_enforce_once_and_persist_all_raw_bodies:true,ref_or_workflow_changed:false}
 };
}
return Object.freeze({read});
}

