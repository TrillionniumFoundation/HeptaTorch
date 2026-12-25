function parseCompleteHIA(raw,unit=false,limits=true) {
 const need=(x,m)=>{if(!x)throw Error(m);},NAME="[A-Za-z_][A-Za-z_0-9]*";
 need(typeof raw==="string","complete HIA text");
 const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(first,"source header");
 let cursor=first[0].length,exports=[];
 if(raw.startsWith("exports(",cursor)){const end=raw.indexOf(")\n",cursor);need(end>=0,"exports end");exports=raw.slice(cursor+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(x=>new RegExp("^"+NAME+"$").test(x)),"exports");cursor=end+2;}
 need(Boolean(exports.length)===unit,"exports domain");
 const definitions={},imports={},signatures={},calls={},callSites={},order=[],offsets={};
 const HEADER=new RegExp("fn ("+NAME+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\\n","y");
 while(cursor<raw.length){HEADER.lastIndex=cursor;const m=HEADER.exec(raw);need(m,"top-level at "+cursor);
 const name=m[1];need(!Object.hasOwn(signatures,name),"duplicate "+name);
 const params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
 need(params.every(x=>new RegExp("^"+NAME+":"+NAME+"$").test(x)),"params");need(params.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"signature limits");
 signatures[name]=[params.map(x=>x.split(":")[1]),results,effects.slice().sort()];
 if(m[5]==="external()"){imports[name]=signatures[name];cursor=HEADER.lastIndex;continue;}
 const end=raw.indexOf("\nend\n",HEADER.lastIndex);need(end>=0,"function end "+name);
 const body=raw.slice(cursor,end+5),blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
 need(blocks.length>0&&blocks.length<=256,"block count "+name);need(blocks.every(x=>!x[1]||x[1].split(",").length<=16),"block parameters");
 const sites=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
 need(sites.length===body.split(" = call(").length-1,"call grammar "+name);
 definitions[name]=body;offsets[name]=cursor;calls[name]=Array.from(new Set(sites));callSites[name]=sites;order.push(name);cursor=end+5;
 }
 need(order.length>0,"empty definitions");need(exports.every(n=>Object.hasOwn(definitions,n)),"export not defined");
 need(unit||Object.keys(imports).length===0,"aggregate import");
 const stats={functions:order.length,signatures:Object.keys(signatures).length,imports:Object.keys(imports).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:raw.split(" = ").length-1,source_bytes:raw.length};
 if(unit&&limits)need(stats.source_bytes<=1048576&&stats.signatures<=256&&stats.blocks<=2560&&stats.instructions<=8192,"unit cap");
 if(unit)for(const name of order)need(calls[name].every(t=>Object.hasOwn(signatures,t)),"undeclared call "+name);
 return {header:first[0],exports,definitions,imports,signatures,calls,callSites,order,offsets,stats};
}
function completePythonDefinitions(raw){
 const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[],st=[];let offset=0,quote=null,triple=false,depth=0,continued=false;
 for(const line of lines){
  const wasOpen=quote!==null||depth!==0||continued;
  if(!wasOpen&&line.trim()&&!line.trimStart().startsWith("#")){
   if(/^\t/.test(line))throw Error("tab-indented Python outside declared source subset");
   st.push({offset,indent:/^ */.exec(line)[0].length,line});
  }
  continued=false;let last="";
  for(let i=0;i<line.length;i++){const c=line[i];
   if(quote){if(c==="\\"){i++;continue;}if(triple){if(line.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}}else if(c===quote)quote=null;continue;}
   if(c==="#")break;
   if(c==="'"||c==='"'){quote=c;triple=line.slice(i,i+3)===c.repeat(3);if(triple)i+=2;continue;}
   if("([{".includes(c))depth++;else if(")]}".includes(c))depth--;
   if(!/\s/.test(c))last=c;
  }
  if(depth<0)throw Error("unbalanced known Python source");
  continued=!quote&&last==="\\";
  offset+=line.length;
 }
 if(quote||depth||continued)throw Error("incomplete known Python source");
 const parents=[],counts={},result=[];
 for(let i=0;i<st.length;i++){const s=st[i],m=/^ *(?:(async) )?(def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/.exec(s.line);
  if(!m)continue;while(parents.length&&parents.at(-1).indent>=s.indent)parents.pop();
  const base=[...parents.map(x=>x.name),m[3]].join("."),occ=(counts[base]=(counts[base]||0)+1),name=base+(occ>1?"#"+occ:"");
  let start=s.offset,k=i-1;while(k>=0&&st[k].indent===s.indent&&/^ *@/.test(st[k].line)){start=st[k].offset;k--;}
  let end=raw.length;for(let j=i+1;j<st.length;j++){if(st[j].indent<=s.indent){end=st[j].offset;break;}}
  while(end>start&&/\s/.test(raw[end-1]))end--;
  if(raw[end]==="\n")end++;
  result.push({name,base,kind:m[2],indent:s.indent,start,end,body:raw.slice(start,end)});
  parents.push({name:m[3],indent:s.indent});
 }
 return result;
}

function parseAggregate(raw){
 const first=/^hia-asm\.v1 hepta\.hia\.program\.v8 [^\n]+\n/.exec(raw);if(!first)throw Error("header");
 const defs={},order=[];let cursor=first[0].length;
 const re=/fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([^)\n]+)\)\n/y;
 while(cursor<raw.length){re.lastIndex=cursor;const m=re.exec(raw);if(!m)throw Error("unparsed at "+cursor+" "+raw.slice(cursor,cursor+90));const end=raw.indexOf("\nend\n",re.lastIndex);if(end<0)throw Error("end "+m[1]);const body=raw.slice(cursor,end+5);if(defs[m[1]])throw Error("duplicate");const sig={params:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],results:m[3]?m[3].split(","):[],effects:m[4].split(",")};defs[m[1]]={body,header:m[0],sig,offset:cursor,blocks:(body.match(/^block /gm)||[]).length,instructions:(body.match(/ = /g)||[]).length,calls:[...body.matchAll(/ = call\([^\n]*\) \{"function":"([^"]+)"\}/g)].map(x=>x[1])};order.push(m[1]);cursor=end+5;}
 return {header:first[0],defs,order};
}
function parseUnit(raw){
 const need=(x,m)=>{if(!x)throw Error(m);};
 const h=/^hia-asm\.v1 hepta\.hia\.program\.v8 (\w+)\nexports\(([^)]*)\)\n/.exec(raw);need(h,"complete unit header/exports");
 const exports=h[2].split(",");need(new Set(exports).size===exports.length,"unique exports");
 const defs={},imports={},signatures={},order=[],import_order=[];let cursor=h[0].length;
 const re=/fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\(([^)\n]+)\))\n/y;
 while(cursor<raw.length){re.lastIndex=cursor;const m=re.exec(raw);need(m,"complete unit top-level at "+cursor);need(!signatures[m[1]],"unique unit function");
 const params=m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(",").sort():[];need(params.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"ABI counts");const sig={params,results,effects};signatures[m[1]]=sig;
 if(m[5]==="external()"){imports[m[1]]={header:m[0],sig};import_order.push(m[1]);cursor=re.lastIndex;continue;}
 const end=raw.indexOf("\nend\n",re.lastIndex);need(end>=0,"complete end");const body=raw.slice(cursor,end+5),blockHeaders=[...body.matchAll(/^block \w+\(([^)]*)\)\n/gm)];
 need(blockHeaders.length>0&&blockHeaders.length<=256&&blockHeaders.every(x=>!x[1]||x[1].split(",").length<=16),"block ABI/count");
 const calls=[...body.matchAll(/ = call\([^\n]*\) \{"function":"([^"]+)"\}/g)].map(x=>x[1]);need(calls.length===(body.match(/ = call\(/g)||[]).length,"complete call parse");
 defs[m[1]]={body,header:m[0],sig,blocks:blockHeaders.length,instructions:(body.match(/ = /g)||[]).length,calls};order.push(m[1]);cursor=end+5;
 }
 need(exports.every(n=>defs[n]),"exports locally defined");need(order.every(n=>defs[n].calls.every(c=>signatures[c])),"all callees declared");
 return {name:h[1],header:h[0],exports,defs,imports,signatures,order,import_order,blocks:order.reduce((s,n)=>s+defs[n].blocks,0),instructions:order.reduce((s,n)=>s+defs[n].instructions,0)};
}
function auditBodies(defs,names){
 const need=(v,m)=>{if(!v)throw Error(m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),results=[];
 function split(raw){const head=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(raw);need(head,"complete function");const ms=[...raw.matchAll(/^block (\w+)\(([^)]*)\)\n/gm)],blocks={};for(let i=0;i<ms.length;i++){const m=ms[i],end=i+1<ms.length?ms[i+1].index:raw.length-4;const body=raw.slice(m.index,end);blocks[m[1]]={body,params:m[2]?m[2].split(",").map(x=>x.split(":")):[],lines:raw.slice(m.index+m[0].length,end).trimEnd().split("\n")};}return{head:head[0],params:head[2]?head[2].split(",").map(x=>x.split(":")):[],results:head[3]?head[3].split(","):[],entry:head[5],blocks,order:ms.map(x=>x[1])};}
 for(const name of names){const P=split(defs[name].body),graph={},preds={},calls=[],used=new Set();for(const n of P.order)preds[n]=[];
  need(same(P.blocks[P.entry].params,P.params),"entry params");
  for(const n of P.order){const b=P.blocks[n],env=new Map(b.params);need(env.size===b.params.length&&b.params.length<=16,"block params");for(const [k,t] of b.params){need(!used.has(k),"whole SSA param "+k);used.add(k);}
   const get=k=>{need(env.has(k),"local defined "+name+"."+n+" "+k);return env.get(k);};
   for(const line of b.lines.slice(0,-1)){const m=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);need(m,"complete instruction "+line);const [,dst,ty,op,argsText,attrText]=m,args=argsText?argsText.split(","):[],ts=args.map(get),attrs=attrText?JSON.parse(attrText):{};
    need(!used.has(dst),"whole SSA value "+dst);used.add(dst);
    if(op==="call"){const sig=defs[attrs.function]?.sig;need(sig&&same(sig.params,ts)&&same(sig.results,[ty]),"exact call ABI "+attrs.function);calls.push({block:n,function:attrs.function,arguments:ts,returns:ty});}
    else if(op==="const"){need(args.length===0&&Object.keys(attrs).join()==="value"&&((ty==="u64"&&Number.isSafeInteger(attrs.value)&&attrs.value>=0)||(ty==="bool"&&typeof attrs.value==="boolean")),"typed const");}
    else if(op.startsWith("compare."))need(ty==="bool"&&ts.length===2&&ts[0]===ts[1]&&ts[0]==="u64","typed compare");
    else if(op.startsWith("bool."))need(ty==="bool"&&ts.length===(op==="bool.not"?1:2)&&ts.every(t=>t==="bool"),"typed bool");
    else if(op==="select")need(ts.length===3&&ts[0]==="bool"&&ts[1]===ty&&ts[2]===ty,"typed select");
    else if(op.startsWith("int.")||op.startsWith("bit."))need(ty==="u64"&&ts.length===2&&ts.every(t=>t==="u64"),"typed integer");
    else throw Error("unhandled instruction "+op);
    env.set(dst,ty);
   }
   const term=b.lines.at(-1),ret=/^  ret\(([^)]*)\)$/.exec(term);if(ret){need(same(ret[1]?ret[1].split(",").map(get):[],P.results),"typed return");graph[n]=[];continue;}
   const match=/^  (?:jump (\w+)\(([^)]*)\)|branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\))$/.exec(term);need(match,"complete terminator");const edges=match[1]?[[match[1],match[2]]]:[[match[4],match[5]],[match[6],match[7]]];if(match[3])need(get(match[3])==="bool","typed branch");graph[n]=edges.map(e=>e[0]);
   for(const [to,av]of edges){need(P.blocks[to]&&same(av?av.split(",").map(get):[],P.blocks[to].params.map(x=>x[1])),"typed complete edge");preds[to].push(n);}
  }
  const reached=new Set(),visit=n=>{if(reached.has(n))return;reached.add(n);for(const to of graph[n])visit(to);};visit(P.entry);need(reached.size===P.order.length,"all blocks reachable");
  const dom={};for(const n of P.order)dom[n]=new Set(n===P.entry?[n]:P.order);let change=true;while(change){change=false;for(const n of P.order){if(n===P.entry)continue;const d=new Set([n,...P.order.filter(v=>preds[n].every(p=>dom[p].has(v)))]);if(!same([...d].sort(),[...dom[n]].sort())){dom[n]=d;change=true;}}}
  results.push({name,blocks:P.order.length,complete_call_ABIs:calls,reachable_all:true,SSA_edge_and_return_types:true,calculate_dominators:name==="reduce"?[...dom.sum32_scalar_calculate].sort():null});
 }
 return results;
}


async function runMainF32Current86ConvReview(IO,H) {
 const INPUT={"path":"continuation/main_f32_current86_conv_pair_v1/input.json","blob_sha":"94dcf6ee8bb0e09692a4560fb4c069ad2f94d410","bytes":140447,"sha256":"0739604b411e0e2d2c0e9b93403347794df7c35775feab19843046e785ef527b"},PARENT_PROOFS={"review":{"path":"continuation/main_f32_current86_fourteen_forward_v1/review_source.js","blob_sha":"e0aa69d34ad1d2ab0d951f73d40dd25df41fd3ff","bytes":29335,"sha256":"0dca8509ae518f525f90056b4a79fc9a0ea8d1bfdd6ab1803befd45907937606"},"finding":{"path":"continuation/main_f32_current86_fourteen_forward_v1/complete-hosted-finding.json","blob_sha":"818ef6d36161e8536bcf62ce69cb3ad98e395569","bytes":169668,"sha256":"7d6949c8f56c50ca869fd6adb9d506886622a9706f34e20ea2a2cd494a15a0bb"},"entry":{"path":"continuation/main_f32_current86_fourteen_forward_v1/review_entry.js","blob_sha":"db5ad5157e16f83045847b2181224bffa6532fce","bytes":1513,"sha256":"6254ab528d9e7cd0f98a9c938dc4f7ea6b2509c2839e096e0273de768e748fe3"},"entry_API":"Function(entryRaw)()(IO,H)"},SEMANTIC_PEER=[{"path":"continuation/main_f32_current86_conv_pair_v1/peer-source-semantics-v1/review_source.js","blob_sha":"9734b3683ad9edd9c354f4c6f82ba3ea1ff92952","bytes":65530,"sha256":"eab2d593983bdb6d4dda118effba7631bcedfcc14e63ebb03de219338cd2b5a5"},{"path":"continuation/main_f32_current86_conv_pair_v1/peer-source-semantics-v1/findings.json","blob_sha":"acd28d43802ab3f9fb8351565a74872934fe56cc","bytes":201320,"sha256":"d9dca3c3aad0857e4822a7699c77ae39c633efd87c1277e6a614eab5618e9d0f"},{"path":"continuation/main_f32_current86_conv_pair_v1/peer-source-semantics-v1/replay_review.js","blob_sha":"0af2e80ffcc371a07fe542cde7e8be4c8cd0c701","bytes":1067,"sha256":"135e8685ae9104145932af7562fb8a8fe8ccd097b4d0d9a381482d431e20833e"}],PLACEMENT={"path":"continuation/main_f32_current86_conv_pair_v1/original-capsule-paths.json","blob_sha":"dd37379f199eddb631619aad72c5bb12b9c2ec92","bytes":22558,"sha256":"763c289c056be05cb20fbacff8ea68adcd0dc7373e6b4974c6db0bff48e08cbd"};
 const baseH=H,memo=new Map();
 H={...H,identity(raw){if(!memo.has(raw))memo.set(raw,baseH.identity(raw));return memo.get(raw);}};
 const checks=[],reads=new Map(),raws=new Map();
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return equal(x,y)&&x.every(k=>equal(a[k],b[k]));}return false;}
 const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
 function sorted(v){if(Array.isArray(v))return v.map(sorted);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])]));return v;}
 const encode=v=>JSON.stringify(sorted(v),null,2)+"\n";
 async function read(pin){const raw=await IO.read(pin);if(!equal(H.identity(raw),id3(pin)))throw Error("complete three-identity read:"+pin.path);reads.set(pin.path+"\0"+pin.blob_sha,pin);raws.set(pin.path,raw);return raw;}
 const I=JSON.parse(await read(INPUT));
 for(const p of [PARENT_PROOFS.review,PARENT_PROOFS.finding,PARENT_PROOFS.entry])await read(p);
 const priorEvidence=JSON.parse(raws.get(PARENT_PROOFS.finding.path));
 need(priorEvidence.status==="PASS_COMPLETE_FOURTEEN_FORWARD_SOURCE_COMPOSITION_HOSTED_REVIEW"&&priorEvidence.check_count===44162&&priorEvidence.whole_read_count===359,"complete prior4395 sealed evidence; prior entry not reexecuted");
 for(const p of SEMANTIC_PEER)await read(p);
 const peer=JSON.parse(raws.get(SEMANTIC_PEER[1].path));
 need(peer.status==="PASS_EXACT_SINGLE_PREREQUISITE_AND_SOURCE_COMPOSITION"&&peer.checks===126609&&peer.whole_inputs.count===96,"complete independent Conv semantic evidence; peer entry not reexecuted");
 const place=JSON.parse(await read(PLACEMENT));
 need(place.files.length===38&&place.all_original_paths_explicitly_in_publication===true&&place.current_branch_presence_claimed===false,"all38 complete original capsule paths are publication inputs");
 need(I.schema==="heptatorch.main-f32-current86-adamw-fourteen-conv-pair.input.v1"&&I.profile==="main-f32-current86-adamw-fourteen-conv-pair-public-source-v1","fixed independent source profile");
 need(I.files.length===397&&I.file_count===397&&new Set(I.files.map(p=>p.path)).size===397&&I.python_files===48&&I.files.filter(p=>p.path.endsWith(".py")).length===48&&I.full_file_bytes===I.files.reduce((n,p)=>n+p.bytes,0),"complete397 fixed runtime census");
 for(let i=0;i<I.files.length;i+=8){const pins=I.files.slice(i,i+8),rows=await Promise.allSettled(pins.map(read));for(let j=0;j<pins.length;j++){if(rows[j].status!=="fulfilled")throw rows[j].reason;need(equal(H.identity(rows[j].value),id3(pins[j])),"whole runtime:"+pins[j].path);}}
 const fixed=pin=>{const raw=raws.get(pin.path);need(typeof raw==="string"&&equal(H.identity(raw),id3(pin)),"fixed role:"+pin.path);return raw;};
 const D=JSON.parse(fixed(I.derivation)),FI=JSON.parse(fixed(I.parent_input)),FD=JSON.parse(fixed(FI.derivation));
 const AI=JSON.parse(fixed(FI.parent_input)),AD=JSON.parse(fixed(AI.derivation)),CI=JSON.parse(fixed(AI.parent_input)),CD=JSON.parse(fixed(CI.derivation)),SI=JSON.parse(fixed(CI.parent_input)),SD=JSON.parse(fixed(SI.derivation)),RI=JSON.parse(fixed(FD.original_recovery_input));
 need(equal(I.parent_program,FI.program)&&equal(D.parent_input,I.parent_input)&&equal(D.parent_program,I.parent_program)&&equal(D.parent_ready,I.parent_ready)&&equal(D.parent_derivation,FI.derivation),"exact complete4395 producer/input/READY binding");
 for(const pin of FI.files)need(equal(I.files.find(p=>p.path===pin.path),pin),"every frozen4395 runtime pin retained");
 need(equal(D.source82_before,FD.source82_after)&&equal(D.client14,FD.client14)&&equal(D.before_runtime,FD.after_runtime),"separate complete current82/public14 domains");
 need(equal(D.original14_limits,I.original14_limits)&&Object.keys(D.original14_limits).length===14,"all14 original limits retained");
 const seed=JSON.parse(fixed(D.root_seed));
 need(equal(seed.source_metrics.runtime,D.after_runtime)&&seed.all14_public_clients_unchanged===true&&seed.all63_other_units_unchanged===true,"complete fixed4396 root seed");
 const originals=Object.fromEntries(Object.entries(D.original_capsule_files).map(([p,pin])=>[p,fixed(pin)]));
 need(Object.keys(originals).length===38&&Object.keys(originals).every(p=>{const row=place.files.find(x=>x.path===p);return row&&row.mode==="100644"&&equal(id3(row),H.identity(originals[p]));}),"all38 full original bodies and exact placement identities");
 const cap=Object.fromEntries(Object.entries(originals).filter(([p])=>p.startsWith(D.original_conv_capsule_prefix)).map(([p,b])=>[p.slice(D.original_conv_capsule_prefix.length),b]));
 const cfg=Object.fromEntries(Object.entries(originals).filter(([p])=>p.startsWith(D.original_cfg_capsule_prefix)).map(([p,b])=>[p.slice(D.original_cfg_capsule_prefix.length),b]));
 const E=JSON.parse(cap["SOURCE_INDEX.json"]),CE=JSON.parse(cfg["SOURCE_INDEX.json"]),V=E.variants["conv-pair"],CV=CE.variants["ten-transparent-cfg"];
 need(equal(E.limits,D.original14_limits)&&equal(CE.limits,E.limits)&&equal(Object.keys(E.variants),["conv-pair"])&&equal(Object.keys(CE.variants),["ten-transparent-cfg"]),"two original capsule domains and limits");
 need(equal(E.parent82,CV.after82)&&equal(E.parent14,CE.parent14)&&cap["TRANSPARENT_CFG_TRANSFORM.py"]===cfg["TRANSFORM.py"],"original ten-CFG provenance is separate and full transform copies identical");
 for(const[rel,pin]of Object.entries(E.parent.entrypoints))need(equal({bytes:cfg[rel].length,sha256:H.identity(cfg[rel]).sha256},pin),"original full CFG entrypoint:"+rel);
 const RUNTIME="tools/current_runtime/source/runtime.hepta",MANIFEST="tools/current_runtime/source/manifest.json",UP="tools/current_runtime/source/",UNIT=UP+"units/scan3920v1_19.hepta",CORE="conv2d_tracking_core_r46_v1",FIRST="conv_first_geometry",HELPER="capacity_f32_conv2d_forward_body_r46_v1";
 const originalManifest=JSON.parse(fixed(RI.history.export_manifest)),base={};
 for(const[name,row]of Object.entries(originalManifest.domains.parent82)){
  let offset=0;const chunks=[];
  for(const part of row.parts){need(part.offset===offset,"complete original source interval:"+name);const pin=RI.parts[part.blob_sha];need(pin&&equal(id3(pin),id3(part)),"fixed original part identity");chunks.push(fixed(pin));offset+=part.bytes;}
  const raw=chunks.join("");need(offset===row.original.bytes&&equal(H.identity(raw),id3(row.original))&&equal(H.identity(raw),FD.original_main_source82[name]),"complete original source body:"+name);base[name]=raw;
 }
 const parts=JSON.parse(fixed(D.source4393_parts));let offset=0;
 const aggregate=parts.parts.map((row,i)=>{need(row.ordinal===i&&row.byte_offset===offset,"complete4393 part order");const raw=fixed(row.pin);offset+=row.pin.bytes;return raw;}).join("");
 need(equal(H.identity(aggregate),SD.after_runtime)&&offset===SD.after_runtime.bytes,"complete4393 aggregate from22 physical parts");
 base[RUNTIME]=aggregate;
 for(const row of SD.after_file_pins.units)base[row.source_path]=fixed(row.pin);
 base["tools/current_runtime/build.py"]=fixed(SD.after_file_pins.builder);base[MANIFEST]=fixed(SD.after_file_pins.manifest);
 function replace(raw,b,a,label){need(b&&a&&b!==a&&raw.split(b).length===2,"unique whole before:"+label);const result=raw.replace(b,a);need(result.split(a).length===2&&result.replace(a,b)===raw,"whole local inverse:"+label);return result;}
 for(const d of [AD,FD]){
  const original=base[RUNTIME];
  for(const row of d.changed_functions)base[RUNTIME]=replace(base[RUNTIME],fixed(row.before),fixed(row.after),"complete ancestor:"+row.name);
  const added=d.added_functions||[d.added_function];for(const row of added)base[RUNTIME]+=fixed(row.definition);
  need(equal(H.identity(base[RUNTIME]),d.after_runtime),"whole retained ancestor aggregate");
  let inverse=base[RUNTIME];for(const row of added.slice().reverse()){const b=fixed(row.definition);need(inverse.endsWith(b),"whole ancestor helper tail");inverse=inverse.slice(0,-b.length);}for(const row of d.changed_functions.slice().reverse())inverse=replace(inverse,fixed(row.after),fixed(row.before),"whole ancestor inverse:"+row.name);
  need(inverse===original,"whole ancestor aggregate inverse");
  for(const row of d.after_files)if(row.domain!=="client14")base[row.source_path]=fixed(row.pin);
  for(const[n,b]of Object.entries(base))need(equal(H.identity(b),d.source82_after[n]),"full ancestor source identity:"+n);
 }
 const before=base;
 need(equal(H.identity(before[RUNTIME]),D.before_runtime)&&Object.keys(before).length===82,"complete4395 parent before Conv composition");
 const clients={};for(const row of CD.after_files)clients[row.name]=fixed(row.pin);
 for(const row of AD.after_files)if(row.domain==="client14")clients[row.source_path]=fixed(row.pin);
 need(Object.keys(clients).length===14,"complete14 public modules");
 for(const[n,b]of Object.entries(clients))need(equal(H.identity(b),D.client14[n]),"whole unchanged public module:"+n);
 const old=parseCompleteHIA(before[RUNTIME],false,false),after={...before},pre=D.prerequisite;
 need(old.stats.functions===4395&&old.stats.blocks===44885&&old.stats.instructions===209214,"complete4395 source population");
 need(pre.name===CORE&&pre.owner==="scan3920v1_19"&&pre.actual_selected_function_count===1&&pre.other9_CFG_functions_not_applied===true,"exact single transparent prerequisite");
 const preBefore=fixed(pre.before),preAfter=fixed(pre.after);
 need(preBefore===old.definitions[CORE]&&preAfter===cap[V.changed[CORE].before.path],"complete original core matches current and projected Conv input");
 for(const rel of [RUNTIME,UNIT])after[rel]=replace(after[rel],preBefore,preAfter,"only core prerequisite:"+rel);
 need(equal(D.changed_functions.map(x=>x.name),[CORE,FIRST])&&D.added_function.name===HELPER,"only two changed functions plus helper");
 for(const row of D.changed_functions){const b=fixed(row.before),t=fixed(row.transform_before),a=fixed(row.after);need(b===old.definitions[row.name]&&t===cap[V.changed[row.name].before.path]&&a===cap[V.changed[row.name].after.path],"exact complete Conv body:"+row.name);for(const rel of [RUNTIME,UNIT])after[rel]=replace(after[rel],t,a,"Conv replacement:"+row.name);}
 const helper=fixed(D.added_function.definition);need(helper===cap[V.added[HELPER].function.path]&&!(HELPER in old.definitions),"complete new helper exact original");
 for(const rel of [RUNTIME,UNIT])after[rel]+=helper;
 need(D.unit_header_operations.length===1,"one complete unit prefix operation");
 for(const row of D.unit_header_operations){need(row.count===1&&after[UNIT].startsWith(row.before),"complete physical unit prefix");after[UNIT]=replace(after[UNIT],row.before,row.after,"complete unit prefix");}
 const mf=JSON.parse(before[MANIFEST]);mf.name+=D.manifest_name_suffix;
 for(const k of ["functions","blocks","instructions"])mf.runtime[k]=D.after_counts[k];
 mf.runtime.sha256=H.identity(after[RUNTIME]).sha256;for(const u of mf.units)u.sha256=H.identity(after[UP+u.path]).sha256;after[MANIFEST]=encode(mf);
 for(const row of D.after_files)need(after[row.source_path]===fixed(row.pin),"complete root-seed physical file:"+row.source_path);
 for(const[n,b]of Object.entries(after))need(equal(H.identity(b),D.source82_after[n]),"complete4396 source identity:"+n);
 for(const p of [peer.fixed_input.after_unit,peer.fixed_input.after_manifest]){const raw=await read(p);need(raw===after[p.path.endsWith("manifest.json")?MANIFEST:UNIT],"whole independent peer after alias:"+p.path);}
 need(equal(D.source82_after,peer.source82.after)&&equal(D.client14,peer.public_client14_descriptors_unchanged),"independent peer full82/public14 identities");
 const changed=Object.keys(before).filter(n=>before[n]!==after[n]).sort();
 need(equal(changed,[...D.changed_source_paths].sort())&&changed.length===3&&82-changed.length===79,"exact3 changed and79 preserved source files");
 for(const rel of [RUNTIME,UNIT]){let inv=after[rel];if(rel===UNIT)for(const row of D.unit_header_operations.slice().reverse())inv=replace(inv,row.after,row.before,"unit prefix inverse");need(inv.endsWith(helper),"complete appended helper inverse");inv=inv.slice(0,-helper.length);for(const row of D.changed_functions.slice().reverse())inv=replace(inv,fixed(row.after),fixed(row.transform_before),"complete Conv inverse:"+row.name);inv=replace(inv,preAfter,preBefore,"single prerequisite inverse");need(inv===before[rel],"whole candidate inverse to4395:"+rel);}
 const candidate=parseCompleteHIA(after[RUNTIME],false,false);
 need(candidate.stats.functions===4396&&candidate.stats.blocks===44831&&candidate.stats.instructions===208993&&equal(H.identity(after[RUNTIME]),D.after_runtime),"complete4396 aggregate/counts");
 let retained=0;const changes=new Set([CORE,FIRST]);
 for(const n of old.order){need(equal(old.signatures[n],candidate.signatures[n])&&old.definitions[n].split("\n",1)[0]===candidate.definitions[n].split("\n",1)[0],"all old whole ABI:"+n);if(!changes.has(n)){need(old.definitions[n]===candidate.definitions[n],"whole unchanged function:"+n);retained++;}}
 need(retained===4393&&equal(candidate.order,[...old.order,HELPER]),"complete4393 other bodies and original ordering");
 for(const row of D.original9_current86_changes)need(equal(H.identity(candidate.definitions[row.name]),row.after),"complete retained current86 repair:"+row.name);
 need(old.definitions.reduce===candidate.definitions.reduce&&before[D.whole_fourteen_Silu_unit.source_path]===after[D.whole_fourteen_Silu_unit.source_path],"whole AdamW reduce and4395 Silu retained");
function treeState(tree,runtime){
  const manifest=JSON.parse(tree[MANIFEST]),units={},owners={},providers={},dependencies={},records=[];let external=0;
  need(manifest.units.length===64&&manifest.units[0].name==="rng03"&&manifest.units.at(-1).name==="owners","complete64 original ordered modules");
  for(const u of manifest.units){
   const body=tree[UP+u.path],p=parseCompleteHIA(body,true);
   need(H.identity(body).sha256===u.sha256,"whole manifest unit identity:"+u.name);
   units[u.name]={exports:p.exports,imports:p.imports,signatures:p.signatures,callSites:p.callSites};
   for(const n of p.exports){need(!providers[n],"unique global export:"+n);providers[n]={owner:u.name,sig:p.signatures[n]};}
   if(!["rng03","owners"].includes(u.name))for(const n of p.order){need(!owners[n]&&p.definitions[n]===runtime.definitions[n],"unique full core owner:"+n);owners[n]=u.name;}
   let x=0;for(const sites of Object.values(p.callSites))for(const target of sites)if(target in p.imports)x++;
   external+=x;records.push({name:u.name,path:u.path,identity:H.identity(body),counts:p.stats,external_calls:x});
  }
  need(equal(Object.keys(owners).sort(),[...runtime.order].sort()),"all complete runtime functions owned exactly once");
  for(const[name,p]of Object.entries(units)){
   const deps=new Set;for(const[target,sig]of Object.entries(p.imports)){const found=providers[target];need(found&&found.owner!==name&&equal(found.sig,sig),"complete import ABI/effects:"+name+"/"+target);deps.add(found.owner);}
   dependencies[name]=[...deps].sort();
  }
  const done=new Set,layers=[];while(done.size<64){const next=manifest.units.map(u=>u.name).filter(n=>!done.has(n)&&dependencies[n].every(k=>done.has(k)));need(next.length>0,"original module DAG admits next layer");layers.push(next);for(const n of next)done.add(n);}
  return {units,owners,dependencies,layers,external,records};
 }

 const A=treeState(before,old),B=treeState(after,candidate);
 need(A.external===24285&&B.external===24247&&equal(A.dependencies,B.dependencies)&&equal(B.dependencies,D.module_plan.dependencies),"full source24247 calls and unchanged64 dependency edges");
 need(equal(B.records,D.module_plan.complete_units)&&equal(B.layers,D.module_plan.topological_layers),"complete64 fixed module records and DAG layers");
 for(const name of Object.keys(A.units)){
  const a=A.units[name],b=B.units[name];
  need(equal(a.imports,b.imports),"all original imports and effects preserved:"+name);
  for(const target of Object.keys(a.signatures))need(equal(a.signatures[target],b.signatures[target]),"complete old module ABI:"+name+"/"+target);
  if(name==="scan3920v1_19")need(equal(b.exports,[...a.exports,HELPER]),"original unit19 exports with helper appended");
  else need(equal(a.exports,b.exports)&&before[UP+"units/"+name+".hepta"]===after[UP+"units/"+name+".hepta"],"all63 other whole units unchanged:"+name);
 }
 for(const n of old.order)need(A.owners[n]===B.owners[n],"all4395 old function owners:"+n);
 need(B.owners[HELPER]==="scan3920v1_19","new helper same owner");
 const unit=B.records.find(x=>x.name==="scan3920v1_19");
 need(unit.counts.functions===105&&unit.counts.imports===112&&unit.counts.signatures===217&&unit.counts.blocks===1053&&unit.counts.instructions===4887&&unit.external_calls===799,"actual whole unit19 capacity and799 external calls");
 const specs=JSON.parse(cfg[CV.specifications.path]),selected=specs.filter(x=>x.name===CORE),cfgEffect=JSON.parse(fixed(pre.effect)),cfgScope=JSON.parse(fixed(pre.scope)),scope=JSON.parse(cap[V.scope.path]),effect=JSON.parse(cap[V.effect.path]);
 need(specs.length===10&&equal(specs.map(x=>x.name).sort(),Object.keys(CV.changed).sort())&&selected.length===1&&selected[0].gate==="b4"&&equal(selected[0].tensor_parameters,["v1","v2"]),"whole ten original specifications; only core selected");
 need(cfgEffect.whole_before===preBefore&&cfgEffect.whole_after===preAfter&&cfgEffect.complete_function_inverse===true,"complete original core proof exact original bodies");
 need(equal(effect.original_inputs,{[CORE]:{bytes:preAfter.length,sha256:H.identity(preAfter).sha256},[FIRST]:{bytes:old.definitions[FIRST].length,sha256:H.identity(old.definitions[FIRST]).sha256}})&&effect.complete_helper===helper,"whole Conv effect binds the actual predecessor and helper");
 need(equal(effect.whole_changed_function_inverse[CORE],{before:preAfter,after:candidate.definitions[CORE]})&&equal(effect.whole_changed_function_inverse[FIRST],{before:old.definitions[FIRST],after:candidate.definitions[FIRST]}),"complete two original Conv before/after bodies embedded in effect");
 need(effect.fixed_mode_projections[CORE].fixed_mode===0&&effect.fixed_mode_projections[FIRST].fixed_mode===1&&equal(Object.keys(effect.complete_divergences),["b40","b44","b48"]),"exact modes and all three original divergence blocks retained");
 need(effect.explicit_phase_order[0]==="frozen ten-function transparent CFG source-v2"&&D.source_projection_boundaries.original_effect_explicit_phase_order_text_is_historical===true,"historical phase text explicitly distinguished from actual single-core prerequisite");
 for(const name of Object.keys(CV.changed).filter(n=>n!==CORE))need(old.definitions[name]===candidate.definitions[name],"other9 CFG bodies not applied:"+name);
 const sigRepr=sig=>"("+sig.map(items=>"("+items.map(x=>"b'"+x+"'").join(", ")+(items.length===1?",":"")+")").join(", ")+")";
 const actualCfg={};
 for(const name of old.order)if(old.callSites[name].includes(CORE))actualCfg[A.owners[name]+"::"+name]={function:{bytes:old.definitions[name].length,sha256:H.identity(old.definitions[name]).sha256},call_count:old.callSites[name].filter(x=>x===CORE).length,typed_ABI:sigRepr(old.signatures[name])};
 need(equal(actualCfg,cfgScope.all_actual_unit_callers)&&cfgScope.typed_ABI===sigRepr(old.signatures[CORE]),"complete original core caller scope and ABI");
 const actualCallers={};
 for(const target of [CORE,FIRST]){
  actualCallers[target]={};
  for(const name of old.order)if(old.callSites[name].includes(target)){
   const body=old.definitions[name];
   actualCallers[target][A.owners[name]+"::"+name]={function:{bytes:body.length,sha256:H.identity(body).sha256},calls:old.callSites[name].filter(x=>x===target).length,ABI_literal:sigRepr(old.signatures[name])};
   need(body===candidate.definitions[name]&&body===cap[V.scope_functions[name].path],"whole original Conv caller retained:"+name);
  }
 }
 need(equal(actualCallers,scope.all_actual_callers),"full actual Conv caller population/counts/ABIs");
 for(const[name,pin]of Object.entries(scope.guards))need(old.definitions[name]===candidate.definitions[name]&&old.definitions[name]===cap[V.scope_functions[name].path]&&equal({bytes:old.definitions[name].length,sha256:H.identity(old.definitions[name]).sha256},pin),"whole Conv guard retained:"+name);
 const helperCallers=candidate.order.filter(n=>candidate.callSites[n].includes(HELPER)).sort();
 need(equal(helperCallers,[CORE,FIRST].sort()),"only two fixed-mode helper callers");
 const defs=Object.fromEntries(candidate.order.map(n=>[n,{body:candidate.definitions[n],sig:{params:candidate.signatures[n][0],results:candidate.signatures[n][1],effects:candidate.signatures[n][2]}}]));
 const typed=auditBodies(defs,D.scope_typed_functions);
 need(equal(typed,peer.typed_complete_functions),"nine complete typed/call/edge/reachability scopes match sealed peer");
 for(const row of typed)for(const call of row.complete_call_ABIs)need(candidate.signatures[call.function][2].every(e=>candidate.signatures[row.name][2].includes(e)),"complete scoped call effects:"+row.name+"/"+call.function);
 const prefixProof=JSON.parse(cap[V.arbitrary_zero_nonzero_proofs.path]);
 need(equal(effect.independent_literal_zero_prefixes,prefixProof)&&prefixProof[CORE].all_success_values_abstract_nonzero===true&&prefixProof[FIRST].all_success_values_abstract_nonzero===true,"two complete original arbitrary zero/nonzero prefix records retained");
 const corePrefix=JSON.parse(cfg[CV.arbitrary_zero_nonzero_proofs.path])[CORE];
 need(corePrefix.arbitrary_u64_guard_results_partitioned_only_by_zero===true&&equal(corePrefix.before,{bytes:preBefore.length,sha256:H.identity(preBefore).sha256})&&equal(corePrefix.after,{bytes:preAfter.length,sha256:H.identity(preAfter).sha256}),"original single-core arbitrary zero/nonzero proof exact binding");
 const hist=JSON.parse(cap[V.history.path]),repair=JSON.parse(cap[V.preparation_repair.path]);
 need(hist.records.length===8&&hist.records.filter(x=>x.exit_code!==0).length===1&&hist.records.every(x=>x.complete&&x.durable&&x.terminal)&&hist.no_original_failure_erased===true&&hist.behavior_qualified===false,"all8 original terminal history records and failed precursor preserved");
 for(const row of hist.records)if(row.stderr)need(equal({bytes:cap[row.stderr.path].length,sha256:H.identity(cap[row.stderr.path]).sha256},{bytes:row.stderr.bytes,sha256:row.stderr.sha256}),"complete retained original preparation stderr");
 let repairRaw=cap[repair.before.path];for(const row of repair.edits)repairRaw=replace(repairRaw,row.before,row.after,"original preparation metadata forward");need(repairRaw===cap[repair.after.path],"whole original preparation after");for(const row of repair.edits.slice().reverse())repairRaw=replace(repairRaw,row.after,row.before,"original preparation metadata inverse");need(repairRaw===cap[repair.before.path],"whole original preparation inverse");
 const program=fixed(I.program),parentProgram=fixed(I.parent_program);
 const py=completePythonDefinitions(program),pyp=completePythonDefinitions(parentProgram),top=py.filter(x=>x.indent===0);
 need(equal(top.map(x=>x.name),["require","identity","initial_read","module","bind","construct","verify_typed_scope","verify_hia","calculate","read_source","run_source","main"]),"complete producer definition roster");
 for(const name of ["require","identity","initial_read","module"])need(py.find(x=>x.name===name).body===pyp.find(x=>x.name===name).body,"entire original Python helper retained:"+name);
 const parameters=name=>/^def [^(]+\(([\s\S]*?)\):/.exec(py.find(x=>x.name===name).body)[1].split(",").map(x=>x.trim());
 const twelve=["root","F","R","fourteen_binding","I","input_fact","recovery_output","source_output","client_output","adamw_output","fourteen_output","output"];
 for(const name of ["run_source","read_source","calculate"])need(equal(parameters(name),twelve),"complete twelve-position production API:"+name);
 need(equal(parameters("bind"),["repository","input_path","input_sha256"]),"original three-position bind API");
 const parentConstant=JSON.parse(/^PARENT = (.*)$/m.exec(program)[1]),parentInputConstant=JSON.parse(/^PARENT_INPUT = (.*)$/m.exec(program)[1]);
 need(equal(parentConstant,I.parent_program)&&equal(parentInputConstant,I.parent_input),"actual complete constant pins bind fixed original parent");
 const compact=program.replace(/\s+/g," ");
 const required=[
 'parent = F.read_source(*fourteen_binding, recovery_output, source_output, client_output, adamw_output, fourteen_output)',
 'return root, F, R, fourteen_binding, I, input_fact',
 'A = fourteen_binding[1]',
 'C = fourteen_binding[3][1]',
 'prior = A.check_sources(B, R, fourteen_output / "source82", before)',
 'candidate = A.check_sources(B, R, output / "source82", after)',
 'projected, cfg_effect = CFG.apply(old["definitions"][CORE], selected[0])',
 'prefix = CGJ.arbitrary_prefix(CFG, old["definitions"][CORE], projected, cfg_effect)',
 'transformed, added, effect = T.apply(projected, old["definitions"][FIRST], CFG)',
 'T.prove_literal_zero_prefix(projected, CORE, CFG)',
 'T.prove_literal_zero_prefix(old["definitions"][FIRST], FIRST, CFG)',
 'typed = verify_typed_scope(R, B, CFG, new, D["scope_typed_functions"])',
 'J.verify_history(root / D["original_conv_capsule_prefix"], V)',
 'imports = C.import_complete_client(R, output, D["client14"])',
 'require(raw == R.encode(value) and R.same(R.decode(raw), value)',
 'sys.stdout.buffer.write(bound[2].encode(result))'
 ];
 for(const fragment of required)need(compact.includes(fragment),"actual production source call/whole gate:"+fragment);
 need(!compact.includes("J.prepare_variant(")&&!compact.includes("J.parent(")&&!compact.includes("J.cold("),"original unrelated old source/native population is not used for new candidate");
 need(program.includes('"fourteen-output"')&&program.includes('"source82"')&&program.includes('"client14"')&&program.includes('"REPORT.json"'),"complete CLI and97-file output contract");
 const historyFunctions=completePythonDefinitions(cap["rebuild.py"]),cfgFunctions=completePythonDefinitions(cfg["rebuild.py"]),transformFunctions=completePythonDefinitions(cap["TRANSFORM.py"]),cfgTransformFunctions=completePythonDefinitions(cfg["TRANSFORM.py"]);
 for(const name of ["verify_history"])need(historyFunctions.some(x=>x.name===name),"complete original Conv helper exists:"+name);
 for(const name of ["arbitrary_prefix"])need(cfgFunctions.some(x=>x.name===name),"complete original CFG helper exists:"+name);
 for(const name of ["apply","prove_literal_zero_prefix"])need(transformFunctions.some(x=>x.name===name),"complete original Conv transform API:"+name);
 for(const name of ["apply","parse","typed","dominators"])need(cfgTransformFunctions.some(x=>x.name===name),"complete original CFG transform API:"+name);
 const allReads=[...reads.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:a.blob_sha<b.blob_sha?-1:1);
 return {schema:"heptatorch.main-f32-current86-conv-pair.complete-hosted-review.v1",status:"PASS_COMPLETE_CONV_PAIR_SOURCE_COMPOSITION_HOSTED_REVIEW",
 check_count:checks.length,whole_read_count:allReads.length,whole_read_bytes:allReads.reduce((n,p)=>n+p.bytes,0),whole_inputs:allReads,
 input:INPUT,program:I.program,derivation:I.derivation,root_seed:I.root_seed,
 source:{before:D.before_runtime,after:D.after_runtime,before_counts:D.before_counts,after_counts:D.after_counts,whole_inverse_to4395:true,changed_paths:changed,unchanged_source_files:79,all4395_old_headers_owners_preserved:true,whole4393_other_function_bodies_preserved:true,only_core_prerequisite_applied:true,other9_CFG_bodies_unchanged:true,all9_current86_changes_preserved:true,whole_AdamW_reduce_preserved:true,whole_fourteen_Silu_unit_preserved:true},
 modules:{units:64,external_calls:B.external,unit19:unit,whole_other63_units_unchanged:true,complete_original_import_maps_preserved:true,old_exports_preserved_helper_appended:true,dependencies:B.dependencies,topological_layers:B.layers,original14_limits:I.original14_limits},
 public_client14:{files:14,bytes:Object.values(D.client14).reduce((n,p)=>n+p.bytes,0),identities:D.client14,whole_unchanged:true},
 typed_complete_functions:typed,original_scope_callers:actualCallers,
 original_capsule_inputs:{full_paths:38,bytes:Object.values(D.original_capsule_files).reduce((n,p)=>n+p.bytes,0),placement:PLACEMENT,all_required_as_publication_payload:true,whole_original8_history_records_preserved:true,original_effect_phase_text_is_historical:true},
 production_interface:{bind_slots:6,run_and_read_slots:12,all_four_original_read_helpers_whole_unchanged:true,physical_source82:true,physical_client14:true,physical_report:true,exact97_output_files:true,strict_parent_readback_first:true,unchanged_builder_checks_both_trees:true,original_CFG_Conv_scope_history_calls_present:true},
 prior_evidence:{parent:PARENT_PROOFS,prior_parent_checks:44162,prior_parent_whole_reads:359,parent_entry_reexecuted:false,semantic_peer:SEMANTIC_PEER,prior_semantic_checks:126609,prior_semantic_whole_blobs:96,semantic_entry_reexecuted:false},
 boundaries:{hosted_JS_full_read_and_derivation:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,numerical_qualification:false,compatibility_qualification:false,qualification_transferred:false,original_capsule_image_savings_transferred:false,old_objects_reuse_not_inferred:true,image16MiB_link_pending:true,new_test_population:false,refs_written:false}};
}
return runMainF32Current86ConvReview;
