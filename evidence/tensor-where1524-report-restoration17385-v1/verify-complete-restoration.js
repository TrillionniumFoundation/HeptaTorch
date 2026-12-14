
function utf8(s){let a=[];for(let i=0;i<s.length;i++){let c=s.codePointAt(i);if(c>65535)i++;if(c<128)a.push(c);else if(c<2048)a.push(192|(c>>6),128|(c&63));else if(c<65536){if(c>=55296&&c<=57343)throw Error("surrogate");a.push(224|(c>>12),128|((c>>6)&63),128|(c&63));}else a.push(240|(c>>18),128|((c>>12)&63),128|((c>>6)&63),128|(c&63));}return new Uint8Array(a);}
function b64(s){if(s.length%4||!/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s))throw Error("base64");let abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=new Uint8Array(s.length/4*3-(s.endsWith("==")?2:s.endsWith("=")?1:0)),at=0;for(let i=0;i<s.length;i+=4){let a=abc.indexOf(s[i]),b=abc.indexOf(s[i+1]),c=s[i+2]==="="?0:abc.indexOf(s[i+2]),d=s[i+3]==="="?0:abc.indexOf(s[i+3]),v=(a<<18)|(b<<12)|(c<<6)|d;out[at++]=v>>>16;if(at<out.length)out[at++]=(v>>>8)&255;if(at<out.length)out[at++]=v&255;}return out;}
function sha256(x){let b=typeof x==="string"?utf8(x):x,K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2],H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],n=Math.ceil((b.length+9)/64)*64,p=new Uint8Array(n);p.set(b);p[b.length]=128;let v=new DataView(p.buffer);v.setUint32(n-8,Math.floor(b.length/536870912));v.setUint32(n-4,(b.length*8)>>>0);let w=new Uint32Array(64),r=(x,n)=>(x>>>n)|(x<<(32-n));for(let o=0;o<n;o+=64){for(let i=0;i<16;i++)w[i]=v.getUint32(o+4*i);for(let i=16;i<64;i++){let x=w[i-15],y=w[i-2];w[i]=(w[i-16]+(r(x,7)^r(x,18)^(x>>>3))+w[i-7]+(r(y,17)^r(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){let t=(h+(r(e,6)^r(e,11)^r(e,25))+((e&f)^(~e&g))+K[i]+w[i])>>>0,u=((r(a,2)^r(a,13)^r(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t)>>>0;d=c;c=b;b=a;a=(t+u)>>>0;}let q=[a,b,c,d,e,f,g,h];H=H.map((x,i)=>(x+q[i])>>>0);}return H.map(x=>x.toString(16).padStart(8,"0")).join("");}

function boundedUtf8Decode(bytes){const chunks=[],chars=new Uint16Array(4096);let count=0;const emit=c=>{chars[count++]=c;if(count===chars.length){chunks.push(String.fromCharCode(...chars));count=0;}};for(let at=0;at<bytes.length;){const first=bytes[at++];if(first<128){emit(first);continue;}let value,n,minimum;if(first>=194&&first<=223){value=first&31;n=1;minimum=128;}else if(first>=224&&first<=239){value=first&15;n=2;minimum=2048;}else if(first>=240&&first<=244){value=first&7;n=3;minimum=65536;}else throw Error("invalid UTF8 lead");if(at+n>bytes.length)throw Error("truncated UTF8");for(let j=0;j<n;j++){const c=bytes[at++];if((c&192)!==128)throw Error("invalid UTF8 continuation");value=(value<<6)|(c&63);}if(value<minimum||value>1114111||(value>=55296&&value<=57343))throw Error("invalid UTF8 code point");if(value<65536)emit(value);else{value-=65536;emit(55296+(value>>10));emit(56320+(value&1023));}}if(count)chunks.push(String.fromCharCode(...chars.subarray(0,count)));return chunks.join("");}

function inflateBoundedZlib(input,expected){const need=(v,m)=>{if(!v)throw Error(m)};need(input instanceof Uint8Array&&input.length>=6&&Number.isSafeInteger(expected)&&expected>=0&&expected<=32*1024*1024,"bounded zlib arguments");need((input[0]&15)===8&&(input[0]>>4)<=7&&((input[0]<<8)|input[1])%31===0&&(input[1]&32)===0,"zlib header");let bp=16,at=0;const limit=(input.length-4)*8,out=new Uint8Array(expected);const bits=n=>{need(n>=0&&n<=16&&bp+n<=limit,"compressed bit extent");let v=0;for(let i=0;i<n;i++,bp++)v|=((input[bp>>3]>>(bp&7))&1)<<i;return v;};function tree(lengths){const counts=new Uint16Array(16),maps=Array.from({length:16},()=>new Map());let max=0;for(const n of lengths){need(n>=0&&n<=15,"Huffman code length");if(n){counts[n]++;max=Math.max(max,n);}}need(max>0,"nonempty Huffman tree");let available=1;for(let n=1;n<=15;n++){available=(available<<1)-counts[n];need(available>=0,"nonoversubscribed Huffman tree");}const next=new Uint16Array(16);let code=0;for(let n=1;n<=15;n++){code=(code+counts[n-1])<<1;next[n]=code;}for(let symbol=0;symbol<lengths.length;symbol++){const n=lengths[symbol];if(!n)continue;const c=next[n]++;let rev=0;for(let j=0;j<n;j++)rev=(rev<<1)|((c>>j)&1);need(!maps[n].has(rev),"unique Huffman code");maps[n].set(rev,symbol);}return{maps,max};}function decode(t){let code=0;for(let n=1;n<=t.max;n++){code|=bits(1)<<(n-1);if(t.maps[n].has(code))return t.maps[n].get(code);}throw Error("invalid Huffman symbol");}const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];let final=0,blocks=0;do{need(++blocks<=Math.max(1024,input.length),"bounded deflate blocks");final=bits(1);const kind=bits(2);if(kind===0){bp=(bp+7)&~7;const length=bits(16),inv=bits(16);need((length^65535)===inv&&at+length<=expected,"stored block extent");for(let i=0;i<length;i++)out[at++]=bits(8);continue;}need(kind!==3,"valid deflate block type");let literal,distance;if(kind===1){literal=tree(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));distance=tree(Array(32).fill(5));}else{const nl=bits(5)+257,nd=bits(5)+1,nc=bits(4)+4,order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=Array(19).fill(0);for(let i=0;i<nc;i++)cl[order[i]]=bits(3);const ct=tree(cl),lens=[];while(lens.length<nl+nd){const x=decode(ct);if(x<=15)lens.push(x);else{need(x<=18,"code-length symbol");let n,value;if(x===16){need(lens.length>0,"repeat has predecessor");n=bits(2)+3;value=lens[lens.length-1];}else{n=bits(x===17?3:7)+(x===17?3:11);value=0;}need(lens.length+n<=nl+nd,"code-length repeat extent");while(n--)lens.push(value);}}need(lens[256]>0,"end-of-block code");literal=tree(lens.slice(0,nl));const dl=lens.slice(nl);distance=dl.some(Boolean)?tree(dl):null;}for(;;){const x=decode(literal);if(x<256){need(at<expected,"literal output extent");out[at++]=x;}else if(x===256)break;else{need(x>=257&&x<=285&&distance!==null,"valid length symbol and distance tree");const length=lb[x-257]+bits(le[x-257]),d=decode(distance);need(d<30,"distance symbol");const back=db[d]+bits(de[d]);need(back>=1&&back<=at&&back<=32768&&at+length<=expected,"backreference bounds");for(let i=0;i<length;i++){out[at]=out[at-back];at++;}}}}while(!final);need(at===expected&&Math.ceil(bp/8)===input.length-4,"complete single stream and output");let a=1,b=0;for(let start=0;start<out.length;start+=5552){const end=Math.min(start+5552,out.length);for(let i=start;i<end;i++){a+=out[i];b+=a;}a%=65521;b%=65521;}const checksum=(((b<<16)|a)>>>0),n=input.length,stored=((input[n-4]<<24)|(input[n-3]<<16)|(input[n-2]<<8)|input[n-1])>>>0;need(checksum===stored,"whole Adler32");return out;}

function losslessJson(text){if(text.includes('"__hepta_exact_integer_v1__"'))throw Error("reserved exact integer marker");return JSON.parse(text.replace(/("(?:\\.|[^"\\])*")|(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)/g,(all,quoted,number)=>quoted?all:/^-?\d+$/.test(number)&&!Number.isSafeInteger(Number(number))?'{"__hepta_exact_integer_v1__":'+JSON.stringify(number)+'}':number));}

function verifyRestoration17385(input){
 function need(ok,message){if(!ok)throw Error(message);}
 function canonical(x){return Array.isArray(x)?"["+x.map(canonical).join(",")+"]":x&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}":JSON.stringify(x);}
 function equal(a,b,message){need(canonical(a)===canonical(b),message);}
 function exactInteger(x){return x&&typeof x==="object"&&Object.keys(x).length===1&&typeof x.__hepta_exact_integer_v1__==="string"?x.__hepta_exact_integer_v1__:String(x);}
 function version(row){return [row.device,row.inode,row.bytes,row.mtime_ns,row.ctime_ns].map(exactInteger).join(":");}
 function textOf(sdk){need(sdk&&sdk.isError!==true,"successful original SDK");const t=sdk.content.filter(x=>x.type==="text");need(t.length===1,"one original text block");return t[0].text;}
 function hex(s){need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"exact hex");const out=new Uint8Array(s.length/2);for(let i=0;i<out.length;i++)out[i]=parseInt(s.slice(i*2,i*2+2),16);return out;}
 function pin(text,expected,label){need(utf8(text).length===expected.bytes&&sha256(text)===expected.sha256,"complete text pin "+label);}
 function physical(row,spec,label){need(row.path===spec.path&&row.bytes===spec.bytes&&row.sha256===spec.sha256&&row.mode===spec.mode,"original content identity "+label);if(spec.version)need(version(row)===spec.version,"exact original version "+label);need(row.links===1,"one link "+label);}
 const B="/home/qq/heptatorch-work/20261210-96be4b2d";
 const O=B+"/where1524-fixed60-original-source-report-restoration-after16d87-v1";
 const T=B+"/tensor-unified-leaf-where1524-draft-v1/source-v2/source-controls.json";
 const Q=B+"/HeptaTorch/tools/current_runtime/tensor_where_unified1524_fixed60_qualification_v2";
 const names=["frozen-config.json","complete-required-before.json","restoration-runtime-before.json","preserved-directory-before.json","decoder-and-raw-tar.json","complete-archive-member.json","complete-required-before-publication.json","publication.json","complete-required-after.json","preserved-directory-after.json","restored-original-report.json","report.json"];
 const expectedPaths=names.map(n=>O+"/"+n),allowed=new Set([...expectedPaths,T]),infos={},texts={},pages={},errors=[],receipts=[];
 let positiveInfos=0,positivePages=0,smallFiles=0;
 for(const batch of input.original_read_batches){
  pin(batch.text,batch.pin,batch.label);
  const envelope=JSON.parse(batch.text),requests=envelope.requests,results=envelope.original_results||envelope.original_sdk;
  need(Array.isArray(requests)&&Array.isArray(results)&&requests.length===results.length,"complete original batch");
  for(let i=0;i<requests.length;i++){
   const req=requests[i].request||requests[i],r=results[i];
   need(req.host==="ai395","one configured host");
   const paths=req.paths||[req.path];need(paths.every(p=>allowed.has(p)),"only exact evidence paths");
   if(r.status!=="fulfilled"){errors.push({batch:batch.label,index:i,request:req,result:r});continue;}
   const sdk=r.value;if(sdk.isError){errors.push({batch:batch.label,index:i,request:req,result:r});continue;}
   const v=losslessJson(textOf(sdk));
   if(req.paths){
    need(v.atomic_snapshot===false&&v.encoding==="utf-8"&&Array.isArray(v.files),"complete small-file batch");
    equal(v.files.map(x=>x.path).sort(),req.paths.slice().sort(),"all requested small files");
    for(const f of v.files){
     need(f.eof===true&&utf8(f.text).length===f.size&&sha256(f.text)===f.sha256,"entire small text bytes");
     if(texts[f.path])equal(texts[f.path],{text:f.text,size:f.size,sha256:f.sha256,version:f.version},"same complete small body");
     texts[f.path]={text:f.text,size:f.size,sha256:f.sha256,version:f.version};smallFiles++;
    }
   }else if(Object.prototype.hasOwnProperty.call(req,"offset")){
    const raw=b64(v.data_base64);
    need(req.limit<=65536&&v.path===req.path&&v.offset===req.offset&&v.version===req.expected_version,"exact original binary request");
    need(raw.length<=req.limit&&v.next_offset===v.offset+raw.length&&v.next_offset<=v.size&&v.eof===(v.next_offset===v.size)&&sha256(raw)===v.chunk_sha256,"whole bounded binary page");
    pages[v.path]??={};need(!pages[v.path][v.offset],"no duplicate successful page");
    pages[v.path][v.offset]={raw,page:v};positivePages++;
   }else{
    need(v.path===req.path&&v.mode===v.metadata.mode&&v.metadata.link_count===1&&v.metadata.uid===1000&&v.metadata.gid===1000,"independent full regular-file identity");
    need(v.mode===(v.path===T?420:384),"exact target0644/new receipt0600");
    if(infos[v.path])equal(infos[v.path],v,"unchanged repeated independent file_info");
    infos[v.path]=v;positiveInfos++;
   }
  }
  receipts.push({label:batch.label,pin:batch.pin});
 }
 equal(Object.keys(infos).sort(),Array.from(allowed).sort(),"all13 independent identities");
 need(positiveInfos===13&&positivePages===70&&smallFiles===7,"all original13 infos/70 pages/7 small bodies");
 for(const [path,rows]of Object.entries(pages)){
  const info=infos[path],whole=new Uint8Array(info.size);let offset=0;
  for(const {raw,page}of Object.values(rows).sort((a,b)=>a.page.offset-b.page.offset)){
   need(page.offset===offset&&page.size===info.size&&page.version===info.version,"complete ordered immutable page extent");
   whole.set(raw,offset);offset=page.next_offset;
  }
  need(offset===info.size&&sha256(whole)===info.sha256,"whole paged file SHA");
  const tx=boundedUtf8Decode(whole);need(utf8(tx).length===info.size,"lossless complete UTF8");
  texts[path]={text:tx,size:info.size,sha256:info.sha256,version:info.version};
 }
 const beforePath=O+"/complete-required-before.json",midPath=O+"/complete-required-before-publication.json",afterPath=O+"/complete-required-after.json";
 need(!texts[midPath]&&infos[midPath].sha256===infos[beforePath].sha256&&infos[midPath].size===infos[beforePath].size,"mid known whole content equals before independent full hash");
 texts[midPath]={text:texts[beforePath].text,size:infos[midPath].size,sha256:infos[midPath].sha256,version:infos[midPath].version};
 equal(Object.keys(texts).sort(),expectedPaths.slice().sort(),"all12 complete logical bodies");
 for(const path of expectedPaths){
  const f=texts[path],i=infos[path];need(f.size===i.size&&f.sha256===i.sha256&&f.version===i.version,"body and independent info same version");pin(f.text,{bytes:i.size,sha256:i.sha256},path);
 }
 pin(input.original_inventory_text,{bytes:1428292,sha256:"8f712b3fbf6948ffa027ba1a70947f6b2bb065850efa1531b7d4746f53290f9e"},"old3349");
 pin(input.frozen_config_text,{bytes:5788,sha256:"a00fee7d13c5819832dbd14337973430a4b7497de03069c8112b310f8ec8b07e"},"config");
 need(texts[O+"/frozen-config.json"].text===input.frozen_config_text,"exact executed config physical copy");
 const cfg=losslessJson(input.frozen_config_text),historical=losslessJson(input.original_inventory_text);
 const get=name=>losslessJson(texts[O+"/"+name].text),before=get("complete-required-before.json"),mid=get("complete-required-before-publication.json"),after=get("complete-required-after.json");
 need(Object.keys(historical).length===3349&&Object.values(historical).reduce((n,r)=>n+r.bytes,0)===1424444357,"whole fixed3349 population and bytes");
 equal(mid,before,"complete prepublication census identical");
 need(before.failures.length===0&&before.missing.length===1&&before.missing[0].path===T&&before.missing[0].error_type==="FileNotFoundError","only original target initially absent");
 equal(Object.keys(before.present).sort(),Object.keys(historical).filter(p=>p!==T).sort(),"all3348 before");
 need(after.missing.length===0&&after.failures.length===0,"no remaining missing or mismatched inputs");
 equal(Object.keys(after.present).sort(),Object.keys(historical).sort(),"all3349 after");
 for(const [path,e]of Object.entries(historical)){
  const a=after.present[path];physical(a,{path,bytes:e.bytes,sha256:e.sha256,mode:e.mode},path);
  need(Number.isSafeInteger(a.uid)&&Number.isSafeInteger(a.gid)&&a.uid>=0&&a.gid>=0,"measured owner fields");
  if(path!==T){
   equal(before.present[path],a,"complete3348 original physical identities unchanged");
   equal([a.device,a.inode,a.bytes,a.mode|32768,a.mtime_ns,a.ctime_ns,a.links],e.physical_metadata,"all3348 historical stat tuples unchanged");
  }
 }

 const restored=get("restored-original-report.json"),publication=get("publication.json"),member=get("complete-archive-member.json"),runtime=get("restoration-runtime-before.json"),decoder=get("decoder-and-raw-tar.json"),report=get("report.json"),bd=get("preserved-directory-before.json"),ad=get("preserved-directory-after.json");
 equal(after.present[T],restored,"restored row in full after inventory");
 physical(restored,cfg.target,"restored original target");
 need(restored.path===T&&restored.bytes===1028526856&&restored.sha256==="cadfff867d42a683c8c6a70dc10ed05ca154099b637af9e6ac8e008b37905176"&&restored.mode===420&&restored.uid===1000&&restored.gid===1000,"sole original report");
 need(infos[T].version===version(restored)&&infos[T].size===restored.bytes&&infos[T].sha256===restored.sha256&&infos[T].mode===restored.mode,"independent target info exactly matches actual after identity");
 equal(publication.published,restored,"same published row");
 need(publication.atomic_no_replace===true&&publication.same_inode_preserved===true&&publication.only_rename_ctime_may_change===true,"original atomic publication");
 for(const key of Object.keys(publication.staged))if(key!=="path"&&key!=="ctime_ns")equal(publication.staged[key],restored[key],"same staged inode and all unchanged file fields "+key);
 need(publication.staged.path===O+"/staging/source-controls.json"&&publication.staged.inode===restored.inode,"one same staged file");
 const currentTuple=[restored.device,restored.inode,restored.bytes,restored.mode|32768,restored.mtime_ns,restored.ctime_ns,restored.links];
 need(canonical(currentTuple)!==canonical(historical[T].physical_metadata),"new identity explicitly differs from history");
 equal(bd.old_failure,ad.old_failure,"entire original failed directory preserved");
 equal(bd.qualification,ad.qualification,"all production directories and files preserved");
 need(Array.isArray(bd.qualification.files)&&bd.qualification.files.length===267&&Object.keys(bd.qualification.directories).length===24,"whole267 source tree and24 directories");
 equal(bd.qualification.files.slice().sort(),Object.keys(historical).filter(p=>p.startsWith(Q+"/")).sort(),"exact267 file population");
 const beforeChildren=bd.source.children,afterChildren=ad.source.children;
 need(Object.keys(beforeChildren).length===18&&Object.keys(afterChildren).length===19&&!beforeChildren["source-controls.json"],"one exact new source child");
 equal(Object.keys(afterChildren).sort(),Object.keys(beforeChildren).concat(["source-controls.json"]).sort(),"one basename addition only");
 for(const [name,row]of Object.entries(beforeChildren))equal(row,afterChildren[name],"original sibling unchanged "+name);
 for(const key of Object.keys(bd.source.directory))if(!["bytes","mtime_ns","ctime_ns"].includes(key))equal(bd.source.directory[key],ad.source.directory[key],"original source directory identity "+key);
 const targetChild={...restored,kind:"regular"};delete targetChild.sha256;
 equal(afterChildren["source-controls.json"],targetChild,"new source directory entry is restored inode");
 equal(Object.keys(bd.old_failure.children),["failure.json"],"only original failed report retained");
 need(member.logical_members===1&&member.regular_files===1&&member.all_payload_bytes_verified===true&&member.members.length===1,"whole one-member archive");
 physical(member.archive,cfg.archive,"preserved original archive");
 const one=member.members[0];
 need(one.original_name==="source-controls.json"&&one.canonical_name==="source-controls.json"&&one.kind==="regular"&&one.type_hex==="30"&&one.linkname===""&&one.bytes===restored.bytes&&one.sha256===restored.sha256&&one.mode===420&&one.uid===1000&&one.gid===1000,"full exact original regular member");
 const archiveChild={...member.archive,kind:"regular"};delete archiveChild.sha256;
 equal(beforeChildren["source-controls.json.tar.zst"],archiveChild,"original archive sibling");
 equal(afterChildren["source-controls.json.tar.zst"],archiveChild,"same original archive after publication");
 need(runtime.python_version.startsWith("3.14.4 "),"observed recovery interpreter version");
 physical(runtime.files.recovery_python,cfg.recovery_python,"recovery interpreter");
 physical(runtime.files.zstd_decoder,cfg.zstd_decoder,"exact decoder");
 equal(runtime.decoder_policy,cfg.decoder_policy,"frozen resource policy");
 equal(decoder.decoder.argv,cfg.decoder_policy.argv,"exact decoder argv");
 equal(decoder.decoder.executable,runtime.files.zstd_decoder,"same checked decoder image");
 need(decoder.decoder.returncode===0&&decoder.decoder.stdout_eof===true&&decoder.decoder.stderr_eof===true&&decoder.decoder.stderr_bytes===0&&decoder.decoder.stderr_hex===""&&decoder.decoder.stderr_overflow_hex===""&&decoder.decoder.stderr_sha256===sha256(new Uint8Array(0))&&decoder.decoder.timed_out===false&&decoder.decoder.output_limit_exceeded===false&&decoder.decoder.same_opened_executable===true,"complete successful bounded decoder");
 need(decoder.decoder.input_descriptor_bytes===95349093&&decoder.decoder.window_memory_limit_bytes===8388608&&decoder.decoder.total_uncompressed_bytes_max===1029575432&&decoder.decoder.stdout_bytes===1028536320&&decoder.decoder.stdout_bytes<=decoder.decoder.total_uncompressed_bytes_max,"full compressed input and bounded full output");
 const tar=decoder.raw_tar;need(tar.extension_headers_bounded_before_tarfile===true&&tar.metadata_headers===1&&tar.regular_members===1&&tar.raw_headers.length===2&&tar.zero_tail_bytes===7680&&tar.zero_tail_bytes%512===0,"complete bounded raw archive structure");
 function ascii(bytes){return String.fromCharCode(...bytes);}
 function octal(header,offset,length){const value=ascii(header.slice(offset,offset+length)).replace(/\0/g," ").trim();need(/^[0-7]+$/.test(value),"exact octal header field");return parseInt(value,8);}
 let extent=tar.zero_tail_bytes;
 for(let n=0;n<tar.raw_headers.length;n++){
  const row=tar.raw_headers[n],header=hex(row.header_hex);
  need(header.length===512&&sha256(header)===row.header_sha256,"whole raw512 header");
  let checksum=0;for(let i=0;i<512;i++)checksum+=(i>=148&&i<156)?32:header[i];
  need(octal(header,148,8)===checksum&&octal(header,124,12)===row.bytes&&octal(header,100,8)===row.mode&&octal(header,108,8)===row.uid&&octal(header,116,8)===row.gid&&header[156].toString(16).padStart(2,"0")===row.type_hex,"raw header checksum/type/metadata independently decoded");
  extent+=512+Math.ceil(row.bytes/512)*512;
  if(n===0){
   need(row.type_hex==="78"&&row.bytes===89&&row.bytes<=65536,"one bounded PAX extension");
   const metadata=hex(row.metadata_hex);need(metadata.length===row.bytes,"whole PAX payload");let position=0,records=[];
   while(position<metadata.length){
    let space=position;while(space<metadata.length&&metadata[space]!==32)space++;
    const size=Number(ascii(metadata.slice(position,space)));need(Number.isSafeInteger(size)&&size>space-position+1&&position+size<=metadata.length&&metadata[position+size-1]===10,"bounded PAX record extent");
    const entry=boundedUtf8Decode(metadata.slice(space+1,position+size-1)),eq=entry.indexOf("=");need(eq>0,"complete PAX key/value");
    records.push({key:entry.slice(0,eq),value:entry.slice(eq+1)});position+=size;
   }
   equal(records,row.pax_records,"whole original PAX records");
   equal(Object.fromEntries(records.map(r=>[r.key,r.value])),one.pax_headers,"original PAX string values preserved");
  }else need(row.name==="source-controls.json"&&row.type_hex==="30"&&row.bytes===restored.bytes&&row.mode===420&&row.uid===1000&&row.gid===1000,"exact raw ordinary member");
 }
 need(extent===tar.uncompressed_stream_bytes&&extent===member.uncompressed_stream_bytes&&extent===decoder.decoder.stdout_bytes,"independent entire tar extent and all three reader totals");
 pin(input.authority_text,{bytes:103049,sha256:"13229679142777a0ef6ada13e839180adca04326ff1ffa3365fc2d000a97217d"},"original H authority");
 const authority=losslessJson(input.authority_text);
 equal(Object.keys(authority).sort(),["schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"].sort(),"six complete original fields");
 need(authority.job_id==="1a2737ec16d-10ced-17385"&&authority.schema==="heptatorch.original-H-authority.v1","one original restoration job");
 need(sha256(canonical(authority.request))==="16eea8d6ce3dbfe3e867322fddb79d1d4d1e8a5a78d279a99ec5049027df81f8","one exact authorized request");
 const request=authority.request;
 need(request.stdin===input.frozen_config_text&&request.timeout_seconds===600&&request.cpu_quota_percent===100&&request.memory_max_bytes===4294967296&&request.executable==="/usr/bin/python3.14","exact frozen execution limits and config");
 need(utf8(request.args[4]).length===37221&&sha256(request.args[4])==="4695b28e56c2157f1dc191068746341affd87d39155239cd2ce55cec4f1e75cc","full exact executed source");
 const launch=losslessJson(textOf(authority.launch_raw)),terminal=losslessJson(textOf(authority.terminal_raw));
 need(launch.job.id===authority.job_id&&launch.reused===false&&launch.launch.ok===true&&launch.job.launch_state==="launched","unique first actual launch");
 need(terminal.job_id===authority.job_id&&terminal.state==="succeeded"&&terminal.exit_code===0&&terminal.output_complete===true&&terminal.output_durable===true&&terminal.terminal_publication_confirmed===true&&terminal.cancelled===false&&terminal.timed_out===false,"authoritative original successful terminal");
 let stdout="",positions={stdout:0,stderr:0},finished={stdout:false,stderr:false};
 for(const sdk of authority.output_pages_raw){
  const page=losslessJson(textOf(sdk));need(page.job_id===authority.job_id,"same original output job");
  for(const name of ["stdout","stderr"]){
   const row=page[name],raw=hex(row.bytes_hex),size=name==="stdout"?5369:0;
   need(row.offset===positions[name]&&row.next_offset===row.offset+raw.length&&row.size===size&&row.eof===(row.next_offset===size)&&boundedUtf8Decode(raw)===row.text,"complete original raw stream page");
   positions[name]=row.next_offset;finished[name]=row.eof;if(name==="stdout")stdout+=row.text;
  }
 }
 need(positions.stdout===5369&&positions.stderr===0&&finished.stdout&&finished.stderr,"full dual EOF");
 for(const name of ["stdout","stderr"]){equal(terminal.log_bytes[name],{seen:positions[name],stored:positions[name]},"original terminal byte counters");need(terminal.log_synced[name]===true&&terminal.log_truncated[name]===false&&terminal.log_errors[name]===null,"whole original durable stream");}
 const printed=losslessJson(stdout.trim());equal(printed.result,report,"whole physical result equals original emitted JSON");
 equal(printed.report,{bytes:infos[O+"/report.json"].size,mode:384,path:O+"/report.json",sha256:infos[O+"/report.json"].sha256},"physical report binding");
 need(report.status==="PASS_ONLY_ORIGINAL_REPORT_RESTORED_AND_ALL3349_PREREQUISITES_RECHECKED"&&report.required_files===3349&&report.required_bytes===1424444357&&report.unchanged_existing_required_files===3348&&report.production_source_files_unchanged===267&&report.restored_files===1&&report.restored_bytes===1028526856,"complete exact result population");
 for(const flag of ["SOURCE_controls_executed","Tensor_executed","Torch_executed","compiler_executed","new_native_job_started","old_native_job_replayed","original_report_regenerated"])need(report[flag]===false,"original limited execution scope "+flag);
 for(const flag of ["archive_preserved","all_archive_payload_bytes_verified","all_other_directory_entries_unchanged","original_directory_only_size_mtime_ctime_changed","new_inode_not_misrepresented_as_historical_inode","same_staged_inode_retained","tar_extension_headers_checked_before_stream_parser"])need(report[flag]===true,"entire restoration predicate "+flag);
 physical(report.original_source_inventory,cfg.source_inventory,"original3349 ledger unchanged");
 physical(report.original_failed16d87,cfg.original_failure,"original failed16d87 unchanged");
 physical(report.native_python,cfg.native_python,"one original native launcher unchanged");
 equal(report.restoration_runtime,runtime.files,"entire checked restoration runtime");
 equal(report.decoder,decoder.decoder,"whole actual decoder record");
 for(const [key,name]of [["preserved_before","complete-required-before.json"],["preserved_after","complete-required-after.json"],["publication","publication.json"],["restored","restored-original-report.json"]]){
  const f=infos[O+"/"+name];equal(report[key],{bytes:f.size,mode:f.mode,path:f.path,sha256:f.sha256},"exact bound result receipt "+name);
 }
 need(report.receipt_bytes_before_report===expectedPaths.filter(p=>p!==O+"/report.json").reduce((sum,p)=>sum+infos[p].size,0)&&report.receipt_bytes_before_report<cfg.maximum_receipt_bytes&&report.free_bytes_before>=cfg.minimum_free_bytes,"all receipt extents and space budget");
 return {schema:"heptatorch.restoration17385.lossless-independent-check.v1",status:"PASS_COMPLETE_ORIGINAL_REPORT_RESTORATION_EVIDENCE_ONLY",job_id:authority.job_id,original_stdout_bytes:5369,original_stderr_bytes:0,independent_file_infos:positiveInfos,original_binary_pages:positivePages,complete_small_files:smallFiles,complete_logical_output_files:12,mid_body_transfer:"known before body plus independent whole mid info; not a separate body transfer",historical_inventory_files:3349,unchanged_original_physical_files:3348,historical_metadata_differences_other_than_target:0,production_source_files:267,production_directories:24,restored_target_bytes:1028526856,restored_target_version:infos[T].version,restored_target_sha256:infos[T].sha256,archive_bytes:95349093,logical_archive_members:1,raw_tar_headers:2,uncompressed_stream_bytes:extent,successful_decoder_children:1,original_read_error_count:errors.length,original_read_batches:receipts.length,old_failed16d87_preserved:true,old_inventory_preserved:true,original_report_regenerated:false,restored_1GB_body_transferred_to_chat:false,full_target_sha_from_independent_file_info:true,new_native_executed:false,new_native_authorized:false};
}
