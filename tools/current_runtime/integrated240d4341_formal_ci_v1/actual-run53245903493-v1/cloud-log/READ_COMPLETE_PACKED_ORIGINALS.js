function wholePackedOriginals(){
"use strict";
const V1="HEPTATORCH_COMPOSED_ALPHA_FULL65_TRANSPORT_V1 ",V2="HEPTATORCH_COMPOSED_ALPHA_FULL65_PACK_V2 ";
const CAP=8388608,ENCODED_CAP=16777216,COMPRESSED_CAP=16842752,LOG_CAP=25165824,CHUNK=24576;
const HEAD="a4e1554f4725edb98b9979d4bf8cb30694b83446",RUN="53245903493";
const LOG_PIN={bytes:1000134,sha256:"da11822e4ff7487f227894706a29164ff3e453feaa104fb80d5bdbb33898d86d",git_blob_sha:"307f7eb411f7dddcaa3be5d44dc66bf6559d365c"};
const ALLOWLIST=[
"control-preflight/REPORT.json","control-preflight/COMPLETE_TRANSFORM_TEMPLATE_REVIEW.json",
"preflight-process/REQUEST.json","preflight-process/TERMINAL.json","preflight-process/stdout","preflight-process/stderr",
"source-restore-process/REQUEST.json","source-restore-process/TERMINAL.json","source-restore-process/stdout","source-restore-process/stderr",
"tool-restore-process/REQUEST.json","tool-restore-process/TERMINAL.json","tool-restore-process/stdout","tool-restore-process/stderr",
"source-process/REQUEST.json","source-process/TERMINAL.json","source-process/stdout","source-process/stderr",
"prepare-native-process/REQUEST.json","prepare-native-process/TERMINAL.json","prepare-native-process/stdout","prepare-native-process/stderr",
"prepare-machine-process/REQUEST.json","prepare-machine-process/TERMINAL.json","prepare-machine-process/stdout","prepare-machine-process/stderr",
"final-process/REQUEST.json","final-process/TERMINAL.json","final-process/stdout","final-process/stderr",
"source/RESTORE_REPORT.json","tool-restore/RESTORE_REPORT.json",
"native/REQUEST.json","native/EXECUTION_STARTED.json","native/CGROUP_BEFORE.json","native/CGROUP_AFTER.json","native/CI_STAGE_REPORT.json",
"launch-log/native.stdout","launch-log/native.stderr","launch-log/native.exit-code","native-controls/PREPARE_REPORT.json",
"machine/REQUEST.json","machine/EXECUTION_STARTED.json","machine/CGROUP_BEFORE.json","machine/CGROUP_AFTER.json","machine/CI_STAGE_REPORT.json",
"launch-log/machine.stdout","launch-log/machine.stderr","launch-log/machine.exit-code","machine-controls/PREPARE_REPORT.json",
"native/result/REPORT.json","native/result/builder.stdout","native/result/builder.stderr","native/result/cold/build.json",
"machine-controls/COMPLETE_IMPORTED_CALL_CENSUS.json","machine-controls/result/REPORT.json",
"machine-controls/result/HANDOFF.json","machine-controls/result/ACTUAL_LOCAL65_ROLE_ADAPTER.json",
"machine-controls/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json","machine-controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib",
"final/REPORT.json"];
const CENSUS="log-transport/CENSUS.json";
function need(x,m){if(!x)throw Error(m);}
function obj(x){return x!==null&&typeof x==="object"&&!Array.isArray(x);}
function same(a,b){if(typeof a!==typeof b)return false;if(a===null||b===null||typeof a!=="object")return a===b;if(Array.isArray(a)!==Array.isArray(b))return false;const aa=Object.keys(a),bb=Object.keys(b);if(aa.length!==bb.length)return false;return aa.every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]));}
function fields(x,names){need(obj(x)&&same(Object.keys(x).sort(),names.slice().sort()),"exact JSON fields");}
function integer(x,lo,hi,n){need(typeof x==="number"&&Number.isSafeInteger(x)&&x>=lo&&x<=hi,"bounded integer "+n);}
function duration(x,hi,n){need(typeof x==="number"&&Number.isFinite(x)&&x>=0&&x<=hi,"bounded duration "+n);}
function strictParse(text){
 let p=0; const n=text.length;
 function ws(){while(p<n&&/[ \n\r\t]/.test(text[p]))p++;}
 function value(depth){
  need(depth<=256,"JSON nesting bound");ws();const ch=text[p];
  if(ch==='"'){const start=p++;let esc=false;for(;p<n;p++){const c=text[p];if(esc){esc=false;continue;}if(c==="\\"){esc=true;continue;}if(c==='"'){p++;return JSON.parse(text.slice(start,p));}need(c.charCodeAt(0)>=32,"JSON control char");}throw Error("unterminated string");}
  if(ch==="{"){p++;const out=Object.create(null);ws();if(text[p]==="}"){p++;return out;}for(;;){ws();need(text[p]==='"',"object key");const k=value(depth+1);need(!Object.hasOwn(out,k),"duplicate JSON key");ws();need(text[p++]===":","object colon");out[k]=value(depth+1);ws();const e=text[p++];if(e==="}")return out;need(e===",","object comma");}}
  if(ch==="["){p++;const out=[];ws();if(text[p]==="]"){p++;return out;}for(;;){out.push(value(depth+1));ws();const e=text[p++];if(e==="]")return out;need(e===",","array comma");}}
  for(const [word,v]of [["true",true],["false",false],["null",null]])if(text.startsWith(word,p)){p+=word.length;return v;}
  const m=/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/.exec(text.slice(p));need(m,"JSON literal");p+=m[0].length;
  if(!/[.eE]/.test(m[0])){const bi=BigInt(m[0]);if(bi>BigInt(Number.MAX_SAFE_INTEGER)||bi<BigInt(Number.MIN_SAFE_INTEGER))return bi;}
  const num=Number(m[0]);need(Number.isFinite(num),"finite JSON");return num;
 }
 const out=value(0);ws();need(p===n,"single complete JSON");return out;
}
function restore(raw,C,B){
 const tick=Date.now();
 function pin(a){const x=typeof a==="string"?C.bytes(a):a;return {bytes:x.length,sha256:B.sha256(x),git_blob_sha:B.gitsha(x)};}
 function pcheck(v,cap){fields(v,["bytes","sha256","git_blob_sha"]);integer(v.bytes,0,cap,"pin extent");need(typeof v.sha256==="string"&&/^[0-9a-f]{64}$/.test(v.sha256),"SHA256");need(typeof v.git_blob_sha==="string"&&/^[0-9a-f]{40}$/.test(v.git_blob_sha),"Git SHA");}
 function select(x,cap){const y={bytes:x.bytes,sha256:x.sha256,git_blob_sha:x.git_blob_sha};pcheck(y,cap);return y;}
 function match(a,w,cap){pcheck(w,cap);need(same(pin(a),w),"complete byte/hash identity");}
 function lines(text,prefix,github){
  need(text.endsWith("\n"),"complete final LF");const rows=[];let off=0,num=0;
  for(const line of text.match(/[^\n]*\n/g)||[]){num++;let content=line,start=off;
   if(github&&content.startsWith("\uFEFF")){content=content.slice(1);start+=3;need(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]+Z /.test(content),"BOM only before GitHub timestamp");}
   if(github&&!content.startsWith(prefix)){const t=/^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]+Z /.exec(content);if(t){content=content.slice(t[0].length);start+=t[0].length;}}
   const width=C.bytes(line).length,end=off+width;
   if(!content.startsWith(prefix)){need(github,"exact every inner line prefix");off=end;continue;}
   need(C.bytes(content).length<=65536&&content.endsWith("\n")&&!content.endsWith("\r\n"),"bounded canonical record line");
   const payload=content.slice(prefix.length,-1),v=strictParse(payload);need(obj(v),"object record");
   rows.push({v,loc:{line:num,line_begin:off,line_end:end,record_begin:start,json_begin:start+prefix.length,json_end:end-1},payload});
   off=end;
  }need(off===C.bytes(text).length,"every log byte accounted");return rows;
 }
 function chunk(row,cap,source){
  const x=row.v,s=x.base64;need(typeof s==="string"&&s.length<=4*Math.ceil(cap/3),"encoded chunk cap");
  const a=C.b64(s);need(C.to64(a)===s,"canonical base64");match(a,select(x,cap),cap);
  const token='"base64":"'+s+'"';need(row.payload.split(token).length===2,"unique exact base64 token");
  const begin=row.loc.json_begin+C.bytes(row.payload.slice(0,row.payload.indexOf(token))).length+10;
  const src=typeof source==="string"?C.bytes(source):source;
  need(C.utf8(src.subarray(begin,begin+s.length))===s,"exact source base64 byte range");
  return {a,loc:{...row.loc,base64_begin:begin,base64_end:begin+s.length}};
 }
 match(raw,LOG_PIN,LOG_CAP);const outer=lines(raw,V2,true);need(outer.length>=3&&outer.length<=Math.ceil(COMPRESSED_CAP/CHUNK)+2,"outer record population");
 const first=outer[0].v,last=outer.at(-1).v,common=["schema","encoding","raw_stdout","compressed","chunk_bytes","chunk_count","encoded_stdout_cap","decoded_original_cap"];
 fields(first,["record",...common]);fields(last,["record",...common,"whole_inner_stdout_roundtrip","CPU_seconds","wall_seconds","transport_complete"]);
 need(first.record==="PACK_BEGIN"&&last.record==="PACK_END","complete pack endpoints");need(common.every(k=>same(first[k],last[k])),"type-sensitive outer endpoint equality");
 need(first.schema==="heptatorch.integrated240d4341.exact-stdout-zlib-pack.v2"&&first.encoding==="zlib+base64","pack schema");
 integer(first.chunk_bytes,CHUNK,CHUNK,"outer chunk cap");integer(first.encoded_stdout_cap,ENCODED_CAP,ENCODED_CAP,"encoded cap");integer(first.decoded_original_cap,CAP,CAP,"decoded cap");
 pcheck(first.raw_stdout,ENCODED_CAP);pcheck(first.compressed,COMPRESSED_CAP);need(first.raw_stdout.bytes>0&&first.compressed.bytes>0,"nonempty streams");
 const nc=Math.ceil(first.compressed.bytes/CHUNK);integer(first.chunk_count,nc,nc,"outer chunk count");need(outer.length===nc+2,"whole packed population");
 const zipped=new Uint8Array(first.compressed.bytes),outerloc=[];let off=0;
 for(let j=0;j<nc;j++){const row=outer[j+1],x=row.v;fields(x,["record","sequence","offset","bytes","sha256","git_blob_sha","base64"]);need(x.record==="PACK_CHUNK","ordered pack chunk");integer(x.sequence,j,j,"sequence");integer(x.offset,off,off,"offset");const expect=Math.min(CHUNK,zipped.length-off);integer(x.bytes,expect,expect,"outer extent");const q=chunk(row,CHUNK,raw);zipped.set(q.a,off);outerloc.push({...q.loc,sequence:j,compressed_begin:off,compressed_end:off+q.a.length,...pin(q.a)});off+=q.a.length;}
 match(zipped,first.compressed,COMPRESSED_CAP);const innerBytes=C.inflate(zipped,first.raw_stdout.bytes);match(innerBytes,first.raw_stdout,ENCODED_CAP);const inner=C.utf8(innerBytes);need(same(pin(inner),pin(innerBytes)),"exact inner UTF8 roundtrip");
 need(last.transport_complete===true&&last.whole_inner_stdout_roundtrip===true,"producer pack completion");duration(last.CPU_seconds,30,"pack CPU");duration(last.wall_seconds,45,"pack wall");
 const rows=lines(inner,V1,false),begin=rows[0].v,end=rows.at(-1).v,shared=["head","run_id","attempt","census","original_file_count","decoded_original_bytes","decoded_total_with_census","decoded_transport_cap"];
 need(rows.length>=4&&rows.length<=Math.ceil(CAP/CHUNK)+3*(ALLOWLIST.length+1)+2,"inner population");
 fields(begin,["record",...shared,"decoded_original_cap"]);fields(end,["record",...shared,"all_final_whole_rereads","CPU_seconds","wall_seconds","transport_complete"]);
 need(begin.record==="TRANSPORT_BEGIN"&&end.record==="TRANSPORT_END","complete inner endpoints");need(shared.every(k=>same(begin[k],end[k])),"inner endpoint identity");
 need(begin.head===HEAD&&begin.run_id===RUN,"exact run/head");integer(begin.attempt,1,1,"attempt");integer(begin.decoded_original_cap,CAP,CAP,"inner original cap");integer(begin.decoded_transport_cap,CAP,CAP,"inner cap");pcheck(begin.census,65536);
 integer(begin.original_file_count,0,ALLOWLIST.length,"original count");integer(begin.decoded_original_bytes,0,CAP,"original total");integer(begin.decoded_total_with_census,1,CAP,"total with census");
 need(begin.decoded_total_with_census===begin.decoded_original_bytes+begin.census.bytes,"total with census");need(end.transport_complete===true&&end.all_final_whole_rereads===true,"complete producer inner end");duration(end.CPU_seconds,30,"inner CPU");duration(end.wall_seconds,45,"inner wall");
 const files=new Map(),frows=[];let cur=1,total=0;
 while(cur<rows.length-1){const srow=rows[cur],start=cur++,x=srow.v;fields(x,["record","path","bytes","sha256","git_blob_sha","chunk_count","chunk_bytes"]);need(x.record==="FILE_BEGIN"&&typeof x.path==="string"&&(ALLOWLIST.includes(x.path)||x.path===CENSUS)&&!files.has(x.path),"literal unique file begin");const h=select(x,CAP-total),count=Math.ceil(h.bytes/CHUNK);integer(x.chunk_bytes,CHUNK,CHUNK,"file chunk cap");integer(x.chunk_count,count,count,"file chunks");need(cur+count<rows.length-1,"full file before final");
  const body=new Uint8Array(h.bytes),locs=[];let pos=0;
  for(let j=0;j<count;j++){const crow=rows[cur++],v=crow.v;fields(v,["record","path","sequence","offset","bytes","sha256","git_blob_sha","base64"]);need(v.record==="FILE_CHUNK"&&v.path===x.path,"current file role");integer(v.sequence,j,j,"file sequence");integer(v.offset,pos,pos,"file offset");const extent=Math.min(CHUNK,h.bytes-pos);integer(v.bytes,extent,extent,"file extent");const q=chunk(crow,CHUNK,innerBytes);body.set(q.a,pos);locs.push({...q.loc,sequence:j,file_begin:pos,file_end:pos+q.a.length,...pin(q.a)});pos+=q.a.length;}
  const erow=rows[cur++],e=erow.v;fields(e,["record","path","bytes","sha256","git_blob_sha","chunk_count","EOF"]);need(e.record==="FILE_END"&&e.path===x.path&&e.EOF===true,"same file end and EOF");integer(e.chunk_count,count,count,"last file chunkcount");need(same(select(e,CAP-total),h),"whole file endpoint identity");match(body,h,CAP-total);files.set(x.path,body);total+=body.length;
  frows.push({path:x.path,...h,begin:srow.loc,chunks:locs,end:erow.loc,inner_record_begin:start,inner_record_end:cur,complete_contiguous_file_range:[0,body.length]});if(x.path===CENSUS)need(cur===rows.length-1,"census last");
 }
 need(cur===rows.length-1&&files.size===begin.original_file_count+1&&files.has(CENSUS),"complete file population");need(total===begin.decoded_total_with_census,"complete decoded total");match(files.get(CENSUS),begin.census,65536);
 const census=strictParse(C.utf8(files.get(CENSUS)));need(census.schema==="heptatorch.integrated240d4341.full65-ci.allowlisted-original-log-transport.v1"&&census.status==="PASS_EXACT_PRESENT_ORIGINAL_BYTES","census schema/status");
 need(census.head===HEAD&&census.run_id===RUN,"census head/run");integer(census.attempt,1,1,"census attempt");need(same(census.allowlist,ALLOWLIST),"literal whole61allowlist");
 const present=ALLOWLIST.filter(n=>files.has(n)),missing=ALLOWLIST.filter(n=>!files.has(n));need(same(census.missing,missing)&&same([...files.keys()],[...present,CENSUS]),"present/missing/order");
 integer(census.present_count,present.length,present.length,"present census count");integer(census.decoded_original_bytes,total-files.get(CENSUS).length,total-files.get(CENSUS).length,"census decoded total");integer(census.decoded_original_cap,CAP,CAP,"census cap");integer(census.chunk_bytes,CHUNK,CHUNK,"census chunk size");
 need(same(census.limits,{CPU_seconds:30,wall_seconds:45,RLIMIT_AS_bytes:268435456,nice:19}),"original transport limits");
 need(census.all_source_capsule_and_environment_reads_excluded_from_output===true&&census.missing_roles_are_not_success===true&&census.native_reexecuted===false&&census.stage_qualification_inherited===false,"original transport scope");pcheck(census.controller,65536);pcheck(census.checkout_manifest,262144);
 need(Array.isArray(census.files)&&census.files.length===present.length,"census complete population");
 for(let j=0;j<present.length;j++){const x=census.files[j];fields(x,["path","bytes","sha256","git_blob_sha","physical_decimal_strings"]);need(x.path===present[j],"census role order");match(files.get(x.path),select(x,CAP),CAP);need(Array.isArray(x.physical_decimal_strings)&&x.physical_decimal_strings.length===7&&x.physical_decimal_strings.every(v=>typeof v==="string"&&/^-?(0|[1-9][0-9]*)$/.test(v)),"original physical decimal strings");}
 const index={schema:"heptatorch.integrated240d4341.independent-cloud-log-byte-inverse.v1",original_log:pin(raw),outer:{compressed:pin(zipped),inner:pin(innerBytes),records:outer.length,chunks:outerloc,begin:outer[0].loc,end:outer.at(-1).loc,producer_terminal:last},inner:{records:rows.length,files:frows,begin:rows[0].loc,end:rows.at(-1).loc,producer_terminal:end},run_id:RUN,head:HEAD,attempt:1,original_file_count:present.length,census_count:1,decoded_bytes:total,missing,original_census_rewritten:false,native_or_CI_executed:false,original_local_reader_terminal:"PENDING_READBACK",cloud_runtime_limits:"Cloud V8 observed elapsed only; no claim of original Python resource gate",elapsed_milliseconds:Date.now()-tick};
 return {files,inner:innerBytes,index,parse:strictParse};
}
return {restore,strictParse,ALLOWLIST,HEAD,RUN,LOG_PIN};
}
