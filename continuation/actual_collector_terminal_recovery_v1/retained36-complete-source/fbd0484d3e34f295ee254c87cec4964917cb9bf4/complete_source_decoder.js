"use strict";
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

"use strict";
function createStoppedDiagnosticSourceDecoder(H) {
  const MARKER="HEPTATORCH-OWNER-STOPPED-DIAGNOSTIC-SOURCE", LIMIT=2*1024*1024, CHUNK=24576;
  const B64="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  function need(ok,msg){if(!ok)throw Error("stopped-source-decode: "+msg);}
  function keys(value,expected){need(value&&typeof value==="object"&&!Array.isArray(value),"object");need(JSON.stringify(Object.keys(value).sort())===JSON.stringify(expected.slice().sort()),"exact keys");}
  function id(value,maximum){keys(value,["blob_sha","bytes","sha256"]);need(/^[0-9a-f]{40}$/.test(value.blob_sha)&&/^[0-9a-f]{64}$/.test(value.sha256)&&Number.isSafeInteger(value.bytes)&&value.bytes>=0&&value.bytes<=maximum,"identity bounds");}
  function equal(a,b){return ["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);}
  function unbase64(s){
    need(typeof s==="string"&&s.length<=4*Math.ceil(CHUNK/3)&&s.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64 syntax");
    const pad=s.endsWith("==")?2:s.endsWith("=")?1:0,out=new Uint8Array(s.length/4*3-pad);let q=0;
    for(let p=0;p<s.length;p+=4){
      const a=B64.indexOf(s[p]),b=B64.indexOf(s[p+1]),c=s[p+2]==="="?0:B64.indexOf(s[p+2]),d=s[p+3]==="="?0:B64.indexOf(s[p+3]);
      need(a>=0&&b>=0&&c>=0&&d>=0,"base64 alphabet");
      if(p+4===s.length){if(pad===2)need((b&15)===0,"zero base64 two-padding bits");if(pad===1)need((c&3)===0,"zero base64 one-padding bits");}
      const n=(a<<18)|(b<<12)|(c<<6)|d;if(q<out.length)out[q++]=(n>>>16)&255;if(q<out.length)out[q++]=(n>>>8)&255;if(q<out.length)out[q++]=n&255;
    }
    need(q===out.length,"base64 output length");return out;
  }
  function decodeUTF8(a){
    const s=[];let p=0;
    while(p<a.length){
      const lead=a[p++];let cp,n,minimum;
      if(lead<128){s.push(String.fromCharCode(lead));continue;}
      if(lead>=0xc2&&lead<=0xdf){cp=lead&31;n=1;minimum=0x80;}
      else if(lead>=0xe0&&lead<=0xef){cp=lead&15;n=2;minimum=0x800;}
      else if(lead>=0xf0&&lead<=0xf4){cp=lead&7;n=3;minimum=0x10000;}
      else throw Error("stopped-source-decode: invalid UTF8 lead");
      need(p+n<=a.length,"UTF8 complete codepoint");
      for(let j=0;j<n;j++){const b=a[p++];need((b&0xc0)===0x80,"UTF8 continuation");cp=(cp<<6)|(b&63);}
      need(cp>=minimum&&cp<=0x10ffff&&!(cp>=0xd800&&cp<=0xdfff),"canonical UTF8 scalar");
      s.push(String.fromCodePoint(cp));
    }
    const raw=s.join(""),round=H.utf8(raw);need(round.length===a.length&&round.every((b,i)=>b===a[i]),"whole UTF8 byte round trip");return raw;
  }
  function parseBody(raw){
    need(typeof raw==="string","JSON raw string");
    let p=0;const tokens=[];
    function ws(){while(p<raw.length&&/[ \t\r\n]/.test(raw[p]))p++;}
    function string(){
      need(raw[p]==='"',"JSON string start");const at=p++;
      while(p<raw.length){const c=raw[p++];if(c==="\\"){need(p<raw.length,"JSON escape EOF");p++;continue;}if(c==='"')return JSON.parse(raw.slice(at,p));}
      throw Error("stopped-source-decode: JSON string EOF");
    }
    function value(){
      ws();const c=raw[p];
      if(c==='"')return string();
      if(c==="{"){
        p++;ws();const out={},seen=new Set();if(raw[p]==="}"){p++;return out;}
        for(;;){
          ws();const key=string();need(!seen.has(key)&&key!=="__exact_decimal_integer__","unique nonreserved JSON object key");seen.add(key);ws();need(raw[p++]===":","JSON object colon");
          Object.defineProperty(out,key,{value:value(),enumerable:true,writable:true,configurable:true});
          ws();const separator=raw[p++];if(separator==="}")return out;need(separator===",","JSON object separator");
        }
      }
      if(c==="["){
        p++;ws();const out=[];if(raw[p]==="]"){p++;return out;}
        for(;;){out.push(value());ws();const separator=raw[p++];if(separator==="]")return out;need(separator===",","JSON array separator");}
      }
      for(const [literal,result]of [["true",true],["false",false],["null",null]]){if(raw.startsWith(literal,p)){p+=literal.length;return result;}}
      const at=p,m=/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/.exec(raw.slice(p));need(m,"JSON value token");const literal=m[0];p+=literal.length;const number=Number(literal);need(Number.isFinite(number),"finite JSON number");
      if(!/[.eE]/.test(literal)&&!Number.isSafeInteger(number)){tokens.push({offset_utf16:at,lexeme:literal});return {__exact_decimal_integer__:literal};}
      return number;
    }
    const out=value();ws();need(p===raw.length,"complete JSON EOF");
    return {value:out,unsafe_integer_lexemes:tokens,raw_preserved:true};
  }
  function decode(terminal,terminalIdentity,roles){
    id(terminalIdentity,LIMIT);need(equal(H.identity(terminal),terminalIdentity),"complete terminal identity");
    need(Array.isArray(roles)&&roles.length>0&&roles.length<=64&&roles.every(x=>typeof x==="string"&&/^[a-z0-9-]+$/.test(x))&&new Set(roles).size===roles.length,"fixed unique roles");
    const rows=[],frames=[];let active=null,protocolBytes=0,partCount=0;
    const lines=terminal.split("\n");
    for(let line=0;line<lines.length;line++){
      const m=/^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,9})?Z) (.*)$/.exec(lines[line]);
      if(!m||!m[2].startsWith(MARKER+"-"))continue;
      const at=m[2].indexOf(" "),tag=m[2].slice(MARKER.length+1,at),json=m[2].slice(at+1);
      need(at>MARKER.length&&["COMPLETE","PART","INDEX_ONLY","MISSING"].includes(tag),"recognized protocol frame");
      const exact=parseBody(json);need(exact.unsafe_integer_lexemes.length===0||tag==="INDEX_ONLY","safe protocol integers");const v=exact.value;
      need(v&&typeof v.role==="string","frame role");
      protocolBytes+=H.utf8(m[2]+"\n").length;need(protocolBytes<=LIMIT,"original console limit");
      frames.push({line:line+1,timestamp:m[1],kind:tag,role:v.role,packet_identity:H.identity(m[2]+"\n")});
      if(tag==="PART"){
        keys(v,["base64","bytes","index","role","sha256"]);need(active&&v.role===active.role,"part belongs to active complete role");
        need(Number.isSafeInteger(v.index)&&v.index===active.chunks.length&&v.index<active.parts,"ordered nonduplicate part");
        const expected=active.identity.bytes===0?0:Math.min(CHUNK,active.identity.bytes-v.index*CHUNK);
        need(Number.isSafeInteger(v.bytes)&&v.bytes===expected&&/^[0-9a-f]{64}$/.test(v.sha256),"part byte and hash declarations");
        const bytes=unbase64(v.base64);need(bytes.length===v.bytes&&H.digest(bytes)===v.sha256,"complete part SHA256");
        active.chunks.push(bytes);active.part_metadata.push({index:v.index,bytes:v.bytes,sha256:v.sha256});partCount++;
        if(active.chunks.length===active.parts){
          const all=new Uint8Array(active.identity.bytes);let offset=0;for(const chunk of active.chunks){all.set(chunk,offset);offset+=chunk.length;}need(offset===all.length,"whole byte length");
          const raw=decodeUTF8(all),identity=H.identity(raw);need(equal(identity,active.identity),"whole UTF8 three identity");
          rows.push({role:active.role,mode:"complete",identity,parts:active.parts,part_metadata:active.part_metadata,raw});active=null;
        }
        continue;
      }
      need(active===null,"all previous parts required before next role");
      need(v.role===roles[rows.length],"exact ordered complete/index/missing role");
      if(tag==="COMPLETE"){
        keys(v,["identity","parts","role"]);id(v.identity,LIMIT);
        need(Number.isSafeInteger(v.parts)&&v.parts===(Math.ceil(v.identity.bytes/CHUNK)||1),"fixed complete part count");
        active={role:v.role,identity:v.identity,parts:v.parts,chunks:[],part_metadata:[]};
      }else if(tag==="INDEX_ONLY"){
        keys(v,["role","fact","complete_local_file_retained","complete_file_read","partial_payload_emitted","reason","console_bytes_limit"]);
        need(v.complete_local_file_retained===true&&v.complete_file_read===true&&v.partial_payload_emitted===false&&v.console_bytes_limit===LIMIT&&typeof v.reason==="string","INDEX_ONLY metadata semantics");
        need(v.fact&&v.fact.identity,"INDEX_ONLY identity");id(v.fact.identity,Number.MAX_SAFE_INTEGER);
        rows.push({role:v.role,mode:"index-only",fact:v.fact,raw:null,frame_metadata:v});
      }else{
        keys(v,["role","path","complete_file_retained"]);need(typeof v.path==="string"&&v.complete_file_retained===false,"MISSING metadata semantics");
        rows.push({role:v.role,mode:"missing",raw:null,frame_metadata:v});
      }
    }
    need(active===null&&rows.length===roles.length,"complete terminal EOF with every declared role");
    return {schema:"heptatorch.stopped-diagnostic-source.strict-decoder.v1",status:"COMPLETE_FIXED_PROTOCOL_DECODED_WITHOUT_QUALIFICATION",terminal:terminalIdentity,marker:MARKER,console_limit:LIMIT,protocol_bytes:protocolBytes,frames,frame_count:frames.length,part_count:partCount,complete_count:rows.filter(r=>r.mode==="complete").length,index_only_count:rows.filter(r=>r.mode==="index-only").length,missing_count:rows.filter(r=>r.mode==="missing").length,complete_bytes:rows.filter(r=>r.mode==="complete").reduce((s,r)=>s+r.identity.bytes,0),rows,full_raw_preserved:true,partial_file_materialization:false};
  }
  return Object.freeze({decode,parseBody});
}

function createComplete36Decoder(H, strictJSON, from64, fromUTF8) {
 const LIMIT=2097152, CHUNK=12288, FILE_LIMIT=16777216;
 function need(ok,label){if(!ok)throw Error("complete36 decoder: "+label);}
 function idEqual(a,b){return a&&b&&["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);}
 function validIdentity(v){need(v&&Number.isSafeInteger(v.bytes)&&v.bytes>=0&&v.bytes<=FILE_LIMIT&&/^[0-9a-f]{40}$/.test(v.blob_sha)&&/^[0-9a-f]{64}$/.test(v.sha256),"bounded three identity");}
 function decode(terminal, expectedIdentity, expectedRoles, marker="RETAINED-UPSTREAM-COMPLETE36-SOURCE ") {
  need(idEqual(H.identity(terminal),expectedIdentity),"whole original terminal identity");
  need(Array.isArray(expectedRoles)&&expectedRoles.length===new Set(expectedRoles).size,"unique expected roles");
  const rows=[],indexes=[],missing=[],seen=new Set(),parts=[];let active=null,frameCount=0,protocolBytes=0,roleCursor=0;
  function next(role){need(typeof role==="string"&&role===expectedRoles[roleCursor]&&!seen.has(role),"exact complete role order");seen.add(role);roleCursor++;}
  for(const original of terminal.split("\n")){
   const line=original.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,"");
   if(!line.startsWith(marker))continue;
   protocolBytes+=H.utf8(line+"\n").length;need(protocolBytes<=LIMIT,"total original protocol budget");
   const frameRaw=line.slice(marker.length), f=strictJSON(frameRaw).value;frameCount++;
   need(f&&typeof f==="object"&&typeof f.kind==="string","frame object");
   if(f.kind==="begin"){
    need(active===null,"no interleaved complete file");next(f.role);validIdentity(f.identity);
    need(Number.isSafeInteger(f.part_count)&&f.part_count===Math.ceil(f.identity.bytes/CHUNK),"complete part count");
    active={role:f.role,identity:f.identity,part_count:f.part_count,parts:[],offset:0,begin:f};continue;
   }
   if(f.kind==="part"){
    need(active&&f.role===active.role,"part belongs to active complete file");validIdentity(f.identity);
    need(f.ordinal===active.parts.length&&f.ordinal<active.part_count&&f.offset===active.offset&&f.offset===f.ordinal*CHUNK,"exact ordered part offsets");
    const bytes=from64(f.base64);need(idEqual(H.identity(bytes),f.identity),"complete original part identity");
    need(bytes.length===Math.min(CHUNK,active.identity.bytes-active.offset),"exact part byte extent");
    active.parts.push(bytes);active.offset+=bytes.length;parts.push({role:f.role,ordinal:f.ordinal,offset:f.offset,identity:f.identity});continue;
   }
   if(f.kind==="end"){
    need(active&&f.role===active.role,"end belongs to complete file");validIdentity(f.identity);
    need(idEqual(f.identity,active.identity)&&f.part_count===active.part_count&&active.parts.length===active.part_count&&active.offset===active.identity.bytes,"whole matching end and no omitted part");
    const bytes=[];for(const p of active.parts)for(const b of p)bytes.push(b);
    need(idEqual(H.identity(bytes),active.identity),"whole original bytes identity");
    const raw=fromUTF8(bytes);need(idEqual(H.identity(raw),active.identity),"whole strict UTF8 roundtrip");
    rows.push({role:active.role,identity:active.identity,part_count:active.part_count,raw});active=null;continue;
   }
   need(active===null,"no replacement of unfinished complete file");
   if(f.kind==="index-only"){next(f.role);validIdentity(f.identity);need(f.complete_file_retained===true,"INDEX retains original file");indexes.push({role:f.role,identity:f.identity,raw_packet:frameRaw,frame:f});continue;}
   if(f.kind==="missing"){next(f.role);need(typeof f.complete_error==="string","complete missing error");missing.push({role:f.role,raw_packet:frameRaw,frame:f});continue;}
   throw Error("complete36 decoder: unsupported original frame kind");
  }
  need(active===null,"complete final end");
  need(roleCursor===expectedRoles.length&&seen.size===expectedRoles.length,"every declared role present");
  return {rows,indexes,missing,frame_count:frameCount,part_count:parts.length,parts,protocol_bytes:protocolBytes,whole_bytes:rows.reduce((n,r)=>n+r.identity.bytes,0),root_INDEX_body_reads:0,original_body_bytes_preserved:true};
 }
 return {decode};
}

function createRetainedCompleteSourceReader(H){return createComplete36Decoder(H,createStoppedDiagnosticSourceDecoder(H).parseBody,decodeBase64Strict,decodeUTF8Strict);}
