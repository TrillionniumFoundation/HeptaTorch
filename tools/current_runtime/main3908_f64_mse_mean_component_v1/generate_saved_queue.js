"use strict";
function hiaBuilder(name,argumentTypes){let serial=0,lines=[];function params(label,types){return types.map(([key,type])=>({key,type,name:label+"_"+key}));}const start=params("a",argumentTypes);lines.push("fn "+name+"("+start.map(x=>x.name+":"+x.type).join(",")+") -> (u64) effects(read,write,trap) entry(start)");function block(label,types){const p=label==="start"?start:params(label,types);lines.push("block "+label+"("+p.map(x=>x.name+":"+x.type).join(",")+")");return Object.fromEntries(p.map(x=>[x.key,x.name]));}function op(type,code,args=[],metadata){const n="v"+(++serial);lines.push("  "+n+":"+type+" = "+code+"("+args.join(",")+")"+(metadata?" "+metadata:""));return n;}return {block,op,c:n=>op("u64","const",[],'{"value":'+String(n)+'}'),call:(n,a)=>op("u64","call",a,JSON.stringify({function:n})),u:(opn,a)=>op("u64",opn,a),b:(opn,a)=>op("bool",opn,a),jump:(label,a=[])=>lines.push("  jump "+label+"("+a.join(",")+")"),branch:(c,yes,ya,no,na)=>lines.push("  branch "+c+" "+yes+"("+ya.join(",")+") "+no+"("+na.join(",")+")"),ret:x=>lines.push("  ret("+x+")"),end:()=>lines.join("\n")+"\nend\n"};}
function generateMseF64WordAndContribution(B){
const out={};const A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]);const field=(f,s,p,o)=>f.call("getw",[s,f.u("int.add.wrap",[p,f.c(o)])]);
let f=B("mse_f64_v1_square_word",A("s x y i"));let a=f.block("start");let x=f.call("tget",[a.s,a.x,a.i]),y=f.call("tget",[a.s,a.y,a.i]),diff=f.call("half_addsub_f64",[x,y,f.c(2),f.c(0)]);f.ret(f.call("half_mul_f64",[diff,diff,f.c(0)]));out.square=f.end();
f=B("mse_f64_v1_contribution",A("s left right gradient side"));a=f.block("start");let valid=f.b("compare.le",[a.side,f.c(1)]);f.branch(valid,"prepare",Object.values(a),"bad",[a.s]);
a=f.block("prepare",A("s left right gradient side"));let leftSide=f.b("compare.eq",[a.side,f.c(0)]),target=f.op("u64","select",[leftSide,a.left,a.right]),other=f.op("u64","select",[leftSide,a.right,a.left]),p=f.call("dptr",[a.s,target]),count=field(f,a.s,p,8),nword=f.call("integer_i64_to_f64",[count]),norm=f.call("half_div_f64",[f.c("4611686018427387904"),nword]),upstream=f.call("tget",[a.s,a.gradient,f.c(0)]),result=f.call("f64ad_empty_like",[a.s,target]);valid=f.b("compare.ne",[result,f.c(0)]);f.branch(valid,"loop",[a.s,target,other,result,count,norm,upstream,f.c(0)],"zero",[]);
a=f.block("loop",A("s target other result count norm upstream i"));let more=f.b("compare.lt",[a.i,a.count]);f.branch(more,"word",Object.values(a),"done",[a.result]);
a=f.block("word",A("s target other result count norm upstream i"));x=f.call("tget",[a.s,a.target,a.i]);y=f.call("tget",[a.s,a.other,a.i]);diff=f.call("half_addsub_f64",[x,y,f.c(2),f.c(0)]);let scaled=f.call("half_mul_f64",[a.norm,diff,f.c(0)]),value=f.call("half_mul_f64",[scaled,a.upstream,f.c(0)]),address=f.call("taddr",[a.s,a.result,a.i]),stored=f.call("typed_store",[a.s,address,f.c(8),value]);valid=f.b("compare.eq",[stored,f.c(1)]);f.branch(valid,"loop",[a.s,a.target,a.other,a.result,a.count,a.norm,a.upstream,f.u("int.add.wrap",[a.i,f.c(1)])],"zero",[]);
a=f.block("done",A("result"));f.ret(a.result);f.block("zero",[]);f.ret(f.c(0));a=f.block("bad",A("s"));f.ret(f.call("terror",[a.s,f.c(9)]));out.contribution=f.end();return out;}
function generateMseF64Cascade(B){const A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]);const f=B("mse_f64_v1_cascade_lane",A("s x y base stride count"));let a=f.block("start");let zero=f.c(0),one=f.c(1);let positive=f.b("compare.gt",[a.count,zero]);f.branch(positive,"log",[a.s,a.x,a.y,a.base,a.stride,a.count,f.u("int.sub.wrap",[a.count,one]),zero],"zero",[]);
a=f.block("log",A("s x y base stride count remainder bits"));let more=f.b("compare.gt",[a.remainder,f.c(0)]);f.branch(more,"log",[a.s,a.x,a.y,a.base,a.stride,a.count,f.u("int.shr.checked",[a.remainder,f.c(1)]),f.u("int.add.wrap",[a.bits,f.c(1)])],"setup",[a.s,a.x,a.y,a.base,a.stride,a.count,a.bits]);
a=f.block("setup",A("s x y base stride count bits"));let candidate=f.u("int.div.checked",[a.bits,f.c(4)]),large=f.b("compare.gt",[candidate,f.c(4)]),power=f.op("u64","select",[large,candidate,f.c(4)]),step=f.u("int.shl.checked",[f.c(1),power]),mask0=f.u("int.sub.wrap",[step,f.c(1)]),mask1=f.u("int.shl.checked",[mask0,power]),mask2=f.u("int.shl.checked",[mask0,f.u("int.mul.wrap",[power,f.c(2)])]);zero=f.c(0);f.jump("loop",[a.s,a.x,a.y,a.base,a.stride,a.count,mask0,mask1,mask2,zero,zero,zero,zero,zero]);
a=f.block("loop",A("s x y base stride count mask0 mask1 mask2 i acc0 acc1 acc2 acc3"));let inRange=f.b("compare.lt",[a.i,a.count]);f.branch(inRange,"element",Object.values(a),"done",[a.acc0,a.acc1,a.acc2,a.acc3]);
a=f.block("element",A("s x y base stride count mask0 mask1 mask2 i acc0 acc1 acc2 acc3"));let index=f.u("int.add.wrap",[a.base,f.u("int.mul.wrap",[a.i,a.stride])]),sq=f.call("mse_f64_v1_square_word",[a.s,a.x,a.y,index]),nextSum=f.call("add64",[a.acc0,sq]),nextI=f.u("int.add.wrap",[a.i,f.c(1)]),carry=f.b("compare.eq",[f.u("bit.and",[nextI,a.mask0]),f.c(0)]);let common=[a.s,a.x,a.y,a.base,a.stride,a.count,a.mask0,a.mask1,a.mask2,nextI];f.branch(carry,"carry1",[...common,nextSum,a.acc1,a.acc2,a.acc3],"loop",[...common,nextSum,a.acc1,a.acc2,a.acc3]);
a=f.block("carry1",A("s x y base stride count mask0 mask1 mask2 i acc0 acc1 acc2 acc3"));let s1=f.call("add64",[a.acc1,a.acc0]),c2=f.b("compare.eq",[f.u("bit.and",[a.i,a.mask1]),f.c(0)]);common=[a.s,a.x,a.y,a.base,a.stride,a.count,a.mask0,a.mask1,a.mask2,a.i];f.branch(c2,"carry2",[...common,s1,a.acc2,a.acc3],"loop",[...common,f.c(0),s1,a.acc2,a.acc3]);
a=f.block("carry2",A("s x y base stride count mask0 mask1 mask2 i acc1 acc2 acc3"));let s2=f.call("add64",[a.acc2,a.acc1]),c3=f.b("compare.eq",[f.u("bit.and",[a.i,a.mask2]),f.c(0)]);common=[a.s,a.x,a.y,a.base,a.stride,a.count,a.mask0,a.mask1,a.mask2,a.i];f.branch(c3,"carry3",[...common,s2,a.acc3],"loop",[...common,f.c(0),f.c(0),s2,a.acc3]);
a=f.block("carry3",A("s x y base stride count mask0 mask1 mask2 i acc2 acc3"));let s3=f.call("add64",[a.acc3,a.acc2]);f.jump("loop",[a.s,a.x,a.y,a.base,a.stride,a.count,a.mask0,a.mask1,a.mask2,a.i,f.c(0),f.c(0),f.c(0),s3]);
a=f.block("done",A("acc0 acc1 acc2 acc3"));let total=f.call("add64",[a.acc0,a.acc1]);total=f.call("add64",[total,a.acc2]);total=f.call("add64",[total,a.acc3]);f.ret(total);f.block("zero",[]);f.ret(f.c(0));return f.end();}
function generateMseF64Group(B){const A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]);const f=B("mse_f64_v1_group_lane",A("s x y count width lane"));let a=f.block("start");let vectors=f.u("int.div.checked",[a.count,a.width]),rows=f.u("int.div.checked",[vectors,f.c(4)]),stride=f.u("int.mul.wrap",[a.width,f.c(4)]);let sums=[];for(let g=0;g<4;g++){let base=f.u("int.add.wrap",[f.u("int.mul.wrap",[a.width,f.c(g)]),a.lane]);sums.push(f.call("mse_f64_v1_cascade_lane",[a.s,a.x,a.y,base,stride,rows]));}f.jump("tail",[a.s,a.x,a.y,a.width,a.lane,vectors,f.u("int.mul.wrap",[rows,f.c(4)]),...sums]);
a=f.block("tail",A("s x y width lane vectors i acc0 acc1 acc2 acc3"));let more=f.b("compare.lt",[a.i,a.vectors]);f.branch(more,"element",Object.values(a),"done",[a.acc0,a.acc1,a.acc2,a.acc3]);
a=f.block("element",A("s x y width lane vectors i acc0 acc1 acc2 acc3"));let index=f.u("int.add.wrap",[f.u("int.mul.wrap",[a.i,a.width]),a.lane]),sq=f.call("mse_f64_v1_square_word",[a.s,a.x,a.y,index]),sum=f.call("add64",[a.acc0,sq]);f.jump("tail",[a.s,a.x,a.y,a.width,a.lane,a.vectors,f.u("int.add.wrap",[a.i,f.c(1)]),sum,a.acc1,a.acc2,a.acc3]);
a=f.block("done",A("acc0 acc1 acc2 acc3"));let total=f.call("add64",[a.acc0,a.acc1]);total=f.call("add64",[total,a.acc2]);total=f.call("add64",[total,a.acc3]);f.ret(total);return f.end();}
function generateMseF64Mean(B){const A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]);const f=B("mse_f64_v1_mean_word",A("s x y count lanes"));let a=f.block("start");let four=f.b("compare.eq",[a.lanes,f.c(4)]),eight=f.b("compare.eq",[a.lanes,f.c(8)]),valid=f.b("bool.or",[four,eight]),bound=f.b("compare.le",[a.count,f.c(16777216)]);valid=f.b("bool.and",[valid,bound]);f.branch(valid,"select",Object.values(a),"bad",[a.s]);
a=f.block("select",A("s x y count lanes"));let vector=f.b("compare.ge",[a.count,a.lanes]);f.branch(vector,"vector",Object.values(a),"scalar",[a.s,a.x,a.y,a.count]);
a=f.block("scalar",A("s x y count"));let sum=f.call("mse_f64_v1_group_lane",[a.s,a.x,a.y,a.count,f.c(1),f.c(0)]);f.jump("mean",[a.count,sum]);
a=f.block("vector",A("s x y count lanes"));let vectors=f.u("int.div.checked",[a.count,a.lanes]),first=f.u("int.mul.wrap",[vectors,a.lanes]);f.jump("tail",[a.s,a.x,a.y,a.count,a.lanes,first,f.c(0)]);
a=f.block("tail",A("s x y count lanes i acc"));let more=f.b("compare.lt",[a.i,a.count]);f.branch(more,"tail_element",Object.values(a),"lanes",[a.s,a.x,a.y,a.count,a.lanes,f.c(0),a.acc]);
a=f.block("tail_element",A("s x y count lanes i acc"));let sq=f.call("mse_f64_v1_square_word",[a.s,a.x,a.y,a.i]);sum=f.call("add64",[a.acc,sq]);f.jump("tail",[a.s,a.x,a.y,a.count,a.lanes,f.u("int.add.wrap",[a.i,f.c(1)]),sum]);
a=f.block("lanes",A("s x y count lanes lane acc"));more=f.b("compare.lt",[a.lane,a.lanes]);f.branch(more,"lane_element",Object.values(a),"mean",[a.count,a.acc]);
a=f.block("lane_element",A("s x y count lanes lane acc"));let laneSum=f.call("mse_f64_v1_group_lane",[a.s,a.x,a.y,a.count,a.lanes,a.lane]);sum=f.call("add64",[a.acc,laneSum]);f.jump("lanes",[a.s,a.x,a.y,a.count,a.lanes,f.u("int.add.wrap",[a.lane,f.c(1)]),sum]);
a=f.block("mean",A("count sum"));let accumulated=f.call("add64",[f.c(0),a.sum]),denom=f.call("integer_i64_to_f64",[a.count]);f.ret(f.call("half_div_f64",[accumulated,denom]));a=f.block("bad",A("s"));f.ret(f.call("terror",[a.s,f.c(7)]));return f.end();}
function verifyMseArithmeticSources(functions,dependencies,T,U){const checks=[];function need(v,label){checks.push({label,pass:!!v});if(!v)throw Error(label);}const raw="hia-asm.v1 hepta.hia.program.v8 mse_arithmetic_candidate\n"+Object.values(functions).join("");const parsed=T.parse(raw,false);const entries=Object.values(functions).map(body=>{const m=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(body);need(!!m,"whole header");return {name:m[1],body,params:m[2]?m[2].split(",").map(s=>s.split(":")):[],results:m[3].split(","),entry:m[5]};});const ABI={};for(const d of dependencies){const m=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\)/.exec(d.body);need(!!m&&m[1]===d.name,"complete original ABI "+d.name);ABI[d.name]={args:m[2]?m[2].split(",").map(s=>s.split(":")[1]):[],ret:m[3].split(",")};}for(const e of entries)ABI[e.name]={args:e.params.map(p=>p[1]),ret:e.results};for(const e of entries){const blocks={};let current;const allNames=new Set();for(const line of e.body.split("\n").slice(1)){const m=/^block (\w+)\(([^)]*)\)$/.exec(line);if(m){need(!blocks[m[1]],"unique block "+e.name+"/"+m[1]);current={name:m[1],args:m[2]?m[2].split(",").map(s=>s.split(":")):[],lines:[]};blocks[m[1]]=current;for(const [n] of current.args){need(!allNames.has(n),"unique block value "+e.name+"/"+n);allNames.add(n);}}else if(line.trim()&&line!=="end")current.lines.push(line.trim());}need(!!blocks[e.entry],"entry exists "+e.name);need(JSON.stringify(blocks[e.entry].args)===JSON.stringify(e.params),"complete entry ABI "+e.name);for(const b of Object.values(blocks)){const types=Object.fromEntries(b.args);let terminated=false;function refs(xs){for(const x of xs)need(Object.hasOwn(types,x),"defined block value "+e.name+"/"+b.name+"/"+x);}function edge(label,argText){const args=argText?argText.split(","):[];const dest=blocks[label];need(!!dest,"target block "+e.name+"/"+label);refs(args);need(args.length===dest.args.length&&args.every((x,i)=>types[x]===dest.args[i][1]),"typed branch "+e.name+"/"+b.name+"/"+label);}for(const line of b.lines){need(!terminated,"no instruction after terminator "+e.name+"/"+b.name);let m=/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/.exec(line);if(m){const [,n,type,op,as,md]=m;const args=as?as.split(","):[];refs(args);need(!allNames.has(n),"single assignment "+e.name+"/"+n);allNames.add(n);if(op==="call"){const callee=JSON.parse(md).function;const sig=ABI[callee];need(!!sig,"complete direct callee "+callee);need(sig.ret.length===1&&sig.ret[0]===type&&args.length===sig.args.length&&args.every((x,i)=>types[x]===sig.args[i]),"exact typed call "+e.name+"/"+n);}else if(op==="const"){need(type==="u64"&&args.length===0&&/^\{"value":\d+\}$/.test(md),"uint64 literal "+e.name+"/"+n);const v=BigInt(md.slice(9,-1));need(v>=0n&&v<(1n<<64n),"uint64 range "+e.name+"/"+n);}else if(op.startsWith("compare.")){need(type==="bool"&&args.length===2&&types[args[0]]==="u64"&&types[args[1]]==="u64","comparison types");}else if(op.startsWith("bool.")){need(type==="bool"&&args.length===2&&args.every(x=>types[x]==="bool"),"bool types");}else if(op==="select"){need(args.length===3&&types[args[0]]==="bool"&&types[args[1]]===type&&types[args[2]]===type,"select types");}else{need(/^(int\.(add|sub|mul)\.wrap|int\.(div|shr|shl)\.checked|bit\.(and|or|xor))$/.test(op),"covered primitive "+op);need(type==="u64"&&args.length===2&&args.every(x=>types[x]==="u64"),"integer types");}types[n]=type;continue;}m=/^jump (\w+)\(([^)]*)\)$/.exec(line);if(m){edge(m[1],m[2]);terminated=true;continue;}m=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);if(m){need(types[m[1]]==="bool","branch condition");edge(m[2],m[3]);edge(m[4],m[5]);terminated=true;continue;}m=/^ret\((\w+)\)$/.exec(line);if(m){refs([m[1]]);need(types[m[1]]===e.results[0],"return type");terminated=true;continue;}need(false,"unknown HIA instruction "+line);}need(terminated,"complete terminator "+e.name+"/"+b.name);}}return {schema:"heptatorch.f64-mse.arithmetic-finite-source-review.v1",source_only:true,native_executed:false,actual_Torch:false,checks,counts:{functions:entries.length,checks:checks.length},sources:entries.map(e=>({name:e.name,...U.identity(e.body)})),parsed:parsed.rows};}
function createMseF64ArithmeticComponent(U,T){
 function generate(input){
  if(input.schema!=="heptatorch.f64-mse.arithmetic-fixed-input.v1"||input.source_only!==true)throw Error("fixed source-only input");
  const functions=generateMseF64WordAndContribution(hiaBuilder);
  functions.cascade=generateMseF64Cascade(hiaBuilder);
  functions.group=generateMseF64Group(hiaBuilder);
  functions.mean=generateMseF64Mean(hiaBuilder);
  const raw="hia-asm.v1 hepta.hia.program.v8 mse_f64_mean_arithmetic_v1\n"+Object.values(functions).join("");
  const id=U.identity(raw);
  if(id.bytes!==input.expected_kernels.bytes||id.sha256!==input.expected_kernels.sha256)throw Error("complete kernels identity");
  for(const d of input.complete_direct_callees){const got=U.identity(d.body);if(got.bytes!==d.identity.bytes||got.sha256!==d.identity.sha256)throw Error("complete direct body "+d.name);}
  const review=verifyMseArithmeticSources(functions,input.complete_direct_callees,T,U);
  return JSON.stringify({schema:"heptatorch.f64-mse.arithmetic-source-result.v1",source_only:true,kernels:raw,kernel_identity:id,functions,review,actual_CPython:false,actual_native:false,actual_Torch:false,public_wiring:"PENDING_SAVED_QUEUE_AND_FROZEN_CPU_PROFILE"},null,2)+"\n";
 }
 return {generate};
}


function generateMseF64OperandAndNode(B,KIND){const out={};const A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]);const field=(f,s,p,o)=>f.call("getw",[s,f.u("int.add.wrap",[p,f.c(o)])]);const all=(f,conditions)=>conditions.reduce((a,b)=>a?f.b("bool.and",[a,b]):b,null);
let f=B("mse_f64_v1_operand_valid",A("s node"));let a=f.block("start");let basic=f.call("f64ad_geometry",[a.s,a.node]),yes=f.b("compare.eq",[basic,f.c(1)]);f.branch(yes,"kind",Object.values(a),"no",[]);
a=f.block("kind",A("s node"));let p=f.call("dptr",[a.s,a.node]),kind=field(f,a.s,p,40);f.branch(f.b("compare.eq",[kind,f.c(63291)]),"linear",[a.s,a.node],"matrix",[a.s,a.node,kind]);
a=f.block("linear",A("s node"));f.ret(f.call("linear_f64_bias_node_valid",[a.s,a.node]));
a=f.block("matrix",A("s node kind"));f.branch(f.b("compare.eq",[a.kind,f.c(25)]),"matrix_valid",[a.s,a.node],"view",[a.s,a.node,a.kind]);
a=f.block("matrix_valid",A("s node"));f.ret(f.call("f64mmad2806_node_valid",[a.s,a.node]));
a=f.block("view",A("s node kind"));f.branch(f.b("compare.eq",[a.kind,f.c(44)]),"view_valid",[a.s,a.node],"clone",[a.s,a.node,a.kind]);
a=f.block("view_valid",A("s node"));f.ret(f.call("f64permview_valid_v1",[a.s,a.node]));
a=f.block("clone",A("s node kind"));f.branch(f.b("compare.eq",[a.kind,f.c(17)]),"clone_valid",[a.s,a.node],"previous",[a.s,a.node,a.kind]);
a=f.block("clone_valid",A("s node"));f.ret(f.call("f64cloneview_parent_v1",[a.s,a.node]));
a=f.block("previous",A("s node kind"));let leaf=f.b("compare.eq",[a.kind,f.c(0)]),unary=all(f,[f.b("compare.ge",[a.kind,f.c(12)]),f.b("compare.le",[a.kind,f.c(15)])]);let supported=f.b("bool.or",[leaf,unary]);f.branch(supported,"previous_valid",[a.s,a.node],"no",[]);
a=f.block("previous_valid",A("s node"));f.ret(f.call("f64binaryad_previous_f64ad_node_valid",[a.s,a.node]));f.block("no",[]);f.ret(f.c(0));out.operand=f.end();
f=B("mse_f64_v1_node_valid",A("s node"));a=f.block("start");basic=f.call("f64ad_geometry",[a.s,a.node]);f.branch(f.b("compare.eq",[basic,f.c(1)]),"fields",Object.values(a),"no",[]);
a=f.block("fields",A("s node"));p=f.call("dptr",[a.s,a.node]);const zoffs=[24,88,160,176,184,232,248,256,264,272,296,344,352,368,376,408,416,424,432,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,584,592,600,608,616,624,632,640,648,656,664];let z=f.c(0);for(const off of zoffs)z=f.u("bit.or",[z,field(f,a.s,p,off)]);
let left=field(f,a.s,p,48),right=field(f,a.s,p,56),lf=field(f,a.s,p,72),rf=field(f,a.s,p,80),lanes=field(f,a.s,p,168),laneok=f.b("bool.or",[f.b("compare.eq",[lanes,f.c(4)]),f.b("compare.eq",[lanes,f.c(8)])]);
let checks=[f.b("compare.eq",[z,f.c(0)]),f.b("compare.eq",[field(f,a.s,p,40),f.c(KIND)]),f.b("compare.eq",[field(f,a.s,p,0),f.c(0)]),f.b("compare.eq",[field(f,a.s,p,8),f.c(1)]),f.b("compare.eq",[field(f,a.s,p,32),f.c(1)]),f.b("compare.le",[lf,f.c(1)]),f.b("compare.le",[rf,f.c(1)]),f.b("compare.eq",[f.u("bit.or",[lf,rf]),f.c(1)]),laneok,f.b("compare.le",[field(f,a.s,p,328),f.c(1)]),f.b("compare.le",[field(f,a.s,p,312),field(f,a.s,p,208)]),f.b("compare.gt",[left,f.c(0)]),f.b("compare.lt",[left,a.node]),f.b("compare.gt",[right,f.c(0)]),f.b("compare.lt",[right,a.node])];f.branch(all(f,checks),"binding",[a.s,a.node,p,left,right,lf,rf],"no",[]);
a=f.block("binding",A("s node p left right lf rf"));yes=f.b("compare.eq",[f.call("f64ad_binding_valid",[a.s,a.node]),f.c(1)]);f.branch(yes,"left",Object.values(a),"no",[]);
a=f.block("left",A("s node p left right lf rf"));yes=f.b("compare.eq",[f.call("mse_f64_v1_operand_valid",[a.s,a.left]),f.c(1)]);f.branch(yes,"right",Object.values(a),"no",[]);
a=f.block("right",A("s node p left right lf rf"));yes=f.b("compare.eq",[f.call("mse_f64_v1_operand_valid",[a.s,a.right]),f.c(1)]);f.branch(yes,"shape",Object.values(a),"no",[]);
a=f.block("shape",A("s node p left right lf rf"));let lp=f.call("dptr",[a.s,a.left]),rp=f.call("dptr",[a.s,a.right]),lk=field(f,a.s,lp,40),rk=field(f,a.s,rp,40);
checks=[f.b("compare.eq",[f.call("gradient_shape_matches",[a.s,a.left,a.right]),f.c(1)]),f.b("compare.eq",[f.call("is_contiguous",[a.s,a.left]),f.c(1)]),f.b("compare.eq",[f.call("is_contiguous",[a.s,a.right]),f.c(1)]),f.b("compare.le",[field(f,a.s,lp,8),f.c(16777216)]),f.b("compare.ne",[field(f,a.s,a.p,216),field(f,a.s,lp,216)]),f.b("compare.ne",[field(f,a.s,a.p,216),field(f,a.s,rp,216)]),f.b("compare.ne",[field(f,a.s,a.p,224),field(f,a.s,lp,224)]),f.b("compare.ne",[field(f,a.s,a.p,224),field(f,a.s,rp,224)]),f.b("bool.or",[f.b("compare.eq",[lk,f.c(0)]),f.b("compare.eq",[a.lf,field(f,a.s,lp,32)])]),f.b("bool.or",[f.b("compare.eq",[rk,f.c(0)]),f.b("compare.eq",[a.rf,field(f,a.s,rp,32)])])];f.branch(all(f,checks),"saved",[a.s,a.p,a.left,a.right],"no",[]);
a=f.block("saved",A("s p left right"));let sa=field(f,a.s,a.p,280),sb=field(f,a.s,a.p,288),freed=field(f,a.s,a.p,328);f.branch(f.b("compare.eq",[freed,f.c(1)]),"freed",[sa,sb],"left_saved",[a.s,a.left,a.right,sa,sb]);
a=f.block("freed",A("left right"));let empty=f.b("compare.eq",[f.u("bit.or",[a.left,a.right]),f.c(0)]);f.ret(f.op("u64","select",[empty,f.c(1),f.c(0)]));
a=f.block("left_saved",A("s left right a b"));yes=f.b("compare.eq",[f.call("f64ad_saved_valid",[a.s,a.a,a.left]),f.c(1)]);f.branch(yes,"right_saved",[a.s,a.right,a.b],"no",[]);
a=f.block("right_saved",A("s right b"));f.ret(f.call("f64ad_saved_valid",[a.s,a.b,a.right]));f.block("no",[]);f.ret(f.c(0));out.node=f.end();return out;}

function generateMseF64Record(B,KIND){const A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]);const f=B("mse_f64_v1_record",A("s result left right lanes"));const field=(s,p,o)=>f.call("getw",[s,f.u("int.add.wrap",[p,f.c(o)])]);const put=(s,p,o,v)=>f.call("putw",[s,f.u("int.add.wrap",[p,f.c(o)]),v]);let a=f.block("start"),row=f.call("dptr",[a.s,a.result]),requires=field(a.s,row,32);f.branch(f.b("compare.eq",[requires,f.c(0)]),"plain",[a.result],"record",Object.values(a));
a=f.block("record",A("s result left right lanes"));let made=f.call("record",[a.s,a.result,f.c(KIND),a.left,a.right]);f.branch(f.b("compare.ne",[made,f.c(0)]),"left_saved",Object.values(a),"zero",[]);
a=f.block("left_saved",A("s result left right lanes"));let p=f.call("dptr",[a.s,a.result]),sa=f.call("saved_create",[a.s,a.left,f.c(0)]);put(a.s,p,280,sa);f.branch(f.b("compare.ne",[sa,f.c(0)]),"right_saved",[a.s,a.result,a.left,a.right,a.lanes,p],"zero",[]);
a=f.block("right_saved",A("s result left right lanes p"));let sb=f.call("saved_create",[a.s,a.right,f.c(0)]);put(a.s,a.p,288,sb);f.branch(f.b("compare.ne",[sb,f.c(0)]),"bind",Object.values(a),"zero",[]);
a=f.block("bind",A("s result left right lanes p"));put(a.s,a.p,168,a.lanes);let valid=f.call("mse_f64_v1_node_valid",[a.s,a.result]);f.branch(f.b("compare.eq",[valid,f.c(1)]),"plain",[a.result],"bad",[a.s]);
a=f.block("plain",A("result"));f.ret(a.result);f.block("zero",[]);f.ret(f.c(0));a=f.block("bad",A("s"));f.ret(f.call("terror",[a.s,f.c(9)]));return f.end();}

function generateMseF64Check(B,KIND){const A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]);const f=B("mse_f64_v1_check",A("s node live"));const field=(s,p,o)=>f.call("getw",[s,f.u("int.add.wrap",[p,f.c(o)])]);let a=f.block("start"),p=f.call("dptr",[a.s,a.node]),kind=field(a.s,p,40);f.branch(f.b("compare.eq",[kind,f.c(KIND)]),"mse",[a.s,a.node,a.live,kind,p],"previous",[a.s,a.node,a.live,kind,p]);
a=f.block("mse",A("s node live kind p"));let valid=f.call("mse_f64_v1_node_valid",[a.s,a.node]);f.branch(f.b("compare.eq",[valid,f.c(1)]),"retained",Object.values(a),"bad",[a.s]);
a=f.block("previous",A("s node live kind p"));valid=f.call("mse_f64_v1_operand_valid",[a.s,a.node]);f.branch(f.b("compare.eq",[valid,f.c(1)]),"retained",Object.values(a),"unsupported",[a.s]);
a=f.block("retained",A("s node live kind p"));let row=f.call("retained_row",[a.s,a.node]);f.branch(f.b("compare.ne",[row,f.c(0)]),"retained_flag",[a.s,a.node,a.live,a.kind,a.p,row],"bad",[a.s]);
a=f.block("retained_flag",A("s node live kind p row"));let flag=f.call("so_uget",[a.s,f.u("int.add.wrap",[a.row,f.c(56)])]);f.branch(f.b("compare.le",[flag,f.c(1)]),"live",[a.s,a.node,a.live,a.kind,a.p],"unsupported",[a.s]);
a=f.block("live",A("s node live kind p"));let structural=f.b("compare.eq",[a.live,f.c(0)]),leaf=f.b("compare.eq",[a.kind,f.c(0)]);f.branch(f.b("bool.or",[structural,leaf]),"one",[],"freed",[a.s,a.node,a.kind,a.p]);
a=f.block("freed",A("s node kind p"));f.branch(f.b("compare.eq",[field(a.s,a.p,328),f.c(0)]),"dispatch",Object.values(a),"released",[a.s]);
a=f.block("dispatch",A("s node kind p"));f.branch(f.b("compare.eq",[a.kind,f.c(KIND)]),"mse_saved",[a.s,a.p],"matrix",[a.s,a.node,a.kind,a.p]);
a=f.block("mse_saved",A("s p"));let left=f.call("graph_saved_check",[a.s,field(a.s,a.p,280)]);f.branch(f.b("compare.eq",[left,f.c(1)]),"mse_right",Object.values(a),"zero",[]);
a=f.block("mse_right",A("s p"));f.ret(f.call("graph_saved_check",[a.s,field(a.s,a.p,288)]));
a=f.block("matrix",A("s node kind p"));f.branch(f.b("compare.eq",[a.kind,f.c(25)]),"matrix_check",[a.s,a.node],"linear",[a.s,a.node,a.kind,a.p]);
a=f.block("matrix_check",A("s node"));f.ret(f.call("f64mmad2806_preflight",[a.s,a.node]));
a=f.block("linear",A("s node kind p"));f.branch(f.b("compare.eq",[a.kind,f.c(63291)]),"linear_check",[a.s,a.node],"unary",[a.s,a.node,a.kind,a.p]);
a=f.block("linear_check",A("s node"));f.ret(f.call("linear_f64_bias_preflight",[a.s,a.node]));
a=f.block("unary",A("s node kind p"));let lower=f.b("compare.ge",[a.kind,f.c(12)]),upper=f.b("compare.le",[a.kind,f.c(15)]);f.branch(f.b("bool.and",[lower,upper]),"unary_check",[a.s,a.kind,a.p],"one",[]);
a=f.block("unary_check",A("s kind p"));let input=f.b("compare.eq",[a.kind,f.c(13)]),offset=f.op("u64","select",[input,f.c(280),f.c(296)]),at=f.u("int.add.wrap",[a.p,offset]),token=f.call("getw",[a.s,at]);f.ret(f.call("graph_saved_check",[a.s,token]));
f.block("one",[]);f.ret(f.c(1));f.block("zero",[]);f.ret(f.c(0));a=f.block("released",A("s"));f.ret(f.call("terror",[a.s,f.c(5)]));a=f.block("bad",A("s"));f.ret(f.call("terror",[a.s,f.c(9)]));a=f.block("unsupported",A("s"));f.ret(f.call("terror",[a.s,f.c(7)]));return f.end();}

function generateMseF64Make(B,KIND){
 const A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]),f=B("mse_f64_v1_make",A("s left right lanes"));
 const field=(s,p,o)=>f.call("getw",[s,f.u("int.add.wrap",[p,f.c(o)])]);
 let a=f.block("start");let okay=f.b("bool.or",[f.b("compare.eq",[a.lanes,f.c(4)]),f.b("compare.eq",[a.lanes,f.c(8)])]);
 f.branch(okay,"left",Object.values(a),"unsupported",[a.s]);
 a=f.block("left",A("s left right lanes"));let valid=f.call("mse_f64_v1_operand_valid",[a.s,a.left]);
 f.branch(f.b("compare.eq",[valid,f.c(1)]),"right",Object.values(a),"unsupported",[a.s]);
 a=f.block("right",A("s left right lanes"));valid=f.call("mse_f64_v1_operand_valid",[a.s,a.right]);
 f.branch(f.b("compare.eq",[valid,f.c(1)]),"shape",Object.values(a),"unsupported",[a.s]);
 a=f.block("shape",A("s left right lanes"));valid=f.call("gradient_shape_matches",[a.s,a.left,a.right]);
 f.branch(f.b("compare.eq",[valid,f.c(1)]),"layout",Object.values(a),"shape_error",[a.s]);
 a=f.block("layout",A("s left right lanes"));
 let left_contiguous=f.call("is_contiguous",[a.s,a.left]),right_contiguous=f.call("is_contiguous",[a.s,a.right]);
 okay=f.b("bool.and",[f.b("compare.eq",[left_contiguous,f.c(1)]),f.b("compare.eq",[right_contiguous,f.c(1)])]);
 f.branch(okay,"count",Object.values(a),"unsupported",[a.s]);
 a=f.block("count",A("s left right lanes"));let p=f.call("dptr",[a.s,a.left]),count=field(a.s,p,8);
 f.branch(f.b("compare.le",[count,f.c(16777216)]),"preflight",[...Object.values(a),count],"unsupported",[a.s]);
 a=f.block("preflight",A("s left right lanes count"));valid=f.call("mse_f64_v1_forward_graph",[a.s,a.left,a.right]);
 f.branch(f.b("compare.eq",[valid,f.c(1)]),"word",Object.values(a),"zero",[]);
 a=f.block("word",A("s left right lanes count"));let word=f.call("mse_f64_v1_mean_word",[a.s,a.left,a.right,a.count,a.lanes]);
 let status=f.call("getw",[a.s,f.c(0)]);f.branch(f.b("compare.eq",[status,f.c(0)]),"allocate",[a.s,a.left,a.right,a.lanes,word],"zero",[]);
 a=f.block("allocate",A("s left right lanes word"));
 let lp=f.call("dptr",[a.s,a.left]),rp=f.call("dptr",[a.s,a.right]),requires=f.u("bit.or",[field(a.s,lp,32),field(a.s,rp,32)]);
 let output=f.call("typed_descriptor",[a.s,f.c(0),f.c(0),requires,f.c(1),f.c(4)]);
 f.branch(f.b("compare.ne",[output,f.c(0)]),"store",[...Object.values(a),output],"zero",[]);
 a=f.block("store",A("s left right lanes word output"));let at=f.call("taddr",[a.s,a.output,f.c(0)]);f.call("typed_store",[a.s,at,f.c(8),a.word]);
 status=f.call("getw",[a.s,f.c(0)]);f.branch(f.b("compare.eq",[status,f.c(0)]),"record",[a.s,a.left,a.right,a.lanes,a.output],"zero",[]);
 a=f.block("record",A("s left right lanes output"));f.ret(f.call("mse_f64_v1_record",[a.s,a.output,a.left,a.right,a.lanes]));
 f.block("zero",[]);f.ret(f.c(0));a=f.block("unsupported",A("s"));f.ret(f.call("terror",[a.s,f.c(7)]));a=f.block("shape_error",A("s"));f.ret(f.call("terror",[a.s,f.c(2)]));return f.end();
}

function generateMseF64EdgesAndMark(B,KIND){const out={};const A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]);const field=(f,s,p,o)=>f.call("getw",[s,f.u("int.add.wrap",[p,f.c(o)])]);let f=B("mse_f64_v1_edges",A("s work marks node mode"));let a=f.block("start"),p=f.call("dptr",[a.s,a.node]),kind=field(f,a.s,p,40);f.branch(f.b("compare.eq",[kind,f.c(0)]),"one",[],"classify",[a.s,a.work,a.marks,a.node,a.mode,p,kind]);
a=f.block("classify",A("s work marks node mode p kind"));let binary=f.b("bool.or",[f.b("compare.eq",[a.kind,f.c(25)]),f.b("compare.eq",[a.kind,f.c(63291)])]);binary=f.b("bool.or",[binary,f.b("compare.eq",[a.kind,f.c(KIND)])]);f.branch(binary,"loop",[a.s,a.work,a.marks,a.node,a.mode,a.p,f.c(2),f.c(0)],"unary",Object.values(a));
a=f.block("unary",A("s work marks node mode p kind"));let unary=f.b("bool.and",[f.b("compare.ge",[a.kind,f.c(12)]),f.b("compare.le",[a.kind,f.c(15)])]);unary=f.b("bool.or",[unary,f.b("compare.eq",[a.kind,f.c(17)])]);unary=f.b("bool.or",[unary,f.b("compare.eq",[a.kind,f.c(44)])]);f.branch(unary,"loop",[a.s,a.work,a.marks,a.node,a.mode,a.p,f.c(1),f.c(0)],"bad",[a.s]);
a=f.block("loop",A("s work marks node mode p count i"));f.branch(f.b("compare.lt",[a.i,a.count]),"flag",Object.values(a),"one",[]);
a=f.block("flag",A("s work marks node mode p count i"));let at=f.u("int.add.wrap",[a.p,f.u("int.add.wrap",[f.c(72),f.u("int.mul.wrap",[a.i,f.c(8)])])]),flag=f.call("getw",[a.s,at]);f.branch(f.b("compare.eq",[flag,f.c(1)]),"edge",Object.values(a),"skip",Object.values(a));
a=f.block("edge",A("s work marks node mode p count i"));at=f.u("int.add.wrap",[a.p,f.u("int.add.wrap",[f.c(48),f.u("int.mul.wrap",[a.i,f.c(8)])])]);let parent=f.call("getw",[a.s,at]),ok=f.call("ranknf64partial_edge",[a.s,a.work,a.marks,a.node,parent,a.mode]);f.branch(f.b("compare.eq",[ok,f.c(1)]),"skip",Object.values(a),"zero",[]);
a=f.block("skip",A("s work marks node mode p count i"));f.jump("loop",[a.s,a.work,a.marks,a.node,a.mode,a.p,a.count,f.u("int.add.wrap",[a.i,f.c(1)])]);f.block("one",[]);f.ret(f.c(1));f.block("zero",[]);f.ret(f.c(0));a=f.block("bad",A("s"));f.ret(f.call("terror",[a.s,f.c(7)]));out.edges=f.end();
f=B("mse_f64_v1_mark",A("s work marks root live"));a=f.block("start");let markAt=f.u("int.add.wrap",[a.marks,f.u("int.mul.wrap",[a.root,f.c(8)])]);f.call("putw",[a.s,markAt,f.c(1)]);f.jump("loop",[a.s,a.work,a.marks,a.root,a.live,f.c(0)]);
a=f.block("loop",A("s work marks node live count"));f.branch(f.b("compare.eq",[a.node,f.c(0)]),"done",[a.count],"marked",Object.values(a));
a=f.block("marked",A("s work marks node live count"));markAt=f.u("int.add.wrap",[a.marks,f.u("int.mul.wrap",[a.node,f.c(8)])]);let marked=f.call("getw",[a.s,markAt]);f.branch(f.b("compare.eq",[marked,f.c(1)]),"check",Object.values(a),"next",Object.values(a));
a=f.block("check",A("s work marks node live count"));let good=f.call("mse_f64_v1_check",[a.s,a.node,a.live]);f.branch(f.b("compare.eq",[good,f.c(1)]),"edges",Object.values(a),"zero",[]);
a=f.block("edges",A("s work marks node live count"));good=f.call("mse_f64_v1_edges",[a.s,a.work,a.marks,a.node,f.c(0)]);f.branch(f.b("compare.eq",[good,f.c(1)]),"next",[a.s,a.work,a.marks,a.node,a.live,f.u("int.add.wrap",[a.count,f.c(1)])],"zero",[]);
a=f.block("next",A("s work marks node live count"));f.jump("loop",[a.s,a.work,a.marks,f.u("int.sub.wrap",[a.node,f.c(1)]),a.live,a.count]);a=f.block("done",A("count"));f.ret(a.count);f.block("zero",[]);f.ret(f.c(0));out.mark=f.end();return out;}

function generateMseF64PairApplications(B,KIND){
 const out={},A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]);
 const field=(f,s,p,o)=>f.call("getw",[s,f.u("int.add.wrap",[p,f.c(o)])]);
 let f=B("mse_f64_v1_deposit_pair",A("s gradients root left right lg rg")),a=f.block("start");
 let ok=f.call("ranknf64partialversion_deposit",[a.s,a.gradients,a.root,a.left,a.lg,f.c(1)]);
 f.branch(f.b("compare.eq",[ok,f.c(1)]),"right",[a.s,a.gradients,a.root,a.right,a.rg],"zero",[]);
 a=f.block("right",A("s gradients root right rg"));f.ret(f.call("ranknf64partialversion_deposit",[a.s,a.gradients,a.root,a.right,a.rg,f.c(1)]));
 f.block("zero",[]);f.ret(f.c(0));out.deposit_pair=f.end();
 for(const mode of ["mse","bias","matrix"]){
  f=B("mse_f64_v1_apply_"+mode,A("s gradients root node gradient"));a=f.block("start");
  let p=f.call("dptr",[a.s,a.node]),left=field(f,a.s,p,48),right=field(f,a.s,p,56),flag=field(f,a.s,p,72);
  f.branch(f.b("compare.eq",[flag,f.c(1)]),"left",[a.s,a.gradients,a.root,a.node,a.gradient,left,right],"right_flag",[a.s,a.gradients,a.root,a.node,a.gradient,left,right,f.c(0)]);
  a=f.block("left",A("s gradients root node gradient left right"));
  let lg=mode==="mse"?f.call("mse_f64_v1_contribution",[a.s,a.left,a.right,a.gradient,f.c(0)]):mode==="bias"?f.call("f64inplacead_gradient_copy",[a.s,a.left,a.gradient,f.c(2)]):f.call("f64mmad2806_zeros_like",[a.s,a.left]);
  f.branch(f.b("compare.ne",[lg,f.c(0)]),"right_flag",[a.s,a.gradients,a.root,a.node,a.gradient,a.left,a.right,lg],"zero",[]);
  a=f.block("right_flag",A("s gradients root node gradient left right lg"));p=f.call("dptr",[a.s,a.node]);flag=field(f,a.s,p,80);
  f.branch(f.b("compare.eq",[flag,f.c(1)]),"right",Object.values(a),"computed",[...Object.values(a),f.c(0)]);
  a=f.block("right",A("s gradients root node gradient left right lg"));
  if(mode==="bias"){
   const rank=field(f,a.s,f.call("dptr",[a.s,a.node]),0);
   f.branch(f.b("compare.eq",[rank,f.c(1)]),"copy_bias",Object.values(a),"reduce_bias",Object.values(a));
   let b=f.block("copy_bias",A("s gradients root node gradient left right lg"));
   const rg=f.call("f64inplacead_gradient_copy",[b.s,b.right,b.gradient,f.c(2)]);
   f.branch(f.b("compare.ne",[rg,f.c(0)]),"computed",[...Object.values(b),rg],"zero",[]);
   b=f.block("reduce_bias",A("s gradients root node gradient left right lg"));
   const reduced=f.call("linear_f64_bias_reduce",[b.s,b.node,b.gradient]);
   f.branch(f.b("compare.ne",[reduced,f.c(0)]),"computed",[...Object.values(b),reduced],"zero",[]);
  }else{
   const rg=mode==="mse"?f.call("mse_f64_v1_contribution",[a.s,a.left,a.right,a.gradient,f.c(1)]):f.call("f64mmad2806_zeros_like",[a.s,a.right]);
   f.branch(f.b("compare.ne",[rg,f.c(0)]),"computed",[...Object.values(a),rg],"zero",[]);
  }
  a=f.block("computed",A("s gradients root node gradient left right lg rg"));
  if(mode==="matrix"){
   const computed=f.call("f64mmad2806_vjp",[a.s,a.node,a.gradient,a.lg,a.rg]);
   f.branch(f.b("compare.eq",[computed,f.c(1)]),"contract",Object.values(a),"zero",[]);
   a=f.block("contract",A("s gradients root node gradient left right lg rg"));
   const cr=f.call("f64mmad2806_right_contract",[a.s,a.node,a.rg]);
   const okay=f.b("bool.or",[f.b("compare.eq",[a.rg,f.c(0)]),f.b("compare.ne",[cr,f.c(0)])]);
   f.branch(okay,"deposit",[a.s,a.gradients,a.root,a.left,a.right,a.lg,cr],"zero",[]);
  }else f.jump("deposit",[a.s,a.gradients,a.root,a.left,a.right,a.lg,a.rg]);
  a=f.block("deposit",A("s gradients root left right lg rg"));
  f.ret(f.call("mse_f64_v1_deposit_pair",Object.values(a)));
  f.block("zero",[]);f.ret(f.c(0));
  out["apply_"+mode]=f.end();
 }
 return out;
}

function generateMseF64Apply(B,KIND){
 const out={},A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]);
 const field=(f,s,p,o)=>f.call("getw",[s,f.u("int.add.wrap",[p,f.c(o)])]);
 let f=B("mse_f64_v1_apply_unary",A("s gradients root node gradient")),a=f.block("start");
 const p=f.call("dptr",[a.s,a.node]),parent=field(f,a.s,p,48);
 const result=f.call("f64mixed3128_linear_step",[a.s,a.node,a.gradient,f.c(1)]);
 f.branch(f.b("compare.ne",[result,f.c(0)]),"deposit",[a.s,a.gradients,a.root,parent,result],"zero",[]);
 a=f.block("deposit",A("s gradients root parent contribution"));f.ret(f.call("ranknf64partialversion_deposit",[a.s,a.gradients,a.root,a.parent,a.contribution,f.c(1)]));
 f.block("zero",[]);f.ret(f.c(0));out.apply_unary=f.end();
 f=B("mse_f64_v1_apply",A("s gradients root node gradient"));a=f.block("start");
 const checked=f.call("mse_f64_v1_check",[a.s,a.node,f.c(1)]);
 f.branch(f.b("compare.eq",[checked,f.c(1)]),"classify",Object.values(a),"zero",[]);
 a=f.block("classify",A("s gradients root node gradient"));let row=f.call("dptr",[a.s,a.node]),kind=field(f,a.s,row,40);
 f.branch(f.b("compare.eq",[kind,f.c(0)]),"leaf",[a.s,a.node,a.gradient,row],"retained",[...Object.values(a),kind]);
 a=f.block("leaf",A("s node gradient p"));let requires=field(f,a.s,a.p,32);
 f.branch(f.b("compare.eq",[requires,f.c(0)]),"one",[],"accumulate",[a.s,a.node,a.gradient]);
 a=f.block("accumulate",A("s node gradient"));f.ret(f.call("ranknf64partialversion_leaf",Object.values(a)));
 a=f.block("retained",A("s gradients root node gradient kind"));let captured=f.call("f64binaryad_retain",[a.s,a.node,a.gradient]);
 f.branch(f.b("compare.eq",[captured,f.c(1)]),"mse",Object.values(a),"zero",[]);
 a=f.block("mse",A("s gradients root node gradient kind"));
 f.branch(f.b("compare.eq",[a.kind,f.c(KIND)]),"mse_apply",[a.s,a.gradients,a.root,a.node,a.gradient],"bias",Object.values(a));
 a=f.block("mse_apply",A("s gradients root node gradient"));f.ret(f.call("mse_f64_v1_apply_mse",Object.values(a)));
 a=f.block("bias",A("s gradients root node gradient kind"));
 f.branch(f.b("compare.eq",[a.kind,f.c(63291)]),"bias_apply",[a.s,a.gradients,a.root,a.node,a.gradient],"matrix",Object.values(a));
 a=f.block("bias_apply",A("s gradients root node gradient"));f.ret(f.call("mse_f64_v1_apply_bias",Object.values(a)));
 a=f.block("matrix",A("s gradients root node gradient kind"));
 f.branch(f.b("compare.eq",[a.kind,f.c(25)]),"matrix_apply",[a.s,a.gradients,a.root,a.node,a.gradient],"unary",Object.values(a));
 a=f.block("matrix_apply",A("s gradients root node gradient"));f.ret(f.call("mse_f64_v1_apply_matrix",Object.values(a)));
 a=f.block("unary",A("s gradients root node gradient kind"));
 let selected=f.b("bool.and",[f.b("compare.ge",[a.kind,f.c(12)]),f.b("compare.le",[a.kind,f.c(15)])]);
 selected=f.b("bool.or",[selected,f.b("compare.eq",[a.kind,f.c(17)])]);selected=f.b("bool.or",[selected,f.b("compare.eq",[a.kind,f.c(44)])]);
 f.branch(selected,"unary_apply",[a.s,a.gradients,a.root,a.node,a.gradient],"unsupported",[a.s]);
 a=f.block("unary_apply",A("s gradients root node gradient"));f.ret(f.call("mse_f64_v1_apply_unary",Object.values(a)));
 f.block("one",[]);f.ret(f.c(1));f.block("zero",[]);f.ret(f.c(0));a=f.block("unsupported",A("s"));f.ret(f.call("terror",[a.s,f.c(7)]));
 out.apply=f.end();return out;
}

function generateMseF64WorkAndPreflight(B,KIND){
 const out={},A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]);
 const add=(f,a,n)=>f.u("int.add.wrap",[a,f.c(n)]);
 let f=B("mse_f64_v1_work",A("s root")),a=f.block("start");
 let okay=f.b("bool.and",[f.b("compare.gt",[a.root,f.c(0)]),f.b("compare.lt",[a.root,f.c("461168601842738788")])]);
 f.branch(okay,"allocate",Object.values(a),"capacity",[a.s]);
 a=f.block("allocate",A("s root"));
 const slots=f.u("int.add.wrap",[a.root,f.c(1)]),bytes=f.u("int.add.wrap",[f.c(56),f.u("int.mul.wrap",[slots,f.c(40)])]);
 const work=f.call("alloc",[a.s,bytes]),status=f.call("getw",[a.s,f.c(0)]);
 f.branch(f.b("compare.eq",[status,f.c(0)]),"zero_words",[a.s,a.root,work,bytes,f.c(0)],"zero",[]);
 a=f.block("zero_words",A("s root work bytes offset"));f.branch(f.b("compare.lt",[a.offset,a.bytes]),"zero_word",Object.values(a),"bind",[a.s,a.root,a.work]);
 a=f.block("zero_word",A("s root work bytes offset"));f.call("putw",[a.s,f.u("int.add.wrap",[a.work,a.offset]),f.c(0)]);
 f.jump("zero_words",[a.s,a.root,a.work,a.bytes,f.u("int.add.wrap",[a.offset,f.c(8)])]);
 a=f.block("bind",A("s root work"));f.call("putw",[a.s,add(f,a.work,8),a.root]);f.ret(a.work);
 f.block("zero",[]);f.ret(f.c(0));a=f.block("capacity",A("s"));f.ret(f.call("terror",[a.s,f.c(3)]));out.work=f.end();
 f=B("mse_f64_v1_forward_graph",A("s left right"));a=f.block("start");const root=f.op("u64","select",[f.b("compare.gt",[a.left,a.right]),a.left,a.right]);let w=f.call("mse_f64_v1_work",[a.s,root]);
 f.branch(f.b("compare.ne",[w,f.c(0)]),"mark",[a.s,a.left,a.right,root,w],"zero",[]);
 a=f.block("mark",A("s left right root work"));
 let hold=f.call("getw",[a.s,f.c(80)]),count=f.u("int.add.wrap",[a.root,f.c(1)]),marks=f.u("int.add.wrap",[a.work,f.u("int.add.wrap",[f.c(24),f.u("int.mul.wrap",[count,f.c(24)])])]);
 for(const n of [a.left,a.right])f.call("putw",[a.s,f.u("int.add.wrap",[marks,f.u("int.mul.wrap",[n,f.c(8)])]),f.c(1)]);
 let checked=f.call("mse_f64_v1_mark",[a.s,a.work,marks,a.root,f.c(0)]);
 f.branch(f.b("compare.ne",[checked,f.c(0)]),"release",[a.s,hold],"zero",[]);
 a=f.block("release",A("s hold"));f.ret(f.call("hold_release",Object.values(a)));
 f.block("zero",[]);f.ret(f.c(0));out.forward_graph=f.end();
 f=B("mse_f64_v1_preflight",A("s node"));a=f.block("start");let v=f.call("mse_f64_v1_node_valid",[a.s,a.node]);
 f.branch(f.b("compare.eq",[v,f.c(1)]),"allocate",Object.values(a),"bad",[a.s]);
 a=f.block("allocate",A("s node"));w=f.call("mse_f64_v1_work",[a.s,a.node]);f.branch(f.b("compare.ne",[w,f.c(0)]),"mark",[a.s,a.node,w],"zero",[]);
 a=f.block("mark",A("s node work"));hold=f.call("getw",[a.s,f.c(80)]);count=f.u("int.add.wrap",[a.node,f.c(1)]);marks=f.u("int.add.wrap",[a.work,f.u("int.add.wrap",[f.c(24),f.u("int.mul.wrap",[count,f.c(24)])])]);
 checked=f.call("mse_f64_v1_mark",[a.s,a.work,marks,a.node,f.c(1)]);
 f.branch(f.b("compare.ne",[checked,f.c(0)]),"release",[a.s,hold],"zero",[]);
 a=f.block("release",A("s hold"));f.ret(f.call("hold_release",Object.values(a)));
 f.block("zero",[]);f.ret(f.c(0));a=f.block("bad",A("s"));f.ret(f.call("terror",[a.s,f.c(7)]));out.preflight=f.end();
 return out;
}

function generateMseF64Backward(B,KIND){
 const A=s=>s.split(" ").map(k=>[k,k==="s"?"mutbuf":"u64"]),f=B("mse_f64_v1_backward",A("s node seed retain"));
 let a=f.block("start"),valid=f.call("mse_f64_v1_node_valid",[a.s,a.node]);
 f.branch(f.b("compare.eq",[valid,f.c(1)]),"flags",Object.values(a),"unsupported",[a.s]);
 a=f.block("flags",A("s node seed retain"));
 f.branch(f.b("compare.le",[a.retain,f.c(1)]),"seed_kind",Object.values(a),"flag_error",[a.s]);
 a=f.block("seed_kind",A("s node seed retain"));
 f.branch(f.b("compare.eq",[a.seed,f.c(0)]),"allocate",Object.values(a),"seed_live",Object.values(a));
 a=f.block("seed_live",A("s node seed retain"));valid=f.call("valid",[a.s,a.seed]);
 f.branch(f.b("compare.ne",[valid,f.c(0)]),"seed_shape",Object.values(a),"shape_error",[a.s]);
 a=f.block("seed_shape",A("s node seed retain"));
 const shape=f.call("gradient_shape_matches",[a.s,a.node,a.seed]),dtype=f.call("tensor_dtype",[a.s,a.seed]);
 const matches=f.b("bool.and",[f.b("compare.eq",[shape,f.c(1)]),f.b("compare.eq",[dtype,f.c(4)])]);
 f.branch(matches,"allocate",Object.values(a),"shape_error",[a.s]);
 a=f.block("allocate",A("s node seed retain"));const work=f.call("mse_f64_v1_work",[a.s,a.node]);
 f.branch(f.b("compare.ne",[work,f.c(0)]),"mark",[...Object.values(a),work],"zero",[]);
 a=f.block("mark",A("s node seed retain work"));
 const hold=f.call("getw",[a.s,f.c(80)]),slots=f.u("int.add.wrap",[a.node,f.c(1)]);
 const grads=f.u("int.add.wrap",[a.work,f.u("int.add.wrap",[f.c(24),f.u("int.mul.wrap",[slots,f.c(16)])])]);
 const marks=f.u("int.add.wrap",[grads,f.u("int.mul.wrap",[slots,f.c(8)])]);
 const trace=f.u("int.add.wrap",[a.work,f.u("int.add.wrap",[f.c(24),f.u("int.mul.wrap",[slots,f.c(40)])])]);
 const expected=f.call("mse_f64_v1_mark",[a.s,a.work,marks,a.node,f.c(1)]);
 f.branch(f.b("compare.ne",[expected,f.c(0)]),"seed_make",[a.s,a.node,a.seed,a.retain,a.work,hold,grads,marks,trace,expected],"zero",[]);
 a=f.block("seed_make",A("s node seed retain work hold grads marks trace expected"));
 const privateSeed=f.call("f64ad_seed",[a.s,a.node,a.seed]);
 f.branch(f.b("compare.ne",[privateSeed,f.c(0)]),"deposit",[a.s,a.node,a.retain,a.work,a.hold,a.grads,a.marks,a.trace,a.expected,privateSeed],"zero",[]);
 a=f.block("deposit",A("s node retain work hold grads marks trace expected privateSeed"));
 const stored=f.call("ranknf64partialversion_deposit",[a.s,a.grads,a.node,a.node,a.privateSeed,f.c(0)]);
 f.branch(f.b("compare.eq",[stored,f.c(1)]),"push",[a.s,a.node,a.retain,a.work,a.hold,a.grads,a.marks,a.trace,a.expected],"zero",[]);
 a=f.block("push",A("s node retain work hold grads marks trace expected"));
 const pushed=f.call("partial_push",[a.s,a.work,a.node]);
 f.branch(f.b("compare.eq",[pushed,f.c(1)]),"run",Object.values(a),"zero",[]);
 a=f.block("run",A("s node retain work hold grads marks trace expected"));
 const completed=f.call("mse_f64_v1_run",[a.s,a.s,a.trace,a.work,a.grads,a.marks,a.node,a.retain,a.expected]);
 const status=f.call("getw",[a.s,f.c(0)]);
 const okay=f.b("bool.and",[f.b("compare.eq",[completed,f.c(1)]),f.b("compare.eq",[status,f.c(0)])]);
 f.branch(okay,"clear",[a.s,a.node,a.hold,a.grads],"zero",[]);
 a=f.block("clear",A("s node hold grads"));const clear=f.call("ranknf64partial_clear",[a.s,a.grads,a.node]);
 f.branch(f.b("compare.eq",[clear,f.c(1)]),"release",[a.s,a.hold],"zero",[]);
 a=f.block("release",A("s hold"));f.ret(f.call("hold_release",Object.values(a)));
 f.block("zero",[]);f.ret(f.c(0));a=f.block("unsupported",A("s"));f.ret(f.call("terror",[a.s,f.c(7)]));a=f.block("shape_error",A("s"));f.ret(f.call("terror",[a.s,f.c(2)]));a=f.block("flag_error",A("s"));f.ret(f.call("terror",[a.s,f.c(4)]));return f.end();
}

function createMseF64SavedQueueComponent(U,T){
 function generate(input){
  if(input.schema!=="heptatorch.f64-mse.saved-queue-input.v1"||input.source_only!==true||input.kind!==63292)throw Error("fixed SOURCE input and kind");
  const functions=generateMseF64WordAndContribution(hiaBuilder);
  functions.cascade=generateMseF64Cascade(hiaBuilder);functions.group=generateMseF64Group(hiaBuilder);functions.mean=generateMseF64Mean(hiaBuilder);
  Object.assign(functions,generateMseF64OperandAndNode(hiaBuilder,input.kind));
  functions.record=generateMseF64Record(hiaBuilder,input.kind);functions.check=generateMseF64Check(hiaBuilder,input.kind);functions.make=generateMseF64Make(hiaBuilder,input.kind);
  Object.assign(functions,generateMseF64EdgesAndMark(hiaBuilder,input.kind),generateMseF64PairApplications(hiaBuilder,input.kind),generateMseF64Apply(hiaBuilder,input.kind),generateMseF64WorkAndPreflight(hiaBuilder,input.kind));
  const original=input.original_partial_run;
  const oid=U.identity(original.body);if(oid.bytes!==original.identity.bytes||oid.sha256!==original.identity.sha256)throw Error("whole original run");
  const edits=[["fn ranknf64partial_run(","fn mse_f64_v1_run("],['"function":"ranknf64partial_apply"','"function":"mse_f64_v1_apply"'],['"function":"ranknf64partial_edges"','"function":"mse_f64_v1_edges"']];
  let run=original.body;for(const[b,a]of edits){if(run.split(b).length!==2)throw Error("one complete run edit");run=run.replace(b,a);}let reverse=run;for(const[b,a]of[...edits].reverse()){if(reverse.split(a).length!==2)throw Error("one complete run inverse");reverse=reverse.replace(a,b);}if(reverse!==original.body)throw Error("whole original run inverse");
  functions.run=run;functions.backward=generateMseF64Backward(hiaBuilder,input.kind);
  const hia="hia-asm.v1 hepta.hia.program.v8 mse_f64_mean_saved_queue_v1\n"+Object.values(functions).join("");
  const id=U.identity(hia);if(id.bytes!==input.expected_component.bytes||id.sha256!==input.expected_component.sha256)throw Error("whole candidate HIA identity");
  const seen=new Set();for(const d of input.complete_direct_callees){const got=U.identity(d.body);if(seen.has(d.name)||got.bytes!==d.identity.bytes||got.sha256!==d.identity.sha256||d.end-d.offset!==got.bytes)throw Error("whole unique direct callee "+d.name);seen.add(d.name);if(!input.global_exports[d.name]||input.global_exports[d.name]!==d.unit.name)throw Error("actual global exported provider "+d.name);}
  const getw=input.complete_direct_callees.find(d=>d.name==="getw");if(getw.unit.name!=="main_callforward_3908_v1_03"||getw.identity.sha256!=="ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a")throw Error("global object-address getw body");
  const review=verifyMseArithmeticSources(functions,input.complete_direct_callees,T,U);
  return JSON.stringify({schema:"heptatorch.f64-mse.saved-queue-result.v1",source_only:true,hia,identity:id,functions,run_inverse:{complete_before:original.body,complete_after:run,edits:edits.map(([before,after])=>({before,after})),whole_inverse_equal:true},review,qualification:{actual_CPython:false,actual_native:false,actual_Torch:false,public_opcode16:"UNCHANGED",global_AD_dispatch:"NOT_YET_PATCHED",CPU_lane_profile:"UNBOUND_4_OR_8_EXPLICIT_PRIVATE_PARAMETER",full_module_DAG_and_limits:"PENDING_ROOT_COMPLETE_IMAGE_COMPOSITION"}},null,2)+"\n";
 }
 return {generate};
}
