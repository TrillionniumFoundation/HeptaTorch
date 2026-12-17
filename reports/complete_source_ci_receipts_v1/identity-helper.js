(function(){
function makeIdentity(){
const fast=(function(){function digest(input){if(typeof input!=="string"&&!(input instanceof Uint8Array))throw Error("bytes or ASCII text required");const ascii=typeof input==="string",n=input.length,K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2],H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];const total=Math.ceil((n+9)/64)*64,bit=BigInt(n)*8n;function octet(at){if(at<n){const value=ascii?input.charCodeAt(at):input[at];if(ascii&&value>127)throw Error("ASCII diagnostic required");return value;}if(at===n)return 128;if(at>=total-8)return Number((bit>>BigInt((total-1-at)*8))&255n);return 0;}const ro=(x,k)=>(x>>>k)|(x<<(32-k)),w=new Array(64);for(let o=0;o<total;o+=64){for(let i=0;i<16;i++)w[i]=((octet(o+i*4)<<24)|(octet(o+i*4+1)<<16)|(octet(o+i*4+2)<<8)|octet(o+i*4+3))|0;for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2];w[i]=(w[i-16]+(ro(x,7)^ro(x,18)^(x>>>3))+w[i-7]+(ro(y,17)^ro(y,19)^(y>>>10)))|0;}let[a0,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(ro(e,6)^ro(e,11)^ro(e,25))+((e&f)^((~e)&g))+K[i]+w[i])|0,t2=((ro(a0,2)^ro(a0,13)^ro(a0,22))+((a0&b)^(a0&c)^(b&c)))|0;h=g;g=f;f=e;e=(d+t1)|0;d=c;c=b;b=a0;a0=(t1+t2)|0;}const vs=[a0,b,c,d,e,f,g,h];for(let i=0;i<8;i++)H[i]=(H[i]+vs[i])|0;}return H.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");}
function identity(input){return{bytes:input.length,sha256:digest(input)};}
return {digest,identity};})(); function identity(s){if(typeof s!=="string")return fast.identity(s);if(!/[^\x00-\x7f]/.test(s))return fast.identity(s);const b=unescape(encodeURIComponent(s)),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return fast.identity(a);} return {identity};
}
function gitBlobSHA1(text) {
  const bytes=[];
  for(let i=0;i<text.length;i++){
    let cp=text.charCodeAt(i);
    if(cp>=0xd800&&cp<=0xdbff){const low=text.charCodeAt(++i);if(!(low>=0xdc00&&low<=0xdfff))throw Error("unpaired UTF-16 high surrogate");cp=0x10000+((cp-0xd800)<<10)+(low-0xdc00);}
    else if(cp>=0xdc00&&cp<=0xdfff)throw Error("unpaired UTF-16 low surrogate");
    if(cp<128)bytes.push(cp);else if(cp<2048)bytes.push(192|(cp>>>6),128|(cp&63));else if(cp<65536)bytes.push(224|(cp>>>12),128|((cp>>>6)&63),128|(cp&63));else bytes.push(240|(cp>>>18),128|((cp>>>12)&63),128|((cp>>>6)&63),128|(cp&63));
  }
  const header="blob "+bytes.length+"\0",data=[];
  for(let i=0;i<header.length;i++)data.push(header.charCodeAt(i));for(const b of bytes)data.push(b);
  const bitlength=BigInt(data.length)*8n;data.push(128);while(data.length%64!==56)data.push(0);
  for(let i=7;i>=0;i--)data.push(Number((bitlength>>BigInt(8*i))&255n));
  let h0=0x67452301,h1=0xefcdab89,h2=0x98badcfe,h3=0x10325476,h4=0xc3d2e1f0;
  const rol=(x,n)=>(x<<n)|(x>>>(32-n));const w=new Int32Array(80);
  for(let o=0;o<data.length;o+=64){
    for(let j=0;j<16;j++)w[j]=(data[o+4*j]<<24)|(data[o+4*j+1]<<16)|(data[o+4*j+2]<<8)|data[o+4*j+3];
    for(let j=16;j<80;j++)w[j]=rol(w[j-3]^w[j-8]^w[j-14]^w[j-16],1);
    let a=h0,b=h1,c=h2,d=h3,e=h4;
    for(let j=0;j<80;j++){let f,k;if(j<20){f=(b&c)|(~b&d);k=0x5a827999;}else if(j<40){f=b^c^d;k=0x6ed9eba1;}else if(j<60){f=(b&c)|(b&d)|(c&d);k=0x8f1bbcdc;}else{f=b^c^d;k=0xca62c1d6;}const t=(rol(a,5)+f+e+k+w[j])|0;e=d;d=c;c=rol(b,30);b=a;a=t;}
    h0=(h0+a)|0;h1=(h1+b)|0;h2=(h2+c)|0;h3=(h3+d)|0;h4=(h4+e)|0;
  }
  return [h0,h1,h2,h3,h4].map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");
}
function reviewFiniteInputs(input, identity) {
  const need=(value,message)=>{if(!value)throw Error(message);};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const source=input.source;
  const header="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
  need(source.startsWith(header),"exact frozen source envelope");
  const bodies={};let cursor=header.length;
  for(const m of source.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)){
    need(m.index===cursor&&!Object.hasOwn(bodies,m[1]),"whole source consumed and unique functions");
    bodies[m[1]]=m[0];cursor=m.index+m[0].length;
  }
  need(cursor===source.length&&Object.keys(bodies).length===2877,"exact complete2877 source");
  need(same(identity(source),{bytes:9367458,sha256:"fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab"}),"whole fbf4 identity");
  const d=input.delta3204;
  need(d.modified.length===15&&d.new.length===76&&d.untouched===3113,"complete3204 delta population");
  const comparison=d.modified.map(row=>{
    const ours=Object.hasOwn(bodies,row.name)?identity(bodies[row.name]):null;
    return {name:row.name,ours,parent3204:row.original,current3204:row.current,
      relation:ours===null?"absent":same(ours,row.original)?"same_as_exact3128_parent":"diverged"};
  });
  const newNames=d.new.map(r=>r.name);
  need(new Set(newNames).size===76,"unique new3204 names");
  const newPresent=newNames.filter(n=>Object.hasOwn(bodies,n));
  need(newPresent.length===0,"all76 new3204 functions absent from frozen2877");
  const rawOriginals=[];
  function collect(x,path){
    if(typeof x==="string"&&/^fn \w+\(/.test(x)&&/end\n$/.test(x))rawOriginals.push({path,name:x.match(/^fn (\w+)\(/)[1],identity:identity(x),raw:x});
    else if(Array.isArray(x))x.forEach((v,i)=>collect(v,path+"["+i+"]"));
    else if(x&&typeof x==="object")for(const[k,v]of Object.entries(x))collect(v,path+"."+k);
  }
  collect(input.admission3204,"source_admission");
  const completeParents=d.modified.map(r=>{
    const hits=rawOriginals.filter(x=>x.name===r.name&&same(x.identity,r.original));
    need(hits.length>0,"complete original3128 body bound for "+r.name);
    return {name:r.name,identity:r.original,complete_source_paths:hits.map(x=>x.path)};
  });
  const targets=["f64sgd2971_value","f64sgd2971_step","f64savedfix_accumulate",
    "f64savedfix_accumulate_body","f64savedfix_retained_sum","f64inplacead_previous_f64ad_accumulate"];
  const targetedPresence=targets.map(name=>({name,present:Object.hasOwn(bodies,name)}));
  const report=input.nan;
  need(report.records.length===16,"all16 raw SGD mismatch records");
  const readWords=hex=>{
    need(typeof hex==="string"&&/^[0-9a-f]*$/.test(hex)&&hex.length%16===0,"canonical complete raw u64 hex");
    const words=[];for(let i=0;i<hex.length;i+=16){let v=0n;for(let j=0;j<8;j++)v|=BigInt("0x"+hex.slice(i+2*j,i+2*j+2))<<BigInt(8*j);words.push(v);}return words;
  };
  const hexWord=x=>x.toString(16).padStart(16,"0");
  let words=0,nan=0,nonNan=0,mismatch=0;
  const derived=[];
  for(const r of report.records){
    const raw=r.original_raw_fields;
    need(raw.case===r.case&&raw.id===r.id&&raw.lr_word===r.lr_word,"case and exact raw record join");
    const p=readWords(raw.parameter_before_hex),g=readWords(raw.gradient_before_hex);
    const actual=readWords(raw.actual_after_hex),wanted=readWords(raw.wanted_after_hex);
    need([g.length,actual.length,wanted.length,r.words.length].every(n=>n===p.length),"all complete actual word vectors equal length");
    need(same(raw.all_mismatch_fields,r.whole_actual_expected_fields),"whole preserved raw mismatch envelope");
    const act=r.whole_actual_expected_fields.actual,exp=r.whole_actual_expected_fields.expected;
    need(act.logical.hex===raw.actual_after_hex&&act.storage.hex===raw.actual_after_hex&&exp.logical.hex===raw.wanted_after_hex&&exp.storage.hex===raw.wanted_after_hex,"raw logical and storage bytes match entire actual records");
    const metadata=x=>Object.fromEntries(Object.entries(x).filter(([k])=>k!=="logical"&&k!=="storage"));
    need(same(metadata(act),metadata(exp)),"all actual non-byte public metadata equal");
    const row=[];
    for(let i=0;i<p.length;i++){
      const isNaN=(g[i]&0x7fffffffffffffffn)>0x7ff0000000000000n;
      const quiet=g[i]|0x0008000000000000n;
      const equal=actual[i]===wanted[i];
      const derivedWord={index:i,parameter_before:hexWord(p[i]),gradient_before:hexWord(g[i]),native_parameter_after:hexWord(actual[i]),Torch_parameter_after:hexWord(wanted[i]),gradient_is_NaN:isNaN,quiet_gradient:hexWord(quiet),actual_equals_wanted:equal};
      need(same(derivedWord,r.words[i]),"every raw word derivation equals preserved diagnostic row");
      if(isNaN){nan++;need(wanted[i]===quiet&&!equal,"actual Torch NaN sign/payload quieting and old mismatch");}
      else{nonNan++;need(equal,"all non-NaN original native words already equal");}
      words++;if(!equal)mismatch++;row.push(derivedWord);
    }
    derived.push({case:r.case,id:r.id,word_count:row.length,whole_metadata_equal:true,words:row});
  }
  need(words===96&&nan===72&&nonNan===24&&mismatch===72,"exact complete16 actual raw finite census");
  return {schema:"heptatorch.current-main.saved-scope.finite-review.v1",
    status:"PASS_SOURCE_IDENTITIES_AND_PRESERVED_RAW_WORD_REVIEW",
    source:identity(source),functions:2877,comparison3204:comparison,
    counts:{same:comparison.filter(r=>r.relation==="same_as_exact3128_parent").length,diverged:comparison.filter(r=>r.relation==="diverged").length,absent:comparison.filter(r=>r.relation==="absent").length,new3204:76,new3204_present:newPresent.length},
    complete_parent_bodies:completeParents,targeted_function_presence:targetedPresence,
    raw_nan:{cases:16,words,nan,nonNan,mismatch,whole_metadata_equal:true,complete_derived_records:derived},
    execution:{new_HIA_interpretation:false,Python:false,native:false,Torch:false,archive_opened:false},
    qualification_transfer:false};
}
return Object.freeze({identity:makeIdentity().identity,gitBlobSHA1,reviewFiniteInputs});
})()
