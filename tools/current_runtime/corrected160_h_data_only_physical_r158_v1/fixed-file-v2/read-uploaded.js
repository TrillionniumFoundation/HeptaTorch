return async function read_indices(indices) {
 const H=Function(load("g157.hash_source"))(),D=Function(load("g157.base64_source"))();
 const plan=load("c160.physical_h.readback_plan"),rows=load("c160.physical_h.readback_rows")||[],out=[];
 function body(r){if(r.structuredContent!=null)return r.structuredContent;const ts=(r.content||[]).filter(v=>v.type==="text");if(ts.length!==1)throw Error("one original text response");return JSON.parse(ts[0].text);}
 for(const index of indices) {
  if(!Number.isInteger(index)||index<0||index>=plan.requests.length)throw Error("closed read index");
  const e=plan.requests[index],f=plan.files.find(x=>x.role===e.role),q=e.request;
  if(rows.some(x=>x.index===index&&x.verified))throw Error("complete read already retained");
  const attempt=1+rows.filter(x=>x.index===index).length;
  const result=await tools.mcp__codex_apps__h_binary_read(q);
  const raw=JSON.stringify(result,null,2)+"\n",key="c160.physical_h.readback_response."+index+"."+attempt;
  store(key,raw);const row={index,role:e.role,offset:q.offset,attempt,raw_key:key};rows.push(row);store("c160.physical_h.readback_rows",rows);
  const c=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content:raw,encoding:"utf-8"});
  const b=c.structuredContent?.sha;if(!b)throw Error(JSON.stringify(c));
  const g=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:b});
  if(g.structuredContent?.content!==raw)throw Error("whole original binary-read response GET");
  row.response={blob:b,...H.pin(raw)};
  if(result.isError){row.verified=false;out.push({...row,error:result});store("c160.physical_h.readback_rows",rows);break;}
  const d=body(result),bytes=D(d.data_base64),original=H.utf8(load(e.role==="capsule"?"c160.physical_h.packet_raw":"c160.physical_h.bootstrap_v2"));
  const end=Math.min(q.offset+65536,original.length);
  if(d.path!==f.path||d.offset!==q.offset||d.next_offset!==end||d.size!==f.pin.bytes||d.version!==f.version||d.eof!==(end===original.length)||bytes.length!==end-q.offset||H.sha256(bytes)!==d.chunk_sha256)throw Error("complete original path/extent/version/EOF/chunkSHA");
  for(let n=0;n<bytes.length;n++)if(bytes[n]!==original[q.offset+n])throw Error("actual staged byte differs from frozen source");
  row.verified=true;row.chunk={offset:q.offset,next_offset:end,bytes:bytes.length,sha256:d.chunk_sha256,eof:d.eof,version:d.version};
  store("c160.physical_h.readback_chunk."+index,d.data_base64);
  store("c160.physical_h.readback_rows",rows);out.push(row);
 }
 text(out);return out;
};