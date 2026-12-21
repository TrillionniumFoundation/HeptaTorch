function checkCumsumBinaryChainDispatch(input,U) {
 const semantic=[],results=[];let assertions=0;
 const need=(ok,label)=>{assertions++;if(!ok){const e=Error(label);e.complete_partial_result={assertions,semantic,results};throw e;}};
 const verify=(ok,label)=>{semantic.push({label,pass:!!ok});need(ok,label);};
 const portable=v=>typeof v==="bigint"?{exact_u64:v.toString()}:Array.isArray(v)?v.map(portable):v&&typeof v==="object"?Object.fromEntries(Object.entries(v).map(([k,x])=>[k,portable(x)])):v;
 const parse=raw=>{
  const head=/^fn ([^(]+)\(([^)]*)\) -> \(u64\) effects\(read,write,trap\) entry\(([^)]+)\)\n/.exec(raw);
  verify(!!head&&raw.endsWith("\nend\n"),"entire selected HIA one-result body");
  const blocks={},matches=[...raw.matchAll(/^block ([^(]+)\(([^)]*)\)\n/gm)];
  for(let i=0;i<matches.length;i++){const m=matches[i];need(!blocks[m[1]],"unique complete block "+head[1]+"/"+m[1]);blocks[m[1]]={args:m[2]?m[2].split(",").map(x=>x.split(":")[0]):[],lines:raw.slice(m.index+m[0].length,i+1<matches.length?matches[i+1].index:raw.length-4).split("\n").filter(Boolean)};}
  return{name:head[1],entry:head[3],args:head[2].split(",").map(x=>x.split(":")[0]),blocks,identity:U.identity(raw)};
 };
 verify(input.schema==="heptatorch.cumsum-binary-chain.NON_NATIVE-input.v1","explicit NON_NATIVE source input");
 const original=parse(input.complete_original_chain),current=parse(input.complete_current_chain);
 const originalSaved=parse(input.original_binary_saved_check),originalBinary=parse(input.original_binary_node_valid),originalInplace=parse(input.original_inplace_saved_check);
 for(const [variant,cfg] of input.cases){
  const functions={f64ad_chain_check:variant==="original"?original:current,f64binaryad_saved_check:originalSaved,f64binaryad_node_valid:originalBinary,f64inplacead_saved_check:originalInplace};
  const memory=new Map(),trace=[],errors=[],graphChecks=[];
  const put=(n,off,v)=>memory.set((BigInt(n)*1024n+BigInt(off)).toString(),BigInt(v));
  put(30,40,63290);put(30,48,20);
  put(20,40,cfg.operation);put(20,32,1);put(20,48,2);put(20,72,1);put(20,8,2);put(20,208,1);put(20,216,2001);put(20,224,2002);
  put(2,216,201);put(2,224,202);put(3,216,301);put(3,224,302);
  if(cfg.dual){put(20,56,3);put(20,80,1);}
  if(cfg.operation===3){put(20,280,cfg.dual?101:0);put(20,288,cfg.dual?102:201);}
  if(cfg.operation===13)put(20,280,201);
  if(cfg.freed){put(20,328,1);put(20,280,0);put(20,288,0);}
  const external=(name,args)=>{
   let result;
   const node=args[1],kind=n=>memory.get((n*1024n+40n).toString())||0n;
   if(name==="f64ad_node_valid")result=cfg.invalid&&node===30n?0n:1n;
   else if(name==="dptr")result=node*1024n;
   else if(/^main3884calls_getw_(48|49|41)$/.test(name))result=memory.get(node.toString())||0n;
   else if(name==="f64ad_geometry"||name==="f64ad_binding_valid")result=[2n,3n,20n,30n].includes(node)?1n:0n;
   else if(name==="f64permview_operand_v1")result=[2n,3n].includes(node)?1n:0n;
   else if(name==="gradient_shape_matches")result=node===20n&&[2n,3n].includes(args[2])?1n:0n;
   else if(name==="f64ad_saved_valid")result=(node===101n&&args[2]===2n||node===102n&&args[2]===3n)?1n:0n;
   else if(name==="f64inplacead_node_valid")result=node===20n&&!cfg.dual&&[3n,6n,51n].includes(kind(node))?1n:0n;
   else if(name==="graph_saved_check"){graphChecks.push(Number(node));if(cfg.bad_saved===Number(node)){errors.push(5);result=0n;}else result=[101n,102n,201n].includes(node)?1n:0n;}
   else if(name==="terror"){errors.push(Number(node));result=0n;}
   else if(name==="f64mmad2806_preflight"||name==="linear_f64_bias_preflight")result=1n;
   else throw Error("NON_NATIVE external source hook not explicitly declared: "+name);
   trace.push({kind:"EXPLICIT_NON_NATIVE_HOOK",function:name,arguments:portable(args),returned:portable(result)});
   return result;
  };
  let steps=0;
  function invoke(name,args,depth=0){
   need(depth<=16,"finite explicit HIA call depth");const fn=functions[name];if(!fn)return external(name,args);
   trace.push({kind:"WHOLE_ORIGINAL_HIA_ENTRY",function:name,source:fn.identity,arguments:portable(args)});
   let label=fn.entry,values=args;
   for(;;){
    need(++steps<=20000,"finite explicit HIA instruction budget");
    const b=fn.blocks[label];need(!!b&&b.args.length===values.length,"complete source block ABI "+label);
    const env=Object.fromEntries(b.args.map((n,i)=>[n,values[i]]));let next=null,terminal=false;
    const get=n=>{need(Object.prototype.hasOwnProperty.call(env,n),"bound source operand "+n);return env[n];};
    for(const line of b.lines){
     let m;if((m=/^  jump ([^(]+)\(([^)]*)\)$/.exec(line))){next={label:m[1],values:m[2]?m[2].split(",").map(get):[]};trace.push({kind:"SOURCE_EDGE",function:name,from:label,to:next.label});terminal=true;break;}
     if((m=/^  branch (\w+) ([^(]+)\(([^)]*)\) ([^(]+)\(([^)]*)\)$/.exec(line))){
      const cond=get(m[1]);need(typeof cond==="boolean","exact boolean branch condition");
      next={label:cond?m[2]:m[4],values:(cond?m[3]:m[5])?(cond?m[3]:m[5]).split(",").map(get):[]};
      trace.push({kind:"SOURCE_EDGE",function:name,from:label,to:next.label,condition:cond});terminal=true;break;
     }
     if((m=/^  ret\((\w+)\)$/.exec(line))){const result=get(m[1]);trace.push({kind:"WHOLE_ORIGINAL_HIA_RETURN",function:name,returned:portable(result)});return result;}
     m=/^  (\w+):(u64|bool) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
     need(!!m,"all actual source instruction syntax");const args2=m[4]?m[4].split(",").map(get):[],attr=m[5]?JSON.parse(m[5]):null;
     let value;
     if(m[3]==="const"){need(args2.length===0&&/^\{"value":[0-9]+\}$/.test(m[5]),"exact source integer literal");value=BigInt(m[5].slice(9,-1));}
     else if(m[3]==="call")value=invoke(attr.function,args2,depth+1);
     else if(m[3]==="int.add.wrap")value=(args2[0]+args2[1])&18446744073709551615n;
     else if(m[3]==="bit.or")value=args2[0]|args2[1];
     else if(m[3]==="bool.or")value=args2[0]||args2[1];
     else if(m[3]==="bool.and")value=args2[0]&&args2[1];
     else if(m[3]==="compare.eq")value=args2[0]===args2[1];
     else if(m[3]==="compare.ne")value=args2[0]!==args2[1];
     else if(m[3]==="compare.le")value=args2[0]<=args2[1];
     else if(m[3]==="compare.lt")value=args2[0]<args2[1];
     else if(m[3]==="compare.gt")value=args2[0]>args2[1];
     else if(m[3]==="select")value=args2[0]?args2[1]:args2[2];
     else throw Error("unsupported NON_NATIVE HIA instruction "+m[3]);
     need(m[2]==="u64"?typeof value==="bigint":typeof value==="boolean","actual instruction result type");
     need(!Object.prototype.hasOwnProperty.call(env,m[1]),"no local source SSA overwrite");env[m[1]]=value;
    }
    need(terminal&&next!==null,"whole source basic block terminates");label=next.label;values=next.values;
   }
  }
  const returned=invoke("f64ad_chain_check",["NON_NATIVE_MUTBUF",30n]);
  const complete={name:cfg.name,variant,classification:"NON_NATIVE_COMPLETE_HIA_DISPATCH_WITH_EXPLICIT_DESCRIPTOR_HOOKS",returned:portable(returned),errors,graph_saved_checks:graphChecks,steps,complete_trace:trace,complete_synthetic_memory:Object.fromEntries(memory)};
  results.push(portable(complete));
  verify(returned===BigInt(cfg.expected),"exact source route return "+cfg.name);
  verify(JSON.stringify(errors)===JSON.stringify(cfg.expected_errors),"exact source error and no masking "+cfg.name);
  verify(JSON.stringify(graphChecks)===JSON.stringify(cfg.expected_saved),"complete Saved call order "+cfg.name);
 }
 return{schema:"heptatorch.cumsum-binary-chain.NON_NATIVE-result.v1",status:"PASS_FINITE_SOURCE_DISPATCH",assertions,checks:semantic.length,cases:results.length,complete_checks:semantic,complete_results:results,
 actual_native:false,actual_CPython:false,actual_Torch:false,actual_tensor_descriptor_validation:false,
 scope:"Executes the complete HIA chain and original binary/Saved bodies in a finite JS instruction interpreter with explicit NON_NATIVE geometry, global-node, Owner-binding and Saved-version hooks. This is source dispatch coverage, not native qualification."};
}
