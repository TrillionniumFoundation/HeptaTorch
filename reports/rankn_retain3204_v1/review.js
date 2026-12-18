function createRanknRetain3204ProductionReviewer() {
 const utility=(function(){
const K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
function utf8(s){if(typeof s!=="string")return s;if(!/[^\x00-\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}
function digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,"0")).join("");}
function identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};
})();
 const identity=utility.identity;
 const primitivesFactory=function makeRetainProductionReviewPrimitives(identity) {
 const need=(ok,message)=>{if(!ok)throw Error("retained production review: "+message);};
 const canonical=value=>Array.isArray(value)?value.map(canonical):value&&typeof value==="object"?Object.fromEntries(Object.keys(value).sort().map(k=>[k,canonical(value[k])])):value;
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const count=(s,x)=>s.split(x).length-1;
 const NAME="[A-Za-z_][A-Za-z_0-9]*";
 const HEADER=new RegExp("fn ("+NAME+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\\n","y");
 function strictSource(raw) {
  need(typeof raw==="string"&&!/[^\x00-\x7f]/.test(raw),"complete ASCII source");
  const first=new RegExp("^hia-asm.v1 hepta.hia.program.v8 "+NAME+"\\n").exec(raw);
  need(first,"original program header");
  let cursor=first[0].length;need(!raw.startsWith("exports(",cursor),"aggregate exports forbidden");
  const definitions={},signatures={},calls={},order=[];
  while(cursor<raw.length){
   HEADER.lastIndex=cursor;const m=HEADER.exec(raw);need(m,"unparsed HIA top-level bytes at "+cursor);
   const name=m[1];need(!Object.hasOwn(signatures,name),"duplicate function "+name);
   const args=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
   need(args.every(a=>new RegExp("^"+NAME+":"+NAME+"$").test(a)),"original parameter spelling");
   need(args.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"original signature limits "+name);
   signatures[name]=[args.map(a=>a.split(":")[1]),results,[...effects].sort()];
   need(m[5]!=="external()","aggregate imports forbidden");
   const end=raw.indexOf("\nend\n",HEADER.lastIndex);need(end>=0,"unterminated function "+name);
   const body=raw.slice(cursor,end+5),blocks=[...body.matchAll(new RegExp("^block "+NAME+"\\(([^\\n]*)\\)$","gm"))];
   need(blocks.length>0&&blocks.length<=256,"original block bound "+name);
   need(blocks.every(b=>!b[1]||b[1].split(",").length<=16),"original block parameter bound "+name);
   const targets=[...body.matchAll(new RegExp('\\{"function"\\s*:\\s*"('+NAME+')"\\}',"g"))].map(x=>x[1]);
   need(targets.length===count(body," = call("),"complete original call syntax "+name);
   definitions[name]=body;calls[name]=[...new Set(targets)];order.push(name);cursor=end+5;
  }
  need(order.length>0,"nonempty source");
  return {definitions,signatures,calls,order,imports:{},exports:[],functions:order.length,blocks:[...raw.matchAll(/^block /gm)].length,instructions:count(raw," = ")};
 }
 function originalFunctionChecks(name,body) {
  const whole=[...body.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n/gm)];
  need(whole.length===1&&whole[0][1]===name,"one whole named function "+name);
  const single=[...body.matchAll(/^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =/gm)].map(m=>m[1]);
  const blockRows=[...body.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)$/gm)];
  const blocks={};for(const m of blockRows)blocks[m[1]]=m[2]?m[2].split(","):[];
  need(Object.keys(blocks).length===blockRows.length,"unique block labels "+name);
  const params=Object.values(blocks).flatMap(x=>x.map(p=>p.split(":",1)[0])),all=[...single,...params];
  need(new Set(all).size===all.length,"unique SSA definitions "+name);
  need(Object.values(blocks).every(x=>x.length<=16),"native block argument bound "+name);
  for(const line of body.split("\n")){
   let n=0;if(line.startsWith("  jump "))n=1;else if(line.startsWith("  branch "))n=2;else continue;
   const targets=[...line.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g)];need(targets.length===n,"whole jump/branch syntax "+name);
   for(const t of targets)need(Object.hasOwn(blocks,t[1])&&blocks[t[1]].length===(t[2]?t[2].split(",").length:0),"declared block target and arity "+name);
  }
  const head=new RegExp("^fn "+NAME+"\\(([^\\n]*)\\) -> \\([^\\n]*\\) effects\\([^\\n]*\\) entry\\("+NAME+"\\)\\n").exec(body);
  need(head,"complete defined typed HIA function "+name);
  const names=new Set(),add=raw=>{
   if(!raw)return;
   for(const part of raw.split(",")){
    const m=new RegExp("^("+NAME+"):("+NAME+")$").exec(part.trim());need(m,"unsupported typed declaration spelling "+name);
    names.add(m[1]);
   }
  };
  add(head[1]);
  for(const line of body.slice(head[0].length).split("\n")){
   if(line.startsWith("block ")){const m=new RegExp("^block "+NAME+"\\(([^\\n]*)\\)$").exec(line);need(m,"complete block declaration "+name);add(m[1]);}
   else if(line.startsWith("  ")&&line.includes(" = ")){
    let lhs=line.slice(0,line.indexOf(" = ")).trim();if(lhs==="_")continue;
    if(lhs.startsWith("(")){need(lhs.endsWith(")"),"complete multi-result declaration "+name);lhs=lhs.slice(1,-1);}
    add(lhs);
   }
  }
  const highest_slot=Math.max(0,names.size-1);need(highest_slot<=2047,"original SSA slot bound "+name);
  return {highest_slot,blocks:blockRows.length,typed_names:names.size};
 }
 function callGraph(oldDefs,currentDefs) {
  const arity={},edges={},external={},original_external={};
  for(const [name,body] of Object.entries(currentDefs)){
   const m=/^fn \w+\(([^)]*)\)/.exec(body);need(m,"call checker function header");arity[name]=m[1]?m[1].split(",").length:0;edges[name]=new Set();
  }
  let sites=0;
  const scan=(defs,old)=>{
   for(const [name,body] of Object.entries(defs)){
    for(const m of body.matchAll(/\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}/g)){
     const a=m[1]?m[1].split(",").length:0,target=m[2];
     if(!old)sites++;
     if(Object.hasOwn(defs,target)){if(!old){need(arity[target]===a,"complete native call arity "+name+" -> "+target);edges[name].add(target);}}
     else {const map=old?original_external:external;(map[target]??=new Set()).add(a);}
    }
   }
  };
  scan(currentDefs,false);scan(oldDefs,true);
  const flat=x=>Object.fromEntries(Object.keys(x).sort().map(n=>[n,[...x[n]].sort((a,b)=>a-b)]));
  need(eq(flat(external),flat(original_external)),"unchanged exact external dependency set");
  const active=new Set(),done=new Set();let maximumDepth=0;
  const visit=(name,depth)=>{
   need(!active.has(name),"native call graph is acyclic "+name);if(done.has(name))return;active.add(name);maximumDepth=Math.max(maximumDepth,depth);
   for(const target of edges[name])visit(target,depth+1);active.delete(name);done.add(name);
  };
  for(const name of Object.keys(currentDefs))visit(name,1);
  return {functions:done.size,unique_internal_edges:Object.values(edges).reduce((a,s)=>a+s.size,0),whole_call_sites:sites,external:flat(external),acyclic:true,maximum_DFS_depth:maximumDepth};
 }
 function stage(body,record) {
  need(eq(Object.keys(record).sort(),["before","after","occurrences","positions","original","derived"].sort()),"exact derivation stage fields");
  const {before,after,occurrences:n,positions}=record;
  need(typeof before==="string"&&typeof after==="string"&&before&&after&&before!==after&&!/[^\x00-\x7f]/.test(before+after)&&Number.isInteger(n)&&n>0,"nonempty exact edit");
  need(Array.isArray(positions)&&positions.length===n&&positions.every((x,i)=>Number.isInteger(x)&&x>=0&&(!i||x>positions[i-1])),"complete ordered edit positions");
  need(eq(identity(body),record.original)&&count(body,before)===n,"whole original edit source and occurrences");
  let cursor=0,found=[];for(;;){const at=body.indexOf(before,cursor);if(at<0)break;found.push(at);cursor=at+before.length;}
  need(eq(found,positions),"all original edit positions");
  const result=body.split(before).join(after);
  need(eq(identity(result),record.derived)&&count(result,after)===n&&result.split(after).join(before)===body,"whole edit global inverse");
  let inverse=result;
  for(let i=n-1;i>=0;i--){const at=positions[i]+i*(after.length-before.length);need(inverse.slice(at,at+after.length)===after,"whole edit inverse interval");inverse=inverse.slice(0,at)+before+inverse.slice(at+after.length);}
  need(inverse===body,"whole edit coordinate inverse");return result;
 }
 function derive(body,row) {need(eq(identity(body),row.original),"complete original function pin");for(const e of row.stages)body=stage(body,e);need(eq(identity(body),row.derived),"complete derived function pin");return body;}
 return {need,eq,count,strictSource,originalFunctionChecks,callGraph,stage,derive};
};
 const reviewProgram=function reviewRetainProductionPackage(input,identity,primitives) {
 const {need,eq,count,strictSource,originalFunctionChecks,callGraph,derive}=primitives;
 const parentPin={bytes:10443083,sha256:"95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188"};
 const candidatePin={bytes:10471982,sha256:"71059bb8d003162bfce9c71fd801442f3c2082b778ef575cad60838f1e97d8f5"};
 const replaced=["gradient_get_public","ranknmmad3128_gradient_public","gradient_assign","retained_enable","softmin_output_previous_retained_enable","retained_query","ranknmmad3128_audit_shape","ua2019_dtype_original_gradient_audit","ranknmmad3128_node","ranknmmad3128_backward"];
 const added=["ranknretain_v1_binding","ranknretain_v1_target","ranknretain_v1_public_node","ranknretain_v1_allocate_admit","ranknretain_v1_allocate","ranknretain_v1_sum_fresh","ranknretain_v1_accumulate","ranknretain_v1_grad_get","ranknretain_v1_grad_clear","ranknretain_v1_copy_seed","ranknretain_v1_capture"];
 const clonePairs=[["ranknmmad3128_allocate_admit","ranknretain_v1_allocate_admit"],["ranknmmad3128_allocate","ranknretain_v1_allocate"],["ranknmmad3128_accumulate_fill","ranknretain_v1_sum_fresh"],["ranknmmad3128_accumulate","ranknretain_v1_accumulate"],["ranknmmad3128_grad_get","ranknretain_v1_grad_get"],["ranknmmad3128_grad_clear","ranknretain_v1_grad_clear"]];
 const authored=["ranknretain_v1_binding","ranknretain_v1_target","ranknretain_v1_public_node","ranknretain_v1_copy_seed","ranknretain_v1_capture"];
 const expectedFiles=["emit.py","compose.py","helpers.hepta","replacements.hepta","derivation.json","README.md","basis-build.py","basis-source-checker.py","basis-call-checker.py","basis-ssa-slot-checker.py","manifest.json"].sort();
 const limits={source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:8388608,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096};
 const fixedCode={
  "emit.py":{bytes:9263,sha256:"796c4f0d84927bf80bceef4ad98835688187d3d14aac010960ed967775ee48e8"},
  "compose.py":{bytes:7889,sha256:"a17ea1813ee1e60d417397be0c98102e967aff00eb265e5cf1d32171372015b9"},
  "basis-build.py":{bytes:18770,sha256:"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},
  "basis-source-checker.py":{bytes:9493,sha256:"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},
  "basis-call-checker.py":{bytes:12760,sha256:"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},
  "basis-ssa-slot-checker.py":{bytes:3762,sha256:"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"}
 };
 const files=input.files;
 need(files&&eq(Object.keys(files).sort(),expectedFiles),"exact complete package inventory");
 const manifest=JSON.parse(files["manifest.json"]);
 need(eq(Object.keys(manifest).sort(),["schema","component","parent","candidate","function_counts","changed","added","source_origin","limits","ssa_slot_limit","files","qualification"].sort()),"exact manifest fields");
 need(manifest.schema==="heptatorch.rankn-retain3204.manifest.v1"&&manifest.component==="rankn_retain3204_v1"&&eq(manifest.parent,parentPin)&&eq(manifest.candidate,candidatePin),"fixed complete source identities");
 need(eq(manifest.function_counts,{parent:3204,candidate:3215,unchanged_parent:3194})&&eq(manifest.limits,limits)&&manifest.ssa_slot_limit===2047,"original function counts and compiler budgets");
 need(eq(Object.keys(manifest.files).sort(),expectedFiles.filter(n=>n!=="manifest.json")),"complete manifest inventory");
 const filePins={};for(const name of expectedFiles){need(typeof files[name]==="string","entire component file "+name);filePins[name]=identity(files[name]);if(name!=="manifest.json")need(eq(filePins[name],manifest.files[name]),"whole component source pin: "+name);}
 for(const [name,pin]of Object.entries(fixedCode))need(eq(filePins[name],pin),"independently reviewed complete code "+name);
 need(eq(manifest.changed,replaced)&&eq(manifest.added,added),"complete manifest function lists");
 need(eq(identity(input.authorRaw),{bytes:960040,sha256:"e4d4e687295c7fa569dcf8e0b79c8853d30cab9bcd4e1256da5edf8088bb345c"}),"complete author source packet");
 need(eq(identity(input.rootBindingRaw),{bytes:11357,sha256:"71a4d46b84bfc44813e65e28e96a274a962db87d6ac2fa3f3b19c6466c3fbc71"}),"complete root source binding packet");
 need(eq(identity(input.basisRaw),{bytes:132441,sha256:"8256c7000b2079a485f7c9f4b5357d4fbef41337d7f696ed22eb56fdb443fa30"}),"complete original checker component packet");
 const author=JSON.parse(input.authorRaw),rootBinding=JSON.parse(input.rootBindingRaw),basis=JSON.parse(input.basisRaw);
 for(const name of Object.keys(fixedCode).filter(n=>n.startsWith("basis-")))need(files[name]===basis.complete_files[name],"complete original checker unchanged "+name);
 need(typeof input.parent==="string"&&eq(identity(input.parent),parentPin),"only the complete fixed historical3204 parent is supported");
 const old=strictSource(input.parent),oldDefs=old.definitions;
 need(old.functions===3204,"whole original 3204 definitions");
 const recipes=JSON.parse(files["derivation.json"]);
 need(eq(Object.keys(recipes).sort(),["schema","profile","parent","candidate","replacements","clones","authored","helper_source","replacement_source"].sort()),"exact derivation fields");
 need(recipes.schema==="heptatorch.rankn-retain3204.derivation.v1"&&recipes.profile==="received-historical3204-single"&&eq(recipes.parent,parentPin)&&eq(recipes.candidate,candidatePin),"fixed parent and candidate contract");
 const helperRaw=files["helpers.hepta"],replacementRaw=files["replacements.hepta"];
 need(eq(identity(helperRaw),recipes.helper_source)&&eq(identity(replacementRaw),recipes.replacement_source),"entire fragment pins");
 const fragment=(raw,names)=>{const p=strictSource("hia-asm.v1 hepta.hia.program.v8 retain_fragment\n"+raw);need(eq(p.order,names)&&Object.values(p.definitions).join("")===raw,"complete ordered fragment without hidden bytes");return p.definitions;};
 const helpers=fragment(helperRaw,added),replacements=fragment(replacementRaw,replaced);
 need(added.every(n=>!Object.hasOwn(oldDefs,n)),"all eleven helper names are new");
 need(eq(recipes.replacements.map(r=>r.name),replaced),"all ten replacement recipes in exact order");
 need(eq(recipes.clones.map(r=>[r.original_name,r.name]),clonePairs),"all six helper clones in exact order");
 need(eq(recipes.authored.map(r=>r.name),authored),"all five authored helpers in exact order");
 const cloneReports=[],replacementReports=[];
 for(const row of recipes.replacements){
  need(eq(Object.keys(row).sort(),["name","original","derived","stages"].sort()),"replacement fields");
  const body=derive(oldDefs[row.name],row);need(body===replacements[row.name],"every complete replacement byte is derived from the fixed parent");
  const original=author.complete_historical_changes.rows.find(r=>r.name===row.name);
  need(original&&oldDefs[row.name]===original.complete_original&&body===original.complete_derived,"full author replacement and actual-parent binding "+row.name);
  replacementReports.push({name:row.name,original:identity(oldDefs[row.name]),derived:identity(body),stages:row.stages.length,both_whole_stage_inverses:true});
 }
 for(const row of recipes.clones){
  need(eq(Object.keys(row).sort(),["original_name","name","original","derived","stages"].sort()),"clone fields");
  const body=derive(oldDefs[row.original_name],row);need(body===helpers[row.name],"every complete cloned helper byte is derived from the fixed parent");
  const original=author.complete_helpers.clones.find(r=>r.new_name===row.name);
  need(original&&oldDefs[row.original_name]===original.complete_original&&body===original.complete_derived,"full author clone and actual-parent binding "+row.name);
  cloneReports.push({original_name:row.original_name,name:row.name,original:identity(oldDefs[row.original_name]),derived:identity(body),stages:row.stages.length,both_whole_stage_inverses:true});
 }
 for(const row of recipes.authored)need(eq(Object.keys(row).sort(),["name","derived"].sort())&&eq(identity(helpers[row.name]),row.derived),"complete authored helper identity");
 need(eq(Object.keys(author.complete_helpers.added),added)&&author.complete_helpers.source===helperRaw&&Object.values(author.complete_helpers.added).join("")===helperRaw,"complete eleven final author helpers");
 let source=input.parent,edits=[];
 for(const name of replaced){
  const before=oldDefs[name],after=replacements[name],previous=source;
  need(count(source,before)===1&&!source.includes(after),"unique full function replacement");
  const at=source.indexOf(before);source=source.replace(before,after);
  need(count(source,after)===1&&source.replace(after,before)===previous&&source.slice(0,at)+before+source.slice(at+after.length)===previous,"both whole-source forward-stage inverses");
  edits.push({name,position:at,before_bytes:previous.length,after_bytes:source.length,original:identity(before),derived:identity(after),whole_stage_dual_inverse:true});
 }
 source+=helperRaw;need(eq(identity(source),candidatePin),"entire fixed 3215 candidate source");
 const current=strictSource(source),defs=current.definitions;
 need(eq(current.order,[...old.order,...added])&&current.functions===3215,"all original definitions followed by eleven exact helpers");
 need(eq(old.order.filter(n=>defs[n]!==oldDefs[n]).sort(),[...replaced].sort()),"exact ten changed original functions");
 need(old.order.filter(n=>!replaced.includes(n)).length===3194&&old.order.every(n=>replaced.includes(n)||defs[n]===oldDefs[n]),"all 3194 other original bodies unchanged");
 need(added.every(n=>defs[n]===helpers[n]),"every complete helper appended exactly");
 let global=source.slice(0,-helperRaw.length),coordinate=global;
 for(const edit of [...edits].reverse()){
  const before=oldDefs[edit.name],after=replacements[edit.name],at=edit.position;
  need(count(global,after)===1&&coordinate.slice(at,at+after.length)===after,"complete inverse body and interval");
  global=global.replace(after,before);coordinate=coordinate.slice(0,at)+before+coordinate.slice(at+after.length);
  need(global===coordinate&&global.length===edit.before_bytes,"whole reverse-stage byte equality");
 }
 need(global===input.parent&&coordinate===input.parent,"two complete parent inverses");
 need(old.order.every(n=>eq(current.signatures[n],old.signatures[n])),"all original parameter, result and effect signatures unchanged");
 const checks={};for(const name of current.order)checks[name]=originalFunctionChecks(name,defs[name]);
 const calls=callGraph(oldDefs,defs);
 const typedCheck=new Function("return ("+author.complete_source_checker+")")();
 const typed=typedCheck({...author.complete_historical_changes,all_known_definitions:defs},identity);
 need(typed.functions.length===21&&eq(typed.unreceived_callees,["round_bf16","round_f16"])&&typed.unreceived_callees.every(n=>Object.hasOwn(calls.external,n)),"all changed/added typed SSA and only the original external-module boundary");
 need(eq(rootBinding.proof.parent,parentPin)&&eq(rootBinding.proof.candidate,candidatePin),"independent root whole source result");
 return {source,typed_report:typed,report:{
  schema:"heptatorch.rankn-retain3204.independent-hosted-production-review.v1",status:"PASS_COMPLETE_HISTORICAL_SOURCE_COMPONENT",
  parent:parentPin,source:candidatePin,parent_functions:3204,functions:3215,unchanged_parent_functions:3194,
  changed:replaced,added,complete_inputs:filePins,full_author_packet:identity(input.authorRaw),whole_root_binding_packet:identity(input.rootBindingRaw),complete_checker_basis_packet:identity(input.basisRaw),
  replacements:replacementReports,clones:cloneReports,clone_stages:cloneReports.reduce((a,x)=>a+x.stages,0),whole_source_edits:edits,whole_added_source:identity(helperRaw),
  whole_global_inverse:true,whole_coordinate_inverse:true,every_original_body_verified:true,every_helper_derivation_verified:true,all_original_signatures_unchanged:true,
  all_function_original_block_structure_checked:true,all_function_highest_ssa_slot_checked:true,
  maximum_highest_ssa_slot:Math.max(...Object.values(checks).map(x=>x.highest_slot)),ssa_slot_limit:2047,
  changed_and_added_highest_ssa_slot:Object.fromEntries([...replaced,...added].map(n=>[n,checks[n].highest_slot])),
  aggregate_blocks:current.blocks,aggregate_instructions:current.instructions,whole_internal_call_graph:calls,
  complete_changed_added_typed_SSA:{functions:typed.functions.length,known_reachable_bodies:typed.known_reachable_bodies,known_direct_edges:typed.known_direct_edges,unreceived_callees:typed.unreceived_callees,all_calls_type_checked:true},
  original_native_budgets:limits,
  execution:{hosted_JS_source_reconstruction:true,hosted_mirror_of_unchanged_Python_parser_structure_slot_and_call_rules:true,original_Python_executed:false,filesystem_identity_race_checks_executed:false,native_partition_checked:false,native_executed:false,Torch_executed:false,numerical_cases_run_in_this_review:0},
  qualification:{accepted_parent:"received complete historical3204",whole_current3368_or3379_received:false,future_research_accepted:false,default_runtime_changed:false,full_pytorch_rewrite_complete:false,production:"HOLD"}
 }};
};
 const refusalProgram=function runRetainProductionRefusalControls(input,identity,primitives,review,selectedNames) {
 const cases=[
  ["different_complete_parent","only the complete fixed historical3204 parent is supported"],
  ["partial_parent_function_only","only the complete fixed historical3204 parent is supported"],
  ["extra_package_file","exact complete package inventory"],
  ["unbound_helper_byte_change","whole component source pin: helpers.hepta"],
  ["future_profile_with_refreshed_metadata","fixed parent and candidate contract"],
  ["wrong_edit_position_with_refreshed_metadata","all original edit positions"],
  ["extra_function_separator_with_refreshed_metadata","unparsed HIA top-level bytes"],
  ["omitted_helper_with_refreshed_metadata","complete ordered fragment without hidden bytes"],
  ["reordered_helpers_with_refreshed_metadata","complete ordered fragment without hidden bytes"],
  ["increased_compiler_budget","original function counts and compiler budgets"],
  ["unknown_derivation_field_with_refreshed_metadata","exact derivation fields"],
  ["changed_fixed_candidate_pin","fixed complete source identities"]
 ];
 const stringify=value=>JSON.stringify(value,null,2)+"\n";
 const rows=[];
 for(const [name,expected]of cases){
  if(selectedNames&&!selectedNames.includes(name))continue;
  let changed={...input,files:{...input.files}},r=JSON.parse(changed.files["derivation.json"]),m=JSON.parse(changed.files["manifest.json"]);
  const update=(file,raw)=>{changed.files[file]=raw;m.files[file]=identity(raw);};
  const helperChange=raw=>{update("helpers.hepta",raw);r.helper_source=identity(raw);update("derivation.json",stringify(r));changed.files["manifest.json"]=stringify(m);};
  if(name==="different_complete_parent")changed.parent="x"+input.parent.slice(1);
  else if(name==="partial_parent_function_only"){const at=input.parent.indexOf("\nfn ")+1,end=input.parent.indexOf("\nend\n",at)+5;changed.parent=input.parent.slice(at,end);}
  else if(name==="extra_package_file")changed.files["fixture-profile.json"]='{"mode":"future"}\n';
  else if(name==="unbound_helper_byte_change")changed.files["helpers.hepta"]+="\n";
  else if(name==="future_profile_with_refreshed_metadata"){r.profile="future3379-hybrid";update("derivation.json",stringify(r));changed.files["manifest.json"]=stringify(m);}
  else if(name==="wrong_edit_position_with_refreshed_metadata"){r.replacements[0].stages[0].positions[0]++;update("derivation.json",stringify(r));changed.files["manifest.json"]=stringify(m);}
  else if(name==="extra_function_separator_with_refreshed_metadata")helperChange(changed.files["helpers.hepta"].replace("\nend\nfn ","\nend\n\nfn "));
  else if(name==="omitted_helper_with_refreshed_metadata"){const raw=changed.files["helpers.hepta"],end=raw.indexOf("\nend\n")+5;helperChange(raw.slice(end));}
  else if(name==="reordered_helpers_with_refreshed_metadata"){const raw=changed.files["helpers.hepta"],a=raw.indexOf("\nend\n")+5,b=raw.indexOf("\nend\n",a)+5;helperChange(raw.slice(a,b)+raw.slice(0,a)+raw.slice(b));}
  else if(name==="increased_compiler_budget"){m.limits.parameters=17;changed.files["manifest.json"]=stringify(m);}
  else if(name==="unknown_derivation_field_with_refreshed_metadata"){r.fixture_override={accept:true};update("derivation.json",stringify(r));changed.files["manifest.json"]=stringify(m);}
  else if(name==="changed_fixed_candidate_pin"){m.candidate.sha256="0".repeat(64);changed.files["manifest.json"]=stringify(m);}
  let error=null;try{review(changed,identity,primitives);}catch(e){error=String(e);}
  if(!error||!error.includes(expected))throw Error("incorrect refusal for "+name+": "+error);
  rows.push({name,status:"REJECTED_AT_EXPECTED_SOURCE_GATE",expected,error,
    original_parent:identity(input.parent),supplied_parent:identity(changed.parent),
    complete_changed_files:Object.fromEntries(Object.keys(changed.files).filter(n=>changed.files[n]!==input.files[n]).map(n=>[n,{bytes:identity(changed.files[n]).bytes,sha256:identity(changed.files[n]).sha256}])),
    qualification:"Hosted source-rule reconstruction only; original Python and native programs not executed."});
 }
 if(selectedNames&&rows.length!==selectedNames.length)throw Error("control selection census");
 return {schema:"heptatorch.rankn-retain3204.source-refusal-controls.v1",status:"PASS_DECLARED_HOSTED_SOURCE_CONTROLS",controls:rows,scope:{runtime_data_mutated:false,original_Python_executed:false,native_executed:false,Torch_executed:false,production_qualification:"HOLD"}};
};
 const primitives=primitivesFactory(identity);
 return {
  review(input){return reviewProgram(input,identity,primitives);},
  refuse(input,names){return refusalProgram(input,identity,primitives,reviewProgram,names);},
  programs:{primitives:identity(primitivesFactory.toString()),review:identity(reviewProgram.toString()),refusals:identity(refusalProgram.toString())}
 };
}
