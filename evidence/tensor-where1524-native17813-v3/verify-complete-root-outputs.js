
function utf8(s){let a=[];for(let i=0;i<s.length;i++){let c=s.codePointAt(i);if(c>65535)i++;if(c<128)a.push(c);else if(c<2048)a.push(192|(c>>6),128|(c&63));else if(c<65536){if(c>=55296&&c<=57343)throw Error("surrogate");a.push(224|(c>>12),128|((c>>6)&63),128|(c&63));}else a.push(240|(c>>18),128|((c>>12)&63),128|((c>>6)&63),128|(c&63));}return new Uint8Array(a);}
function b64(s){if(s.length%4||!/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s))throw Error("base64");let abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",out=new Uint8Array(s.length/4*3-(s.endsWith("==")?2:s.endsWith("=")?1:0)),at=0;for(let i=0;i<s.length;i+=4){let a=abc.indexOf(s[i]),b=abc.indexOf(s[i+1]),c=s[i+2]==="="?0:abc.indexOf(s[i+2]),d=s[i+3]==="="?0:abc.indexOf(s[i+3]),v=(a<<18)|(b<<12)|(c<<6)|d;out[at++]=v>>>16;if(at<out.length)out[at++]=(v>>>8)&255;if(at<out.length)out[at++]=v&255;}return out;}
function sha256(x){let b=typeof x==="string"?utf8(x):x,K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2],H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],n=Math.ceil((b.length+9)/64)*64,p=new Uint8Array(n);p.set(b);p[b.length]=128;let v=new DataView(p.buffer);v.setUint32(n-8,Math.floor(b.length/536870912));v.setUint32(n-4,(b.length*8)>>>0);let w=new Uint32Array(64),r=(x,n)=>(x>>>n)|(x<<(32-n));for(let o=0;o<n;o+=64){for(let i=0;i<16;i++)w[i]=v.getUint32(o+4*i);for(let i=16;i<64;i++){let x=w[i-15],y=w[i-2];w[i]=(w[i-16]+(r(x,7)^r(x,18)^(x>>>3))+w[i-7]+(r(y,17)^r(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){let t=(h+(r(e,6)^r(e,11)^r(e,25))+((e&f)^(~e&g))+K[i]+w[i])>>>0,u=((r(a,2)^r(a,13)^r(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t)>>>0;d=c;c=b;b=a;a=(t+u)>>>0;}let q=[a,b,c,d,e,f,g,h];H=H.map((x,i)=>(x+q[i])>>>0);}return H.map(x=>x.toString(16).padStart(8,"0")).join("");}

function boundedUtf8Decode(bytes){const chunks=[],chars=new Uint16Array(4096);let count=0;const emit=c=>{chars[count++]=c;if(count===chars.length){chunks.push(String.fromCharCode(...chars));count=0;}};for(let at=0;at<bytes.length;){const first=bytes[at++];if(first<128){emit(first);continue;}let value,n,minimum;if(first>=194&&first<=223){value=first&31;n=1;minimum=128;}else if(first>=224&&first<=239){value=first&15;n=2;minimum=2048;}else if(first>=240&&first<=244){value=first&7;n=3;minimum=65536;}else throw Error("invalid UTF8 lead");if(at+n>bytes.length)throw Error("truncated UTF8");for(let j=0;j<n;j++){const c=bytes[at++];if((c&192)!==128)throw Error("invalid UTF8 continuation");value=(value<<6)|(c&63);}if(value<minimum||value>1114111||(value>=55296&&value<=57343))throw Error("invalid UTF8 code point");if(value<65536)emit(value);else{value-=65536;emit(55296+(value>>10));emit(56320+(value&1023));}}if(count)chunks.push(String.fromCharCode(...chars.subarray(0,count)));return chunks.join("");}

function inflateBoundedZlib(input,expected){const need=(v,m)=>{if(!v)throw Error(m)};need(input instanceof Uint8Array&&input.length>=6&&Number.isSafeInteger(expected)&&expected>=0&&expected<=32*1024*1024,"bounded zlib arguments");need((input[0]&15)===8&&(input[0]>>4)<=7&&((input[0]<<8)|input[1])%31===0&&(input[1]&32)===0,"zlib header");let bp=16,at=0;const limit=(input.length-4)*8,out=new Uint8Array(expected);const bits=n=>{need(n>=0&&n<=16&&bp+n<=limit,"compressed bit extent");let v=0;for(let i=0;i<n;i++,bp++)v|=((input[bp>>3]>>(bp&7))&1)<<i;return v;};function tree(lengths){const counts=new Uint16Array(16),maps=Array.from({length:16},()=>new Map());let max=0;for(const n of lengths){need(n>=0&&n<=15,"Huffman code length");if(n){counts[n]++;max=Math.max(max,n);}}need(max>0,"nonempty Huffman tree");let available=1;for(let n=1;n<=15;n++){available=(available<<1)-counts[n];need(available>=0,"nonoversubscribed Huffman tree");}const next=new Uint16Array(16);let code=0;for(let n=1;n<=15;n++){code=(code+counts[n-1])<<1;next[n]=code;}for(let symbol=0;symbol<lengths.length;symbol++){const n=lengths[symbol];if(!n)continue;const c=next[n]++;let rev=0;for(let j=0;j<n;j++)rev=(rev<<1)|((c>>j)&1);need(!maps[n].has(rev),"unique Huffman code");maps[n].set(rev,symbol);}return{maps,max};}function decode(t){let code=0;for(let n=1;n<=t.max;n++){code|=bits(1)<<(n-1);if(t.maps[n].has(code))return t.maps[n].get(code);}throw Error("invalid Huffman symbol");}const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];let final=0,blocks=0;do{need(++blocks<=Math.max(1024,input.length),"bounded deflate blocks");final=bits(1);const kind=bits(2);if(kind===0){bp=(bp+7)&~7;const length=bits(16),inv=bits(16);need((length^65535)===inv&&at+length<=expected,"stored block extent");for(let i=0;i<length;i++)out[at++]=bits(8);continue;}need(kind!==3,"valid deflate block type");let literal,distance;if(kind===1){literal=tree(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8));distance=tree(Array(32).fill(5));}else{const nl=bits(5)+257,nd=bits(5)+1,nc=bits(4)+4,order=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=Array(19).fill(0);for(let i=0;i<nc;i++)cl[order[i]]=bits(3);const ct=tree(cl),lens=[];while(lens.length<nl+nd){const x=decode(ct);if(x<=15)lens.push(x);else{need(x<=18,"code-length symbol");let n,value;if(x===16){need(lens.length>0,"repeat has predecessor");n=bits(2)+3;value=lens[lens.length-1];}else{n=bits(x===17?3:7)+(x===17?3:11);value=0;}need(lens.length+n<=nl+nd,"code-length repeat extent");while(n--)lens.push(value);}}need(lens[256]>0,"end-of-block code");literal=tree(lens.slice(0,nl));const dl=lens.slice(nl);distance=dl.some(Boolean)?tree(dl):null;}for(;;){const x=decode(literal);if(x<256){need(at<expected,"literal output extent");out[at++]=x;}else if(x===256)break;else{need(x>=257&&x<=285&&distance!==null,"valid length symbol and distance tree");const length=lb[x-257]+bits(le[x-257]),d=decode(distance);need(d<30,"distance symbol");const back=db[d]+bits(de[d]);need(back>=1&&back<=at&&back<=32768&&at+length<=expected,"backreference bounds");for(let i=0;i<length;i++){out[at]=out[at-back];at++;}}}}while(!final);need(at===expected&&Math.ceil(bp/8)===input.length-4,"complete single stream and output");let a=1,b=0;for(let start=0;start<out.length;start+=5552){const end=Math.min(start+5552,out.length);for(let i=start;i<end;i++){a+=out[i];b+=a;}a%=65521;b%=65521;}const checksum=(((b<<16)|a)>>>0),n=input.length,stored=((input[n-4]<<24)|(input[n-3]<<16)|(input[n-2]<<8)|input[n-1])>>>0;need(checksum===stored,"whole Adler32");return out;}

function losslessJson(text){if(text.includes('"__hepta_exact_integer_v1__"'))throw Error("reserved exact integer marker");return JSON.parse(text.replace(/("(?:\\.|[^"\\])*")|(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)/g,(all,quoted,number)=>quoted?all:/^-?\d+$/.test(number)&&!Number.isSafeInteger(Number(number))?'{"__hepta_exact_integer_v1__":'+JSON.stringify(number)+'}':number));}


function verifyNative17813(input) {
  function need(x,m){if(!x)throw Error(m);}
  const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
  const same=(a,b)=>canonical(a)===canonical(b);
  const integer=x=>typeof x==="number"?(need(Number.isSafeInteger(x),"unsafe numeric integer"),String(x)):(need(x&&Object.keys(x).length===1&&typeof x.__hepta_exact_integer_v1__==="string","lossless integer marker"),x.__hepta_exact_integer_v1__);
  const digest=t=>sha256(utf8(t));
  const sdk=r=>{need(r&&!r.isError&&!r.tool_threw&&Array.isArray(r.content),"original successful SDK");return losslessJson(r.content.filter(x=>x.type==="text").map(x=>x.text).join("\n"));};
  const hex=s=>{need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"original hexadecimal bytes");const a=new Uint8Array(s.length/2);for(let i=0;i<a.length;i++)a[i]=parseInt(s.slice(i*2,i*2+2),16);return a;};
  const auth=JSON.parse(input.authority_text);
  need(same(Object.keys(auth).sort(),["schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"].sort()),"six original authority fields");
  need(auth.schema==="heptatorch.original-H-authority.v1"&&auth.job_id==="1a273b276fe-10ced-17813"&&same(auth.request,input.frozen_request),"exact original job/request");
  need(digest(canonical(auth.request))==="2d141889809201789aab207d0604eb4f6bf8cb33423bbdd2caa7dbbf174203bc","frozen request canonical");
  const launch=sdk(auth.launch_raw),term=sdk(auth.terminal_raw);
  need(launch.reused===false&&launch.job.id===auth.job_id&&launch.job.launch_state==="launched"&&launch.launch.ok===true,"unique original first launch");
  for(const k of ["host","executable","cwd","args","idempotency_key"])need(same(launch.job[k],auth.request[k]),"launch literal "+k);
  need(term.job_id===auth.job_id&&term.state==="succeeded"&&term.exit_code===0&&term.output_complete&&term.output_durable&&term.terminal_publication_confirmed,"authoritative successful terminal");
  need(!term.cancelled&&!term.timed_out&&!term.automatic_retry,"no replacement/cancel/timeout");
  const cursor={stdout:0,stderr:0},observed={stdout:0,stderr:0},chunks={stdout:[],stderr:[]};let finalPage;
  need(auth.output_pages_raw.length===3,"all original running and terminal pages retained");
  for(const raw of auth.output_pages_raw){const p=sdk(raw);need(p.job_id===auth.job_id,"stream original job");finalPage=p;
    for(const stream of ["stdout","stderr"]){const s=p[stream],b=hex(s.bytes_hex);
      need(s.offset===cursor[stream]&&s.next_offset===s.offset+b.length&&s.size>=observed[stream]&&s.next_offset<=s.size,"append-only original log cursors");
      need(s.eof===(s.next_offset===s.size)&&boundedUtf8Decode(b)===s.text,"log original hex/text/observed EOF");
      cursor[stream]=s.next_offset;observed[stream]=s.size;chunks[stream].push(b);
    }
  }
  need(cursor.stdout===29269&&cursor.stderr===0&&finalPage.stdout.eof&&finalPage.stderr.eof,"whole final dual EOF");
  for(const stream of ["stdout","stderr"])need(term.log_bytes[stream].stored===cursor[stream]&&term.log_bytes[stream].seen===cursor[stream]&&term.log_synced[stream]&&!term.log_truncated[stream]&&term.log_errors[stream]===null,"complete terminal stream accounting");
  const stdoutBytes=new Uint8Array(cursor.stdout);let outAt=0;for(const b of chunks.stdout){stdoutBytes.set(b,outAt);outAt+=b.length;}
  const stdout=boundedUtf8Decode(stdoutBytes),lines=stdout.trimEnd().split("\n").map(t=>losslessJson(t)),logReport=lines.pop();
  const matrixIndices=Array.from({length:60},(_,i)=>i).filter(i=>i!==40);
  need(lines.length===59,"59 ordered native progress rows");
  lines.forEach((r,i)=>need(r.stage==="finite_where162"&&r.original_index===matrixIndices[i]&&r.executed_cases===i+1,"original progress order"));
  const O=auth.request.args[9],names=["actual.jsonl","fixed60-scope.json","inputs-after.json","inputs-before.json","native-processes.json","owner-manifest.json","records.json","reference-binding.json","report.json","source-proof.json","timing.json"];
  need(same(Object.keys(input.files).sort(),names.slice().sort()),"all11 root output bodies/identities");
  const infos={},pages={},infoMatches=new Set();let originalErrors=0,successfulPages=0,successfulInfos=0;
  for(const name of names){const f=input.files[name],inf=sdk(f.info_raw);infos[name]=inf;pages[name]=[];
    need(inf.path===O+"/"+name&&inf.mode===384&&inf.metadata.mode===384&&inf.metadata.link_count===1&&inf.metadata.uid===1000&&inf.metadata.gid===1000,"independent ordinary single-link root output");
    need(utf8(f.text).length===inf.size&&digest(f.text)===inf.sha256,"complete root body matches independent whole identity "+name);
  }
  for(const batch of input.read_batches){const data=JSON.parse(batch.text);need(Array.isArray(data.operations),"complete original physical batch");
    for(const op of data.operations){const req=op.request.args||op.request,r=op.result;
      if(r.isError||r.tool_threw){originalErrors++;continue;}
      const j=sdk(r),name=req.path?.startsWith(O+"/")?req.path.slice(O.length+1):null;
      need(name&&names.includes(name),"no unbound physical read");
      if(req.offset===undefined){
        need(same(j,infos[name])&&same(r,input.files[name].info_raw),"exact independent info original");
        infoMatches.add(name);successfulInfos++;continue;
      }
      need(req.host==="ai395"&&req.expected_version===infos[name].version&&req.limit===65536,"frozen original read parameters");
      const b=b64(j.data_base64);
      need(j.version===infos[name].version&&j.size===infos[name].size&&j.offset===req.offset&&j.next_offset===req.offset+b.length&&j.eof===(j.next_offset===j.size),"version/extent page binding");
      need(b.length===Math.min(65536,j.size-j.offset)&&sha256(b)===j.chunk_sha256,"complete original chunk identity");
      pages[name].push({offset:j.offset,bytes:b});successfulPages++;
    }
  }
  need(infoMatches.size===11&&successfulInfos===11&&originalErrors===7&&successfulPages===73,"all original positive reads and seven SSH255 retained");
  const known=["inputs-before.json","inputs-after.json"];
  for(const name of names){
    if(known.includes(name)){need(pages[name].length===0,"known ledger body boundary not mislabeled original transfer");continue;}
    const list=pages[name].sort((a,b)=>a.offset-b.offset),full=new Uint8Array(infos[name].size);let at=0;
    for(const p of list){need(p.offset===at,"no omitted/duplicate page");full.set(p.bytes,at);at+=p.bytes.length;}
    need(at===full.length&&sha256(full)===infos[name].sha256&&boundedUtf8Decode(full)===input.files[name].text,"entire original page reconstruction "+name);
  }
  const d=JSON.parse(input.ledger_derivation_text),old=input.original_inventory_text;
  need(digest(old)==="8f712b3fbf6948ffa027ba1a70947f6b2bb065850efa1531b7d4746f53290f9e"&&utf8(old).length===1428292,"original full3349 SOURCE inventory");
  const anchor=JSON.stringify(d.target_path)+":",start=old.indexOf(anchor),begin=old.indexOf("{",start),end=old.indexOf("\n  }",begin)+4;
  need(start>=0&&old.indexOf(anchor,start+1)<0&&old.slice(begin,end)===d.old_row_text,"one explicit original restored target");
  let row=d.old_row_text;need(d.three_exact_metadata_edits.length===3,"exact three target identity tokens");
  for(const edit of d.three_exact_metadata_edits){need(row.split(edit.before).length===2,"unique metadata before token");row=row.replace(edit.before,edit.after);}
  need(row===d.current_row_text,"whole target row projection");
  const knownText=old.slice(0,begin)+row+old.slice(end);
  need(knownText===input.files["inputs-before.json"].text&&knownText===input.files["inputs-after.json"].text,"whole known ledger and both current whole file hashes");
  let inverse=row;for(const edit of d.three_exact_metadata_edits.slice().reverse()){need(inverse.split(edit.after).length===2,"unique inverse metadata token");inverse=inverse.replace(edit.after,edit.before);}
  need(inverse===d.old_row_text&&knownText.slice(0,begin)+inverse+knownText.slice(begin+row.length)===old,"entire full inventory inverse");
  const ledger=losslessJson(knownText),oldLedger=losslessJson(old);
  need(Object.keys(ledger).length===3349&&same(Object.keys(ledger).sort(),Object.keys(oldLedger).sort()),"exact3349 same dependency names");
  for(const path of Object.keys(ledger)){const n=ledger[path],o=oldLedger[path];
    need(n.bytes===o.bytes&&n.sha256===o.sha256&&n.mode===o.mode,"all original dependency byte/mode pins");
    if(path!==d.target_path)need(same(n,o),"all3348 historical metadata retained");
  }
  const Q=auth.request.args[3].slice(0,-"/qualify.py".length),contract=losslessJson(input.contract_text);
  need(digest(input.contract_text)===auth.request.args[5]&&utf8(input.contract_text).length===95721,"whole frozen qualification contract");
  need(input.source_manifest.length===267&&Object.keys(contract.local_inputs).length===266,"frozen267 source population");
  const manifestNames=new Set();
  for(const m of input.source_manifest){need(m.source_path===Q+"/"+m.path&&!manifestNames.has(m.path),"source unique complete physical source path");manifestNames.add(m.path);
    const actual=ledger[m.source_path];need(actual&&actual.bytes===m.bytes&&actual.sha256===m.sha256&&actual.mode===m.mode,"all267 original source bytes/modes bound by actual native ledger");
    if(m.path!=="source-contract.json"){const local=contract.local_inputs[m.path];need(local&&local.bytes===m.bytes&&local.sha256===m.sha256&&local.mode===m.mode,"frozen local input contract");}
  }
  need([...Object.keys(ledger)].filter(p=>p.startsWith(Q+"/")).length===267,"complete Q population in original native ledger");
  for(const [name,body]of Object.entries(input.active_source)){need(manifestNames.has(name)&&digest(body.text)===body.sha256&&utf8(body.text).length===body.bytes&&contract.local_inputs[name].sha256===body.sha256,"unchanged whole active entry "+name);}
  const report=losslessJson(input.files["report.json"].text);
  need(same(report,logReport),"physical pretty JSON and compact final stdout are lossless JSON equal, not byte equal");
  need(report.schema==="heptatorch.where1524.fixed60-native-qualification.v1"&&report.status==="PASS_FIXED57_WHERE_NUMERICAL_2_BROADCAST_1_REFERENCE_ONLY_CONSTRUCTOR_REFERENCE48_PLUS12_PRESERVED","actual finite qualification status");
  need(report.source_contract_sha256===auth.request.args[5]&&report.native_sha256===auth.request.args[7]&&report.functions===1524,"exact independently bound own1524 image");
  need(report.source_sha256==="9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807"&&report.build_sha256==="46968071e27ccd1bc2ea14b04f942da6c0bf9ac27537d91d8f9e9aa2f1c12bf7","own SOURCE/cold full pins");
  const hashFields={"source-proof.json":"source_proof_sha256","reference-binding.json":"reference_binding_sha256","actual.jsonl":"actual_sha256","records.json":"records_sha256"};
  for(const[name,k]of Object.entries(hashFields))need(infos[name].sha256===report[k],"whole report body binding "+k);
  need(report.native_executed===true&&report.Torch_executed_here===false&&report.HIA_interpreter_used===false&&report.OOM_qualified===false&&report.full_upstream_contract_qualified===false&&report.all48_upstream_compatible===false&&report.all60_upstream_compatible===false,"qualification scope stays explicit");
  need(report.original48_observations_unchanged&&report.additional12_observations_unchanged&&report.all_bound_inputs_unchanged&&report.all_complete_request_response_and_owner_bytes_retained&&report.numerical_expectations_from_actual_fixed_reference_only,"original input and capture boundaries");
  const ref=losslessJson(input.files["reference-binding.json"].text),scope=losslessJson(input.files["fixed60-scope.json"].text),proof=losslessJson(input.files["source-proof.json"].text),processes=losslessJson(input.files["native-processes.json"].text),owners=losslessJson(input.files["owner-manifest.json"].text),records=losslessJson(input.files["records.json"].text);
  need(same(ref.scope_plan,scope.plan)&&same(scope.plan,report.scope_plan)&&same(scope.origins,report.reference_origins),"all complete dual-reference scope dictionaries agree");
  need(ref.original48.counts.observed===48&&ref.original48.counts.success===45&&ref.original48.counts.rejected===3&&ref.original48.observations_sha256===report.reference_observations_sha256,"entire original48 retained");
  need(ref.conversion12.counts.observed===12&&ref.conversion12.counts.success===12&&ref.conversion12.counts.rejected===0&&ref.conversion12.observations.sha256===report.conversion_reference_observations_sha256,"entire original12 retained");
  need(ref.all12_original_rows_retained&&ref.all48_original_rows_retained&&!ref.native_qualification_transferred&&!ref.full_upstream_contract_qualified&&scope.plan.reference_snapshot_count===2007,"57/3 observed reference cases and2007 reference snapshots");
  need(proof.functions===1524&&proof.source_sha256===report.source_sha256&&proof.native_sha256===report.native_sha256&&proof.build_sha256===report.build_sha256&&proof.build.objects===29&&proof.build.cold_build===true&&proof.build.report_sha256===report.build_sha256,"complete native admission source/cold profile");
  need(proof.fill163_or_leaf164_numerical_qualification_claimed===false&&proof.where1493_native_qualification_transferred===false,"no unrelated or inherited numerical credit");
  const actual=input.files["actual.jsonl"].text.trimEnd().split("\n").map(t=>losslessJson(t));
  need(actual.length===60&&scope.entries.length===60&&scope.origins.length===60,"all60 complete original actual rows");
  const numerical=[],refusals=[],only=[],promotions=[],release={},snapshotKeys="base_is_none,channels_last,contiguous,dtype,element_width,grad_fn,is_leaf,is_view,logical_hex,numel,physical_hex,requires_grad,shape,storage_bytes,storage_offset,strides,version".split(",");
  const snapshotShape=snapshotKeys.slice().sort().join("\0");let embeddedSnapshots=0;
  function countSnapshots(v){if(v===null||typeof v!=="object")return 0;if(!Array.isArray(v)&&Object.keys(v).sort().join("\0")===snapshotShape)return 1;return Object.values(v).reduce((s,x)=>s+countSnapshots(x),0);}
  actual.forEach((r,i)=>{
    need(r.index===i&&typeof r.original_record_line_sha256==="string"&&r.original_record_line_sha256.length===64&&typeof r.original_spec_sha256==="string"&&r.original_spec_sha256.length===64,"ordered full original row identity");
    if(i===40){need(r.qualification_scope==="REFERENCE_ONLY_CONSTRUCTOR_BOUNDARY"&&r.status==="REFERENCE_ONLY_NOT_QUALIFIED"&&r.native_executed===false&&r.native_status===null&&r.process===null&&r.reference_stage==="construction:condition"&&r.reference_error_type==="RuntimeError"&&r.reference_message==="numel: integer multiplication overflow","constructor40 reference-only exact failure");only.push(i);return;}
    need(r.process==="case-"+String(i).padStart(4,"0")&&r.group_index===i&&r.reference_case_index===(i<48?i:i-48)&&r.reference_corpus===(i<48?"fixed48":"conversion12")&&r.status==="PASS","actual child/reference mapping");
    const n=countSnapshots(r);embeddedSnapshots+=n;
    if(i===44||i===45){need(r.qualification_scope==="MATCHED_BROADCAST_REFUSAL"&&r.native_status===2&&r.numerical_parity_qualified===false&&r.reference_status==="REJECTED"&&r.reference_error_type==="RuntimeError"&&r.before_owner_sha256===r.after_owner_sha256&&n===3,"two exact broadcast refusals retain complete Owner equality");refusals.push(i);return;}
    const promotion=i===46||i===47||i>=48;need(r.qualification_scope===(promotion?"PROMOTION_NUMERICAL_COMPARISON":"SAME_DTYPE_NUMERICAL_COMPARISON")&&r.native_status===0&&r.numerical_parity_qualified===true&&r.reference_status==="SUCCESS"&&n===36,"57 complete numerical actual rows");
    numerical.push(i);if(promotion)promotions.push(i);release[r.release_order]=(release[r.release_order]||0)+1;
    need(snapshotKeys.every(k=>Object.prototype.hasOwnProperty.call(r.output_capture,k))&&r.output_capture.version===0&&r.output_after_mutation.version===1&&r.output_alias_after_mutation.version===1&&r.output_survivor.version===1,"complete output snapshots preserve observed Version lifecycle");
    need(r.mutation_proxy.rank===1&&r.mutation_proxy.released===true&&r.mutation_proxy.all_original_geometry_holds_retained===true&&r.mutation_proxy.source_alias_handle===r.output_alias_handle&&r.input_version_witnesses.length===3,"legal proxy and all three input Version witnesses");
    need(r.input_version_witnesses.every(w=>Number.isSafeInteger(w.alias_before.version)&&w.alias_after.version===w.alias_before.version+1&&w.fill_returns_same_tensor===true),"actual zero-length witness Version transitions");
  });
  need(numerical.length===57&&refusals.length===2&&only.length===1&&promotions.length===14&&same(numerical,report.numerical_reference_indices)&&same(promotions,report.promotion_numerical_indices)&&same(only,report.reference_only_indices)&&same(report.unsupported_promotion_indices,[]),"complete unchanged60-case scope");
  need(same(release,{alias_then_output:29,output_then_alias:28})&&embeddedSnapshots===2058,"actual serialized snapshots and release-order evidence");
  const counts=report.counts;
  const expectedCounts={cases:59,input_triples:59,groups:59,success:57,rejected:2,dtype_promotion_refusals:0,dtype_promotion_successes:14,output_releases:57,input_releases:174,full_owner_refusals:2,mutation_aliases:57,mutation_alias_releases:57,output_mutations:57,empty_outputs:5,output_elements:1004,input_version_aliases:171,input_version_alias_releases:171,input_version_mutations:171,raw_bool_characterization_cases:9,successful_batches:57,complete_snapshot_comparisons:2469,mutation_proxy_aliases:57,mutation_proxy_alias_releases:57,mutation_proxy_mutations:57,mutation_proxy_snapshot_comparisons:228,mutation_proxy_input_witness_checks:114,mutation_proxy_lifetime_audits:57,mutation_proxy_frames:171,mutation_proxy_owner_observations:627,protocol_refusals:82,protocol_acceptances:1,protocol_outputs:1,protocol_output_releases:1,late_failure_transactions:8,input_witness_checks:289};
  for(const[k,v]of Object.entries(expectedCounts))need(counts[k]===v,"original frozen numerical denominator "+k);
  need(same(counts.by_bindings,scope.plan.by_bindings)&&same(counts.by_release_order,release)&&same(counts.by_error_type,{RuntimeError:2})&&same(counts.by_error_category,{broadcast:2})&&same(counts.by_operation,{"where.self":{success:57,rejected:2}}),"complete count dictionaries");
  need(processes.schema==="heptatorch.where1524.fixed60-native-processes.v1"&&processes.processes.length===60&&report.native_processes===60,"all60 original children");
  need(records.schema==="heptatorch.where1524.fixed60-complete-record-census.v1"&&Object.keys(records.files).length===1480&&report.record_files===1480&&!("report.json"in records.files)&&!("records.json"in records.files),"original pre-report/self1480-row census");
  const coverage=new Set(),principal=["events.json","observations.json","owner-objects.json","transport/requests.frames.bin","transport/responses.frames.bin","transport/transport.json"];
  const sums={frames:0,owner_observations:0,owner_objects:0,rollback_bytes:0,readonly_bytes:0};
  processes.processes.forEach((p,i)=>{
    const index=i<59?matrixIndices[i]:null,name=index===null?"protocol-controls":"case-"+String(index).padStart(4,"0");
    need(p.name===name&&p.path===name&&p.group_index===index&&p.exit_code===0&&p.native_sha256===report.native_sha256&&same(Object.keys(p.files).sort(),principal.slice().sort()),"original child identity and six principal records");
    for(const item of principal){const path=name+"/"+item;need(same(p.files[item],records.files[path]),"whole process/census file pin");need(!coverage.has(path),"unique principal path");coverage.add(path);}
    for(const k of Object.keys(sums))sums[k]+=p[k];
    need(p.final.descriptor_arena.full_page_storage_hold_bijection_verified===true&&Object.values(p.final.descriptor_arena.non_arena_live_tables).every(n=>n===0)&&Object.keys(p.final.geometry_holds).length===0,"original full Owner/arena terminal state");
    if(index!==null)need(p.final.group_index===index&&same(p.final.cases,[index]),"actual geometry final record");
  });
  for(const[k,v]of Object.entries(sums))need(report[k]===v,"independent complete child sum "+k);
  need(sums.frames===1888&&sums.owner_observations===5389&&sums.owner_objects===1111&&sums.rollback_bytes===58718016&&sums.readonly_bytes===526365072,"actual native totals");
  const protocol=processes.processes[59].final,plan=protocol.protocol_plan;
  need(plan.length+protocol.post_release_refusals===83&&protocol.post_release_refusals===3&&plan.filter(x=>x.late).length===8&&plan.filter(x=>x.status===0).length===1&&plan.filter(x=>x.status!==0).length+3===82,"all83 original protocols include8late");
  need(protocol.accepted_outputs.length===1&&protocol.accepted_outputs[0].label==="other-dtype-0"&&protocol.accepted_outputs[0].released===true&&protocol.accepted_outputs[0].numerical_parity_qualified===false,"protocol acceptance is separate from numerical57");
  need(owners.schema==="heptatorch.where1524.fixed60-complete-owner-manifest.v1"&&owners.objects.length===1111,"all1111 original gzip CAS objects");
  const byChild={};
  for(const item of owners.objects){need(item.path.endsWith("/"+item.file)&&item.file==="owners/"+item.sha256+".bin.gz"&&!coverage.has(item.path),"whole unique owner path");const row=records.files[item.path];need(row&&row.bytes===item.compressed_bytes&&row.sha256===item.compressed_sha256,"owner gzip byte pin matches complete census");coverage.add(item.path);const child=item.path.slice(0,item.path.indexOf("/"));byChild[child]=(byChild[child]||0)+1;}
  for(const p of processes.processes)need(byChild[p.name]===p.owner_objects,"all per-child owner objects");
  for(const name of names.filter(n=>!["report.json","records.json"].includes(n))){const row=records.files[name],inf=infos[name];need(row&&row.bytes===inf.size&&row.sha256===inf.sha256&&row.mode===inf.mode,"all nine root census entries");coverage.add(name);
    const v=inf.version.split(":"),m=row.physical_metadata;need(v[0]===integer(m[0])&&v[1]===integer(m[1])&&v[2]===integer(m[2])&&v[3]===integer(m[4])&&v[4]===integer(m[5])&&m[3]===(32768|row.mode)&&m[6]===1,"exact root physical integer identity from original SDK");
  }
  need(same([...coverage].sort(),Object.keys(records.files).sort()),"all1480 rows accounted:360 principal+1111 Owner+9 root, no ignored row");
  let censusBytes=0;for(const row of Object.values(records.files)){need(row.physical_metadata.length===7&&row.physical_metadata[2]===row.bytes&&row.physical_metadata[3]===(32768|row.mode)&&row.physical_metadata[6]===1,"all original record metadata shape");censusBytes+=row.bytes;}
  need(censusBytes===17766537,"full original1480 byte denominator");
  return {status:"PASS_COMPLETE_ORIGINAL_NATIVE17813_H_AND_ROOT_OUTPUT_RELATIONS",job_id:auth.job_id,stdout_bytes:29269,stderr_bytes:0,dual_eof:true,original_progress_rows:59,
    root_outputs:11,root_output_original_infos:11,original_H_body_files:9,known_full_body_files:2,original_successful_binary_pages:73,original_physical_read_errors_preserved:7,
    source_files:267,input_ledger_rows:3349,unchanged_historical_metadata_rows:3348,restored_target_metadata_tokens_changed:3,
    numerical_successes:57,matching_broadcast_refusals:2,reference_only_constructor_indices:[40],promotion_numerical_successes:14,
    native_children:60,frames:sums.frames,owner_observations:sums.owner_observations,owner_objects:sums.owner_objects,
    protocol_total:83,protocol_refusals:82,protocol_acceptances:1,late_included:8,
    reported_native_snapshot_comparisons:2469,serialized_actual_matrix_snapshot_objects:embeddedSnapshots,reference_snapshot_count:2007,
    original_record_census_rows:1480,entire_declared_output_population:1482,original_record_census_bytes:censusBytes,
    entire_declared_output_bytes:censusBytes+infos["report.json"].size+infos["records.json"].size,
    whole_child_record_bodies_transferred_here:false,independent_frame_Owner_decoding_pending:true,Torch_rerun:false,source_changed:false,
    no_unrelated_fill_leaf_AD_backward_or_full_upstream_qualification_claimed:true};
}
return verifyNative17813;
