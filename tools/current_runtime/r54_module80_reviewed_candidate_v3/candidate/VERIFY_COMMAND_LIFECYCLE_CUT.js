function verifyHalfCommandLifecycleCut(original, priorDraft, correctedDraft) {
 const U64=(1n<<64n)-1n,need=(v,m)=>{if(!v)throw Error(m)},str=v=>typeof v==="bigint"?v.toString():v;
 function parse(raw){
  const ls=raw.trimEnd().split("\n"),h=ls[0].match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)$/);
  need(h&&ls.at(-1)==="end","whole function syntax");let current=null;const blocks={},ssa=new Set();
  for(const l of ls.slice(1,-1)){const m=l.match(/^block (\w+)\(([^)]*)\)$/);if(m){need(!blocks[m[1]],"unique block");current={formal:m[2],params:m[2]?m[2].split(",").map(x=>x.split(":")[0]):[],lines:[]};need(current.params.length<=16,"block parameter bound");for(const n of current.params){need(!ssa.has(n),"unique SSA");ssa.add(n)}blocks[m[1]]=current;continue}
   need(current,"instruction block");const i=l.match(/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/);if(i){need(!ssa.has(i[1]),"unique SSA");ssa.add(i[1]);current.lines.push({name:i[1],type:i[2],op:i[3],args:i[4]?i[4].split(","):[],attrs:i[5]})}else current.lines.push({terminal:l.trim()});
  }
  for(const q of Object.values(blocks))need(q.lines.at(-1)?.terminal&&!q.lines.slice(0,-1).some(x=>x.terminal),"complete terminal");
  need(blocks[h[5]]&&blocks[h[5]].formal===h[2],"complete formal and entry names, order and types");
  return {name:h[1],entry:h[5],blocks};
 }
 const wholeNames=["gradient_object_command","gradient_assign","ranknshared3230_previous_gradient_assign","ranknshared3230_assign_finish",
 "ranknshared3230_census","ranknshared3230_binding_count","finish_command","scanad3845_private_gradient","scanad3845_binding_node",
 "scanad3845_gradient_retain","scanad3845_gradient_release","scanad3845_unbind","rankn_previous_private_tensor","node_retain","node_release",
 "gradient_gc_enqueue","dtype_original_gradient_gc_enqueue","retained_gc_enqueue_original","retained_temporary_root","tensor_dtype"];
 function run(draft,spec,options={}){
  const texts=Object.fromEntries(wholeNames.map(n=>[n,draft.changes[n]?.after.text||original[n].text]));
  for(const[n,v]of Object.entries(draft.added))if(n.startsWith("rankn_half_"))texts[n]=v.text;
  if(options.skipFinish)texts.ranknshared3230_assign_finish=texts.ranknshared3230_assign_finish.replace('completed:u64 = call(fs,fb) {"function":"finish_command"}','completed:u64 = const() {"value":1}');
  const P=Object.fromEntries(Object.entries(texts).map(([n,t])=>[n,parse(t)]));
  const memories={state:new Map(),input:new Map(),output:new Map()},events=[],writes=[];
  const ptr=n=>4096n+n*672n,get=(buf,a)=>memories[buf].get(a)||0n;
  const put=(buf,a,v)=>{memories[buf].set(a,v);writes.push({buffer:buf,address:str(a),value:str(v)});return v};
  const field=(n,o)=>get("state",ptr(n)+BigInt(o)),set=(n,o,v)=>memories.state.set(ptr(n)+BigInt(o),BigInt(v));
  const mk=(n,owner)=>{for(const[o,v]of Object.entries({0:5,32:owner?1:0,64:n,192:n,200:1,208:0,240:1,304:1,320:100+n,400:0,576:spec.dtype||5}))set(BigInt(n),Number(o),v)};
  mk(1,true);mk(2,false);mk(3,false);memories.state.set(8n,5n);
  const bind=(o,g)=>{set(BigInt(o),384,g);set(BigInt(o),392,g?100+g:0);set(BigInt(o),360,g?1:0)};
  bind(1,spec.noOld?0:2);
  if(!spec.noOld){set(2n,208,spec.shared?2:1);set(2n,400,spec.shared?2:1)}else set(2n,304,0);
  set(2n,200,spec.oldPublic?1:0);
  if(spec.shared){mk(4,true);bind(4,2)}else set(4n,304,0);
  if(spec.newDtype)set(3n,576,spec.newDtype);
  if(spec.ownerDetached)set(1n,32,0);
  if(spec.ownerBindingSource)set(1n,400,1);
  if(spec.badOldUID)set(1n,392,999);
  if(spec.history)set(3n,40,7);
  const target=spec.none?0n:spec.repeat?2n:spec.self?1n:3n;
  memories.input.set(0n,92n);memories.input.set(8n,1n);memories.input.set(16n,target);
  let steps=0,calls=0;
  function grad(n){return n>0n&&n<5n&&field(n,304)===1n&&field(n,432)===0n&&field(n,0)>4n&&field(n,0)<=64n&&field(n,32)===0n&&field(n,208)===field(n,400)&&field(n,400)<=4294967295n&&[40,48,56,72,80,88,280,288,328,360,384,392,600].every(x=>field(n,x)===0n)?1n:0n}
  function owner(n){if(!(n===1n||n===4n)||field(n,304)!==1n||field(n,400)!==0n||field(n,32)>1n||field(n,208)!==field(n,88)+field(n,600))return 0n;
   if(![40,48,56,72,80,280,288,328,176,296].every(x=>field(n,x)===0n))return 0n;
   const g=field(n,384);if(!g)return field(n,392)===0n&&field(n,360)===0n?1n:0n;
   return g!==n&&field(n,360)===1n&&field(n,392)===field(g,320)&&field(g,400)>0n&&grad(g)===1n&&field(g,576)===field(n,576)?1n:0n;
  }
  function collect(){
   events.push({kind:"collection",queued:[1n,2n,3n,4n].filter(n=>field(n,432)!==0n).map(str)});
   if(spec.finishError){put("state",0n,9n);return 0n}
   for(const n of [1n,2n,3n,4n])if(field(n,432)===1n&&field(n,200)===0n&&field(n,208)===0n&&field(n,400)===0n&&field(n,312)===0n){
     for(const o of [304,240,432,424])put("state",ptr(n)+BigInt(o),0n);
   }
   put("state",3968n,0n);put("state",3976n,0n);return 1n;
  }
  function external(n,a){
   if(n==="dptr")return ptr(a[1]);
   if(n==="getw"||n==="getr"||n.startsWith("r43_local_getw_")||["f64selection_state_word_v1","f64selection_low_state_word_r43_v1"].includes(n))return get(a[0],a[1]);
   if(n==="putw")return put(a[0],a[1],a[2]);
   if(n==="terror"){if(!get(a[0],0n))put(a[0],0n,a[1]);return 0n}
   if(n==="scanad3845_gradient")return a[2]===0n?grad(a[1]):0n;
   if(n==="ranknmmad3128_gradient")return [0n,4n].includes(field(a[1],576))&&a[2]===0n?grad(a[1]):0n;
   if(n==="gradient_leaf_state_r53_v1")return owner(a[1]);
   if(n==="ranknmmad3128_leaf")return [0n,4n].includes(field(a[1],576))?owner(a[1]):0n;
   if(n==="ranknmmad3128_shape_equal")return spec.badShape?0n:1n;
   if(n==="so_tensor_live")return a[1]>0n&&a[1]<5n?1n:0n;
   if(n==="retained_row")return spec.temporaryRoot&&a[1]===2n?10000n:0n;
   if(n==="so_uget")return a[1]===10056n?2n:0n;
   if(n==="graph_collect_since"||n==="graph_collect")return collect();
   if(n==="ranknmmad3128_gradient_public"){if(owner(a[1])===1n&&field(a[1],200)>0n)return a[1];external("terror",["state",9n]);return 0n}
   if(n==="rankngrad3227_public_optional"){if(a[1]===0n)return 0n;if(a[1]>0n&&a[1]<5n&&field(a[1],200)>0n)return a[1];external("terror",["state",9n]);return 0n}
   if(n==="rankngrad3227_previous_gradient_assign"){external("terror",["state",7n]);return 0n}
   throw Error("unmodeled cut boundary "+n);
  }
  function call(n,a){
   calls++;if(["node_retain","node_release","retained_gc_enqueue_original","finish_command","ranknshared3230_census","rankn_half_binding_census_r54_v1"].includes(n))events.push({kind:"call",function:n,arguments:a.map(str),oldQueued:str(field(2n,432)),oldLive:str(field(2n,304)),oldReferences:str(field(2n,208)),oldBindings:str(field(2n,400))});
   if(!P[n])return external(n,a);const p=P[n];let label=p.entry,values=a;
   for(;;){need(++steps<20000,"bounded complete HIA execution");const block=p.blocks[label];need(block&&block.params.length===values.length,"block arity");const env=new Map(block.params.map((x,i)=>[x,values[i]])),arg=n=>{need(env.has(n),"defined block operand "+n);return env.get(n)};let next;
    for(const i of block.lines){if(i.terminal){let m=i.terminal.match(/^ret\(([^)]*)\)$/);if(m)return arg(m[1]);m=i.terminal.match(/^jump (\w+)\(([^)]*)\)$/);if(m){next=[m[1],m[2]?m[2].split(",").map(arg):[]];break}m=i.terminal.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);need(m,"terminal grammar");const x=arg(m[1])?[m[2],m[3]]:[m[4],m[5]];next=[x[0],x[1]?x[1].split(",").map(arg):[]];break}
     const aa=i.args.map(arg);let v;
     if(i.op==="const"){const m=i.attrs.match(/^\{"value":([0-9]+)\}$/);need(m,"exact u64 const");v=BigInt(m[1]);need(v<=U64,"u64 constant range")}
     else if(i.op==="call"){const m=i.attrs.match(/^\{"function":"(\w+)"\}$/);need(m,"call attr");v=call(m[1],aa)}
     else if(i.op==="int.add.wrap")v=(aa[0]+aa[1])&U64;
     else if(i.op==="int.sub.wrap")v=(aa[0]-aa[1])&U64;
     else if(i.op==="int.mul.wrap")v=(aa[0]*aa[1])&U64;
     else if(i.op==="bit.or")v=aa[0]|aa[1];
     else if(i.op==="bit.and")v=aa[0]&aa[1];
     else if(i.op==="bool.and")v=aa[0]&&aa[1];
     else if(i.op==="bool.or")v=aa[0]||aa[1];
     else if(i.op==="select")v=aa[0]?aa[1]:aa[2];
     else if(i.op.startsWith("compare.")){const c=i.op.slice(8);v=({eq:()=>aa[0]===aa[1],ne:()=>aa[0]!==aa[1],lt:()=>aa[0]<aa[1],le:()=>aa[0]<=aa[1],gt:()=>aa[0]>aa[1],ge:()=>aa[0]>=aa[1]})[c]()}
     else throw Error("unsupported original instruction "+i.op);
     env.set(i.name,v);
    }
    need(next,"complete successor");[label,values]=next;
   }
  }
  const returned=options.direct?call("rankn_half_gradient_operation_r54_v1",["state",BigInt(options.leaf||0),3n,BigInt(options.mode)]):call("gradient_object_command",["input","output","state",0n,0n]);
  return {returned:str(returned),error:Number(get("state",0n)),wire_status:Number(get("output",8n)),wire_result:str(get("output",16n)),executed_block_steps:steps,complete_call_count:calls,
   lifecycle_events:events,complete_writes:writes,final_words:Object.fromEntries([1n,2n,3n,4n].map(n=>[str(n),Object.fromEntries([32,200,208,240,304,320,360,384,392,400,424,432,576,600].map(o=>[o,str(field(n,o))]))]))};
 }
 const controls=[],specs=[
 ["last_owner_replacement",{oldPublic:false},0],
 ["public_old_replacement",{oldPublic:true},0],
 ["shared_old_replacement",{shared:true,oldPublic:false},0],
 ["absent_old_assignment",{noOld:true},0],
 ["repeat_binding",{repeat:true,oldPublic:true},0],
 ["last_owner_none",{none:true,oldPublic:false},0],
 ["detached_owner_replacement",{ownerDetached:true},0],
 ["temporary_root_old",{temporaryRoot:true},0],
 ["dtype_mismatch",{newDtype:6},5],
 ["shape_mismatch",{badShape:true},2],
 ["self_binding",{self:true},2],
 ["bad_old_uid",{badOldUID:true},9],
 ["owner_is_binding_source",{ownerBindingSource:true},9],
 ["new_value_history",{history:true},7],
 ["finish_error",{finishError:true},9]
 ];
 for(const dtype of [5,6])for(const[label,input,expected0]of specs){
  const spec={...input,dtype};if(input.newDtype)spec.newDtype=dtype===5?6:5;
  const result=run(correctedDraft,spec),expected=expected0;
  need(result.error===expected&&result.wire_status===expected,label+" dtype"+dtype+" expected"+expected+" actual"+result.error);
  if(expected===0&&!spec.none){need(result.final_words["1"]["384"]===(spec.repeat?"2":"3"),"new binding");need(result.final_words[spec.repeat?"2":"3"]["208"]===result.final_words[spec.repeat?"2":"3"]["400"],"reference and binding equality")}
  if(label==="last_owner_replacement"){need(result.final_words["2"]["304"]==="0"&&result.final_words["2"]["432"]==="0","queued old retired");const old=run(priorDraft,spec);need(old.error===9&&!old.lifecycle_events.some(x=>x.function==="finish_command"),"old draft exact queue counterexample");controls.push({name:"prior_draft_queue_counterexample_dtype"+dtype,input:spec,result:old,expected_refusal:9})}
  if(label==="last_owner_none")need(result.final_words["1"]["384"]==="0"&&result.final_words["2"]["304"]==="0","last binding cleared and old retired");
  if(label==="dtype_mismatch"||label==="shape_mismatch"||label==="self_binding"||label==="new_value_history")need(!result.lifecycle_events.some(x=>["node_retain","node_release","finish_command"].includes(x.function)),"error before mutation and finish");
  controls.push({name:label+"_dtype"+dtype,input:spec,result,expected_error:expected});
 }
 for(const opt of [{direct:true,mode:2,leaf:0},{direct:true,mode:1,leaf:1}]){const r=run(correctedDraft,{},opt);need(r.error===9&&!r.lifecycle_events.some(x=>x.function==="node_retain"),"invalid operation rejected before mutation");controls.push({name:"invalid_operation_"+opt.mode+"_leaf"+opt.leaf,options:opt,result:r,expected_error:9})}
 const skipped=run(correctedDraft,{},{skipFinish:true});need(skipped.error===9,"negative removal of finish detected");controls.push({name:"negative_skip_finish",result:skipped,expected_error:9});
 return {schema:"r54.module80.complete-hia-command-lifecycle-cut-controls.v1",status:"PASS_SCOPED_COMMAND_ORDERING_CONTROLS",complete_controls:controls.length,controls,whole_executed_original_functions:wholeNames,
  cut_contracts:["word-addressed memory and dptr","full owner/gradient geometry predicates represented by explicit preconditions","shape equality","Owner storage live","retained-row lookup","public handle lookup","graph_collect_since retirement after actual queue insertion"],
  original_retained_queue_and_retain_release_bodies_executed:true,complete_new_half_count_census_assign_bodies_executed:true,
  full_owner_algorithm_qualified:false,native_executed:false,original_SOURCE_gate_qualified:false};
}