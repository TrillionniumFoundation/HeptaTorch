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


function reconstructRetainedUpstreamSource(terminal, H) {
  const need=(value,message)=>{if(!value)throw Error(message);};
  const equal=(a,b)=>!!a&&!!b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  const roles=["bootstrap-report.json","transport-controls/source-report.json",
    "transport-controls.stdout","transport-controls.stderr","transport-controls.exit",
    "retained-controls/source-report.json","retained-controls.stdout","retained-controls.stderr",
    "retained-controls.exit","complete-readback.json"];
  const shapes={
    begin:["identity","kind","part_count","role"],
    part:["base64","identity","kind","offset","ordinal","role"],
    end:["identity","kind","part_count","role"],
    "index-only":["complete_file_retained","identity","kind","reason","role"],
    missing:["complete_error","kind","role"]
  };
  const sorted=value=>Array.isArray(value)?value.map(sorted):value&&typeof value==="object"?
    Object.fromEntries(Object.keys(value).sort().map(k=>[k,sorted(value[k])])):value;
  const canonical=value=>JSON.stringify(sorted(value)).replace(/[\u007f-\uffff]/g,
    c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));
  function checkedIdentity(value) {
    need(value&&Object.keys(value).sort().join("|")==="blob_sha|bytes|sha256",
         "exact three identity fields");
    need(Number.isSafeInteger(value.bytes)&&value.bytes>=0&&value.bytes<=16777216&&
         /^[0-9a-f]{40}$/.test(value.blob_sha)&&/^[0-9a-f]{64}$/.test(value.sha256),
         "complete identity syntax and original16MiB file bound");
    return value;
  }
  const rows=[],indexes=[],missing=[],frames=[];
  let nextRole=0,active=null;
  for(const [index,line]of terminal.split("\n").entries()){
    const match=line.match(/^\uFEFF?(\d{4}-\d{2}-\d{2}T[0-9:.]+Z) RETAINED-UPSTREAM-BLOCKED-SOURCE (\{.*\})\r?$/);
    if(!match)continue;
    const value=JSON.parse(match[2]);
    need(canonical(value)===match[2],"canonical complete packet JSON without duplicate fields");
    need(shapes[value.kind]&&Object.keys(value).sort().join("|")===shapes[value.kind].join("|"),
         "closed exact retained packet shape");
    need(value.role===roles[nextRole],"fixed role order without duplication or substitution");
    const frame={line:index+1,timestamp:match[1],kind:value.kind,role:value.role};
    frames.push(frame);
    if(value.kind==="index-only"||value.kind==="missing"){
      need(active===null,"INDEX/MISSING cannot substitute for partial begun body");
      if(value.kind==="index-only"){
        checkedIdentity(value.identity);
        need(value.complete_file_retained===true&&typeof value.reason==="string"&&value.reason.length>0,
             "honest INDEX-only retained-file scope");
        indexes.push({role:value.role,identity:value.identity,reason:value.reason,frame,whole_body_read:false});
      }else{
        need(typeof value.complete_error==="string"&&value.complete_error.length>0,"whole missing diagnostic");
        missing.push({role:value.role,complete_error:value.complete_error,frame,whole_body_read:false});
      }
      nextRole++;
      continue;
    }
    if(value.kind==="begin"){
      need(active===null,"one active whole file");
      checkedIdentity(value.identity);
      need(Number.isSafeInteger(value.part_count)&&value.part_count===Math.ceil(value.identity.bytes/12288),
           "exact original12288-byte part count including empty files");
      active={role:value.role,identity:value.identity,part_count:value.part_count,parts:[],offset:0,begin:frame};
      continue;
    }
    need(active!==null,"part/end requires complete begin");
    if(value.kind==="part"){
      checkedIdentity(value.identity);
      need(value.ordinal===active.parts.length&&value.offset===active.offset&&
           value.ordinal<active.part_count,"exact part ordinal and original byte offset");
      const expected=Math.min(12288,active.identity.bytes-active.offset);
      need(value.identity.bytes===expected&&expected>0&&typeof value.base64==="string"&&
           value.base64.length===4*Math.ceil(expected/3),"exact whole bounded part");
      const bytes=decodeBase64Strict(value.base64),identity=H.identity(bytes);
      need(equal(identity,value.identity),"complete part three identities");
      active.parts.push({ordinal:value.ordinal,offset:value.offset,identity,bytes,frame});
      active.offset+=bytes.length;
      continue;
    }
    checkedIdentity(value.identity);
    need(value.part_count===active.part_count&&active.parts.length===active.part_count&&
         active.offset===active.identity.bytes&&equal(value.identity,active.identity),
         "complete matching end and whole length");
    const bytes=new Uint8Array(active.offset);let at=0;
    for(const part of active.parts){bytes.set(part.bytes,at);at+=part.bytes.length;}
    const identity=H.identity(bytes);need(equal(identity,active.identity),"whole body three identities");
    const raw=decodeUTF8Strict(bytes);need(equal(H.identity(raw),identity),"exact whole UTF8 round trip");
    rows.push({role:active.role,identity,part_count:active.part_count,begin:active.begin,end:frame,
      parts:active.parts.map(p=>({ordinal:p.ordinal,offset:p.offset,identity:p.identity,frame:p.frame})),raw});
    active=null;nextRole++;
  }
  need(active===null&&nextRole===roles.length,"every expected role has a complete declared outcome");
  need(rows.length+indexes.length+missing.length===roles.length,"no silent role omission");
  return {rows,indexes,missing,frame_count:frames.length,part_count:rows.reduce((n,r)=>n+r.part_count,0),
    whole_bytes:rows.reduce((n,r)=>n+r.identity.bytes,0),expected_roles:roles,
    original_raw_never_JSON_reserialized:true,INDEX_or_MISSING_not_promoted_to_whole:true};
}
