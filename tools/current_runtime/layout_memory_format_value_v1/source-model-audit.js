
(function(target){
"use strict";
const hashes=(function(){function utf8Bytes(s){const out=[];for(const c of s){const n=c.codePointAt(0);if(n<128)out.push(n);else if(n<2048)out.push(192|(n>>>6),128|(n&63));else if(n<65536)out.push(224|(n>>>12),128|((n>>>6)&63),128|(n&63));else out.push(240|(n>>>18),128|((n>>>12)&63),128|((n>>>6)&63),128|(n&63));}return out;}
function sha256(s){const a=utf8Bytes(s),n=a.length,K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2],H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];a.push(128);while(a.length%64!==56)a.push(0);let bit=BigInt(n)*8n;for(let i=7;i>=0;i--)a.push(Number((bit>>BigInt(i*8))&255n));const ro=(x,k)=>(x>>>k)|(x<<(32-k)),w=new Array(64);for(let o=0;o<a.length;o+=64){for(let i=0;i<16;i++)w[i]=((a[o+i*4]<<24)|(a[o+i*4+1]<<16)|(a[o+i*4+2]<<8)|a[o+i*4+3])|0;for(let i=16;i<64;i++){const x=w[i-15],y=w[i-2];w[i]=(w[i-16]+(ro(x,7)^ro(x,18)^(x>>>3))+w[i-7]+(ro(y,17)^ro(y,19)^(y>>>10)))|0;}let[a0,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(ro(e,6)^ro(e,11)^ro(e,25))+((e&f)^((~e)&g))+K[i]+w[i])|0,t2=((ro(a0,2)^ro(a0,13)^ro(a0,22))+((a0&b)^(a0&c)^(b&c)))|0;h=g;g=f;f=e;e=(d+t1)|0;d=c;c=b;b=a0;a0=(t1+t2)|0;}const vs=[a0,b,c,d,e,f,g,h];for(let i=0;i<8;i++)H[i]=(H[i]+vs[i])|0;}return H.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");}
function identity(s){return{bytes:utf8Bytes(s).length,sha256:sha256(s)};}
function changed(original,edits){let body=original;const positions=[];for(const row of edits){const [a,b,count]=Array.isArray(row)?row:[row.before,row.after,row.count];if(typeof a!=="string"||typeof b!=="string"||!Number.isInteger(count)||count<=0||a===b||body.split(a).length-1!==count)throw Error("edit count "+JSON.stringify(row));let cursor=0;for(let i=0;i<count;i++){const at=body.indexOf(a,cursor);body=body.slice(0,at)+b+body.slice(at+a.length);positions.push([at,a,b]);cursor=at+b.length;}}let inv=body;for(const[at,a,b]of positions.slice().reverse()){if(inv.slice(at,at+b.length)!==b)throw Error("inverse offset");inv=inv.slice(0,at)+a+inv.slice(at+b.length);}if(inv!==original)throw Error("whole inverse");return{body,positions};}
function jsonAssignment(src,name){const re=new RegExp("^"+name+"\\s*=\\s*","m");const m=re.exec(src);if(!m)throw Error("no assignment "+name);let at=m.index+m[0].length,start=at,depth=0,q=false,esc=false;for(;at<src.length;at++){const c=src[at];if(q){if(esc)esc=false;else if(c==="\\")esc=true;else if(c==='"')q=false;continue;}if(c==='"')q=true;else if(c==="["||c==="{")depth++;else if(c==="]"||c==="}"){depth--;if(depth===0)return JSON.parse(src.slice(start,at+1));}else if(depth===0&&c==="\n")return JSON.parse(src.slice(start,at));}throw Error("unclosed JSON "+name);}
return{utf8Bytes,sha256,identity,changed,jsonAssignment};})();
const engine=(function(){
const U64=(1n<<64n)-1n;
function need(ok,reason){if(!ok)throw Error(reason);}
function names(s){return s?s.split(","):[];}
function parameters(s){return names(s).map(x=>{const m=x.match(/^(\w+):(u64|bool)$/);need(m,"parameter "+x);return [m[1],m[2]];});}
function parse(source){
 need(typeof source==="string","whole source string");const matches=[...source.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)];need(matches.length,"whole functions");
 const prefix=source.slice(0,matches[0].index);need(prefix+matches.map(m=>m[0]).join("")===source,"whole bytes through EOF");const functions={};
 for(const m of matches){const body=m[0],lines=body.trimEnd().split("\n"),d=lines[0].match(/^fn (\w+)\(([^)]*)\) -> \(u64\) effects\(trap\) entry\((\w+)\)$/);need(d&&!functions[d[1]],"whole declaration");const f={name:d[1],parameters:parameters(d[2]),entry:d[3],blocks:{},body};functions[f.name]=f;let b=null;
 for(const line of lines.slice(1,-1)){
 let x=line.match(/^block (\w+)\(([^)]*)\)$/);if(x){need(!f.blocks[x[1]],"unique block");b={name:x[1],parameters:parameters(x[2]),instructions:[],terminator:null};f.blocks[b.name]=b;continue;}
 x=line.match(/^  (\w+):(u64|bool) = ([a-z.]+)\(([^)]*)\)(?: (\{.*\}))?$/);if(x){need(b&&!b.terminator,"instruction before terminator");const i={result:x[1],kind:x[2],operation:x[3],arguments:names(x[4])};if(i.operation==="const"){const k=(x[5]||"").match(/^\{"value":([0-9]+)\}$/);need(k,"constant attributes");i.literal=BigInt(k[1]);}else if(i.operation==="call"){const k=(x[5]||"").match(/^\{"function":"(\w+)"\}$/);need(k,"call attributes");i.target=k[1];}else need(!x[5],"extra attributes");b.instructions.push(i);continue;}
 x=line.match(/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);if(x){need(b&&!b.terminator,"branch terminator");b.terminator={operation:"branch",condition:x[1],arms:[{target:x[2],arguments:names(x[3])},{target:x[4],arguments:names(x[5])}]};continue;}
 x=line.match(/^  jump (\w+)\(([^)]*)\)$/);if(x){need(b&&!b.terminator,"jump terminator");b.terminator={operation:"jump",arms:[{target:x[1],arguments:names(x[2])}]};continue;}
 x=line.match(/^  ret\((\w+)\)$/);need(x&&b&&!b.terminator,"complete return "+line);b.terminator={operation:"ret",value:x[1],arms:[]};
 }}
 const facts={functions:Object.keys(functions).length,blocks:0,instructions:0,calls:0,edges:0,max_parameters:0,max_ssa:0,max_blocks:0};
 function acyclic(graph,roots){const active=new Set(),done=new Set();function visit(n){need(Object.hasOwn(graph,n)&&!active.has(n),"acyclic graph "+n);if(done.has(n))return;active.add(n);for(const c of graph[n])visit(c);active.delete(n);done.add(n);}for(const r of roots)visit(r);return done;}
 for(const f of Object.values(functions)){
 need(f.blocks[f.entry]&&JSON.stringify(f.blocks[f.entry].parameters)===JSON.stringify(f.parameters),"entry signature");const assigned=new Set(),calls=new Set();let count=0;
 for(const b of Object.values(f.blocks)){need(b.terminator,"complete block");const scope={};for(const [n,k]of b.parameters){need(!assigned.has(n),"unique SSA parameter "+f.name+"/"+n);assigned.add(n);scope[n]=k;}function kind(n){need(Object.hasOwn(scope,n),"local definition "+f.name+"/"+b.name+"/"+n);return scope[n];}
 for(const i of b.instructions){need(!assigned.has(i.result),"unique SSA result");const a=i.arguments.map(kind),out=i.kind,op=i.operation;
 if(op==="const")need(out==="u64"&&!a.length&&i.literal>=0n&&i.literal<=U64,"u64 literal");
 else if(op==="call"){const target=functions[i.target];need(target&&out==="u64"&&JSON.stringify(a)===JSON.stringify(target.parameters.map(x=>x[1])),"typed call "+i.target);calls.add(i.target);facts.calls++;}
 else if(op==="select")need(a.length===3&&a[0]==="bool"&&a[1]===a[2]&&a[1]===out,"select types");
 else if(op.startsWith("compare."))need(["compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge"].includes(op)&&out==="bool"&&JSON.stringify(a)==='["u64","u64"]',"compare types");
 else if(op.startsWith("bool."))need(["bool.and","bool.or"].includes(op)&&out==="bool"&&JSON.stringify(a)==='["bool","bool"]',"bool types");
 else need(["bit.and","bit.or","int.mul.wrap","int.sub.wrap","int.shr.checked","int.shl.checked"].includes(op)&&out==="u64"&&JSON.stringify(a)==='["u64","u64"]',"integer types");
 assigned.add(i.result);scope[i.result]=out;count++;}
 const t=b.terminator;if(t.operation==="ret")need(kind(t.value)==="u64","return type");if(t.operation==="branch")need(kind(t.condition)==="bool","branch condition");for(const arm of t.arms){need(f.blocks[arm.target]&&JSON.stringify(arm.arguments.map(kind))===JSON.stringify(f.blocks[arm.target].parameters.map(x=>x[1])),"edge signature");facts.edges++;}facts.max_parameters=Math.max(facts.max_parameters,b.parameters.length);
 }
 facts.blocks+=Object.keys(f.blocks).length;facts.instructions+=count;facts.max_ssa=Math.max(facts.max_ssa,assigned.size-1);facts.max_blocks=Math.max(facts.max_blocks,Object.keys(f.blocks).length);f.calls=[...calls].sort();
 const graph=Object.fromEntries(Object.values(f.blocks).map(b=>[b.name,b.terminator.arms.map(a=>a.target)]));need(acyclic(graph,[f.entry]).size===Object.keys(f.blocks).length,"every block reachable");
 }
 acyclic(Object.fromEntries(Object.values(functions).map(f=>[f.name,f.calls])),Object.keys(functions));need(facts.max_parameters<=16&&facts.max_ssa<=2047&&facts.max_blocks<=256,"actual compiler limits");return {prefix,functions,facts};
}
class Model{
 constructor(functions){this.functions=functions;this.blocks=new Set();this.edges=new Set();this.shifts={};this.calls=0;}
 call(name,args){const f=this.functions[name];need(f&&args.length===f.parameters.length,"model call");this.calls++;let label=f.entry;for(;;){const b=f.blocks[label],scope={};need(args.length===b.parameters.length,"model block args");b.parameters.forEach(([n],j)=>scope[n]=args[j]);this.blocks.add(name+"/"+label);
 for(const i of b.instructions){const a=i.arguments.map(n=>scope[n]);let v;switch(i.operation){
 case "const":v=i.literal;break;case "call":v=this.call(i.target,a);break;case "select":v=a[0]?a[1]:a[2];break;
 case "compare.eq":v=a[0]===a[1];break;case "compare.ne":v=a[0]!==a[1];break;case "compare.lt":v=a[0]<a[1];break;case "compare.le":v=a[0]<=a[1];break;case "compare.gt":v=a[0]>a[1];break;case "compare.ge":v=a[0]>=a[1];break;
 case "bool.and":v=a[0]&&a[1];break;case "bool.or":v=a[0]||a[1];break;case "bit.and":v=a[0]&a[1];break;case "bit.or":v=a[0]|a[1];break;case "int.mul.wrap":v=(a[0]*a[1])&U64;break;case "int.sub.wrap":v=(a[0]-a[1])&U64;break;
 case "int.shr.checked":case "int.shl.checked":{need(a[1]>=0n&&a[1]<64n,"bounded executed shift");const key=name+"/"+label+"/"+i.result;(this.shifts[key]??=new Set()).add(Number(a[1]));v=i.operation==="int.shr.checked"?a[0]>>a[1]:(a[0]<<a[1])&U64;break;}
 default:throw Error("unsupported operation");}
 need(i.kind==="u64"?typeof v==="bigint"&&v>=0n&&v<=U64:typeof v==="boolean","model result kind");scope[i.result]=v;}
 const t=b.terminator;if(t.operation==="ret")return scope[t.value];const a=t.operation==="branch"?t.arms[scope[t.condition]?0:1]:t.arms[0];this.edges.add(name+"/"+label+"->"+a.target);args=a.arguments.map(n=>scope[n]);label=a.target;
 }}
}
return {U64,need,parse,Model};
})();
const specification=(function(){
function derive(texts){
 function need(ok,reason){if(!ok)throw Error(reason);}
 function enums(path,name){
  const m=texts[path].match(new RegExp("enum class "+name+" : int8_t \\{([\\s\\S]*?)\\};"));
  need(m,"whole enum "+name);
  const values=m[1].split(",").map(x=>x.trim()).filter(Boolean);
  need(values.at(-1)==="NumOptions"&&values.every(x=>/^[A-Za-z]\w*$/.test(x)),"sequential original enum");
  return values.slice(0,-1);
 }
 const layoutEnums=enums("torch/headeronly/core/Layout.h","Layout");
 const memoryEnums=enums("torch/headeronly/core/MemoryFormat.h","MemoryFormat");
 const layoutRegs=[...texts["torch/csrc/utils/tensor_layouts.cpp"].matchAll(/registerLayout\(\s*torch_module,\s*at::Layout::(\w+),\s*"([^"]+)",\s*"([^"]+)"\);/g)].map(x=>x.slice(1));
 const memoryRegs=[...texts["torch/csrc/utils/tensor_memoryformats.cpp"].matchAll(/add_memory_format\(at::MemoryFormat::(\w+),\s*"([^"]+)"\);/g)].map(x=>[x[1],x[2],"torch."+x[2]]);
 const layoutStreams=Object.fromEntries([...texts["c10/core/Layout.h"].matchAll(/case at::k(\w+):\s*return stream << "([^"]+)";/g)].map(x=>[x[1],x[2]]));
 const memoryStreams=Object.fromEntries([...texts["c10/core/MemoryFormat.h"].matchAll(/case MemoryFormat::(\w+):\s*return stream << "([^"]+)";/g)].map(x=>[x[1],x[2]]));
 const aliases=[...texts["torch/__init__.py"].matchAll(/^legacy_contiguous_format = (\w+)(?:[^\n]*)$/gm)];
 need(aliases.length===1&&aliases[0][1]==="contiguous_format","whole original legacy alias");
 need(layoutEnums.length===8&&layoutRegs.length===8&&Object.keys(layoutStreams).length===8&&memoryEnums.length===4&&memoryRegs.length===4&&Object.keys(memoryStreams).length===4,"complete enum, registration and stream populations");
 function rows(enumerators,regs,streams,family){
  need(new Set(regs.map(x=>x[0])).size===enumerators.length&&enumerators.every(x=>Object.hasOwn(streams,x)),"one registration and stream per enum");
  return enumerators.map((enumerator,id)=>{
   const registration_position=regs.findIndex(x=>x[0]===enumerator);need(registration_position>=0,"complete registration");
   const [,primary,repr]=regs[registration_position];
   need(repr==="torch."+primary,"whole qualified naming");
   return {id,enumerator,primary,alias:family===1&&primary===aliases[0][1]?"legacy_contiguous_format":"",enum_name:streams[enumerator],repr,registration_position,reducer_kind:family};
  });
 }
 const result={layout:rows(layoutEnums,layoutRegs,layoutStreams,0),memory_format:rows(memoryEnums,memoryRegs,memoryStreams,1)};
 const bindings=Object.entries(result).flatMap(([family,rs])=>rs.flatMap(r=>[...r.primary?[{family,value:r.id,name:r.primary,kind:"primary"}]:[],...r.alias?[{family,value:r.id,name:r.alias,kind:"alias"}]:[]]));
 need(bindings.length===13&&new Set(bindings.map(x=>x.name)).size===13,"exact namespace");
 need(texts["torch/serialization.py"].includes("copyreg.pickle(torch.layout, lambda obj: (_get_layout, (str(obj),)))"),"actual layout reduction route");
 need(texts["torch/csrc/MemoryFormat.cpp"].includes('{"__reduce__", THPMemoryFormat_reduce, METH_NOARGS, nullptr}'),"actual memory format reducer");
 need(!texts["torch/csrc/Layout.cpp"].includes("__reduce__"),"layout has no native reduce method");
 return {rows:result,namespace_bindings:bindings,enum_order:{layout:layoutEnums,memory_format:memoryEnums},registration_order:{layout:layoutRegs.map(x=>layoutEnums.indexOf(x[0])),memory_format:memoryRegs.map(x=>memoryEnums.indexOf(x[0]))}};
}
return {derive};
})();
const semantic=(function(){
function audit(source,rows,h,engine){
 const parsed=engine.parse(source),model=new engine.Model(parsed.functions),added=["htlmv_layout_word","htlmv_memory_format_word","htlmv_word","htlmv_registration","htlmv_value","heptatorch_layout_value","heptatorch_memory_format_value"];
 const names=["layout","memory_format"],exports=["heptatorch_layout_value","heptatorch_memory_format_value"],fields=["primary","alias","enum_name","repr"],U=(1n<<64n)-1n;
 function need(ok,s){if(!ok)throw Error(s);}
 function expected(family,operation,value,index){
  if(operation>=11n)return 2n<<32n;const rs=rows[names[family]];
  if(value>=BigInt(rs.length))return 1n<<32n;
  const row=rs[Number(value)];
  if(operation<8n){const s=row[fields[Number(operation>>1n)]];return operation&1n?(index<BigInt(s.length)?BigInt(s.charCodeAt(Number(index))):3n<<32n):(index===0n?BigInt(s.length):3n<<32n);}
  if(index!==0n)return 3n<<32n;
  return operation===8n?BigInt(family):operation===9n?BigInt(row.registration_position):BigInt(rs.length);
 }
 function compare(family,operation,value,index){
  const actual=model.call(exports[family],[operation,value,index]),wanted=expected(family,operation,value,index);
  need(actual===wanted,"mismatch "+[family,operation,value,index]+" "+actual+" != "+wanted);
 }
 let length=0,bytes=0,scalars=0,grid=0;
 for(let family=0;family<2;family++){
  const rs=rows[names[family]];
  for(const row of rs){
   for(let field=0;field<4;field++){
    compare(family,BigInt(field*2),BigInt(row.id),0n);length++;
    for(let i=0;i<row[fields[field]].length;i++){compare(family,BigInt(field*2+1),BigInt(row.id),BigInt(i));bytes++;}
   }
   for(let op=8;op<11;op++){compare(family,BigInt(op),BigInt(row.id),0n);scalars++;}
  }
  const ops=[...Array.from({length:14},(_,i)=>BigInt(i)),255n,65535n,(1n<<32n)-1n,1n<<32n,(1n<<63n)-1n,1n<<63n,U];
  const values=[...rs.map(x=>BigInt(x.id)),BigInt(rs.length),BigInt(rs.length+1),15n,16n,255n,65535n,(1n<<32n)-1n,1n<<32n,(1n<<63n)-1n,1n<<63n,U];
  const indices=[...Array.from({length:27},(_,i)=>BigInt(i)),31n,32n,63n,64n,255n,65535n,(1n<<32n)-1n,1n<<32n,(1n<<63n)-1n,1n<<63n,U];
  for(const op of ops)for(const v of values)for(const i of indices){compare(family,op,v,i);grid++;}
 }
 const f=parsed.functions.htlmv_value,guards={};
 const expectedGuards={
  start:{instructions:[["operation_limit","u64","const",[],11n],["valid_operation","bool","compare.lt",["operation","operation_limit"]]],condition:"valid_operation",targets:["value_domain","invalid_operation"]},
  value_domain:{instructions:[["layout_family","u64","const",[],0n],["is_layout","bool","compare.eq",["domain_family","layout_family"]],["layout_count","u64","const",[],8n],["memory_count","u64","const",[],4n],["value_limit","u64","select",["is_layout","layout_count","memory_count"]],["valid_value","bool","compare.lt",["domain_value","value_limit"]]],condition:"valid_value",targets:["route","invalid_value"]},
  route:{instructions:[["text_operation_limit","u64","const",[],8n],["route_is_text","bool","compare.lt",["route_operation","text_operation_limit"]]],condition:"route_is_text",targets:["text","scalar_index"]},
  scalar_index:{instructions:[["scalar_zero","u64","const",[],0n],["valid_scalar_index","bool","compare.eq",["scalar_index_value","scalar_zero"]]],condition:"valid_scalar_index",targets:["scalar_route","invalid_index"]},
  length_index:{instructions:[["length_zero","u64","const",[],0n],["valid_length_index","bool","compare.eq",["length_index_value","length_zero"]]],condition:"valid_length_index",targets:["complete_length","invalid_index"]},
  byte_index:{instructions:[["valid_byte_index","bool","compare.lt",["byte_index_value","byte_length"]]],condition:"valid_byte_index",targets:["decode","invalid_index"]}
 };
 function blockText(name){const s=f.body.indexOf("\nblock "+name+"(")+1;let e=f.body.indexOf("\nblock ",s);if(e<0)e=f.body.lastIndexOf("\nend\n");return f.body.slice(s,e+1);}
 for(const [name,e]of Object.entries(expectedGuards)){
  const b=f.blocks[name];need(b.instructions.length===e.instructions.length,"guard instruction count");
  b.instructions.forEach((i,n)=>{const x=e.instructions[n];need(i.result===x[0]&&i.kind===x[1]&&i.operation===x[2]&&JSON.stringify(i.arguments)===JSON.stringify(x[3])&&i.literal===x[4],"exact full-width guard "+name);});
  const argumentsByBlock={start:[["family","operation","value","index"],[]],value_domain:[["domain_family","domain_operation","domain_value","domain_index","value_limit"],[]],route:[["route_family","route_operation","route_value","route_index"],["route_family","route_operation","route_value","route_index","route_count"]],scalar_index:[["scalar_family","scalar_operation","scalar_value","scalar_count"],[]],length_index:[["length_value"],[]],byte_index:[["byte_family","byte_field","byte_enum","byte_index_value"],[]]};
  need(b.terminator.operation==="branch"&&b.terminator.condition===e.condition&&JSON.stringify(b.terminator.arms.map(x=>x.target))===JSON.stringify(e.targets)&&JSON.stringify(b.terminator.arms.map(x=>x.arguments))===JSON.stringify(argumentsByBlock[name]),"exact guard branch and all full-width arguments");guards[name]=h.identity(blockText(name));
 }
 for(const [name,result,status]of [["invalid_operation","operation_status",2n],["invalid_value","value_status",1n],["invalid_index","index_status",3n]]){
  const b=f.blocks[name];need(b.instructions.length===1&&b.instructions[0].result===result&&b.instructions[0].literal===status<<32n&&b.terminator.operation==="ret"&&b.terminator.value===result,"exact error block");guards[name]=h.identity(blockText(name));
 }
 exports.forEach((name,j)=>{const b=parsed.functions[name].blocks.start;need(Object.keys(parsed.functions[name].blocks).length===1&&b.instructions.length===2&&b.instructions[0].literal===BigInt(j)&&b.instructions[1].target==="htlmv_value"&&JSON.stringify(b.instructions[1].arguments)==='["family","operation","value","index"]',"actual fixed family wrapper");guards[name]=h.identity(parsed.functions[name].body);});
 const blocks=added.flatMap(n=>Object.keys(parsed.functions[n].blocks).map(b=>n+"/"+b));
 const edges=added.flatMap(n=>Object.values(parsed.functions[n].blocks).flatMap(b=>b.terminator.arms.map(a=>n+"/"+b.name+"->"+a.target)));
 need(blocks.every(x=>model.blocks.has(x))&&edges.every(x=>model.edges.has(x)),"all finite new control flow reached");
 const domain={complete_guard_blocks:guards,mathematical_domain:"two entry points x all (operation,value,index) in uint64^3",
 operation_region:{reject:"11..18446744073709551615",status:2,before:"value and index"},
 value_regions:{layout_reject:"8..18446744073709551615",memory_format_reject:"4..18446744073709551615",status:1,before:"index"},
 length_and_scalar_index_regions:{accept:"0",reject:"1..18446744073709551615",status:3},
 byte_index_regions:{accept:"all0..length-1 enumerated individually",reject:"length..18446744073709551615",status:3},
 no_public_input_narrowing_before_guards:true,proof_method:"exact guard chain plus every finite semantic leaf; not enumeration of2^192 tuples"};
 return {result:{static_hia:parsed.facts,source_model_length_requests:length,source_model_byte_requests:bytes,source_model_scalar_requests:scalars,source_model_partition_grid_requests:grid,full_uint64_partition:domain,complete_new_block_count:blocks.length,complete_new_edge_count:edges.length,all_new_blocks_and_edges_reached:true,checked_shifts:Object.fromEntries(Object.entries(model.shifts).map(([k,v])=>[k,[...v].sort((a,b)=>a-b)])),source_model_only:true,HIA_compiled:false,HIA_executed:false,Torch_executed:false},expected};
}
return {audit};
})();
function need(ok,reason){if(!ok)throw Error("layout/memory-format independent JS audit: "+reason);}
function canonical(value){if(Array.isArray(value))return "["+value.map(canonical).join(",")+"]";if(value&&typeof value==="object")return "{"+Object.keys(value).sort().map(k=>JSON.stringify(k)+":"+canonical(value[k])).join(",")+"}";return JSON.stringify(value);}
function run(artifacts){
 const base="tools/current_runtime/layout_memory_format_value_v1/";
 function read(path){need(typeof artifacts[path]==="string","complete supplied file "+path);return artifacts[path];}
 const rawContract=read(base+"source-contract.json"),contract=JSON.parse(rawContract),identities={};
 need(contract.schema==="heptatorch.layout-memory-format-value.source.v1","current source contract");
 for(const group of ["parent_sources","new_sources"])for(const [path,expected]of Object.entries(contract[group])){
  const actual=hashes.identity(read(path));need(canonical(actual)===canonical(expected),"whole source identity "+path);identities[path]=actual;
 }
 const current=read(base+"exports.hepta"),old=read(contract.parent.path),oldParsed=engine.parse(old),now=engine.parse(current);
 need(Object.keys(oldParsed.functions).length===30&&Object.keys(now.functions).length===37,"whole30+7 functions");
 const protectedNames=Object.keys(oldParsed.functions),added=contract.added_functions;
 need(canonical(protectedNames)===canonical(contract.unchanged_original_functions)&&added.length===7&&
      Object.keys(now.functions).join("\n")===[...protectedNames,...added].join("\n")&&
      protectedNames.every(name=>oldParsed.functions[name].body===now.functions[name].body),"all old function bytes and order");
 need(current===contract.new_complete_export_prefix+old.slice(contract.original_complete_export_prefix.length)+read(base+"metadata.hepta"),"every complete current byte");
 const allFunctions=Object.fromEntries(Object.entries(now.functions).map(([name,fn])=>[name,hashes.identity(fn.body)]));
 need(canonical(allFunctions)===canonical(contract.functions)&&canonical(now.facts)===canonical(contract.static_hia),"all37 whole function identities and typed CFG facts");
 const whole=contract.whole_original_source_inverse;need(whole.complete_original_text===old&&canonical(hashes.identity(old))===canonical(whole.original)&&canonical(hashes.identity(current))===canonical(whole.current),"entire original source");
 let forward=old;const positions=[];
 for(const edit of whole.edits){need(edit.count===1&&edit.before&&edit.before!==edit.after&&forward.split(edit.before).length===2,"forward multiplicity");positions.push(forward.indexOf(edit.before));forward=forward.replace(edit.before,edit.after);}
 need(forward===current&&canonical(positions)===canonical(whole.positions),"entire forward positions");
 let positioned=current,global=current;
 for(let i=whole.edits.length-1;i>=0;i--){const edit=whole.edits[i],at=positions[i];need(positioned.slice(at,at+edit.after.length)===edit.after&&global.split(edit.after).length===2,"both full inverse multiplicities");positioned=positioned.slice(0,at)+edit.before+positioned.slice(at+edit.after.length);global=global.replace(edit.after,edit.before);}
 need(positioned===old&&global===old,"full position/global reverse equality");
 const exported=now.prefix.split("\n")[1].match(/^exports\((.*)\)$/);need(exported&&exported[1].split(",").join("\n")===Object.keys(contract.exports).join("\n")&&Object.keys(contract.exports).length===11,"complete export prefix");
 for(const [name,arity]of Object.entries(contract.exports)){need(now.functions[name].parameters.length===arity&&now.functions[name].parameters.every(x=>x[1]==="u64"),"complete original/new ordinary scalar ABI");}
 const packet=JSON.parse(read(base+"upstream-source.json"));
 need(packet.source_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&packet.wheel_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&packet.whole_pairs.length===14,"complete frozen upstream population");
 for(const fact of packet.whole_pairs)need(fact.whole_bytes_equal===true&&fact.source_git_blob===fact.wheel_git_blob&&canonical(hashes.identity(packet.whole_source_texts[fact.path]))===canonical(fact.complete_source),"complete actual source pair");
 const derived=specification.derive(packet.whole_source_texts);
 for(const key of ["rows","namespace_bindings","enum_order","registration_order"])need(canonical(derived[key])===canonical(contract.derived_upstream_spec[key]),"independent original source-derived "+key);
 const actual=semantic.audit(current,derived.rows,hashes,engine);
 need(canonical(actual.result)===canonical(contract.control_flow_proof.source_model),"independent full semantic/source-domain model");
 const controls=hashes.jsonAssignment(read(base+"proof.py"),"MUTATIONS"),rejected=[];
 for(const [index,item]of controls.entries()){
  const body=now.functions[item.function].body;need(body.split(item.before).length===2&&current.split(body).length===2&&item.before!==item.after,"whole typed mutation");
  const changed=current.replace(body,body.replace(item.before,item.after)),model=new engine.Model(engine.parse(changed).functions);
  const [family,operation,value,position]=item.witness;
  const observed=model.call(family?"heptatorch_memory_format_value":"heptatorch_layout_value",[BigInt(operation),BigInt(value),BigInt(position)]);
  const wanted=actual.expected(family,BigInt(operation),BigInt(value),BigInt(position));
  need(observed!==wanted,"actual semantic source-control rejection "+item.label);
  rejected.push({index,label:item.label,function:item.function,whole_mutated_source:hashes.identity(changed),witness:item.witness,expected:String(wanted),rejected_actual:String(observed)});
 }
 need(rejected.length===17&&canonical(rejected)===canonical(contract.control_flow_proof.source_mutation_results),"all exact source controls");
 return {schema:"heptatorch.layout-memory-format-value.independent-js-audit.v1",status:"PASS_COMPLETE_SOURCE_ONLY_JS_AUDIT",
  complete_current:hashes.identity(current),complete_parent:hashes.identity(old),complete_source_contract:hashes.identity(rawContract),
  complete_inputs:identities,unchanged_whole_functions:protectedNames,added_functions:added,all37_full_function_identities:allFunctions,
  complete_original_export_ABIs:contract.original_exports,current_export_ABIs:contract.exports,
  original_source_inverse:{edits:whole.edits.length,forward_equal:true,positioned_reverse_equal:true,global_reverse_equal:true},
  independently_derived_upstream_values:derived,source_model:actual.result,source_controls:rejected,
  HIA_compiled:false,HIA_executed:false,Python_executed:false,Torch_executed:false,
  actual_reference_qualified:false,public_object_qualified:false,public_acceptance_promoted:false};
}
target.heptatorchLayoutMemoryFormatValueAudit=run;
})(globalThis);
