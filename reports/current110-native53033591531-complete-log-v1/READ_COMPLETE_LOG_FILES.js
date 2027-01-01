function readCompleteLogFiles(log,B,U,G){
 const need=(v,m)=>{if(!v)throw Error(m)},results=[],seen=new Set();
 const lp=B.pin(log);need(lp.bytes===1072810&&lp.sha256==="495a905216e29e7e17d332cf743a3537433261dcc660238042000270e622778c","whole original job log");
 for(const [line_number,line]of log.split("\n").entries()){
  const marker="CURRENT110_CI_FILE ",p=line.indexOf(marker);if(p<0)continue;
  const envelope=line.slice(p+marker.length),f=JSON.parse(envelope);
  need(f.schema==="heptatorch.current110.complete-ci-log-file.v1","original log schema");
  need(!seen.has(f.name)&&!f.name.startsWith("/")&&!f.name.split("/").some(x=>!x||x==="."||x===".."),"unique safe file");
  seen.add(f.name);const compressed=U.b64(f.base64),cp=B.sha256(compressed);
  need(cp.bytes===f.gzip.bytes&&cp.sha256===f.gzip.sha256,"whole gzip pin "+f.name);
  const g=G.gzipPrefix(compressed,f.file.bytes);
  need(g.gzip_stream_complete&&g.gzip_CRC32_ISIZE_single_stream_EOF_verified&&g.complete_decoded_length_verified&&!g.stop,"whole gzip EOF CRC ISIZE "+f.name);
  const pin=B.sha256(g.output);need(pin.bytes===f.file.bytes&&pin.sha256===f.file.sha256,"whole original content pin "+f.name);
  let text=null;if(!f.name.endsWith(".zlib")){text=U.utf8(g.output);need(B.pin(text).bytes===pin.bytes&&B.pin(text).sha256===pin.sha256,"whole UTF8 inverse")}
  results.push({name:f.name,line_number:line_number+1,pin,gzip:cp,original_envelope:envelope,decoded_text:text,whole_CRC32_ISIZE_EOF:true});
 }
 need(results.length===44,"fixed original 44 complete files");
 return {files:results,original_log:lp,complete_files:44,complete_decoded_bytes:results.reduce((n,x)=>n+x.pin.bytes,0),all_independent_gzip_members_complete:true,native_code_executed:false,original_ZIP_audit_claimed:false};
}