async function readSourceASCIIGroup(start,end){
 function exact(raw){return JSON.parse(raw.replace(/"(?:\\[\s\S]|[^"\\])*"|(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)/g,(m,n)=>n&&/^-?\d+$/.test(n)&&n.length>15?JSON.stringify(n):m));}
 const ix=exact(load("sgd:compactprofile:source-custody-raw:INDEX.json")),parts=ix.base64_parts.slice(start,end);
 const batches=[];for(let i=0;i<parts.length;i+=3)batches.push(parts.slice(i,i+3));
 if(batches.length>2||!parts.length)throw Error("two bounded H readers and nonempty exact range");
 const rs=await Promise.allSettled(batches.map(rows=>tools.mcp__codex_apps__h_read_multiple_files({host:"ai395",paths:rows.map(p=>p.text_file),max_file_bytes:65536,max_response_bytes:262144})));
 for(let i=0;i<rs.length;i++)store("sgd:compactprofile:ascii-source-original-attempt:"+start+":"+i,rs[i].status==="fulfilled"?rs[i].value:{rejected:String(rs[i].reason)});
 const decode=eval("("+load("sgd:f64cache:ascii-b64-decoder")+")"),H=eval(load("recovery:hash-utf8")+"\nhashesUTF8"),HB=eval(load("recovery:hash-utf8")+"\nhashesBytes"),receipts=[];
 for(let i=0;i<rs.length;i++){
  if(rs[i].status!=="fulfilled")throw Error(String(rs[i].reason));
  const response=rs[i].value;store("sgd:compactprofile:ascii-source-attempt:"+start+":"+i,response);
  const r=JSON.parse(response.content.find(x=>x.type==="text").text);
  if(r.truncated||r.files?.length!==batches[i].length)throw Error("whole bounded response");
  for(let k=0;k<r.files.length;k++){
   const f=r.files[k],p=batches[i][k],stat=p.physical,version=[stat.dev,stat.ino,stat.size,stat.mtime_ns,stat.ctime_ns].join(":");
   if(f.path!==p.text_file||f.version!==version||!f.eof||f.size!==p.text.bytes)throw Error("same physical textual part");
   const tpin=H(f.text);for(const key of ["bytes","sha256","git_blob_sha"])if(tpin[key]!==p.text[key])throw Error("whole textual part "+key);
   if(f.sha256!==tpin.sha256)throw Error("connector text hash");
   const decoded=decode(f.text),dpin=HB(Uint8Array.from(decoded,c=>c.charCodeAt(0)));
   for(const key of ["bytes","sha256","git_blob_sha"])if(dpin[key]!==p.decoded[key])throw Error("independent decoded part "+key);
   store("sgd:compactprofile:decoded-source-part:"+p.index,decoded);
  }
  receipts.push({expected_parts:batches[i],original_tool_response:response});
 }
 const payload={schema:"heptatorch.complete_original_capsule_lossless_text_transport.v1",whole_ZIP:ix.ZIP,start_index:start,end_index:end,decoded_offset:parts[0].offset,next_decoded_offset:parts.at(-1).offset+parts.at(-1).decoded.bytes,receipts};
 const freeze=eval(load("recovery:helpers")+"\nfreezeBody"),base=load("sgd:compactprofile:prefix-path");
 const row=await freeze(JSON.stringify(payload,null,2)+"\n",base+"/source-custody/parts-"+String(start).padStart(3,"0")+"-"+String(end-1).padStart(3,"0")+".json");
 const groups=load("sgd:compactprofile:ascii-source-groups")||[];groups.push({...row,start,end,offset:payload.decoded_offset,next_offset:payload.next_decoded_offset});store("sgd:compactprofile:ascii-source-groups",groups);
 store("blob:"+row.git_blob_sha,null);for(let i=0;i<rs.length;i++)store("sgd:compactprofile:ascii-source-attempt:"+start+":"+i,null);
 return groups.at(-1);
}