function decodeExactConsoleRecords(terminal, protocol, H) {
  const groups=[],errors=[],active=new Map();
  const equalIdentity=(a,b)=>!!a&&!!b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  function need(v,m){if(!v)throw new Error(m);}
  function decode64(s){
    need(typeof s==="string" && s.length%4===0 && /^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64 alphabet and padding");
    const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    const padding=s.endsWith("==")?2:s.endsWith("=")?1:0, out=new Uint8Array(s.length/4*3-padding);
    let at=0;
    for(let i=0;i<s.length;i+=4){
      const a=alphabet.indexOf(s[i]),b=alphabet.indexOf(s[i+1]);
      const c=s[i+2]==="="?0:alphabet.indexOf(s[i+2]),d=s[i+3]==="="?0:alphabet.indexOf(s[i+3]);
      const w=(a<<18)|(b<<12)|(c<<6)|d;
      if(at<out.length)out[at++]=(w>>>16)&255;
      if(at<out.length)out[at++]=(w>>>8)&255;
      if(at<out.length)out[at++]=w&255;
      if(i+4===s.length)need(padding===0||(padding===1?(d===0&&(c&3)===0):(c===0&&d===0&&(b&15)===0)),"canonical base64 final unused bits");
    }
    return out;
  }
  function decodeUTF8(bytes){
    let out="",block=[];
    for(let i=0;i<bytes.length;){
      const a=bytes[i++];let code,n,min;
      if(a<128){code=a;n=0;min=0;}
      else if(a>=0xc2&&a<=0xdf){code=a&31;n=1;min=128;}
      else if(a>=0xe0&&a<=0xef){code=a&15;n=2;min=0x800;}
      else if(a>=0xf0&&a<=0xf4){code=a&7;n=3;min=0x10000;}
      else throw new Error("original payload is not UTF8");
      need(i+n<=bytes.length,"complete UTF8 sequence");
      for(let j=0;j<n;j++){const b=bytes[i++];need((b&0xc0)===0x80,"UTF8 continuation");code=(code<<6)|(b&63);}
      need(code>=min&&code<=0x10ffff&&!(code>=0xd800&&code<=0xdfff),"Unicode scalar");
      block.push(String.fromCodePoint(code));
      if(block.length>=8192){out+=block.join("");block=[];}
    }
    out+=block.join("");need(equalIdentity(H.identity(out),H.identity(bytes)),"exact UTF8 round trip");return out;
  }
  function error(stage,e,source,group){
    const value={stage,message:String(e?.message??e),source,group:group?.ordinal??null};
    errors.push(value);if(group)group.errors.push(value);
  }
  const lines=terminal.split("\n");let characterOffset=0,byteOffset=0;
  for(let lineIndex=0;lineIndex<lines.length;lineIndex++){
    const original=lines[lineIndex],line=original.endsWith("\r")?original.slice(0,-1):original;
    let payload=null,index=-1;
    if(protocol.marker){
      index=line.indexOf(protocol.marker);
      if(index>=0){payload=line.slice(index+protocol.marker.length);if(!payload.startsWith("{"))payload=null;}
    }else{
      index=line.indexOf("{");if(index>=0)payload=line.slice(index);
    }
    const source={line:lineIndex+1,offset_in_terminal_characters:characterOffset,offset_in_terminal_bytes:byteOffset,payload_offset_in_line:index+(protocol.marker?protocol.marker.length:0)};
    characterOffset+=original.length+(lineIndex+1<lines.length?1:0);
    byteOffset+=H.utf8(original+(lineIndex+1<lines.length?"\n":"")).length;
    if(payload===null)continue;
    let row;
    try{row=JSON.parse(payload);}catch(e){
      if(protocol.marker && payload.startsWith("{"))error("original-marker-JSON",e,source,null);
      continue;
    }
    let kind,key;
    if(protocol.marker){
      if(!["begin","part","end"].includes(row.kind))continue;
      kind=row.kind;key=row.path;
    }else{
      if(typeof row.schema!=="string"||!row.schema.startsWith(protocol.schema_prefix))continue;
      const suffix=row.schema.slice(protocol.schema_prefix.length);
      if(!["manifest.v1","part.v1","end.v1"].includes(suffix))continue;
      kind=suffix==="manifest.v1"?"begin":suffix.slice(0,-3);key=row.role;
    }
    let group=active.get(key);
    try{
      need(typeof key==="string"&&key.length>0,"nonempty actual stream name");
      if(kind==="begin"){
        if(group){error("missing-end-before-next-begin",new Error("previous stream not complete"),source,group);active.delete(key);}
        group={ordinal:groups.length,name:key,complete_identity:row.complete_identity,part_count:row.part_count,
          begin:row,begin_source:source,parts:[],part_sources:[],end:null,errors:[],completed:false};
        groups.push(group);active.set(key,group);
        need(row.complete_identity&&Number.isSafeInteger(row.complete_identity.bytes)&&row.complete_identity.bytes>=0&&
          /^[0-9a-f]{40}$/.test(row.complete_identity.blob_sha)&&/^[0-9a-f]{64}$/.test(row.complete_identity.sha256),"complete original three-field identity");
        need(Number.isSafeInteger(row.part_count)&&row.part_count>=0&&row.part_count===Math.ceil(row.complete_identity.bytes/protocol.part_bytes_bound),"fixed producer part count");
        if(protocol.marker)need(row.part_bytes_bound===protocol.part_bytes_bound,"fixed original part bound");
      }else if(kind==="part"){
        need(group,"part has preceding original begin");
        const part=decode64(row[protocol.part_base64_field]),fact=H.identity(part);
        need(row.ordinal===group.parts.length&&row.offset_bytes===group.parts.reduce((n,p)=>n+p.length,0),"complete sequential original byte offsets");
        need(part.length>0&&part.length<=protocol.part_bytes_bound&&row.bytes===fact.bytes&&row.sha256===fact.sha256,"whole original part byte count and SHA256");
        if(protocol.marker)need(row.blob_sha===fact.blob_sha,"whole original part Git identity");
        else need(row.part_count===group.part_count&&equalIdentity(row.complete_identity,group.complete_identity),"every original part whole identity");
        group.parts.push(part);group.part_sources.push({source,identity:fact,ordinal:row.ordinal,offset_bytes:row.offset_bytes});
      }else{
        need(group,"end has preceding original begin");
        group.end=row;group.end_source=source;active.delete(key);
        need(equalIdentity(row.complete_identity,group.complete_identity)&&row.part_count===group.part_count,"original end whole identity");
        if(protocol.marker)need(row.complete_bytes===group.complete_identity.bytes,"original end byte count");
        else need(row.complete===true,"original complete end flag");
        need(group.parts.length===group.part_count&&group.errors.length===0,"all original parts present without error");
        const length=group.parts.reduce((n,p)=>n+p.length,0),bytes=new Uint8Array(length);let at=0;
        for(const part of group.parts){bytes.set(part,at);at+=part.length;}
        need(equalIdentity(H.identity(bytes),group.complete_identity),"whole reassembled original bytes and all three identities");
        group.complete_bytes=bytes;
        try{group.complete_utf8=decodeUTF8(bytes);group.encoding="utf-8";}catch(e){group.encoding="opaque-original-bytes";group.UTF8_decode_error=String(e.message);}
        group.completed=true;
      }
    }catch(e){error("original-"+kind,e,source,group);}
  }
  for(const group of active.values())error("missing-original-end",new Error("begin has no complete end"),group.begin_source,group);
  return {schema:"heptatorch.exact-run.complete-console-decode.v1",terminal_identity:H.identity(terminal),
    protocol,groups,errors,complete_streams:groups.filter(g=>g.completed).length,
    incomplete_streams:groups.filter(g=>!g.completed).length,
    numeric_results_synthesized:false,original_failed_verdicts_changed:false};
}