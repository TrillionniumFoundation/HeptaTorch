function makeRetainProductionReviewPrimitives(identity) {
 const need=(ok,message)=>{if(!ok)throw Error("retained production review: "+message);};
 const canonical=value=>Array.isArray(value)?value.map(canonical):value&&typeof value==="object"?Object.fromEntries(Object.keys(value).sort().map(k=>[k,canonical(value[k])])):value;
 const eq=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const count=(s,x)=>s.split(x).length-1;
 const NAME="[A-Za-z_][A-Za-z_0-9]*";
 const HEADER=new RegExp("fn ("+NAME+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\\n","y");
 function strictSource(raw) {
  need(typeof raw==="string"&&!/[^\x00-\x7f]/.test(raw),"complete ASCII source");
  const first=new RegExp("^hia-asm.v1 hepta.hia.program.v8 "+NAME+"\\n").exec(raw);
  need(first,"original program header");
  let cursor=first[0].length;need(!raw.startsWith("exports(",cursor),"aggregate exports forbidden");
  const definitions={},signatures={},calls={},order=[];
  while(cursor<raw.length){
   HEADER.lastIndex=cursor;const m=HEADER.exec(raw);need(m,"unparsed HIA top-level bytes at "+cursor);
   const name=m[1];need(!Object.hasOwn(signatures,name),"duplicate function "+name);
   const args=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
   need(args.every(a=>new RegExp("^"+NAME+":"+NAME+"$").test(a)),"original parameter spelling");
   need(args.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"original signature limits "+name);
   signatures[name]=[args.map(a=>a.split(":")[1]),results,[...effects].sort()];
   need(m[5]!=="external()","aggregate imports forbidden");
   const end=raw.indexOf("\nend\n",HEADER.lastIndex);need(end>=0,"unterminated function "+name);
   const body=raw.slice(cursor,end+5),blocks=[...body.matchAll(new RegExp("^block "+NAME+"\\(([^\\n]*)\\)$","gm"))];
   need(blocks.length>0&&blocks.length<=256,"original block bound "+name);
   need(blocks.every(b=>!b[1]||b[1].split(",").length<=16),"original block parameter bound "+name);
   const targets=[...body.matchAll(new RegExp('\\{"function"\\s*:\\s*"('+NAME+')"\\}',"g"))].map(x=>x[1]);
   need(targets.length===count(body," = call("),"complete original call syntax "+name);
   definitions[name]=body;calls[name]=[...new Set(targets)];order.push(name);cursor=end+5;
  }
  need(order.length>0,"nonempty source");
  return {definitions,signatures,calls,order,imports:{},exports:[],functions:order.length,blocks:[...raw.matchAll(/^block /gm)].length,instructions:count(raw," = ")};
 }
 function originalFunctionChecks(name,body) {
  const whole=[...body.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n/gm)];
  need(whole.length===1&&whole[0][1]===name,"one whole named function "+name);
  const single=[...body.matchAll(/^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =/gm)].map(m=>m[1]);
  const blockRows=[...body.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)$/gm)];
  const blocks={};for(const m of blockRows)blocks[m[1]]=m[2]?m[2].split(","):[];
  need(Object.keys(blocks).length===blockRows.length,"unique block labels "+name);
  const params=Object.values(blocks).flatMap(x=>x.map(p=>p.split(":",1)[0])),all=[...single,...params];
  need(new Set(all).size===all.length,"unique SSA definitions "+name);
  need(Object.values(blocks).every(x=>x.length<=16),"native block argument bound "+name);
  for(const line of body.split("\n")){
   let n=0;if(line.startsWith("  jump "))n=1;else if(line.startsWith("  branch "))n=2;else continue;
   const targets=[...line.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g)];need(targets.length===n,"whole jump/branch syntax "+name);
   for(const t of targets)need(Object.hasOwn(blocks,t[1])&&blocks[t[1]].length===(t[2]?t[2].split(",").length:0),"declared block target and arity "+name);
  }
  const head=new RegExp("^fn "+NAME+"\\(([^\\n]*)\\) -> \\([^\\n]*\\) effects\\([^\\n]*\\) entry\\("+NAME+"\\)\\n").exec(body);
  need(head,"complete defined typed HIA function "+name);
  const names=new Set(),add=raw=>{
   if(!raw)return;
   for(const part of raw.split(",")){
    const m=new RegExp("^("+NAME+"):("+NAME+")$").exec(part.trim());need(m,"unsupported typed declaration spelling "+name);
    names.add(m[1]);
   }
  };
  add(head[1]);
  for(const line of body.slice(head[0].length).split("\n")){
   if(line.startsWith("block ")){const m=new RegExp("^block "+NAME+"\\(([^\\n]*)\\)$").exec(line);need(m,"complete block declaration "+name);add(m[1]);}
   else if(line.startsWith("  ")&&line.includes(" = ")){
    let lhs=line.slice(0,line.indexOf(" = ")).trim();if(lhs==="_")continue;
    if(lhs.startsWith("(")){need(lhs.endsWith(")"),"complete multi-result declaration "+name);lhs=lhs.slice(1,-1);}
    add(lhs);
   }
  }
  const highest_slot=Math.max(0,names.size-1);need(highest_slot<=2047,"original SSA slot bound "+name);
  return {highest_slot,blocks:blockRows.length,typed_names:names.size};
 }
 function callGraph(oldDefs,currentDefs) {
  const arity={},edges={},external={},original_external={};
  for(const [name,body] of Object.entries(currentDefs)){
   const m=/^fn \w+\(([^)]*)\)/.exec(body);need(m,"call checker function header");arity[name]=m[1]?m[1].split(",").length:0;edges[name]=new Set();
  }
  let sites=0;
  const scan=(defs,old)=>{
   for(const [name,body] of Object.entries(defs)){
    for(const m of body.matchAll(/\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}/g)){
     const a=m[1]?m[1].split(",").length:0,target=m[2];
     if(!old)sites++;
     if(Object.hasOwn(defs,target)){if(!old){need(arity[target]===a,"complete native call arity "+name+" -> "+target);edges[name].add(target);}}
     else {const map=old?original_external:external;(map[target]??=new Set()).add(a);}
    }
   }
  };
  scan(currentDefs,false);scan(oldDefs,true);
  const flat=x=>Object.fromEntries(Object.keys(x).sort().map(n=>[n,[...x[n]].sort((a,b)=>a-b)]));
  need(eq(flat(external),flat(original_external)),"unchanged exact external dependency set");
  const active=new Set(),done=new Set();let maximumDepth=0;
  const visit=(name,depth)=>{
   need(!active.has(name),"native call graph is acyclic "+name);if(done.has(name))return;active.add(name);maximumDepth=Math.max(maximumDepth,depth);
   for(const target of edges[name])visit(target,depth+1);active.delete(name);done.add(name);
  };
  for(const name of Object.keys(currentDefs))visit(name,1);
  return {functions:done.size,unique_internal_edges:Object.values(edges).reduce((a,s)=>a+s.size,0),whole_call_sites:sites,external:flat(external),acyclic:true,maximum_DFS_depth:maximumDepth};
 }
 function stage(body,record) {
  need(eq(Object.keys(record).sort(),["before","after","occurrences","positions","original","derived"].sort()),"exact derivation stage fields");
  const {before,after,occurrences:n,positions}=record;
  need(typeof before==="string"&&typeof after==="string"&&before&&after&&before!==after&&!/[^\x00-\x7f]/.test(before+after)&&Number.isInteger(n)&&n>0,"nonempty exact edit");
  need(Array.isArray(positions)&&positions.length===n&&positions.every((x,i)=>Number.isInteger(x)&&x>=0&&(!i||x>positions[i-1])),"complete ordered edit positions");
  need(eq(identity(body),record.original)&&count(body,before)===n,"whole original edit source and occurrences");
  let cursor=0,found=[];for(;;){const at=body.indexOf(before,cursor);if(at<0)break;found.push(at);cursor=at+before.length;}
  need(eq(found,positions),"all original edit positions");
  const result=body.split(before).join(after);
  need(eq(identity(result),record.derived)&&count(result,after)===n&&result.split(after).join(before)===body,"whole edit global inverse");
  let inverse=result;
  for(let i=n-1;i>=0;i--){const at=positions[i]+i*(after.length-before.length);need(inverse.slice(at,at+after.length)===after,"whole edit inverse interval");inverse=inverse.slice(0,at)+before+inverse.slice(at+after.length);}
  need(inverse===body,"whole edit coordinate inverse");return result;
 }
 function derive(body,row) {need(eq(identity(body),row.original),"complete original function pin");for(const e of row.stages)body=stage(body,e);need(eq(identity(body),row.derived),"complete derived function pin");return body;}
 return {need,eq,count,strictSource,originalFunctionChecks,callGraph,stage,derive};
}
