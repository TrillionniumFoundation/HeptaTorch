return async function transfer(row, prefix) {
 function un(r){if(r.isError)throw Error(JSON.stringify(r));return r.structuredContent??JSON.parse(r.content[0].text);}
 const key=prefix+":"+row.path;
 const existing=load(key+":posted");
 if(existing&&existing.blob===row.blob&&existing.bytes===row.bytes&&existing.sha256===row.sha256)return existing;
 let page=load(key+":progress")??{offset:0,version:null,chunks:[],receipts:[]};
 while(page.offset<row.bytes||(row.bytes===0&&page.receipts.length===0)){
  const args={host:"desktop",path:row.local_path,offset:page.offset,limit:65535};
  if(page.version)args.expected_version=page.version;
  const result=un(await tools.mcp__codex_apps__h_binary_read(args));
  const length=result.next_offset-result.offset;
  if(result.path!==row.local_path||result.offset!==page.offset||result.size!==row.bytes||length<0||length>65535||(!result.eof&&(length!==65535||result.data_base64.includes("=")))||(result.eof&&result.next_offset!==row.bytes))throw Error("full pinned transfer chunk boundary");
  if(page.version&&result.version!==page.version)throw Error("source version changed");
  if(!page.version)page.version=result.version;
  page.chunks.push(result.data_base64);page.receipts.push({offset:result.offset,next_offset:result.next_offset,chunk_sha256:result.chunk_sha256,eof:result.eof,version:result.version});
  page.offset=result.next_offset;store(key+":progress",page);
  if(result.eof)break;
 }
 if(page.offset!==row.bytes||!page.receipts.at(-1).eof)throw Error("complete file not transferred");
 const created=un(await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",encoding:"base64",content:page.chunks.join("")}));
 if(created.sha!==row.blob)throw Error("entire created Git object differs from original full source");
 const result={...row,complete_original_transport_read:true,immutable_source_version:page.version,complete_create_blob_identity_equal:true,complete_Git_GET_pending:true,chunk_receipts:page.receipts};
 store(key+":posted",result);notify({posted:row.path,bytes:row.bytes,blob:row.blob});
 return result;
};