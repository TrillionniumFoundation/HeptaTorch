function createBool25FiniteSupport(U, UTF8, parseJSON, codec) {
 "use strict";
 const counts=Object.create(null);let checkCount=0;
 function need(ok,label){checkCount++;counts[label]=(counts[label]||0)+1;if(!ok){const e=new Error("Bool25 finite reader: "+label);e.check_ordinal=checkCount;throw e;}}
 function bigint(x,label="exact integer"){
  if(typeof x==="bigint")return x;
  if(typeof x==="number"&&Number.isSafeInteger(x))return BigInt(x);
  if(x&&typeof x==="object"&&!Array.isArray(x)&&Object.keys(x).length===1&&typeof x.exact_integer==="string"&&/^-?(0|[1-9][0-9]*)$/.test(x.exact_integer))return BigInt(x.exact_integer);
  throw Error("Bool25 finite reader: "+label);
 }
 function integer(x,min=0,max=Number.MAX_SAFE_INTEGER,label="bounded safe integer"){
  const b=bigint(x,label);need(b>=BigInt(min)&&b<=BigInt(max),label);return Number(b);
 }
 function norm(x){
  if(typeof x==="bigint")return x.toString();
  if(x&&typeof x==="object"){
   if(!Array.isArray(x)&&Object.keys(x).length===1&&typeof x.exact_integer==="string")return bigint(x).toString();
   if(Array.isArray(x))return "["+x.map(norm).join(",")+"]";
   return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+norm(x[k])).join(",")+"}";
  }
  need(x!==undefined&&!(typeof x==="number"&&!Number.isFinite(x)),"complete finite comparable value");
  return JSON.stringify(x);
 }
 function same(a,b){return norm(a)===norm(b);}
 function keys(value,names,label){need(value&&typeof value==="object"&&!Array.isArray(value)&&same(Object.keys(value).sort(),names.slice().sort()),label);}
 function bytesEqual(a,b){return a instanceof Uint8Array&&b instanceof Uint8Array&&a.length===b.length&&a.every((x,i)=>x===b[i]);}
 function hex(a){need(a instanceof Uint8Array,"whole byte string for hex");let out="";for(const x of a)out+=x.toString(16).padStart(2,"0");return out;}
 function unhex(s){need(typeof s==="string"&&/^(?:[0-9a-f]{2})*$/.test(s)&&s.length<=134217728,"bounded canonical lowercase hex");const out=new Uint8Array(s.length/2);for(let i=0;i<out.length;i++)out[i]=parseInt(s.slice(2*i,2*i+2),16);return out;}
 function id(raw){need(raw instanceof Uint8Array,"whole actual bytes identity");return U.identity(raw);}
 function bind(raw,expected,label){need(same(id(raw),expected),label);return raw;}
 function q(raw,at){need(raw instanceof Uint8Array&&Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"complete bounded u64");let n=0n;for(let j=7;j>=0;j--)n=n*256n+BigInt(raw[at+j]);return n;}
 function words(raw,at,n){need(Number.isSafeInteger(n)&&n>=0&&n<=8388608&&Number.isSafeInteger(at)&&at>=0&&at+8*n<=raw.length,"every complete requested word");return Array.from({length:n},(_,i)=>q(raw,at+8*i));}
 function pack(values){need(Array.isArray(values)&&values.length<=131072,"bounded complete packed words");const a=new Uint8Array(values.length*8);for(let i=0;i<values.length;i++){let n=bigint(values[i]);need(n>=0n&&n<1n<<64n,"whole unsigned packed word");for(let j=0;j<8;j++){a[8*i+j]=Number(n&255n);n>>=8n;}}return a;}
 function join(chunks){const n=chunks.reduce((s,a)=>{need(a instanceof Uint8Array,"whole join chunk");return s+a.length;},0);need(n<=67108864,"bounded complete byte concatenation");const out=new Uint8Array(n);let at=0;for(const a of chunks){out.set(a,at);at+=a.length;}return out;}
 function json(raw){need(raw instanceof Uint8Array&&raw.length<=16777216,"original bounded whole JSON");const p=parseJSON(UTF8.decode(raw));need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.exact_nonfinite_number_tokens===0,"lossless JSON complete EOF");return p.value;}
 function lines(raw){const s=UTF8.decode(raw);need(s===""||s.endsWith("\n"),"whole JSONL EOF");if(s==="")return[];return s.slice(0,-1).split("\n").map(line=>{need(line.length>0,"no empty JSONL record");const x=parseJSON(line).value;need(x&&typeof x==="object"&&!Array.isArray(x),"complete object JSONL");return x;});}
 function gzipBlock(raw){
  need(raw instanceof Uint8Array&&raw.length>=18&&raw.length<=1048576,"bounded entire original gzip block");
  need(raw[0]===31&&raw[1]===139&&raw[2]===8&&(raw[3]&224)===0,"gzip signature method and reserved flags");
  let at=10;const flags=raw[3];
  function span(n){need(Number.isSafeInteger(n)&&n>=0&&at+n<=raw.length-8,"complete gzip header extent");const begin=at;at+=n;return begin;}
  if(flags&4){const p=span(2),n=raw[p]+256*raw[p+1];span(n);}
  for(const flag of[8,16])if(flags&flag){while(true){const p=span(1);if(raw[p]===0)break;}}
  if(flags&2){const before=at,p=span(2);need((codec.crc32(raw.subarray(0,before))&65535)===(raw[p]+256*raw[p+1]),"gzip complete header CRC16");}
  const end=raw.length-8;
  const u32=p=>(raw[p]+raw[p+1]*256+raw[p+2]*65536+raw[p+3]*16777216)>>>0;
  const size=u32(end+4);need(size>0&&size<=65536&&at<end,"original nonempty CAS gzip block extent");
  const decoded=codec.inflateRawDeflate(raw.subarray(at,end),size);
  need(decoded.consumed_bytes===end-at&&codec.crc32(decoded.bytes)===u32(end),"whole single gzip member CRC32 length and EOF");
  return decoded.bytes;
 }
 function report(){return{check_count:checkCount,complete_check_counts_by_predicate:Object.fromEntries(Object.entries(counts).sort((a,b)=>a[0].localeCompare(b[0])))};}
 return Object.freeze({need,bigint,integer,same,keys,bytesEqual,hex,unhex,id,bind,q,words,pack,join,json,lines,gzipBlock,report,norm});
}
