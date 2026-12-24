"use strict";
function decodeRetained36NativeSource(H, terminal, codecSource) {
  const helper=codecSource.replace("return Object.freeze({decode,parseBody});","return Object.freeze({decode,parseBody,unbase64,decodeUTF8});");
  if(helper===codecSource) throw Error("fixed strict codec export anchor");
  const C=Function(helper+";return createStoppedDiagnosticSourceDecoder")()(H);
  const marker=" RETAINED36-NATIVE-SOURCE ", rows=[], indexes=[], frames=[], seen=new Set();
  let active=null, protocolBytes=0, parts=0;
  const need=(v,s)=>{if(!v)throw Error("retained36 native terminal: "+s);};
  const equal=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  const keys=(v,ks)=>need(JSON.stringify(Object.keys(v).sort())===JSON.stringify(ks.slice().sort()),"exact frame keys");
  const id=v=>need(v && /^[a-f0-9]{40}$/.test(v.blob_sha)&&/^[a-f0-9]{64}$/.test(v.sha256)&&Number.isSafeInteger(v.bytes)&&v.bytes>=0,"identity");
  for(const line of terminal.split("\n")) {
    const at=line.indexOf(marker+"{"); if(at<0)continue;
    const raw=line.slice(at+marker.length), v=C.parseBody(raw).value;
    need(typeof v.role==="string" && /^[a-zA-Z0-9_.\/-]+$/.test(v.role),"role");
    protocolBytes+=H.utf8("RETAINED36-NATIVE-SOURCE "+raw+"\n").length;
    need(protocolBytes<=2097152,"complete protocol total 2MiB");
    frames.push({ordinal:frames.length,kind:v.kind,role:v.role,identity:H.identity(raw)});
    if(v.kind==="begin"){
      keys(v,["identity","kind","part_count","role"]);id(v.identity);
      need(!active&&!seen.has(v.role)&&Number.isSafeInteger(v.part_count)&&v.part_count===Math.ceil(v.identity.bytes/12288),"begin/count");
      active={role:v.role,identity:v.identity,part_count:v.part_count,parts:[],offset:0};seen.add(v.role);
    }else if(v.kind==="part"){
      keys(v,["base64","identity","kind","offset","ordinal","role"]);id(v.identity);
      need(active&&v.role===active.role&&v.ordinal===active.parts.length&&v.offset===active.offset,"part position");
      const b=C.unbase64(v.base64);
      need(equal(H.identity(b),v.identity)&&b.length===Math.min(12288,active.identity.bytes-active.offset)&&b.length>0,"complete part bytes");
      active.parts.push(b);active.offset+=b.length;parts++;
    }else if(v.kind==="end"){
      keys(v,["identity","kind","part_count","role"]);id(v.identity);
      need(active&&v.role===active.role&&equal(v.identity,active.identity)&&v.part_count===active.part_count&&active.parts.length===active.part_count&&active.offset===active.identity.bytes,"complete end");
      const b=new Uint8Array(active.offset);let off=0;for(const p of active.parts){b.set(p,off);off+=p.length;}
      need(equal(H.identity(b),active.identity),"complete original identity");
      const body=C.decodeUTF8(b);need(equal(H.identity(body),active.identity),"UTF8 round trip");
      rows.push({role:active.role,identity:active.identity,declared_identity:v.identity,part_count:active.part_count,raw:body});active=null;
    }else if(v.kind==="index-only"){
      keys(v,["complete_file_retained","identity","kind","reason","role"]);id(v.identity);
      need(!active&&!seen.has(v.role)&&v.complete_file_retained===true&&typeof v.reason==="string","index metadata");
      seen.add(v.role);indexes.push(v);
    }else throw Error("unsupported retained36 native frame");
  }
  need(!active,"complete terminal EOF");
  return {rows,indexes,missing:[],frames,protocol_bytes:protocolBytes,part_count:parts,complete_bytes:rows.reduce((n,x)=>n+x.identity.bytes,0)};
}
