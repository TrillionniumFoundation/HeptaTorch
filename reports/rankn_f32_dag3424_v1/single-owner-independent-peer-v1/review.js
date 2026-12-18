function reviewSingleOwnerUnitRepair(inputs, identity) {
  "use strict";
  const need=(x,m)=>{if(!x)throw Error("independent single Owner review: "+m);};
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const checks=[];
  const check=(x,m)=>{need(x,m);checks.push(m);};
  const fixed={
    patch:{bytes:366381,sha256:"33c340566c9b5f669ef03a16fc10c234561a9adeab4d5d4b158fcc0ea79167b0"},
    unit:{bytes:205173,sha256:"0bc4c92e93924e4f80d36b052902a8aae838d64a0100b10f0e2612a68d15983b"},
    graft:{bytes:210020,sha256:"cf8774c0b3061497ba2977526c92fecc3b6d19bfe0e5eb5dad5a63d9808276c7"},
    compiler:{bytes:86483,sha256:"3c31aebb1114987142c14742cd10ee3efb6967fb25b74c7d1fdb5620947466a0"},
    newSourceIndex:{bytes:33013,sha256:"9a0c66affe483f9e3021899bd73327ec1c2d417a8d975a2a06508cdfc10c30b9"},
    capacity:{bytes:15968,sha256:"5d9d0494198bc4159d81b714f0571045333fc8ac000e33fddd69bab146a3f6f3"},
    ownedAdapter:{bytes:13438,sha256:"100f30829aec80caf1b333c67e936a259ae96eb08010e4c04c80012025b0aa12"},
    ownedAdditions:{bytes:5030,sha256:"2672ff04f50027c7310f9e7eb976aedbfb7db4d8d60d2d01d2b3c7e0436d4485"},
    borrowedAdapter:{bytes:10377,sha256:"b7e0c4c0f866b0cdae5cce1ce56bcdb316ae852223628aba2073300eec330665"},
    bootstrap:{bytes:9674,sha256:"f266649202aa433e489bbbed1dc85eec65f9b838159ad9827e7209fccca48782"},
    nativeBuilder:{bytes:4914,sha256:"2380e0102a044b868caaa468473868f65e17fab2dc2616062fc49822827bb96a"}
  };
  for(const [name,pin] of Object.entries(fixed)) check(typeof inputs[name]==="string"&&equal(identity(inputs[name]),pin),"entire fixed input "+name);
  const packet=JSON.parse(inputs.patch),graft=JSON.parse(inputs.graft),index=JSON.parse(inputs.newSourceIndex);
  const author=packet.complete_result;
  check(equal(packet.original_graft_identity,fixed.graft),"author exact original graft identity");
  const authorsReplay=new Function("return ("+packet.complete_deriver+"\n);")()(graft,inputs.unit,identity);
  check(equal(authorsReplay,author),"entire author derivation result independently replayed equal");
  const types=s=>s===""?[]:s.split(",").map(p=>{const m=/^([A-Za-z_]\w*):([A-Za-z_]\w*)$/.exec(p);need(m,"typed parameter "+p);return {name:m[1],type:m[2]};});
  const args=s=>s===""?[]:s.split(",").map(x=>{need(/^[A-Za-z_]\w*$/.test(x),"argument token "+x);return x;});
  function parse(raw,withModule) {
    let cursor=0,prefix="";
    const imports=[],functions=[],names=new Set();
    if(withModule){
      const h=/^hia-asm\.v1 hepta\.hia\.program\.v8 [A-Za-z_]\w*\nexports\([A-Za-z_,0-9]*\)\n/.exec(raw);
      need(h,"whole exact module prefix");cursor=h[0].length;
      while(raw.startsWith("fn ",cursor)){
        const line=raw.slice(cursor,raw.indexOf("\n",cursor)+1);
        const m=/^fn ([A-Za-z_]\w*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) external\(\)\n$/.exec(line);
        if(!m)break;
        need(!names.has(m[1]),"unique imported symbol");names.add(m[1]);
        imports.push({name:m[1],header:line,params:types(m[2]),returns:m[3]?m[3].split(","):[],effects:m[4]});cursor+=line.length;
      }
      prefix=raw.slice(0,cursor);
    }
    while(cursor<raw.length) {
      const h=/^fn ([A-Za-z_]\w*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z_]\w*)\)\n/.exec(raw.slice(cursor));
      need(h,"continuous function header at "+cursor);
      const end=raw.indexOf("\nend\n",cursor);need(end>=cursor,"complete function end");
      const text=raw.slice(cursor,end+5);
      need(!names.has(h[1]),"unique local function "+h[1]);names.add(h[1]);
      const f={name:h[1],offset:cursor,text,header:h[0],params:types(h[2]),returns:h[3]?h[3].split(","):[],effects:h[4],entry:h[5],blocks:[]};
      const rest=text.slice(h[0].length,-4);
      const lines=rest.split("\n");need(lines.pop()==="","complete block newline");
      let b=null;
      for(const line of lines) {
        const bm=/^block ([A-Za-z_]\w*)\(([^)]*)\)$/.exec(line);
        if(bm){if(b)need(b.terminator,"prior block terminated");b={name:bm[1],params:types(bm[2]),lines:[],ops:[],edges:[],terminator:null};need(!f.blocks.some(x=>x.name===b.name),"unique block");f.blocks.push(b);continue;}
        need(b&&!b.terminator,"instruction inside live block");b.lines.push(line);
        const op=/^  (.+?) = ([A-Za-z_][A-Za-z_0-9.]*)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
        if(op){const out=types(op[1]),attributes=op[4]===undefined?null:JSON.parse(op[4]);b.ops.push({outputs:out,opcode:op[2],args:args(op[3]),attributes,line});continue;}
        const ret=/^  ret\(([^)]*)\)$/.exec(line);
        if(ret){b.terminator={kind:"ret",args:args(ret[1]),line};continue;}
        const jump=/^  jump ([A-Za-z_]\w*)\(([^)]*)\)$/.exec(line);
        if(jump){b.terminator={kind:"jump",condition:null,line};b.edges=[{target:jump[1],args:args(jump[2])}];continue;}
        const branch=/^  branch ([A-Za-z_]\w*) ([A-Za-z_]\w*)\(([^)]*)\) ([A-Za-z_]\w*)\(([^)]*)\)$/.exec(line);
        need(branch,"complete supported terminator "+line);
        b.terminator={kind:"branch",condition:branch[1],line};b.edges=[{target:branch[2],args:args(branch[3])},{target:branch[4],args:args(branch[5])}];
      }
      need(b&&b.terminator,"last block terminated");need(f.blocks[0].name===f.entry&&equal(f.params,f.blocks[0].params),"entry ABI exactly first block");
      for(const block of f.blocks){
        const env=new Map();for(const p of block.params){need(!env.has(p.name),"unique parameter");env.set(p.name,p.type);}
        for(const op of block.ops){for(const a of op.args)need(env.has(a),"declared operand "+f.name+"/"+block.name+"/"+a);for(const o of op.outputs){need(!env.has(o.name),"SSA one definition per block");env.set(o.name,o.type);}}
        if(block.terminator.condition)need(env.get(block.terminator.condition)==="bool","boolean branch condition");
        for(const a of block.terminator.args||[])need(env.has(a),"declared return operand");
        for(const e of block.edges){const target=f.blocks.find(x=>x.name===e.target);need(target&&target.params.length===e.args.length,"complete CFG edge arity");e.args.forEach((a,i)=>need(env.get(a)===target.params[i].type,"CFG edge types"));}
        block.env=Object.fromEntries(env);
      }
      functions.push(f);cursor+=text.length;
    }
    need(cursor===raw.length,"whole source consumed");
    return {prefix,imports,functions};
  }
  const oldUnit=parse(inputs.unit,true),newUnit=parse(author.complete_candidate_unit,true);
  const append=graft.complete_edits.at(-1);
  check(append.kind==="append"&&append.before===""&&equal(identity(append.after),author.complete_original_additions),"complete original append bound");
  const oldAdd=parse(append.after,false),newAdd=parse(author.complete_candidate_additions,false);
  check(oldUnit.functions.length===65&&newUnit.functions.length===65&&oldAdd.functions.length===30&&newAdd.functions.length===30,"65 unit and 30 added complete functions");
  check(oldUnit.prefix===newUnit.prefix,"entire module header exports and imported signatures unchanged");
  const names=x=>x.functions.map(f=>f.name);
  check(equal(names(oldUnit),names(newUnit))&&equal(names(oldAdd),names(newAdd)),"all local and append names and ordering unchanged");
  check(equal(names(oldAdd),graft.added),"every repair subject belongs to exact original added population");
  const expectedNames=["ranknf32dag_run","ranknf32dag_execute"];
  const maps=x=>Object.fromEntries(x.functions.map(f=>[f.name,f]));
  const um=maps(oldUnit),un=maps(newUnit),am=maps(oldAdd),an=maps(newAdd);
  const changed=x=>x.functions.filter(f=>f.text!==un[f.name].text).map(f=>f.name);
  check(equal(changed(oldUnit),expectedNames),"only two complete unit bodies changed");
  check(equal(oldAdd.functions.filter(f=>f.text!==an[f.name].text).map(f=>f.name),expectedNames),"only two complete append bodies changed");
  check(expectedNames.every(n=>graft.added.includes(n)&&!graft.changed.includes(n)),"repair changes no original3394 replacement or ABI");
  const completeFunctionRoster=oldUnit.functions.map(f=>({name:f.name,original_offset:f.offset,current_offset:un[f.name].offset,original:identity(f.text),current:identity(un[f.name].text),unchanged:f.text===un[f.name].text}));
  function bothInverse(before,after,edits,label) {
    let forward=before;const positions=[];
    for(const e of edits){const at=forward.indexOf(e.before);need(at>=0&&forward.indexOf(e.before,at+1)<0,label+" unique complete old body");const prior=identity(forward);forward=forward.slice(0,at)+e.after+forward.slice(at+e.before.length);positions.push({name:e.name,at,before:identity(e.before),after:identity(e.after),original:prior,current:identity(forward)});}
    need(forward===after,label+" whole positional forward");
    let globalForward=before;for(const e of edits)globalForward=globalForward.split(e.before).join(e.after);need(globalForward===after,label+" whole global forward");
    let p=after,q=after;
    for(let i=edits.length-1;i>=0;i--){const e=edits[i],r=positions[i];need(p.slice(r.at,r.at+e.after.length)===e.after,label+" exact coordinate inverse");p=p.slice(0,r.at)+e.before+p.slice(r.at+e.after.length);need(equal(identity(p),r.original),label+" every full inverse identity");need(q.split(e.after).length===2,label+" unique global inverse");q=q.split(e.after).join(e.before);}
    need(p===before&&q===before,label+" both entire inverses");return {label,positions,whole_forward:true,whole_global_forward:true,whole_position_inverse:true,whole_global_inverse:true};
  }
  const inverses=[bothInverse(inputs.unit,author.complete_candidate_unit,author.complete_body_edits,"unit"),bothInverse(append.after,author.complete_candidate_additions,author.complete_body_edits,"append")];
  const oldRun=um.ranknf32dag_run,newRun=un.ranknf32dag_run;
  check(oldRun.params[0].name==="start_s"&&oldRun.params[1].name==="start_o"&&oldRun.params[0].type==="mutbuf"&&oldRun.params[1].type==="mutbuf","old run exact alias pair");
  check(equal(newRun.params,[oldRun.params[0],...oldRun.params.slice(2)])&&equal(newRun.returns,oldRun.returns)&&newRun.effects===oldRun.effects&&newRun.entry===oldRun.entry,"one run function parameter removed with returns effects entry preserved");
  check(equal(oldRun.blocks.map(b=>b.name),newRun.blocks.map(b=>b.name)),"all run blocks and order preserved");
  const paired=new Map(oldRun.blocks.filter(b=>b.params[0]?.type==="mutbuf"&&b.params[1]?.type==="mutbuf").map(b=>[b.name,{s:b.params[0].name,o:b.params[1].name}]));
  check(paired.size===9,"nine two-buffer blocks");
  const cfg=[],operandRebindings=[],blockRoster=[];
  let removedEdges=0,retainedEdges=0;
  for(let k=0;k<oldRun.blocks.length;k++){
    const a=oldRun.blocks[k],b=newRun.blocks[k],pair=paired.get(a.name);
    check(equal(b.params,pair?[a.params[0],...a.params.slice(2)]:a.params),"exact parameters of "+a.name);
    need(a.ops.length===b.ops.length,"all run operations retained");
    for(let j=0;j<a.ops.length;j++){
      const x=a.ops[j],y=b.ops[j];
      need(equal(x.outputs,y.outputs)&&x.opcode===y.opcode&&equal(x.attributes,y.attributes),"exact instruction opcode result and attributes "+a.name+"/"+j);
      need(x.outputs.every(t=>!["mutbuf","readbuf","buffer","chain"].includes(t.type)),"run produces no alternate buffer values");
      const normalized=x.args.map((v,i)=>{if(pair&&v===pair.o){operandRebindings.push({block:a.name,instruction:j,argument:i,from:v,to:pair.s,opcode:x.opcode,callee:x.attributes?.function,complete_original:x.line,complete_current:y.line});return pair.s;}return v;});
      need(equal(normalized,y.args),"exact per-token alias substitution "+a.name+"/"+j);
    }
    need(a.terminator.kind===b.terminator.kind&&a.terminator.condition===b.terminator.condition,"unchanged terminator and condition");
    need(equal(a.terminator.args||[],b.terminator.args||[]),"unchanged return operands");
    need(a.edges.length===b.edges.length,"all branch alternatives retained");
    for(let j=0;j<a.edges.length;j++){
      const x=a.edges[j],y=b.edges[j],targetPair=paired.get(x.target);
      need(x.target===y.target,"CFG target and order retained");
      let expected=x.args.slice(),removed=false;
      if(targetPair){need(pair&&x.args[0]===pair.s&&x.args[1]===pair.o,"each predecessor maintains same Owner pair");expected.splice(1,1);removed=true;removedEdges++;}else retainedEdges++;
      need(equal(expected,y.args),"only duplicate CFG argument removed");
      cfg.push({from:a.name,to:x.target,branch_alternative:j,condition:a.terminator.condition,original_arguments:x.args,current_arguments:y.args,duplicate_argument_removed:removed,alias_invariant_preserved:true});
    }
    blockRoster.push({name:a.name,original_parameters:a.params,current_parameters:b.params,operations:a.ops.length,terminator:a.terminator.kind});
  }
  check(removedEdges===10&&operandRebindings.length===3,"exact ten edge and three ordinary operand changes");
  check(equal(operandRebindings.map(x=>x.callee),["putw","ranknf64partial_count","getw"]),"only declared write count and final read Owner operands rebound");
  const oldExecute=um.ranknf32dag_execute,newExecute=un.ranknf32dag_execute;
  check(oldExecute.header===newExecute.header,"entire execute function ABI unchanged");
  const beforeCall=author.complete_original_aliased_call,afterCall=author.complete_single_owner_call;
  check(oldExecute.text.split(beforeCall).length===2&&oldExecute.text.replace(beforeCall,afterCall)===newExecute.text,"execute body differs by exactly the single literal call");
  const oldCalls=oldUnit.functions.flatMap(f=>f.blocks.flatMap(b=>b.ops.filter(op=>op.opcode==="call"&&op.attributes?.function==="ranknf32dag_run").map(op=>({function:f.name,block:b.name,args:op.args,types:op.args.map(a=>b.env[a]),line:op.line}))));
  const newCalls=newUnit.functions.flatMap(f=>f.blocks.flatMap(b=>b.ops.filter(op=>op.opcode==="call"&&op.attributes?.function==="ranknf32dag_run").map(op=>({function:f.name,block:b.name,args:op.args,types:op.args.map(a=>b.env[a]),line:op.line}))));
  check(oldCalls.length===1&&newCalls.length===1&&oldCalls[0].args[0]===oldCalls[0].args[1]&&oldCalls[0].types[0]==="mutbuf"&&oldCalls[0].types[1]==="mutbuf","complete unit unique caller binds both Owners to the same mutbuf");
  check(equal(newCalls[0].args,[oldCalls[0].args[0],...oldCalls[0].args.slice(2)])&&newCalls[0].args.length===newRun.params.length&&equal(newCalls[0].types,newRun.params.map(x=>x.type)),"new run caller and callee arity/types exactly match");
  function duplicateResources(parsed){
    const bad=[];let instructions=0,edges=0;
    for(const f of parsed.functions)for(const b of f.blocks){
      const inspect=(a,isEdge,where)=>{for(let i=0;i<a.length;i++)for(let j=0;j<i;j++){const t=b.env[a[i]];if(a[i]===a[j]&&(["mutbuf","buffer","chain"].includes(t)||(isEdge&&t==="readbuf")))bad.push({function:f.name,block:b.name,...where,first:j,second:i,operand:a[i],type:t,is_edge:isEdge});}};
      for(const op of b.ops){instructions++;inspect(op.args,false,{opcode:op.opcode,callee:op.attributes?.function||null,line:op.line});}
      for(const e of b.edges){edges++;inspect(e.args,true,{target:e.target});}
    }return {instructions,edges,violations:bad};
  }
  const oldDuplicates=duplicateResources(oldUnit),newDuplicates=duplicateResources(newUnit);
  check(oldDuplicates.violations.length===1&&oldDuplicates.violations[0].function==="ranknf32dag_execute"&&oldDuplicates.violations[0].callee==="ranknf32dag_run","one actual unit duplicate resource admission witness");
  check(newDuplicates.violations.length===0&&oldDuplicates.instructions===newDuplicates.instructions&&oldDuplicates.edges===newDuplicates.edges,"new whole unit contains no same-value owned/mutable instruction or read/mutable edge aliases");
  check(equal(index.repair,{blob:"811bc5fa7e91ebff2f788194869485538aafe7c8",...fixed.patch})&&equal(index.changed_functions,expectedNames)&&index.function_count===3424,"root full-source index binds this exact patch");
  check(equal(index.original,graft.candidate)&&index.source.bytes===index.original.bytes-243&&index.unchanged_existing_functions===3422&&index.original3394_body_changes===0&&index.original3394_ABI_changes===0,"root full-source index declares correct byte and function delta");
  check(index.whole_source_position_transactions.length===2&&index.whole_source_position_transactions.every((e,i)=>{const r=author.complete_body_edits[i];return e.name===r.name&&e.before===r.before&&e.after===r.after&&equal(e.original,r.original)&&equal(e.derived,r.derived);}),"root full-source positional transactions contain exact complete reviewed bodies");
  const body=(source,name)=>{const re=new RegExp("^def "+name+"\\([^\\n]*\\n([\\s\\S]*?)(?=^def |\\n''')","m");const m=re.exec(source);need(m,"complete Python/authoring body "+name);return m[0];};
  const compilerBodies={};for(const n of ["compile","parse_function","parse_block","instruction","args","variable","read_type","fail"])compilerBodies[n]=body(inputs.compiler,n);
  const guard='if v == get(w, ARGS + j * 8) and ((t >= 7 and t <= 9) or (is_edge == 1 and t == 6)):\n                fail(w, 16)';
  check(compilerBodies.args.includes(guard)&&compilerBodies.args.includes("t = variable(w, v)")&&compilerBodies.args.includes("while j < n:"),"entire fixed upstream args duplicate mutbuf guard");
  check(inputs.compiler.includes('"mutbuf": 7')&&compilerBodies.instruction.includes("n = args(s, w, 0)")&&compilerBodies.instruction.indexOf("n = args(s, w, 0)")<compilerBodies.instruction.indexOf("loan_call("),"ordinary call argument checking precedes call lowering");
  check(compilerBodies.variable.includes("t = get(w, VBASE + v * 16)")&&compilerBodies.variable.includes("return t"),"duplicate predicate uses the current SSA type");
  check(compilerBodies.fail.includes("if get(w, 40) == 0:")&&compilerBodies.fail.includes("put(w, 40, code)"),"original compiler preserves first failure code");
  const authoringPath=["compile","parse_function","parse_block","instruction","args"];
  for(let i=1;i<authoringPath.length;i++)check(compilerBodies[authoringPath[i-1]].includes(authoringPath[i]+"("),"fixed compiler call path "+authoringPath[i-1]+" -> "+authoringPath[i]);
  // The following is a deliberately scoped source audit, not Python execution or
  // regeneration of compiler bytes. Every complete adapter is pinned above.
  check(inputs.capacity.includes('"parameters_or_arguments": 16')&&inputs.capacity.includes('text = generator.SOURCE'),"unchanged existing capacity authoring profile");
  check(inputs.ownedAdapter.includes("source = g.SOURCE")&&inputs.ownedAdapter.includes("receipt['source_changes'][:-4]")&&inputs.ownedAdapter.includes("Retain all upstream owner/loan/CFG checks"),"owned compiler is authored from the fixed upstream plus recorded existing adaptations");
  check(!/replace_function\('(?:args|instruction|variable|fail)'/.test(inputs.ownedAdapter)&&!/^def (?:args|instruction|variable|fail)\(/m.test(inputs.ownedAdditions),"owned module function replacements/additions do not replace the reviewed gate functions");
  check(inputs.ownedAdapter.includes("reachable={'compile'}")&&inputs.ownedAdapter.includes("ast.walk(byname[name])")&&inputs.ownedAdapter.includes("n.func.id not in reachable"),"authoring pruning follows calls from compile");
  check(inputs.bootstrap.includes("'compiler/module-compiler.hepta'")&&inputs.bootstrap.includes("names['compile'] in frontend"),"fixed native bootstrap consumes the authored module compiler");
  check(inputs.nativeBuilder.includes('original_module.COMPILER == contract["compiler"]["sha256"]')&&inputs.nativeBuilder.includes('original_module.LIMITS == contract["limits"]')&&inputs.nativeBuilder.includes('child_timeout_seconds=120'),"native builder still requires original tool identity and all original limits");
  return {
    schema:"heptatorch.current3424.single-owner-independent-source-peer.v1",
    status:"PASS_COMPLETE_UNIT_AND_APPEND_STRUCTURAL_ALIAS_EQUIVALENCE",
    checks:checks.length,complete_checks:checks,complete_input_identities:fixed,
    complete_unit_function_roster:completeFunctionRoster,
    append_roster:oldAdd.functions.map(f=>({name:f.name,original:identity(f.text),current:identity(an[f.name].text),unchanged:f.text===an[f.name].text})),
    complete_whole_transactions:inverses,
    complete_run_blocks:blockRoster,complete_run_CFG:cfg,
    ordinary_operand_rebindings:operandRebindings,
    old_unique_unit_run_call:oldCalls[0],new_unique_unit_run_call:newCalls[0],
    alias_invariant:{entry:"The complete reviewed execute call passes the same run_s value twice.",induction:"All ten edges to a paired block preserve the two current Owner values in positions zero and one. No operation produces a new resource value.",substitution:"The three old second-Owner operands denote the first Owner by the preserved invariant.",instruction_order:true,branch_conditions:true,branch_target_order:true,scalar_operands:true,callee_order:true,return_values:true,state_write_order:true,first_error_paths:true,allocation_and_capacity_bounds:true},
    whole_unit_duplicate_argument_scans:{original:oldDuplicates,current:newDuplicates},
    compiler_source_witnesses:Object.fromEntries(Object.entries(compilerBodies).map(([k,v])=>[k,{identity:identity(v),complete_body:v}])),
    compiler_source_path:authoringPath,
    compiler_rejection:{source_predicate:guard,actual_operand:"run_s",type:"mutbuf",type_code:7,argument_positions:[0,1],source_failure_code:16,ordinary_is_edge:0,source_level_sufficient_rejection:true,actual_internal_failure_code_received_by_this_peer:false,actual_native_process_reexecuted:false,observed_failure_statement:"The parent reported actual compiler exit 2 with no stdout. This review proves the fixed source rejection predicate applies to the complete failed unit, without claiming the unexported internal code was observed."},
    repaired_unit:identity(author.complete_candidate_unit),repaired_append:identity(author.complete_candidate_additions),
    root_full_source_index:{identity:fixed.newSourceIndex,source:index.source,original:index.original,function_count:index.function_count,transactions_exactly_reviewed:true,whole_11MB_source_independently_read_in_this_peer:false,scope:"Full source/index assertions are root evidence; this peer independently reads the entire failed/repaired unit and original/repaired 30-function append."},
    unchanged_original3394_scope:"Both repaired functions are members of the original exact 30-function append. All five existing-parent replacement records remain untouched. This peer does not re-read the complete 3394 aggregate.",
    limitations:{full_compiler_authoring_reexecuted:false,full_compiler_generated_HIA_bytes_regenerated:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,full_graph_fixture_reexecuted:false,native_image_available:false,qualification:"HOLD_PENDING_ACTUAL_REPAIRED_SOURCE_AND_NATIVE_EXECUTION",newsource_does_not_inherit_old_fe13_execution:true},
    verdict:"No source blocker found in the exact single-Owner repair. The patch removes the statically forbidden duplicate mutbuf argument and is a parameter-elimination equivalence for the reviewed unique aliasing call. Rebuild every affected module/ABI and rebind subsequent executions to the new whole-source identity."
  };
}
