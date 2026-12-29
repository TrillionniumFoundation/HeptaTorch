function verifyClosedReadOnly(input,B){
 const need=(v,s)=>{if(!v)throw Error(s);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),integers=new Set(["u8","u64","usize"]),types=new Set(["mutbuf","bool","u8","u64","usize"]);
 const roots=["scanad3845_leaf_strict","rankn_as_strided_vjp_nonoverlap","strided60015_gradient_structure","rankn_i64_default_dense","rankn_half_binding_count_r54_v1"];
 need(same(input.roots,roots),"exact new fallback validation roots");
 const defs={},records=[];
 const params=s=>s?s.split(",").map(p=>{const v=p.split(":");need(v.length===2&&/^\w+$/.test(v[0])&&types.has(v[1]),"typed parameter");return v;}):[];
 for(const[name,r]of Object.entries(input.functions)){
  const raw=r.text;need(same(B.pin(raw),{bytes:r.bytes,sha256:r.sha256})&&raw.endsWith("\n"),"entire function identity");
  const lines=raw.slice(0,-1).split("\n"),h=lines.shift().match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)$/);
  need(h&&h[1]===name&&lines.pop()==="end","complete function frame");
  const blocks={},all=new Set();let q;
  for(const line of lines){const m=line.match(/^block (\w+)\(([^)]*)\)$/);if(m){need(!blocks[m[1]],"duplicate block");q={params:params(m[2]),lines:[]};need(q.params.length<=16,"original block argument limit");blocks[m[1]]=q;for(const[n]of q.params){need(!all.has(n),"unique block SSA");all.add(n);}}else{need(q&&line.startsWith("  "),"complete instruction line");q.lines.push(line.slice(2));}}
  const formal=params(h[2]),returns=h[3].split(","),effects=h[4].split(",").sort();need(returns.length===1&&types.has(returns[0]),"single complete return ABI");
  need(blocks[h[5]]&&same(formal,blocks[h[5]].params),"original formal entry equality");
  need(effects.every(x=>["read","write","trap"].includes(x)),"known declared effect names");
  defs[name]={raw,formal,returns,effects,entry:h[5],blocks,all};
 }
 const graph={},globalOps={},bufferLoads=[];
 for(const[name,d]of Object.entries(defs)){const calls=[],ops={},edges=[];let assignments=0,terminators=0,maxParams=0;
  for(const[bn,q]of Object.entries(d.blocks)){const scope=new Map(q.params);maxParams=Math.max(maxParams,q.params.length);let terminal=false;
   const args=s=>(s?s.split(","):[]).map(n=>{need(scope.has(n),"local declared use");return scope.get(n);});
   const edge=(target,a)=>{const ts=args(a);need(d.blocks[target]&&same(ts,d.blocks[target].params.map(x=>x[1])),"complete typed CFG edge");edges.push([bn,target]);};
   for(const line of q.lines){need(!terminal,"no instruction after terminator");if(line.startsWith("_ = "))throw Error("effect-only write or unreviewed intrinsic");let m=line.match(/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/);
    if(m){const[,n,type,op,a,attrs]=m,ts=args(a);need(types.has(type)&&!d.all.has(n),"unique typed SSA assignment");let result;
     if(op==="call"){let v;try{v=JSON.parse(attrs);}catch{throw Error("call attribute");}need(v&&Object.keys(v).join()==="function"&&defs[v.function],"closed direct call");const c=defs[v.function];need(same(ts,c.formal.map(x=>x[1])),"complete callee parameter ABI");need(c.effects.every(x=>d.effects.includes(x)),"declared callee effects");result=c.returns[0];calls.push({block:bn,function:v.function,argument_types:ts,result_type:result});}
     else if(op==="const"){need(ts.length===0&&type==="u64"&&/^\{"value":(?:0|[1-9]\d*)\}$/.test(attrs||""),"pure constant syntax");const v=BigInt(attrs.slice(9,-1));need(v<=18446744073709551615n,"constant u64 domain");result="u64";}
     else if(op==="int.cast"){need(attrs==='{"mode":"wrap"}'&&ts.length===1&&integers.has(ts[0])&&integers.has(type),"pure integer cast");result=type;}
     else {need(attrs===undefined,"no hidden pure operation attributes");
      if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(op)){need(ts.length===2&&ts[0]===ts[1]&&(integers.has(ts[0])||(["compare.eq","compare.ne"].includes(op)&&ts[0]==="bool")),"pure comparison");result="bool";}
      else if(["bool.and","bool.or"].includes(op)){need(ts.join()==="bool,bool","pure boolean");result="bool";}
      else if(["bit.and","bit.or","int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked","int.shl.checked","int.shr.checked"].includes(op)){need(ts.join()==="u64,u64","pure integer operation");result="u64";}
      else if(op==="select"){need(ts.length===3&&ts[0]==="bool"&&ts[1]===ts[2],"pure select");result=ts[1];}
      else if(op==="buffer.load"){need(ts.join()==="mutbuf,usize"&&type==="u8","only read-byte buffer intrinsic");result="u8";bufferLoads.push({function:name,block:bn,instruction:line});}
      else throw Error("write or unreviewed intrinsic "+op);
     }
     need(type===result,"exact assignment type");scope.set(n,type);d.all.add(n);assignments++;ops[op]=(ops[op]||0)+1;globalOps[op]=(globalOps[op]||0)+1;continue;
    }
    m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);if(m){need(scope.get(m[1])==="bool","typed branch");edge(m[2],m[3]);edge(m[4],m[5]);terminal=true;terminators++;continue;}
    m=line.match(/^jump (\w+)\(([^)]*)\)$/);if(m){edge(m[1],m[2]);terminal=true;terminators++;continue;}
    m=line.match(/^ret\(([^)]*)\)$/);need(m&&same(args(m[1]),d.returns),"complete return");terminal=true;terminators++;
   }need(terminal,"complete terminated block");
  }
  graph[name]=[...new Set(calls.map(x=>x.function))].sort();
  records.push({function:name,...B.pin(d.raw),parameters:d.formal.map(x=>x[1]),returns:d.returns,declared_effects:d.effects,blocks:Object.keys(d.blocks).length,assignments,terminators,ssa:d.all.size,max_parameters:maxParams,operations:ops,complete_calls:calls,complete_typed_edges:edges});
 }
 const reached=new Set(),active=new Set();
 function visit(n){need(defs[n],"all roots present");if(active.has(n))throw Error("recursive function cycle");if(reached.has(n))return;active.add(n);for(const c of graph[n])visit(c);active.delete(n);reached.add(n);}
 roots.forEach(visit);need(same([...reached].sort(),Object.keys(defs).sort()),"exact complete recursive closure");
 return {schema:"r54.c8fd.extra-fallback.complete-readonly-closure.v1",status:"PASS_COMPLETE_SOURCE_NO_WRITE_INTRINSICS",roots,function_count:records.length,total_function_bytes:records.reduce((s,r)=>s+r.bytes,0),functions:records.sort((a,b)=>a.function.localeCompare(b.function)),all_operations:globalOps,only_buffer_accesses:bufferLoads,complete_recursive_calls_closed:true,function_callgraph_acyclic:true,unknown_intrinsics:0,write_intrinsics:0,external_callees:0,declared_write_effect_not_used_as_proof:true,scope:"Only the extra validation work after the original normalization graph returns zero. Original normalization graph, compiler correctness and native/module qualification are outside this source property.",full_SOURCE_or_native_qualification:false};
}
