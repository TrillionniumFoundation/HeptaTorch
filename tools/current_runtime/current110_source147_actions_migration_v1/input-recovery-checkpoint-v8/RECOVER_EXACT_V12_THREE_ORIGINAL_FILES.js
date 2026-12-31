function(codec,sha256,sha1,checkpointRaw,specRaw){
 const need=codec.need,start=Date.now();
 const pin=(x)=>sha256(typeof x==="string"?codec.bytes(x):x);
 function git(raw){const b=typeof raw==="string"?codec.bytes(raw):raw,h=codec.bytes("blob "+b.length+"\0"),x=new Uint8Array(h.length+b.length);x.set(h);x.set(b,h.length);return sha1(x);}
 const cp=pin(checkpointRaw);
 need(cp.bytes===2273842&&cp.sha256==="6fa654dc1d8a93f6f807b7175cce8a017f206a76bc3e13706b261775a08afa7c"&&git(checkpointRaw)==="35fc9e785ac7f925cb6916389eee228a45588aed","whole immutable original v12 failure checkpoint");
 const sp=pin(specRaw);need(sp.bytes===1175961&&sp.sha256==="44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356","whole original v14 fixed specification");
 const source=JSON.parse(checkpointRaw),spec=JSON.parse(specRaw);need(source.whole_native_response_strings_preserved===true&&Object.keys(source.native).length===70,"all70 original complete response strings");
 const choices=[
 ["CORE_INPUTS",81964,"f9ca17c7af06e0a0423627dfceddc87bc0465a1aa2e2fbc62c6915c351c0209f","COMPLETE_ORIGINAL_V12_CORE_INPUTS.json"],
 ["QUERY_INPUTS",104972,"b8cc3d825050e741fc3631f1710878b3f020a0bba91e7c5c2d233f0475e5a5a1","COMPLETE_ORIGINAL_V12_QUERY_INPUTS.json"],
 ["QUERY_RESULT",130508,"3770efcd5cada7336b79fbc09b46313f38cc3d8da41f6dac7a57cc5f286ab4e2","COMPLETE_ORIGINAL_V12_QUERY_RESULT.json"]
 ];
 const recovered=[];
 for(const[label,size,sha256Expected,name]of choices){
  const prefix="actual-source/full-pages/H_"+label,bk=prefix+"_BEFORE.raw.json",ak=prefix+"_AFTER.raw.json";
  const beforeRaw=source.native[bk],afterRaw=source.native[ak];need(typeof beforeRaw==="string"&&beforeRaw===afterRaw,"whole original before/after response equality");
  const before=JSON.parse(beforeRaw);need(before.size===size&&before.sha256===sha256Expected&&typeof before.version==="string","original whole file metadata");
  const matches=spec.fixed_inputs.filter(x=>x.sha256===sha256Expected);need(matches.length>0&&matches.every(x=>x.bytes===size)&&matches.some(x=>x.path===before.path),"independent original fixed input identities");
  const keys=Object.keys(source.native).filter(k=>k.startsWith(prefix+"_PAGE_")).sort();need(keys.length===2,"all two original complete pages");
  const full=new Uint8Array(size),pages=[];let at=0;
  for(const key of keys){const original=source.native[key],p=JSON.parse(original),b=codec.b64(p.data_base64);
   need(p.path===before.path&&p.version===before.version&&p.size===size&&p.offset===at,"single original stable entity and contiguous offset");
   need(p.next_offset===at+b.length&&p.next_offset<=size&&p.eof===(p.next_offset===size)&&pin(b).sha256===p.chunk_sha256,"original page bytes hash bounds and EOF");
   full.set(b,at);at=p.next_offset;pages.push({checkpoint_key:key,complete_original_response:pin(original),offset:p.offset,next_offset:p.next_offset,eof:p.eof,chunk:pin(b)});
  }
  const result=pin(full);need(at===size&&result.bytes===size&&result.sha256===sha256Expected,"entire independently fixed original byte body");
  const text=codec.utf8(full);need(codec.bytes(text).length===size,"strict full UTF8 inverse");JSON.parse(text);
  recovered.push({name,...result,computed_git_blob_sha:git(full),raw_utf8:text,fixed_paths:matches.map(x=>x.path),original_observation:{path:before.path,version:before.version,before:{checkpoint_key:bk,...pin(beforeRaw)},after:{checkpoint_key:ak,...pin(afterRaw)},before_after_complete_response_bytes_equal:true,pages},fresh_current_entity_or_historical_execution_claimed:false});
 }
 return{schema:"heptatorch.source147.actual-original-v12-three-page-chains.v1",status:"PASS_COMPLETE_ORIGINAL_BYTES_ONLY",source_checkpoint:{...cp,git_blob_sha:"35fc9e785ac7f925cb6916389eee228a45588aed"},source_fixed_spec:sp,recovered,new_unique_bodies:3,new_unique_bytes:recovered.reduce((n,x)=>n+x.bytes,0),observed_cloud_elapsed_ms:Date.now()-start,original_integer_lexemes_preserved:true,numeric_JSON_subtrees_reserialized:false,SOURCE_executed:false,native_executed:false,models_executed:false,H_workload_started:false,original_resource_gate_executed:false};
}
