function reviewCanonical91Owned141Preparation(input, identity) {
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),checks=[],need=(ok,label,detail=null)=>{if(!ok)throw Error("canonical91 preparation review: "+label);checks.push({label,detail});};
  const fixed={
    sourceEvidenceRaw:{bytes:713727,sha256:"d2a5cd12ec57f5aabf1fd5f7d711592ab1ee817b3a02aeab8e5ca9492317529a"},
    originalInputRaw:{bytes:253715,sha256:"40f32aab32cc91dddc3a0a706f9fc1e3b1b8ef58f10ecd9477cfa8318659b3c9"},
    runnerBuilderCode:{bytes:7868,sha256:"c707342d1db92f9cd3a01de14f4a47a2a1014b8fa7da35fdfe7e358ed5d884e9"},
    runnerAssemblyRaw:{bytes:187770,sha256:"c0aa2cf3310466d62e9ca85672d6424f9ea8c755c49acc9401fed3bdb251efb5"},
    inputBuilderCode:{bytes:8238,sha256:"c9999b7324ff58079bf69090234843fb2ba2421dd47be1543da951e5540a97ab"},
    inputAssemblyRaw:{bytes:961725,sha256:"f3abc2c65df89fbee521586ab75c485cd02d28a0d7b18cc283c3a362e7b9fb24"},
    newInputRaw:{bytes:362838,sha256:"a58854a4f3f3de40890b06cee1c63f73a7ae7f050225fa1f567389c2769d7bec"},
    planCode:{bytes:5822,sha256:"45e6d16a2b6db67546f3ac7022a5cae0004ebc3f53b87f76452873c6bbb603ab"},
    exerciseCode:{bytes:14585,sha256:"b03898026b7697036d82aabbc7e4c9da84683b073b47da3fd49e1bbd6963bed8"},
    wireEncoderCode:{bytes:2078,sha256:"8914af5d20a10628152b5c1bae8b6c64ae512e719c0a209dc26b16519f3fd57f"},
    executionWrapperCode:{bytes:1460,sha256:"80dfbbbbd9f6f4b529791c4b5ac8f2d29d422dbc542a3745deb50846815a0b8d"}
  };
  for(const[key,pin]of Object.entries(fixed))need(typeof input[key]==="string"&&eq(identity(input[key]),pin),"complete fixed input "+key,pin);
  const source=JSON.parse(input.sourceEvidenceRaw),old=JSON.parse(input.originalInputRaw),assembly=JSON.parse(input.runnerAssemblyRaw),inputAssembly=JSON.parse(input.inputAssemblyRaw),candidate=JSON.parse(input.newInputRaw);
  const ev=code=>new Function("return ("+code+");")();
  need(JSON.stringify(old)===input.originalInputRaw&&JSON.stringify(candidate)===input.newInputRaw,"exact original and new compact JSON serializers");
  const sourceId={bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"};
  need(eq(source.whole_current_source_index.source,sourceId)&&source.whole_current_source_index.function_count===3434,"unchanged complete3434 source");
  need(eq(candidate.complete_source_index,old.complete_source_index)&&eq(candidate.complete_source_composition_report,old.complete_source_composition_report),"complete current-source index and composition proof unchanged");
  const funcs=source.complete_current_functions,names=Object.keys(funcs),facts=[];
  need(names.length===83,"all83 selected current complete functions present");
  const originFacts=source.complete_part_readbacks.flatMap(row=>row.selected_functions||row.selected||[]);
  for(const[name,f]of Object.entries(funcs)){
    need(f.name===name&&f.body.startsWith("fn "+name+"(")&&f.body.endsWith("\nend\n"),"entire selected function boundaries "+name);
    const pin=identity(f.body);need(eq(pin,{bytes:f.bytes,sha256:f.sha256}),"entire selected function identity "+name,pin);
    const calls=[...new Set([...f.body.matchAll(/"function":"([^"]+)"/g)].map(m=>m[1]))];
    need(eq(calls,f.callees),"entire selected function direct call census "+name);
    need(originFacts.some(x=>x.name===name&&x.offset===f.offset&&x.bytes===f.bytes&&x.sha256===f.sha256),"selected function bound to whole-part readback "+name);
    facts.push({name,offset:f.offset,...pin,callees:calls});
  }
  function replay(label,original,edits,expected){
    let raw=original;
    for(const[eIndex,e]of edits.entries()){
      need(eq(identity(raw),e.original),label+" complete before identity "+eIndex);
      const positions=[];for(let at=0;(at=raw.indexOf(e.before,at))>=0;at+=e.before.length)positions.push(at);
      const declared=e.positions||[e.position];need(eq(positions,declared),label+" complete exact occurrence positions "+eIndex);
      const next=raw.split(e.before).join(e.after);
      need(next.split(e.after).length-1===positions.length&&next.split(e.after).join(e.before)===raw,label+" complete global inverse "+eIndex);
      let reversed=next;
      for(let j=positions.length-1;j>=0;j--){const at=positions[j]+j*(e.after.length-e.before.length);need(reversed.slice(at,at+e.after.length)===e.after,label+" exact inverse interval "+eIndex+":"+j);reversed=reversed.slice(0,at)+e.before+reversed.slice(at+e.after.length);}
      need(reversed===raw&&eq(identity(next),e.derived),label+" entire coordinate inverse and after identity "+eIndex);
      raw=next;
    }
    need(raw===expected,label+" final entire file equality");
    for(const e of [...edits].reverse())raw=raw.split(e.after).join(e.before);
    need(raw===original,label+" complete all-edits inverse");
    return {edits:edits.length,original:identity(original),derived:identity(expected),whole_forward_and_two_inverses:true};
  }
  need(assembly.complete_runner_derivation.edits.length===11&&assembly.complete_generator_derivation.edits.length===4,"exact11 runner and4 generator transactions");
  const runnerProof=replay("runner",old.complete_runner,assembly.complete_runner_derivation.edits,assembly.complete_runner);
  const generatorProof=replay("generator",old.complete_runner_generator,assembly.complete_generator_derivation.edits,assembly.complete_runner_generator);
  const rebuilt=ev(input.runnerBuilderCode)(old,input.planCode,input.exerciseCode,identity);
  need(eq(rebuilt,assembly),"whole runner assembly independently regenerated, including complete ledgers");
  need(candidate.complete_runner===assembly.complete_runner&&candidate.complete_runner_generator===assembly.complete_runner_generator,"whole candidate runtime driver/generator bound to assembly");
  const sourceEvidenceLocator={blob:"f1e45d0240e3478faeabf4bcbe11092cda77fc58",...fixed.sourceEvidenceRaw};
  const rebuiltInput=ev(input.inputBuilderCode)(input.originalInputRaw,assembly,input.planCode,input.exerciseCode,sourceEvidenceLocator,identity);
  need(eq(rebuiltInput,inputAssembly)&&inputAssembly.complete_input===input.newInputRaw,"whole input assembly and all10 field transactions independently regenerated");
  need(inputAssembly.whole_source_transactions.length===10,"only10 whole JSON field edits");
  let raw=input.originalInputRaw;
  for(const[eIndex,e]of inputAssembly.whole_source_transactions.entries()){
    need(eq(identity(raw),e.original)&&raw.slice(e.offset,e.offset+e.before.length)===e.before,"input complete before interval "+eIndex);
    const next=raw.slice(0,e.offset)+e.after+raw.slice(e.offset+e.before.length);
    need(eq(identity(next),e.derived)&&next.slice(0,e.offset)+e.before+next.slice(e.offset+e.after.length)===raw,"input whole coordinate inverse "+eIndex);
    if(e.operation==="replace-complete-top-level-field")need(next.split(e.after).length===2&&next.replace(e.after,e.before)===raw,"input unique whole-field inverse "+eIndex);
    else need(e.operation==="append-complete-top-level-field"&&e.offset===raw.length-1&&e.before==="}","new complete field only appended at original EOF "+eIndex);
    raw=next;
  }
  need(raw===input.newInputRaw,"whole candidate input from independent interval replay");
  for(const e of [...inputAssembly.whole_source_transactions].reverse())raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);
  need(raw===input.originalInputRaw,"all10 input transactions recover original raw input");
  const allowed=new Set(inputAssembly.whole_source_transactions.map(e=>e.key));
  for(const key of Object.keys(old))if(!allowed.has(key))need(eq(candidate[key],old[key]),"whole unchanged top-level original input "+key);
  for(const[key,pin]of Object.entries(candidate.fixed_code_identities))need(eq(identity(candidate[key]),pin),"whole fixed executable source "+key,pin);
  need(candidate.complete_executor===old.complete_executor&&candidate.complete_original_engine===old.complete_original_engine&&candidate.complete_original_session===old.complete_original_session,"original executor, engine and bounded Session unchanged");
  need(old.complete_original_session.includes('ordinal<8')&&old.complete_original_session.includes('new Uint8Array(1<<20)')&&old.complete_original_session.includes('1000000000'),"unchanged original8 retry/1MiB reply/one-billion entry instruction limits");
  for(const code of [candidate.complete_runner,input.exerciseCode,input.wireEncoderCode,input.executionWrapperCode])need(typeof ev(code)==="function","new JS function syntax parsed without invoking its lifecycle");
  const plan=ev(input.planCode)();
  need(eq(plan,candidate.canonical91_owned141_extension.complete_plan),"complete plan equals immutable input");
  need(plan.events.length===39&&plan.combined_public_commands===161&&plan.original_commands_retained_in_original_order===122,"39 additional complete commands with122 original symbols");
  const base=source.complete_active122_fixture.cases[0],baseEvents=base.plan.complete_noninitial_event_templates;
  need(eq(base.recipe,old.complete_case)&&eq(base.reference,old.complete_reference)&&baseEvents.length===122,"whole already-published original fixture/reference/122 event plan");
  need(baseEvents[46].label==="first-gradient:c:read"&&baseEvents[47].label==="Owner-first-backward-all-gradients"&&baseEvents[48].label==="clear-first-binding:a","precise contiguous insertion boundary before original clear");
  const expectedKinds=["canonical_duplicate","query","read","query","read","drop_bound","closed_refusal","closed_refusal","republish","query","read","closed_refusal","canonical_duplicate","constructor","enable","softmax","query","read","owned_acquire","query","read","owned_acquire","query","read","drop_bound","query","read","drop_bound","query","read","drop_bound","closed_refusal","closed_refusal","republish","query","read","cleanup_extra","cleanup_extra","audit"];
  need(eq(plan.events.map(e=>e.kind),expectedKinds),"all39 independently specified lifecycle event kinds/order");
  const expectedOpcodes=[91,202,202,202,202,202,202,202,91,202,202,202,91,147,202,21,147,147,141,202,202,141,202,202,202,202,202,202,202,202,202,202,202,91,202,202,147,147,53];
  const roles=new Set(["leaf","gradient","original"]);let originalRefs=0,addedRefs=0,count=1,acquired=0,returned=0,republications=0;const countTrace=[1],eventReview=[];
  baseEvents.forEach(e=>{if(e.expected_status!==0)originalRefs++;});
  for(const[eIndex,e]of plan.events.entries()){
    need(e.ordinal===eIndex&&typeof e.label==="string"&&e.label.startsWith("public-reference:")=== (e.kind!=="constructor"),"declared unique event ordinal/label "+eIndex);
    const opcode=e.kind==="constructor"?147:Number(e.complete_words[0]);need(opcode===expectedOpcodes[eIndex],"exact original wire opcode "+eIndex);
    if(e.kind!=="constructor"){
      need(e.complete_words.length===8,"full8-word request "+eIndex);
      e.complete_words.forEach(w=>{if(w.startsWith("$"+"{"))need(w.endsWith("}")&&roles.has(w.slice(2,-1)),"only already-returned complete role "+eIndex+":"+w);else need(/^(0|[1-9][0-9]*)$/.test(w)&&BigInt(w)<(1n<<64n),"exact u64 literal "+eIndex+":"+w);});
    }
    if(e.bind_result)roles.add(e.bind_result);
    if(e.expected_status!==0){addedRefs++;need(e.kind==="closed_refusal"&&e.expected_status===1&&e.readonly===true,"normal closed-public-token refusal1 "+eIndex);}
    if(e.kind==="canonical_duplicate"){need(count===1&&e.readonly===true,"duplicate91 preserves one canonical publication "+eIndex);countTrace.push(count);}
    if(e.kind==="owned_acquire"){need(Number(e.complete_words[0])===141&&e.complete_words[5]==="1"&&e.expected_payload_references===1&&e.header_owns_reference===false&&e.before_count===count&&e.after_count===count+1,"one owned payload reference and no header ownership "+eIndex);count++;acquired++;countTrace.push(count);}
    if(e.kind==="drop_bound"){need(e.complete_words[0]==="202"&&e.complete_words[2]==="4"&&e.before_count===count&&e.after_count===count-1,"original202/action4 one-reference decrement "+eIndex);count--;if(e.consume_owned_reference)returned++;countTrace.push(count);}
    if(e.kind==="republish"){need(count===0&&e.replace_original_held===true,"publish only after canonical count zero "+eIndex);count=1;republications++;countTrace.push(count);}
    if(e.kind==="cleanup_extra")need(e.complete_words[0]==="147"&&e.complete_words[2]==="5","original147/action5 extra root release "+eIndex);
    eventReview.push({ordinal:eIndex,label:e.label,opcode,expected_status:e.expected_status,kind:e.kind,expected_public_reference_count:count});
  }
  need(eq(countTrace,plan.expected_public_count_trace)&&count===1&&acquired===2&&returned===2&&republications===2,"complete count1/0/1/2/3/2/1/0/1 lifecycle with two independent owned references returned");
  need(originalRefs===16&&addedRefs===5&&plan.combined_refusals===21,"all16 original plus5 closed-token refusals unchanged");
  need(plan.events.filter(e=>e.kind==="query").length===9&&plan.events.filter(e=>e.kind==="read").length===9,"nine complete query/read pairs");
  const combined=[...baseEvents.slice(0,47).map(e=>({kind:"original",ordinal:e.ordinal,complete_event:e})),...plan.events.map(e=>({kind:"extension",ordinal:e.ordinal,complete_event:e})),...baseEvents.slice(47).map(e=>({kind:"original",ordinal:e.ordinal,complete_event:e}))];
  need(combined.length===161&&eq(combined.filter(e=>e.kind==="original").map(e=>e.complete_event),baseEvents),"whole original122 symbolic events survive in exact original order");
  const math=ev(candidate.complete_reverse_reference)(candidate.complete_case);
  need(eq(math,candidate.complete_reference),"independent complete finite JS mathematics reexecuted, no HIA");
  need(plan.expected_gradient.logical_hex===math.leaf_gradients.b.logical_hex&&eq(plan.expected_gradient.shape,math.leaf_gradients.b.shape),"complete exact original b.grad values");
  need(eq(plan.constructor.shape,[3,2])&&eq(plan.constructor.strides,[2,1])&&plan.constructor.physical_hex==="00000000".repeat(6)&&plan.constructor.requires===0&&plan.constructor.offset===0,"ordinary new zero6 F32 constructor");
  need(eq(plan.events[15].complete_words,["21","20","$"+"{edge_input}","1","0","0","0","0"])&&plan.expected_softmax.logical_hex==="0000003f".repeat(6),"public21/op20 Softmax zero-pair mathematical .5 expectation");
  const anchors=[
    ["gradient_get_public",'{"function":"ranknmmad3128_previous_gradient_get_public"}'],
    ["ranknmmad3128_previous_gradient_get_public",'{"function":"gradient_binding"}'],
    ["ranknmmad3128_previous_gradient_get_public",'{"function":"publish_tensor"}'],
    ["publish_tensor",'{"function":"retained_publish_original"}'],
    ["retained_publish_original",'already_public:bool = compare.ge(previous_public_count,v163)'],
    ["retained_publish_original",'public_word:u64 = select(already_public,previous_public_word,v163)'],
    ["retained_publish_original",'{"function":"so_slot_drop"}'],
    ["retained_publish_original",'{"function":"so_slot_new"}'],
    ["so_slot_new",'v44:u64 = int.add.wrap(v42,v43)'],
    ["so_slot_drop",'v17:u64 = const() {"value":56}'],
    ["native_softmin_protocol_targeted",'{"function":"native_softmin_protocol_public_acquire"}'],
    ["native_softmin_protocol_targeted_command",'v45:u64 = int.mul.wrap(v42,v44)'],
    ["native_softmin_protocol_public_acquire",'v37:u64 = bit.or(v36,v35)'],
    ["native_softmin_protocol_public_count",'v11:u64 = const() {"value":2}'],
    ["ranknmmad3128_drop_tensor",'branch drop_multiple protocol_decrement(v8,v14,drop_count) protocol_last(v8,v14)'],
    ["ranknmmad3128_drop_tensor",'{"function":"graph_collect"}'],
    ["rankn_previous_public_node",'v100:u64 = call(v89,v99) {"function":"terror"}'],
    ["ua2019_gradient_binding",'{"function":"private_tensor"}'],
    ["ua2019_gradient_reference_release",'{"function":"node_release"}'],
    ["graph_collect_since",'v92:u64 = const() {"value":400}'],
    ["targeted_grad_previous_command",'{"function":"native_softmin_protocol_targeted_command"}'],
    ["softmin_protocol_previous_command",'{"function":"softmax"}']
  ];
  for(const[name,anchor]of anchors)need(funcs[name].body.includes(anchor),"complete original source anchor "+name+":"+anchor);
  need(!funcs.ranknmmad3128_previous_gradient_get_public.callees.includes("native_softmin_protocol_public_acquire")&&!funcs.publish_tensor.callees.includes("native_softmin_protocol_public_acquire")&&!funcs.retained_publish_original.callees.includes("native_softmin_protocol_public_acquire"),"low-rank canonical publication has no acquire call");
  const protocol=source.complete_original_protocol_files["tools/gradient_objects/PROTOCOL.md"].content,ownedDoc=source.complete_original_owned_protocol_sources.readme.content,torch=source.complete_fixed_Torch_sources;
  need(protocol.includes("Public closure invalidates that token.")&&protocol.includes("creates a fresh public generation."),"full original normative public closure and generation contract");
  need(ownedDoc.includes("one acquired public reference per payload handle.")&&ownedDoc.includes("neither executes backward nor writes .grad nor consumes Saved tensors."),"original bounded141 owned-reference identity contract");
  need(torch.pyobject_preservation.content.includes("return Py_NewRef(obj);")&&torch.python_variable.content.includes("PropertyGrad")&&torch.python_variable.content.includes("THPVariable_Wrap"),"fixed Torch wrapper ownership source distinct from HIA count");
  need(input.exerciseCode.includes("before.length===after.length")&&input.exerciseCode.includes("all_other_Owner_bytes_equal:true")&&input.exerciseCode.includes("i!==24&&i!==25")&&input.exerciseCode.includes("complete_storage_row,initialGradient.complete_storage_row")&&input.exerciseCode.includes("complete_Version_row,initialGradient.complete_Version_row"),"actual observer requires full Owner deltas, other82 descriptor words and complete original Storage/Version bytes");
  need(input.exerciseCode.includes("slot===oldSlot?0n")&&input.exerciseCode.includes("generation+1n")&&input.exerciseCode.includes("new_slot:next.slot"),"first eligible actual Tensor slot and its own generation are predicted; no same-slot assumption");
  need(input.exerciseCode.includes('raw.length===32&&q(raw,16)===0n&&row.value===null')&&input.exerciseCode.includes('event.readonly)byteEqual(before,after'),"canonical32-byte refusal and whole committed Owner unchanged");
  need(input.exerciseCode.includes("owned.size===0")&&candidate.complete_runner.includes('observeEmptyOwner(session.state,[])'),"all explicit owned references returned and original full emptyOwner remains final gate");
  need(input.wireEncoderCode.includes("3688527548797375560n")&&old.complete_original_session.includes("3688527548797375560n")&&input.wireEncoderCode.includes("96n+BigInt(geometry.length)")&&old.complete_original_session.includes("96+geo.length"),"new independent wire encoder uses original full96-byte record and constructor payload layout");
  need(candidate.complete_runner.includes("firstGrads.b=capture")&&candidate.complete_runner.includes("live[at]=newHandle;held.b=newHandle"),"new actual generation replaces only original b.grad role/live root");
  need(candidate.qualification.actual_HIA_execution===false&&candidate.qualification.actual_native===false&&candidate.qualification.actual_Torch===false&&candidate.qualification.final_qualification==="HOLD","no new execution success inherited");
  return {schema:"heptatorch.current3434.canonical91-owned141.preparation-source-review.v1",status:"PASS_COMPLETE_SOURCE_PREPARATION_EXECUTION_PENDING",checks:checks.length,complete_checks:checks,complete_fixed_inputs:fixed,whole_source:sourceId,complete_current_selected_function_facts:facts,complete_runner_replay:runnerProof,complete_generator_replay:generatorProof,complete_input_transactions:10,complete_event_expectations:eventReview,complete_combined_symbolic_plan:combined,complete_independent_mathematical_reference:math,counts:{original_public_commands:122,new_public_commands:39,total_public_commands:161,original_refusals:16,new_closed_token_refusals:5,total_refusals:21,original_tensor_observations:29,new_query_read_pairs:9,owned_payload_acquires:2,owned_payload_drops:2,canonical_republications:2},scope:{HIA_source_modified:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,Owner_constructed_or_injected:false,selected83_source_bodies_audited:true,complete3434_call_graph_reproved:false,old_source_execution_not_transferred:true,first47_original_raw_frames_expected_unchanged:true,later_original_handle_generations_may_change:true,actual_new_trace_and_all_original_cleanup_still_required:true,final_qualification:"HOLD"}};
}