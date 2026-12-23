function decodeBase64Strict(value) {
  if(typeof value!=="string"||value.length%4!==0||!/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(value))throw Error("noncanonical base64");
  const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];
  for(let i=0;i<value.length;i+=4){
    const a=abc.indexOf(value[i]),b=abc.indexOf(value[i+1]),c=value[i+2]==="="?0:abc.indexOf(value[i+2]),d=value[i+3]==="="?0:abc.indexOf(value[i+3]);
    if(value[i+2]==="="&&(b&15)!==0||value[i+3]==="="&&value[i+2]!=="="&&(c&3)!==0)throw Error("nonzero padding");
    out.push((a<<2)|(b>>4));if(value[i+2]!=="=")out.push(((b&15)<<4)|(c>>2));if(value[i+3]!=="=")out.push(((c&3)<<6)|d);
  }return out;
}

function decodeUTF8Strict(bytes) {
  let out="",chunk=[];
  function emit(c){if(c<=0xffff)chunk.push(c);else{c-=0x10000;chunk.push(0xd800+(c>>10),0xdc00+(c&1023));}if(chunk.length>=8192){out+=String.fromCharCode(...chunk);chunk=[];}}
  for(let i=0;i<bytes.length;){
    const a=bytes[i++];let cp,need,min;
    if(a<0x80){emit(a);continue;}
    if(a>=0xc2&&a<=0xdf){cp=a&31;need=1;min=0x80;}
    else if(a>=0xe0&&a<=0xef){cp=a&15;need=2;min=0x800;}
    else if(a>=0xf0&&a<=0xf4){cp=a&7;need=3;min=0x10000;}
    else throw Error("invalid UTF8 leading byte");
    if(i+need>bytes.length)throw Error("incomplete UTF8");
    for(let n=0;n<need;n++){const b=bytes[i++];if((b&0xc0)!==0x80)throw Error("invalid UTF8 continuation");cp=(cp<<6)|(b&63);}
    if(cp<min||cp>0x10ffff||(cp>=0xd800&&cp<=0xdfff))throw Error("noncanonical UTF8 scalar");
    emit(cp);
  }return out+String.fromCharCode(...chunk);
}

function exactJSON(raw) {
  let out="",i=0;const largeIntegers=[];
  while(i<raw.length){
    if(raw[i]==='"'){const start=i++;while(i<raw.length){if(raw[i]==="\\"){i+=2;continue;}if(raw[i++]==='"')break;}out+=raw.slice(start,i);continue;}
    if(raw[i]==="-"||/[0-9]/.test(raw[i])){
      const m=raw.slice(i).match(/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/);if(!m)throw Error("invalid JSON number");
      const token=m[0];if(!/[.eE]/.test(token)&&!Number.isSafeInteger(Number(token))){largeIntegers.push({offset:i,decimal:token});out+=JSON.stringify("__EXACT_DECIMAL_INTEGER__:"+token);}else out+=token;i+=token.length;continue;
    }out+=raw[i++];
  }return{value:JSON.parse(out),largeIntegers};
}

function reconstructFixedUpstreamRecords(terminal,H) {
  const schemas={
    begin:"heptatorch.fixed-upstream.complete-record.begin.v1",
    part:"heptatorch.fixed-upstream.complete-record.part.v1",
    end:"heptatorch.fixed-upstream.complete-record.end.v1"
  };
  const need=(x,m)=>{if(!x)throw new Error(m);};
  const equal=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  const active=new Map(), completed=[], frames=[];
  let nextRecord=0;
  const lines=terminal.split("\n");
  for(let index=0;index<lines.length;index++){
    const match=lines[index].match(/^\uFEFF?(\d{4}-\d{2}-\d{2}T[0-9:.]+Z) (\{.*\})\r?$/);
    if(!match)continue;
    let value;try{value=JSON.parse(match[2]);}catch{continue;}
    if(!Object.values(schemas).includes(value.schema))continue;
    need(typeof value.role==="string"&&/^[A-Za-z0-9_.-]+$/.test(value.role),"closed complete record role");
    const frame={line:index+1,timestamp:match[1],schema:value.schema,role:value.role,original_log_BOM_prefix:lines[index].startsWith("\uFEFF")};
    frames.push(frame);
    if(value.schema===schemas.begin){
      need(!active.has(value.role),"overlapping record with same role");
      need(Number.isInteger(value.part_count)&&value.part_count>0,"positive complete part count");
      need(value.complete_identity&&Number.isSafeInteger(value.complete_identity.bytes)&&value.complete_identity.bytes>=0,"whole declared bytes");
      active.set(value.role,{ordinal:nextRecord++,role:value.role,begin:frame,declared_identity:value.complete_identity,part_count:value.part_count,parts:[],offset:0});
      continue;
    }
    const current=active.get(value.role);need(current,"part/end has a preceding active begin");
    if(value.schema===schemas.part){
      need(value.ordinal===current.parts.length&&value.offset_bytes===current.offset,"exact original part order and offset");
      const bytes=decodeBase64Strict(value.complete_base64);
      const identity=H.identity(bytes);
      need(bytes.length===value.bytes&&equal(identity,value),"whole part three identities");
      current.parts.push({ordinal:value.ordinal,offset_bytes:value.offset_bytes,identity,bytes,frame});
      current.offset+=bytes.length;
      continue;
    }
    need(value.part_count===current.part_count&&current.parts.length===current.part_count&&equal(value.complete_identity,current.declared_identity),"matching complete record end");
    need(current.offset===current.declared_identity.bytes,"exact whole byte length");
    const bytes=new Uint8Array(current.offset);let at=0;
    for(const part of current.parts){bytes.set(part.bytes,at);at+=part.bytes.length;}
    const identity=H.identity(bytes);need(equal(identity,current.declared_identity),"whole complete record three identities");
    const raw=decodeUTF8Strict(bytes);need(equal(H.identity(raw),identity),"whole exact UTF8 roundtrip");
    completed.push({ordinal:current.ordinal,role:current.role,identity,begin:current.begin,end:frame,part_count:current.part_count,parts:current.parts.map(p=>({ordinal:p.ordinal,offset_bytes:p.offset_bytes,identity:p.identity,frame:p.frame})),raw});
    active.delete(value.role);
  }
  need(active.size===0,"every transport record must have its complete end");
  completed.sort((a,b)=>a.ordinal-b.ordinal);
  need(completed.length===nextRecord&&completed.every((r,i)=>r.ordinal===i),"every started transport record retained");
  const roleCounts={};
  for(const row of completed)roleCounts[row.role]=(roleCounts[row.role]||0)+1;
  return {schema:"heptatorch.fixed-upstream.complete-record.independent-reconstruction.v1",records:completed,frame_count:frames.length,part_count:completed.reduce((n,r)=>n+r.part_count,0),whole_bytes:completed.reduce((n,r)=>n+r.identity.bytes,0),role_counts:roleCounts,role_identity_multiplicity_preserved:true,original_raw_bytes_never_JSON_reserialized:true};
}
