function emitPortablePublic32(whole2877,portableWhole,portableSuffix,argumentFragment,identity) {
 "use strict";
 const need=(x,m)=>{if(!x)throw Error("portable public32: "+m);};
 const eq=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 need(eq(identity(whole2877),{bytes:9367458,sha256:"fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab"}),"whole fixed2877");
 need(eq(identity(portableWhole),{bytes:9460172,sha256:"4954846258e1717b9d7a629b7907c18ecbba970dea27ea424a1482cd0e0deb43"}),"whole frozen portable2898");
 need(portableWhole===whole2877+portableSuffix&&eq(identity(portableSuffix),{bytes:92714,sha256:"2a9350cffa7f53b8cd001e3c7fbe7094dfda8b787e5a02cbd55523be3b90238e"}),"whole exact portable append inverse");
 need(eq(identity(argumentFragment),{bytes:53364,sha256:"43e74e7e3789c451aa861245348c194c0c629bb01dafb28e4bb9ffa4e76dbdef"}),"whole published argument fragment");
 function functions(raw){const out={};for(const m of raw.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n/gm)){need(!out[m[1]],"unique whole function "+m[1]);out[m[1]]=m[0];}return out;}
 const old=functions(whole2877),parent=functions(portableWhole),argument=functions(argumentFragment);
 need(Object.keys(old).length===2877&&Object.keys(parent).length===2898&&Object.keys(argument).length===11,"fixed full function censuses");
 const PREFIX="scoped3204_rankn_public_v1_",FORWARD="scoped3204_rankn_forward_v1_";
 const args=(...names)=>names.map(n=>[n,["s","o"].includes(n)?"mutbuf":n==="r"?"readbuf":"u64"]);
 class F {
  constructor(suffix,arguments_){this.name=PREFIX+suffix;this.arguments=arguments_;this.lines=[];this.labels=new Map();this.edges=[];this.count=0;this.start=this.block("start",arguments_);}
  block(label,arguments_){need(!this.labels.has(label),"unique block");const values=arguments_.map(([n])=>label+"_"+n);need(values.length<=16&&new Set(values).size===values.length,"bounded block");this.labels.set(label,values.length);this.lines.push("block "+label+"("+values.map((n,i)=>n+":"+arguments_[i][1]).join(",")+")");return values;}
  emit(kind,op,values=[],attrs){const n="v"+(++this.count);this.lines.push("  "+n+":"+kind+" = "+op+"("+values.join(",")+")"+(attrs===undefined?"":" "+JSON.stringify(attrs)));return n;}
  const(n){return this.emit("u64","const",[],{value:n});}
  call(n,...a){return this.emit("u64","call",a,{function:n});}
  own(n,...a){return this.call(PREFIX+n,...a);}
  op(n,...a){return this.emit(n.startsWith("compare.")||n.startsWith("bool.")?"bool":"u64",n,a);}
  choose(c,a,b){return this.emit("u64","select",[c,a,b]);}
  at(p,k){return k===0?p:this.op("int.add.wrap",p,this.const(k));}
  load(s,p,k=0){return this.call("getw",s,this.at(p,k));}
  branch(c,l,la,r,ra){this.edges.push([l,la.length],[r,ra.length]);this.lines.push("  branch "+c+" "+l+"("+la.join(",")+") "+r+"("+ra.join(",")+")");}
  jump(l,a=[]){this.edges.push([l,a.length]);this.lines.push("  jump "+l+"("+a.join(",")+")");}
  ret(v){this.lines.push("  ret("+v+")");}
  done(){for(const[l,n]of this.edges)need(this.labels.get(l)===n,"whole edge arity");return"fn "+this.name+"("+this.start.map((n,i)=>n+":"+this.arguments[i][1]).join(",")+") -> (u64) effects(read,write,trap) entry(start)\n"+this.lines.join("\n")+"\nend\n";}
 }
 const result=(f,label,value)=>{f.block(label,[]);f.ret(f.const(value));};
 const error=(f,label,value)=>{const[s]=f.block(label,args("s"));f.ret(f.call("terror",s,f.const(value)));};
 const all=(f,...v)=>v.slice(1).reduce((a,b)=>f.op("bool.and",a,b),v[0]);

 const added={},replacements={},ledgers=[];
 function transform(label,original,changes) {
  let raw=original;const edits=[];
  for(const[before,after]of changes){
   need(before.length>0&&before!==after&&!raw.includes(after),"unique inverse image "+label);
   const positions=[];for(let at=raw.indexOf(before);at>=0;at=raw.indexOf(before,at+before.length))positions.push(at);
   need(positions.length>0,"entire exact edit "+label);
   const input=identity(raw);raw=raw.split(before).join(after);
   const afterPositions=[];for(let at=raw.indexOf(after);at>=0;at=raw.indexOf(after,at+after.length))afterPositions.push(at);
   need(afterPositions.length===positions.length,"whole inverse multiplicity "+label);
   edits.push({before,after,count:positions.length,positions_before:positions,positions_after:afterPositions,input,output:identity(raw)});
  }
  let inverse=raw,coordinate=raw;
  for(const e of [...edits].reverse()){
   inverse=inverse.split(e.after).join(e.before);
   for(const at of [...e.positions_after].reverse()){need(coordinate.slice(at,at+e.after.length)===e.after,"exact coordinate inverse "+label);coordinate=coordinate.slice(0,at)+e.before+coordinate.slice(at+e.after.length);}
  }
  need(inverse===original&&coordinate===original,"both complete inverse streams "+label);
  const ledger={label,complete_original:original,complete_derived:raw,original:identity(original),derived:identity(raw),edits,whole_global_inverse:true,whole_coordinate_inverse:true};
  ledgers.push(ledger);return raw;
 }
 const add=f=>{need(!added[f.name]&&!parent[f.name],"fresh complete helper");added[f.name]=f.done();};
 const finishReplacement=(name,f)=>{f.name=name;const body=f.done();replacements[name]=transform("whole original replacement "+name,old[name],[[old[name],body]]);};
 function derived(name,suffix,changes){
  const target=PREFIX+suffix;need(!parent[target]&&!added[target],"fresh whole derived helper");
  added[target]=transform(name+" -> "+target,old[name],[["fn "+name+"(","fn "+target+"("],...changes]);return target;
 }
 let f,s,node,a,b,raw,peer,opcode,pos;
 f=new F("readonly_reject",args("s","status"));f.ret(f.const(0));add(f);
 derived("resolve_handle","readonly_resolve",[['"function":"terror"','"function":"'+PREFIX+'readonly_reject"']]);
 derived("rankn_previous_public_node","readonly_public",[['"function":"resolve_handle"','"function":"'+PREFIX+'readonly_resolve"'],['"function":"terror"','"function":"'+PREFIX+'readonly_reject"']]);
 f=new F("input",args("s","node"));[s,node]=f.start;
 let zero=f.const(0),ok=all(f,f.op("compare.eq",f.load(s,zero),zero),f.op("compare.gt",node,zero),f.op("compare.lt",node,f.load(s,f.const(8))));
 f.branch(ok,"plain",[s,node],"no",[]);
 [s,node]=f.block("plain",args("s","node"));f.ret(f.call("ranknmmad3128_plain",s,node));result(f,"no",0);add(f);
 f=new F("pair_nodes",args("s","a","b"));[s,a,b]=f.start;
 let ia=f.own("input",s,a);f.branch(f.op("compare.eq",ia,f.const(1)),"right",[s,a,b],"no",[]);
 [s,a,b]=f.block("right",args("s","a","b"));let ib=f.own("input",s,b);f.branch(f.op("compare.eq",ib,f.const(1)),"inspect",[s,a,b],"no",[]);
 [s,a,b]=f.block("inspect",args("s","a","b"));let pa=f.call("dptr",s,a),pb=f.call("dptr",s,b),da=f.load(s,pa,576),db=f.load(s,pb,576),ra=f.load(s,pa),rb=f.load(s,pb);
 ok=all(f,f.op("compare.eq",da,db),f.op("compare.eq",f.call(FORWARD+"dtype",da),f.const(1)),f.op("bool.or",f.op("compare.gt",ra,f.const(4)),f.op("compare.gt",rb,f.const(4))));
 f.ret(f.choose(ok,f.const(1),f.const(0)));result(f,"no",0);add(f);
 f=new F("pair_handles",args("s","a","b"));[s,a,b]=f.start;
 let an=f.own("readonly_public",s,a);f.branch(f.op("compare.gt",an,f.const(0)),"right",[s,an,b],"no",[]);
 [s,a,b]=f.block("right",args("s","a","b"));let bn=f.own("readonly_public",s,b);f.ret(f.own("pair_nodes",s,a,bn));result(f,"no",0);add(f);
 const argAlias="scoped3204_previous_command_argument";
 need(argument[argAlias]===old.command_argument.replace("fn command_argument(","fn "+argAlias+"("),"whole published fallback equals original2877");
 added[argAlias]=transform("published whole argument fallback",old.command_argument,[["fn command_argument(","fn "+argAlias+"("]]);
 replacements.command_argument=transform("published argument wrapper plain no-grad narrowing",argument.command_argument,[['"function":"ranknmmad3128_input"','"function":"ranknmmad3128_plain"']]);
 ledgers.push({label:"whole original command_argument fallback/exact wrapper integration",complete_original:old.command_argument,complete_derived:replacements.command_argument,original:identity(old.command_argument),derived:identity(replacements.command_argument),edits:[{before:old.command_argument,after:replacements.command_argument,count:1,positions_before:[0],positions_after:[0],input:identity(old.command_argument),output:identity(replacements.command_argument)}],whole_global_inverse:true,whole_coordinate_inverse:true});
 f=new F("argument_pair",args("s","opcode","position","handle","peer"));[s,opcode,pos,raw,peer]=f.start;
 ok=all(f,f.op("compare.eq",opcode,f.const(32)),f.op("compare.ge",pos,f.const(1)),f.op("compare.le",pos,f.const(2)));
 f.branch(ok,"select",[s,opcode,pos,raw,peer],"previous",[s,opcode,pos,raw]);
 [s,opcode,pos,raw,peer]=f.block("select",args("s","opcode","position","handle","peer"));
 let chosen=f.own("pair_handles",s,raw,peer);f.branch(f.op("compare.eq",chosen,f.const(1)),"resolve",[s,opcode,pos,raw],"previous",[s,opcode,pos,raw]);
 [s,opcode,pos,raw]=f.block("resolve",args("s","opcode","position","handle"));node=f.call("rankn_previous_public_node",s,raw);
 f.branch(f.op("compare.gt",node,f.const(0)),"rank",[s,opcode,pos,raw,node],"zero",[]);
 [s,opcode,pos,raw,node]=f.block("rank",args("s","opcode","position","handle","node"));
 let rank=f.load(s,f.call("dptr",s,node));f.branch(f.op("compare.gt",rank,f.const(4)),"high",[s,opcode,pos,raw],"low",[node]);
 [s,opcode,pos,raw]=f.block("high",args("s","opcode","position","handle"));f.ret(f.call("command_argument",s,opcode,pos,raw));
 [node]=f.block("low",args("node"));f.ret(node);
 [s,opcode,pos,raw]=f.block("previous",args("s","opcode","position","handle"));f.ret(f.call(argAlias,s,opcode,pos,raw));
 result(f,"zero",0);add(f);
 const previousMatmul=derived("matmul","previous_matmul",[]);
 f=new F("matmul",args("s","a","b"));[s,a,b]=f.start;
 chosen=f.own("pair_nodes",s,a,b);f.branch(f.op("compare.eq",chosen,f.const(1)),"selected",[s,a,b],"previous",[s,a,b]);
 [s,a,b]=f.block("selected",args("s","a","b"));f.ret(f.call(FORWARD+"tensor",s,a,b));
 [s,a,b]=f.block("previous",args("s","a","b"));f.ret(f.call(previousMatmul,s,a,b));finishReplacement("matmul",f);
 f=new F("command_publish",args("s","node","opcode"));[s,node,opcode]=f.start;
 f.branch(f.op("compare.eq",opcode,f.const(32)),"inspect",[s,node,opcode],"previous",[s,node]);
 [s,node,opcode]=f.block("inspect",args("s","node","opcode"));let inp=f.own("input",s,node);f.branch(f.op("compare.eq",inp,f.const(1)),"rank",[s,node,opcode],"previous",[s,node]);
 [s,node,opcode]=f.block("rank",args("s","node","opcode"));rank=f.load(s,f.call("dptr",s,node));f.branch(f.op("compare.gt",rank,f.const(4)),"selected",[s,node,opcode],"previous",[s,node]);
 [s,node,opcode]=f.block("selected",args("s","node","opcode"));f.ret(f.call(FORWARD+"publish",s,node,opcode));
 [s,node]=f.block("previous",args("s","node"));f.ret(f.call("publish_tensor",s,node));add(f);
 const commandChanges=[
 ['v66:u64 = call(v47,v51,v65,v58) {"function":"command_argument"}','v66:u64 = call(v47,v51,v65,v58,v61) {"function":"'+PREFIX+'argument_pair"}'],
 ['v68:u64 = call(v47,v51,v67,v61) {"function":"command_argument"}','v68:u64 = call(v47,v51,v67,v61,v58) {"function":"'+PREFIX+'argument_pair"}'],
 ['v1940:u64 = call(v1916,v1924) {"function":"publish_tensor"}','v1940:u64 = call(v1916,v1924,v1920) {"function":"'+PREFIX+'command_publish"}']
 ];
 replacements.softmin_protocol_previous_command=transform("complete original legacy command three callsite integration",old.softmin_protocol_previous_command,commandChanges);
 const globals=Object.keys(replacements),wholeStages=[];let whole=portableWhole;
 for(const name of globals){need(whole.split(old[name]).length===2,"whole unique original function "+name);const before=identity(whole),at=whole.indexOf(old[name]);whole=whole.replace(old[name],replacements[name]);wholeStages.push({name,at,before,after:identity(whole)});}
 const suffix=Object.values(added).join("");const beforeAppend=whole;whole+=suffix;
 const definitions=functions(whole);const programHeader="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";need(whole.startsWith(programHeader),"exact original HIA program header");let wholeCursor=programHeader.length;for(const[name,body]of Object.entries(definitions)){need(whole.slice(wholeCursor,wholeCursor+body.length)===body,"entire source consumed without top-level gaps before "+name);wholeCursor+=body.length;}need(wholeCursor===whole.length,"entire source consumed through final byte");need(Object.keys(definitions).length===2898+Object.keys(added).length,"full consumer census");
 let restored=whole.slice(0,whole.length-suffix.length);need(whole.endsWith(suffix),"whole append inverse");
 for(const name of [...globals].reverse()){need(restored.split(replacements[name]).length===2,"whole inverse unique changed function");restored=restored.replace(replacements[name],old[name]);}
 need(restored===portableWhole&&restored.slice(0,-portableSuffix.length)===whole2877,"both whole aggregate inverses");
 for(const[n,bdy]of Object.entries(parent))if(!globals.includes(n))need(definitions[n]===bdy,"all other complete prior functions unchanged "+n);
 const validators=Object.keys(argument).filter(n=>n.startsWith("ranknmmad3128_"));need(validators.length===9&&validators.every(n=>definitions[n]===argument[n]),"all nine complete published validator bodies unchanged");
 const mutationFreeRoots=[PREFIX+"readonly_resolve",PREFIX+"readonly_public",PREFIX+"input",PREFIX+"pair_nodes",PREFIX+"pair_handles"];
 const closure=new Set(),queue=[...mutationFreeRoots],calls={};
 for(let i=0;i<queue.length;i++){const n=queue[i];if(closure.has(n))continue;closure.add(n);need(definitions[n],"resolved selector closure "+n);const body=definitions[n];need(!/buffer\.(store|fill_range|copy_range)\(/.test(body),"no selector buffer writes "+n);const names=[...body.matchAll(/"function":"([^"]+)"/g)].map(m=>m[1]);need(!names.includes("terror")&&!names.includes("putw")&&!names.includes("so_uput"),"no selector state write helper "+n);calls[n]=[...new Set(names)];queue.push(...calls[n]);}
 return{schema:"heptatorch.scoped-main3204-typed2877.portable-public32-emission.v1",status:"SOURCE_INTEGRATION_DRAFT_PRODUCTION_HOLD",prefix:PREFIX,whole,suffix,added,replacements,ledgers,original:identity(whole2877),parent:identity(portableWhole),source:identity(whole),suffix_identity:identity(suffix),functions:Object.keys(definitions).length,whole_stages:wholeStages,whole_before_append:identity(beforeAppend),complete_changed_globals:globals,unchanged_parent_functions:Object.keys(parent).length-globals.length,shared_nine_validators_unchanged:true,whole_parent_inverse:true,whole2877_inverse:true,selector_readonly:{roots:mutationFreeRoots,complete_closure:[...closure].sort(),complete_calls:calls,no_buffer_writes:true,no_error_writes:true,unknown_callees:false},protocol_integration:{argument_callsites:2,publish_callsites:1,opcode:32,selected:"both strict plain F32/F64 same dtype; rank1..64; at least one rank>4; all original Owner geometry and public validation",calculation:FORWARD+"tensor",transaction:"whole original entry/finish_command/clone/retry/discard",cache80:"whole original ua2019_entry.b62 clears cache; standalone run wrapper unused",fallback:"unselected pair calls whole original command_argument; matmul falls to whole original body; all unselected publication original"},qualification:{fixed_source2877:true,current3204:false,public_source_execution:false,native:false,production:"HOLD"}};
}