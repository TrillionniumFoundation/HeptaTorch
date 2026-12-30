// Execute only after root's review. This performs transport, never process launch.
// Resume by executing these exact bytes again; all chunk requests remain immutable.
const PLAN={"schema":"r54.c8fd.sgd276.exact-archive-transport.v1","source":{"host":"desktop","path":"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/sgd276-exact-baseline-recovery-v1/COMPLETE_BASELINE.tar.xz","bytes":7316948,"sha256":"0e529b17dadfc100c60bd91c21ded7212f4670366e2b5e2336feeaa23d0fcc99","version":"2050:59835593:7316948:1798586021810527419:1798586021810527419"},"destination":{"host":"ai395","path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-sgd276-b7c2-baseline-v1.tar.xz","bytes":7316948,"sha256":"0e529b17dadfc100c60bd91c21ded7212f4670366e2b5e2336feeaa23d0fcc99","expected_version":"absent"},"upload_id":"r54-sgd276-b7c2-archive-0e529b17-v1","chunk_bytes":65536,"max_parallel_read_calls":2,"processes_started":0,"compile_or_native_execution":false,"archive_source_unchanged":true,"original_members":245,"original_uncompressed_bytes":92468349,"full_source_and_destination_byte_readback_required":true,"abort_policy":"Retain all raw receipts and staging on any error. Do not delete or overwrite a committed target. Exact upload_id/offset retries only; no alternate file or endpoint."};
const B=(function byteTools(){
const utf8=s=>{if(typeof s!=="string")throw Error("UTF8 string required");let n=0;for(const c of s){const v=c.codePointAt(0);if(v>=55296&&v<=57343)throw Error("invalid surrogate");n+=v<128?1:v<2048?2:v<65536?3:4;}const a=new Uint8Array(n);let i=0;for(const c of s){const v=c.codePointAt(0);if(v<128)a[i++]=v;else if(v<2048){a[i++]=192|(v>>6);a[i++]=128|(v&63);}else if(v<65536){a[i++]=224|(v>>12);a[i++]=128|((v>>6)&63);a[i++]=128|(v&63);}else{a[i++]=240|(v>>18);a[i++]=128|((v>>12)&63);a[i++]=128|((v>>6)&63);a[i++]=128|(v&63);}}return a;};
const bytes=v=>typeof v==="string"?utf8(v):v,hex=h=>Array.from(h,x=>(x>>>0).toString(16).padStart(8,"0")).join("");
const pad=x=>{const n=x.length,p=new Uint8Array(Math.ceil((n+9)/64)*64);p.set(x);p[n]=128;const hi=Math.floor(n/536870912),lo=(n*8)>>>0;for(let i=0;i<4;i++){p[p.length-8+i]=(hi>>>(24-8*i))&255;p[p.length-4+i]=(lo>>>(24-8*i))&255;}return p;};
const get=(p,i)=>((p[i]<<24)|(p[i+1]<<16)|(p[i+2]<<8)|p[i+3])>>>0,rol=(x,n)=>(x<<n)|(x>>>(32-n)),ror=(x,n)=>(x>>>n)|(x<<(32-n));
function sha1(v){const p=pad(bytes(v)),w=new Uint32Array(80),h=new Uint32Array([0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0]);for(let z=0;z<p.length;z+=64){for(let i=0;i<16;i++)w[i]=get(p,z+4*i);for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);let[a,b,c,d,e]=h;for(let i=0;i<80;i++){const f=i<20?(b&c)|(~b&d):i<40?b^c^d:i<60?(b&c)|(b&d)|(c&d):b^c^d,k=i<20?0x5a827999:i<40?0x6ed9eba1:i<60?0x8f1bbcdc:0xca62c1d6,t=(rol(a,5)+f+e+k+w[i])>>>0;e=d;d=c;c=rol(b,30);b=a;a=t;}h[0]+=a;h[1]+=b;h[2]+=c;h[3]+=d;h[4]+=e;}return hex(h);}
const K=[],H=[];for(let n=2;K.length<64;n++){let prime=true;for(let d=2;d*d<=n;d++)if(n%d===0){prime=false;break;}if(prime){K.push((Math.pow(n,1/3)*4294967296)>>>0);if(H.length<8)H.push((Math.sqrt(n)*4294967296)>>>0);}}
function sha256(v){const p=pad(bytes(v)),w=new Uint32Array(64),h=Uint32Array.from(H);for(let z=0;z<p.length;z+=64){for(let i=0;i<16;i++)w[i]=get(p,z+4*i);for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2],s0=ror(x,7)^ror(x,18)^(x>>>3),s1=ror(y,17)^ror(y,19)^(y>>>10);w[i]=(w[i-16]+s0+w[i-7]+s1)>>>0;}let[a,b,c,d,e,f,g,q]=h;for(let i=0;i<64;i++){const S1=ror(e,6)^ror(e,11)^ror(e,25),ch=(e&f)^(~e&g),t1=(q+S1+ch+K[i]+w[i])>>>0,S0=ror(a,2)^ror(a,13)^ror(a,22),maj=(a&b)^(a&c)^(b&c),t2=(S0+maj)>>>0;q=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}h[0]+=a;h[1]+=b;h[2]+=c;h[3]+=d;h[4]+=e;h[5]+=f;h[6]+=g;h[7]+=q;}return hex(h);}
const pin=v=>{const b=bytes(v);return {bytes:b.length,sha256:sha256(b)};},gitsha=v=>{const b=bytes(v),a=utf8("blob "+b.length+"\0"),all=new Uint8Array(a.length+b.length);all.set(a);all.set(b,a.length);return sha1(all);};
return {utf8,sha1,sha256,pin,gitsha};})();
const decode=(function decodeBase64(s){if(typeof s!=="string"||s.length%4||!/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s))throw Error("base64");const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",pad=s.endsWith("==")?2:s.endsWith("=")?1:0,out=new Uint8Array(s.length/4*3-pad);let k=0;for(let i=0;i<s.length;i+=4){const n=(alphabet.indexOf(s[i])<<18)|(alphabet.indexOf(s[i+1])<<12)|((s[i+2]==="="?0:alphabet.indexOf(s[i+2]))<<6)|(s[i+3]==="="?0:alphabet.indexOf(s[i+3]));if(k<out.length)out[k++]=(n>>>16)&255;if(k<out.length)out[k++]=(n>>>8)&255;if(k<out.length)out[k++]=n&255;}return out;});
const parseRawJSON=(function parseLosslessJSON(raw){return JSON.parse(raw,function(k,v,c){if(typeof v==='number'&&Number.isInteger(v)&&!Number.isSafeInteger(v)){if(!c||typeof c.source!=='string'||!/-?[0-9]+/.test(c.source))throw Error('unsafe JSON integer without source');return BigInt(c.source);}return v;});});
function N(result){
 const blocks=result.content;
 if(!Array.isArray(blocks)||blocks.length!==1||blocks[0].type!=="text"||typeof blocks[0].text!=="string")throw Error("one complete original MCP content.text required");
 return parseRawJSON(blocks[0].text);
}
function originalMCP(result){
 if(!Array.isArray(result.content)||result.content.some(x=>x.type!=="text"||typeof x.text!=="string"))throw Error("complete original MCP text required");
 return {content:result.content.map(x=>({type:"text",text:x.text})),isError:result.isError===true,structuredContent_omitted:true,original_content_text_preserved:true};
}
function safeFileInfo(info){
 const out={path:info.path,size:info.size,sha256:info.sha256,version:info.version,mode:info.mode};
 if(!Number.isSafeInteger(out.size)||!Number.isSafeInteger(out.mode)||typeof out.path!=="string"||typeof out.sha256!=="string"||typeof out.version!=="string")throw Error("safe exact file-info report fields required");
 return out;
}
const KEY="r54-sgd276-b7c2-archive-transport-v1";
function need(v,m){if(!v)throw Error(m);}
function ok(raw,where){need(!raw.isError,where+" MCP failure");const n=N(raw);need(n&&typeof n==="object"&&!n.error&&n.success!==false,where+" failed");return n;}
function pinInfo(info,expected){need(info.path===expected.path&&info.size===expected.bytes&&info.sha256===expected.sha256,"exact full-file metadata");}
function retain(name,args,result){
 const attempt=(load(KEY+":attempt-count:"+name)||0)+1;
 store(KEY+":attempt-count:"+name,attempt);const capture=originalMCP(result);store(KEY+":attempt:"+name+":"+attempt,{args,result:capture});
 const parsed=ok(capture,name);store(KEY+":MCP:"+name,{args,result:capture});return parsed;
}
async function record(name,args,call){
 const result=await call(args);return retain(name,args,result);
}
const state=load(KEY+":state")||{schema:PLAN.schema,plan_sha256:B.pin(JSON.stringify(PLAN)).sha256,phase:"source",uploaded_offsets:[]};
need(state.plan_sha256===B.pin(JSON.stringify(PLAN)).sha256,"same immutable transport plan");
store(KEY+":state",state);
const sourceBefore=await record("source-before",{host:PLAN.source.host,path:PLAN.source.path},tools.mcp__codex_apps__h_file_info);
pinInfo(sourceBefore,PLAN.source);need(sourceBefore.version===PLAN.source.version,"same pinned source file identity");
const offsets=[];for(let o=0;o<PLAN.source.bytes;o+=PLAN.chunk_bytes)offsets.push(o);
async function readChunk(host,path,version,offset,label){
 const args={host,path,offset,limit:PLAN.chunk_bytes,expected_version:version};
 let saved=load(KEY+":MCP:"+label);
 if(!saved){const result=await tools.mcp__codex_apps__h_binary_read(args);retain(label,args,result);saved={args,result};}
 need(JSON.stringify(saved.args)===JSON.stringify(args),"exact saved read request");
 const n=ok(saved.result,label),bytes=decode(n.data_base64);
 need(n.offset===offset&&n.next_offset===offset+bytes.length&&bytes.length===Math.min(PLAN.chunk_bytes,PLAN.source.bytes-offset)
  &&n.size===PLAN.source.bytes&&n.path===path&&n.version===version&&n.eof===(n.next_offset===n.size),"whole pinned read interval");
 need(B.pin(bytes).sha256===n.chunk_sha256,"full chunk checksum");
 return {bytes,reply:n};
}
const sourceBytes=new Uint8Array(PLAN.source.bytes);
for(let i=0;i<offsets.length;i+=2){
 const batch=offsets.slice(i,i+2);
 const results=await Promise.allSettled(batch.map(o=>readChunk(PLAN.source.host,PLAN.source.path,PLAN.source.version,o,"source-"+o)));
 for(let j=0;j<results.length;j++){const r=results[j];if(r.status!=="fulfilled")throw r.reason;sourceBytes.set(r.value.bytes,batch[j]);}
 if(i%8===0)notify({phase:"complete pinned source read",chunks:Math.min(i+2,offsets.length),total:offsets.length});
}
need(B.pin(sourceBytes).sha256===PLAN.source.sha256,"whole original archive SHA256");
const sourceAfterRead=await record("source-after-read",{host:PLAN.source.host,path:PLAN.source.path},tools.mcp__codex_apps__h_file_info);
pinInfo(sourceAfterRead,PLAN.source);need(sourceAfterRead.version===sourceBefore.version,"source unchanged after full read");
state.phase="staged-upload";store(KEY+":state",state);
if(!state.committed){
 for(let i=0;i<offsets.length;i++){
  const offset=offsets[i],src=ok(load(KEY+":MCP:source-"+offset).result,"saved source chunk");
  const args={action:"chunk",host:PLAN.destination.host,path:PLAN.destination.path,upload_id:PLAN.upload_id,
   expected_version:"absent",size:PLAN.destination.bytes,sha256:PLAN.destination.sha256,offset,data_base64:src.data_base64};
  const name="upload-"+offset,saved=load(KEY+":MCP:"+name);
  if(saved){need(JSON.stringify(saved.args)===JSON.stringify(args),"same saved upload request");ok(saved.result,name);}
  else await record(name,args,tools.mcp__codex_apps__h_binary_upload);
  if(!state.uploaded_offsets.includes(offset))state.uploaded_offsets.push(offset);
  store(KEY+":state",state);
  if(i%8===0)notify({phase:"create-only staged upload",chunks:i+1,total:offsets.length});
 }
 const beforeCommit=await record("source-before-commit",{host:PLAN.source.host,path:PLAN.source.path},tools.mcp__codex_apps__h_file_info);
 pinInfo(beforeCommit,PLAN.source);need(beforeCommit.version===sourceBefore.version,"unchanged source before atomic commit");
 const args={action:"commit",host:PLAN.destination.host,path:PLAN.destination.path,upload_id:PLAN.upload_id,
  expected_version:"absent",size:PLAN.destination.bytes,sha256:PLAN.destination.sha256};
 await record("commit",args,tools.mcp__codex_apps__h_binary_upload);
 state.committed=true;state.phase="whole-destination-readback";store(KEY+":state",state);
}
const destBefore=await record("destination-before-readback",{host:PLAN.destination.host,path:PLAN.destination.path},tools.mcp__codex_apps__h_file_info);
pinInfo(destBefore,PLAN.destination);const destBytes=new Uint8Array(PLAN.destination.bytes);
for(let i=0;i<offsets.length;i+=2){
 const batch=offsets.slice(i,i+2);
 const results=await Promise.allSettled(batch.map(o=>readChunk(PLAN.destination.host,PLAN.destination.path,destBefore.version,o,"destination-"+o)));
 for(let j=0;j<results.length;j++){
  const r=results[j];if(r.status!=="fulfilled")throw r.reason;const bytes=r.value.bytes,o=batch[j];
  for(let k=0;k<bytes.length;k++)need(bytes[k]===sourceBytes[o+k],"whole original/destination bytes equal");
  destBytes.set(bytes,o);
 }
 if(i%8===0)notify({phase:"complete destination byte readback",chunks:Math.min(i+2,offsets.length),total:offsets.length});
}
need(B.pin(destBytes).sha256===PLAN.source.sha256,"whole destination SHA256");
const final=await Promise.allSettled([
 record("source-final",{host:PLAN.source.host,path:PLAN.source.path},tools.mcp__codex_apps__h_file_info),
 record("destination-final",{host:PLAN.destination.host,path:PLAN.destination.path},tools.mcp__codex_apps__h_file_info)]);
for(const r of final)if(r.status!=="fulfilled")throw r.reason;
pinInfo(final[0].value,PLAN.source);pinInfo(final[1].value,PLAN.destination);
need(final[0].value.version===sourceBefore.version&&final[1].value.version===destBefore.version,"final immutable source/destination identities");
const report={schema:PLAN.schema,status:"PASS_EXACT7316948_ARCHIVE_TRANSPORT_AND_FULL_BYTE_EQUALITY_ONLY",
 plan:PLAN,source_before:safeFileInfo(sourceBefore),source_after:safeFileInfo(final[0].value),destination_before:safeFileInfo(destBefore),destination_after:safeFileInfo(final[1].value),
 original_whole:B.pin(sourceBytes),destination_whole:B.pin(destBytes),chunks:offsets.length,all_source_and_destination_bytes_equal:true,
 all_raw_MCP_receipts_key_prefix:KEY+":attempt:",successful_MCP_receipts_key_prefix:KEY+":MCP:",processes_started:0,baseline_extracted:false,native276_executed:false,
 complete245_archive_semantics_rechecked_on_destination:false,requires_next_migration_controller:true};
store(KEY+":REPORT",report);state.phase="complete";store(KEY+":state",state);
text(report);
