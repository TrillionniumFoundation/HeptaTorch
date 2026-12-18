function(definitions,tracked=[]){
const parsed={},coverage={blocks:new Set(),edges:new Set(),calls:new Set()},wanted=new Set(tracked);
function parse(name){if(parsed[name])return parsed[name];const text=definitions[name];if(!text)throw Error("missing source "+name);const header=text.match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\([^)]*\) entry\((\w+)\)/);if(!header)throw Error("header "+name);const parameters=s=>s?s.split(",").map(x=>x.split(":")):[];const blocks={};let current=null;
for(const line of text.split("\n")){let m=line.match(/^block (\w+)\(([^)]*)\)$/);if(m){current={params:parameters(m[2]),lines:[]};blocks[m[1]]=current;}else if(line.startsWith("  "))current.lines.push(line);}
for(const block of Object.values(blocks))block.decoded=block.lines.map(line=>({assignment:line.match(/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/),store:line.match(/^  _ = buffer\.(store|fill_range|copy_range)\(([^)]*)\)$/),branch:line.match(/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/),jump:line.match(/^  jump (\w+)\(([^)]*)\)$/),ret:line.match(/^  ret\(([^)]*)\)$/)}));
for(const block of Object.values(blocks))for(const row of block.decoded){
 if(row.assignment)row.assignment.args=row.assignment[4]?row.assignment[4].split(","):[];
 if(row.store)row.store.args=row.store[2].split(",");
 if(row.branch){row.branch.yesArgs=row.branch[3]?row.branch[3].split(","):[];row.branch.noArgs=row.branch[5]?row.branch[5].split(","):[];}
 if(row.jump)row.jump.args=row.jump[2]?row.jump[2].split(","):[];
 if(row.ret)row.ret.args=row.ret[1]?row.ret[1].split(","):[];
}
return parsed[name]={params:parameters(header[2]),entry:header[4],blocks};}
const widths=Object.create(null),width=t=>widths[t]??(widths[t]=/size$/.test(t)?64:Number(t.slice(1))),wrap=(v,t)=>t==="bool"?!!v:t[0]==="i"?BigInt.asIntN(width(t),v):BigInt.asUintN(width(t),v);
let steps=0,limit=10000000;
const compiled=Object.create(null),compiledSources=Object.create(null);
function compile(name){
 const p=parse(name),q=x=>JSON.stringify(x),v=x=>"v_"+x,out=[];
 const tick='if(++steps>limit)throw Error('+q("model instruction limit "+name)+');';
 const norm=(expression,type)=>type==="bool"?"!!("+expression+")":(/^[iu](8|16|32|64|size)$/.test(type)?'BigInt.as'+(type[0]==="i"?"IntN":"UintN")+'('+width(type)+',('+expression+'))':'wrap(('+expression+'),'+q(type)+')');
 const formArgs=(names,env)=>names.map(x=>env.has(x)?v(x):'(()=>{throw Error('+q("undefined "+name+" "+x)+')})()');
 out.push('function(args,depth){let label='+q(p.entry)+',values=args;while(true){switch(label){');
 for(const [label,block] of Object.entries(p.blocks)){
  const env=new Set(block.params.map(x=>x[0]));
  out.push('case '+q(label)+':{if(values.length!=='+block.params.length+')throw Error('+q("block args "+name+"."+label)+');');
  block.params.forEach((row,i)=>out.push('const '+v(row[0])+'=values['+i+'];'));
  if(wanted.has(name))out.push('coverage.blocks.add('+q(name+"."+label)+');');
  let transfer=false;
  for(let index=0;index<block.lines.length;index++){
   const row=block.decoded[index],line=block.lines[index];out.push(tick);let m=row.assignment;
   if(m){
    const [,variable,type,op,parameters,encoded]=m,a=formArgs(m.args,env);let expression;
    if(op==="const"){const n=(encoded||"").match(/^\{"value":(-?\d+)\}$/);if(!n)expression='(()=>{throw Error("const")})()';else{const value=wrap(BigInt(n[1]),type);expression=typeof value==="boolean"?String(value):String(value)+"n";}}
    else if(op==="call"){const callee=JSON.parse(encoded).function;if(wanted.has(name))out.push('coverage.calls.add('+q(name+"."+label+":"+index+":"+callee)+');');expression='run('+q(callee)+',['+a.join(",")+'],depth+1)';}
    else if(op.startsWith("compare.")){const token={eq:"===",ne:"!==",lt:"<",le:"<=",gt:">",ge:">="}[op.slice(8)];expression=token?'('+a[0]+token+a[1]+')':'(()=>{throw Error('+q(op)+')})()';}
    else if(op==="select")expression='('+a[0]+'?'+a[1]+':'+a[2]+')';
    else if(op==="bool.and")expression='('+a[0]+'&&'+a[1]+')';
    else if(op==="bool.or")expression='('+a[0]+'||'+a[1]+')';
    else if(op==="bool.not")expression='!'+a[0];
    else if(["bit.or","bit.and","bit.xor"].includes(op))expression='('+a[0]+({"bit.or":"|","bit.and":"&","bit.xor":"^"}[op])+a[1]+')';
    else if(op==="int.cast")expression=a[0];
    else if(op==="int.add.wrap")expression='('+a[0]+'+'+a[1]+')';
    else if(op==="int.sub.wrap")expression='('+a[0]+'-'+a[1]+')';
    else if(op==="int.mul.wrap"||op==="int.mul.checked"){expression='('+a[0]+'*'+a[1]+')';if(op.endsWith("checked")){const tmp="tmp_"+index;out.push('const '+tmp+'='+expression+';if('+tmp+'<0n||'+tmp+'>='+String(1n<<BigInt(width(type)))+'n)throw Error("mul overflow");');expression=tmp;}}
    else if(op==="int.div.checked"||op==="int.rem.checked"){out.push('if('+a[1]+'===0n)throw Error("division zero");');expression='('+a[0]+(op.startsWith("int.div")?"/":"%")+a[1]+')';}
    else if(op==="int.shl.checked"||op==="int.shr.checked"){out.push('if('+a[1]+'<0n||'+a[1]+'>='+width(type)+'n)throw Error("shift");');expression='('+a[0]+(op.startsWith("int.shl")?"<<":">>")+a[1]+')';}
    else if(op==="buffer.len")expression='BigInt('+a[0]+'.length)';
    else if(op==="buffer.load"){const at="at_"+index;out.push('const '+at+'=Number('+a[1]+');if('+at+'<0||'+at+'>='+a[0]+'.length)throw Error('+q("buffer load "+name+" ")+'+'+at+'+"/"+'+a[0]+'.length);');expression='BigInt('+a[0]+'['+at+'])';}
    else expression='(()=>{throw Error('+q("unsupported operation "+name+" "+op)+')})()';
    out.push('const '+v(variable)+'='+(op==="const"?expression:norm(expression,type))+';');env.add(variable);continue;
   }
   m=row.store;
   if(m){
    const a=m.args.map(x=>env.has(x)?v(x):"undefined"),at="at_"+index,n="n_"+index,to="to_"+index,src="from_"+index;
    if(m[1]==="store")out.push('const '+at+'=Number('+a[1]+');if('+at+'<0||'+at+'>='+a[0]+'.length)throw Error("store bounds");'+a[0]+'['+at+']=Number('+a[2]+');');
    else if(m[1]==="fill_range")out.push('const '+at+'=Number('+a[1]+'),'+n+'=Number('+a[2]+');if('+at+'<0||'+n+'<0||'+at+'+'+n+'>'+a[0]+'.length)throw Error("fill bounds");'+a[0]+'.fill(Number('+a[3]+'),'+at+','+at+'+'+n+');');
    else out.push('const '+to+'=Number('+a[2]+'),'+src+'=Number('+a[3]+'),'+n+'=Number('+a[4]+');if(!['+to+','+src+','+n+'].every(Number.isSafeInteger)||'+to+'<0||'+src+'<0||'+n+'<0||'+to+'+'+n+'>'+a[0]+'.length||'+src+'+'+n+'>'+a[1]+'.length)throw Error("copy bounds");'+a[0]+'.set('+a[1]+'.slice('+src+','+src+'+'+n+'),'+to+');');
    continue;
   }
   m=row.branch;
   if(m){
    const cond=env.has(m[1])?v(m[1]):"undefined",yes=m.yesArgs.map(x=>env.has(x)?v(x):"undefined"),no=m.noArgs.map(x=>env.has(x)?v(x):"undefined");
    if(wanted.has(name))out.push('coverage.edges.add('+q(name+"."+label+">")+'+('+cond+'?'+q(m[2])+':'+q(m[4])+'));');
    out.push('values='+cond+'?['+yes.join(",")+']:['+no.join(",")+'];label='+cond+'?'+q(m[2])+':'+q(m[4])+';continue;');transfer=true;break;
   }
   m=row.jump;
   if(m){
    if(wanted.has(name))out.push('coverage.edges.add('+q(name+"."+label+">"+m[1])+');');
    out.push('values=['+m.args.map(x=>env.has(x)?v(x):"undefined").join(",")+'];label='+q(m[1])+';continue;');transfer=true;break;
   }
   m=row.ret;
   if(m){const values=m.args.map(x=>env.has(x)?v(x):"undefined");out.push('return '+(values.length===1?values[0]:'['+values.join(",")+']')+';');transfer=true;break;}
   out.push('throw Error('+q("instruction "+name+" "+line)+');');
  }
  if(!transfer)out.push('throw Error('+q("fell through "+name+"."+label)+');');
  out.push('}');
 }
 out.push('default:throw Error('+q("block args "+name+".")+'+label);}}}');
 const code=out.join("\n");compiledSources[name]=code;return eval("("+code+")");
}
const auditSupportNames=new Set(["rng_error","rng_seed","rng_restore","rng_twist","rng_refresh","rng_next","rng_next64","rng_unit32","rng_unit64","round_f16","round_bf16","cg_putw"]),auditHelpers=new Set(["getw","putw","get4","put4"]),auditStack=[];let auditSequence=0;
function run(name,args,depth=0){
 if(depth>200)throw Error("call depth");
 const support=auditSupportNames.has(name),helper=auditStack.length>0&&auditHelpers.has(name);
 if(support||helper){
  const row={sequence:++auditSequence,name,depth,kind:support?"external-support":"private-memory-helper",
    support_stack:[...auditStack],arguments:args.map(value=>typeof value==="bigint"?{integer:String(value)}:value instanceof Uint8Array?{buffer_bytes:value.length}:typeof value)};
  if(helper){row.offset=String(args[1]);row.tagged=args[1]>=9223372036854775808n;}
  coverage.calls.add("NATIVE_SUPPORT_BINDING_AUDIT:"+JSON.stringify(row));
 }
 if(support)auditStack.push(name);
 try{const fn=compiled[name]||(compiled[name]=compile(name));return fn(args,depth);}
 finally{if(support)auditStack.pop();}
}
return{run(name,args,cap=10000000){steps=0;limit=cap;return run(name,args);},coverage,parse,get steps(){return steps;}};
}