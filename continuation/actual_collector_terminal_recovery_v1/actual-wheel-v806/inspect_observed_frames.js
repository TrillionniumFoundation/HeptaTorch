function inspectObservedWheelFrames(requestArray,responseArray,eventText,H){
 const need=(ok,m)=>{if(!ok)throw Error(m);};
 const bytes=x=>x instanceof Uint8Array?x:Uint8Array.from(x);
 const req=bytes(requestArray),rsp=bytes(responseArray);
 const events=eventText.trimEnd().split("\n").map(x=>JSON.parse(x));
 const ascii=(a,o,n)=>String.fromCharCode(...a.slice(o,o+n));
 const q=(a,o)=>{need(o>=0&&o+8<=a.length,"complete u64");let x=0n;for(let j=7;j>=0;j--)x=x*256n+BigInt(a[o+j]);return x;};
 const safe=(x,max,label)=>{need(x>=0n&&x<=BigInt(max),label);return Number(x);};
 const hex=a=>Array.from(a,x=>x.toString(16).padStart(2,"0")).join("");
 const pair=(x,p)=>x.length===p.bytes&&H.digest(x)===p.sha256;
 let ro=0,so=0; const records=[];
 for(let i=0;i<events.length;i++){
  const e=events[i];need(e.frame===i+1&&e.status===0&&!e.transport_error,"observed successful event sequence");
  need(ascii(req,ro,8)==="HTOWNR01"&&ascii(rsp,so,8)==="HTOWNS01","original envelope magic");
  const rn=safe(q(req,ro+8),1<<20,"request bound"),sn=safe(q(rsp,so+8),1<<20,"response bound");
  need(ro+16+rn<=req.length&&so+16+sn<=rsp.length,"complete frame extents");
  const r=req.slice(ro,ro+16+rn),s=rsp.slice(so,so+16+sn);
  need(pair(r,e.request)&&pair(s,e.response),"whole per-event request/response identity");
  const body=r.slice(16),reply=s.slice(16);need(body.length>=32&&reply.length>=32,"complete application headers");
  const magic=ascii(body,0,8),count=safe(q(body,8),(body.length-32)/64|0,"command count"),decl=safe(q(body,16),1<<20,"declared body"),v=q(body,24);
  need(["HTORCH03","HTOPT066","HTINSP01","HTSTOR01"].includes(magic),"observed original public packet family");
  need(decl===body.length&&32+count*64<=body.length,"declared entire application body");
  need((magic==="HTORCH03"&&v===0n)||(magic!=="HTORCH03"&&v===1n&&count===1),"original versioned packet contract");
  const cmds=[];for(let j=0;j<count;j++){const words=[];for(let k=0;k<8;k++)words.push(q(body,32+j*64+k*8).toString());cmds.push(words);}
  need(ascii(reply,0,8)==="HTORSP03"&&q(reply,8)===3n&&q(reply,24)===0n,"original successful response header");
  need(q(reply,16)===BigInt(count),"all command response rows");
  let o=32;const rows=[];
  for(let j=0;j<count;j++){
   need(o+32<=reply.length,"complete response record");
   const opcode=q(reply,o).toString(),error=q(reply,o+8),value=q(reply,o+16).toString(),length=safe(q(reply,o+24),reply.length-o-32,"complete payload extent");
   need(error===0n&&opcode===cmds[j][0],"exact opcode with zero row error");
   const payload=reply.slice(o+32,o+32+length);
   rows.push({opcode,value,payload_hex:hex(payload),payload_bytes:length,payload_u64:length%8===0?Array.from({length:length/8},(_,k)=>q(payload,k*8).toString()):null});
   o+=32+length;
  }
  need(o===reply.length,"no omitted response tail");
  records.push({frame:i+1,request_offset:ro,response_offset:so,request:H.identity(r),response:H.identity(s),request_magic:magic,commands:cmds,rows});
  ro+=r.length;so+=s.length;
 }
 need(ro===req.length&&so===rsp.length,"all observed stream bytes consumed exactly");
 return {frames:events.length,request_bytes:ro,response_bytes:so,records};
}
