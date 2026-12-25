function decoderFactory(H,G){
 function need(v,m){if(!v)throw Error(m);}
 function b64(s){need(typeof s==="string"&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64");const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",n=s.length/4*3-(s.endsWith("==")?2:s.endsWith("=")?1:0),out=new Uint8Array(n);let j=0;for(let i=0;i<s.length;i+=4){const a=alphabet.indexOf(s[i]),b=alphabet.indexOf(s[i+1]),c=s[i+2]==="="?0:alphabet.indexOf(s[i+2]),d=s[i+3]==="="?0:alphabet.indexOf(s[i+3]);const z=(a<<18)|(b<<12)|(c<<6)|d;for(const shift of [16,8,0])if(j<n)out[j++]=(z>>>shift)&255;}return out;}
 function utf8(bytes){let result="";for(let i=0;i<bytes.length;){const a=bytes[i++];let cp,n,min;if(a<128){cp=a;n=0;min=0;}else if(a>=194&&a<=223){cp=a&31;n=1;min=128;}else if(a>=224&&a<=239){cp=a&15;n=2;min=2048;}else if(a>=240&&a<=244){cp=a&7;n=3;min=65536;}else throw Error("invalid UTF8 lead");for(let k=0;k<n;k++){need(i<bytes.length&&(bytes[i]&192)===128,"invalid UTF8 continuation");cp=(cp<<6)|(bytes[i++]&63);}need(cp>=min&&cp<=1114111&&!(cp>=55296&&cp<=57343),"noncanonical UTF8");result+=String.fromCodePoint(cp);}return result;}
 function encode64(bytes){const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=[];for(let i=0;i<bytes.length;i+=3){const a=bytes[i],b=i+1<bytes.length?bytes[i+1]:0,c=i+2<bytes.length?bytes[i+2]:0,n=(a<<16)|(b<<8)|c;out.push(alphabet[(n>>>18)&63],alphabet[(n>>>12)&63],i+1<bytes.length?alphabet[(n>>>6)&63]:"=",i+2<bytes.length?alphabet[n&63]:"=");}return out.join("");}
 function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256&&(b.blob_sha===undefined||a.blob_sha===b.blob_sha);}
 function compressedHeader(head,size){
  if(head.encoding===undefined)return;
  need(head.encoding==="gzip","only the explicit lossless whole-file gzip encoding");
  need(Object.keys(head).sort().join(",")==="compression_level,encoded_identity,encoding,gzip_mtime,identity,parts,role","complete gzip header fields");
  function exact3(pin){return pin&&Object.keys(pin).sort().join(",")==="blob_sha,bytes,sha256"&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&pin.bytes<=(2<<20)&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256);}
  need(exact3(head.identity)&&exact3(head.encoded_identity),"both whole original and encoded three identities within original2MiB buffering bound");
  need(head.compression_level===9&&head.gzip_mtime===0,"fixed whole-file gzip parameters");
  need(size===head.encoded_identity.bytes&&head.parts===Math.max(1,Math.ceil(size/24576)),"complete bounded encoded bytes and original chunk size");
 }
 function wholePayload(head,wire,role){
  if(head.encoding===undefined)return wire;
  const encoded=H.identity(wire);
  need(encoded.blob_sha===head.encoded_identity.blob_sha&&encoded.bytes===head.encoded_identity.bytes&&encoded.sha256===head.encoded_identity.sha256,"whole compressed Git/bytes/SHA256 "+role);
  need(G&&typeof G.decodeGzip==="function","fixed independent complete gzip reader required");
  const restored=G.decodeGzip(wire,head.identity);
  need(restored instanceof Uint8Array,"whole original decoded binary");
  const original=H.identity(restored);
  need(original.blob_sha===head.identity.blob_sha&&original.bytes===head.identity.bytes&&original.sha256===head.identity.sha256,"whole original Git/bytes/SHA256 "+role);
  return restored;
 }
 function encodingFact(head){return head.encoding===undefined?{}:{wire_encoding:"gzip",encoded_identity:head.encoded_identity,compression_level:9,gzip_mtime:0};}
 function decode(raw,tag){const headers=new Map(),parts=new Map(),indexes=[],missing=[];for(const original of raw.split("\n")){const line=original.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"");if(!line.startsWith(tag+"-"))continue;const at=line.indexOf(" ");if(at<0)continue;const kind=line.slice(tag.length+1,at);if(!["COMPLETE","PART","INDEX_ONLY","MISSING"].includes(kind))continue;const value=JSON.parse(line.slice(at+1));need(typeof value.role==="string","frame role");const role=value.role;if(kind==="INDEX_ONLY"){indexes.push(value);continue;}if(kind==="MISSING"){missing.push(value);continue;}if(kind==="COMPLETE"){need(Number.isInteger(value.parts)&&value.parts>0&&value.parts<=8192,"bounded complete part count");const prior=headers.get(role);need(!prior||JSON.stringify(prior)===JSON.stringify(value),"conflicting complete role headers");headers.set(role,value);continue;}need(Number.isInteger(value.index)&&value.index>=0,"part ordinal");const bytes=b64(value.base64),got=H.identity(bytes);need(got.bytes===value.bytes&&got.sha256===value.sha256,"whole individual part identity");const list=parts.get(role)??new Map(),prior=list.get(value.index);need(!prior||H.identity(prior).sha256===got.sha256,"conflicting complete part");list.set(value.index,bytes);parts.set(role,list);}
 const rows=[],binary=[];for(const[role,head]of headers){const list=parts.get(role);need(list&&list.size===head.parts,"missing complete parts for "+role);let size=0;for(let i=0;i<head.parts;i++){need(list.has(i),"noncontiguous complete parts");size+=list.get(i).length;}compressedHeader(head,size);const wire=new Uint8Array(size);let off=0;for(let i=0;i<head.parts;i++){wire.set(list.get(i),off);off+=list.get(i).length;}const bytes=wholePayload(head,wire,role),got=H.identity(bytes);need(same(got,head.identity),"whole decoded role identity "+role);let text=null,utf8_error=null;try{text=utf8(bytes);}catch(e){utf8_error=String(e.message||e);}if(utf8_error===null){need(same(H.identity(text),got),"whole UTF8 roundtrip");rows.push({role,identity:got,declared_identity:head.identity,part_count:head.parts,raw:text,...encodingFact(head)});}else{const base64=encode64(bytes);need(same(H.identity(b64(base64)),got),"whole binary roundtrip");binary.push({role,identity:got,declared_identity:head.identity,part_count:head.parts,encoding:"base64",base64,utf8_unavailable_reason:utf8_error,...encodingFact(head)});}}
 for(const role of parts.keys())need(headers.has(role),"parts without complete header");return {rows,binary,indexes,missing};}
 return {decode};
}