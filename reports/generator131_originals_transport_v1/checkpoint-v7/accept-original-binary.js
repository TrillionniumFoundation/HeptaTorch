function acceptArchiveBinary(response,manifest,prefix,hashContext){
  need(response&&typeof response==="object"&&!Array.isArray(response),"binary response object");
  const keys=["chunk_sha256","data_base64","eof","next_offset","offset","path","size","version"];
  need(Object.keys(response).sort().join("\0")===keys.sort().join("\0"),"complete exact binary schema");
  const archive=prefix.archive;
  const choices=manifest.shards.filter(r=>r.tag===archive.tag&&r.index===prefix.next_text_shard);
  need(choices.length===1,"one next fixed raw interval");
  const want=choices[0];
  need(response.path===archive.path&&response.version===archive.version,"fixed entire original archive path and immutable version");
  for(const key of ["offset","next_offset","size"])need(Number.isSafeInteger(response[key])&&response[key]>=0,"exact nonnegative binary integer");
  need(response.size===archive.bytes&&response.offset===prefix.durable_prefix_bytes&&response.offset===want.offset,"original total size and exact next offset");
  need(Number.isSafeInteger(want.raw_bytes)&&want.raw_bytes>0&&want.raw_bytes<=65536,"bounded fixed raw interval");
  need(response.next_offset===response.offset+want.raw_bytes&&response.next_offset<=archive.bytes,"exact complete raw interval end");
  need(typeof response.eof==="boolean"&&response.eof===(response.next_offset===archive.bytes),"exact binary EOF position");
  need(typeof response.data_base64==="string"&&/^[A-Za-z0-9+/]*={0,2}$/.test(response.data_base64),"canonical raw base64 syntax");
  const raw=unb64(response.data_base64);
  need(b64(raw)===response.data_base64&&raw.length===want.raw_bytes,"complete canonical decoded interval");
  need(typeof response.chunk_sha256==="string"&&sha256(raw)===response.chunk_sha256&&response.chunk_sha256===want.raw_sha256,"original raw interval SHA from fixed partition manifest");
  const context=JSON.parse(JSON.stringify(hashContext));
  need(context.bytes===prefix.durable_prefix_bytes&&sha256Final(context)===prefix.durable_prefix_sha256,"entire preceding committed prefix");
  sha256Update(context,raw);
  const result={...prefix,durable_prefix_bytes:response.next_offset,durable_prefix_sha256:sha256Final(context),next_text_shard:prefix.next_text_shard+1};
  if(response.eof){need(result.durable_prefix_sha256===archive.sha256,"entire original archive SHA");result.complete=true;}
  return {prefix:result,hashContext:context,accepted:[{...want,transport_kind:"original_archive_binary_read",source_path:archive.path,source_version:archive.version}]};
}
return {acceptArchiveBinary};
