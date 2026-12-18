return async function readAssignedTarParts(name, parts) {
 const H=Function(load("g157.hash_source"))();
 const decode=Function(load("g157.base64_source"))();
 const spec=load("c160t.spec"),file=spec.files[name],rows=load("c160t.rows");
 if(!file||!Array.isArray(parts))throw Error("declared file and parts required");
 if(name!=="tar"||parts.some(part=>!Number.isInteger(part)||part<100||part>174))throw Error("assigned immutable tar range 100..174 only");
 const completed=[];
 for(const part of parts) {
  if(!Number.isInteger(part)||part<0||part>=Math.ceil(file.gzip.bytes/65536))throw Error("part range");
  if(rows.some(r=>r.name===name&&r.part===part&&r.status==="COMPLETE_VERIFIED_CHUNK"))throw Error("already recovered part");
  const attempt=1+rows.filter(r=>r.name===name&&r.part===part).length;
  const version=load("c160t.version."+name);
  if(part!==0&&!version)throw Error("first immutable version required");
  const request={host:"desktop",path:file.path,offset:part*65536,limit:65536};
  if(version)request.expected_version=version;
  const result=await tools.mcp__codex_apps__h_binary_read(request);
  const raw=JSON.stringify(result,null,2)+"\n";
  const path="transport/"+name+"/part-"+String(part).padStart(3,"0")+"-attempt-"+String(attempt).padStart(2,"0")+".json";
  store("c160t.response."+name+"."+part+"."+attempt,raw);
  await tools.apply_patch("*** Begin Patch\n*** Add File: "+spec.local_root+"/"+path+"\n"+raw.slice(0,-1).split("\n").map(x=>"+"+x).join("\n")+"\n*** End Patch");
  const made=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",content:raw,encoding:"utf-8"});
  if(made.isError||!made.structuredContent?.sha)throw Error("whole response POST");
  const blob=made.structuredContent.sha;
  const got=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:blob});
  if(got.isError||got.structuredContent?.content!==raw)throw Error("whole response GET");
  const row={name,part,attempt,path,blob,...H.pin(raw),status:result.isError?"PRESERVED_FAILED_READ":"PENDING_VERIFICATION"};
  rows.push(row);store("c160t.rows",rows);
  if(result.isError){completed.push({name,part,status:row.status});continue;}
  const d=result.structuredContent||JSON.parse(result.content.find(c=>c.type==="text").text);
  const b=decode(d.data_base64);
  if(d.path!==file.path||d.size!==file.gzip.bytes||d.offset!==part*65536||d.next_offset!==Math.min((part+1)*65536,file.gzip.bytes)||d.next_offset-d.offset!==b.length||d.eof!==(d.next_offset===file.gzip.bytes)||H.sha256(b)!==d.chunk_sha256||(version&&d.version!==version)||typeof d.version!=="string")throw Error("complete fixed-version chunk identity");
  if(!version)store("c160t.version."+name,d.version);
  row.status="COMPLETE_VERIFIED_CHUNK";row.chunk={offset:d.offset,next_offset:d.next_offset,bytes:b.length,sha256:d.chunk_sha256,eof:d.eof,version:d.version};
  store("c160t.rows",rows);store("c160t.chunk."+name+"."+part,d.data_base64);
  completed.push({name,part,status:row.status,bytes:b.length});
 }
 text({completed,verified_total:rows.filter(x=>x.status==="COMPLETE_VERIFIED_CHUNK").length,preserved_errors:rows.filter(x=>x.status==="PRESERVED_FAILED_READ").length});
 return completed;
};
