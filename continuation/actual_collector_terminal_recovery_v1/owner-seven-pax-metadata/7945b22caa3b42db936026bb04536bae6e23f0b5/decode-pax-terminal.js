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

function reconstructPax(terminal,H){
  const prefix="OWNER7-PAX-METADATA",roles=new Map(),frames=[];let offset=0;
  for(const[n,line]of terminal.split("\n").entries()){
    const text=line.replace(/^\d{4}-\d{2}-\d{2}T[0-9:.]+Z /,"");
    if(!text.startsWith(prefix+"-")){offset+=line.length+1;continue;}
    const m=text.match(/^OWNER7-PAX-METADATA-(COMPLETE|PART|INDEX|MISSING) (\{.*\})\r?$/);if(!m)throw Error("malformed marker "+(n+1));
    const item=JSON.parse(m[2]),kind=m[1];if(typeof item.role!=="string")throw Error("role");
    frames.push({line:n+1,terminal_character_offset:offset+line.indexOf(prefix),kind,role:item.role,frame_identity:H.identity(text)});
    if(kind==="COMPLETE"){if(roles.has(item.role)||!Number.isSafeInteger(item.parts)||item.parts<1)throw Error("duplicate header or invalid count");roles.set(item.role,{kind,header:item,parts:[],line:n+1});}
    else if(kind==="PART"){
      const row=roles.get(item.role);if(!row||row.kind!=="COMPLETE"||item.index!==row.parts.length||item.index>=row.header.parts)throw Error("part order");
      const bytes=decodeBase64Strict(item.base64),id=H.identity(bytes);if(id.bytes!==item.bytes||id.sha256!==item.sha256)throw Error("part identity");
      row.parts.push({bytes,identity:id,line:n+1,index:item.index});
    }else{if(roles.has(item.role))throw Error("duplicate absence/index");roles.set(item.role,{kind,header:item,line:n+1});}
    offset+=line.length+1;
  }
  const outputs=[],missing=[],indexes=[];
  for(const[role,row]of roles){
    if(row.kind!=="COMPLETE"){(row.kind==="MISSING"?missing:indexes).push({role,...row});continue;}
    if(row.parts.length!==row.header.parts)throw Error("missing parts");
    const bytes=[];for(const p of row.parts)for(const b of p.bytes)bytes.push(b);
    const identity=H.identity(bytes),raw=decodeUTF8Strict(bytes),roundtrip=H.identity(raw);
    for(const k of ["blob_sha","bytes","sha256"])if(identity[k]!==row.header.identity[k]||identity[k]!==roundtrip[k])throw Error("whole identity or UTF8 roundtrip "+role+"/"+k);
    outputs.push({role,raw,identity,complete_line:row.line,parts:row.parts.map(({bytes,...p})=>p)});
  }return{outputs,frames,missing,indexes};
}
