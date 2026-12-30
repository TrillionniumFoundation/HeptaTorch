async function readPageBatch(start){
 const E=eval("("+load("pythonStyleJSON")+")"),N=eval("("+load("hnorm")+")"),B=eval("("+load("byteTools")+")")(),D=eval("("+load("decodeBase64")+")"),up=eval("("+load("gitUploadVerified")+")");
 const q=load("r54Original32V2PageReport"),pages=q.pages.slice(start,start+4),args={host:"ai395",paths:pages.map(x=>x.file.path),max_file_bytes:65536,max_response_bytes:262144};
 if(start%4||!pages.length)throw Error("exact page batch");
 let original=load("r54Original32V2PagesBatchRaw:"+start);
 if(!original){original=await tools.mcp__codex_apps__h_read_multiple_files(args);store("r54Original32V2PagesBatchRaw:"+start,original);store("r54Original32V2PagesBatchArgs:"+start,args);}
 const receipt=E({schema:"r54.c8fd.original32-v2.pages-original-MCP.v1",tool:"h.read_multiple_files",arguments:args,original_response:original});
 const pub=await up(receipt,"r54Original32V2PageBatchPublished:"+start);
 store("r54Original32V2PageBatchAllResponseRow:"+start,{git_blob:pub.sha,bytes:pub.bytes,sha256:pub.sha256});
 const r=N(original);
 if(r.truncated!==false||r.encoding!=="utf-8"||r.snapshot_scope!=="independent_file"||r.atomic_snapshot!==false||r.files?.length!==pages.length)throw Error("whole page batch response");
 const checked=[];
 for(let j=0;j<pages.length;j++){
  const f=r.files[j],p=pages[j],b=D(f.text);
  if(f.path!==p.file.path||f.size!==p.file.bytes||f.sha256!==p.file.sha256||f.eof!==true||typeof f.version!=="string"||B.pin(f.text).bytes!==p.file.bytes||B.sha256(f.text)!==p.file.sha256||b.length!==p.raw.bytes||B.sha256(b)!==p.raw.sha256)throw Error("whole exact page "+p.page_index);
  checked.push({page_index:p.page_index,path:f.path,bytes:f.size,sha256:f.sha256,version:f.version,raw:p.raw});
 }
 const row={first_page:start,page_count:pages.length,receipt:{git_blob:pub.sha,bytes:pub.bytes,sha256:pub.sha256},pages:checked};
 store("r54Original32V2PageBatchRow:"+start,row);
 for(let j=0;j<pages.length;j++)store("r54Original32V2Page:"+pages[j].page_index,{text:r.files[j].text,version:r.files[j].version});
 store("r54Original32V2PagesBatchRaw:"+start,null);store("r54Original32V2PageBatchPublished:"+start,null);store("gitcache:"+pub.sha,{bytes:pub.bytes,sha256:pub.sha256,verified:true});
 return row;
}