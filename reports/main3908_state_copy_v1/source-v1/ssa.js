function verifyStateCopySSA(sources,signatureRows){
"use strict";
const checks=[],need=(ok,label)=>{checks.push({label,ok:!!ok});if(!ok)throw Error(label);},out=[];
const signatures=new Map(signatureRows.map(r=>[r.name,r.ABI]));
const pairs=s=>s?s.split(",").map(v=>{const m=/^(v[0-9]+):([a-z0-9]+)$/.exec(v);need(!!m,"typed argument "+v);return[m[1],m[2]];}):[];
for(const raw of sources){
 const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([a-z_]+)\)\n/.exec(raw);
 need(!!h,"whole native function header");const name=h[1],parameters=pairs(h[2]),results=h[3]?h[3].split(","):[],blocks=[],map=new Map(),defined=new Set();
 const body=raw.slice(h[0].length,-4);need(raw.endsWith("end\n"),name+" complete end");
 const heads=[...body.matchAll(/^block ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\)\n/gm)];
 for(let i=0;i<heads.length;i++){const m=heads[i],params=pairs(m[2]),block={name:m[1],params,lines:body.slice(m.index+m[0].length,i+1<heads.length?heads[i+1].index:body.length).trimEnd().split("\n")};need(!map.has(block.name),name+" unique block "+block.name);map.set(block.name,block);blocks.push(block);}
 need(map.has(h[5]),name+" entry exists");need(JSON.stringify(map.get(h[5]).params)===JSON.stringify(parameters),name+" exact entry parameters");
 const edges=[];
 for(const block of blocks){
  const local=new Map(block.params);need(local.size===block.params.length,name+" unique block parameters "+block.name);
  for(const [v] of block.params){need(!defined.has(v),name+" unique SSA block value "+v);defined.add(v);}
  let terminated=false;
  const types=s=>{const names=s?s.split(","):[];return names.map(v=>{need(local.has(v),name+"/"+block.name+" defined operand "+v);return local.get(v);});};
  const edge=(target,args)=>{need(map.has(target),name+" target "+target);const t=types(args),want=map.get(target).params.map(x=>x[1]);need(JSON.stringify(t)===JSON.stringify(want),name+" typed edge "+block.name+" -> "+target);edges.push([block.name,target]);};
  for(const line of block.lines){
   need(!terminated,name+" no instruction after terminator "+block.name);
   let m;
   if((m=/^  ret\(([^)]*)\)$/.exec(line))){need(JSON.stringify(types(m[1]))===JSON.stringify(results),name+" return ABI "+block.name);terminated=true;continue;}
   if((m=/^  jump ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)$/.exec(line))){edge(m[1],m[2]);terminated=true;continue;}
   if((m=/^  branch (v[0-9]+) ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)$/.exec(line))){need(types(m[1])[0]==="bool",name+" bool branch");edge(m[2],m[3]);edge(m[4],m[5]);terminated=true;continue;}
   m=/^  ([^=]+) = ([a-z.]+)\(([^)]*)\)(?: (.*))?$/.exec(line);need(!!m,name+" exact instruction "+line);
   const dst=pairs(m[1]),arg=types(m[3]),op=m[2],attrs=m[4]?JSON.parse(m[4]):null;let expected;
   if(op==="const"){need(arg.length===0&&attrs&&Object.keys(attrs).join()==="value"&&Number.isSafeInteger(attrs.value)&&attrs.value>=0,name+" bounded literal");expected=["u64"];}
   else if(op==="call"){need(attrs&&Object.keys(attrs).join()==="function"&&signatures.has(attrs.function),name+" known complete callee");const abi=signatures.get(attrs.function);need(JSON.stringify(arg)===JSON.stringify(abi.parameters),name+" full call parameters "+attrs.function);expected=abi.results;}
   else if(op.startsWith("int.")){need(["int.add.wrap","int.sub.wrap","int.mul.wrap"].includes(op)&&arg.length===2&&arg.every(x=>x==="u64")&&!attrs,name+" typed integer op");expected=["u64"];}
   else if(op.startsWith("compare.")){need(["compare.eq","compare.ne","compare.lt","compare.le"].includes(op)&&arg.length===2&&arg.every(x=>x==="u64")&&!attrs,name+" typed comparison");expected=["bool"];}
   else if(op.startsWith("bool.")){need(["bool.and","bool.or"].includes(op)&&arg.length===2&&arg.every(x=>x==="bool")&&!attrs,name+" typed bool");expected=["bool"];}
   else if(op==="select"){need(arg.length===3&&arg[0]==="bool"&&arg[1]===arg[2]&&!attrs,name+" typed select");expected=[arg[1]];}
   else need(false,name+" unsupported instruction "+op);
   need(JSON.stringify(dst.map(x=>x[1]))===JSON.stringify(expected),name+" result types "+op);
   for(const [v,t] of dst){need(!local.has(v)&&!defined.has(v),name+" unique SSA instruction "+v);local.set(v,t);defined.add(v);}
  }
  need(terminated,name+" terminated block "+block.name);
 }
 const reached=new Set([h[5]]);let again=true;while(again){again=false;for(const[a,b]of edges)if(reached.has(a)&&!reached.has(b)){reached.add(b);again=true;}}
 need(reached.size===blocks.length,name+" all blocks reachable");out.push({name,blocks:blocks.length,SSA_values:defined.size,typed_edges:edges.length,whole_function:true});
}
return{schema:"heptatorch.state-copy60200.typed-source-review.v1",status:"PASS_SOURCE_ONLY",functions:out,checks,CPython_or_native_executed:false};
}