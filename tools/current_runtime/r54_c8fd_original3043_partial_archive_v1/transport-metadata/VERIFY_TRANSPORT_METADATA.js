function verifyFailedNativeTransportMetadata(raw,reportRaw,B,E) {
  const need=(x,m)=>{if(!x)throw Error(m);};
  need(B.pin(raw).bytes===1043567&&B.pin(raw).sha256==="4f4a91936f8483eecb01c12993da595d41c7aa91abd81df86418c7e83b66820e","exact transport bytes");
  need(B.pin(reportRaw).bytes===5500&&B.pin(reportRaw).sha256==="52558d80ae25e6172f25a3de1af65d9a61b978738a718b9bfb0a11807439e25a","exact original REPORT bytes");
  const t=JSON.parse(raw),r=JSON.parse(reportRaw),whole={bytes:137235763,name:"PAYLOAD.bin",sha256:"9c8cc42876ed3e20fc69d4bb8412f4019bcd252ad6eaaef1af8d85e79c075112"};
  need(E(t)===raw,"canonical complete transport and exact JSON integers");
  need(JSON.stringify(Object.keys(t).sort())===JSON.stringify(["pages","parts","payload"]),"three exact transport roles");
  need(E(t.payload)===E(whole)&&E(r.payload)===E(whole),"actual whole payload identity");
  need(r.status==="PASS_COMPLETE_BYTES_ARCHIVE_OF_FAILED_NATIVE_RUN"&&r.page_count===2979&&r.part_count===262,"original actual metadata");
  need(t.pages.length===2979&&t.parts.length===262,"complete page/part population");
  const digest=x=>typeof x==="string"&&/^[0-9a-f]{64}$/.test(x);
  let end=0;
  for(let i=0;i<t.pages.length;i++){
    const p=t.pages[i],n=Math.min(46080,whole.bytes-end);
    need(Object.keys(p).sort().join(",")==="bytes,decoded,name,offset,sha256"&&Object.keys(p.decoded).sort().join(",")==="bytes,sha256","exact page row fields");
    need(p.name==="payload.page"+String(i).padStart(5,"0")+".b64"&&p.offset===end&&p.decoded.bytes===n&&p.bytes===4*Math.ceil(n/3)&&digest(p.sha256)&&digest(p.decoded.sha256),"each page identity and exact contiguous geometry");
    end+=n;
  }
  need(end===whole.bytes,"all pages cover whole compressed payload");
  end=0;
  for(let i=0;i<t.parts.length;i++){
    const p=t.parts[i],n=Math.min(524288,whole.bytes-end);
    need(Object.keys(p).sort().join(",")==="bytes,decoded,index,name,offset,sha256"&&Object.keys(p.decoded).sort().join(",")==="bytes,sha256","exact part row fields");
    need(p.name==="PAYLOAD.part"+String(i).padStart(4,"0")+".json"&&p.index===i&&p.offset===end&&p.decoded.bytes===n&&Number.isSafeInteger(p.bytes)&&p.bytes>n&&digest(p.sha256)&&digest(p.decoded.sha256),"each original part identity and exact contiguous geometry");
    end+=n;
  }
  need(end===whole.bytes,"all parts cover whole compressed payload");
  return {schema:"failed-native-transport-complete-metadata-binding.v1",status:"PASS_COMPLETE_METADATA_ONLY",report:B.pin(reportRaw),transport:B.pin(raw),payload:whole,pages:2979,parts:262,last_page_raw_bytes:9523,last_part_raw_bytes:396595,all_original_row_fields_checked:true,all_offsets_and_lengths_contiguous:true,transport_canonical_bytes_exact:true,opaque_REPORT_integer_lexemes_preserved_in_original:true,payload_pages_read:0,payload_parts_reconstructed:0,payload_whole_hash_not_recomputed:true,bulk_authorized:false,missing_native_outputs:r.original_missing_outputs,native_qualification:false,SOURCE_qualification:false};
}