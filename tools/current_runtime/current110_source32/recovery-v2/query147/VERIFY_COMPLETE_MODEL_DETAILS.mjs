import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const bytes = (function bytesTool(){
 const utf8=s=>{if(typeof s!=="string")throw Error("UTF8 string required");let n=0;for(const c of s){const v=c.codePointAt(0);if(v>=55296&&v<=57343)throw Error("invalid Unicode");n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let i=0;for(const c of s){const v=c.codePointAt(0);if(v<128)out[i++]=v;else if(v<2048){out[i++]=192|(v>>6);out[i++]=128|(v&63);}else if(v<65536){out[i++]=224|(v>>12);out[i++]=128|((v>>6)&63);out[i++]=128|(v&63);}else{out[i++]=240|(v>>18);out[i++]=128|((v>>12)&63);out[i++]=128|((v>>6)&63);out[i++]=128|(v&63);}}return out;};
 const bs=x=>typeof x==="string"?utf8(x):x;
 const pad=x=>{const b=bs(x),n=b.length,a=new Uint8Array(Math.ceil((n+9)/64)*64);a.set(b);a[n]=128;const h=Math.floor(n/536870912),l=(n*8)>>>0;for(let i=0;i<4;i++){a[a.length-8+i]=(h>>>(24-8*i))&255;a[a.length-4+i]=(l>>>(24-8*i))&255;}return a;};
 const word=(p,i)=>((p[i]<<24)|(p[i+1]<<16)|(p[i+2]<<8)|p[i+3])>>>0;
 const rol=(v,n)=>(v<<n)|(v>>>(32-n)),ror=(v,n)=>(v>>>n)|(v<<(32-n));
 const hex=h=>Array.from(h,v=>(v>>>0).toString(16).padStart(8,"0")).join("");
 function sha1(value){const p=pad(value),w=new Uint32Array(80),h=new Uint32Array([0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0]);for(let z=0;z<p.length;z+=64){for(let i=0;i<16;i++)w[i]=word(p,z+4*i);for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);let[a,b,c,d,e]=h;for(let i=0;i<80;i++){const f=i<20?(b&c)|(~b&d):i<40?b^c^d:i<60?(b&c)|(b&d)|(c&d):b^c^d,k=i<20?0x5a827999:i<40?0x6ed9eba1:i<60?0x8f1bbcdc:0xca62c1d6,t=(rol(a,5)+f+e+k+w[i])>>>0;e=d;d=c;c=rol(b,30);b=a;a=t;}h[0]+=a;h[1]+=b;h[2]+=c;h[3]+=d;h[4]+=e;}return hex(h);}
 const k=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
 function sha256(value){const p=pad(value),w=new Uint32Array(64),h=new Uint32Array([0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]);for(let z=0;z<p.length;z+=64){for(let i=0;i<16;i++)w[i]=word(p,z+4*i);for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2];w[i]=w[i-16]+(ror(x,7)^ror(x,18)^(x>>>3))+w[i-7]+(ror(y,17)^ror(y,19)^(y>>>10));}let[a,b,c,d,e,f,g,j]=h;for(let i=0;i<64;i++){const t=(j+(ror(e,6)^ror(e,11)^ror(e,25))+((e&f)^(~e&g))+k[i]+w[i])>>>0,u=((ror(a,2)^ror(a,13)^ror(a,22))+((a&b)^(a&c)^(b&c)))>>>0;j=g;g=f;f=e;e=(d+t)>>>0;d=c;c=b;b=a;a=(t+u)>>>0;}h[0]+=a;h[1]+=b;h[2]+=c;h[3]+=d;h[4]+=e;h[5]+=f;h[6]+=g;h[7]+=j;}return hex(h);}
 const pin=s=>({bytes:bs(s).length,sha256:sha256(s)});
 const gitsha=s=>{const b=bs(s),header=utf8("blob "+b.length+"\0"),joined=new Uint8Array(header.length+b.length);joined.set(header);joined.set(b,header.length);return sha1(joined);};
 return{utf8,sha1,sha256,pin,gitsha};
})();
const codec = (function codecs(){
 function base64(s){if(!/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s))throw Error("invalid base64");const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",n=s.length/4*3-(s.endsWith("==")?2:s.endsWith("=")?1:0),out=new Uint8Array(n);let v=0,bits=0,j=0;for(const c of s){if(c==="=")break;v=(v<<6)|a.indexOf(c);bits+=6;if(bits>=8){bits-=8;out[j++]=(v>>>bits)&255;}}if(j!==n||(v&((1<<bits)-1)))throw Error("base64 trailing bits");return out;}
 function crc(a){let c=0xffffffff;for(const v of a){c^=v;for(let i=0;i<8;i++)c=(c>>>1)^((c&1)?0xedb88320:0);}return(c^0xffffffff)>>>0;}
 function gunzip(a,expected,checkCRC=true){if(!Number.isSafeInteger(expected)||expected<0||expected>134217728)throw Error("gzip output bound");const u32=p=>(a[p]|a[p+1]<<8|a[p+2]<<16|a[p+3]<<24)>>>0;if(a.length<18||a[0]!==31||a[1]!==139||a[2]!==8||(a[3]&224))throw Error("gzip header");let start=10,flags=a[3];if(flags&4){if(start+2>a.length-8)throw Error("gzip extra");const l=a[start]|a[start+1]<<8;start+=2+l;}for(const flag of[8,16])if(flags&flag){while(start<a.length-8&&a[start])start++;if(start>=a.length-8)throw Error("gzip string");start++;}if(flags&2){if((crc(a.subarray(0,start))&65535)!==(a[start]|a[start+1]<<8))throw Error("gzip header CRC");start+=2;}const end=a.length-8;if(start>end||u32(end+4)!==(expected>>>0))throw Error("gzip output size");let bit=start*8,at=0;const out=new Uint8Array(expected);
 function get(n){if(bit+n>end*8)throw Error("truncated deflate");let x=0;for(let i=0;i<n;i++,bit++)x|=((a[bit>>>3]>>>(bit&7))&1)<<i;return x;}
 function tree(lengths){const count=new Uint16Array(16),next=new Uint16Array(16),maps=Array.from({length:16},()=>new Map());let max=0;for(const l of lengths){if(l<0||l>15)throw Error("invalid Huffman length");if(l){count[l]++;max=Math.max(max,l);}}let code=0;for(let k=1;k<=15;k++){code=(code+count[k-1])<<1;if(code+count[k]>(1<<k))throw Error("oversubscribed Huffman tree");next[k]=code;}for(let s=0;s<lengths.length;s++){const l=lengths[s];if(l){let c=next[l]++,r=0;for(let k=0;k<l;k++){r=(r<<1)|(c&1);c>>>=1;}maps[l].set(r,s);}}return{maps,max};}
 function symbol(t){let c=0;for(let n=1;n<=t.max;n++){c|=get(1)<<(n-1);const v=t.maps[n].get(c);if(v!==undefined)return v;}throw Error("invalid Huffman code");}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let last=0;do{last=get(1);const type=get(2);if(type===0){bit=(bit+7)&~7;const l=get(16),inv=get(16);if((l^65535)!==inv||at+l>out.length)throw Error("stored block");for(let i=0;i<l;i++)out[at++]=get(8);continue;}if(type===3)throw Error("reserved block");let lit,dist;if(type===1){lit=tree(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));dist=tree(Array(32).fill(5));}else{const nl=get(5)+257,nd=get(5)+1,nc=get(4)+4;const seq=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=Array(19).fill(0);for(let i=0;i<nc;i++)cl[seq[i]]=get(3);const ct=tree(cl),lens=[];while(lens.length<nl+nd){const s=symbol(ct);if(s<=15)lens.push(s);else{let count,value;if(s===16){if(!lens.length)throw Error("repeat without prefix");count=get(2)+3;value=lens.at(-1);}else if(s===17){count=get(3)+3;value=0;}else if(s===18){count=get(7)+11;value=0;}else throw Error("length symbol");if(lens.length+count>nl+nd)throw Error("length overflow");for(let i=0;i<count;i++)lens.push(value);}}if(lens[256]===0)throw Error("missing end code");lit=tree(lens.slice(0,nl));dist=tree(lens.slice(nl));}
 while(true){const s=symbol(lit);if(s<256){if(at>=out.length)throw Error("literal output overflow");out[at++]=s;}else if(s===256)break;else{if(s>285)throw Error("invalid length");const i=s-257,l=lb[i]+get(le[i]),d=symbol(dist);if(d>29)throw Error("invalid distance");const offset=db[d]+get(de[d]);if(offset>at||at+l>out.length)throw Error("copy bounds");for(let j=0;j<l;j++){out[at]=out[at-offset];at++;}}}
 }while(!last);if(at!==expected||Math.ceil(bit/8)!==end||(checkCRC&&crc(out)!==u32(end)))throw Error("gzip full output/trailer mismatch");return out;}
 function utf8(a){let text="",chunk=[];for(let i=0;i<a.length;){let c=a[i++],v=c,n,min;if(c<128){chunk.push(c);}else{if(c>=0xc2&&c<=0xdf){v=c&31;n=1;min=128;}else if(c>=0xe0&&c<=0xef){v=c&15;n=2;min=2048;}else if(c>=0xf0&&c<=0xf4){v=c&7;n=3;min=65536;}else throw Error("invalid UTF8 start");if(i+n>a.length)throw Error("UTF8 truncated");while(n--){const d=a[i++];if((d&192)!==128)throw Error("UTF8 continuation");v=(v<<6)|(d&63);}if(v<min||v>0x10ffff||(v>=0xd800&&v<=0xdfff))throw Error("invalid UTF8 scalar");if(v>65535){v-=65536;chunk.push(0xd800+(v>>>10),0xdc00+(v&1023));}else chunk.push(v);}if(chunk.length>=8192){text+=String.fromCharCode(...chunk);chunk=[];}}return text+String.fromCharCode(...chunk);}
 function json(raw){let out="",q=false,e=false;for(let i=0;i<raw.length;){const c=raw[i];if(q){out+=c;i++;if(e)e=false;else if(c==="\\")e=true;else if(c==='"')q=false;continue;}if(c==='"'){q=true;out+=c;i++;continue;}if(c==="-"||/[0-9]/.test(c)){const m=raw.slice(i).match(/^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/);if(!m)throw Error("invalid number");const s=m[0];out+=/^-?\d+$/.test(s)&&(BigInt(s)>9007199254740991n||BigInt(s)<-9007199254740991n)?JSON.stringify(s):s;i+=s.length;}else{out+=c;i++;}}return JSON.parse(out);}
 function encode64(a){const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let out="",parts=[];for(let i=0;i<a.length;i+=3){const n=(a[i]<<16)|((a[i+1]??0)<<8)|(a[i+2]??0);out+=alphabet[n>>>18]+alphabet[(n>>>12)&63]+(i+1<a.length?alphabet[(n>>>6)&63]:"=")+(i+2<a.length?alphabet[n&63]:"=");if(out.length>=16384){parts.push(out);out="";}}parts.push(out);return parts.join("");}
 function unzlib(a,expected){if(a.length<6||(a[0]&15)!==8||(a[0]>>>4)>7||((a[0]<<8)|a[1])%31!==0||(a[1]&32))throw Error("single zlib header");const wrapped=new Uint8Array(a.length+12);wrapped.set([31,139,8,0,0,0,0,0,0,255]);wrapped.set(a.subarray(2,a.length-4),10);const end=wrapped.length-8;for(let i=0;i<4;i++)wrapped[end+4+i]=(expected>>>(8*i))&255;const out=gunzip(wrapped,expected,false);let low=1,high=0;for(const x of out){low=(low+x)%65521;high=(high+low)%65521;}const actual=((high<<16)|low)>>>0,at=a.length-4,stored=((a[at]<<24)|(a[at+1]<<16)|(a[at+2]<<8)|a[at+3])>>>0;if(actual!==stored)throw Error("zlib complete Adler32");return out;}
 return{base64,encode64,gunzip,unzlib,utf8,json,crc};
})();

function verifyCompleteQueryDetails(inputs, bytes, codec) {
 const need=(value,message)=>{if(!value)throw Error(message);};
 const pin=x=>({bytes:x.bytes,sha256:x.sha256});
 const same=(a,b)=>{
  if(typeof a!==typeof b)return false;
  if(a===null||b===null||typeof a!=="object")return a===b;
  if(Array.isArray(a)!==Array.isArray(b))return false;
  const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();
  return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));
 };
 let exactLargeIntegers=0;
 const detail=JSON.parse(inputs.detail,(key,value,context)=>{
  if(typeof value==="number"){
   need(context&&typeof context.source==="string","lossless JSON number source support");
   need(/^-?(0|[1-9][0-9]*)$/.test(context.source),"integer-only model detail");
   if(!Number.isSafeInteger(value)){exactLargeIntegers++;return BigInt(context.source);}
  }
  return value;
 });
 const quote=s=>JSON.stringify(s).replace(/[\u0080-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));
 const encode=(v,level=0)=>{
  if(v===null)return"null";
  if(typeof v==="bigint")return v.toString();
  if(typeof v==="number"){need(Number.isSafeInteger(v),"exact ordinary integer");return String(v);}
  if(typeof v==="boolean")return v?"true":"false";
  if(typeof v==="string")return quote(v);
  const array=Array.isArray(v),keys=array?v.map((_,i)=>i):Object.keys(v).sort();
  if(!keys.length)return array?"[]":"{}";
  const pad="  ".repeat(level+1),tail="  ".repeat(level);
  return(array?"[":"{")+"\n"+keys.map(k=>pad+(array?"":quote(k)+": ")+encode(v[k],level+1)).join(",\n")+"\n"+tail+(array?"]":"}");
 };
 need(encode(detail)+"\n"===inputs.detail,"all original detail bytes including every integer preserved");
 const report=JSON.parse(inputs.report),request=JSON.parse(inputs.request),observed=JSON.parse(inputs.observed);
 const graph=JSON.parse(inputs.graph),proof=JSON.parse(inputs.factoryProof);
 const envelope=JSON.parse(inputs.envelope);
 need(same(bytes.pin(inputs.detail),envelope.decoded),"entire decoded detail identity");
 need(report.status==="PASS_MODEL_ONLY"&&observed.actual_exit_code===0&&observed.error===null,"actual original model completed");
 need(!report.compiled&&!report.native_executed&&report.source_qualification===null&&report.full3043_qualification===null,"actual model-only scope");
 need(observed.full_SOURCE_admission===null&&observed.original32_qualification===null&&observed.native_qualification===null,"observed scope");
 need(same(report.source_custody,detail.source_custody),"whole reported source custody");
 need(same(detail.source_custody.complete_runtime,pin(request.runtime)),"full derived baseline runtime");
 const target="native_f32_graph_external_owner_r46_v1";
 const closure=detail.source_custody.complete_static_call_closure;
 need(Object.keys(graph).length===395&&same(Object.keys(graph).sort(),Object.keys(closure).sort()),"all395 actual closure names");
 for(const name of Object.keys(graph))need(same(closure[name],name===target?pin(request.before):graph[name].body),"entire current closure body "+name);
 need(same(graph,proof.complete_current_closure),"whole separate graph and factory proof");
 need(same(detail.source_custody.full_target_before,pin(request.before))&&same(detail.source_custody.full_target_after,pin(request.after)),"both complete target endpoints");
 need(detail.source_custody.twelve_step_forward_and_reverse&&detail.source_custody.new_function_count===0&&detail.source_custody.new_declared_import_count===0,"exact target derivation scope");
 const inputRows={};
 const addRows=v=>{
  if(!v||typeof v!=="object")return;
  if(typeof v.path==="string"&&Number.isSafeInteger(v.bytes)&&typeof v.sha256==="string"){
   need(!inputRows[v.path]||same(inputRows[v.path],pin(v)),"consistent complete input path");
   inputRows[v.path]=pin(v);
  }
  for(const child of Object.values(v))addRows(child);
 };
 addRows(request);addRows(observed.request);
 need(same(inputRows,report.inputs)&&report.all_inputs_unchanged===true,"all actual original input identities");
 const compare=(left,right,label)=>{
  for(const field of["outcome","state","audit_rows","complete_descriptor_trace"])
   need(same(left[field],right[field]),label+" complete "+field);
 };
 const cases=detail.whole_function_cases,byName=new Map(),decodedInputs=new Map();
 need(cases.length===67&&report.full_function_cases===67,"all67 complete cases");
 for(const row of cases){
  need(!byName.has(row.name),"unique original case");byName.set(row.name,row);
  need(row.all_owner_bytes_equal===true&&row.identical_first_trap_or_return===true,"original complete comparisons "+row.name);
  compare(row.original,row.candidate,row.name);
  const trace=bytes.pin(encode(row.complete_descriptor_read_sequence)+"\n");
  need(same(trace,row.original.complete_descriptor_trace),"complete exact descriptor sequence "+row.name);
  need(row.complete_descriptor_read_sequence.length===row.original.descriptors_visited,"descriptor sequence count "+row.name);
  const source=row.complete_input,key=source.stored_prefix.sha256;
  if(!decodedInputs.has(key)){
   const packed=codec.base64(source.stored_prefix_zlib_base64);
   const unpacked=codec.unzlib(packed,source.stored_prefix.bytes);
   need(same(bytes.pin(unpacked),source.stored_prefix),"entire original Owner input prefix "+row.name);
   decodedInputs.set(key,source.stored_prefix);
  } else need(same(decodedInputs.get(key),source.stored_prefix),"one full input prefix identity");
 }
 const upper=byName.get("complete-scan-65536");
 need(upper&&upper.complete_descriptor_read_sequence.length===65535&&upper.complete_descriptor_read_sequence.every((r,i)=>r[0]===i+1),"all65535 ordered descriptors without omission");
 const tails=detail.all_256_page_tail_continuations;
 need(tails.length===256&&report.page_tail_continuations===256,"all256 original continuation tails");
 tails.forEach((row,i)=>{
  need(row.boundary===(i+1)*256&&row.next_page_bytes_read===0&&row.full_state_equal===true,"exact page tail");
  compare(row.original,row.candidate,"page tail "+row.boundary);
  need(same(row.original.outcome,{kind:"returned",values:[1]})&&row.original.descriptors_visited===0&&row.candidate.descriptors_visited===0,"complete original terminal tail");
 });
 const calibration=detail.helper_calibration;
 need(calibration.readers.length===822&&calibration.reader_comparisons===822&&report.byte_reader_comparisons===822,"all822 actual reader calibrations");
 need(calibration.readers.every(r=>r.full_ssa_equals_summary===true),"all reader summary comparisons");
 need(calibration.dptr.length===117&&calibration.dptr_comparisons===117&&report.original_inline_dptr_comparisons===117,"all117 complete original dptr calibrations");
 need(same(bytes.pin(calibration.original_inline_fragment.source),pin(calibration.original_inline_fragment)),"whole original inline fragment");
 need(detail.whole_entry_without_word_summaries.length===4,"all four full entry calibrations");
 for(const r of detail.whole_entry_without_word_summaries)compare(r.full_ssa,r.summarized,"entry calibration "+r.name+" "+r.version);
 need(detail.arbitrary_u64_cursor_algebra.length===12&&detail.arbitrary_u64_cursor_algebra.every(r=>r.positions_compared===65535),"all twelve exact cursor controls");
 const mutants=detail.negative_mutants;
 need(mutants.length===6&&report.negative_mutants_detected===6,"all six semantic mutants");
 for(const m of mutants){
  need(same(bytes.pin(m.source),pin(m))&&m.detections.length>0,"complete parsed mutant and actual detection");
  for(const hit of m.detections){
   const original=byName.get(hit.case);need(original,"mutant complete original case");
   need(["outcome","state","audit_rows","complete_descriptor_trace"].some(k=>!same(original.original[k],hit.mutant[k])),"actual semantic mismatch "+m.name);
  }
 }
 return{
  schema:"heptatorch.current110.query147.root-complete-detail-review.v1",
  complete_decoded_bytes:bytes.pin(inputs.detail),
  original_detail_bytes_reconstructed_exactly:true,
  unsafe_integer_literals_preserved_exactly:exactLargeIntegers,
  original_cases:67,complete_descriptor_sequence:65535,page_tails:256,
  original_reader_calibrations:822,original_dptr_calibrations:117,
  complete_entry_calibrations:4,cursor_controls:12,semantic_mutants:6,
  full_source_closure_members:395,actual_original_inputs:Object.keys(inputRows).length,
  decoded_owner_prefixes:decodedInputs.size,
  decoded_owner_prefix_bytes:Array.from(decodedInputs.values()).reduce((n,r)=>n+r.bytes,0),
  all_original_owner_states_outcomes_audits_and_descriptor_records_equal:true,
  actual_model_observed:pin(observed.model_report),
  root_model_reexecuted:false,full_SOURCE_admission:null,
  original32_qualification:null,native_qualification:null
 };
}

const root=process.argv[2];
if(!root||process.argv.length!==3)throw Error("usage: node VERIFY_COMPLETE_MODEL_DETAILS.mjs <query147-package-directory>");
const read=name=>readFileSync(resolve(root,name),"utf8");
const envelopeRaw=read("actual/COMPLETE_MODEL_DETAILS.envelope.json");
const envelope=JSON.parse(envelopeRaw),packed=codec.base64(envelope.zlib_base64);
if(JSON.stringify(bytes.pin(packed))!==JSON.stringify(envelope.compressed))throw Error("complete compressed detail identity");
const detail=codec.utf8(codec.unzlib(packed,envelope.decoded.bytes));
const result=verifyCompleteQueryDetails({detail,report:read("actual/model/REPORT.json"),request:read("actual/REQUEST.json"),observed:read("actual/REPORT.json"),graph:read("prepared/CURRENT_QUERY395_GRAPH.json"),factoryProof:read("prepared/COMPLETE_FACTORY_PROOF.json"),envelope:envelopeRaw},bytes,codec);
process.stdout.write(JSON.stringify(result,null,2)+"\n");
