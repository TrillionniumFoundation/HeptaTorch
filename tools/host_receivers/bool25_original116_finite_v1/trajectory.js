function createBool25TrajectoryReader(S, UTF8, Wire, Owner) {
 "use strict";
 const {need,bigint,integer,same,keys,id,hex,pack,bytesEqual}=S;
 function ownerEqual(a,b){return bigint(a.pointer)===bigint(b.pointer)&&a.length===b.length&&a.live===b.live&&bytesEqual(a.bytes,b.bytes);}
 class Replay {
  constructor(prefix,files,names,record){
   this.prefix=prefix;this.files=files;this.record=record;this.calls=0;this.owners=0;this.rollbacks=0;
   this.requests=Wire.rawTransport(files(prefix+"/transport/requests.frames.bin"),"HTOWNR01");
   this.responses=Wire.rawTransport(files(prefix+"/transport/responses.frames.bin"),"HTOWNS01");
   this.frames=S.lines(files(prefix+"/frames.jsonl"));this.witnesses=S.lines(files(prefix+"/owner-witnesses.jsonl"));this.live=S.lines(files(prefix+"/owner-live.jsonl"));
   this.transport=S.json(files(prefix+"/transport/transport.json"));this.cas=new Wire.CAS(prefix+"/owner-cas",files,names);
   need(this.frames.length===this.requests.length&&this.requests.length===this.responses.length&&this.frames.length===record.frames&&this.witnesses.length===record.owner_observations&&this.live.length===record.owner_observations,"whole original frame and Owner populations");
   const t=this.transport,pid=record.initial_process.pid;
   need(t.pid===pid&&record.final_process.pid===pid&&t.frames===record.frames&&same(t.executable_sha256,record.runtime_identity.sha256)&&t.exit_code===0&&t.responses_before_stdin_eof===true,"whole original transport process and EOF");
   const rows=this.responses.map((r,i)=>({frame:i+1,pid,response_bytes:r.length,stdin_open:true}));
   need(same(t.rows,rows),"every original live request response transport row");
   need(record.original_finish_returned===true&&record.exit_code===0&&record.stdout_EOF===true&&record.stderr_EOF===true&&record.stdout_after_final_complete_response_bytes===0&&record.stderr_bytes===0&&record.cleanup_changed_success===false,"entire original normal finish and EOF");
   for(const label of["initial-process","final-process"]){
    const r=record[label==="initial-process"?"initial_process":"final_process"];
    need(r.pid===pid&&Number.isSafeInteger(r.ppid)&&r.ppid>0&&r.executable===record.runtime&&same(r.executable_identity,record.runtime_identity),"whole original process snapshot identity");
    keys(r.records,["stat","maps","cmdline","environ","limits","status"],"all original proc record names");
    const bodies={};
    for(const field of Object.keys(r.records)){const p=r.records[field];need(p.path===label+"."+field+".bin","exact original process record filename");bodies[field]=files(prefix+"/"+p.path);S.bind(bodies[field],{bytes:p.bytes,sha256:p.sha256},"entire original process record hash");}
    const stat=UTF8.decode(bodies.stat),end=stat.lastIndexOf(")");
    need(end>=0,"whole original proc stat command boundary");const fields=stat.slice(end+1).trim().split(/\s+/);
    need(fields.length>19&&/^[0-9]+$/.test(fields[1])&&/^[0-9]+$/.test(fields[19])&&BigInt(fields[1])===BigInt(r.ppid)&&BigInt(fields[19])===bigint(r.start_ticks),"actual original child parent and incarnation");
    need(bytesEqual(bodies.cmdline,UTF8.encode(record.runtime+"\0"))&&bytesEqual(bodies.environ,UTF8.encode("PATH=\0")),"exact original argv and empty PATH environment");
    const maps=UTF8.decode(bodies.maps).split("\n").filter(Boolean);
    need(maps.some(line=>{const f=line.trim().split(/\s+/);return f.length>=6&&f[1].includes("x")&&f.at(-1)===record.runtime;}),"original mapped executable complete path");
   }
   need(same(record.initial_process.start_ticks,record.final_process.start_ticks),"same actual native process through every frame");
   this.call([],"initialize",0);
  }
  owner(label){
   need(this.owners<this.witnesses.length&&this.owners<this.live.length,"no missing original Owner read");
   const r=this.witnesses[this.owners],v=this.live[this.owners];
   keys(r,["label","frame","sha256","length","pointer","pid"],"exact original Owner witness fields");
   keys(v,["label","frame","sha256","length","pointer","pid","live"],"exact original live Owner fields");
   const without={...v};delete without.live;
   need(same(without,r)&&r.label===label&&r.frame===this.calls&&r.pid===this.record.initial_process.pid&&v.live===1,"entire original Owner read label and process");
   need(bigint(r.pointer)>0n&&Number.isSafeInteger(r.length)&&r.length>0&&r.length<=67108864,"whole original live Owner pointer and extent");
   const raw=this.cas.get(r.sha256,r.length);this.owners++;return{pointer:r.pointer,length:r.length,bytes:raw,live:v.live};
  }
  call(commands,label,status=0){
   let before=null;if(status)before=this.owner(label+":before");
   need(this.calls<this.frames.length,"every original requested frame exists");
   const request=Wire.packet(commands),original=this.requests[this.calls],raw=this.responses[this.calls];
   need(bytesEqual(request,original),"all original public command bytes from fixed recipe");
   const parsed=Wire.response(raw);this.calls++;
   const frame={label,frame:this.calls,expected_status:status,actual_status:parsed.status,request_sha256:id(request).sha256,response_sha256:id(raw).sha256};
   if(status){const after=this.owner(label+":after");need(ownerEqual(before,after)&&parsed.replies.length===0,"complete refused Owner pointer length live and bytes unchanged");this.rollbacks++;frame.owner_unchanged=true;}
   else need(parsed.replies.length===commands.length&&same(parsed.replies.map(x=>x.opcode),commands.map(x=>integer(bigint(x[0])))),"all original ordered response opcodes");
   need(parsed.status===status&&same(this.frames[this.calls-1],frame),"entire original recorded frame dictionary");
   return parsed.replies;
  }
  finish(){
   need(this.calls===this.frames.length&&this.owners===this.witnesses.length&&this.rollbacks===this.record.rollback_frames,"complete original replay reaches frame Owner rollback EOF");
   return this.cas.finish(this.record.complete_owner_storage);
  }
 }
 function execute(run,item){
  const recipe=item.recipe,plan=item.plan;
  need(recipe.schema==="heptatorch.bool-not3435.public-fixture.v1"&&recipe.initial_slots===64&&recipe.initial_pool===131072&&recipe.planned_public_commands===25&&plan.public_frames===26&&plan.owner_observations===32,"entire fixed original normal25 recipe");
  const handles={},live=new Set(),phases=[],observations=[],refusals=[],releases=[];
  let current=run.owner("initialize:committed");
  need(current.live===1&&current.length===current.bytes.length&&bigint(current.pointer)>0n,"entire initialized original Owner");
  const initial=id(current.bytes);need(same(initial,Owner.INITIAL),"whole original empty public initialization identity");
  const initialMemory=new Owner.Memory(current.bytes);need(initialMemory.slots===64&&initialMemory.pool===131072,"original initial capacities");
  const initialEmpty=initialMemory.empty();
  function call(label){
   const e=plan.complete_noninitial_event_templates[phases.length];need(e&&e.label===label&&e.ordinal===phases.length,"whole original25 event order");
   const {command,request}=Wire.planned(e,recipe,handles),before=current,replies=run.call([command],label,e.expected_status);
   current=run.owner(label+":committed");need(current.live===1&&bigint(current.pointer)>0n&&current.length===current.bytes.length,"entire committed original Owner");
   if(e.expected_status){need(ownerEqual(before,current)&&replies.length===0,"whole refused committed Owner and no partial reply");refusals.push({label,status:e.expected_status,complete_Owner_unchanged:true});}
   else need(replies.length===1&&replies[0].opcode===Number(command[0]),"one whole successful ordered public reply");
   if(e.readonly)need(bytesEqual(before.bytes,current.bytes),"every original Owner byte unchanged by public147 observation");
   phases.push({label,opcode:Number(command[0]),expected_status:e.expected_status,request:id(request),request_hex:hex(request),before:id(before.bytes),after:id(current.bytes),replies:replies.map(r=>({opcode:r.opcode,value:r.value.toString(),payload_hex:hex(r.payload)})),complete_Owner_unchanged:bytesEqual(before.bytes,current.bytes)});
   return replies.length?replies[0]:null;
  }
  function make(role){
   const r=call("create-"+role),t=r.value;need(t>0n&&t<1n<<64n&&!live.has(t),"fresh actual generation-bearing public token");handles[role]=t;live.add(t);
  }
  function inspect(role,label,expected){
   const captured=new Owner.Memory(current.bytes).capture(handles[role]),t=captured.complete;
   need(t.dtype===expected.dtype&&same(t.shape,expected.shape)&&same(t.strides,expected.strides)&&BigInt(t.offset_bytes)===BigInt(expected.offset*t.width)&&t.requires_grad==="0"&&t.physical_hex===expected.physical_hex&&t.logical_hex===expected.logical_hex&&t.physical_hex.length/2===expected.storage_elements*t.width,"entire fixed original tensor geometry and logical physical bytes");
   const before=current.bytes,q=call(label+":query"),r=call(label+":read");
   const query=pack(t.complete_expected_public_query.map(BigInt));
   need(q.value===handles[role]&&r.value===handles[role]&&bytesEqual(q.payload,query)&&hex(r.payload)===t.logical_hex&&bytesEqual(current.bytes,before),"whole original public147 query read and unchanged Owner");
   observations.push({label,state:id(before),tensor:t,comparison:captured.comparison});return t;
  }
  function release(role,label){
   const token=handles[role];need(live.has(token)&&call(label).value===1n,"one original147 action5 reference released");
   live.delete(token);releases.push({role,handle:token.toString(),action:5,success:true});
  }
  need(call("initial-complete-Owner-audit").value===1n,"whole original initial public53 audit");
  make("bool_input");
  const inputExpected={...recipe.bool_input,logical_hex:recipe.bool_input_logical_hex};
  const before=inspect("bool_input","bool-input-before",inputExpected);
  let answer=call("Bool-bitwise-not");need(answer.value>0n&&!live.has(answer.value),"fresh independent owning Bool result");handles.bool_output=answer.value;live.add(answer.value);
  const output=inspect("bool_output","bool-output",recipe.bool_output);
  need(before.complete_descriptor_words[27]!==output.complete_descriptor_words[27]&&before.complete_descriptor_words[28]!==output.complete_descriptor_words[28],"entire independent Bool output Storage and Version");
  const after=inspect("bool_input","bool-input-after",inputExpected);need(same(before,after),"whole original input descriptor Storage Version geometry and bytes unchanged");
  call("reject-reserved-word4");call("reject-Bool-non-not-action");make("i64_input");
  answer=call("original-I64-bitwise-not");need(answer.value>0n&&!live.has(answer.value),"independent original I64 output");handles.i64_output=answer.value;live.add(answer.value);
  inspect("i64_output","original-I64-output",recipe.i64_output);make("f32_input");call("reject-F32-bitwise-not");
  release("f32_input","release-F32-input");release("i64_input","release-I64-input");release("i64_output","release-I64-output");release("bool_input","release-Bool-input");
  const survivor=inspect("bool_output","Bool-output-after-input-release",recipe.bool_output);need(same(survivor,output),"whole independent Bool output survives all input releases");
  release("bool_output","release-Bool-output");need(call("final-complete-Owner-audit").value===1n&&live.size===0,"whole original final public53 and all five releases");
  const finalEmpty=new Owner.Memory(current.bytes).empty();
  need(phases.length===25&&observations.length===5&&refusals.length===3&&releases.length===5&&same(refusals.map(x=>x.status),[7,7,7])&&same(observations.map(x=>x.label),plan.complete_tensor_observation_labels)&&Object.keys(finalEmpty.seen).length===0&&finalEmpty.live_nodes.length===0,"entire original25 population and empty reverse-owned census");
  return{name:recipe.name,public_frames:26,public_commands:25,rollback_frames:3,initial,initial_empty:initialEmpty,phases,observations,refusals,releases,actual_created_handles:Object.fromEntries(Object.entries(handles).map(([k,v])=>[k,v.toString()])),final:id(current.bytes),final_empty:finalEmpty,complete_public147_queries_and_reads:true,all_three_refusals_atomic:true,output_survived_input_release:true,source_VM_retries_used_as_native_frames:false};
 }
 return Object.freeze({Replay,execute,ownerEqual});
}
