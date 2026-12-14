(function(U,input){
 const need=(v,m)=>{if(!v)throw Error(m)},N="[A-Za-z_][A-Za-z_0-9]*";
 const eq=(a,b)=>U.canon(a)===U.canon(b),args=s=>s?s.split(","):[];
 const typed=s=>{const a=args(s).map(x=>x.split(":"));need(a.every(p=>p.length===2&&new RegExp("^"+N+"$").test(p[0])&&new RegExp("^"+N+"$").test(p[1])),"typed parameter syntax");need(new Set(a.map(x=>x[0])).size===a.length,"unique parameter names");return a;};
 const d=JSON.parse(input.derivation_text),raw=input.aggregate_text;
 need(U.pin(raw).sha256===d.candidate.sha256,"whole candidate pin");
 const matches=[...raw.matchAll(new RegExp("^fn ("+N+")\\([^\\n]*\\n.*?^end\\n","gms"))],whole=Object.fromEntries(matches.map(m=>[m[1],m[0]]));
 need(Object.keys(whole).length===matches.length&&matches.length===1565,"exact candidate function census");
 const HEAD=new RegExp("^fn ("+N+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) entry\\(("+N+")\\)\\n");
 const BLOCK=new RegExp("^block ("+N+")\\(([^\\n]*)\\)$");
 const INST=new RegExp("^  ("+N+"):("+N+") = ([A-Za-z_0-9.]+)\\(([^)]*)\\)(?: (\\{.*\\}))?$");
 const signatures={};
 for(const [n,b]of Object.entries(whole)){const h=HEAD.exec(b);need(h,n+" complete header");signatures[n]=[typed(h[2]).map(x=>x[1]),args(h[3]),args(h[4])];}
 const selected=[...d.added_functions,...d.changed_originals];need(selected.length===18&&new Set(selected).size===18,"all actual changed/new functions");
 const rows=[];
 for(const n of selected){
  const b=whole[n],h=HEAD.exec(b),returnTypes=args(h[3]),effects=new Set(args(h[4]));
  const lines=b.trimEnd().split("\n").slice(1,-1),blocks={},defined=new Set();let current=null;
  for(const line of lines){const m=BLOCK.exec(line);if(m){need(!(m[1]in blocks),n+" unique block "+m[1]);current=m[1];const parameters=typed(m[2]);blocks[current]={parameters,lines:[]};for(const [v,t]of parameters){need(!defined.has(v),n+" unique SSA block parameter "+v);defined.add(v);}}else{need(current!==null,n+" body begins with block");blocks[current].lines.push(line);}}
  need(h[5]in blocks,n+" defined entry");need(eq(blocks[h[5]].parameters.map(x=>x[1]),signatures[n][0]),n+" entry types");
  const calls=[],graph=Object.fromEntries(Object.keys(blocks).map(k=>[k,new Set()]));let instructionCount=0;
  for(const [label,block]of Object.entries(blocks)){
   const env=Object.fromEntries(block.parameters);let terminated=false;
   const value=name=>{need(name in env,n+"/"+label+" defined local operand "+name);return env[name];};
   const edge=(target,operands)=>{need(target in blocks,n+"/"+label+" known branch target "+target);need(eq(operands.map(value),blocks[target].parameters.map(x=>x[1])),n+"/"+label+" exact edge argument types "+target);graph[label].add(target);};
   for(const line of block.lines){
    need(!terminated,n+"/"+label+" no code after terminator");let m=INST.exec(line);
    if(m){
     const [_,v,typ,op,operandText,attrs]=m,operands=args(operandText),actual=operands.map(value),attr=attrs?U.lossless(attrs):{};
     need(!defined.has(v)&&!(v in env),n+"/"+label+" unique SSA assignment "+v);
     if(op==="const"){const match=/^\{"value"\s*:\s*(\d+)\}$/.exec(attrs||"");need(operands.length===0&&Object.keys(attr).join(",")==="value"&&typ==="u64"&&match!==null&&BigInt(match[1])>=0n&&BigInt(match[1])<(1n<<64n),n+" exact unsigned constant");}
     else if(op==="call"){need(Object.keys(attr).join(",")==="function"&&attr.function in signatures,n+" complete defined callee");const [expected,results,calleeEffects]=signatures[attr.function];need(eq(actual,expected)&&eq(results,[typ]),n+" exact callee arguments/results "+attr.function);need(calleeEffects.every(x=>effects.has(x)),n+" callee effects subset "+attr.function);calls.push(attr.function);}
     else if(op.startsWith("compare."))need(["compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge"].includes(op)&&actual.length===2&&actual[0]===actual[1]&&["u64","bool"].includes(actual[0])&&typ==="bool"&&Object.keys(attr).length===0,n+" comparison typing");
     else if(["bool.and","bool.or"].includes(op))need(eq(actual,["bool","bool"])&&typ==="bool"&&Object.keys(attr).length===0,n+" bool typing");
     else if(["bit.or","bit.and","int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked","int.shr.checked"].includes(op)){need(eq(actual,["u64","u64"])&&typ==="u64"&&Object.keys(attr).length===0,n+" unsigned arithmetic typing");if(op.endsWith(".checked"))need(effects.has("trap"),n+" checked arithmetic effect");}
     else if(op==="select")need(actual.length===3&&actual[0]==="bool"&&actual[1]===actual[2]&&actual[1]===typ&&Object.keys(attr).length===0,n+" select typing");
     else throw Error(n+" unsupported operation in bounded checker "+op);
     env[v]=typ;defined.add(v);instructionCount++;continue;
    }
    m=new RegExp("^  jump ("+N+")\\(([^)]*)\\)$").exec(line);if(m){edge(m[1],args(m[2]));terminated=true;continue;}
    m=new RegExp("^  branch ("+N+") ("+N+")\\(([^)]*)\\) ("+N+")\\(([^)]*)\\)$").exec(line);if(m){need(value(m[1])==="bool",n+" branch bool");edge(m[2],args(m[3]));edge(m[4],args(m[5]));terminated=true;continue;}
    m=/^  ret\(([^)]*)\)$/.exec(line);if(m){need(eq(args(m[1]).map(value),returnTypes),n+" exact return types");terminated=true;continue;}
    throw Error(n+"/"+label+" unparsed whole instruction "+line);
   }
   need(terminated,n+"/"+label+" block terminator");
  }
  const seen=new Set(),todo=[h[5]];while(todo.length){const v=todo.pop();if(seen.has(v))continue;seen.add(v);todo.push(...[...graph[v]].filter(x=>!seen.has(x)));}need(eq([...seen].sort(),Object.keys(blocks).sort()),n+" all declared blocks reachable");
  rows.push({name:n,bytes:U.pin(b).bytes,sha256:U.pin(b).sha256,blocks:Object.keys(blocks).length,instructions:instructionCount,complete_callees:[...new Set(calls)].sort(),all_local_uses_defined:true,whole_call_arguments_and_results_equal:true,effects_preserved:true});
 }
 return {schema:"scope.overlap1565.V8-port-of-source18-SSA.v1",status:"PASS_STATIC_V8_PORT_ONLY",source_checker:U.pin(input.checker_text),aggregate:U.pin(raw),changed_bodies:18,blocks:rows.reduce((a,r)=>a+r.blocks,0),instructions:rows.reduce((a,r)=>a+r.instructions,0),rows,Python_checker_executed:false,HIA_or_Tensor_executed:false,SOURCE_H_executed:false,native_compiler_executed:false};
})