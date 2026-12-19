function verifyCompleteCold(gzipBase64,manifestText){
 const U=(function binaryUtils(){
 const ABC="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 function utf8(s){const t=unescape(encodeURIComponent(s)),a=new Uint8Array(t.length);for(let i=0;i<t.length;i++)a[i]=t.charCodeAt(i);return a;}
 function unutf8(a){let s="";for(let i=0;i<a.length;i+=8192)s+=String.fromCharCode(...a.slice(i,i+8192));return decodeURIComponent(escape(s));}
 function b64encode(a){let r="";for(let i=0;i<a.length;i+=3){let x=(a[i]<<16)|((a[i+1]||0)<<8)|(a[i+2]||0);r+=ABC[x>>>18]+ABC[(x>>>12)&63]+(i+1<a.length?ABC[(x>>>6)&63]:"=")+(i+2<a.length?ABC[x&63]:"=");}return r;}
 function b64decode(s){s=s.replace(/\s/g,"");if(s.length%4||!/^[A-Za-z0-9+/]*={0,2}$/.test(s))throw Error("invalid base64");const n=s.length/4*3-(s.endsWith("==")?2:s.endsWith("=")?1:0),r=new Uint8Array(n);let p=0;for(let i=0;i<s.length;i+=4){const x=(ABC.indexOf(s[i])<<18)|(ABC.indexOf(s[i+1])<<12)|((s[i+2]==="="?0:ABC.indexOf(s[i+2]))<<6)|(s[i+3]==="="?0:ABC.indexOf(s[i+3]));if(p<n)r[p++]=x>>>16;if(p<n)r[p++]=x>>>8;if(p<n)r[p++]=x;}return r;}
 function bytes(x){return typeof x==="string"?utf8(x):x;}
 function pad(x){const a=bytes(x),l=Math.ceil((a.length+9)/64)*64,r=new Uint8Array(l);r.set(a);r[a.length]=128;const d=new DataView(r.buffer);d.setUint32(l-8,Math.floor(a.length/0x20000000));d.setUint32(l-4,(a.length*8)>>>0);return r;}
 function hx(a){return Array.from(a,x=>(x>>>0).toString(16).padStart(8,"0")).join("");}
 function sha256(x){
 const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
 const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],p=pad(x),d=new DataView(p.buffer),w=new Int32Array(64),r=(a,n)=>(a>>>n)|(a<<(32-n));
 for(let off=0;off<p.length;off+=64){for(let i=0;i<16;i++)w[i]=d.getInt32(off+i*4);for(let i=16;i<64;i++){const a=w[i-15],b=w[i-2];w[i]=(w[i-16]+(r(a,7)^r(a,18)^(a>>>3))+w[i-7]+(r(b,17)^r(b,19)^(b>>>10)))|0;}
 let[a,b,c,e,f,g,h,j]=H;for(let i=0;i<64;i++){const t1=(j+(r(f,6)^r(f,11)^r(f,25))+((f&g)^(~f&h))+K[i]+w[i])|0,t2=((r(a,2)^r(a,13)^r(a,22))+((a&b)^(a&c)^(b&c)))|0;j=h;h=g;g=f;f=(e+t1)|0;e=c;c=b;b=a;a=(t1+t2)|0;}[a,b,c,e,f,g,h,j].forEach((v,i)=>H[i]=(H[i]+v)|0);}
 return hx(H);
 }
 function sha1(x){const p=pad(x),d=new DataView(p.buffer),w=new Int32Array(80),H=[0x67452301,0xefcdab89,0x98badcfe,0x10325476,0xc3d2e1f0],rol=(v,n)=>(v<<n)|(v>>>(32-n));for(let off=0;off<p.length;off+=64){for(let i=0;i<16;i++)w[i]=d.getInt32(off+4*i);for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);let[a,b,c,e,f]=H;for(let i=0;i<80;i++){const g=i<20?((b&c)|(~b&e)):i<40?(b^c^e):i<60?((b&c)|(b&e)|(c&e)):(b^c^e),k=i<20?0x5a827999:i<40?0x6ed9eba1:i<60?0x8f1bbcdc:0xca62c1d6,t=(rol(a,5)+g+f+k+w[i])|0;f=e;e=c;c=rol(b,30);b=a;a=t;}[a,b,c,e,f].forEach((v,i)=>H[i]=(H[i]+v)|0);}return hx(H);}
 function concat(a){let n=0;for(const x of a)n+=x.length;const r=new Uint8Array(n);let p=0;for(const x of a){r.set(x,p);p+=x.length;}return r;}
 function gitblob(x){const a=bytes(x);return sha1(concat([utf8("blob "+a.length+"\0"),a]));}
 return {utf8,unutf8,b64encode,b64decode,sha256,sha1,gitblob,concat};
})(),gunzip=(function gunzipExact(a){
 if(a[0]!==31||a[1]!==139||a[2]!==8)throw Error("gzip header");
 let p=10,flags=a[3];if(flags&224)throw Error("gzip flags");
 if(flags&4){const n=a[p]|(a[p+1]<<8);p+=2+n;}
 for(const bit of [8,16])if(flags&bit){while(p<a.length&&a[p]!==0)p++;p++;}
 if(flags&2)p+=2;
 const end=a.length-8,view=new DataView(a.buffer,a.byteOffset,a.byteLength),n=view.getUint32(a.length-4,true);
 if(n>4000000)throw Error("bounded output");
 let bit=0,at=0;const out=new Uint8Array(n);
 function bits(k){let v=0;for(let i=0;i<k;i++){if(p>=end)throw Error("deflate eof");v|=((a[p]>>bit)&1)<<i;if(++bit===8){bit=0;p++;}}return v;}
 function tree(lens){const cnt=new Uint32Array(16),next=new Uint32Array(16),m=[];for(const l of lens){if(l>15)throw Error("code length");if(l)cnt[l]++;}let code=0;for(let k=1;k<=15;k++){code=(code+cnt[k-1])<<1;next[k]=code;m[k]=new Map();}for(let s=0;s<lens.length;s++){const l=lens[s];if(!l)continue;let c=next[l]++,r=0;for(let j=0;j<l;j++){r=(r<<1)|(c&1);c>>>=1;}m[l].set(r,s);}return m;}
 function sym(t){let c=0;for(let k=1;k<=15;k++){c|=bits(1)<<(k-1);if(t[k].has(c))return t[k].get(c);}throw Error("deflate code");}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 let final=0;
 while(!final){
  final=bits(1);const typ=bits(2);
  if(typ===0){if(bit){p++;bit=0;}if(p+4>end)throw Error("stored");const l=a[p]|a[p+1]<<8,inv=a[p+2]|a[p+3]<<8;p+=4;if((l^inv)!==65535||p+l>end||at+l>n)throw Error("stored length");out.set(a.subarray(p,p+l),at);p+=l;at+=l;continue;}
  if(typ===3)throw Error("reserved block");
  let lt,dt;
  if(typ===1){lt=tree(Array.from({length:288},(_,i)=>i<=143?8:i<=255?9:i<=279?7:8));dt=tree(Array(32).fill(5));}
  else{
   const nl=bits(5)+257,nd=bits(5)+1,nc=bits(4)+4,ord=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=Array(19).fill(0);for(let i=0;i<nc;i++)cl[ord[i]]=bits(3);const ct=tree(cl),ls=[];
   while(ls.length<nl+nd){const c=sym(ct);if(c<16)ls.push(c);else{let count,val=0;if(c===16){if(!ls.length)throw Error("repeat");val=ls[ls.length-1];count=bits(2)+3;}else if(c===17)count=bits(3)+3;else if(c===18)count=bits(7)+11;else throw Error("repeat code");while(count--)ls.push(val);if(ls.length>nl+nd)throw Error("length overflow");}}
   lt=tree(ls.slice(0,nl));dt=tree(ls.slice(nl));
  }
  while(true){const c=sym(lt);if(c<256){if(at>=n)throw Error("output overflow");out[at++]=c;}else if(c===256)break;else{const li=c-257;if(li<0||li>=lb.length)throw Error("length code");const length=lb[li]+bits(le[li]),di=sym(dt);if(di>=30)throw Error("distance code");const distance=db[di]+bits(de[di]);if(distance>at||at+length>n)throw Error("distance/extent");for(let i=0;i<length;i++){out[at]=out[at-distance];at++;}}}
 }
 if(bit){p++;bit=0;}if(p!==end||at!==n)throw Error("gzip EOF/size");
 let crc=0xffffffff;for(const b of out){crc^=b;for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0);}crc=(crc^0xffffffff)>>>0;
 if(crc!==view.getUint32(a.length-8,true))throw Error("gzip CRC");return out;
});
 const need=(v,m)=>{if(!v)throw Error(m);},pin=b=>({bytes:b.length,sha256:U.sha256(b)}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(same(pin(U.utf8(manifestText)),{bytes:5973,sha256:"5b3833c7a67f4f6d04f1aff4bea71d10d7b573e92d84ef695fc1b232a026327d"}),"entire immutable manifest");
 const manifest=JSON.parse(manifestText),gz=U.b64decode(gzipBase64);need(same(pin(gz),manifest.gzip),"whole compressed archive");
 const raw=gunzip(gz);need(same(pin(raw),manifest.raw),"independent gzip CRC/EOF/ISIZE and whole raw SHA");
 const archive=JSON.parse(U.unutf8(raw));need(archive.schema==="heptatorch.complete-common3700-cold-records.v1"&&archive.files.length===28&&manifest.files.length===28,"entire28 records");
 const expected=new Map(),records=new Map();
 for(const f of manifest.files){need(!expected.has(f.path),"manifest duplicate");expected.set(f.path,f);}
 for(const f of archive.files){
  need(typeof f.path==="string"&&!f.path.startsWith("/")&&!f.path.split("/").some(x=>x===""||x==="."||x==="..")&&!records.has(f.path),"safe unique full member");
  const want=expected.get(f.path);need(want&&f.mode===420&&f.mode===want.mode&&typeof f.content==="string","complete original mode/content");
  const actual=pin(U.utf8(f.content));need(actual.bytes===f.bytes&&actual.sha256===f.sha256&&actual.bytes===want.bytes&&actual.sha256===want.sha256,"whole original member "+f.path);records.set(f.path,f);
 }
 need(records.size===expected.size,"no omitted or added original records");
 const j=n=>JSON.parse(records.get(n).content),sp=j("build/source/source-admission.json"),physical=j("build/complete-source-admission.json"),pair=j("build/report.json");
 need(sp.status==="PASS_COMPLETE_CORE3700_SOURCE_ONLY"&&sp.functions===3700&&sp.all_seventeen_direct_whole_source_inverses.length===17&&sp.all17_original_parent_controls_reexecuted&&sp.all_inputs_unchanged&&sp.all_complete_component_producers_executed&&sp.all_actual_source_modes_preserved,"original complete source predicates");
 need(sp.changed_functions.length===4&&sp.added_functions.length===8&&sp.L1_whole_body_unchanged&&sp.all_original_MSE_gradient_Version_Saved_bodies_unchanged&&sp.all_other_optimizer_and_cumsum_and_ND_bodies_unchanged,"whole targeted source set");
 need(physical.status==="PASS_COMPLETE_PHYSICAL3700_AND_UNCHANGED_PARENT_ADMISSION"&&physical.all_frozen_source_modes_0644&&physical.all_full_inputs_reread&&physical.all_package_directories_closed&&physical.original3675_builder_gate_still_required,"whole physical source gates");
 need(physical.source_population_counts.focused===5&&physical.source_population_counts.basis_native===364&&physical.source_population_counts.Adam===12&&physical.source_population_counts.MSE===25,"all closed original source populations");
 need(pair.status==="PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY"&&pair.units===32&&pair.functions===3700&&pair.complete_products_identical&&pair.inputs_unchanged&&pair.native_limits_unchanged,"complete paired build");
 need(same(pair.source,manifest.source)&&same(pair.native,manifest.native)&&same(sp.source,manifest.source)&&same(physical.source,manifest.source),"actual source/native identities");
 const first=records.get("build/native-first-products.json").content,second=records.get("build/native-second-products.json").content;
 need(first===second&&Object.keys(JSON.parse(first)).length===103,"entire103 product records equal");
 const BAD=["timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"];
 const bad=t=>BAD.some(k=>Array.isArray(t[k])?t[k].length>0:!!t[k]);
 let processes=0;
 for(const side of ["native-first","native-second"]){
  const b=j("build/"+side+"/build.json");need(b.status==="PASS_NATIVE_BUILD_ONLY"&&b.units.length===32&&b.processes.length===33&&b.all_inputs_unchanged&&b.complete_core_bodies_matched&&b.link_exit===0,"whole native build "+side);
  need(b.source_sha256===manifest.source.sha256&&b.native_sha256===manifest.native.sha256&&b.native_bytes===manifest.native.bytes,"whole native build identity");
  need(b.limits.image_bytes===16777216&&b.limits.link_bytes===33554432&&b.limits.objects===64&&b.limits.instructions===8192&&b.limits.functions===256&&b.limits.parameters===16,"all original capacity limits");
  for(const p of b.processes){need(p.started&&p.exit_code===0&&p.stdout_EOF&&p.stderr_EOF&&p.stderr_bytes===0&&!bad(p),"whole compiler/link terminal");processes++;}
 }
 for(const phase of ["source","partition","native-first","native-second"]){
  const p="build/processes/"+phase+"/",t=j(p+"terminal.json"),q=j(p+"request.json");
  need(t.started&&t.exit_code===0&&t.stdout_EOF&&t.stderr_EOF&&t.stderr_bytes===0&&!bad(t)&&q.timeout_seconds===1200,"original phase terminal and budget");
  for(const ch of ["stdout","stderr"]){const f=records.get(p+"runner."+ch);need(f.bytes===t[ch+"_bytes"]&&f.sha256===t[ch+"_sha256"],"whole phase streams");}
 }
 const terminal=j("control/terminal.json"),resources=j("control/resource-report.json");
 need(terminal.started&&terminal.exit_code===0&&terminal.stdout_EOF&&terminal.stderr_EOF&&terminal.stderr_bytes===0&&!bad(terminal),"full resource terminal");
 for(const ch of ["stdout","stderr"]){const f=records.get("control/runner."+ch);need(f.bytes===terminal[ch+"_bytes"]&&f.sha256===terminal[ch+"_sha256"],"whole resource streams");}
 need(!resources.actual_process_resource_violation&&!resources.final_resource_violation&&resources.profile.timeout_seconds===3600&&resources.sample_count===167&&resources.complete_original_process_inverse.complete_original_file_inverse,"original resource observations");
 return {schema:"heptatorch.complete-common3700-cold-independent-readback.v1",status:"PASS_COMPLETE28_ORIGINAL_RECORDS_AND_FULL_REPORT_JOIN",gzip:manifest.gzip,raw:manifest.raw,records:records.size,source:manifest.source,native:manifest.native,source_proof:pin(U.utf8(records.get("build/source/source-admission.json").content)),physical_admission:pin(U.utf8(records.get("build/complete-source-admission.json").content)),units:32,products_per_build:103,compiler_link_processes:processes,resource_samples:167,source_ancestors:17,source_populations:physical.source_population_counts,all_original_streams_complete:true,all_original_records_whole_bytes_and_modes:true,independent_single_version_binary_transfer:true,native_executed:false,Torch_executed:false,new_numerical_qualification:false};
}
