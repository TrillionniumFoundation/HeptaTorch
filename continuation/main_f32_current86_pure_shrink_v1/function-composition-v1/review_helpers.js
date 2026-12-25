function parseCompleteHIA(raw,unit=false,limits=true) {
 const need=(x,m)=>{if(!x)throw Error(m);},NAME="[A-Za-z_][A-Za-z_0-9]*";
 need(typeof raw==="string","complete HIA text");
 const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(first,"source header");
 let cursor=first[0].length,exports=[];
 if(raw.startsWith("exports(",cursor)){const end=raw.indexOf(")\n",cursor);need(end>=0,"exports end");exports=raw.slice(cursor+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(x=>new RegExp("^"+NAME+"$").test(x)),"exports");cursor=end+2;}
 need(Boolean(exports.length)===unit,"exports domain");
 const definitions={},imports={},signatures={},calls={},callSites={},order=[],offsets={};
 const HEADER=new RegExp("fn ("+NAME+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\\n","y");
 while(cursor<raw.length){HEADER.lastIndex=cursor;const m=HEADER.exec(raw);need(m,"top-level at "+cursor);
 const name=m[1];need(!Object.hasOwn(signatures,name),"duplicate "+name);
 const params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
 need(params.every(x=>new RegExp("^"+NAME+":"+NAME+"$").test(x)),"params");need(params.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"signature limits");
 signatures[name]=[params.map(x=>x.split(":")[1]),results,effects.slice().sort()];
 if(m[5]==="external()"){imports[name]=signatures[name];cursor=HEADER.lastIndex;continue;}
 const end=raw.indexOf("\nend\n",HEADER.lastIndex);need(end>=0,"function end "+name);
 const body=raw.slice(cursor,end+5),blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
 need(blocks.length>0&&blocks.length<=256,"block count "+name);need(blocks.every(x=>!x[1]||x[1].split(",").length<=16),"block parameters");
 const sites=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
 need(sites.length===body.split(" = call(").length-1,"call grammar "+name);
 definitions[name]=body;offsets[name]=cursor;calls[name]=Array.from(new Set(sites));callSites[name]=sites;order.push(name);cursor=end+5;
 }
 need(order.length>0,"empty definitions");need(exports.every(n=>Object.hasOwn(definitions,n)),"export not defined");
 need(unit||Object.keys(imports).length===0,"aggregate import");
 const stats={functions:order.length,signatures:Object.keys(signatures).length,imports:Object.keys(imports).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:raw.split(" = ").length-1,source_bytes:raw.length};
 if(unit&&limits)need(stats.source_bytes<=1048576&&stats.signatures<=256&&stats.blocks<=2560&&stats.instructions<=8192,"unit cap");
 if(unit)for(const name of order)need(calls[name].every(t=>Object.hasOwn(signatures,t)),"undeclared call "+name);
 return {header:first[0],exports,definitions,imports,signatures,calls,callSites,order,offsets,stats};
}
function completePythonDefinitions(raw){
 const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[],st=[];let offset=0,quote=null,triple=false,depth=0,continued=false;
 for(const line of lines){
  const wasOpen=quote!==null||depth!==0||continued;
  if(!wasOpen&&line.trim()&&!line.trimStart().startsWith("#")){
   if(/^\t/.test(line))throw Error("tab-indented Python outside declared source subset");
   st.push({offset,indent:/^ */.exec(line)[0].length,line});
  }
  continued=false;let last="";
  for(let i=0;i<line.length;i++){const c=line[i];
   if(quote){if(c==="\\"){i++;continue;}if(triple){if(line.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}}else if(c===quote)quote=null;continue;}
   if(c==="#")break;
   if(c==="'"||c==='"'){quote=c;triple=line.slice(i,i+3)===c.repeat(3);if(triple)i+=2;continue;}
   if("([{".includes(c))depth++;else if(")]}".includes(c))depth--;
   if(!/\s/.test(c))last=c;
  }
  if(depth<0)throw Error("unbalanced known Python source");
  continued=!quote&&last==="\\";
  offset+=line.length;
 }
 if(quote||depth||continued)throw Error("incomplete known Python source");
 const parents=[],counts={},result=[];
 for(let i=0;i<st.length;i++){const s=st[i],m=/^ *(?:(async) )?(def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/.exec(s.line);
  if(!m)continue;while(parents.length&&parents.at(-1).indent>=s.indent)parents.pop();
  const base=[...parents.map(x=>x.name),m[3]].join("."),occ=(counts[base]=(counts[base]||0)+1),name=base+(occ>1?"#"+occ:"");
  let start=s.offset,k=i-1;while(k>=0&&st[k].indent===s.indent&&/^ *@/.test(st[k].line)){start=st[k].offset;k--;}
  let end=raw.length;for(let j=i+1;j<st.length;j++){if(st[j].indent<=s.indent){end=st[j].offset;break;}}
  while(end>start&&/\s/.test(raw[end-1]))end--;
  if(raw[end]==="\n")end++;
  result.push({name,base,kind:m[2],indent:s.indent,start,end,body:raw.slice(start,end)});
  parents.push({name:m[3],indent:s.indent});
 }
 return result;
}




function exactJSON(raw) {
 const marker="\u0000EXACT_INTEGER:",safe=9007199254740991n;
 if(raw.includes(marker))throw Error("reserved exact-integer marker");
 let out="",i=0;
 while(i<raw.length){
  const c=raw[i];
  if(c==='"'){const start=i++;let escaped=false;while(i<raw.length){const x=raw[i++];if(escaped){escaped=false;continue;}if(x==="\\"){escaped=true;continue;}if(x==='"')break;}out+=raw.slice(start,i);continue;}
  if(c==="-"||(c>="0"&&c<="9")){
   const m=/^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/.exec(raw.slice(i));if(!m)throw Error("invalid JSON number");
   const t=m[0];i+=t.length;
   if(/^-?\d+$/.test(t)&&(BigInt(t)>safe||BigInt(t)<-safe))out+=JSON.stringify(marker+t);else out+=t;
  }else{out+=c;i++;}
 }
 return JSON.parse(out,(_,v)=>typeof v==="string"&&v.startsWith(marker)?BigInt(v.slice(marker.length)):v);
}
function exactCanonical(x) {
 if(typeof x==="bigint")return x.toString();
 if(x===null||typeof x!=="object")return JSON.stringify(x);
 if(Array.isArray(x))return "["+x.map(exactCanonical).join(",")+"]";
 return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+exactCanonical(x[k])).join(",")+"}";
}
function createPureShrinkModel(need) {
 const equal=(a,b)=>exactCanonical(a)===exactCanonical(b), MASK=(1n<<64n)-1n;
 const PURE=new Set(["int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not","compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","select"]);
 function instruction(line){
  const m=/^  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (.*))?$/.exec(line);need(!!m,"complete instruction syntax");
  return {dst:m[1],ty:m[2],op:m[3],args:m[4]?m[4].split(","):[],attrs:m[5]?exactJSON(m[5]):{},attrtext:m[5]??null};
 }
 function splitFunction(text){
  const at=text.indexOf("\nblock ");need(at>0&&text.endsWith("end\n"),"whole HIA function syntax");
  const header=text.slice(0,at),tail=text.slice(at+1,-4),parts=tail.split(/(?=^block )/m).filter(Boolean),rows=[];
  for(const part of parts){
   const lines=part.trimEnd().split("\n"),m=/^block (\w+)\(([^()]*)\)$/.exec(lines[0]);need(!!m,"complete block header");
   const params=m[2]?m[2].split(",").map(x=>x.split(":")):[];
   need(params.every(x=>x.length===2),"complete block parameter types");
   for(const line of lines.slice(1,-1))instruction(line);
   need(/^  (?:ret\(|jump |branch )/.test(lines.at(-1)),"complete block terminator");
   rows.push({name:m[1],params,lines});
  }
  need(new Set(rows.map(r=>r.name)).size===rows.length,"unique complete block names");
  return {header,rows};
 }
 function termNames(text){
  if(text.startsWith("  ret("))return text.slice(6,-1).split(",").filter(Boolean);
  const names=text.startsWith("  branch ")?[text.trim().split(/\s+/)[1]]:[];
  for(const m of text.matchAll(/\w+\(([^()]*)\)/g))if(m[1])names.push(...m[1].split(","));
  return names;
 }
 function replaceTerm(text,alias){
  const get=x=>{need(alias.has(x),"whole SSA terminator value");return alias.get(x);};
  if(text.startsWith("  ret("))return "  ret("+termNames(text).map(get).join(",")+")";
  if(text.startsWith("  branch ")){const m=/^  branch (\w+) (.*)$/.exec(text);need(!!m,"branch syntax");text="  branch "+get(m[1])+" "+m[2];}
  return text.replace(/(\w+)\(([^()]*)\)/g,(full,dest,args)=>args?dest+"("+args.split(",").map(get).join(",")+")":full);
 }

 class Symbolic {
  constructor(){this.nodes=[];this.intern=new Map();this.constants=new Map();}
  node(v){const k=exactCanonical(v);if(!this.intern.has(k)){this.intern.set(k,this.nodes.length);this.nodes.push(v);}return this.intern.get(k);}
  constant(ty,value){
   if(ty==="u64"){value=BigInt(value);need(value>=0n&&value<=MASK,"exact u64 constant");}
   const n=this.node(["constant",ty,value]);this.constants.set(n,[ty,value]);return n;
  }
  pure(op,ty,args,attrs){
   need(PURE.has(op)&&equal(attrs,{}),"only original pure operations");
   const vals=args.map(x=>this.constants.get(x));
   if(ty==="u64"){
    const zero=this.constant("u64",0),one=this.constant("u64",1),mask=this.constant("u64",MASK);
    if(["int.add.wrap","bit.or","bit.xor"].includes(op)){need(args.length===2,"binary pure arity");if(args[0]===zero)return args[1];if(args[1]===zero)return args[0];}
    if(op==="int.sub.wrap"&&args[1]===zero)return args[0];
    if(op==="int.mul.wrap"){if(args.includes(zero))return zero;if(args[0]===one)return args[1];if(args[1]===one)return args[0];}
    if(op==="bit.and"){if(args.includes(zero))return zero;if(args[0]===mask)return args[1];if(args[1]===mask)return args[0];}
    if(args.length===2&&vals.every(x=>x&&x[0]==="u64")){
     const [a,b]=vals.map(x=>BigInt(x[1]));
     if(op==="int.add.wrap")return this.constant("u64",(a+b)&MASK);
     if(op==="int.sub.wrap")return this.constant("u64",(a-b)&MASK);
     if(op==="int.mul.wrap")return this.constant("u64",(a*b)&MASK);
     if(op==="bit.and")return this.constant("u64",a&b);
     if(op==="bit.or")return this.constant("u64",a|b);
     if(op==="bit.xor")return this.constant("u64",a^b);
    }
   }
   if(op==="select"&&args[1]===args[2])return args[1];
   return this.node(["pure",op,ty,args,attrs]);
  }
  execute(params,lines,values,events){
   need(params.length===values.length,"symbolic block argument arity");
   const env=new Map(params.map(([n],i)=>[n,values[i]]));
   const get=n=>{need(env.has(n),"symbolic complete SSA binding "+n);return env.get(n);};
   for(const line of lines.slice(1,-1)){
    const q=instruction(line),args=q.args.map(get);let value;
    if(q.op==="const"){need(args.length===0&&equal(Object.keys(q.attrs),["value"]),"canonical constant instruction");value=this.constant(q.ty,q.attrs.value);}
    else if(PURE.has(q.op))value=this.pure(q.op,q.ty,args,q.attrs);
    else{events.push([q.op,q.ty,args,q.attrs]);value=this.node(["opaque_result",events.length-1,q.op,q.ty,args,q.attrs]);}
    need(!env.has(q.dst),"unique block SSA destination");env.set(q.dst,value);
   }
   const term=lines.at(-1);if(term.startsWith("  ret("))return ["ret",termNames(term).map(get)];
   const edges=[...term.matchAll(/(\w+)\(([^()]*)\)/g)].map(m=>[m[1],m[2]?m[2].split(",").map(get):[]]);
   if(term.startsWith("  branch "))return ["branch",get(term.trim().split(/\s+/)[1]),edges];
   need(term.startsWith("  jump "),"whole jump");return ["jump",edges];
  }
  run(params,lines){const events=[],values=params.map(([n,t])=>this.node(["parameter",n,t]));return [events,this.execute(params,lines,values,events)];}
  copy(){const x=new this.constructor();x.nodes=this.nodes.slice();x.intern=new Map(this.intern);x.constants=new Map(this.constants);return x;}
 }
 class FlowModel extends Symbolic{
  pure(op,ty,args,attrs){
   need(equal(attrs,{})&&PURE.has(op),"flow pure operation");
   const vals=args.map(x=>this.constants.get(x));
   if(op.startsWith("compare.")&&vals.every(x=>x!==undefined)){
    need(vals.length===2&&vals[0][0]===vals[1][0],"constant comparison types");const a=vals[0][1],b=vals[1][1];
    const q={"compare.eq":()=>a===b,"compare.ne":()=>a!==b,"compare.lt":()=>a<b,"compare.le":()=>a<=b,"compare.gt":()=>a>b,"compare.ge":()=>a>=b}[op];
    need(!!q,"original constant comparison");return this.constant("bool",q());
   }
   if(op==="select"&&vals[0]!==undefined){need(vals[0][0]==="bool","select boolean");return args[vals[0][1]?1:2];}
   return super.pure(op,ty,args,attrs);
  }
 }
 function verifyPair(before,after){
  const b=splitFunction(before),a=splitFunction(after);
  need(b.header===a.header&&equal(b.rows.map(x=>x.name),a.rows.map(x=>x.name)),"pure whole header and ordered blocks preserved");
  const proof={};
  for(let i=0;i<b.rows.length;i++){
   const br=b.rows[i],ar=a.rows[i];need(equal(br.params,ar.params)&&br.lines[0]===ar.lines[0],"pure block parameters preserved");
   const m=new Symbolic(),[be,bt]=m.run(br.params,br.lines),[ae,at]=m.run(ar.params,ar.lines);
   need(equal(be,ae)&&equal(bt,at),"whole pure block ordered effects/control equal "+br.name);
   proof[br.name]={complete_block_before:br.lines.join("\n")+"\n",complete_block_after:ar.lines.join("\n")+"\n",ordered_opaque_events:be,terminator:bt,symbolic_nodes:m.nodes,arbitrary_parameters_and_opaque_results:true};
  }
  return {whole_before:before,whole_after:after,blocks:proof,unchanged_header_and_block_parameters:true,all_memory_FP_calls_checks_and_opaque_operations_in_original_order:true,all_control_destinations_and_values_preserved:true};
 }

 function transformFunction(text){
  const {header,rows}=splitFunction(text),out=[],changes=[];
  for(const {name,params,lines}of rows){
   const m=new Symbolic(),env=new Map(params.map(([n,t])=>[n,m.node(["parameter",n,t])])),alias=new Map(params.map(([n])=>[n,n])),available=new Map([...env].map(([n,v])=>[v,n])),events=[],made=[];
   for(const line of lines.slice(1,-1)){
    const q=instruction(line),args=q.args.map(n=>{need(env.has(n),"original pure value exists");return env.get(n);}),rewritten=q.args.map(n=>alias.get(n));let v;
    if(q.op==="const"){need(args.length===0&&equal(Object.keys(q.attrs),["value"]),"transform constant");v=m.constant(q.ty,q.attrs.value);}
    else if(PURE.has(q.op))v=m.pure(q.op,q.ty,args,q.attrs);
    else{events.push([q.op,q.ty,args,q.attrs]);v=m.node(["opaque_result",events.length-1,q.op,q.ty,args,q.attrs]);}
    need(!env.has(q.dst),"transform SSA unique");env.set(q.dst,v);let newline;
    if(q.op==="const"||PURE.has(q.op)){
     if(available.has(v)){alias.set(q.dst,available.get(v));changes.push({block:name,before_line:line,after_line:null,rule:"reuse_identical_immutable_value",replacement:available.get(v)});continue;}
     if(m.constants.has(v)){const c=m.constants.get(v);need(c[0]===q.ty,"constant result type");newline="  "+q.dst+":"+q.ty+' = const() {"value":'+exactCanonical(c[1])+"}";}
     else newline="  "+q.dst+":"+q.ty+" = "+q.op+"("+rewritten.join(",")+")"+(q.attrtext?" "+q.attrtext:"");
    }else newline="  "+q.dst+":"+q.ty+" = "+q.op+"("+rewritten.join(",")+")"+(q.attrtext?" "+q.attrtext:"");
    available.set(v,q.dst);alias.set(q.dst,q.dst);made.push(newline);
    if(newline!==line)changes.push({block:name,before_line:line,after_line:newline,rule:"constant_identity_or_same_value_operand_substitution"});
   }
   const term=replaceTerm(lines.at(-1),alias),needed=new Set(termNames(term)),kept=[];
   for(const line of made.slice().reverse()){
    const q=instruction(line);if((q.op==="const"||PURE.has(q.op))&&!needed.has(q.dst)){changes.push({block:name,before_line:line,after_line:null,rule:"unused_nontrapping_immutable_value"});continue;}
    needed.delete(q.dst);for(const n of q.args)needed.add(n);kept.push(line);
   }
   need([...needed].every(n=>params.some(([p])=>p===n)),"complete transformed uses are block parameters");
   if(term!==lines.at(-1))changes.push({block:name,before_line:lines.at(-1),after_line:term,rule:"same_value_terminator_operand_substitution"});
   out.push([lines[0],...kept.reverse(),term].join("\n")+"\n");
  }
  const after=header+"\n"+out.join("")+"end\n";return {after,changes,proof:verifyPair(text,after)};
 }
 function normalizedStop(model,term,project){
  if(term[0]==="ret")return term;
  if(term[0]==="branch"){const c=model.constants.get(term[1]);if(c!==undefined){need(c[0]==="bool","branch constant boolean");return ["jump",[project(term[2][c[1]?0:1])]];}return ["branch",term[1],term[2].map(project)];}
  need(term[0]==="jump","project jump");return ["jump",term[1].map(project)];
 }
 function walk(model,H,start,args,stops,project,coverage){
  const events=[],visited=new Set(),path=[];let current=start;
  while(true){
   need(!visited.has(current),"finite original checkpoint path");visited.add(current);coverage.add(current);path.push(current);
   const b=H.get(current);need(!!b,"complete checkpoint body");const term=model.execute(b.params,b.lines,args,events);
   if(term[0]==="ret")return [events,term,path];
   let edge;
   if(term[0]==="branch"){
    const c=model.constants.get(term[1]);
    if(c===undefined){need(term[2].every(e=>stops.has(e[0])),"arbitrary branch ends at original checkpoints");return [events,normalizedStop(model,term,project),path];}
    need(c[0]==="bool","flow branch boolean");edge=term[2][c[1]?0:1];
   }else{need(term[0]==="jump"&&term[1].length===1,"flow single jump");edge=term[1][0];}
   if(stops.has(edge[0]))return [events,["jump",[project(edge)]],path];
   [current,args]=edge;
  }
 }

 function verifyShrink(helper,shrink,afterHelper,afterShrink){
  const old=splitFunction(helper),next=splitFunction(afterHelper),s=splitFunction(shrink),a=splitFunction(afterShrink);
  need(old.header===next.header&&s.header===a.header,"all whole Shrink/helper ABIs preserved");
  const H=new Map(next.rows.map(b=>[b.name,b])),coverage=new Set(),oldProofs={},shrinkProofs={};
  for(const kind of [66,79,80]){
   const proofs={};
   for(const b of old.rows){
    const m=new FlowModel(),tag=m.constant("u64",kind),values=b.params.map(([n,t],i)=>n.endsWith("_kind")?tag:m.node(["arbitrary_original_parameter",b.name,i,t])),be=[];
    const term=normalizedStop(m,m.execute(b.params,b.lines,values,be),x=>x);
    const [events,actual,path]=walk(m,H,b.name,values,new Set(old.rows.map(x=>x.name)),x=>x,coverage);
    need(equal(be,events)&&equal(term,actual),"whole existing family effect "+kind+"/"+b.name);
    proofs[b.name]={complete_original_block:b.lines.join("\n")+"\n",after_path:path,ordered_opaque_events:events,terminator:actual,symbolic_nodes:m.nodes};
   }
   oldProofs[String(kind)]=proofs;
  }
  const original=new Map(s.rows.map(b=>[b.name,b])),after=new Map(a.rows.map(b=>[b.name,b]));
  for(const n of ["early_parameter_check","early_refresh","failure"])need(equal(original.get(n),after.get(n)),"exact original Shrink prefix/failure "+n);
  const mapping={start:"cap_start",failure:"cap_failure",layout:"cap_layout",convert:"cap_convert",loop:"cap_loop",element:"cap_element",complete:"cap_complete",result:"cap_result",record_node:"cap_record_node"};
  for(const kind of [0,1]){
   const proofs={};
   for(const [name,target]of Object.entries(mapping)){
    const b=original.get(name),m=new FlowModel(),k=m.constant("u64",kind),tag=m.constant("u64",67+kind),zero=m.constant("u64",0);
    const values=b.params.map(([n,t],i)=>m.node(["arbitrary_original_parameter",name,i,t]));
    if(!["failure","result"].includes(name))values[2]=k;
    const phantomP=m.node(["unused_private_carry",name,"p","u64"]),phantomStrides=m.node(["unused_private_carry",name,"strides","u64"]);let nv;
    if(name==="start")nv=[values[0],values[1],values[3],tag];
    else if(["layout","convert"].includes(name))nv=[values[0],values[1],values[3],values[4],values[5],values[6],phantomP,tag];
    else if(["loop","element"].includes(name))nv=[values[0],values[1],values[3],values[4],values[5],values[6],phantomP,phantomStrides,values[7],zero,values[8],tag];
    else if(["complete","record_node"].includes(name))nv=[values[0],values[1],values[3],values[4],values[5],tag];else nv=values;
    const project=([dest,v])=>{
     if(dest==="cap_failure"){need(v.length===0,"failure has no argument");return ["failure",[]];}
     if(dest==="cap_result"){need(v.length===1,"result single value");return ["result",v];}
     need(v.at(-1)===tag,"guarded Shrink operation retained");
     if(dest==="cap_start")return ["start",[v[0],v[1],k,v[2]]];
     if(["cap_layout","cap_convert"].includes(dest)){need(v.length===8,"layout/convert carry");return [dest==="cap_layout"?"layout":"convert",[v[0],v[1],k,v[2],v[3],v[4],v[5]]];}
     if(["cap_loop","cap_element"].includes(dest)){need(v.length===12&&v[9]===zero,"loop/element carry");return [dest==="cap_loop"?"loop":"element",[v[0],v[1],k,v[2],v[3],v[4],v[5],v[8],v[10]]];}
     need(["cap_complete","cap_record_node"].includes(dest)&&v.length===6,"complete/record carry");return [dest==="cap_complete"?"complete":"record_node",[v[0],v[1],k,v[2],v[3],v[4]]];
    };
    const be=[],term=normalizedStop(m,m.execute(b.params,b.lines,values,be),x=>x),[events,actual,path]=walk(m,H,target,nv,new Set(Object.values(mapping)),project,coverage);
    need(equal(be,events)&&equal(term,actual),"whole Shrink existing effect "+kind+"/"+name);
    proofs[name]={complete_original_block:b.lines.join("\n")+"\n",after_path:path,ordered_opaque_events:events,terminator:actual,symbolic_nodes:m.nodes,all_original_parameters_and_opaque_results_arbitrary_except_guarded_kind:true,unused_carry_values_unconstrained:true};
   }
   shrinkProofs[String(kind)]=proofs;
  }
  need(equal([...coverage].sort(),[...H.keys()].sort()),"all combined helper blocks covered by original five kinds");
  const entry=after.get("start"),ins=entry.lines.slice(1,-1).map(instruction);
  need(ins.length===3&&ins[0].op==="const"&&equal(ins[0].attrs,{value:67})&&ins[0].attrtext==='{"value":67}',"exact Shrink entry kind constant");
  need(ins[1].op==="int.add.wrap"&&equal(ins[1].args,["kind","capacity_shrink_base"])&&equal(ins[1].attrs,{}),"exact Shrink kind mapping");
  need(ins[2].op==="call"&&equal(ins[2].args,["s","x","lambda_raw","capacity_shrink_operation"])&&equal(ins[2].attrs,{function:"capacity_f32_elu_celu_gelu_forward_r46_v1"})&&entry.lines.at(-1)==="  ret(capacity_shrink_result)","exact shared Shrink call/return");
  return {schema:"heptatorch.unit16-four-family-forward.effect.r46.v1",complete_helper_before:helper,complete_helper_after:afterHelper,complete_shrink_before:shrink,complete_shrink_after:afterShrink,old_supported_private_kinds:[66,79,80],new_shrink_private_kinds:[67,68],existing_three_family_block_proofs:oldProofs,shrink_two_kind_block_proofs:shrinkProofs,all_new_helper_blocks_covered:[...coverage].sort(),old_shrink_prefix_and_failure_exact:true,whole_ABIs_and_owners_retained:true,ordered_FP_memory_calls_traps_and_branch_results_preserved:true,runtime_test_or_memory_witness_used:false};
 }
 return {instruction,splitFunction,termNames,replaceTerm,Symbolic,FlowModel,verifyPair,transformFunction,verifyShrink,equal};
}

function createPureShrinkScopeAudit(M,need){
 function traces(body,target,guarded){
  const rows=M.splitFunction(body).rows,B=new Map(rows.map(r=>[r.name,r])),model=new M.FlowModel(),entry=rows[0].name;
  const initial=rows[0].params.map(([name,ty],i)=>model.node(["arbitrary_entry_parameter",i,ty])),found=[];
  function visit(model,name,args,events,conditions,path){
   need(!path.includes(name),"original scope finite entry trace");path=[...path,name];
   const row=B.get(name);need(!!row,"original scope complete block");
   const beforeCount=events.length,term=model.execute(row.params,row.lines,args,events);
   for(let index=beforeCount;index<events.length;index++){
    const event=events[index];if(event[0]!=="call"||!M.equal(event[3],{function:target}))continue;
    const gates=[];
    for(let gi=0;gi<index;gi++){
     const ge=events[gi];if(ge[0]!=="call"||!M.equal(ge[3],{function:"valid_f32"}))continue;
     const gv=model.node(["opaque_result",gi,...ge]),z=model.constant("u64",0);
     const eq=model.pure("compare.eq","bool",[gv,z],{}),ne=model.pure("compare.ne","bool",[gv,z],{});
     if(conditions.some(p=>p[0]===eq&&p[1]===false)||conditions.some(p=>p[0]===ne&&p[1]===true))gates.push(gi);
    }
    if(guarded)need(gates.length>0,"original target has real successful valid_f32");
    found.push({path,arguments:event[2].map(v=>model.constants.get(v)??null),
     ordered_events_before_call:events.slice(0,index+1),guard_event_indices:gates,
     conditions,symbolic_nodes:model.nodes});
   }
   if(term[0]==="ret")return;
   if(term[0]==="jump"){need(term[1].length===1,"original scope single jump");visit(model,term[1][0][0],term[1][0][1],events,conditions,path);return;}
   need(term[0]==="branch","original scope branch");const cv=model.constants.get(term[1]);
   if(cv!==undefined){need(cv[0]==="bool","original scope constant branch type");const edge=term[2][cv[1]?0:1];visit(model,edge[0],edge[1],events,[...conditions,[term[1],cv[1]]],path);return;}
   for(let i=0;i<2;i++){const edge=term[2][i];visit(model.copy(),edge[0],edge[1],events.slice(),[...conditions,[term[1],i===0]],path);}
  }
  visit(model,entry,initial,[],[],[]);need(found.length>0,"original scope target reached");return found;
 }
 return {traces};
}

function auditPureShrinkTyped(parsed,names,M,need){
 const out=[];
 for(const name of names){
  const raw=parsed.definitions[name],sig=parsed.signatures[name],fn=M.splitFunction(raw),B=new Map(fn.rows.map(r=>[r.name,r]));
  const entry=/ entry\((\w+)\)$/.exec(fn.header);
  need(entry&&B.has(entry[1]),"complete selected entry exists");
  need(M.equal(B.get(entry[1]).params.map(x=>x[1]),sig[0]),"complete selected entry ABI");
  need(B.size===fn.rows.length,"unique complete selected blocks");
  let calls=0,edges=0,assignments=0,maxBlockParameters=0;
  for(const row of fn.rows){
   const env=new Map(row.params);need(env.size===row.params.length,"unique selected block parameters");
   maxBlockParameters=Math.max(maxBlockParameters,row.params.length);need(row.params.length<=16,"original block parameter limit");
   for(const line of row.lines.slice(1,-1)){
    const q=M.instruction(line);need(!env.has(q.dst)&&q.args.every(n=>env.has(n)),"complete selected SSA local uses/definition");assignments++;
    if(q.op==="call"){
     const target=q.attrs.function,s=parsed.signatures[target];
     need(s&&M.equal(q.args.map(n=>env.get(n)),s[0])&&M.equal([q.ty],s[1]),"whole selected callee ABI "+name+"/"+target);
     need(s[2].every(e=>sig[2].includes(e)),"whole selected callee effects "+name+"/"+target);calls++;
    }
    env.set(q.dst,q.ty);
   }
   const term=row.lines.at(-1),args=M.termNames(term);
   need(args.every(n=>env.has(n)),"complete selected terminator uses");
   if(term.startsWith("  ret(")){need(M.equal(args.map(n=>env.get(n)),sig[1]),"complete selected return ABI");continue;}
   const jumps=[...term.matchAll(/(\w+)\(([^()]*)\)/g)].map(m=>[m[1],m[2]?m[2].split(","):[]]);
   if(term.startsWith("  branch ")){const c=term.trim().split(/\s+/)[1];need(env.get(c)==="bool"&&jumps.length===2,"complete selected boolean branch");}
   else need(term.startsWith("  jump ")&&jumps.length===1,"complete selected single jump");
   for(const [dest,values]of jumps){need(B.has(dest)&&M.equal(values.map(n=>env.get(n)),B.get(dest).params.map(x=>x[1])),"complete selected edge ABI "+name+"/"+dest);edges++;}
  }
  out.push({name,blocks:fn.rows.length,assignments,calls,edges,max_block_parameters:maxBlockParameters,complete_entry_return_edges_calls_and_effects_checked:true});
 }
 return out;
}
