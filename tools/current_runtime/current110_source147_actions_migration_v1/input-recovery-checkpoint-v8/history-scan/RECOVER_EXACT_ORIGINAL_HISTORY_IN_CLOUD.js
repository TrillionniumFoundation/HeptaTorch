function(codec,sha256,sha1,specRaw,knownRaw,rows,priorState,finalize){
 const need=codec.need;
 function pin(raw){const b=typeof raw==="string"?codec.bytes(raw):raw;return sha256(b);}
 function git(b){const h=codec.bytes("blob "+b.length+"\0"),all=new Uint8Array(h.length+b.length);all.set(h);all.set(b,h.length);return sha1(all);}
 const sp=pin(specRaw);need(sp.bytes===1175961&&sp.sha256==="44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356","complete original fixed spec");
 const kp=pin(knownRaw);need(kp.bytes===51453&&kp.sha256==="a43d2681b38e32d3815dac7e754f2f02b75d42e8b0dd0a2c2ae573fbd9f0df72","complete initial known735");
 const spec=JSON.parse(specRaw),known=new Set(JSON.parse(knownRaw)),targets=new Map();
 for(const r of spec.fixed_inputs){const old=targets.get(r.sha256);if(old){need(old.bytes===r.bytes,"one fixed byte identity");old.paths.push(r.path);}else targets.set(r.sha256,{bytes:r.bytes,sha256:r.sha256,paths:[r.path]});}
 need(spec.fixed_inputs.length===2564&&targets.size===1215&&known.size===735,"complete original populations");
 const sizes=new Set([...targets.values()].filter(x=>!known.has(x.sha256)).map(x=>x.bytes)),minSize=Math.min(...sizes);
 const state=priorState||{schema:"heptatorch.source147.cloud-exact-history-extraction-state.v1",reads:[],bodies:{},pages:{},streams:{},seen_json:{},stats:{strings:0,json_documents:0,json_parse_refusals:0,base64_values:0,hex_values:0,page_records:0,zlib_streams:0,zlib_refusals:0,JSON_nodes:0},completed_page_chains:[],incomplete_page_chains:[]};
 need(state.schema==="heptatorch.source147.cloud-exact-history-extraction-state.v1","exact continuation state");
 const already=new Set(state.reads.map(x=>x.git_blob_sha));
 function candidate(bytes,origin){
  if(!sizes.has(bytes.length))return;const p=pin(bytes),t=targets.get(p.sha256);if(!t||t.bytes!==p.bytes||known.has(p.sha256))return;
  if(state.bodies[p.sha256]){if(state.bodies[p.sha256].origins.length<8)state.bodies[p.sha256].origins.push(origin);return;}
  let value;try{value={encoding:"utf-8",raw_utf8:codec.utf8(bytes)};}catch{value={encoding:"base64",data_base64:codec.to64(bytes)};}
  state.bodies[p.sha256]={...p,computed_git_blob_sha:git(bytes),raw_Git_upload_claimed:false,fixed_paths:t.paths,origins:[origin],...value};
 }
 function binary(bytes,origin,expectedDecoded,depth){
  need(depth<=32,"bounded complete carrier depth");candidate(bytes,origin);
  if(Number.isSafeInteger(expectedDecoded)&&expectedDecoded>=0&&expectedDecoded<=67108864&&bytes.length>=2&&bytes[0]===120&&(((bytes[0]<<8)+bytes[1])%31===0)){
   let out;try{out=codec.inflate(bytes,expectedDecoded);}catch{state.stats.zlib_refusals++;return;}
   state.stats.zlib_streams++;binary(out,{parent:origin,operation:"strict one zlib stream with exact declared decoded length",compressed:pin(bytes),decoded:pin(out)},undefined,depth+1);return;
  }
  let raw;try{raw=codec.utf8(bytes);}catch{return;}scanText(raw,origin,depth);
 }
 function scanText(raw,origin,decodeDepth){
  let bytes;try{bytes=codec.bytes(raw);}catch{return;}candidate(bytes,origin);
  const trimmed=raw.trim();if(trimmed.length<2||!"[{".includes(trimmed[0])||!"]}".includes(trimmed[trimmed.length-1]))return;
  const h=pin(bytes).sha256;if(state.seen_json[h])return;state.seen_json[h]=true;
  let obj;try{obj=JSON.parse(raw);}catch{state.stats.json_parse_refusals++;return;}
  state.stats.json_documents++;walk(obj,origin,decodeDepth);
 }
 function boundedInteger(v){return Number.isSafeInteger(v)&&v>=0&&v<=536870912;}
 function exactDecoded(o,key){
  for(const r of [o.decoded,o.declared_decoded,o.uncompressed,o.source_uncompressed])if(r&&typeof r==="object"&&boundedInteger(r.bytes))return r.bytes;
  for(const n of ["decoded_bytes","uncompressed_bytes"])if(boundedInteger(o[n]))return o[n];
  if(/zlib/.test(key)&&boundedInteger(o.bytes))return o.bytes;
  return undefined;
 }
 function b64(value,owner,origin,key,depth){
  if(typeof value!=="string")return;let bytes;try{bytes=codec.b64(value);}catch{return;}
  state.stats.base64_values++;
  if(typeof owner.chunk_sha256==="string")need(pin(bytes).sha256===owner.chunk_sha256,"complete original binary chunk hash");
  if(typeof owner.path==="string"&&typeof owner.version==="string"&&boundedInteger(owner.size)&&boundedInteger(owner.offset)&&boundedInteger(owner.next_offset)&&typeof owner.eof==="boolean"&&typeof owner.chunk_sha256==="string"){
   need(owner.offset<=owner.next_offset&&owner.next_offset<=owner.size&&owner.next_offset-owner.offset===bytes.length&&owner.eof===(owner.next_offset===owner.size),"complete original binary page bounds and EOF");
   const k=JSON.stringify([owner.path,owner.version,owner.size]),group=state.pages[k]||(state.pages[k]={path:owner.path,version:owner.version,bytes:owner.size,pages:{}});
   const old=group.pages[String(owner.offset)],row={offset:owner.offset,next_offset:owner.next_offset,eof:owner.eof,sha256:owner.chunk_sha256,data_base64:value,origin};
   if(old)need(old.data_base64===value&&old.next_offset===row.next_offset&&old.eof===row.eof,"exact duplicate original page");else group.pages[String(owner.offset)]=row;
   state.stats.page_records++;
  }
  binary(bytes,{parent:origin,operation:"strict canonical base64 inverse",decoded:pin(bytes)},exactDecoded(owner,key),depth+1);
 }
 function hex(value,origin,depth){
  if(typeof value!=="string"||value.length%2||!/^[0-9a-f]*$/i.test(value))return;
  const bytes=new Uint8Array(value.length/2);for(let i=0;i<bytes.length;i++)bytes[i]=parseInt(value.slice(i*2,i*2+2),16);
  state.stats.hex_values++;binary(bytes,{parent:origin,operation:"complete hexadecimal byte inverse",decoded:pin(bytes)},undefined,depth+1);
 }
 const keys=new Set(["data_base64","base64","zlib_base64","base64_zlib","compressed_base64","payload_base64","data_b64","compressed_zlib_base64"]);
 function walk(obj,origin,decodeDepth){
  const stack=[{value:obj,path:[]}];
  while(stack.length){const{value,path}=stack.pop();state.stats.JSON_nodes++;need(path.length<=128&&state.stats.JSON_nodes<=10000000,"bounded complete JSON value traversal");
   if(typeof value==="string"){state.stats.strings++;if(value.length*3>=minSize){let bytes;try{bytes=codec.bytes(value);}catch{bytes=null;}if(bytes)candidate(bytes,{source:origin,JSON_path:path,operation:"complete exact JSON string value; original integer lexemes remain within supplied strings"});}
    const t=value.trim();if(t.length>1&&"[{".includes(t[0])&&"]}".includes(t[t.length-1]))scanText(value,{source:origin,JSON_path:path,operation:"complete nested JSON string"},decodeDepth+1);
   }else if(Array.isArray(value)){for(let i=value.length-1;i>=0;i--)stack.push({value:value[i],path:[...path,i]});}
   else if(value&&typeof value==="object"){
    for(const[k,v]of Object.entries(value)){const p=[...path,k],where={source:origin,JSON_path:p};
     if(keys.has(k)||(k==="data"||k==="payload")&&typeof value.encoding==="string"&&value.encoding.includes("base64"))b64(v,value,where,k,decodeDepth);
     if(k==="bytes_hex")hex(v,where,decodeDepth);
     stack.push({value:v,path:p});
    }
   }
  }
 }
 const start=Date.now();
 for(const row of rows){need(!already.has(row.git_blob_sha)&&typeof row.raw==="string","unique complete immutable input");const bytes=codec.bytes(row.raw),p=pin(bytes);need(p.bytes===row.bytes&&p.sha256===row.sha256&&git(bytes)===row.git_blob_sha,"complete original Git donor identity");
  state.reads.push({git_blob_sha:row.git_blob_sha,...p,paths:row.paths,whole_Git_body_verified:true});already.add(row.git_blob_sha);
  scanText(row.raw,{source_Git_blob:row.git_blob_sha,whole_original:p,repository_paths:row.paths},0);
 }
 if(finalize){
  need(state.reads.length===287&&state.reads.reduce((n,x)=>n+x.bytes,0)===53507257,"entire fixed historical corpus before final assembly");
  const completed=new Set(state.completed_page_chains.map(x=>x.group_key));
  for(let round=0;round<16;round++){let progress=0;
   for(const[k,group]of Object.entries(state.pages)){if(completed.has(k))continue;const pages=Object.values(group.pages).sort((a,b)=>a.offset-b.offset);let at=0,ok=pages.length>0;
    for(const p of pages){if(p.offset!==at){ok=false;break;}at=p.next_offset;}
    if(!ok||at!==group.bytes||pages[pages.length-1].eof!==true)continue;
    const bytes=new Uint8Array(group.bytes);for(const p of pages){const b=codec.b64(p.data_base64);need(pin(b).sha256===p.sha256&&b.length===p.next_offset-p.offset,"every original whole page at assembly");bytes.set(b,p.offset);}
    const rec={group_key:k,path:group.path,version:group.version,...pin(bytes),pages:pages.map(({data_base64,...x})=>x)};
    state.completed_page_chains.push(rec);completed.add(k);progress++;
    binary(bytes,{operation:"complete same-version original page chain",page_chain:rec},undefined,0);
   }
   if(progress===0)break;need(round<15,"bounded nested page assembly");
  }
  state.incomplete_page_chains=Object.entries(state.pages).filter(([k])=>!completed.has(k)).map(([k,g])=>({group_key:k,path:g.path,version:g.version,declared_bytes:g.bytes,available_offsets:Object.values(g.pages).map(x=>x.offset).sort((a,b)=>a-b)}));
  const bodies=Object.values(state.bodies),newSet=new Set(bodies.map(x=>x.sha256)),now=new Set([...known,...newSet]);state.final_report={schema:"heptatorch.source147.actual-cloud-historical-byte-extraction.v1",status:"PASS_COMPLETE_ORIGINAL_BYTES_ONLY",surface:"functions V8; no Python resource gate",read_count:state.reads.length,read_bytes:53507257,new_unique_bodies:bodies.length,new_unique_bytes:bodies.reduce((n,x)=>n+x.bytes,0),cumulative_recovered:now.size,cumulative_recovered_bytes:[...targets.values()].filter(x=>now.has(x.sha256)).reduce((n,x)=>n+x.bytes,0),remaining:[...targets.values()].filter(x=>!now.has(x.sha256)).length,remaining_bytes:[...targets.values()].filter(x=>!now.has(x.sha256)).reduce((n,x)=>n+x.bytes,0),stats:state.stats,completed_page_chains:state.completed_page_chains,incomplete_page_chains_not_claimed:state.incomplete_page_chains,inputs:state.reads,recovered:bodies.map(({raw_utf8,data_base64,...x})=>x),numeric_JSON_subtrees_reserialized:false,original_raw_inputs_and_number_lexemes_preserved:true,byte_recovery_scope:"exact original text, canonical base64, exact hex, declared-length strict zlib, complete same-version binary page chains",original_Python_90CPU_120alarm_1GiB_gate_executed:false,SOURCE_executed:false,models_executed:false,native_executed:false,H_workload_started:false,historical_entities_recreated:false,full_SOURCE_admission:false};
 }
 state.observed_cloud_elapsed_ms=(state.observed_cloud_elapsed_ms||0)+(Date.now()-start);return state;
}
