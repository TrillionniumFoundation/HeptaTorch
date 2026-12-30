async function readFailedArchiveBatch(prefix){
 if(load("root:heavy_window")!==null)return{status:"DEFERRED_FOR_H_PROCESS"};
 const B=eval("("+load("byteTools")+")")(),D=eval("("+load("decodeBase64")+")"),A=eval("("+load("encodeBase64")+")"),E=eval("("+load("pythonStyleJSON")+")"),up=eval("("+load("gitUploadVerified")+")");
 const old=load(prefix+":checkpoint"),previous=load(prefix+":checkpoint_blob");
 if(!old||!previous)throw Error("explicit durable checkpoint required");
 if(old.state.next_page===2979)return{status:"ALL_PAGES_TRANSPORTED_WHOLE_HASH_PENDING",...old.state};
 const transport=load("matching:partial_archive:transport_actual:file:PAYLOAD_TRANSPORT.json"),t=JSON.parse(transport),i=Math.floor(old.state.next_page/4),key=prefix+":batch:"+i;
 const root="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-matching-timeout-complete-archive-v1";
 const request={host:"ai395",paths:t.pages.slice(old.state.next_page,old.state.next_page+4).map(x=>root+"/"+x.name),max_file_bytes:65536,max_response_bytes:262144};
 store(key+":request",request);
 let raw=load(key+":raw");
 if(typeof raw!=="string"){
  const result=await tools.mcp__codex_apps__h_read_multiple_files(request),texts=result.content.filter(x=>x.type==="text").map(x=>x.text);
  if(texts.length!==1)throw Error("one complete original batch MCP required");
  raw=texts[0];store(key+":raw",raw);store(key+":isError",!!result.isError);
 }
 const rawBlob=await up(raw,key+":mcp_blob");store(key+":raw_blob",rawBlob);
 if(load(key+":isError"))throw Error("original error MCP archived; review before retry");
 const v=eval("("+load(prefix+":verify_source")+")")(old.state,load(prefix+":remainder_raw"),raw,transport,B,D,A,E);
 const partRows=[];
 for(const part of v.parts){const row=await up(part.raw,prefix+":part_blob:"+part.index);partRows.push({name:part.name,index:part.index,offset:part.offset,decoded:part.decoded,...row});store(prefix+":part:"+part.index,{...row,name:part.name,index:part.index,offset:part.offset,decoded:part.decoded});}
 const remainder=v.remainder===null?null:await up(v.remainder,key+":remainder_blob");
 const cp={schema:"r54.failed-native.transport.checkpoint.v1",previous,state:v.state,remainder,transport:v.transport,raw_mcp:rawBlob,page_receipts:v.page_receipts,parts:partRows,whole_payload_hash_recomputed:false,native_qualification:false};
 const cpRaw=E(cp),cpBlob=await up(cpRaw,key+":checkpoint_blob");
 const sequence=String(i).padStart(4,"0"),rows=load(prefix+":publication_rows")||[];
 rows.push({path:"transport/batch"+sequence+".original-MCP.json",...rawBlob,whole_source_verified:true},{path:"checkpoints/batch"+sequence+".json",...cpBlob,whole_source_verified:true});
 if(remainder)rows.push({path:"checkpoints/remainders/batch"+sequence+".json",...remainder,whole_source_verified:true});
 for(const part of partRows)rows.push({path:"parts/"+part.name,...part,whole_source_verified:true});
 store(prefix+":publication_rows",rows);store(key+":checkpoint",cp);store(prefix+":checkpoint",cp);store(prefix+":checkpoint_raw",cpRaw);store(prefix+":checkpoint_blob",cpBlob);store(prefix+":remainder_raw",v.remainder);store(prefix+":batch_index",i+1);
 return {status:"BOUNDED_BATCH_DURABLE",batch:i,state:v.state,new_parts:partRows.map(x=>({name:x.name,sha:x.sha,bytes:x.bytes,sha256:x.sha256})),checkpoint:cpBlob,remainder_bytes:remainder?.bytes||0};
}