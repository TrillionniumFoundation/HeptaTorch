"use strict";
function createMseReductionWordChecks(U) {
 function run(component, parentBodies, examples) {
  const checks=[], cases=[];
  const need=(v,m)=>{checks.push({label:m,pass:!!v});if(!v){const e=Error(m);e.complete_partial_result={checks,cases};throw e;}};
  const bodies={...parentBodies};
  for(const r of component.replacements)bodies[r.name]=r.complete_after;
  for(const r of component.additions)bodies[r.name]=r.complete_body;
  const parsed={};
  function parse(name){
   if(parsed[name])return parsed[name];
   const raw=bodies[name],h=/^fn ([A-Za-z_]\w*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(raw||"");
   if(!h||h[1]!==name||!raw.endsWith("\nend\n"))throw Error("whole fixed function "+name);
   const ms=[...raw.matchAll(/^block ([A-Za-z_]\w*)\(([^)]*)\)\n/gm)],blocks={};
   for(let i=0;i<ms.length;i++)blocks[ms[i][1]]={args:ms[i][2]?ms[i][2].split(",").map(x=>x.split(":")[0]):[],lines:raw.slice(ms[i].index+ms[i][0].length,i+1<ms.length?ms[i+1].index:raw.length-4).split("\n").filter(Boolean)};
   return parsed[name]={entry:h[5],blocks};
  }
  function execute(name,args,env,depth=0){
   if(depth>32)throw Error("finite call depth");
   if(env.external[name])return env.external[name](...args);
   const p=parse(name);let block=p.entry,values=args;
   for(let fuel=0;fuel<20000;fuel++){
    const b=p.blocks[block];if(!b||b.args.length!==values.length)throw Error("finite branch shape");
    env.blocks.push(name+"/"+block);
    const local=new Map(b.args.map((n,i)=>[n,values[i]])),get=n=>{if(!local.has(n))throw Error("unbound source SSA "+n);return local.get(n);};
    let jumped=false;
    for(const line of b.lines){
     let m;
     if((m=/^  ret\(([^)]*)\)$/.exec(line)))return get(m[1]);
     if((m=/^  jump (\w+)\(([^)]*)\)$/.exec(line))){block=m[1];values=m[2]?m[2].split(",").map(get):[];jumped=true;break;}
     if((m=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line))){const yes=get(m[1]);block=yes?m[2]:m[4];const a=yes?m[3]:m[5];values=a?a.split(",").map(get):[];jumped=true;break;}
     m=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
     if(!m)throw Error("unmodelled complete instruction "+line);
     const op=m[3],a=m[4]?m[4].split(",").map(get):[];let v;
     if(op==="const"){const c=/^\{"value":([0-9]+)\}$/.exec(m[5]||"");if(!c)throw Error("exact integer literal");v=BigInt(c[1]);}
     else if(op==="call")v=execute(JSON.parse(m[5]).function,a,env,depth+1);
     else if(op==="select")v=a[0]?a[1]:a[2];
     else if(op==="bool.and")v=a[0]&&a[1];else if(op==="bool.or")v=a[0]||a[1];else if(op==="bool.not")v=!a[0];
     else if(op==="compare.eq")v=a[0]===a[1];else if(op==="compare.ne")v=a[0]!==a[1];else if(op==="compare.lt")v=a[0]<a[1];else if(op==="compare.le")v=a[0]<=a[1];else if(op==="compare.gt")v=a[0]>a[1];else if(op==="compare.ge")v=a[0]>=a[1];
     else if(op==="int.add.wrap")v=BigInt.asUintN(64,a[0]+a[1]);else if(op==="int.sub.wrap")v=BigInt.asUintN(64,a[0]-a[1]);else if(op==="int.mul.wrap")v=BigInt.asUintN(64,a[0]*a[1]);
     else if(op==="int.div.checked"){if(a[1]===0n)throw Error("division zero");v=a[0]/a[1];}
     else if(op==="int.rem.checked"){if(a[1]===0n)throw Error("remainder zero");v=a[0]%a[1];}
     else if(op==="int.shl.checked"){if(a[1]>=64n)throw Error("shift");v=BigInt.asUintN(64,a[0]<<a[1]);}
     else if(op==="int.shr.checked"){if(a[1]>=64n)throw Error("shift");v=a[0]>>a[1];}
     else if(op==="bit.or")v=a[0]|a[1];else if(op==="bit.and")v=a[0]&a[1];
     else throw Error("finite opcode "+op);
     local.set(m[1],v);
    }
    if(!jumped)throw Error("no source terminator");
   }
   throw Error("finite fuel");
  }
  const buffer=new ArrayBuffer(8),view=new DataView(buffer);
  const from=w=>{view.setBigUint64(0,w,false);return view.getFloat64(0,false);};
  const to=x=>{view.setFloat64(0,x,false);return view.getBigUint64(0,false);};
  const hex=w=>w.toString(16).padStart(16,"0"), words=a=>a.map(x=>BigInt("0x"+x));
  function memory(left,right,upstream,mode){
   const tensors=new Map([[1n,words(left)],[2n,words(right)],[3n,words(upstream)]]),mem=new Map([[0n,0n],[900176n,BigInt(mode)]]),events=[],blocks=[];
   let next=10n;
   const ptr=h=>h===9n?900000n:h*1000n;
   for(const [h,data]of tensors)mem.set(ptr(h)+8n,BigInt(data.length));
   const ext={
    dptr:(_s,h)=>ptr(h),
    getw:(_s,p)=>mem.get(p)||0n,
    putw:(_s,p,v)=>{mem.set(p,v);events.push({kind:"putw",address:p.toString(),value:v.toString()});return 1n;},
    tget:(_s,h,i)=>{const data=tensors.get(h);if(!data||i>=BigInt(data.length))throw Error("out of range word");return data[Number(i)];},
    taddr:(_s,h,i)=>h*1000000n+i*8n,
    typed_store:(_s,address,width,value)=>{if(width!==8n)throw Error("not true binary64");const h=address/1000000n,i=Number((address%1000000n)/8n),data=tensors.get(h);if(!data||i>=data.length)throw Error("out of range store");data[i]=value;events.push({kind:"store8",handle:h.toString(),index:i,word:hex(value)});return 1n;},
    f64ad_empty_like:(_s,h)=>{const source=tensors.get(h);if(!source)throw Error("missing tensor");const out=next++;tensors.set(out,source.map(()=>0n));mem.set(ptr(out)+8n,BigInt(source.length));events.push({kind:"private_gradient",handle:out.toString(),like:h.toString()});return out;},
    half_addsub_f64:(a,b,op,swap)=>{if(op!==2n||swap!==0n)throw Error("unexpected subtraction ABI");return to(from(a)-from(b));},
    half_mul_f64:(a,b,swap)=>{if(swap!==0n)throw Error("unexpected multiplication ABI");return to(from(a)*from(b));},
    half_div_f64:(a,b)=>to(from(a)/from(b)),
    integer_i64_to_f64:a=>to(Number(BigInt.asIntN(64,a))),
    add64:(a,b)=>to(from(a)+from(b)),
    terror:(_s,code)=>{mem.set(0n,code);events.push({kind:"error",code:code.toString()});return 0n;}
   };
   return{tensors,mem,events,blocks,external:ext};
  }
  for(const ex of examples){
   const e=memory(ex.left,ex.right,ex.upstream,ex.mode);
   const observations={name:ex.name,classification:"NON_NATIVE_HIA_CONTROL_FLOW_WITH_HOST_BINARY64_MODEL",component_mode:ex.mode,source_functions:[]};
   if(ex.forward_sum!==undefined){
    const value=execute("mse_f64_reduction_v1_sum_word",[0n,1n,2n,BigInt(ex.left.length),4n],e);
    observations.sum_word=hex(value);need(observations.sum_word===ex.forward_sum,ex.name+" exact literal sum word");
   }
   if(ex.forward_none!==undefined){
    observations.none_words=ex.left.map((_,i)=>hex(execute("mse_f64_v1_square_word",[0n,1n,2n,BigInt(i)],e)));
    need(JSON.stringify(observations.none_words)===JSON.stringify(ex.forward_none),ex.name+" exact literal elementwise words");
   }
   for(const side of [0,1]){
    const value=execute("mse_f64_reduction_v1_contribution",[0n,1n,2n,3n,BigInt(side),9n],e);
    const result=e.tensors.get(value);observations[side===0?"input_gradient":"target_gradient"]=result?result.map(hex):null;
    need(JSON.stringify(result?.map(hex)??null)===JSON.stringify(side===0?ex.input_gradient:ex.target_gradient),ex.name+" side"+side+" exact independently fixed gradient words");
   }
   need(e.mem.get(0n)===0n,ex.name+" no model error");
   observations.complete_memory_events=e.events;observations.complete_executed_blocks=e.blocks;
   observations.mode0_original_delegate=e.blocks.includes("mse_f64_reduction_v1_contribution/mean");
   observations.source_functions=[...new Set(e.blocks.map(x=>x.split("/")[0]))].map(name=>({name,identity:U.identity(bodies[name])}));
   cases.push(observations);
  }
  return{schema:"heptatorch.f64-mse-none-sum.finite-word-control-checks.v1",status:"PASS_FINITE_NON_NATIVE_WORD_AND_CONTROL_MODELS",checks:checks.length,complete_checks:checks,complete_cases:cases,model_boundary:"Actual frozen HIA instruction/control bodies are interpreted; only fixed finite words, explicit model memory, and host binary64 arithmetic are used. This is not native/compiler/Torch execution or qualification.",actual_native:false,actual_CPython:false,actual_Torch:false};
 }
 return{run};
}
