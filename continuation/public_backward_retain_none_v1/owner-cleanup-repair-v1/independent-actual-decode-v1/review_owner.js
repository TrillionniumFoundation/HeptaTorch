/* Immutable captured Owner review. Pure ECMAScript; no host codecs or HIA execution. */
async function runCompleteOwnerDecodeReview(IO,H) {
  const FIXED = {
  "failure": {
    "path": "continuation/actual_collector_terminal_recovery_v1/actual-results-v407/backward-owner/native-a-before-failure.json",
    "blob_sha": "0285d7f7791a2bff7bfedc2cf84fd947ae032107",
    "bytes": 5293,
    "sha256": "9ef53f701647239f22409cf852fd365ee77a0c993f5728c732b20dc470102cdd"
  },
  "decoder": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/independent-actual-decode-v1/decode_gzip.js",
    "blob_sha": "8bfbe11e437d98020d2d7dae2b38f9c881e21a6d",
    "bytes": 8898,
    "sha256": "38ac2e5654f787f6a89aa5f5b3ac469a4b59a2854c2f162b6065c0ea3a1c646d"
  },
  "owner_base64": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/independent-actual-decode-v1/complete-original-owner.base64",
    "blob_sha": "e7ca747631f57043fc7ca82bed643090e3a0f6eb",
    "bytes": 582509,
    "sha256": "06fed05406bc5674fe8d3c18ff66a8937e682579ce3f267f4efb312df4700118"
  },
  "owner_words": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/independent-actual-decode-v1/complete-original-owner-u64.json",
    "blob_sha": "a2a94d8f208d1ca5ceda9b464f59494b5f79a328",
    "bytes": 219018,
    "sha256": "62d669c769a63a5170cfd6b9f174d6d4286d641ffb4290b2cd6273ed1001fb75"
  },
  "producer": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/native_backward.py",
    "blob_sha": "cb8430743ca8c4b7969a908026192eb0c3e137e4",
    "bytes": 55948,
    "sha256": "ef8c46223fb101b23f6d6852867c609657b92c7d89ada53533eaec0d0ca77fdb"
  },
  "observer": {
    "path": "tests/rankn_tensor/observer.py",
    "blob_sha": "6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e",
    "bytes": 6156,
    "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
  },
  "owner_client": {
    "path": "tests/differentiable_view_native_review/owner_client.py",
    "blob_sha": "be3c2f608bea3971be3e0bd72a1322f5f64f2106",
    "bytes": 9780,
    "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
  },
  "page_packet": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/original-complete-page-reset-functions.json",
    "blob_sha": "1cbf050cdaf2b9bee16ffa03d3ffac499ab2d5c0",
    "bytes": 21883,
    "sha256": "11514da40790035a562227d25f1639ef3f770b444bab17e51a2f677e482dd8dc"
  },
  "gc_packet": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/original-complete-gc-functions.json",
    "blob_sha": "74d4b7d41986c0bf72310cd03b58b935415b427d",
    "bytes": 95002,
    "sha256": "d5b5695938889ca45a4f2c532412a703dfc6b4dbb11222b16641e540791cc7db"
  },
  "record_packet": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/original-complete-record-functions.json",
    "blob_sha": "ee03132d05815a83661a86d4630e29eda094f1cd",
    "bytes": 150784,
    "sha256": "13cc295371ae2a40163d61fab5a5d285f1088a5faaed9eea1b91b1902a2d6c54"
  },
  "handle_packet": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/original-complete-drop-handle-functions.json",
    "blob_sha": "69c6c6a355f0de36cbde1866fe51ddda7b287afb",
    "bytes": 130100,
    "sha256": "5fff7da2d60780f4d011070515327d061188b4245bfc19fa721bfed19eefa551"
  },
  "original_unit01": {
    "path": "continuation/retained_r46_hardsigmoid_source_v1/hosted-xz-readback-v1/source70/tools/current_runtime/source/units/scan3920v1_01.hepta",
    "blob_sha": "14d0a22bf2c570593d25181f8aac27e8248e4c6b",
    "bytes": 525330,
    "sha256": "d4d86f219e16dc23d7ee2612d5ca319780b68d5221c2cf5cccc0b97e09ae182b"
  },
  "gc_address_packet": {
    "path": "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/original-gc-call-and-exact-address-index.json",
    "blob_sha": "4042933313f7e3df4fd2f62ff6556a936d8e989a",
    "bytes": 458070,
    "sha256": "0af724294940e53d2e87448a71ca20c2b036a0e7c13ab3a61e9111c7d5659dba"
  }
};
  function canonical(x){return Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;}
  function encode(x){return JSON.stringify(canonical(x));}
  let checks=0;
  function need(ok,message){checks++;if(!ok)throw Error("Owner capture review: "+message);}
  function same(a,b,message){need(encode(a)===encode(b),message);}
  function identity(pin){return {blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
  const rows=Object.entries(FIXED);
  const responses=await Promise.allSettled(rows.map(async([role,pin])=>{
    const raw=await IO.read(pin);same(H.identity(raw),identity(pin),"whole input "+role);return {role,pin,raw};
  }));
  const inputs={};
  for(let i=0;i<responses.length;i++){const r=responses[i];need(r.status==="fulfilled","complete fixed input "+rows[i][0]);if(r.status==="fulfilled")inputs[r.value.role]=r.value;}
  const D=Function(inputs.decoder.raw+";return createOwnerGzipDecoder")()();
  const failure=JSON.parse(inputs.failure.raw),marker="\nCOMPLETE_OWNER_RELEASE_DIAGNOSTIC ";
  need(failure.type==="ValueError"&&typeof failure.message==="string"&&typeof failure.traceback==="string","original failure fields");
  need(failure.message.split(marker).length===2,"one whole diagnostic in original message");
  const originalMessage=failure.message.split(marker)[0],diagText=failure.message.split(marker)[1],diag=JSON.parse(diagText);
  need(originalMessage==="all eight real Owner tables empty after releasing every public object","unchanged actual zero gate");
  need(failure.traceback.includes(marker+diagText),"traceback contains same whole diagnostic");
  need(diag.schema==="heptatorch.public-backward-retain-none.owner-release-diagnostic.v1","original diagnostic schema");
  need(diag.all_original_Owner_bytes_retained===true&&diag.actual_HIA_reexecuted===false&&diag.native_numeric_qualification===false,"original authority");
  const gzip=D.base64Decode(diag.complete_Owner_gzip_base64);
  same(H.identity(gzip),diag.complete_Owner_gzip,"whole gzip three identifiers");
  const inflated=D.gunzip(gzip,diag.complete_Owner.bytes),owner=inflated.bytes;
  same(H.identity(owner),diag.complete_Owner,"whole Owner three identifiers");
  need(owner.length===436880&&gzip.length===670,"fixed actual complete extents");
  need(inflated.report.crc32==="11a34ded"&&inflated.report.isize===436880,"actual CRC and ISIZE");
  need(inputs.owner_base64.raw.endsWith("\n")&&inputs.owner_base64.raw.indexOf("\n")===inputs.owner_base64.raw.length-1,"whole raw carrier framing");
  const carrier=D.base64Decode(inputs.owner_base64.raw.slice(0,-1));
  same(H.identity(carrier),diag.complete_Owner,"whole binary carrier identity");
  need(carrier.length===owner.length&&carrier.every((v,i)=>v===owner[i]),"entire gzip output equals entire raw carrier");

  const tests=[];
  function positive(id,fn){const value=fn();tests.push({id,expected_rejection:false,passed:true,value});}
  function negative(id,fn){let error=null;try{fn();}catch(e){error=String(e.message||e);}
    need(error!==null,"required decoder refusal "+id);tests.push({id,expected_rejection:true,passed:true,error});}
  const ascii=s=>Uint8Array.from(Array.from(s,c=>c.charCodeAt(0)));
  positive("standard-crc32-123456789",()=>{const value=D.crc32(ascii("123456789")).toString(16);need(value==="cbf43926","standard CRC vector");return value;});
  positive("canonical-base64-full-bytes",()=>{const bytes=Uint8Array.from([0,255,1,254]),text=D.base64Encode(bytes);need(text==="AP8B/g==","known base64");same(Array.from(D.base64Decode(text)),Array.from(bytes),"base64 inverse");return text;});
  positive("lossless-u64-maximum",()=>{const value=D.u64(new Uint8Array(8).fill(255),0).toString();need(value==="18446744073709551615","unsigned64 maximum");return value;});
  positive("lossless-u64-above-json-number",()=>{const value=D.u64(Uint8Array.from([1,0,0,0,0,0,32,0]),0).toString();need(value==="9007199254740993","no rounding above2^53");return value;});
  function storedMember(payload){
    need(payload.length<=65535,"bounded stored block");
    const out=new Uint8Array(10+5+payload.length+8);out.set([31,139,8,0,0,0,0,0,0,3]);
    out[10]=1;out[11]=payload.length&255;out[12]=payload.length>>>8;
    const inverse=65535^payload.length;out[13]=inverse&255;out[14]=inverse>>>8;out.set(payload,15);
    const crc=D.crc32(payload),at=15+payload.length;
    for(let i=0;i<4;i++){out[at+i]=(crc>>>(8*i))&255;out[at+4+i]=(payload.length>>>(8*i))&255;}return out;
  }
  const stored=storedMember(ascii("123456789"));
  positive("stored-block-known-payload",()=>{const r=D.gunzip(stored,9);same(Array.from(r.bytes),Array.from(ascii("123456789")),"whole stored payload");return r.report;});
  positive("stored-empty-member",()=>{const r=D.gunzip(storedMember(new Uint8Array(0)),0);need(r.bytes.length===0,"whole empty payload");return r.report;});
  negative("base64-invalid-alphabet",()=>D.base64Decode("!!!!"));
  negative("base64-noncanonical-padbits",()=>D.base64Decode("AB=="));
  function changed(index,value){const bytes=gzip.slice();bytes[index]=value;return bytes;}
  negative("reserved-gzip-flags",()=>D.gunzip(changed(3,gzip[3]|32),owner.length));
  negative("wrong-gzip-method",()=>D.gunzip(changed(2,0),owner.length));
  negative("whole-crc-mismatch",()=>D.gunzip(changed(gzip.length-8,gzip[gzip.length-8]^1),owner.length));
  negative("whole-isize-mismatch",()=>D.gunzip(changed(gzip.length-4,gzip[gzip.length-4]^1),owner.length));
  negative("truncated-member",()=>D.gunzip(gzip.slice(0,-1),owner.length));
  negative("trailing-member-byte",()=>{const bytes=new Uint8Array(gzip.length+1);bytes.set(gzip);D.gunzip(bytes,owner.length);});
  negative("smaller-explicit-output-bound",()=>D.gunzip(gzip,owner.length-1));
  negative("larger-exact-output-bound",()=>D.gunzip(gzip,owner.length+1));
  negative("stored-len-complement",()=>{const bytes=stored.slice();bytes[13]^=1;D.gunzip(bytes,9);});
  negative("reserved-deflate-type",()=>{const bytes=stored.slice();bytes[10]=7;D.gunzip(bytes,9);});

  need(inputs.observer.raw.includes("BASE = 139264")&&inputs.observer.raw.includes("TAG = 1 << 63"),"fixed observer constants");
  need(inputs.observer.raw.includes("self.start = BASE + 144 + 552 * self.slots"),"fixed observer whole extent");
  need(inputs.observer.raw.includes("offset = BASE + 128 + ((kind-1)*self.slots + slot-1)*64"),"fixed observer row formula");
  need(inputs.observer.raw.includes("offset = self.start + (page & (TAG-1)) + (index & 255)*672"),"fixed observer descriptor formula");
  need(inputs.producer.raw.includes("A.need(counts == [0] * 8 and memory.geometry_holds() == {}, message)"),"original complete zero gate");
  need(inputs.producer.raw.includes("complete_words=[str(memory.q(offset + index * 8)) for index in range(8)]"),"original decimal words");
  const q=offset=>D.u64(owner,offset),BASE=139264n,TAG=1n<<63n;
  function safe(value,description){need(typeof value==="bigint"&&value>=0n&&value<=BigInt(Number.MAX_SAFE_INTEGER),description);return Number(value);}
  const slots=q(safe(BASE+16n,"slot header")),pool=q(safe(BASE+24n,"pool header")),start=BASE+144n+552n*slots;
  need(slots>0n&&slots<=4096n&&start+pool===BigInt(owner.length),"complete original observer extent");
  need(slots===64n&&pool===262144n&&start===174736n,"actual Owner geometry");
  function row(kind,slot){
    need(Number.isInteger(kind)&&kind>=1&&kind<=8&&typeof slot==="bigint"&&slot>0n&&slot<=slots,"typed row bounds");
    const offset=BASE+128n+((BigInt(kind)-1n)*slots+slot-1n)*64n;
    return {offset:safe(offset,"row offset"),words:Array.from({length:8},(_,i)=>q(safe(offset+8n*BigInt(i),"row word")))};
  }
  function liveRow(kind,token){
    const slot=token&0xffffffn;need(((token>>24n)&255n)===BigInt(kind),"exact typed token");
    const r=row(kind,slot);need(r.words[0]===token>>32n&&r.words[1]===1n,"exact live generation");return r;
  }
  const tables=[],liveRows=[],counts=[];
  for(let kind=1;kind<=8;kind++){const all=[];let liveCount=0;
    for(let slot=1n;slot<=slots;slot++){const r=row(kind,slot),live=r.words[1]===1n;
      need(r.words[1]===0n||r.words[1]===1n,"actual live word exactly0/1");need(r.words[0]<=0xffffffffn,"slot generation bound");
      const token=(r.words[0]<<32n)|(BigInt(kind)<<24n)|slot;
      const entry={kind,slot:safe(slot,"slot index"),offset:r.offset,words:r.words.map(String),live,token:token.toString()};
      if(live){need(r.words[0]>0n,"positive live generation");liveRow(kind,token);liveCount++;
        liveRows.push({kind,slot:entry.slot,offset:entry.offset,complete_words:entry.words});}
      all.push(entry);
    }tables.push({kind,live_count:liveCount,rows:all});counts.push(liveCount);}
  same(counts,diag.exact_eight_table_counts,"all eight counts");same(liveRows,diag.complete_live_rows,"all live rows");
  need(diag.slots===safe(slots,"diagnostic slots"),"diagnostic population");
  const pages=[];
  for(let page=0;page<256;page++){
    const pointer=q(4096+page*8),hold=q(6144+page*8);
    need((pointer===0n)===(hold===0n),"paired page pointer and Hold");
    if(pointer!==0n){need((pointer&TAG)!==0n,"descriptor page arena");
      const h=liveRow(6,hold),s=liveRow(2,h.words[2]);
      need(h.words[3]===1n&&h.words[4]===0n,"ordinary page allocation Hold");
      need(s.words[2]===(pointer&(TAG-1n))&&s.words[3]===172032n&&s.words[4]===172032n,"complete page Storage");
      need(s.words[5]===1n&&s.words[6]===1n&&s.words[7]===0n,"strong/implicit-weak/unexpired page");
      need(start+s.words[2]+s.words[3]<=BigInt(owner.length),"whole physical page");
    }pages.push({page,pointer:pointer.toString(),hold:hold.toString()});
  }
  same(pages.filter(x=>x.pointer!=="0"),[{page:0,pointer:"9223372036854775808",hold:"4395630593"}],"only page0 remains");
  function node(index){
    need(index>0n&&index<q(8),"original allocated node range");
    const pointer=q(safe(4096n+(index>>8n)*8n,"node directory")),offset=start+(pointer&(TAG-1n))+(index&255n)*672n;
    need((pointer&TAG)!==0n&&offset+672n<=BigInt(owner.length),"whole descriptor extent");
    return {node:index.toString(),offset:offset.toString(),words:Array.from({length:84},(_,i)=>q(safe(offset+8n*BigInt(i),"node word")).toString())};
  }
  const geometry=[];
  for(let slot=1n;slot<=slots;slot++){const h=row(6,slot).words;
    if(h[1]===1n&&h[3]===1n&&h[4]===4n){const token=(h[0]<<32n)|(6n<<24n)|slot,n=node(h[5]),w=n.words.map(BigInt);
      need(w[0]>4n&&w[30]===1n&&w[13]===token,"geometry reverse association");
      need(w[40]===h[6]&&w[14]===h[7],"geometry incarnation/length");geometry.push({token:token.toString(),node:h[5].toString()});}
  }
  same(geometry,diag.geometry_holds,"original geometry enumeration");need(geometry.length===0,"no geometry Hold");
  const nodes=[];need(q(8)<=65536n,"descriptor population bound");
  for(let index=1n;index<q(8);index++)nodes.push(node(index));need(nodes.length===2,"actual allocated descriptors");
  const nodeFields=[["public_count",25],["graph_references",26],["tensor_row_live",30],["node_live",38],
    ["gradient_references",39],["saved_references",50],["gc_next",53],["gc_queued",54],["history_holds",75]];
  const selectedNodes=nodes.map(n=>({node:n.node,offset:n.offset,incarnation:n.words[40],
    public_token:n.words[24],fields:Object.fromEntries(nodeFields.map(([name,index])=>[name,n.words[index]]))}));
  for(const n of selectedNodes)need(Object.values(n.fields).every(v=>v==="0"),"released node live/reference/queue fields");
  const page0=[];
  for(let index=0;index<256;index++){
    const offset=safe(start+BigInt(index)*672n,"page0 descriptor offset"),words=Array.from({length:84},(_,i)=>q(offset+8*i));
    page0.push({index,allocated:index>0&&BigInt(index)<q(8),nonzero_word_count:words.filter(x=>x!==0n).length,
      tensor_row_live:words[30].toString(),node_live:words[38].toString()});
  }
  need(page0.every(x=>x.tensor_row_live==="0"&&x.node_live==="0"),"no live descriptor in page0");
  same(page0.filter(x=>x.nonzero_word_count!==0).map(x=>x.index),[1,2],"two stale bodies in retained page");

  const freeCount=q(safe(BASE+32n,"free extent count")),freeBase=BASE+128n+512n*slots,freeCapacity=slots+1n;
  need(freeCount<=freeCapacity,"original free extent population bound");
  const freeRows=[];
  for(let index=0n;index<freeCapacity;index++){
    const at=safe(freeBase+16n*index,"complete free extent row"),offset=q(at),bytes=q(at+8),active=index<freeCount;
    if(active)need(offset<=pool&&bytes<=pool-offset&&(offset&15n)===0n&&(bytes&15n)===0n,"active free extent aligned inside pool");
    freeRows.push({index:index.toString(),active,offset:offset.toString(),bytes:bytes.toString()});
  }
  const activeFree=freeRows.filter(x=>x.active);
  same(activeFree,[{index:"0",active:true,offset:"172032",bytes:"90112"}],"exact actual remaining free extent");
  const extentCover=[...activeFree.map(x=>({kind:"free",offset:BigInt(x.offset),bytes:BigInt(x.bytes)})),
    ...tables[1].rows.filter(x=>x.live).map(x=>({kind:"live-storage",offset:BigInt(x.words[2]),bytes:BigInt(x.words[4])}))].sort((a,b)=>a.offset<b.offset?-1:a.offset>b.offset?1:0);
  let nextExtent=0n;for(const extent of extentCover){need(extent.offset===nextExtent,"exact complete pool partition");nextExtent+=extent.bytes;}
  need(nextExtent===pool,"free plus live Storage cover whole pool");
  const allWords=[];for(let offset=0;offset<owner.length;offset+=8)allWords.push(q(offset).toString());
  same(JSON.parse(inputs.owner_words.raw),{schema:"heptatorch.complete-captured-owner.lossless-u64.v1",
    original_owner:H.identity(owner),byte_order:"little-endian",word_bytes:8,word_count:owner.length/8,words:allWords},"all54610 lossless u64 words");
  const reconstructed=new Uint8Array(owner.length);
  allWords.forEach((text,index)=>{need(/^(0|[1-9][0-9]*)$/.test(text),"canonical unsigned decimal");
    let v=BigInt(text);need(v>=0n&&v<=(1n<<64n)-1n,"unsigned64 range");
    for(let i=0;i<8;i++){reconstructed[index*8+i]=Number(v&255n);v>>=8n;}});
  need(reconstructed.every((v,i)=>v===owner[i]),"every Owner byte equals all-u64 inverse");

  const sourcePackets=[],functionMap=new Map(),duplicateFunctions=[];
  const aggregate={blob_sha:"6fa07727fc7e885894116b6521361646363eee58",bytes:14593108,
    sha256:"fb2ebdcbb20c661ef14749d835cd3b27fcbbf852f3f8ff297baac1fcd7852dbb"};
  for(const role of ["page_packet","gc_packet","record_packet","handle_packet","gc_address_packet"]){
    const packet=JSON.parse(inputs[role].raw),functions=packet.functions||packet.complete_functions;same(identity(packet.source),aggregate,"source parent "+role);
    for(const f of functions){
      same(H.identity(f.complete_body),f.identity,"complete body "+f.name);
      need(f.complete_body.startsWith("fn "+f.name+"(")&&f.complete_body.endsWith("\nend\n"),"complete function frame");
      need(Number.isSafeInteger(f.source_offset)&&f.source_offset>=0&&f.source_offset+f.identity.bytes<=packet.source.bytes,"source interval");
      if(functionMap.has(f.name)){same(functionMap.get(f.name).body,f.complete_body,"duplicate full body "+f.name);duplicateFunctions.push(f.name);}
      else functionMap.set(f.name,{body:f.complete_body,pin:f.identity,source_offset:f.source_offset,packet:inputs[role].pin});
    }sourcePackets.push({pin:inputs[role].pin,functions:functions.length,source:packet.source});
  }

  const gcIndex=JSON.parse(inputs.gc_address_packet.raw);
  need(gcIndex.scope.GC_direct_callsite_index_complete===true&&gcIndex.scope.address_index_intrablock_only===true
    &&gcIndex.scope.cross_block_or_interprocedural_computed_addresses_not_claimed_exhaustive===true,"root-provided exact index scope");
  const observedDirect=[];
  for(const f of gcIndex.complete_functions){
    const calls=[...f.complete_body.matchAll(/\{"function":"(graph_collect|graph_collect_since)"\}/g)].map(m=>({callee:m[1],function_offset:m.index}));
    if(calls.length)observedDirect.push({name:f.name,owner:f.owner,calls});
  }
  same([...observedDirect].sort((a,b)=>a.name.localeCompare(b.name)),
    [...gcIndex.complete_direct_GC_callsite_scan].sort((a,b)=>a.name.localeCompare(b.name)),"all indexed caller complete-body callsites");
  need(observedDirect.length===41,"fixed41 directly indexed GC callers");
  for(const a of gcIndex.exact_intrablock_constant_address_accesses){
    const f=functionMap.get(a.name);need(!!f,"exact-address complete function");
    need(f.body.split("\n")[a.line-1]===a.instruction,"exact source instruction at indexed line");
    need(a.absolute_address==="32"||a.absolute_address==="40","indexed address class");
  }
  function fn(name){need(functionMap.has(name),"source function "+name);return functionMap.get(name);}
  function contains(name,text,label){need(fn(name).body.includes(text),label);}
  contains("descriptor_page",'v16:u64 = const() {"value":172032}',"descriptor-page exact allocation");
  contains("descriptor_page",'{"function":"alloc"}',"descriptor_page allocates explicitly");
  contains("dptr",'{"value":4096}',"dptr original directory");
  need(!fn("dptr").body.includes('"function":"alloc"')&&!fn("dptr").body.includes('"function":"descriptor_page"'),"dptr does not allocate");
  contains("graph_collect",'{"function":"graph_collect_since"}',"original collection delegation");
  need(!fn("graph_collect_since").body.includes('"function":"hold_release"'),"no direct page-Hold release in original collect");
  contains("so_slot_drop",'v15:u64 = const() {"value":8}',"drop preserves first generation word");
  contains("so_slot_drop",'v17:u64 = const() {"value":56}',"drop clears trailing56 bytes");
  contains("so_slot_new",'{"value":4294967295}',"generation exhaustion check");
  contains("so_slot_new",'v44:u64 = int.add.wrap(v42,v43)',"generation increment on allocation");
  contains("rankn_previous_public_node",'{"function":"so_tensor_live"}',"public lookup first checks typed live Tensor");
  contains("so_tensor_live",'v3:u64 = call(v0,v2,v1) {"function":"so_slot_lookup"}',"typed Tensor requires original live generation lookup");
  contains("ua2019_state_header","v152:bool = compare.ge(v151,v145)","boundary must be less than nextnode");
  contains("ua2019_state_header","v171:bool = compare.ne(v169,v170)","zero epoch requires zero boundary");
  contains("rankn_previous_public_node",'v71:bool = compare.ne(v70,v57)',"public descriptor token equality");
  contains("rankn_previous_public_node",'{"value":304}',"public descriptor live check");
  contains("rankn_previous_valid",'v20:bool = compare.ge(v13,v19)',"raw node range check");
  contains("softmin_protocol_previous_graph_reset",'v27:bool = compare.ne(v25,v26)',"reset existing epoch check");
  contains("softmin_protocol_previous_graph_reset",'v38:bool = compare.ne(v29,v37)',"reset boundary protocol");
  contains("softmin_protocol_previous_graph_reset",'v228:u64 = int.add.wrap(v226,v227)',"reset frees pages after highest retained page");
  const creatorName="scalar_previous_typed_descriptor",begin=inputs.original_unit01.raw.indexOf("fn "+creatorName+"(");
  need(begin===103191&&inputs.original_unit01.raw.indexOf("fn "+creatorName+"(",begin+1)===-1,"unique complete creator in original unit");
  const end=inputs.original_unit01.raw.indexOf("\nend\n",begin)+5,creator=inputs.original_unit01.raw.slice(begin,end);
  same(H.identity(creator),{blob_sha:"97470a57d16d2ea2dccddc7a6a0fb4fe270f856e",bytes:14798,
    sha256:"835a48e7d9c3ec75233dbc8138f7a9b1129612098fb9bee2dff740170b8b00ff"},"entire original creator");
  need(creator.includes('v152:u64 = const() {"value":120}')&&creator.includes('v154:u64 = const() {"value":18446744073709551615}'),"global incarnation overflow checked");
  need(creator.includes("v487:u64 = int.add.wrap(v486,v483)")&&creator.includes('v489:u64 = const() {"value":320}'),"incarnation increment and descriptor write");
  need(creator.includes('v352:u64 = call(v341,v349) {"function":"descriptor_page"}'),"creator explicitly ensures page");
  need(creator.includes('v777:u64 = call(v759,v774,v776) {"function":"putw"}'),"creator advances nextnode");

  const headers=[0,8,16,24,32,40,48,56,64,72,80,88,96,104,112,120,3968,3976,3984,3992,4000,4008].map(offset=>({offset,value:q(offset).toString()}));
  need(q(8)===3n&&q(32)===0n&&q(40)===0n&&q(120)===2n,"actual nextnode/epoch/boundary/incarnation");
  need([48,56,80,88,96,104,112,3968,3976,3984,3992,4000,4008].every(offset=>q(offset)===0n),"actual original header scratch/alias/GC queue all zero");
  const safety=[
    {id:"sole-residual-page",scope:"captured bytes",conclusion:"The only live rows are page0 Storage4328521729 and its ordinary Hold4395630593; all256 descriptors in that page are inactive. This is an observed retained descriptor page, not an inferred tensor-data or geometry leak.",functions:["descriptor_page","alloc"]},
    {id:"read-side-does-not-allocate",scope:"complete source",conclusion:"dptr reads directory4096 and adds the in-page offset. It neither allocates nor rejects a zero directory. Explicit descriptor_page performs allocation. Freeing page0 while existing code still traverses node1/2 requires a separately proven safe traversal boundary.",functions:["dptr","descriptor_page","graph_collect_since","rankn_previous_valid"]},
    {id:"reset-is-not-ordinary-drop",scope:"complete source",conclusion:"drop_tensor calls graph_collect. The complete original collector has no direct descriptor-page Hold release. graph_reset has a separate epoch/boundary protocol and frees pages strictly after the highest retained page; even a zero highest node starts at page1. The captured cleanup does not prove graph_reset executed.",functions:["drop_tensor","graph_collect","graph_collect_since","softmin_protocol_previous_graph_reset"]},
    {id:"preserve-slot-generations",scope:"complete source",conclusion:"so_slot_drop preserves the first generation word. so_slot_new increments it and refuses exhausted generations. Any page-reclamation patch must preserve these table generations and the typed live lookup; zeroing whole tables could resurrect old public tokens.",functions:["so_slot_drop","so_slot_new","so_slot_lookup","so_tensor_live","rankn_previous_public_node"]},
    {id:"preserve-incarnation-and-epoch-domains",scope:"complete source",conclusion:"Original descriptor creation checks/increments global120 and writes descriptor+320. Global8 nextnode is a different field. Global32/40 govern graph_reset admissibility. ua2019_state_header requires boundary40<nextnode8, and epoch32==0 implies boundary40==0. Resetting nextnode to1 while retaining a nonzero boundary creates an invalid next-frame header. Page reclamation must not silently reset incarnation or reinterpret reset epoch/boundary state.",functions:["scalar_previous_typed_descriptor","softmin_protocol_previous_graph_reset","ua2019_state_header"]},
    {id:"release-through-original-ownership",scope:"complete source",conclusion:"hold_release follows the Hold's Storage token, calls so_storage_release, then drops the Hold. The sole observed Storage has strong1, implicit-weak1, unexpired0. A patch must use valid ownership release and maintain allocator extents, not only clear directory words.",functions:["hold_release","so_storage_release","so_extent_release","so_slot_drop"]},
    {id:"native-safety-still-required",scope:"pending patch qualification",conclusion:"A future patch still needs actual release/reallocate/stale-token checks, page-boundary and mixed live/dead graphs, queue/alias/scratch compatibility, reset epoch behavior, and the unchanged all-eight-zero gate. This decoder does not execute or qualify a repair.",functions:[]}
  ];
  const selectedNames=[...new Set(safety.flatMap(x=>x.functions))].filter(x=>x!==creatorName);
  const selectedFunctions=selectedNames.map(name=>{const f=fn(name);return {name,identity:f.pin,source_offset:f.source_offset,packet:f.packet};});
  selectedFunctions.push({name:creatorName,identity:H.identity(creator),source_offset:begin,unit:inputs.original_unit01.pin});
  return {
    schema:"heptatorch.complete-captured-owner.independent-decode.v1",
    status:"PASS_COMPLETE_CAPTURED_OWNER_DECODE_ONLY",
    execution:{hosted_ECMAScript:true,CPython:false,HIA_reexecuted:false,repair_executed:false,native_numeric_qualification:false,full_PyTorch_qualification:false},
    original_failure:{pin:inputs.failure.pin,type:failure.type,zero_gate_message:originalMessage,diagnostic_schema:diag.schema},
    complete_inputs:rows.map(([role,pin])=>({role,...pin})),
    gzip:{identity:H.identity(gzip),complete_base64:diag.complete_Owner_gzip_base64,report:inflated.report},
    complete_owner:{identity:H.identity(owner),base64_carrier:inputs.owner_base64.pin,all_u64_words:inputs.owner_words.pin,
      all_word_count:allWords.length,u64_representation:"unsigned decimal strings computed with BigInt; byte-exact full inverse verified",
      header:headers,owner_extent:{base:BASE.toString(),slots:slots.toString(),pool:pool.toString(),pool_start:start.toString(),bytes:owner.length}},
    eight_table_counts:counts,complete_tables:tables,complete_live_rows:liveRows,geometry_holds:geometry,
    allocator_extents:{count:freeCount.toString(),capacity:freeCapacity.toString(),physical_table_offset:freeBase.toString(),complete_rows:freeRows,whole_pool_partition:extentCover.map(x=>({kind:x.kind,offset:x.offset.toString(),bytes:x.bytes.toString()}))},
    complete_page_directory:pages,allocated_descriptors:nodes,selected_descriptor_fields:selectedNodes,whole_page0_descriptor_population:page0,
    source_review:{scope:"Whole immutable packets and original unit01 read; every listed function body identity verified. Whole14.59MB aggregate projection is root-provided provenance, not newly re-read here.",
      packets:sourcePackets,packet_function_entries:sourcePackets.reduce((n,x)=>n+x.functions,0),unique_packet_functions:functionMap.size,
      exact_duplicate_functions:duplicateFunctions,selected_functions:selectedFunctions,safety_findings:safety,
      direct_GC_caller_index:{count:observedDirect.length,verified_calls:observedDirect,provenance_scope:gcIndex.scope},
      exact_intrablock_32_40_accesses:gcIndex.exact_intrablock_constant_address_accesses,patch_written:false},
    decoder_controls:{total:tests.length,positive:tests.filter(x=>!x.expected_rejection).length,negative:tests.filter(x=>x.expected_rejection).length,controls:tests},
    checks
  };
}
