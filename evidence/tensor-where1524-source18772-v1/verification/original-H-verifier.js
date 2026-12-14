function verifyFrozenStageH(authority,expectedRequest,helpers){
 const {h,bh}=helpers,enc=bh.utf8,need=(v,m)=>{if(!v)throw Error(m);};
 const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
 const same=(a,b)=>canonical(a)===canonical(b),unpack=sdk=>{need(sdk?.isError!==true&&!sdk?.tool_exception&&Array.isArray(sdk?.content),"original successful SDK");return h.losslessJson(sdk.content.filter(x=>x.type==="text").map(x=>x.text).join("\n"));};
 need(same(Object.keys(authority).sort(),["schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"].sort())&&authority.schema==="heptatorch.original-H-authority.v1","six exact original authority fields");
 need(same(authority.request,expectedRequest),"complete original request equals reviewed request");
 const first=unpack(authority.launch_raw),status=unpack(authority.terminal_raw),job=authority.job_id;
 need(first.reused===false&&first.launch.ok===true&&first.job.id===job&&first.job.launch_state==="launched"&&first.job.idempotency_key===expectedRequest.idempotency_key,"one actual first launch identity");
 for(const key of["host","args","executable","cwd"])need(same(first.job[key],expectedRequest[key]),"complete original launch "+key);
 need(same(first.job.env_keys,Object.keys(expectedRequest.env||{}).sort()),"original environment key domain");
 need(status.job_id===job&&status.state==="succeeded"&&status.exit_code===0&&status.timed_out===false&&status.cancelled===false,"successful original terminal");
 for(const key of["output_complete","output_durable","terminal_publication_confirmed"])need(status[key]===true,"durable full terminal "+key);
 const sizes={},positions={stdout:0,stderr:0},observed={stdout:0,stderr:0},pieces={stdout:[],stderr:[]},last={};
 for(const ch of["stdout","stderr"]){const c=status.log_bytes[ch];need(Number.isSafeInteger(c.stored)&&c.stored>=0&&same(c,{seen:c.stored,stored:c.stored})&&status.log_synced[ch]===true&&status.log_truncated[ch]===false&&status.log_errors[ch]===null,"entire terminal stream "+ch);sizes[ch]=c.stored;}
 need(Array.isArray(authority.output_pages_raw)&&authority.output_pages_raw.length>0,"all retained original output pages");
 for(let i=0;i<authority.output_pages_raw.length;i++){
  need(i===0||Object.keys(positions).some(ch=>positions[ch]<sizes[ch]),"no extra read after complete final EOF");
  const page=unpack(authority.output_pages_raw[i]);need(page.job_id===job,"every page original job");let progress=0;
  for(const ch of["stdout","stderr"]){
   const r=page[ch];need(typeof r.bytes_hex==="string"&&/^(?:[0-9a-f]{2})*$/.test(r.bytes_hex),"whole output hex");
   const bytes=new Uint8Array(r.bytes_hex.length/2);for(let j=0;j<bytes.length;j++)bytes[j]=parseInt(r.bytes_hex.slice(2*j,2*j+2),16);
   need(Number.isSafeInteger(r.offset)&&Number.isSafeInteger(r.next_offset)&&Number.isSafeInteger(r.size)&&r.offset===positions[ch]&&observed[ch]<=r.size&&r.size<=sizes[ch]&&r.next_offset===r.offset+bytes.length&&r.next_offset<=r.size&&typeof r.eof==="boolean"&&r.eof===(r.next_offset===r.size),"append-only complete range/observed extent "+ch);
   need(enc(r.text).length===bytes.length&&h.sha256(enc(r.text))===h.sha256(bytes),"lossless original UTF8/hex "+ch);
   positions[ch]=r.next_offset;observed[ch]=r.size;pieces[ch].push(r.text);last[ch]=r;progress+=bytes.length;
  }
  need(progress>0||Object.keys(positions).some(ch=>positions[ch]<sizes[ch])||(i===0&&sizes.stdout===0&&sizes.stderr===0),"retain original empty prefix polls without adding later extras");
 }
 const stream={},streamPins={};
 for(const ch of["stdout","stderr"]){need(positions[ch]===sizes[ch]&&observed[ch]===sizes[ch]&&last[ch].eof===true,"complete final durable EOF "+ch);stream[ch]=pieces[ch].join("");need(enc(stream[ch]).length===sizes[ch],"whole UTF8 extent");streamPins[ch]={bytes:sizes[ch],sha256:h.sha256(enc(stream[ch]))};}
 need(stream.stderr===""&&stream.stdout.endsWith("\n"),"complete stdout JSON and empty stderr");
 const lines=stream.stdout.slice(0,-1).split("\n");need(lines.every(x=>x!==""),"all original JSON records retained");
 return{job_id:job,exit_code:0,stream_pins:streamPins,original_pages:authority.output_pages_raw.length,report:h.losslessJson(lines.at(-1)),progress_rows:lines.slice(0,-1).map(x=>h.losslessJson(x)),stdout_text:stream.stdout,stderr_text:stream.stderr};
}
