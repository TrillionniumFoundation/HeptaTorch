function decodeOriginal1bbRecoveryTransports(terminal,H) {
  "use strict";
  const checks=[],complete=[],incomplete=[],active=new Map();
  function need(test,label,detail){checks.push({label,pass:!!test,detail:detail===undefined?null:detail});if(!test)throw Error(label);}
  const markers=["HEPTATORCH_ORIGINAL_1BB_DIFFERENCE_ARTIFACT_V1 ","HEPTATORCH_PERMUTE_COMPARISONS_V1 "];
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  function decode64(s){
    need(typeof s==="string"&&s.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64");
    const pad=s.endsWith("==")?2:s.endsWith("=")?1:0,out=new Uint8Array(s.length/4*3-pad);let p=0;
    for(let i=0;i<s.length;i+=4){const a=alphabet.indexOf(s[i]),b=alphabet.indexOf(s[i+1]),c=s[i+2]==="="?0:alphabet.indexOf(s[i+2]),d=s[i+3]==="="?0:alphabet.indexOf(s[i+3]);if(i+4===s.length){need(pad!==2||(b&15)===0,"base64 two-padding low bits");need(pad!==1||(c&3)===0,"base64 one-padding low bits");}out[p++]=(a<<2)|(b>>4);if(p<out.length)out[p++]=((b&15)<<4)|(c>>2);if(p<out.length)out[p++]=((c&3)<<6)|d;}
    return out;
  }
  function sameIdentity(a,b,label){need(!!a&&!!b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]),label,{expected:a,actual:b});}
  function utf8(a){
    const chunks=[];let current="";
    for(let i=0;i<a.length;){const first=a[i++];let cp,n,min;if(first<128){cp=first;n=0;min=0;}else if(first>=194&&first<=223){cp=first&31;n=1;min=128;}else if(first>=224&&first<=239){cp=first&15;n=2;min=2048;}else if(first>=240&&first<=244){cp=first&7;n=3;min=65536;}else throw Error("invalid UTF8 lead");
      if(i+n>a.length)throw Error("truncated UTF8");
      for(let j=0;j<n;j++){const c=a[i++];if(c<128||c>191)throw Error("invalid UTF8 continuation");cp=(cp<<6)|(c&63);}
      if(cp<min||cp>1114111||(cp>=55296&&cp<=57343))throw Error("noncanonical UTF8 scalar");
      current+=String.fromCodePoint(cp);if(current.length>=4096){chunks.push(current);current="";}
    }
    chunks.push(current);return chunks.join("");
  }
  const lines=terminal.split("\n");
  for(let i=0;i<lines.length;i++){
    const line=lines[i].replace(/^\uFEFF/,"").replace(/^\d{4}-\d{2}-\d{2}T[0-9:.]+Z /,"");
    const marker=markers.find(m=>line.startsWith(m));if(!marker)continue;
    const o=JSON.parse(line.slice(marker.length)),perm=marker===markers[1],event=perm?o.kind.toUpperCase():o.event,role=perm?o.path:o.role,key=marker+role;
    need(typeof role==="string"&&role.length>0,"transport role",{line:i+1,role});
    if(event==="BEGIN"){
      need(!active.has(key)&&!complete.some(x=>x.key===key),"unique transport begin",role);
      const identity=perm?o.complete_identity:o.identity;
      need(Number.isSafeInteger(identity.bytes)&&identity.bytes>=0&&Number.isSafeInteger(o.part_count)&&o.part_count>=0&&o.part_count<=65536,"finite complete size and population",role);
      need(Number.isSafeInteger(o.part_bytes_bound)&&o.part_bytes_bound>0&&o.part_bytes_bound<=1048576,"bounded individual part",role);
      active.set(key,{key,marker,role,begin:o,begin_line:i+1,identity,parts:[],chunks:[],offset:0});
    }else if(event==="PART"){
      const a=active.get(key);need(!!a,"part follows begin",role);
      need(o.ordinal===a.parts.length&&o.offset_bytes===a.offset,"ordered contiguous complete parts",{role,ordinal:o.ordinal,offset:o.offset_bytes});
      const bytes=decode64(o.base64),identity=perm?{blob_sha:o.blob_sha,bytes:o.bytes,sha256:o.sha256}:o.identity;
      need(bytes.length<=a.begin.part_bytes_bound,"actual part byte bound",role);sameIdentity(identity,H.identity(bytes),"part three identities");
      a.parts.push({ordinal:o.ordinal,offset_bytes:o.offset_bytes,identity,line:i+1});a.chunks.push(bytes);a.offset+=bytes.length;
      need(a.parts.length<=a.begin.part_count&&a.offset<=a.identity.bytes,"part aggregate bounds",role);
    }else if(event==="END"){
      const a=active.get(key);need(!!a,"end follows begin",role);
      need(o.part_count===a.begin.part_count&&a.parts.length===o.part_count&&o.complete_bytes===a.offset&&a.offset===a.identity.bytes,"complete counts and byte offsets",role);
      sameIdentity(a.identity,perm?o.complete_identity:o.identity,"begin/end three identities");
      if(!perm)need(o.original_member===a.begin.original_member,"original ZIP member unchanged",role);
      const all=new Uint8Array(a.offset);let offset=0;for(const part of a.chunks){all.set(part,offset);offset+=part.length;}
      sameIdentity(a.identity,H.identity(all),"whole decoded bytes three identities");
      const raw=utf8(all);sameIdentity(a.identity,H.identity(raw),"strict UTF8 roundtrip three identities");
      complete.push({key,marker,role,original_member:a.begin.original_member??null,identity:a.identity,begin:a.begin,end:o,begin_line:a.begin_line,end_line:i+1,parts:a.parts,raw});active.delete(key);
    }else throw Error("unknown transport event "+event);
  }
  for(const a of active.values())incomplete.push({key:a.key,role:a.role,begin:a.begin,begin_line:a.begin_line,parts:a.parts,received_bytes:a.offset});
  need(complete.length>0,"at least one complete transport");
  return {schema:"heptatorch.original1bb.actual-complete-transport-decoding.v1",terminal_identity:H.identity(terminal),complete_transports:complete,incomplete_transports:incomplete,checks,checks_passed:checks.length,scope:{actual_original_bytes:true,numeric_recomparison:false,address_normalization:false,experiment_rerun:false}};
}
