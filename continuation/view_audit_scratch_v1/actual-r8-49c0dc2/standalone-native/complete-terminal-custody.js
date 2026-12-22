function createActualTerminalCustody(H,IO,load,store){
  "use strict";
  const encode=x=>JSON.stringify(x,null,2)+"\n";
  function need(ok,text){if(!ok)throw Error(text);}
  function splitWhole(raw,limit){
    const rows=[];let at=0,bytes=0,offset=0;
    for(let i=0;i<raw.length;){
      const p=raw.codePointAt(i),width=p>65535?2:1,n=p<=127?1:p<=2047?2:p<=65535?3:4;
      if(bytes+n>limit){rows.push({ordinal:rows.length,offset_bytes:offset,raw:raw.slice(at,i)});offset+=bytes;at=i;bytes=0;}
      bytes+=n;i+=width;
    }
    if(at<raw.length||rows.length===0)rows.push({ordinal:rows.length,offset_bytes:offset,raw:raw.slice(at)});
    need(rows.map(x=>x.raw).join("")===raw,"complete terminal split inverse");
    return rows;
  }
  async function persist(prefix,raw){
    need(typeof raw==="string"&&raw.length>0,"complete decoded terminal text");
    const complete=H.identity(raw),items=splitWhole(raw,700000),parts=[];
    for(const item of items){
      const path=prefix+"/terminal/part-"+String(item.ordinal).padStart(4,"0")+".txt";
      const pin=await IO.put(path,item.raw);parts.push({ordinal:item.ordinal,offset_bytes:item.offset_bytes,pin});
      store("R8Actual:terminalPart:"+prefix+":"+item.ordinal,pin);
    }
    let reassembled="";
    for(const part of parts)reassembled+=await IO.read(part.pin);
    need(reassembled===raw,"complete physical terminal GET and ordered inverse");
    need(encode(H.identity(reassembled))===encode(complete),"complete logical terminal identity");
    const manifest={schema:"heptatorch.actual-terminal-complete-parts.v1",scope:"Exact complete decoded UTF-8 text returned once by github_fetch_workflow_job_logs. No omitted lines or fabricated terminal data.",complete_terminal:complete,part_count:parts.length,parts,all_parts_complete_GET_verified:true,ordered_reassembly_exact:true};
    const manifestPin=await IO.put(prefix+"/terminal-manifest.json",encode(manifest));
    return {manifest,manifest_pin:manifestPin,physical_parts:parts.map(x=>x.pin)};
  }
  async function read(manifestPin,readWhole){
    const mraw=await readWhole(manifestPin),m=JSON.parse(mraw);
    need(m.schema==="heptatorch.actual-terminal-complete-parts.v1","complete terminal manifest schema");
    need(m.part_count===m.parts.length&&m.parts.length>0,"nonempty complete ordered parts");
    let raw="",offset=0;
    for(let i=0;i<m.parts.length;i++){
      const p=m.parts[i];need(p.ordinal===i&&p.offset_bytes===offset,"exact ordered terminal offset "+i);
      const chunk=await readWhole(p.pin);need(encode(H.identity(chunk))===encode({blob_sha:p.pin.blob_sha,bytes:p.pin.bytes,sha256:p.pin.sha256}),"complete physical terminal triple identity "+i);
      raw+=chunk;offset+=p.pin.bytes;
    }
    need(encode(H.identity(raw))===encode(m.complete_terminal),"complete reconstructed terminal triple identity");
    return {raw,manifest:m};
  }
  return {persist,read,splitWhole};
}
