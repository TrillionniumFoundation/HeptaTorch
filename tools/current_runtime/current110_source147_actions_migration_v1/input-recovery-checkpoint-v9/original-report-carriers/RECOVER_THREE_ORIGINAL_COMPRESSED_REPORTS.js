function(codec,sha256,sha1,capsuleRaw,specRaw,knownRaw){
 const need=codec.need,start=Date.now(),pin=x=>sha256(typeof x==="string"?codec.bytes(x):x);
 function git(x){const b=typeof x==="string"?codec.bytes(x):x,h=codec.bytes("blob "+b.length+"\0"),v=new Uint8Array(h.length+b.length);v.set(h);v.set(b,h.length);return sha1(v);}
 function same(p,q){return p.bytes===q.bytes&&p.sha256===q.sha256;}
 function original(x){need(same(pin(x.raw_utf8),x)&&git(x.raw_utf8)===x.git_blob_sha,"complete original Git donor");return JSON.parse(x.raw_utf8);}
 const cap=pin(capsuleRaw);need(cap.bytes===2282155&&cap.sha256==="4c8c277c68966e188e80a2b57dc98a2e01242f87007760e4336cea02da70c4c4","whole frozen report carrier");
 need(same(pin(specRaw),{bytes:1175961,sha256:"44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356"}),"whole original fixed specification");
 need(same(pin(knownRaw),{bytes:51663,sha256:"772cece457549d5262e7e195f4a7243f81db79e5a0575254e1ebdb921477ea1a"}),"whole known738 baseline");
 const capsule=JSON.parse(capsuleRaw),spec=JSON.parse(specRaw),known=new Set(JSON.parse(knownRaw)),targets=new Map();
 need(capsule.schema==="heptatorch.source147.complete-original-report-page-carriers.v1"&&capsule.reports.length===3&&known.size===738&&spec.fixed_inputs.length===2564,"exact complete populations");
 for(const x of spec.fixed_inputs){if(targets.has(x.sha256)){need(targets.get(x.sha256).bytes===x.bytes,"one target identity");targets.get(x.sha256).paths.push(x.path);}else targets.set(x.sha256,{bytes:x.bytes,sha256:x.sha256,paths:[x.path]});}
 need(targets.size===1215,"all original unique bodies");const sizes=new Set([...targets.values()].filter(x=>!known.has(x.sha256)).map(x=>x.bytes)),found={},seenJSON=new Set(),scans={string_values:0,JSON_documents:0,JSON_nodes:0,invalid_nested_JSON:0},reports=[];
 function candidate(raw,where){const b=codec.bytes(raw);if(!sizes.has(b.length))return;const p=pin(b),t=targets.get(p.sha256);if(!t||known.has(p.sha256))return;need(t.bytes===p.bytes,"independent original entire file");if(found[p.sha256])return;found[p.sha256]={...p,computed_git_blob_sha:git(b),raw_utf8:raw,fixed_paths:t.paths,origin:where};}
 function scan(raw,where,depth){
  need(depth<32,"bounded nested original JSON carrier");candidate(raw,where);const t=raw.trim();if(t.length<2||!"[{".includes(t[0])||!"]}".includes(t.at(-1)))return;
  const hash=pin(raw).sha256;if(seenJSON.has(hash))return;seenJSON.add(hash);let obj;try{obj=JSON.parse(raw);}catch{scans.invalid_nested_JSON++;return;}scans.JSON_documents++;
  const stack=[{value:obj,path:[]}];while(stack.length){const{value,path}=stack.pop();need(++scans.JSON_nodes<=10000000&&path.length<=128,"bounded exact JSON values");
   if(typeof value==="string"){scans.string_values++;candidate(value,{source:where,JSON_path:path});const v=value.trim();if(v.length>1&&"[{".includes(v[0])&&"]}".includes(v.at(-1)))scan(value,{source:where,JSON_path:path},depth+1);}
   else if(Array.isArray(value)){for(let i=value.length-1;i>=0;i--)stack.push({value:value[i],path:[...path,i]});}
   else if(value&&typeof value==="object")for(const[k,v]of Object.entries(value))stack.push({value:v,path:[...path,k]});
  }
 }
 const exact=[
  ["binding-v6",124557,"dc6b58b542433cf1a59022e3b79a7796889e0d729d2d0dee7ed2ccb2cb890248",1347518,"73486d15ecfa89197fdb08ed80daf97df3844fef59deedfab3576c24a95852a5",2],
  ["install-v6",779731,"4a9e57d74dd62e5c52dec9fdeccf25577d44b9b8033f4ef7a6bc393a657b0fd7",6500831,"70c56be6d9a88953efef2668e1119bc8eb8b67c344f4c7a437eb9fce5b9d38cb",12],
  ["install-v7",786628,"d94251b566aa0bd4c4111fd11b8e71dba71078cae1bd86c03969b469a96cddbc",6590411,"73b278e580833b925813d9b2ff957dcd37d84c944e8f3aec5ee0c6f4549fcd59",13]
 ];
 for(let i=0;i<3;i++){
  const r=capsule.reports[i],[id,cb,ch,db,dh,count]=exact[i];need(r.id===id&&same(r.compressed,{bytes:cb,sha256:ch})&&same(r.decoded,{bytes:db,sha256:dh})&&r.pages.length===count,"exact three original report declarations");
  const m=original(r.metadata_source);need(same(m[r.metadata_source.compressed_field],r.compressed)&&same(m.report,r.decoded),"independent complete original declaration");
  const compressed=new Uint8Array(cb),pages=[];let at=0;
  for(const source of r.pages){const p=original(source),b=codec.b64(p.data_base64);need(p.path===r.original_file_path&&p.version===r.original_version&&p.size===cb&&p.offset===at,"original complete same-version contiguous pages");need(p.next_offset===at+b.length&&p.next_offset<=cb&&p.eof===(p.next_offset===cb)&&pin(b).sha256===p.chunk_sha256,"original page full hash bounds and EOF");compressed.set(b,at);at=p.next_offset;pages.push({git_blob_sha:source.git_blob_sha,bytes:source.bytes,sha256:source.sha256,offset:p.offset,next_offset:p.next_offset,eof:p.eof,chunk:pin(b)});}
  need(at===cb&&same(pin(compressed),r.compressed),"entire original compressed report");const decoded=codec.inflate(compressed,db);need(same(pin(decoded),r.decoded),"strict single zlib EOF Adler32 cap and whole decoded report");
  const raw=codec.utf8(decoded);need(codec.bytes(raw).length===db,"strict complete UTF8 inverse");const j=JSON.parse(raw);
  const report={id,compressed:r.compressed,decoded:r.decoded,original_version:r.original_version,metadata_source:{git_blob_sha:r.metadata_source.git_blob_sha,bytes:r.metadata_source.bytes,sha256:r.metadata_source.sha256},pages,top_keys:Object.keys(j),raw_utf8:raw};
  reports.push(report);scan(raw,{original_report_id:id,compressed:r.compressed,decoded:r.decoded},0);
 }
 const recovered=Object.values(found),now=new Set([...known,...recovered.map(x=>x.sha256)]);
 return{schema:"heptatorch.source147.actual-three-original-report-inverses.v1",status:"PASS_EXACT_ORIGINAL_REPORTS_AND_STRING_BODIES",carrier:cap,reports,recovered,stats:scans,new_original_unique_bodies:recovered.length,new_original_bytes:recovered.reduce((n,x)=>n+x.bytes,0),cumulative_original_unique_bodies:now.size,cumulative_original_bytes:[...targets.values()].filter(x=>now.has(x.sha256)).reduce((n,x)=>n+x.bytes,0),remaining_unique_bodies:[...targets.values()].filter(x=>!now.has(x.sha256)).length,remaining_unique_bytes:[...targets.values()].filter(x=>!now.has(x.sha256)).reduce((n,x)=>n+x.bytes,0),observed_cloud_elapsed_ms:Date.now()-start,original_number_lexemes_preserved:true,numeric_JSON_subtrees_reserialized:false,original_resource_gate_executed:false,SOURCE_executed:false,H_workload_started:false};
}
