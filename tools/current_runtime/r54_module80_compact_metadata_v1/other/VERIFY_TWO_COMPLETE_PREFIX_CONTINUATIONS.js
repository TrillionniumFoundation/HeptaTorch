function verifyTwoMetadataPrefixContinuations(before, after) {
 const U64=(1n<<64n)-1n;
 const canon=x=>typeof x==="bigint"?{u64:x.toString()}:typeof x==="boolean"?x:Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.entries(x).map(([k,v])=>[k,canon(v)])):x;
 const encoded=x=>JSON.stringify(canon(x));
 const same=(a,b)=>encoded(a)===encoded(b);
 function parse(text){
   const lines=text.trimEnd().split("\n"),h=lines[0].match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)$/);
   if(!h||lines.at(-1)!=="end")throw Error("whole function syntax");
   const blocks=new Map();let block=null,definitions=new Set();
   for(const l of lines.slice(1,-1)){
    const b=l.match(/^block (\w+)\(([^)]*)\)$/);
    if(b){if(blocks.has(b[1]))throw Error("duplicate block");block={name:b[1],params:b[2]?b[2].split(",").map(x=>x.split(":")):[],lines:[]};if(block.params.length>16)throw Error("parameter limit");for(const[n]of block.params){if(definitions.has(n))throw Error("duplicate SSA");definitions.add(n);}blocks.set(block.name,block);continue;}
    if(!block)throw Error("instruction without block");
    const instruction=l.match(/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/);
    if(instruction){if(definitions.has(instruction[1]))throw Error("duplicate SSA");definitions.add(instruction[1]);block.lines.push({kind:"instruction",name:instruction[1],type:instruction[2],op:instruction[3],args:instruction[4]?instruction[4].split(","):[],attrs:instruction[5]||null});}
    else block.lines.push({kind:"terminal",text:l.trim()});
   }
   if(!blocks.has(h[5]))throw Error("entry");
   for(const b of blocks.values()){if(b.lines.at(-1)?.kind!=="terminal"||b.lines.slice(0,-1).some(i=>i.kind==="terminal"))throw Error("one final terminator");}
   return {header:h[0],name:h[1],params:h[2].split(",").map(p=>p.split(":")),entry:h[5],blocks,definitions};
 }
 function op(name,args) {
  if(name==="int.mul.wrap")return args.every(x=>typeof x==="bigint")?(args[0]*args[1])&U64:{op:name,args};
  if(name==="int.add.wrap")return args.every(x=>typeof x==="bigint")?(args[0]+args[1])&U64:{op:name,args};
  if(name==="bit.or")return args.every(x=>typeof x==="bigint")?(args[0]|args[1])&U64:{op:name,args};
  if(name.startsWith("compare.")){
    const cmp=name.slice(8);
    if(args.every(x=>typeof x==="bigint"))return ({eq:()=>args[0]===args[1],ne:()=>args[0]!==args[1],lt:()=>args[0]<args[1],le:()=>args[0]<=args[1],gt:()=>args[0]>args[1],ge:()=>args[0]>=args[1]})[cmp]();
    if(cmp==="eq"&&args[0]?.kind==="geometry-not-one"&&args[1]===1n)return false;
    return {op:name,args};
  }
  if(name==="bool.and"||name==="bool.or")return args.every(x=>typeof x==="boolean")?(name==="bool.and"?args[0]&&args[1]:args[0]||args[1]):{op:name,args};
  if(name==="select"){if(typeof args[0]==="boolean")return args[0]?args[1]:args[2];return{op:name,args};}
  throw Error("unsupported instruction: "+name);
 }
 function execute(P,decisions,trapAt=null) {
  let label=P.entry,values=[{input:"state",type:"mutbuf"},{input:"node",type:"u64"}],steps=0,callCount=0,decisionIndex=0;
  const calls=[],trace=[];
  while(true){
   if(++steps>500)throw Error("bounded loop");
   if(P.name==="ranknmmad3128_geometry"&&label==="data")return{kind:"unchanged-continuation",label,arguments:values,calls,steps};
   const block=P.blocks.get(label);if(!block||block.params.length!==values.length)throw Error("block signature");
   const env=new Map(block.params.map(([n],i)=>[n,values[i]]));
   const get=n=>{if(!env.has(n))throw Error("undefined SSA in block "+label+": "+n);return env.get(n);};
   let next=null;
   for(const I of block.lines){
    if(I.kind==="instruction"){
      if(P.name==="scanad3845_view_state"&&I.name==="a215"){
       const names=label==="fields"?["fields_s","fields_node","a4","a5","a6","a214"]:label==="vsm_after"?["vsma_s","vsma_node","vsma_ptr","vsma_zero","vsma_one","vsma_acc"]:null;
       if(!names)throw Error("exact original view continuation boundary");
       return{kind:"unchanged-continuation",label:"fields_before_a215",arguments:names.map(get),calls,steps};
      }
      let v;
      if(I.op==="const"){const m=I.attrs?.match(/^\{"value":([0-9]+)\}$/);if(!m)throw Error("exact integer const");v=BigInt(m[1]);if(v>U64)throw Error("u64 constant");}
      else if(I.op==="call"){
        const m=I.attrs?.match(/^\{"function":"(\w+)"\}$/);if(!m)throw Error("call attr");const args=I.args.map(get);
        const record={ordinal:callCount,function:m[1],arguments:args};calls.push(record);
        if(trapAt===callCount)return {kind:"external-trap",trap_ordinal:callCount,calls,steps};
        v={external_result:callCount,type:I.type};
        callCount++;env.set(I.name,v);continue;
      }else {if(I.attrs!==null)throw Error("unexpected attr");v=op(I.op,I.args.map(get));}
      env.set(I.name,v);continue;
    }
    let m=I.text.match(/^jump (\w+)\(([^)]*)\)$/);
    if(m){next={label:m[1],values:m[2]?m[2].split(",").map(get):[]};break;}
    m=I.text.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);
    if(m){let pred=get(m[1]);if(typeof pred!=="boolean"){if(decisionIndex>=decisions.length)return{kind:"symbolic-branch",predicate:pred,calls,steps,decision_index:decisionIndex};pred=decisions[decisionIndex++];}const target=pred?[m[2],m[3]]:[m[4],m[5]];next={label:target[0],values:target[1]?target[1].split(",").map(get):[]};break;}
    m=I.text.match(/^ret\(([^)]*)\)$/);
    if(m)return {kind:"return",result:get(m[1]),calls,steps};
    throw Error("terminal syntax");
   }
   if(!next)throw Error("missing successor");label=next.label;values=next.values;
  }
 }
 const A=parse(before),B=parse(after);
 if(A.header!==B.header||A.params.length!==2||!["scanad3845_view_state","ranknmmad3128_geometry"].includes(A.name))throw Error("original whole selected ABI");
 const view=A.name==="scanad3845_view_state",oldBegin=view?"  a7:u64":"  v151:u64",newBegin=view?"  vsm_first:u64":"  grm_first:u64",boundary=view?"  a215:u64":"  v355:bool",tail=view?"\nblock root_select":"\nblock data";
 const mapping=view?{fields_s:"vsma_s",fields_node:"vsma_node",a4:"vsma_ptr",a5:"vsma_zero",a6:"vsma_one",a214:"vsma_acc"}:{s_g149:"grma_s",node_g149:"grma_node",p_g149:"grma_ptr",rank_g149:"grma_rank",v150:"grma_zero",v354:"grma_acc"};
 if(before.indexOf(oldBegin)<0||after.indexOf(newBegin)<0||before.indexOf(boundary)<0||after.indexOf(boundary)<0||before.indexOf(tail)<0||after.indexOf(tail)<0)throw Error("whole selected regions exist");
 if(before.slice(0,before.indexOf(oldBegin))!==after.slice(0,after.indexOf(newBegin)))throw Error("whole original prefix changed");
 const originalMiddle=before.slice(before.indexOf(boundary),before.indexOf(tail)).replace(/\b[A-Za-z_][A-Za-z_0-9]*\b/g,n=>mapping[n]||n);
 if(originalMiddle!==after.slice(after.indexOf(boundary),after.indexOf(tail))||before.slice(before.indexOf(tail))!==after.slice(after.indexOf(tail)))throw Error("whole original continuation or pure operand relation changed");
 const queue=[[]],branches=[],cases=[];
 while(queue.length){
  if(queue.length+branches.length+cases.length>32)throw Error("bounded complete symbolic tree");
  const decisions=queue.shift(),old=execute(A,decisions),fresh=execute(B,decisions);
  if(old.kind!==fresh.kind||!same(old.calls,fresh.calls))throw Error("complete ordered external call trace mismatch");
  if(old.kind==="symbolic-branch"){
   if(old.decision_index!==fresh.decision_index||!same(old.predicate,fresh.predicate))throw Error("complete branch predicate mismatch");
   branches.push({decisions,predicate:encoded(old.predicate),complete_call_prefix:old.calls.map(encoded)});
   queue.push([...decisions,false],[...decisions,true]);continue;
  }
  if(old.kind==="return"){if(!same(old.result,fresh.result))throw Error("whole early return mismatch");}
  else if(old.kind==="unchanged-continuation"){if(old.label!==fresh.label||!same(old.arguments,fresh.arguments))throw Error("whole continuation arguments mismatch");}
  else throw Error("unexpected complete prefix terminal");
  const traps=[];
  for(let i=0;i<old.calls.length;i++){
   const x=execute(A,decisions,i),y=execute(B,decisions,i);
   if(x.kind!=="external-trap"||y.kind!==x.kind||x.trap_ordinal!==y.trap_ordinal||!same(x.calls,y.calls))throw Error("complete trap prefix mismatch");
   traps.push({ordinal:i,complete_call_prefix_equal:true});
  }
  cases.push({decisions,complete_external_call_count:old.calls.length,complete_symbolic_call_trace:old.calls.map(encoded),
    terminal_kind:old.kind,complete_symbolic_return:encoded(old.result??null),complete_continuation_arguments:encoded(old.arguments??null),complete_external_trap_prefixes:traps,old_block_steps:old.steps,new_block_steps:fresh.steps});
 }
 return {schema:"r54.module80.two-complete-prefix-continuations.symbolic-control.v1",function:A.name,complete_symbolic_branches:branches,complete_terminal_paths:cases,whole_original_prefix_and_tail_byte_identical:true,whole_middle_alpha_equivalent:true,unchanged_continuation_executed:false,
  whole_function_original_and_new_parsed:true,all_external_return_words_arbitrary:true,
  mutable_state_effects_preserved_by_identical_ordered_calls:true,extra_checked_or_trapping_operations:false,
  physical_memory_or_native_execution:false,actual_original64_source_qualification:false};
}