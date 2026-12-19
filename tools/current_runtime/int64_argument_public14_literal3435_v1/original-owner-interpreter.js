function createRetainedFreed57OwnerInterpreter(input) {
 const {owner_source,core_definitions,core_engine_code,identity,on_event,on_external}=input;
 const need=(x,m)=>{if(!x)throw Error("literal Owner interpreter: "+m);};
 need(typeof owner_source==="string"&&typeof core_engine_code==="string"&&typeof identity==="function","complete source inputs");
 const imported={},functions={},sourceLines=owner_source.split("\n"),mapping=[],ops=new Set(),types=new Set();
 let fn=null,block=null;
 const parameters=s=>s?s.split(",").map(v=>{const m=/^([A-Za-z_]\w*):(buffer|readbuf|mutbuf|bool|u32|u64|usize)$/.exec(v);need(m,"parameter "+v);types.add(m[2]);return{name:m[1],type:m[2]};}):[];
 const names=s=>s?s.split(",").map(v=>{need(/^[A-Za-z_]\w*$/.test(v),"operand name "+v);return v;}):[];
 for(let index=0;index<sourceLines.length;index++){
  const line=sourceLines[index];if(!line||/^hia-asm\.v1 /.test(line)||/^exports\([A-Za-z_,0-9]+\)$/.test(line))continue;
  let m=/^fn ([A-Za-z_]\w*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (external\(\)|entry\(([A-Za-z_]\w*)\))$/.exec(line);
  if(m){need(!fn,"nested definition");const f={name:m[1],parameters:parameters(m[2]),returns:m[3]?m[3].split(","):[],effects:m[4].split(","),line:index+1,header:line,blocks:{},entry:m[6]||null};
   for(const t of f.returns){need(["buffer","readbuf","mutbuf","bool","u32","u64","usize"].includes(t),"return type "+t);types.add(t);}
   if(m[5]==="external()"){need(!imported[f.name]&&!functions[f.name],"unique import");imported[f.name]=f;}else{need(!imported[f.name]&&!functions[f.name],"unique body");functions[f.name]=f;fn=f;}block=null;continue;}
  m=/^block ([A-Za-z_]\w*)\(([^)]*)\)$/.exec(line);
  if(m){need(fn&&!fn.blocks[m[1]],"unique block");block={name:m[1],parameters:parameters(m[2]),rows:[],line:index+1};fn.blocks[m[1]]=block;continue;}
  if(line==="end"){need(fn&&block,"function end");fn.end_line=index+1;fn.body=sourceLines.slice(fn.line-1,index+1).join("\n")+"\n";fn=null;block=null;continue;}
  need(fn&&block&&line.startsWith("  "),"complete syntax at "+(index+1));
  const row={line:index+1,text:line};
  m=/^  (.+) = ([A-Za-z_][\w.]*)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
  if(m){row.kind="operation";row.outputs=m[1]==="_"?[]:parameters(m[1]);row.op=m[2];row.args=names(m[3]);row.meta=m[4]||null;ops.add(row.op);}
  else if(m=/^  branch ([A-Za-z_]\w*) ([A-Za-z_]\w*)\(([^)]*)\) ([A-Za-z_]\w*)\(([^)]*)\)$/.exec(line)){row.kind="branch";row.condition=m[1];row.yes=m[2];row.yes_args=names(m[3]);row.no=m[4];row.no_args=names(m[5]);}
  else if(m=/^  jump ([A-Za-z_]\w*)\(([^)]*)\)$/.exec(line)){row.kind="jump";row.target=m[1];row.args=names(m[2]);}
  else if(m=/^  ret\(([^)]*)\)$/.exec(line)){row.kind="ret";row.args=names(m[1]);}
  else throw Error("literal Owner interpreter: unsupported complete instruction at "+(index+1)+": "+line);
  row.index=mapping.length;mapping.push({index:row.index,function:fn.name,block:block.name,line:row.line,complete_instruction:line,kind:row.kind,op:row.op||null});block.rows.push(row);
 }
 need(!fn&&Object.keys(functions).length===10&&Object.keys(imported).length===20,"exact candidate10/import20 census");
 const supported=new Set(["call","int.cast","buffer.try_new","const","buffer.len","compare.eq","borrow.mut","loan.end","borrow.read","compare.lt","bool.and","compare.ne","owner.drop","compare.gt","bool.or","select","compare.ge"]);
 for(const op of ops)need(supported.has(op),"unimplemented opcode "+op);
 for(const f of Object.values(functions))for(const b of Object.values(f.blocks)){
  need(b.rows.length>0&&["branch","jump","ret"].includes(b.rows.at(-1).kind),"explicit terminator");
  for(const r of b.rows)if(r.kind==="branch"||r.kind==="jump"){
   const targets=r.kind==="jump"?[[r.target,r.args]]:[[r.yes,r.yes_args],[r.no,r.no_args]];
   for(const[t,a]of targets)need(f.blocks[t]&&f.blocks[t].parameters.length===a.length,"complete target arity");
  }
 }
 const core=new Function("return ("+core_engine_code+");")()(core_definitions,input.tracked_core||[]);
 const buffers=new Map(),loans=new Map(),trace=[],coverage={blocks:new Set(),edges:new Set(),calls:new Set()};
 let nextBuffer=1,nextLoan=1,liveBytes=0,peakBytes=0,ownerSteps=0,externalSteps=0,allocationFailures=0,invocation=null;
 const event=(e)=>{const v={event_index:trace.length,...e};trace.push(v);if(on_event)on_event(v);return v;};
 const live=b=>{need(b&&b.kind==="owned-buffer"&&buffers.get(b.id)===b&&b.alive,"live owned buffer");return b;};
 const access=v=>{if(v instanceof Uint8Array)return v;if(v?.kind==="owned-buffer")return live(v).bytes;need(v&&v.kind==="loan"&&loans.get(v.id)===v&&v.alive,"live read/mutable loan");return live(v.owner).bytes;};
 const scalar=(v,t)=>{if(t==="buffer"){live(v);return v;}if(t==="readbuf"||t==="mutbuf"){access(v);if(v?.kind==="loan"&&t==="mutbuf")need(v.mode==="mut","mutable parameter receives mutable loan");return v;}if(t==="bool"){need(typeof v==="boolean","actual bool");return v;}need(typeof v==="bigint","actual scalar");return BigInt.asUintN(t==="u32"?32:64,v);};
 function allocate(n,site){
  need(typeof n==="bigint"&&n>=0n&&n<=BigInt(Number.MAX_SAFE_INTEGER),"representable allocation extent");
  let raw,ok=true;
  try{raw=new Uint8Array(Number(n));}catch(error){if(!(error instanceof RangeError))throw error;raw=new Uint8Array(0);ok=false;allocationFailures++;}
  const b={kind:"owned-buffer",id:nextBuffer++,bytes:raw,alive:true,loans:new Set()};buffers.set(b.id,b);liveBytes+=raw.length;peakBytes=Math.max(peakBytes,liveBytes);
  event({kind:"buffer.try_new",site,requested_bytes:String(n),buffer_id:b.id,actual_bytes:raw.length,success:ok,live_bytes:liveBytes});
  return[b,ok];
 }
 function borrow(b,mode,site){live(b);for(const n of b.loans){const l=loans.get(n);need(l.alive&&mode==="read"&&l.mode==="read","exclusive mutable borrow");}
  const l={kind:"loan",id:nextLoan++,owner:b,mode,alive:true};loans.set(l.id,l);b.loans.add(l.id);event({kind:"borrow."+mode,site,loan_id:l.id,buffer_id:b.id});return l;
 }
 function endLoan(l,site){need(l&&l.kind==="loan"&&l.alive&&loans.get(l.id)===l,"loan.end consumes exactly one live loan");live(l.owner);need(l.owner.loans.delete(l.id),"owner tracks loan");l.alive=false;event({kind:"loan.end",site,loan_id:l.id,buffer_id:l.owner.id});}
 function drop(b,site){live(b);need(b.loans.size===0,"drop has no active loans");const pin=identity(b.bytes);b.alive=false;liveBytes-=b.bytes.length;b.bytes=null;event({kind:"owner.drop",site,buffer_id:b.id,complete_identity:pin,live_bytes:liveBytes});}
 const describe=v=>typeof v==="bigint"?String(v):typeof v==="boolean"?v:v?.kind==="owned-buffer"?{buffer_id:v.id,live:v.alive,bytes:v.alive?v.bytes.length:null}:v?.kind==="loan"?{loan_id:v.id,buffer_id:v.owner.id,mode:v.mode,live:v.alive}:v instanceof Uint8Array?{external_bytes:v.length}:null;
 function execute(name,args,depth=0){
  need(depth<=200,"original source call-depth budget");
  const f=functions[name];need(f&&args.length===f.parameters.length,"defined Owner function and full parameter arity "+name);
  args=args.map((v,i)=>scalar(v,f.parameters[i].type));
  let label=f.entry,values=args;
  while(true){const b=f.blocks[label];need(b&&values.length===b.parameters.length,"exact block and arity");const env=new Map();
   b.parameters.forEach((p,i)=>env.set(p.name,scalar(values[i],p.type)));
   coverage.blocks.add(name+"."+label);
   event({kind:"block",function:name,block:label,source_line:b.line,arguments:b.parameters.map((p,i)=>({name:p.name,type:p.type,value:describe(values[i])}))});
   const get=n=>{need(env.has(n),"defined SSA name "+name+"."+label+"."+n);return env.get(n);};
   let transferred=false;
   for(const r of b.rows){
    need(++ownerSteps<=10000000,"original model default10M control-instruction budget");
    event({kind:"instruction",mapping_index:r.index});
    if(r.kind==="operation"){
     const a=r.args.map(get),site=name+"."+label+":"+r.line;let out=[];
     if(r.op==="const"){const m=/^\{"value":([0-9]+)\}$/.exec(r.meta||"");need(m&&r.outputs.length===1,"literal exact integer const");out=[r.outputs[0].type==="bool"?BigInt(m[1])!==0n:BigInt(m[1])];}
     else if(r.op==="call"){
      const m=/^\{"function":"([A-Za-z_]\w*)"\}$/.exec(r.meta||"");need(m,"literal direct function call");const target=m[1];
      coverage.calls.add(name+"."+label+":"+r.line+":"+target);
      if(functions[target])out=execute(target,a,depth+1);
      else{const imp=imported[target];need(imp&&a.length===imp.parameters.length,"bound import arity "+target);need(typeof core_definitions[target]==="string","external HIA source available "+target);
       const coreArgs=a.map((v,i)=>{scalar(v,imp.parameters[i].type);return ["readbuf","mutbuf"].includes(imp.parameters[i].type)?access(v):v;});
       const cap=target==="entry"||target==="retainedfreed57_v1_prepare"?1000000000:10000000;
       const beforeEvent=event({kind:"external-begin",site,target,arguments:a.map(describe),core_instruction_cap:cap});
       const context={phase:"before",target,site,args:coreArgs,event:beforeEvent};
       if(on_external)on_external(context);
       const result=core.run(target,coreArgs,cap),steps=core.steps;externalSteps+=steps;
       out=imp.returns.length===0?[]:imp.returns.length===1?[result]:result;
       need(Array.isArray(out)&&out.length===imp.returns.length,"complete external results");
       const afterEvent=event({kind:"external-end",site,target,returned:out.map(describe),core_source_instructions:steps});
       if(on_external)on_external({phase:"after",target,site,args:coreArgs,returned:out,event:afterEvent,before_context:context});
      }
     }
     else if(r.op==="buffer.try_new")out=allocate(a[0],site);
     else if(r.op==="buffer.len")out=[BigInt(access(a[0]).length)];
     else if(r.op==="borrow.mut")out=[borrow(a[0],"mut",site)];
     else if(r.op==="borrow.read")out=[borrow(a[0],"read",site)];
     else if(r.op==="loan.end")endLoan(a[0],site);
     else if(r.op==="owner.drop")drop(a[0],site);
     else if(r.op==="int.cast"){need(r.meta==='{"mode":"wrap"}',"original wrapping cast");out=[a[0]];}
     else if(r.op==="compare.eq")out=[a[0]===a[1]];
     else if(r.op==="compare.ne")out=[a[0]!==a[1]];
     else if(r.op==="compare.lt")out=[a[0]<a[1]];
     else if(r.op==="compare.gt")out=[a[0]>a[1]];
     else if(r.op==="compare.ge")out=[a[0]>=a[1]];
     else if(r.op==="bool.and"){need(a.every(v=>typeof v==="boolean"),"bool operands");out=[a[0]&&a[1]];}
     else if(r.op==="bool.or"){need(a.every(v=>typeof v==="boolean"),"bool operands");out=[a[0]||a[1]];}
     else if(r.op==="select"){need(typeof a[0]==="boolean","select bool");out=[a[0]?a[1]:a[2]];}
     else throw Error("unimplemented Owner opcode "+r.op);
     need(out.length===r.outputs.length,"all result arities "+site);
     r.outputs.forEach((p,i)=>{need(!env.has(p.name),"unique SSA in current block");env.set(p.name,scalar(out[i],p.type));});
    }else if(r.kind==="branch"||r.kind==="jump"){
     let target,operands;if(r.kind==="jump"){target=r.target;operands=r.args;}else{const cond=get(r.condition);need(typeof cond==="boolean","branch bool");target=cond?r.yes:r.no;operands=cond?r.yes_args:r.no_args;}
     values=operands.map(get);coverage.edges.add(name+"."+label+">"+target);label=target;transferred=true;break;
    }else{
     need(r.kind==="ret","recognized termination");const out=r.args.map(get);need(out.length===f.returns.length,"complete return arity");
     return out.map((v,i)=>scalar(v,f.returns[i]));
    }
   }
   need(transferred,"no fallthrough");
  }
 }
 return{
  source_identity:identity(owner_source),core,functions,imports:imported,complete_instruction_mapping:mapping,
  semantics:{mode:"literal10-functionHIAOwnercontrolinterpreted;unchangednumericHIAengine",types:[...types].sort(),opcodes:[...ops].sort(),unsupported:"throw before or at exact instruction; no silent fallback",multiple_returns:"arity-preserving tuples assigned to all outputs",borrow:"live buffer required; one exclusive mutable or multiple shared read loans",loan_end:"exact live loan consumed once",owner_drop:"exact live buffer consumed once with zero live loans",allocation:"actual hosted Uint8Array allocation; RangeError yields empty owned buffer,false; no injected failure or allocator override",not_native:true},
  empty_owner(){need(buffers.size===0,"one initial empty owner");return allocate(0n,"external ABI emptyOwner")[0];},
  run_step(request,output,state,environment=new Uint8Array(0)){
   need(invocation===null,"no concurrent invocation");live(state);need(request instanceof Uint8Array&&output instanceof Uint8Array&&environment instanceof Uint8Array,"whole external buffers");const first=trace.length;
   invocation={first};ownerSteps=0;externalSteps=0;
   try{const out=execute("step",[request,output,state,environment]);need(out.length===2,"complete step tuple");
    const living=[...buffers.values()].filter(b=>b.alive),open=[...loans.values()].filter(l=>l.alive);
    need(living.length===1&&living[0]===out[0]&&open.length===0,"step returns sole live owned state and closes every loan");
    return {state:out[0],returned:out[1],trace_start:first,trace_end:trace.length,owner_source_instructions:ownerSteps,external_source_instructions:externalSteps};
   }finally{invocation=null;}
  },
  close(state){execute("close",[state]);need(![...buffers.values()].some(b=>b.alive)&&![...loans.values()].some(l=>l.alive),"close consumes final owner");},
  raw:access,trace,coverage,get statistics(){return{allocations:nextBuffer-1,allocation_failures:allocationFailures,peak_live_bytes:peakBytes,current_live_bytes:liveBytes,total_created_loans:nextLoan-1};}
 };
}