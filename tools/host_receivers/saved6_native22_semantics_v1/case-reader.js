function createSaved6CaseDataReview(D,P,L){
"use strict";
const{need,eq,same,identity,bytesEqual,safe,bigint,hex,unhex,parse,jsonLines,u64,words,wordBytes,gzip,Memory}=D;
const INITIAL={bytes:305808,sha256:"78e2d654800a1e993068c28d2775a59ec8a7b23551759ddfb164e5a23d67fa3a"};
function concat(parts){const b=new Uint8Array(parts.reduce((n,p)=>n+p.length,0));let at=0;for(const p of parts){b.set(p,at);at+=p.length;}return b;}
function ascii(s){need(/^[\x00-\x7f]*$/.test(s),"ASCII protocol");return Uint8Array.from(s,c=>c.charCodeAt(0));}
function packet(commands){const end=32+64*commands.length,tail=[],records=[];let size=end;for(const cmd of commands){need(cmd.length>=1&&cmd.length<=8,"public word count");const ws=[];for(const w of cmd){if(w&&typeof w==="object"&&w.payload instanceof Uint8Array){while(size%8){tail.push(Uint8Array.of(0));size++;}ws.push(BigInt(size));tail.push(w.payload);size+=w.payload.length;}else ws.push(bigint(w));}while(ws.length<8)ws.push(0n);records.push(wordBytes(ws));}
 need(size<=1048576,"original request limit");return concat([ascii("HTORCH03"),wordBytes([commands.length,size,0]),...records,...tail]);}
function outer(raw,magic){const rows=[];let at=0;while(at<raw.length){need(at+16<=raw.length,"whole outer frame header");bytesEqual(raw.subarray(at,at+8),ascii(magic),"outer magic");const n=safe(u64(raw,at+8),"frame bytes");need(n>=32&&n<=1048576&&at+16+n<=raw.length,"complete bounded outer frame");rows.push(raw.subarray(at+16,at+16+n));at+=16+n;}need(at===raw.length,"whole outer EOF");return rows;}
function response(raw){need(raw.length>=32,"response header");bytesEqual(raw.subarray(0,8),ascii("HTORSP03"),"response magic");need(u64(raw,8)===3n,"response version");const count=safe(u64(raw,16),"response count"),status=safe(u64(raw,24),"status"),replies=[];if(status){need(count===0&&raw.length===32,"whole refusal response");return{status,replies};}let at=32;for(let i=0;i<count;i++){need(at+32<=raw.length,"whole response record");const [opcode,error,value,n]=words(raw,at,4);at+=32;const len=safe(n,"payload size");need(error===0n&&at+len<=raw.length,"whole successful response payload");replies.push({opcode:safe(opcode,"opcode"),value,payload:raw.subarray(at,at+len)});at+=len;}need(at===raw.length,"whole response EOF");return{status,replies};}
function plainReply(r){return{opcode:r.opcode,value:String(r.value),payload_hex:hex(r.payload)};}
function projection(v){return Object.fromEntries(["dtype","shape","strides","offset_bytes","physical_hex","logical_hex"].map(k=>[k,v[k]]).concat([["storage",v.complete_descriptor_words[27]],["version_handle",v.complete_descriptor_words[28]],["version",v.complete_Version_row[2]]]));}
function legacyWork(m,c){const d=c.complete_descriptor_words.map(BigInt);if(c.dtype!==0||c.rank>4||c.requires_grad!=="1"||d[5]!==25n||d[20]===0n||d[32]===0n)return null;
 const h=m.row(6,d[32]),s=m.row(2,h[2]),n=d[1]*4n;need(h[3]===1n&&s[3]===n&&s[3]<=s[4]&&s[2]%4n===0n&&BigInt(m.start)+s[2]+s[4]<=BigInt(m.raw.length)&&s[5]>0n&&s[7]===0n&&d[20]===D.TAG+s[2]&&h[2]!==d[27],"whole legacy private work");
 return{family:"legacy-inline-F32-matmul-private-work",handle:c.handle,node:c.node,rank:c.rank,work_pointer:String(d[20]),work_hold:String(d[32]),complete_work_Hold_row:h.map(String),work_storage:String(h[2]),complete_work_Storage_row:s.map(String),work_bytes:String(n),query_opcode:147,read_opcode:147,release_opcode:147,release_action:5};
}
async function caseReview(item,side,record,T,read,allRows,outerPid,image,onOwner){
 const index=item.plan.index,base="application/native/"+side+"/"+String(index).padStart(2,"0")+"/",recipe=item.recipe,plan=item.plan,policy=P.selected(item);
 const local=path=>read(base+path),localJSON=async path=>parse(await local(path));
 need(record.index===index&&record.variant===side&&record.name===recipe.name&&record.status==="PASS_NATIVE_TRAJECTORY"&&record.native_executed===true&&record.launch_attempted===true&&record.complete_response_observed===true,"complete original successful case record");
 eq(record.runtime_identity,image.native,"same independently fixed image");eq(record.runtime,image.runtime_path,"same actual runtime path");
 eq(T.recipe,recipe,"whole actual recipe");eq(T.reference,item.reference,"whole frozen mathematical reference");eq(T.source,{bytes:11342766,sha256:"79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"},"exact3445 source");
 need(T.name===recipe.name&&T.runtime_qualified===false&&T.actual_Torch_executed===false&&T.qualification==="HOLD"&&T.expected_Owner_bytes_injected===false,"actual native trajectory boundary");
 const requestsRaw=await local("transport/requests.frames.bin"),responsesRaw=await local("transport/responses.frames.bin"),requests=outer(requestsRaw,"HTOWNR01"),responses=outer(responsesRaw,"HTOWNS01"),frames=jsonLines(await local("frames.jsonl")),witnesses=jsonLines(await local("owner-witnesses.jsonl")),live=jsonLines(await local("owner-live.jsonl")),transport=await localJSON("transport/transport.json");
 need(requests.length===plan.public_frames&&responses.length===plan.public_frames&&frames.length===plan.public_frames&&witnesses.length===plan.owner_observations&&live.length===plan.owner_observations,"entire planned wire/Owner population");
 need(record.frames===plan.public_frames&&record.owner_observations===plan.owner_observations&&record.rollback_frames===plan.refusals-(policy?1:0)&&record.saved6_prefix_commits===(policy?1:0)&&record.status_error_frames===plan.refusals,"complete native case counts");
 need(transport.frames===plan.public_frames&&transport.pid===record.initial_process.pid&&transport.pid===record.final_process.pid&&transport.executable_sha256===image.native.sha256&&transport.exit_code===0&&transport.responses_before_stdin_eof===true,"whole actual transport receipt");
 eq(transport.rows,responses.map((r,i)=>({frame:i+1,pid:transport.pid,response_bytes:r.length,stdin_open:true})),"every response before stdin EOF");
 need(record.original_finish_returned===true&&record.stdout_EOF===true&&record.stderr_EOF===true&&record.exit_code===0&&record.stderr_bytes===0&&record.stdout_after_final_complete_response_bytes===0&&record.cleanup_changed_success===false,"original complete finish/EOF");
 for(const name of["initial_process","final_process"]){const p=record[name],prefix=name.replace("_","-");need(p.pid===transport.pid&&p.ppid===outerPid&&p.executable===record.runtime,"exact child executable/parent");eq(p.executable_identity,image.native,"same child executable identity");eq(Object.keys(p.records).sort(),["stat","maps","cmdline","environ","limits","status"].sort(),"all six process records");const original={};
  for(const [field,pin]of Object.entries(p.records)){need(pin.path===prefix+"."+field+".bin","original process path");original[field]=await local(pin.path);eq(identity(original[field]),{bytes:pin.bytes,sha256:pin.sha256},"whole process record identity");}
  const stat=String.fromCharCode(...original.stat),tail=stat.slice(stat.lastIndexOf(")")+1).trim().split(/\s+/);need(Number(tail[1])===outerPid&&BigInt(tail[19])===bigint(p.start_ticks),"actual child incarnation and parent");bytesEqual(original.cmdline,ascii(record.runtime+"\0"),"whole child argv");bytesEqual(original.environ,ascii("PATH=\0"),"whole child environment");
  const maps=String.fromCharCode(...original.maps).trim().split("\n").map(s=>s.trim().split(/\s+/));need(maps.some(r=>r.length===6&&r[5]===record.runtime&&r[1].includes("x")),"actual selected executable mapping");
 }
 need(record.initial_process.start_ticks===record.final_process.start_ticks,"same process incarnation");
 const casRows=allRows.filter(r=>r.path.startsWith(base+"owner-cas/")),manifestPins=new Map(),blockPins=new Map(),usedOwners=new Set(),usedBlocks=new Set(),cache=new Map(),blockCache=new Map();
 for(const r of casRows){const name=r.path.slice((base+"owner-cas/").length);let m;if((m=/^owners\/([0-9a-f]{64})\.json$/.exec(name)))manifestPins.set(m[1],r);else if((m=/^blocks\/([0-9a-f]{64})\.gz$/.exec(name)))blockPins.set(m[1],r);else throw Error("noncanonical original CAS path");}
 async function ownerBytes(key,len){need(manifestPins.has(key),"original Owner manifest exists");usedOwners.add(key);if(cache.has(key)){const b=cache.get(key);need(b.length===len,"cached Owner length");return b;}
  const row=parse(await read(manifestPins.get(key).path));eq(Object.keys(row).sort(),["schema","bytes","sha256","block_bytes","blocks"].sort(),"whole CAS manifest keys");need(row.schema==="heptatorch.whole-owner-cas.v1"&&row.sha256===key&&row.bytes===len&&row.block_bytes===65536&&row.blocks.length===Math.ceil(len/65536),"whole Owner manifest extent");
  const bytes=new Uint8Array(len);for(let n=0;n<row.blocks.length;n++){const hash=row.blocks[n],size=Math.min(65536,len-n*65536);need(blockPins.has(hash),"all referenced compressed blocks exist");let b=blockCache.get(hash);if(!b){b=gzip(await read(blockPins.get(hash).path),size);need(identity(b).sha256===hash,"whole expanded Owner block hash");if(blockCache.size>=64)blockCache.delete(blockCache.keys().next().value);blockCache.set(hash,b);}need(b.length===size,"whole block extent");usedBlocks.add(hash);bytes.set(b,n*65536);}
  eq(identity(bytes),{bytes:len,sha256:key},"whole actual Owner bytes");if(cache.size>=8)cache.delete(cache.keys().next().value);cache.set(key,bytes);return bytes;
 }
 let ownerAt=0;const ownerRows=[];
 async function witness(label,frame){need(ownerAt<witnesses.length,"no missing Owner observation");const w=witnesses[ownerAt],l=live[ownerAt],copy={...l};delete copy.live;
  eq(Object.keys(w).sort(),["label","frame","sha256","length","pointer","pid"].sort(),"all witness fields");eq(Object.keys(l).sort(),["label","frame","sha256","length","pointer","pid","live"].sort(),"all live witness fields");eq(copy,w,"whole live/witness pair");
  need(w.label===label&&w.frame===frame&&w.pid===transport.pid&&l.live===1&&bigint(w.pointer)>0n&&Number.isSafeInteger(w.length)&&w.length>0&&w.length<=67108864,"actual witness role/frame/pointer/live");
  const bytes=await ownerBytes(w.sha256,w.length),fixedIdentity={bytes:w.length,sha256:w.sha256};if(onOwner)await onOwner(ownerAt,w,bytes);ownerRows.push({ordinal:ownerAt,label,frame,identity:fixedIdentity});ownerAt++;return{witness:w,bytes,identity:fixedIdentity};
 }
 function sameOwner(a,b,label){bytesEqual(a.bytes,b.bytes,label);eq(a.witness.pointer,b.witness.pointer,label+" pointer");eq(a.witness.length,b.witness.length,label+" length");}

 bytesEqual(requests[0],packet([]),"whole public initializer");const init=response(responses[0]);need(init.status===0&&init.replies.length===0,"empty initialization reply");eq(frames[0],{label:"initialize",frame:1,expected_status:0,actual_status:0,request_sha256:identity(requests[0]).sha256,response_sha256:identity(responses[0]).sha256},"initializer frame");
 let current=await witness("initialize:committed",1);eq(current.identity,INITIAL,"whole original empty Owner");eq(T.original_initial,INITIAL,"reported initial identity");eq(T.complete_initial_empty_Owner,new Memory(current.bytes).empty(),"full initial empty audit");
 const handles={},legacyRoutes={},births={},createHistories={},observations=[],obsByName=new Map(),required=Object.keys(recipe.inputs).filter(n=>recipe.inputs[n].requires);
 need(T.complete_frames.length===plan.public_commands&&T.observations.length===plan.tensors,"all phase and observation rows");eq(T.observations.map(x=>x.label),plan.complete_tensor_observation_labels,"all observation labels");
 const reportedObs=new Map(T.observations.map(x=>[x.label,x]));need(reportedObs.size===T.observations.length,"unique observations");
 let prefixTransition=null,afterClear=null,heldPrefix=null,clearProof=null;const actualGradAfter={a:null,b:null,c:null},cycles=[],forwardRefusals=[];
 function role(label){if(label.startsWith("input:"))return label.slice(6);if(label.startsWith("input-final-before-release:"))return label.slice(27);if(label==="seed-before"||label==="seed-after-all-graph-actions")return"seed";if(label.startsWith("forward-result:"))return label.slice(15);if(label.startsWith("first-gradient:")||label.startsWith("second-gradient:"))return label;if(label.startsWith("held-first-after-clear:"))return"first-gradient:"+label.slice(23);if(label.startsWith("held-first-after-second:"))return"first-gradient:"+label.slice(24);if(label==="saved6-prefix-gradient:c"||label==="saved6-held-after-clear:c")return"saved6-gradient:c";if(label==="before-Saved-Version-mutation"||label==="after-Saved-Version-mutation")return recipe.pre_backward_mutation.input;throw Error("unsupported fixed observation label "+label);}
 function replyOne(r){need(r.length===1,"single original public reply");return r[0];}
 function expectedMath(label){
  if(label==="seed-before"||label==="seed-after-all-graph-actions")return item.reference.seed;
  if(label.startsWith("forward-result:"))return item.reference.forward[label.slice(15)];
  for(const prefix of["first-gradient:","second-gradient:","held-first-after-clear:","held-first-after-second:"])if(label.startsWith(prefix))return item.reference.leaf_gradients[label.slice(prefix.length)];
  if(label==="saved6-prefix-gradient:c"||label==="saved6-held-after-clear:c")return{shape:policy.expected_tensor.shape,logical_hex:policy.expected_tensor.logical_bytes_hex};
  return null;
 }
 for(let i=0;i<plan.public_commands;i++){
  const e=plan.complete_noninitial_event_templates[i],phase=T.complete_frames[i],frame=i+2;
  let label=e.label;for(const [name,t]of Object.entries(handles))label=label.split("$"+"{"+name+"}").join(String(t));need(!label.includes("$"+"{")&&phase.label===label&&phase.expected_status===e.expected_status,"exact declared public event "+i);
  const before=current,mem=new Memory(before.bytes),status=e.expected_status,reply=response(responses[frame-1]),root=handles[recipe.operations.at(-1).name];
  let cmd,create=null,gradRole=null,query=null,captured=null,legacy=null,releaseCreated=null;
  if(label.startsWith("create:")){create=label.slice(7);const row=create==="seed"?recipe.seed:create==="wrong-seed"?recipe.wrong_seed:recipe.inputs[create];need(row!==undefined,"fixed create role");const geometry=wordBytes([row.dtype,row.shape.length,row.offset,row.storage_elements,...row.shape,...row.strides]),physical=unhex(row.physical_hex);cmd=[147,1,1,{payload:geometry},geometry.length,{payload:physical},physical.length,0];}
  else if(label.startsWith("enable-required:"))cmd=[202,1,1,handles[label.slice(16)]];
  else if(label.endsWith(":query")||label.endsWith(":read")){
   const isQuery=label.endsWith(":query"),observation=label.slice(0,isQuery?-6:-5),name=role(observation),token=handles[name];need(token!==undefined,"actual observed role "+name);captured=mem.capture(token);const v=captured.complete,d=v.complete_descriptor_words.map(BigInt);
   if(index===20){const birth=births[String(token)];legacy=birth?L.recognize(before.bytes,v,birth):legacyRoutes[String(token)]||legacyWork(mem,v);}
   const opcode=legacy?147:(v.requires_grad==="1"||d[50]>1n||(v.dtype===4&&d[50]!==0n)?202:147);cmd=[opcode,1,isQuery?2:3,token];query={isQuery,observation,name,token};
  }
  else if(label.startsWith("forward:")){const name=label.slice(8),op=recipe.operations.find(r=>r.name===name);need(op,"declared matmul");cmd=[32,handles[op.a],handles[op.b]];}
  else if(label==="current-nonleaf-retention-remains-disabled")cmd=[94,root];
  else if(label==="wrong-seed-atomic-refusal")cmd=[57,root,handles["wrong-seed"],1];
  else if(label==="public-inplace-no-grad-fill"){const m=recipe.pre_backward_mutation,b=new Uint8Array(recipe.dtype===0?4:8),dv=new DataView(b.buffer);if(recipe.dtype===0)dv.setFloat32(0,m.value,true);else dv.setFloat64(0,m.value,true);let n=0n;for(let j=b.length-1;j>=0;j--)n=(n<<8n)|BigInt(b[j]);cmd=[201,1,1,handles[m.input],n,m.no_grad,0,0];}
  else if(label==="backward-first-retained")cmd=[57,root,handles.seed,1];
  else if(label==="backward-second-freeing"||label==="after-freed-ordinary57")cmd=[57,root,handles.seed,0];
  else if(label.startsWith("first-get-gradient:")){const name=label.slice(19);cmd=[91,handles[name]];gradRole="first-gradient:"+name;}
  else if(label.startsWith("second-get-gradient:")){const name=label.slice(20);cmd=[91,handles[name]];gradRole="second-gradient:"+name;}
  else if(label.startsWith("saved6-get-gradient:")){const name=label.slice(20);cmd=[91,handles[name]];if(name==="c")gradRole="saved6-gradient:c";}
  else if(label.startsWith("refused-backward-zero-gradient:"))cmd=[91,handles[label.slice(31)]];
  else if(label.startsWith("refused-forward-zero-gradient:"))cmd=[91,handles[label.slice(30)]];
  else if(label==="get-cleared-Saved6-binding:c")cmd=[91,handles.c];
  else if(label.startsWith("clear-first-binding:"))cmd=[92,handles[label.slice(20)],0];
  else if(label.startsWith("clear-second-binding:"))cmd=[92,handles[label.slice(21)],0];
  else if(label==="clear-Saved6-prefix-binding:c")cmd=[92,handles.c,0];
  else if(label.startsWith("release-public:")){const token=BigInt(label.slice(15));legacy=index===20?legacyRoutes[String(token)]||null:null;if(index===20&&births[String(token)]){need(legacy&&legacy.family==="original147-created-F32-inline-required-leaf","fully observed original-created release");releaseCreated=L.recognize(before.bytes,mem.capture(token).complete,births[String(token)]);need(releaseCreated.handle===legacy.handle&&releaseCreated.node===legacy.node,"whole created generation before release");}cmd=[legacy?147:202,1,legacy?5:4,token];}
  else if(label.startsWith("released-public-handle-refusal:"))cmd=[147,1,2,BigInt(label.slice(31))];
  else if(e.opcode===53)cmd=[53];
  else throw Error("unhandled fixed event "+label);
  need(cmd.every(v=>v!==undefined),"every request role resolved");if(typeof e.opcode==="number")need(Number(cmd[0])===e.opcode,"fixed plan opcode");else need(["original-dtype/private-aware-202-or-147","recognized-legacy-inline-op25-release147/5-or-original202/4","observed-original147-created-inline-leaf-release147/5"].includes(e.opcode),"only original complete protocol selectors");bytesEqual(requests[frame-1],packet([cmd]),"entire original request "+label);need(phase.opcode===Number(cmd[0])&&reply.status===status,"entire actual opcode/status");
  let refusalBefore=null,refusalAfter=null;
  if(status){refusalBefore=await witness(label+":before",frame-1);sameOwner(refusalBefore,before,"pre-refusal actual Owner");refusalAfter=await witness(label+":after",frame);need(reply.replies.length===0,"no partial public error response");}
  current=await witness(label+":committed",frame);
  const prefix=!!policy&&label==="backward-first-retained";
  if(status){sameOwner(refusalAfter,current,"post-refusal committed Owner");if(prefix)need(!same(before.identity,current.identity),"actual selected changed Owner");else sameOwner(before,current,"whole atomic rollback");}
  const frameExpected={label,frame,expected_status:status,actual_status:status,request_sha256:identity(requests[frame-1]).sha256,response_sha256:identity(responses[frame-1]).sha256};
  if(status)frameExpected.owner_unchanged=same(refusalBefore.identity,refusalAfter.identity)&&same(refusalBefore.witness.pointer,refusalAfter.witness.pointer)&&refusalBefore.witness.length===refusalAfter.witness.length;
  if(prefix){frameExpected.error_prefix_policy=policy.policy;frameExpected.case_index=index;}
  eq(frames[frame-1],frameExpected,"whole actual frame record");
  const phaseExpected={label,opcode:Number(cmd[0]),expected_status:status,request:identity(requests[frame-1]),before:before.identity,after:current.identity,replies:reply.replies.map(plainReply),complete_Owner_unchanged:same(before.identity,current.identity)};
  if(prefix)phaseExpected.error_prefix_policy=policy.policy;
  const basePhase={...phase};delete basePhase.legacy_inline_release;eq(basePhase,phaseExpected,"all complete phase fields");
  if(!status){need(reply.replies.length===1&&reply.replies[0].opcode===Number(cmd[0]),"whole successful reply order");const answer=replyOne(reply.replies);
   if(create){need(answer.value>0n&&answer.value<(1n<<64n)&&!Object.hasOwn(handles,create),"one actual minted handle");handles[create]=answer.value;if(index===20&&Object.hasOwn(recipe.inputs,create))createHistories[create]=L.history(phase,requests[frame-1],responses[frame-1],answer);}
   if(label.startsWith("enable-required:")){need(answer.value===bigint(cmd[3]),"enable preserves handle");const name=label.slice(16);if(index===20&&Object.hasOwn(recipe.inputs,name)){need(createHistories[name]&&!births[String(answer.value)],"unique actual created input history");births[String(answer.value)]=L.birth(current.bytes,item,name,answer.value,createHistories[name],L.history(phase,requests[frame-1],responses[frame-1],answer));}}
   if(label.startsWith("forward:")){need(answer.value>0n,"actual matmul handle");handles[label.slice(8)]=answer.value;}
   if(gradRole){need(answer.value>0n&&(!gradRole.startsWith("second-gradient:")||answer.value!==handles["first-gradient:"+gradRole.slice(16)]),"actual live gradient token not recycled");handles[gradRole]=answer.value;}
   if(Number(cmd[0])===91&&!gradRole)need(answer.value===0n,"actual declared empty leaf binding");
   if(Number(cmd[0])===53||Number(cmd[0])===92||(Number(cmd[0])===57))need(answer.value===1n,"original audit/clear/backward success");
   if(Number(cmd[0])===94){need(answer.value===0n,"nonleaf retention remains disabled");bytesEqual(before.bytes,current.bytes,"read-only94");}
   if(query){
    bytesEqual(before.bytes,current.bytes,"all public query/read Owner bytes");if(query.isQuery)bytesEqual(answer.payload,wordBytes(captured.complete.complete_expected_public_query),"all query words");
    else{
     bytesEqual(answer.payload,unhex(captured.complete.logical_hex),"all public logical bytes");const observed=reportedObs.get(query.observation);need(observed,"one declared observation");
     eq(observed.state,current.identity,"observation actual state");eq(observed.tensor,captured.complete,"all independently decoded Tensor/Storage/Version/geometry");eq(observed.comparison,captured.comparison,"all independently decoded14 fields and native identities");
     const expected=expectedMath(query.observation);if(expected){eq(captured.complete.shape,expected.shape,"complete mathematical shape");eq(captured.complete.logical_hex,expected.logical_hex,"complete mathematical bits");}
     if(index===20){const created=Object.hasOwn(births,String(query.token));need(observed.public_protocol_opcode===Number(cmd[0]),"actual original case20 public protocol");eq(observed.legacy_inline_work,created?null:legacy,"whole original observed work proof");eq(observed.original147_created_leaf,created?legacy:null,"complete actual original147 birth-route proof");if(legacy)legacyRoutes[String(query.token)]=legacy;}
     observations.push(observed);obsByName.set(query.observation,observed);
     if(query.observation==="saved6-prefix-gradient:c"){P.gradient(captured.comparison,policy);actualGradAfter.c=captured.comparison;const d=captured.complete.complete_descriptor_words;need(captured.complete.node===prefixTransition.actual_partial_gradient_node&&d[25]==="1"&&d[26]==="1"&&d[50]==="1","original91 publishes exactly committed c");}
     if(query.observation==="saved6-held-after-clear:c"){P.gradient(captured.comparison,policy);heldPrefix=captured.complete;eq(projection(heldPrefix),projection(obsByName.get("saved6-prefix-gradient:c").tensor),"complete held prefix value/geometry/Version");for(const k of["complete_tensor_row","complete_storage_row","complete_Version_row","geometry"])eq(heldPrefix[k],obsByName.get("saved6-prefix-gradient:c").tensor[k],"held whole object row "+k);afterClear=P.snapshot(current.bytes,Object.fromEntries(Object.entries(handles).filter(([n])=>!n.includes("gradient:"))),item);clearProof=P.cleared(prefixTransition.before,afterClear,heldPrefix,policy);}
    }
   }
  }else if(label.startsWith("forward:"))forwardRefusals.push({operation:label.slice(8),status:String(status),whole_committed_state_unchanged:true});
  if(prefix){const original=Object.fromEntries(Object.entries(handles).filter(([n])=>!n.includes("gradient:")));prefixTransition=P.transition(P.snapshot(before.bytes,original,item),P.snapshot(current.bytes,original,item),policy);}
  if(index===20&&label.startsWith("release-public:"))eq(phase.legacy_inline_release,{complete_request_words:cmd.map(String),recognized_work:legacy,original_created_leaf_at_release:releaseCreated},"entire case20 release proof and fresh original-generation check");
 }
 need(ownerAt===witnesses.length,"all Owner witnesses consumed");eq([...usedOwners].sort(),[...manifestPins.keys()].sort(),"all Owner manifests used");eq([...usedBlocks].sort(),[...blockPins.keys()].sort(),"all compressed Owner blocks used");
 const casStats={schema:"heptatorch.whole-owner-cas.v1",block_bytes:65536,unique_blocks:blockPins.size,unique_owners:manifestPins.size,actual_observations:witnesses.length,cumulative_raw_bytes:witnesses.reduce((a,r)=>a+r.length,0),stored_compressed_block_bytes:[...blockPins.values()].reduce((a,r)=>a+r.identity.bytes,0),full_raw_owner_bytes_retained:true};eq(casStats,record.complete_owner_storage,"complete Writer statistics");
 eq(T.observations,observations,"all observations consumed in source order");eq(T.complete_final_empty_Owner,new Memory(current.bytes).empty(),"complete final eight-table empty Owner");eq(T.final,current.identity,"whole final Owner identity");
 if(index===20){eq(Object.values(births).map(b=>b.name),["a","b","c"],"all three actual147 created input births");eq(T.complete_actual_original147_created_inputs,births,"entire actual create/enable/capture history");need(T.created_input_protocol_only_case20===true&&T.original202_post_backward_interoperability==="OPEN_SEPARATE_PRESERVED_ACTUAL_FAILURE","original202 failure remains separate");}
 eq(T.actual_forward_refusals,forwardRefusals,"all forward refusals");need(T.public_frames===plan.public_frames&&T.nonempty_public_frames===plan.public_commands&&T.owner_observations===plan.owner_observations&&T.rollback_frames===plan.refusals-(policy?1:0)&&T.status_error_frames===plan.refusals&&T.saved6_prefix_commits===(policy?1:0),"whole trajectory census");
 if(policy){need(prefixTransition&&heldPrefix&&afterClear&&clearProof,"complete selected error/clear/held lifecycle");const event={label:"backward-first-retained",expected_native_status:6,actual_leaf_gradients_before:{a:null,b:null,c:null},actual_leaf_gradients_after:actualGradAfter,actual_all_leaf_gradients_none:false,transition:prefixTransition,after_public_clear:afterClear,held_gradient_after_clear:heldPrefix,complete_clear_proof:clearProof};eq(T.complete_saved6_negative_events,[event],"all selected actual before/after and cleanup evidence");}
 else eq(T.complete_saved6_negative_events,[],"no prefix scope expansion");
 eq(projection(obsByName.get("seed-before").tensor),projection(obsByName.get("seed-after-all-graph-actions").tensor),"whole unchanged seed");
 for(const name of Object.keys(recipe.inputs))if(recipe.pre_backward_mutation?.input!==name)eq(projection(obsByName.get("input:"+name).tensor),projection(obsByName.get("input-final-before-release:"+name).tensor),"whole unchanged input "+name);
 if(recipe.pre_backward_mutation){const name=recipe.pre_backward_mutation.input,b=obsByName.get("before-Saved-Version-mutation").tensor,a=obsByName.get("after-Saved-Version-mutation").tensor;need(BigInt(a.complete_Version_row[2])===BigInt(b.complete_Version_row[2])+1n,"exact one public Version increment");eq(a.complete_descriptor_words.slice(27,29),b.complete_descriptor_words.slice(27,29),"in-place same Storage/Version");eq(T.actual_Version_mutation,{input:name,before:b,after:a,fill_status:"0"},"complete mutation evidence");}else eq(T.actual_Version_mutation,null,"no undeclared mutation");

 const completed=forwardRefusals.length===0;need(T.forward_completed===completed,"actual forward completion");
 eq(T.nonleaf_retention_default_query,completed?{status:"0",value:"0",whole_Owner_unchanged:true,enabled:false,setter93_called:false}:null,"complete nonleaf default query");
 eq(T.wrong_seed_refusal,completed&&recipe.wrong_seed?{status:String(recipe.wrong_seed_expected_error),whole_rollback:true}:null,"whole wrong-seed refusal");
 if(completed){
  if(!recipe.backward_expected_error){
   const first={},heldClear={},second={},heldSecond={};for(const n of required){first[n]=obsByName.get("first-gradient:"+n).tensor;heldClear[n]=obsByName.get("held-first-after-clear:"+n).tensor;second[n]=obsByName.get("second-gradient:"+n).tensor;heldSecond[n]=obsByName.get("held-first-after-second:"+n).tensor;need(first[n].requires_grad==="0"&&first[n].handle!==second[n].handle,"published no-history distinct gradient generations");eq(projection(first[n]),projection(heldClear[n]),"held first gradient after clear");eq(projection(first[n]),projection(heldSecond[n]),"held first gradient after second backward");}
   cycles.push({retain_graph:1,backward_status:"0",leaf_gradients:first,held_after_clear:heldClear},{retain_graph:0,backward_status:"0",leaf_gradients:second,first_held_after_second:heldSecond,freed_graph_status:String(recipe.freed_backward_expected_error),freed_graph_complete_Owner_unchanged:true});
  }else if(policy)cycles.push({expected_error:6,observed_status:"6",whole_Owner_atomic_refusal:false,audited_error_prefix_committed:true,complete_per_leaf_before:{a:null,b:null,c:null},complete_per_leaf_after:actualGradAfter});
  else cycles.push({expected_error:recipe.backward_expected_error,observed_status:String(recipe.backward_expected_error),whole_Owner_atomic_refusal:true});
 }
 eq(T.cycles,cycles,"entire successful/refused repeated-gradient lifecycle");
 need(T.whole_actual_Owner_bytes_retained_by_original_CAS===true&&T.source_growth_trials_sent_as_native_requests===false,"native records and Owner source boundaries");
 const result={index,variant:side,name:recipe.name,public_frames:plan.public_frames,owner_observations:plan.owner_observations,protocol_errors:plan.refusals,atomic_refusals:plan.refusals-(policy?1:0),prefix_commits:policy?1:0,tensors:plan.tensors,complete_paired_Owner_candidates:ownerRows,complete_wire:{requests:identity(requestsRaw),responses:identity(responsesRaw)},complete_owner_storage:casStats,complete_prefix_transition:prefixTransition,complete_prefix_clear:clearProof,all_original_wire_bytes_checked:true,all_actual_Owner_blocks_checked:true,all_tensor_observations_independently_decoded:true,all_final_tables_and_retired_descriptors_checked:true,archived_code_executed:false};
 return{report:result,getOriginalOwnerBytes:ownerBytes};
}
return Object.freeze({caseReview,packet,outer,response,projection});
}return createSaved6CaseDataReview;
