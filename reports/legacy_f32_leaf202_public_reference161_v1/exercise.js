function exerciseCanonical91Owned141(api, plan, report) {
  const need=(ok,m)=>{if(!ok)throw Error("canonical91/owned141: "+m);};
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b), U64=(1n<<64n)-1n, B=139264, TAG=1n<<63n;
  const q=(raw,at)=>{need(raw instanceof Uint8Array&&Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"complete normal Owner/response u64 extent");let n=0n;for(let j=7;j>=0;j--)n=(n<<8n)|BigInt(raw[at+j]);return n;};
  const hex=raw=>Array.from(raw,x=>x.toString(16).padStart(2,"0")).join("");
  const fromHex=h=>{need(typeof h==="string"&&h.length%2===0&&/^[0-9a-f]*$/.test(h),"complete lowercase byte hex");return Uint8Array.from(h.match(/../g)||[],v=>parseInt(v,16));};
  const count=raw=>raw===1n?1n:(raw>>32n)===1n&&(raw&0xffffffffn)>=2n?raw&0xffffffffn:0n;
  const encoded=n=>n===0n?0n:n===1n?1n:(1n<<32n)|n;
  need(plan.schema==="heptatorch.current3434.canonical91-owned141.normal-public-extension-plan.v1"&&plan.events.length===39,"entire declared normal39 extension");
  const roles={leaf:String(api.leaf),gradient:String(api.gradient),original:String(api.gradient)}, owned=new Set();
  Object.assign(report,{status:"EXECUTING_NORMAL_REQUESTS",steps:[],captures:[],republications:[],roles:{...roles},original_HIA_functions_changed:false});
  const startPublic=api.publicCount(), first=api.capture(api.owner(),roles.gradient), originalNode=first.node, originalIncarnation=first.complete_descriptor_words[40];
  need(first.dtype===0&&first.rank===2&&eq(first.shape,[3,2])&&first.requires_grad==="0"&&first.logical_hex===plan.expected_gradient.logical_hex,"actual original ordinary b.grad with exact independent mathematical values");
  const initialGradient=first;
  function byteEqual(a,b,message) {need(a.length===b.length&&a.every((v,i)=>v===b[i]),message);}
  function fullExpectedDelta(before,after,edits,label) {
    need(before.length===after.length,"normal transition preserves whole Owner length "+label);
    const bytes=new Map();
    for(const [at,word] of edits){need(Number.isSafeInteger(at)&&at>=0&&at+8<=before.length&&word>=0n&&word<=U64,"predicted normal field extent "+label);let n=word;for(let i=0;i<8;i++){bytes.set(at+i,Number(n&255n));n>>=8n;}}
    for(let i=0;i<before.length;i++)need(after[i]===(bytes.has(i)?bytes.get(i):before[i]),"entire actual Owner equals exact original-writer delta "+label+" byte "+i);
    return {before:api.identity(before),after:api.identity(after),complete_u64_edits:edits.map(([offset,value])=>({offset,value:String(value)})),all_other_Owner_bytes_equal:true};
  }
  function gradient(raw,handle,expectedCount) {
    const c=api.capture(raw,handle),d=c.complete_descriptor_words.map(BigInt);
    need(c.node===originalNode&&d[40]===BigInt(originalIncarnation)&&c.dtype===0&&c.rank===2&&c.requires_grad==="0"&&d[5]===0n,"same no-history gradient Tensor/incarnation");
    need(c.logical_hex===plan.expected_gradient.logical_hex&&eq(c.shape,[3,2])&&eq(c.strides,[2,1]),"unchanged complete gradient values and geometry");
    need(d[26]===1n&&d[50]===1n&&d[11]===0n&&d[30]===1n&&d[38]===1n,"one original private gradient binding retains the complete live object");
    if(expectedCount!==undefined)need(count(d[25])===BigInt(expectedCount)&&d[25]===encoded(BigInt(expectedCount)),"exact original public count encoding");
    const leaf=api.capture(raw,roles.leaf),ld=leaf.complete_descriptor_words.map(BigInt);
    need(ld[45]!==0n&&ld[48]===BigInt(c.node)&&ld[49]===d[40],"leaf full private binding points to exact gradient incarnation");
    need(eq(c.complete_storage_row,initialGradient.complete_storage_row)&&eq(c.complete_Version_row,initialGradient.complete_Version_row)
      &&c.physical_hex===initialGradient.physical_hex,"all Storage/Version words and whole physical gradient bytes preserved");
    for(let i=0;i<84;i++)if(i!==24&&i!==25)need(c.complete_descriptor_words[i]===initialGradient.complete_descriptor_words[i],"all other84 descriptor fields preserved "+i);
    return c;
  }
  function resolve(word) {
    if(word.startsWith("$"+"{")&&word.endsWith("}")){const name=word.slice(2,-1);need(Object.hasOwn(roles,name),"already returned complete handle "+name);return BigInt(roles[name]);}
    need(/^(0|[1-9][0-9]*)$/.test(word),"literal unsigned word");const n=BigInt(word);need(n<=U64,"wire u64");return n;
  }
  function response(row,event) {
    need(row&&row.status===String(event.expected_status),"exact original public expected status");
    const raw=fromHex(row.response_hex);
    need(raw.length>=32&&hex(raw.slice(0,8))==="48544f5253503033"&&q(raw,8)===3n&&q(raw,24)===BigInt(event.expected_status),"whole HTORSP03 response header");
    if(event.expected_status){need(raw.length===32&&q(raw,16)===0n&&row.value===null,"complete canonical refused response");return {raw,value:null,payload:new Uint8Array(0)};}
    need(q(raw,16)===1n&&raw.length>=64&&q(raw,32)===BigInt(event.complete_words?.[0]??147)&&q(raw,40)===0n,"one complete expected successful response");
    const value=String(q(raw,48)),size=Number(q(raw,56));need(Number.isSafeInteger(size)&&raw.length===64+size&&row.value===value,"full reply extent/value");
    return {raw,value,payload:raw.slice(64)};
  }
  function republishPrediction(before,capture) {
    const slots=Number(q(before,B+16)),old=BigInt(capture.handle),oldSlot=Number(old&0xffffffn),oldAt=B+128+(oldSlot-1)*64;
    need(slots>=4&&slots<=65536&&q(before,oldAt)===old>>32n&&q(before,oldAt+8)===1n,"live retained Tensor row before republication");
    const oldWords=Array.from({length:8},(_,i)=>q(before,oldAt+8*i));
    need(oldWords[0]<0xffffffffn&&oldWords[7]===0n&&q(before,capture.descriptor_offset+200)===0n,"normal nonexhausted private-only owning gradient");
    let next=null;
    for(let slot=1;slot<=slots;slot++){const at=B+128+(slot-1)*64,live=slot===oldSlot?0n:q(before,at+8),generation=q(before,at);if(live===0n&&generation<0xffffffffn){next={slot,at,generation:generation+1n};break;}}
    need(next,"original first-free-slot allocation must fit after retiring one normal Tensor row");
    const handle=(next.generation<<32n)|(1n<<24n)|BigInt(next.slot),edits=[];
    for(let i=1;i<8;i++)edits.push([oldAt+8*i,0n]);
    const newWords=[next.generation,1n,...oldWords.slice(2,6),BigInt(capture.node),oldWords[7]];
    for(let i=0;i<8;i++)edits.push([next.at+8*i,newWords[i]]);
    edits.push([capture.descriptor_offset+192,handle],[capture.descriptor_offset+200,1n]);
    return {handle:String(handle),old_handle:capture.handle,old_slot:oldSlot,new_slot:next.slot,previous_selected_slot_generation:String(next.generation-1n),new_generation:String(next.generation),edits};
  }
  gradient(api.owner(),roles.gradient,1);
  for(const event of plan.events) {
    need(event.ordinal===report.steps.length,"all extra commands occur once in exact order");
    const before=Uint8Array.from(api.owner()),beforeGradient=gradient(before,roles.gradient),words=event.complete_words?.map(resolve)??null;
    const row=event.kind==="constructor"?api.create(event.constructor_role,plan.constructor):api.call(words,event.label,event.expected_status);
    const parsed=response(row,event),after=api.owner();let witness=null;
    need(api.publicCount()===startPublic+event.ordinal+1,"exactly one complete public frame per declared extra command");
    if(event.readonly)byteEqual(before,after,"whole Owner unchanged by read-only/public refusal "+event.label);
    if(event.kind==="canonical_duplicate") {
      need(parsed.value===roles.gradient&&parsed.payload.length===0,"duplicate91 returns the same canonical root with no payload");
      need(count(BigInt(beforeGradient.complete_descriptor_words[25]))===1n,"canonical duplicate starts with one root");
      gradient(after,roles.gradient,1);roles[event.bind_result]=parsed.value;
      witness={same_public_token:true,new_public_reference_acquired:false,raw200:"1",whole_Owner_unchanged:true};
    } else if(event.kind==="drop_bound") {
      need(parsed.value==="1"&&parsed.payload.length===0,"original successful202 drop result");
      need(BigInt(beforeGradient.complete_descriptor_words[25])===encoded(BigInt(event.before_count)),"exact count before public decrement");
      witness=fullExpectedDelta(before,after,[[beforeGradient.descriptor_offset+200,encoded(BigInt(event.after_count))]],event.label);
      gradient(after,roles.gradient,event.after_count);
      if(event.consume_owned_reference){need(owned.has(event.consume_owned_reference),"each owned141 payload reference is released once");owned.delete(event.consume_owned_reference);}
    } else if(event.kind==="closed_refusal") {
      need(parsed.value===null&&parsed.payload.length===0,"closed canonical token is refused without payload");
      witness={expected_status:1,whole_committed_Owner_unchanged:true,closed_handle:String(words[3])};
    } else if(event.kind==="republish") {
      const predicted=republishPrediction(before,beforeGradient);
      need(parsed.value===predicted.handle&&parsed.payload.length===0&&parsed.value!==roles.gradient,"original first-free slot and exact next generation");
      witness=fullExpectedDelta(before,after,predicted.edits,event.label);
      const old=roles.gradient;roles.gradient=parsed.value;
      const renewed=gradient(after,roles.gradient,1);
      api.replaceHeldRoot(old,roles.gradient,renewed);
      report.republications.push({...predicted,edits:predicted.edits.map(([offset,value])=>({offset,value:String(value)})),whole_Owner_delta:witness});
    } else if(event.kind==="constructor") {
      need(parsed.value!=="0"&&parsed.payload.length===0&&!Object.values(roles).includes(parsed.value),"normal constructor returns a distinct complete public handle");
      roles[event.bind_result]=parsed.value;
      const c=api.capture(after,parsed.value);need(c.dtype===0&&eq(c.shape,[3,2])&&eq(c.strides,[2,1])&&c.logical_hex==="00000000".repeat(6)&&c.requires_grad==="0","complete ordinary zero tensor constructor");
      witness={complete_capture:c};report.captures.push({label:event.label,tensor:c,state:api.identity(after)});
    } else if(event.kind==="enable") {
      need(parsed.value===roles[event.expected_value_role]&&parsed.payload.length===0,"original202 enable returns same token");
      const c=api.capture(after,parsed.value);need(c.requires_grad==="1"&&c.complete_descriptor_words[5]==="0"&&c.logical_hex==="00000000".repeat(6),"ordinary zero input becomes a tracked leaf");
      witness={complete_capture:c};
    } else if(event.kind==="softmax") {
      need(parsed.value!=="0"&&parsed.payload.length===0&&!Object.values(roles).includes(parsed.value),"normal public21 returns a distinct Softmax output");
      roles[event.bind_result]=parsed.value;api.registerExtraRoot(parsed.value);
      const c=api.capture(after,parsed.value);
      need(c.dtype===0&&eq(c.shape,[3,2])&&eq(c.strides,[2,1])&&c.logical_hex===plan.expected_softmax.logical_hex&&c.requires_grad==="1"&&c.complete_descriptor_words[5]==="20","exact normal zero-pair Softmax shape/value/canonical graph operation");
      witness={complete_capture:c};report.captures.push({label:event.label,tensor:c,state:api.identity(after)});
    } else if(event.kind==="query"||event.kind==="read") {
      const handle=roles[event.tensor_role],c=api.capture(after,handle);
      need(parsed.value===handle,"query/read returns the same full-generation token");
      if(event.capture_kind==="gradient"){need(c.node===originalNode&&c.logical_hex===plan.expected_gradient.logical_hex,"all aliases identify the actual original gradient");gradient(after,handle);}
      else need(c.logical_hex===plan.expected_softmax.logical_hex&&c.complete_descriptor_words[5]==="20","canonical Softmax output");
      if(event.kind==="query"){
        const expected=c.complete_expected_public_query.map(BigInt);need(parsed.payload.length===8*expected.length,"whole query payload extent");
        expected.forEach((value,i)=>need(q(parsed.payload,8*i)===value,"all complete public query fields"));
      }else need(hex(parsed.payload)===c.logical_hex,"entire public logical bytes equal complete physical-stride gather");
      report.captures.push({label:event.label,tensor:c,state:api.identity(after)});
      witness={complete_capture:c,whole_Owner_unchanged:true};
    } else if(event.kind==="owned_acquire") {
      need(parsed.value===roles.gradient&&parsed.payload.length===8&&String(q(parsed.payload,0))===roles.gradient,"one owned payload token; header duplicates token without owning another ref");
      need(BigInt(beforeGradient.complete_descriptor_words[25])===encoded(BigInt(event.before_count)),"exact141 count before acquire");
      witness=fullExpectedDelta(before,after,[[beforeGradient.descriptor_offset+200,encoded(BigInt(event.after_count))]],event.label);
      roles[event.bind_result]=parsed.value;need(!owned.has(event.bind_result),"new owned payload reference");owned.add(event.bind_result);
      gradient(after,roles.gradient,event.after_count);
    } else if(event.kind==="cleanup_extra") {
      need(parsed.value==="1"&&parsed.payload.length===0,"one ordinary147/action5 closes each extra root");
      api.forgetExtraRoot(roles[event.tensor_role]);
      witness={released_extra_handle:roles[event.tensor_role],final_reclamation_must_be_checked_by_original_complete_empty_Owner_reader:true};
    } else if(event.kind==="audit") {
      need(parsed.value==="1"&&parsed.payload.length===0,"original complete public53 audit passes");
      witness={whole_Owner_unchanged:true,public53_value:"1"};
    } else throw Error("undeclared normal transition "+event.kind);
    const afterGradient=gradient(after,roles.gradient);
    report.steps.push({ordinal:event.ordinal,label:event.label,kind:event.kind,expected_status:event.expected_status,request:row.request,request_hex:row.request_hex,response:row.response,response_hex:row.response_hex,before:api.identity(before),after:api.identity(after),complete_actual_public_raw200:afterGradient.complete_descriptor_words[25],witness});
    report.roles={...roles};
  }
  need(report.steps.length===39&&owned.size===0&&report.republications.length===2,"all39 commands, two owned references returned and two canonical republications");
  gradient(api.owner(),roles.gradient,1);
  Object.assign(report,{status:"PASS_COMPLETE_NORMAL_CANONICAL91_OWNED141_EXTENSION",additional_public_commands:39,owned_payload_references_acquired:2,owned_payload_references_released:2,remaining_original_public_root:roles.gradient,source_or_native_qualification_defined_by_outer_executor:true,final_original_lifecycle_still_required:true});
  return report;
}