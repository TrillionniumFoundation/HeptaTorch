
function verifyCompleteMean12Capsule(raw, onMember) {
  const C = (() => {
"use strict";
const need=(x,m)=>{if(!x)throw Error(m)};
function bytes(s){const a=[];for(const c of s){const x=c.codePointAt(0);if(x<128)a.push(x);else if(x<2048)a.push(192|(x>>6),128|(x&63));else if(x<65536)a.push(224|(x>>12),128|((x>>6)&63),128|(x&63));else a.push(240|(x>>18),128|((x>>12)&63),128|((x>>6)&63),128|(x&63));}return new Uint8Array(a)}
function string(b){let a=[],out="";for(let i=0;i<b.length;){let v=b[i++],n=0,min=0;if(v>=240){need(v<245,"UTF8 lead");v&=7;n=3;min=65536}else if(v>=224){v&=15;n=2;min=2048}else if(v>=192){v&=31;n=1;min=128}else need(v<128,"UTF8 lead");for(let j=0;j<n;j++){need(i<b.length&&(b[i]&192)===128,"UTF8 continuation");v=(v<<6)|(b[i++]&63)}need(v>=min&&v<=0x10ffff&&!(v>=0xd800&&v<=0xdfff),"UTF8 scalar");if(v<=65535)a.push(v);else{v-=65536;a.push(0xd800|(v>>10),0xdc00|(v&1023))}if(a.length>=8192){out+=String.fromCharCode(...a);a=[]}}return out+String.fromCharCode(...a)}
function concat(a,b){const o=new Uint8Array(a.length+b.length);o.set(a);o.set(b,a.length);return o}
function padded(b){const n=(Math.ceil((b.length+9)/64))*64,o=new Uint8Array(n);o.set(b);o[b.length]=128;const v=new DataView(o.buffer);v.setUint32(n-8,Math.floor(b.length/0x20000000));v.setUint32(n-4,(b.length*8)>>>0);return o}
const rol=(a,n)=>(a<<n)|(a>>>(32-n)),ror=(a,n)=>(a>>>n)|(a<<(32-n)),hex=a=>Array.from(a,x=>(x>>>0).toString(16).padStart(8,"0")).join("");
function sha1(b){const p=padded(b),v=new DataView(p.buffer),w=new Int32Array(80),h=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0];for(let o=0;o<p.length;o+=64){for(let i=0;i<16;i++)w[i]=v.getInt32(o+4*i);for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);let[a,b,c,d,e]=h;for(let i=0;i<80;i++){let f,k;if(i<20){f=(b&c)|(~b&d);k=0x5a827999}else if(i<40){f=b^c^d;k=0x6ed9eba1}else if(i<60){f=(b&c)|(b&d)|(c&d);k=0x8f1bbcdc}else{f=b^c^d;k=0xca62c1d6}const t=(rol(a,5)+f+e+k+w[i])|0;e=d;d=c;c=rol(b,30);b=a;a=t}const q=[a,b,c,d,e];for(let i=0;i<5;i++)h[i]=(h[i]+q[i])|0}return hex(h)}
const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
function sha256(b){const p=padded(b),v=new DataView(p.buffer),w=new Int32Array(64),h=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];for(let o=0;o<p.length;o+=64){for(let i=0;i<16;i++)w[i]=v.getInt32(o+4*i);for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2];w[i]=(w[i-16]+(ror(x,7)^ror(x,18)^(x>>>3))+w[i-7]+(ror(y,17)^ror(y,19)^(y>>>10)))|0}let[a,b,c,d,e,f,g,t]=h;for(let i=0;i<64;i++){const u=(t+(ror(e,6)^ror(e,11)^ror(e,25))+((e&f)^(~e&g))+K[i]+w[i])|0,z=((ror(a,2)^ror(a,13)^ror(a,22))+((a&b)^(a&c)^(b&c)))|0;t=g;g=f;f=e;e=(d+u)|0;d=c;c=b;b=a;a=(u+z)|0}const q=[a,b,c,d,e,f,g,t];for(let i=0;i<8;i++)h[i]=(h[i]+q[i])|0}return hex(h)}
function pin(b){return{bytes:b.length,sha256:sha256(b),git_blob_sha:sha1(concat(bytes("blob "+b.length+"\0"),b))}}
const CRC=new Uint32Array(256);for(let i=0;i<256;i++){let c=i;for(let j=0;j<8;j++)c=(c>>>1)^((c&1)?0xedb88320:0);CRC[i]=c>>>0}
function crc(b){let c=0xffffffff;for(const v of b)c=CRC[(c^v)&255]^(c>>>8);return(c^0xffffffff)>>>0}
const ABC="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
function b64(s){need(typeof s==="string"&&s.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"base64 syntax");const size=s.length*3/4-(s.endsWith("==")?2:s.endsWith("=")?1:0),o=new Uint8Array(size);let at=0;for(let i=0;i<s.length;i+=4){const a=ABC.indexOf(s[i]),b=ABC.indexOf(s[i+1]),c=s[i+2]==="="?0:ABC.indexOf(s[i+2]),d=s[i+3]==="="?0:ABC.indexOf(s[i+3]);if(at<size)o[at++]=(a<<2)|(b>>4);if(at<size)o[at++]=((b&15)<<4)|(c>>2);if(at<size)o[at++]=((c&3)<<6)|d;if(s[i+2]==="=")need((b&15)===0,"base64 final bits");else if(s[i+3]==="=")need((c&3)===0,"base64 final bits")}return o}
function huffman(lens){const cnt=new Uint32Array(16),next=new Uint32Array(16),maps=Array.from({length:16},()=>new Map());for(const l of lens){need(l>=0&&l<=15,"code length");if(l)cnt[l]++}let c=0;for(let bits=1;bits<=15;bits++){c=(c+cnt[bits-1])<<1;need(c+cnt[bits]<=1<<bits,"oversubscribed Huffman");next[bits]=c}for(let i=0;i<lens.length;i++){const l=lens[i];if(l)maps[l].set(next[l]++,i)}return maps}
const LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],LE=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],DB=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],DE=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
function inflate(b,size){need(Number.isSafeInteger(size)&&size>=0&&size<=32*1024*1024,"bounded complete member");let bit=0,at=0,final=0;const out=new Uint8Array(size);function bits(n){need(bit+n<=b.length*8,"DEFLATE bit EOF");let v=0;for(let i=0;i<n;i++,bit++)v|=((b[bit>>3]>>(bit&7))&1)<<i;return v}function sym(t){let c=0;for(let i=1;i<16;i++){c=(c<<1)|bits(1);if(t[i].has(c))return t[i].get(c)}throw Error("invalid Huffman symbol")}while(!final){final=bits(1);const type=bits(2);if(type===0){bit=(bit+7)&~7;const n=bits(16),nn=bits(16);need((n^nn)===65535&&at+n<=size,"stored block size");for(let i=0;i<n;i++)out[at++]=bits(8);continue}need(type!==3,"reserved block");let lt,dt;if(type===1){const l=new Array(288);for(let i=0;i<288;i++)l[i]=i<144?8:i<256?9:i<280?7:8;lt=huffman(l);dt=huffman(new Array(32).fill(5))}else{const nl=bits(5)+257,nd=bits(5)+1,nc=bits(4)+4;const ord=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];need(nl<=286&&nd<=32,"dynamic alphabet");const cl=new Array(19).fill(0);for(let i=0;i<nc;i++)cl[ord[i]]=bits(3);const ct=huffman(cl),lengths=[];while(lengths.length<nl+nd){const v=sym(ct);if(v<16)lengths.push(v);else{let count,value;if(v===16){need(lengths.length>0,"repeat previous");count=bits(2)+3;value=lengths[lengths.length-1]}else if(v===17){count=bits(3)+3;value=0}else{need(v===18,"code repeat");count=bits(7)+11;value=0}need(lengths.length+count<=nl+nd,"repeat range");for(let i=0;i<count;i++)lengths.push(value)}}need(lengths[256]>0,"end marker code");lt=huffman(lengths.slice(0,nl));dt=huffman(lengths.slice(nl))}while(true){const v=sym(lt);if(v===256)break;if(v<256){need(at<size,"literal bound");out[at++]=v}else{need(v>=257&&v<=285,"reserved length");const i=v-257,n=LB[i]+bits(LE[i]),d=sym(dt);need(d<30,"reserved distance");const distance=DB[d]+bits(DE[d]);need(distance>0&&distance<=at&&at+n<=size,"backreference bound");for(let j=0;j<n;j++){out[at]=out[at-distance];at++}}}}need(at===size&&Math.ceil(bit/8)===b.length,"complete DEFLATE EOF");return{bytes:out,consumed_bits:bit}}
function zip(carrier,index,onmember){const v=new DataView(carrier.buffer,carrier.byteOffset,carrier.byteLength),u16=o=>v.getUint16(o,true),u32=o=>v.getUint32(o,true),end=carrier.length-22;need(end>=0&&u32(end)===0x06054b50&&u16(end+4)===0&&u16(end+6)===0&&u16(end+20)===0,"whole ZIP EOCD");const n=u16(end+10),cs=u32(end+12),co=u32(end+16);need(n===index.ZIP_members&&u16(end+8)===n&&co+cs===end,"complete central span");let cp=co,lp=0,expanded=0;const records=[],names=new Set();for(let i=0;i<n;i++){need(cp+46<=end&&u32(cp)===0x02014b50,"central record");const flag=u16(cp+8),method=u16(cp+10),crc32=u32(cp+16),compressed=u32(cp+20),size=u32(cp+24),nl=u16(cp+28),el=u16(cp+30),cl=u16(cp+32),mode=u32(cp+38)>>>16,lo=u32(cp+42);need(flag===0&&(method===0||method===8)&&u16(cp+34)===0,"original ZIP method/flags");need(cp+46+nl+el+cl<=end,"central name span");const name=string(carrier.slice(cp+46,cp+46+nl));need(!names.has(name)&&name!==""&&!name.startsWith("/")&&!name.split("/").includes("..")&&!name.includes("\\")&&!name.endsWith("/"),"safe unique ZIP name");names.add(name);need(lo===lp&&lo+30<=co&&u32(lo)===0x04034b50&&u16(lo+6)===flag&&u16(lo+8)===method&&u32(lo+14)===crc32&&u32(lo+18)===compressed&&u32(lo+22)===size,"whole local header");const ln=u16(lo+26),le=u16(lo+28),bs=lo+30+ln+le,be=bs+compressed;need(string(carrier.slice(lo+30,lo+30+ln))===name&&be<=co,"whole local filename/body");const packed=carrier.slice(bs,be),r=method===8?inflate(packed,size):{bytes:packed,consumed_bits:packed.length*8};need(r.bytes.length===size&&crc(r.bytes)===crc32,"complete CRC/body");const p=pin(r.bytes);records.push({path:name,content:p,CRC32:crc32.toString(16).padStart(8,"0"),mode,compressed_bytes:compressed,raw_DEFLATE_EOF:true});if(onmember)onmember(name,r.bytes,records[records.length-1]);expanded+=size;lp=be;cp+=46+nl+el+cl}need(lp===co&&cp===end&&expanded===index.expanded_bytes,"all local/central EOF and expanded bytes");return records}
need(sha1(bytes("abc"))==="a9993e364706816aba3e25717850c26c9cd0d89d","SHA1 abc");need(sha256(bytes("abc"))==="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad","SHA256 abc");need(crc(bytes("123456789"))===0xcbf43926,"CRC32 fixture");need(string(bytes("测试x😀"))==="测试x😀","UTF8 roundtrip");
return{bytes,string,sha1,sha256,pin,crc,b64,inflate,zip,need};
})();
  const need=C.need;
  function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256&&a.git_blob_sha===b.git_blob_sha;}
  const capsulePin={bytes:564829,sha256:"4c81ab252301911e7301c1a04ec2c83e5f9ee206f1d2a0dbe00a668db1d5dc6c",git_blob_sha:"3f6a23d7dd9217663aa5a7ca41c07d81ddf69da6"};
  need(same(C.pin(C.bytes(raw)),capsulePin),"complete original capsule pin");
  const cap=JSON.parse(raw);
  need(cap.schema==="heptatorch.f32-rankn-mean.actual-native12.complete-capsule.v1"&&cap.original_application_job==="1a2d757d7e4-2493-2a35","original identity");
  need(cap.encoding==="base64"&&cap.ZIP_members===108&&cap.expanded_bytes===3697601,"exact archive population");
  const zip=C.b64(cap.data_base64);
  need(same(C.pin(zip),cap.archive),"complete original ZIP pin");
  const expected=new Map(cap.members.map(x=>[x.path,x]));
  need(expected.size===108&&cap.members.length===108,"unique complete manifest");
  const data=new Map(),pins=new Map();
  const rows=C.zip(zip,cap,(name,bytes,row)=>{
    need(name!==""&&!name.startsWith("/")&&!name.includes("\\")&&!name.includes("\0")&&!name.split("/").some(x=>x===""||x==="."||x===".."),"safe relative file name");
    need(!data.has(name),"unique ZIP member");
    const x=expected.get(name);
    need(x&&same(x.content,row.content)&&x.CRC32===row.CRC32&&x.mode===(row.mode&4095),"complete member bytes CRC and mode");
    need((row.mode&61440)===32768,"regular file only");
    data.set(name,bytes);pins.set(name,row.content);
  });
  need(rows.length===108&&data.size===108,"full ZIP EOF");
  const parse=n=>JSON.parse(C.string(data.get(n)));
  const manifest=parse("CAPTURE_MANIFEST.json");
  need(manifest.native_or_reference_reexecuted===false&&manifest.all_files.length===106,"capture scope and no replay");
  const originals=new Set();
  for(const x of manifest.all_files){
    need(!originals.has(x.path)&&pins.has(x.path)&&same(x.content,pins.get(x.path)),"all106 original bytes");
    need(expected.get(x.path).mode===x.mode,"original mode");
    need(Array.isArray(x.physical_version_decimal)&&x.physical_version_decimal.length===7&&x.physical_version_decimal.every(s=>typeof s==="string"&&/^\d+$/.test(s)),"exact integer physical tokens");
    originals.add(x.path);
  }
  need([...data.keys()].every(n=>originals.has(n)||n==="CAPTURE_MANIFEST.json"||n==="INDEPENDENT_COMPARISON.json"),"no extra member");
  const comparison=parse("INDEPENDENT_COMPARISON.json");
  need(comparison.status==="PASS_ALL36_TYPED_STAGES_AND_FULL12_ORIGINAL_WIRE"&&comparison.native_or_reference_executed===false,"independent original comparison");
  need(comparison.cases===12&&comparison.stages===36&&comparison.frames===1140&&comparison.actual_means===24&&comparison.actual_public53===36,"actual finite cohort");
  for(const [k,n] of [["native_report","actual-native12-v1/result/REPORT.json"],["native_terminal","actual-native12-v1/process/TERMINAL.json"],["fixed_reference","basis/REFERENCE_REPORT.json"],["request","REQUEST_MEAN12_NATIVE.v1.json"]])need(same(comparison[k],pins.get(n)),"comparison exact input "+k);
  need(comparison.checks.length===36&&comparison.wire.length===12,"complete comparison observations");
  const stages=new Set();
  for(const x of comparison.checks){
    need(Number.isInteger(x.case)&&x.case>=0&&x.case<12&&Number.isInteger(x.stage)&&x.stage>=0&&x.stage<3,"stage domain");
    need(!stages.has(x.case+":"+x.stage)&&x.differences.length===0&&same(x.actual,x.reference),"all36 exact typed stage result");
    stages.add(x.case+":"+x.stage);
  }
  const wireCases=new Set();let frames=0,means=0,audits=0;
  for(const w of comparison.wire){
    need(Number.isInteger(w.case)&&w.case>=0&&w.case<12&&!wireCases.has(w.case),"unique wire case");
    wireCases.add(w.case);const p="actual-native12-v1/result/case-"+String(w.case).padStart(2,"0")+"/";
    for(const [k,n]of [["events","frames.jsonl"],["requests","requests.frames.bin"],["responses","responses.frames.bin"]])need(same(w[k],pins.get(p+n)),"complete wire bound "+k);
    need(w.frames===w.commands&&w.means.length===2&&w.public53.length===3,"two means and three audits");
    need(pins.get(p+"stderr.bin").bytes===0&&pins.get(p+"stdout-after-responses.bin").bytes===0,"actual stream EOF");
    frames+=w.frames;means+=w.means.length;audits+=w.public53.length;
  }
  need(frames===1140&&means===24&&audits===36,"complete original wire census");
  const terminal=parse("actual-native12-v1/process/TERMINAL.json");
  need(terminal.exit_code===0&&terminal.stdout_EOF===true&&terminal.stderr_EOF===true&&terminal.cleanup_complete===true&&terminal.retry_count===0&&terminal.timed_out===false,"original terminal success without retry");
  need(terminal.completed_cases===12&&terminal.passed_cases===12&&terminal.completed_stages===36&&terminal.protocol_pass===true,"original complete cohort");
  need(terminal.aggregate_cgroup_qualification===false&&terminal.full_Owner_qualification===false,"preserve original qualification fields");
  need(comparison.original_limits.CPU_seconds===90&&comparison.original_limits.alarm_seconds===120&&comparison.original_limits.outer_seconds===150&&comparison.original_limits.AS_bytes===2147483648&&comparison.original_limits.nice===19&&comparison.original_limits.aggregate_cgroup_enforced===false,"original unchanged budget and service scope");
  if(onMember!==undefined){need(typeof onMember==="function","callback type");for(const row of rows)onMember(row.path,data.get(row.path),row.mode&4095);}
  return {schema:"heptatorch.mean12.complete-capsule-independent-readback.v1",status:"PASS_COMPLETE108_ORIGINAL_BYTES_AND_RECORDED_COMPARISON_JOIN",capsule:capsulePin,archive:cap.archive,ZIP_members:rows.length,original_files:106,expanded_bytes:cap.expanded_bytes,all_local_central_EOCD_and_DEFLATE_EOF:true,all_CRC_SHA256_GitSHA_modes:true,all_original_physical_integer_tokens_preserved:true,original_application_job:cap.original_application_job,cases:12,stages:36,frames:frames,actual_means:means,actual_public53:audits,original_qualifications:{aggregate_cgroup_qualification:false,full_Owner_qualification:false},native_or_Torch_or_VM_execution:false,members:rows};
}
if(typeof module!=="undefined"&&module.exports)module.exports=verifyCompleteMean12Capsule;
verifyCompleteMean12Capsule;
