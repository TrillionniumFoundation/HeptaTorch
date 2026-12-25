function createFixedPowerRecoveryDecoder(H) {
  "use strict";
  const REPOSITORY="TrillionniumFoundation/HeptaTorch", MAX=32*1024*1024, PART=400000;
  function need(value,message){if(!value)throw new Error("Power recovery: "+message);}
  function pin(value){
    need(value && typeof value==="object" && /^[0-9a-f]{40}$/.test(value.blob_sha)
      && Number.isSafeInteger(value.bytes) && value.bytes>=0 && /^[0-9a-f]{64}$/.test(value.sha256),
      "complete three identity");
    return {blob_sha:value.blob_sha,bytes:value.bytes,sha256:value.sha256};
  }
  function equal(a,b){return a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
  function canonicalBase64(text,maximum){
    need(typeof text==="string" && text.length%4===0,
      "canonical single base64 text");
    const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    const pad=text.endsWith("==")?2:text.endsWith("=")?1:0;
    const size=text.length/4*3-pad;
    need(size<=maximum,"decoded original bound");
    if(pad===2)need((alphabet.indexOf(text[text.length-3])&15)===0,"two canonical padding bits");
    if(pad===1)need((alphabet.indexOf(text[text.length-2])&3)===0,"one canonical padding bits");
    const out=new Uint8Array(size);let offset=0;
    for(let i=0;i<text.length;i+=4){
      const a=alphabet.indexOf(text[i]),b=alphabet.indexOf(text[i+1]);
      const c=text[i+2]==="="?0:alphabet.indexOf(text[i+2]),d=text[i+3]==="="?0:alphabet.indexOf(text[i+3]);
      need(a>=0&&b>=0&&c>=0&&d>=0
        && (text[i+2]!=="="||i+4===text.length&&pad===2)
        && (text[i+3]!=="="||i+4===text.length&&pad>=1),
        "base64 alphabet and final padding only");
      const word=(a<<18)|(b<<12)|(c<<6)|d;
      if(offset<size)out[offset++]=(word>>>16)&255;
      if(offset<size)out[offset++]=(word>>>8)&255;
      if(offset<size)out[offset++]=word&255;
    }
    need(offset===size,"entire base64 original");return out;
  }
  async function readLogical(IO,descriptor,maximum=MAX){
    need(Number.isSafeInteger(maximum)&&maximum>=0&&maximum<=MAX,"original logical maximum");
    need(descriptor&&typeof descriptor==="object"&&typeof descriptor.logical_path==="string"
      && descriptor.original_bytes_not_reserialized===true
      && (descriptor.encoding==="utf-8"||descriptor.encoding==="base64"),
      "complete logical descriptor");
    const originalPin=pin(descriptor.original_identity),encodedPin=pin(descriptor.encoded_identity);
    need(originalPin.bytes<=maximum && encodedPin.bytes<=Math.ceil(MAX/3)*4,"original and encoded bounds");
    need(Array.isArray(descriptor.parts)&&descriptor.parts.length>0&&descriptor.parts.length<=4096,
      "complete bounded parts");
    const chunks=[],texts=[];let offset=0;
    for(let i=0;i<descriptor.parts.length;i++){
      const row=descriptor.parts[i],physical=row.physical,p=pin(physical);
      need(row.index===i&&row.encoded_offset===offset&&row.encoded_bytes===p.bytes&&p.bytes<=PART
        && physical.repository===REPOSITORY&&physical.immutable_git_blob===true
        && physical.path_is_manifest_locator_not_created_tree===true,
        "ordered complete physical Git blob pin");
      need(p.bytes>0||descriptor.parts.length===1&&encodedPin.bytes===0,"only complete zero-byte original");
      const text=await IO.read(physical);
      need(typeof text==="string"&&equal(H.identity(text),p),"whole physical UTF8 bytes and three identities");
      const bytes=H.utf8(text);
      need(bytes.length===p.bytes,"physical byte length");
      offset+=bytes.length;need(offset<=encodedPin.bytes,"no appended encoded suffix");
      chunks.push(bytes);texts.push(text);
    }
    need(offset===encodedPin.bytes,"all encoded bytes");
    const encoded=new Uint8Array(offset);let at=0;
    for(const chunk of chunks){encoded.set(chunk,at);at+=chunk.length;}
    need(equal(H.identity(encoded),encodedPin),"whole encoded three identities");
    const raw=descriptor.encoding==="base64"?canonicalBase64(texts.join(""),maximum):encoded;
    need(equal(H.identity(raw),originalPin),"entire original three identities");
    return {raw,text:descriptor.encoding==="utf-8"?texts.join(""):null,
      identity:originalPin,encoded_identity:encodedPin,physical_parts:descriptor.parts,
      numerical_qualification:false,JSON_not_parsed_or_reserialized:true};
  }
  return {readLogical,limits:{original_bytes:MAX,physical_part_bytes:PART},
    usage:"Read receipt.manifest first; preserve its raw bytes and parse with the fixed lossless integer JSON codec. Then read only explicitly required manifest descriptors."};
}
