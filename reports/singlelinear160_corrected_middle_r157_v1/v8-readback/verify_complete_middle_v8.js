return async function verifyCompleteMiddleFromGit(indexBlob) {
 const H=Function(load("g157.hash_source"))(),D=Function(load("g157.base64_source"))();
 const need=(v,m)=>{if(!v)throw Error(m);};
 function sha1(bytes){
  const n=bytes.length,total=Math.ceil((n+9)/64)*64,b=new Uint8Array(total);b.set(bytes);b[n]=128;
  const bits=BigInt(n)*8n;for(let i=0;i<8;i++)b[total-1-i]=Number((bits>>BigInt(8*i))&255n);
  let a0=0x67452301,b0=0xefcdab89,c0=0x98badcfe,d0=0x10325476,e0=0xc3d2e1f0;
  const rol=(x,n)=>((x<<n)|(x>>>(32-n)))>>>0,w=new Uint32Array(80);
  for(let at=0;at<total;at+=64){
   for(let i=0;i<16;i++)w[i]=((b[at+4*i]<<24)|(b[at+4*i+1]<<16)|(b[at+4*i+2]<<8)|b[at+4*i+3])>>>0;
   for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);
   let a=a0,bv=b0,c=c0,d=d0,e=e0;
   for(let i=0;i<80;i++){let f,k;if(i<20){f=(bv&c)|((~bv)&d);k=0x5a827999;}else if(i<40){f=bv^c^d;k=0x6ed9eba1;}else if(i<60){f=(bv&c)|(bv&d)|(c&d);k=0x8f1bbcdc;}else{f=bv^c^d;k=0xca62c1d6;}
    const t=(rol(a,5)+f+e+k+w[i])>>>0;e=d;d=c;c=rol(bv,30);bv=a;a=t;
   }
   a0=(a0+a)>>>0;b0=(b0+bv)>>>0;c0=(c0+c)>>>0;d0=(d0+d)>>>0;e0=(e0+e)>>>0;
  }
  return [a0,b0,c0,d0,e0].map(x=>x.toString(16).padStart(8,"0")).join("");
 }
 const utf8=s=>Uint8Array.from(H.utf8(s));
 need(sha1(new Uint8Array())==="da39a3ee5e6b4b0d3255bfef95601890afd80709","SHA1 empty known answer");
 need(sha1(utf8("abc"))==="a9993e364706816aba3e25717850c26c9cd0d89d","SHA1 abc known answer");
 const gitBlob=raw=>{const b=utf8(raw),h=utf8("blob "+b.length+"\0"),all=new Uint8Array(h.length+b.length);all.set(h);all.set(b,h.length);return sha1(all);};
 need(gitBlob("")==="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391","Git empty blob known answer");
 const repository_full_name="TrillionniumFoundation/HeptaTorch";
 async function fetch(row){
  const result=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name,blob_sha:row.blob});
  const raw=result.structuredContent?.content;
  if(result.isError||typeof raw!=="string"){store("c160t.v8_readback.failed_fetch",{row,result});throw Error("whole original Git read failed");}
  const p=H.pin(raw);need(p.bytes===row.bytes&&p.sha256===row.sha256&&gitBlob(raw)===row.blob,"complete original Git object bytes/SHA256/SHA1");
  return raw;
 }
 const expected=load("c160t.final_chunks_index_row");need(expected.blob===indexBlob,"exact frozen completed index");
 const indexRaw=await fetch(expected),index=JSON.parse(indexRaw),scope=index.scope;
 need(index.complete_verified_chunks===75&&index.unread_parts.length===0,"all assigned chunks already captured");
 need(scope.assigned_parts[0]===100&&scope.assigned_parts[1]===174&&scope.assigned_bytes===4915200,"closed assigned middle");
 need(scope.fixed_version==="2067:3670744:22916056:1797622982783816616:1797622982783816616"&&scope.files.tar.gzip.bytes===22916056&&scope.files.tar.gzip.sha256==="9aeffc95a3ffcc31cd6fe89b0efb8a2020609a41e338b7d04f05e1e593f52a3c","exact original archive identity");
 const sourceChecks=[];
 for(let at=0;at<index.sources.length;at+=5){
  const batch=index.sources.slice(at,at+5),values=await Promise.allSettled(batch.map(fetch));
  for(let i=0;i<values.length;i++){const r=values[i];if(r.status!=="fulfilled")throw r.reason;sourceChecks.push({...batch[i]});}
 }
 const seen=new Set(),chunks=new Map(),checks=[],failures=[];
 for(let at=0;at<index.responses.length;at+=7){
  const batch=index.responses.slice(at,at+7),settled=await Promise.allSettled(batch.map(fetch));
  for(let i=0;i<settled.length;i++){
   const r=settled[i];if(r.status!=="fulfilled")throw r.reason;
   const row=batch[i],raw=r.value;need(!seen.has(row.path),"unique complete original response path");seen.add(row.path);
   const m=/^transport\/tar\/part-(\d{3})-attempt-(\d{2})\.json$/.exec(row.path);
   need(m&&+m[1]===row.part&&+m[2]===row.attempt&&row.part>=100&&row.part<=174,"exact original capture path and range");
   const original=JSON.parse(raw);
   if(original.isError){need(row.status==="PRESERVED_FAILED_READ"&&!row.chunk,"full failed response preserved without data");failures.push({...row});continue;}
   need(row.status==="COMPLETE_VERIFIED_CHUNK","only actual success admitted");
   const texts=original.content.filter(x=>x.type==="text");
   const data=original.structuredContent??(need(texts.length===1,"one whole native text"),JSON.parse(texts[0].text));
   const bytes=D(data.data_base64),start=row.part*65536;
   need(data.path===scope.files.tar.path&&data.size===22916056&&data.version===scope.fixed_version&&data.offset===start&&data.next_offset===start+65536&&data.eof===false&&bytes.length===65536,"whole original fixed-version byte extent");
   need(H.sha256(bytes)===data.chunk_sha256&&data.chunk_sha256===row.chunk.sha256&&row.chunk.offset===start&&row.chunk.next_offset===start+65536&&row.chunk.bytes===65536&&row.chunk.eof===false&&row.chunk.version===scope.fixed_version,"independent original chunk SHA256 and complete row");
   need(!chunks.has(row.part),"one whole successful byte slice per assigned part");
   chunks.set(row.part,bytes);checks.push({part:row.part,original_response:{path:row.path,blob:row.blob,bytes:row.bytes,sha256:row.sha256},chunk:{...row.chunk},via_original_async_SDK:!!row.async_original_read});
  }
  store("c160t.v8_readback.progress",{whole_responses_read:Math.min(at+7,index.responses.length),data_parts:chunks.size,failed_responses:failures.length});
  text(load("c160t.v8_readback.progress"));
 }
 need(chunks.size===75&&checks.length===75&&failures.length===30,"complete data and preserved failure populations");
 const whole=new Uint8Array(4915200);
 for(let part=100;part<=174;part++){need(chunks.has(part),"all75 contiguous chunks");whole.set(chunks.get(part),(part-100)*65536);}
 const complete={bytes:whole.length,sha256:H.sha256(whole)};
 need(complete.bytes===index.complete_middle_initial_V8_concatenation.bytes&&complete.sha256===index.complete_middle_initial_V8_concatenation.sha256,"fresh whole Git readback equals complete initial concatenation");
 const reread=await fetch(expected);need(reread===indexRaw,"whole original index reread unchanged");
 const report={status:"PASS_COMPLETE75_ORIGINAL_GIT_BYTES_AND_V8_MIDDLE_READBACK",index:expected,source_checks:sourceChecks,original_responses:105,complete_parts:75,preserved_failed_responses:30,complete_middle:complete,offset:6553600,next_offset:11468800,checks:checks.sort((a,b)=>a.part-b.part),failures,all_original_blob_SHA1_and_SHA256_verified:true,all_original_chunk_SHA256_version_offset_EOF_verified:true,three_SHA1_known_answer_controls_passed:true,original_H_read_dispatched_here:false,native_Torch_reference_observer_or_copy_process_executed:false,independent_Python_middle_and_SDK_verifiers_executed:false,whole_archive_or_physical_Owner_readback_claimed:false,full_pytorch_rewrite_complete:false};
 store("c160t.v8_readback.report",report);store("c160t.v8_readback.report_raw",JSON.stringify(report,null,2)+"\n");
 text({status:report.status,complete_middle:complete,original_responses:105,Python_verifiers:"NOT_STARTED"});
 return report;
};
