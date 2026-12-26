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
