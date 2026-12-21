function createMseHiaFlowInterpreter(hia,external){
 const functions={};let current,block,calls=0;
 for(const line of hia.split("\n")){
  let m=/^fn (\w+)\([^)]*\) -> \([^)]*\) effects\([^)]*\) entry\((\w+)\)$/.exec(line);
  if(m){current={name:m[1],entry:m[2],blocks:{}};functions[m[1]]=current;continue;}
  m=/^block (\w+)\(([^)]*)\)$/.exec(line);if(m){block={args:m[2]?m[2].split(",").map(x=>x.split(":")[0]):[],lines:[]};current.blocks[m[1]]=block;continue;}
  if(current&&line.trim()&&line!=="end")block.lines.push(line.trim());
 }
 function run(name,args,budget={n:1000000}){
  calls++;if(!functions[name])return external(name,args);
  const fn=functions[name];let label=fn.entry,vals=args;
  while(true){
   if(--budget.n<0)throw Error("finite SOURCE model budget");
   const b=fn.blocks[label],vars=Object.fromEntries(b.args.map((n,i)=>[n,vals[i]]));let jumped=false;
   const read=s=>s?s.split(",").map(x=>{if(!Object.hasOwn(vars,x))throw Error("unbound "+x);return vars[x];}):[];
   for(const line of b.lines){
    let m=/^(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/.exec(line);
    if(m){
     const[,n,type,op,as,md]=m,x=read(as);let y;
     if(op==="const")y=BigInt(md.slice(9,-1));
     else if(op==="call")y=run(JSON.parse(md).function,x,budget);
     else if(op==="select")y=x[0]?x[1]:x[2];
     else if(op==="bool.and")y=x[0]&&x[1];else if(op==="bool.or")y=x[0]||x[1];
     else if(op==="compare.eq")y=x[0]===x[1];else if(op==="compare.ne")y=x[0]!==x[1];
     else if(op==="compare.lt")y=x[0]<x[1];else if(op==="compare.le")y=x[0]<=x[1];else if(op==="compare.gt")y=x[0]>x[1];else if(op==="compare.ge")y=x[0]>=x[1];
     else if(op==="int.add.wrap")y=BigInt.asUintN(64,x[0]+x[1]);else if(op==="int.sub.wrap")y=BigInt.asUintN(64,x[0]-x[1]);else if(op==="int.mul.wrap")y=BigInt.asUintN(64,x[0]*x[1]);
     else if(op==="int.div.checked"){if(x[1]===0n)throw Error("zero integer divisor");y=x[0]/x[1];}
     else if(op==="int.shr.checked")y=x[0]>>x[1];else if(op==="int.shl.checked")y=BigInt.asUintN(64,x[0]<<x[1]);
     else if(op==="bit.and")y=x[0]&x[1];else if(op==="bit.or")y=x[0]|x[1];else throw Error("unknown operation "+op);
     vars[n]=y;continue;
    }
    m=/^jump (\w+)\(([^)]*)\)$/.exec(line);if(m){label=m[1];vals=read(m[2]);jumped=true;break;}
    m=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);if(m){const yes=vars[m[1]];label=yes?m[2]:m[4];vals=read(yes?m[3]:m[5]);jumped=true;break;}
    m=/^ret\((\w+)\)$/.exec(line);if(m)return vars[m[1]];
    throw Error("invalid model line "+line);
   }if(!jumped)throw Error("unterminated block");
  }
 }
 return {run,calls:()=>calls,function_names:Object.keys(functions)};
}

function createMseFlowState(){
 const S={mem:new Map(),nodes:new Map(),saved:new Map(),trace:[],next:100n,nextMemory:0x30000000n,lastHold:0n,holds:new Map(),heap:[],work:null,fault:null,gradientWrites:0,allocationCount:0,error:0n};
 const bits=n=>{const a=new ArrayBuffer(8),v=new DataView(a);v.setFloat64(0,n,true);return v.getBigUint64(0,true);};
 const value=n=>{const a=new ArrayBuffer(8),v=new DataView(a);v.setBigUint64(0,n,true);return v.getFloat64(0,true);};
 const addr=n=>0x10000000n+n*1024n;
 function get(p){if(p===0n)return S.error;if(p===80n)return S.lastHold;return S.mem.get(p)||0n;}
 function put(p,v){if(p===0n)S.error=v;else S.mem.set(p,v);return 1n;}
 function fld(n,o){return get(addr(BigInt(n))+BigInt(o));}
 function set(n,o,v){return put(addr(BigInt(n))+BigInt(o),BigInt(v));}
 function node(id,values,opts={}){
  id=BigInt(id);const rank=opts.rank===undefined?1:opts.rank,shape=opts.shape|| (rank===0?[]:[values.length]);
  const N={id,values:values.map(x=>typeof x==="bigint"?x:bits(x)),shape,contiguous:opts.contiguous!==false,valid:true,grad:null};S.nodes.set(id,N);
  for(const [o,v]of Object.entries({0:rank,8:values.length,32:opts.requires===undefined?1:opts.requires,40:opts.kind||0,48:opts.left||0,56:opts.right||0,64:id,72:opts.leftFlag===undefined?(opts.left?1:0):opts.leftFlag,80:opts.rightFlag===undefined?(opts.right?1:0):opts.rightFlag,168:opts.lanes||0,192:id+10000n,200:opts.private?2:0,208:opts.private?0:1,216:id+20000n,224:id+30000n,240:1,280:opts.savedLeft||0,288:opts.savedRight||0,296:opts.savedOutput||0,304:1,312:opts.private?0:1,320:id+40000n,328:opts.freed||0,576:4}))set(id,o,v);
  shape.forEach((v,i)=>set(id,96+8*i,v));return id;
 }
 function gradient(target,values){const n=S.next++,t=S.nodes.get(target);node(n,values,{rank:t.shape.length,shape:t.shape,requires:0,private:true});S.allocationCount++;S.trace.push(["gradient",String(target),String(n)]);return n;}
 function shapeEq(a,b){return JSON.stringify(S.nodes.get(a)?.shape)===JSON.stringify(S.nodes.get(b)?.shape);}
 return {S,bits,value,addr,get,put,fld,set,node,gradient,shapeEq};
}

function mseExplicitExternalModels(M,name,args){
 const {S,bits,value,addr,get,put,fld,set,node,gradient,shapeEq}=M;
 if(!["getw","putw","dptr","so_uget","tget","taddr","typed_store","integer_i64_to_f64","half_mul_f64","half_div_f64","add64","half_addsub_f64"].includes(name)&&!/^main3884calls_getw_/.test(name))S.trace.push([name,...args.map(x=>typeof x==="bigint"?String(x):"state")]);
 const [s,a,b,c,d,e]=args;
 if(name==="getw"||/^main3884calls_getw_/.test(name))return get(a);
 if(name==="putw")return put(a,b);
 if(name==="dptr")return addr(a);
 if(name==="terror"){S.error=S.error||a;return 0n;}
 if(name==="f64ad_geometry")return S.nodes.has(a)&&S.nodes.get(a).valid&&fld(a,576)===4n&&fld(a,0)<=4n&&fld(a,304)===1n?1n:0n;
 if(name==="f64ad_binding_valid")return 1n;
 if(name==="f64binaryad_previous_f64ad_node_valid")return S.nodes.has(a)&&[0n,12n,13n,14n,15n].includes(fld(a,40))?1n:0n;
 if(name==="f64mmad2806_node_valid")return fld(a,40)===25n?1n:0n;
 if(name==="linear_f64_bias_node_valid")return fld(a,40)===63291n?1n:0n;
 if(name==="f64permview_valid_v1")return fld(a,40)===44n?1n:0n;
 if(name==="f64cloneview_parent_v1")return fld(a,40)===17n?1n:0n;
 if(name==="gradient_shape_matches"||name==="ranknmmad3128_shape_equal")return shapeEq(a,b)?1n:0n;
 if(name==="is_contiguous")return S.nodes.get(a)?.contiguous?1n:0n;
 if(name==="f64ad_saved_valid"){const x=S.saved.get(a);return x&&x.parent===b?1n:0n;}
 if(name==="retained_row")return addr(a)+800n;
 if(name==="so_uget")return get(a);
 if(name==="graph_saved_check"){const row=S.saved.get(a);if(!row||!row.valid){S.error=6n;return 0n;}return 1n;}
 if(name==="f64mmad2806_preflight"||name==="linear_f64_bias_preflight"){if(S.fault==="parent:"+a){S.error=5n;return 0n;}return 1n;}
 if(name==="alloc"){const p=S.nextMemory;S.nextMemory+=a+16n;S.lastHold++;S.holds.set(S.lastHold,p);S.work=p;return p;}
 if(name==="hold_release"){if(!S.holds.has(a)){S.error=9n;return 0n;}S.holds.delete(a);return 1n;}
 if(name==="valid")return S.nodes.has(a)&&S.nodes.get(a).valid?a:0n;
 if(name==="tensor_dtype")return fld(a,576);
 if(name==="f64ad_empty_like"||name==="f64mmad2806_zeros_like"){
  if(S.fault==="allocate:"+a){S.error=3n;return 0n;}return gradient(a,S.nodes.get(a).values.map(()=>0n));
 }
 if(name==="integer_i64_to_f64")return bits(Number(s));
 if(name==="half_mul_f64")return bits(value(s)*value(a));
 if(name==="half_div_f64")return bits(value(s)/value(a));
 if(name==="add64")return bits(value(s)+value(a));
 if(name==="half_addsub_f64")return bits(b===2n?value(s)-value(a):value(s)+value(a));
 if(name==="tget")return S.nodes.get(a).values[Number(b)];
 if(name==="taddr")return 0x40000000n+a*0x100000n+b*8n;
 if(name==="typed_store"){const delta=a-0x40000000n,n=delta/0x100000n,index=(delta%0x100000n)/8n;S.nodes.get(n).values[Number(index)]=c;return 1n;}
 if(name==="f64ad_seed"||name==="f64inplacead_gradient_copy"){const vals=b===0n?S.nodes.get(a).values.map(()=>bits(1)):S.nodes.get(b).values.slice();return gradient(a,vals);}
 if(name==="linear_f64_bias_reduce"){const target=fld(a,56);return gradient(target,S.nodes.get(b).values.slice());}
 if(name==="f64mmad2806_vjp"){
  const left=fld(a,48),right=fld(a,56),g=S.nodes.get(b).values[0],l=S.nodes.get(left).values[0],r=S.nodes.get(right).values[0];
  if(c)S.nodes.get(c).values=[bits(value(g)*value(r))];if(d)S.nodes.get(d).values=[bits(value(g)*value(l))];return 1n;
 }
 if(name==="f64mmad2806_right_contract")return b;
 if(name==="f64mixed3128_linear_step")return gradient(fld(a,48),S.nodes.get(b).values.slice());
 if(name==="f64binaryad_retain")return 1n;
 if(name==="ranknf64partial_edge"){
  const [,,marks,child,parent,mode]=args;
  if(!(parent>0n&&parent<child)){S.error=9n;return 0n;}
  const at=marks+8n*parent,dep=a+24n+8n*parent;
  if(mode===0n){put(at,1n);put(dep,get(dep)+1n);}
  else{const prior=get(dep);if(prior===0n){S.error=9n;return 0n;}put(dep,prior-1n);if(prior===1n){S.heap.push(parent);put(a,BigInt(S.heap.length));}}return 1n;
 }
 if(name==="partial_push"){S.heap.push(b);put(a,BigInt(S.heap.length));return 1n;}
 if(name==="partial_pop"){S.heap.sort((x,y)=>x>y?-1:x<y?1:0);const n=S.heap.shift()||0n;put(a,BigInt(S.heap.length));return n;}
 if(name==="ranknf64partialversion_deposit"){
  const gradients=a,target=c,incoming=d;if(incoming===0n)return 1n;
  const at=gradients+8n*target,prior=get(at);
  if(prior!==0n){S.nodes.get(prior).values=S.nodes.get(prior).values.map((w,i)=>bits(value(w)+value(S.nodes.get(incoming).values[i])));set(incoming,200,0);}
  else{put(at,incoming);set(incoming,200,1);}return 1n;
 }
 if(name==="f64binaryad_computed_leaf"||name==="ranknf64partialversion_leaf"){S.gradientWrites++;const n=S.nodes.get(a),incoming=S.nodes.get(b).values;n.grad=n.grad?n.grad.map((w,i)=>bits(value(w)+value(incoming[i]))):incoming.slice();return 1n;}
 if(name==="release_backward_saved_body"){for(const o of [280,288,296])set(a,o,0);if([12n,13n,14n,15n,25n,63292n].includes(fld(a,40)))set(a,328,1);return 1n;}
 if(name==="ranknf64partial_count"){put(a+8n,get(a+8n)+1n);put(a+16n,get(a+16n)+b);return 1n;}
 if(name==="version_can_bump")return S.fault==="version:"+a?0n:1n;
 if(name==="bump_version"){if(S.fault==="bump:"+a){S.error=9n;return 0n;}S.nodes.get(a).modelVersion=(S.nodes.get(a).modelVersion||0n)+1n;return 1n;}
 if(name==="ranknf64partial_clear")return 1n;
 throw Error("unmodelled external "+name);
}

function runMseQueueBridgeModels(input,U){
 const identity=U.identity(input.hia);if(identity.bytes!==173111||identity.sha256!=="49b1eaff8a84dfc16ca1af0f43ffc0a686974cce99d27e226a26705e576375d1")throw Error("fixed actual HIA core");
 const checks=[],cases=[];let calls=0;
 function need(v,label){checks.push({label,pass:!!v});if(!v)throw Error(label);}
 function fixture(opts={}){
  const M=createMseFlowState(),{S,node}=M;
  node(1,[2],{requires:opts.leftRequires===undefined?1:opts.leftRequires});
  node(2,[1],{requires:opts.rightRequires===undefined?1:opts.rightRequires});
  node(9,[1],{rank:0,kind:63292,left:1,right:opts.alias?1:2,leftFlag:opts.leftFlag===undefined?1:opts.leftFlag,rightFlag:opts.rightFlag===undefined?1:opts.rightFlag,lanes:4,savedLeft:91,savedRight:92});
  S.saved.set(91n,{parent:1n,valid:true});S.saved.set(92n,{parent:opts.alias?1n:2n,valid:true});return M;
 }
 function record(label,M,fn,args,expect){
  const {S}=M,before=S.gradientWrites,start=S.trace.length;
  const vm=createMseHiaFlowInterpreter(input.hia,(n,a)=>mseExplicitExternalModels(M,n,a));
  let result,thrown;try{result=vm.run(fn,[S,...args.map(BigInt)]);expect(M,result);}catch(e){thrown={name:e.name,message:e.message};}
  calls+=vm.calls();cases.push({label,result:result===undefined?null:String(result),thrown:thrown||null,status:String(S.error),gradient_writes:S.gradientWrites-before,semantic_events:S.trace.slice(start),gradients:[...S.nodes.values()].filter(n=>n.grad).map(n=>({id:String(n.id),words:n.grad.map(w=>w.toString(16).padStart(16,"0"))}))});
  if(thrown)throw Object.assign(Error(label+": "+thrown.message),{complete_partial:{checks,cases}});
 }
 for(const[label,which]of [["both_saved",null],["left_saved_mismatch",91n],["right_saved_mismatch",92n]]){
  const M=fixture();if(which)M.S.saved.get(which).valid=false;
  record(label,M,"mse_f64_v1_backward",[9,0,0],(m,r)=>{need(r===(which?0n:1n),label+" result");need(m.S.gradientWrites===(which?0:2),label+" publication boundary");if(which===91n)need(!m.S.trace.some(t=>t[0]==="graph_saved_check"&&t[2]==="92"),"left failure skips right check");});
 }
 for(const[label,flags]of [["self_only",[1,0]],["target_only",[0,1]],["both",[1,1]]]){
  const M=fixture({leftFlag:flags[0],rightFlag:flags[1],leftRequires:flags[0],rightRequires:flags[1]});
  record(label,M,"mse_f64_v1_backward",[9,0,1],(m,r)=>{need(r===1n,label+" success");need(m.S.gradientWrites===flags[0]+flags[1],label+" captured edges");if(flags[0])need(m.value(m.S.nodes.get(1n).grad[0])===2,label+" left direct");if(flags[1])need(m.value(m.S.nodes.get(2n).grad[0])===-2,label+" swapped right direct");});
 }
 {const M=fixture({alias:true});record("same_tensor_two_edges",M,"mse_f64_v1_backward",[9,0,1],(m,r)=>{need(r===1n,"alias success");need(m.S.gradientWrites===1,"alias leaf once");need(m.value(m.S.nodes.get(1n).grad[0])===0,"alias merged zero");});}
 {const M=fixture({leftRequires:0});record("captured_leaf_disabled_later",M,"mse_f64_v1_backward",[9,0,1],(m,r)=>{need(r===1n,"disabled leaf success");need(m.S.gradientWrites===1&&!m.S.nodes.get(1n).grad,"disabled leaf no publication");});}
 {const M=fixture();record("invalid_retain",M,"mse_f64_v1_backward",[9,0,2],(m,r)=>{need(r===0n&&m.S.error===4n,"retain refusal");need(m.S.gradientWrites===0,"retain no gradients");});}
 {const M=fixture();M.node(10,[1],{rank:0,requires:0});M.set(10,576,0);record("wrong_seed_dtype",M,"mse_f64_v1_backward",[9,10,1],(m,r)=>{need(r===0n&&m.S.error===2n,"seed dtype refusal");need(m.S.gradientWrites===0,"seed no gradients");});}
 for(const side of [1n,2n]){const M=fixture();M.S.fault="allocate:"+side;record("contribution_allocation_"+side,M,"mse_f64_v1_backward",[9,0,1],(m,r)=>{need(r===0n,"allocation failure");need(m.S.gradientWrites===0,"allocation failure before publication");});}
 {const M=fixture();record("retain_first",M,"mse_f64_v1_backward",[9,0,1],(m,r)=>need(r===1n&&m.fld(9,280)===91n,"retained Saved remains"));record("retain_second",M,"mse_f64_v1_backward",[9,0,1],(m,r)=>need(r===1n&&m.value(m.S.nodes.get(1n).grad[0])===4,"repeat accumulates"));}
 {const M=fixture();record("release_first",M,"mse_f64_v1_backward",[9,0,0],(m,r)=>need(r===1n&&m.fld(9,328)===1n,"Saved released"));record("release_second",M,"mse_f64_v1_backward",[9,0,0],(m,r)=>need(r===0n&&m.S.error===5n,"freed graph refuses"));}
 {const M=fixture({rightFlag:0,rightRequires:0});M.S.saved.get(92n).valid=false;record("constant_target_saved_mutation",M,"mse_f64_v1_backward",[9,0,1],(m,r)=>need(r===0n&&m.S.gradientWrites===0,"constant target still Saved"));}
 {const M=createMseFlowState(),{S,node}=M;node(1,[2]);node(2,[3]);node(3,[1]);node(4,[6],{kind:25,left:1,right:2});node(5,[7],{kind:63291,left:4,right:3});node(6,[6],{kind:25,left:1,right:2});node(7,[7],{kind:63291,left:6,right:3});node(9,[0],{rank:0,kind:63292,left:5,right:7,lanes:4,savedLeft:91,savedRight:92});S.saved.set(91n,{parent:5n,valid:true});S.saved.set(92n,{parent:7n,valid:true});record("two_linear_shared_parameters",M,"mse_f64_v1_backward",[9,0,1],(m,r)=>{need(r===1n,"shared Linear succeeds");need(m.S.gradientWrites===3,"shared leaves once");need([1n,2n,3n].every(n=>m.value(m.S.nodes.get(n).grad[0])===0),"two Linear paths cancel");});}
 {const M=fixture();M.set(9,168,2);record("invalid_lane_record",M,"mse_f64_v1_backward",[9,0,1],(m,r)=>need(r===0n&&m.S.gradientWrites===0,"lane record refused"));}
 {const M=fixture();M.set(9,168,8);record("lane8_record_refused_in_fixed_lane4_image",M,"mse_f64_v1_backward",[9,0,1],(m,r)=>need(r===0n&&m.S.gradientWrites===0,"different profile record refused"));}
 {const M=fixture();record("lane8_make_refused_in_fixed_lane4_image",M,"mse_f64_v1_make",[1,2,8],(m,r)=>need(r===0n&&m.S.error===7n&&m.S.allocationCount===0,"different profile constructor refused before allocation"));}

 for(const rank of [0,1,2,3,4]){const M=createMseFlowState();const shape=Array(rank).fill(1);M.node(1,[7],{rank,shape});const g=M.gradient(1n,[M.bits(-0)]);record("fresh_raw2_rank"+rank,M,"mse_f64_v1_deposit",[0x70000000,9,1,g,1],(m,r)=>{need(r===1n,"rank"+rank+" fresh gradient accepted");need(m.fld(g,200)===1n&&m.get(0x70000008n)===g,"rank"+rank+" exact queue adoption");need(m.S.nodes.get(g).values[0]===m.bits(-0),"rank"+rank+" first contribution raw negative zero");});}
 for(const [label,offset,value]of [["public-count",200,4294967298n],["gradient-reference",400,1],["graph-reference",208,1],["requires-grad",32,1],["graph-parent",48,1],["Saved",280,51],["view-alias",640,1]]){const M=createMseFlowState();M.node(1,[1],{rank:0,shape:[]});const g=M.gradient(1n,[M.bits(2)]);M.set(g,offset,value);record("invalid_private_gradient_"+label,M,"mse_f64_v1_deposit",[0x70000000,9,1,g,1],(m,r)=>{need(r===0n&&m.S.error===9n,"reject "+label);need(m.get(0x70000008n)===0n,"no queue publication "+label);});}
 {const M=createMseFlowState();M.node(1,[1],{rank:0,shape:[]});M.node(2,[1],{rank:1,shape:[1]});const g=M.gradient(2n,[M.bits(2)]);record("wrong_scalar_vs_vector_shape",M,"mse_f64_v1_deposit",[0x70000000,9,1,g,1],(m,r)=>{need(r===0n&&m.S.error===9n,"scalar and length-one vector remain distinct");need(m.get(0x70000008n)===0n,"shape refusal before queue");});}
 for(const owned of [0,1]){const M=createMseFlowState();M.node(1,[1],{rank:0,shape:[]});const a=M.gradient(1n,[M.bits(2)]),b=M.gradient(1n,[M.bits(3)]),at=0x70000008n,flag=0x70000000n+16n*10n+8n;M.put(at,a);M.put(flag,BigInt(owned));M.set(a,200,1);record("scalar_prior_owned"+owned,M,"mse_f64_v1_deposit",[0x70000000,9,1,b,1],(m,r)=>{const result=m.get(at);need(r===1n&&m.value(m.S.nodes.get(result).values[0])===5,"same scalar addition owned"+owned);need(owned?result===a:result!==a,"preserve prior ownership strategy "+owned);need(m.fld(b,200)===0n&&m.fld(result,200)===1n,"owned holds transferred "+owned);});}
 {const M=createMseFlowState();M.node(1,[1],{rank:0,shape:[]});const a=M.gradient(1n,[M.bits(2)]),b=M.gradient(1n,[M.bits(3)]);M.put(0x70000008n,a);M.put(0x700000a8n,1n);M.set(a,200,1);M.S.fault="version:"+a;record("version_preflight_refusal",M,"mse_f64_v1_deposit",[0x70000000,9,1,b,1],(m,r)=>{need(r===0n&&m.S.error===9n,"version guard refuses");need(m.value(m.S.nodes.get(a).values[0])===2&&m.fld(b,200)===2n,"version guard before values or transfer");});}


 {const M=createMseFlowState();M.node(1,[1],{rank:0,shape:[]});const a=M.gradient(1n,[M.bits(2)]),b=M.gradient(1n,[M.bits(3)]),c=M.gradient(1n,[M.bits(4)]);const at=0x70000008n,flag=0x700000a8n;M.put(at,a);M.put(flag,1n);M.set(a,200,1);record("third_scalar_contribution_first_merge",M,"mse_f64_v1_deposit",[0x70000000,9,1,b,1],(m,r)=>need(r===1n,"first shared merge"));record("third_scalar_contribution_second_merge",M,"mse_f64_v1_deposit",[0x70000000,9,1,c,1],(m,r)=>{need(r===1n&&m.value(m.S.nodes.get(a).values[0])===9,"third shared contribution retained");need(m.S.nodes.get(a).modelVersion===2n&&m.fld(a,336)===0n,"Version row model distinct from descriptor history field");});}

 return JSON.stringify({schema:"heptatorch.f64-mse.scalar-queue-bridge-finite-models.v1",source_only:true,qualification:"NON_NATIVE_ACTUAL_NEW_HIA_QUEUE_CONTROL_WITH_DECLARED_GEOMETRY_ALLOCATION_LEAF_HEAP_MODELS",not_executed:["CPython","native image","Torch","original Owner rollback","original global getw object_address","complete original partial helpers"],complete_hia_identity:identity,counts:{cases:cases.length,assertions:checks.length,function_calls:calls},checks,cases},null,2)+"\n";
}
