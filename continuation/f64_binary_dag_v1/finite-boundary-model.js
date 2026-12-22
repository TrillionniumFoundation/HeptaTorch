function createNestedBinaryBoundaryModel(allBodies,createMachine,options={}) {
 const MASK=(1n<<64n)-1n,SIGN=1n<<63n,mem=new Map(),nodes=new Map(),saves=new Map(),holds=new Map();
 const events=[],calls={},faults={...options.faults},dv=new DataView(new ArrayBuffer(8));
 let nextNode=0n,nextSave=0n,nextHold=1000n,nextAlloc=0n,storeCount=0;
 const state={kind:"EXPLICIT_NON_NATIVE_ARENA"},read=a=>mem.get(BigInt(a))||0n,write=(a,v)=>{mem.set(BigInt(a),BigInt(v)&MASK);return 1n;};
 const ptr=n=>4096n+BigInt(n)*1024n,field=(n,o)=>read(ptr(n)+BigInt(o)),set=(n,o,v)=>write(ptr(n)+BigInt(o),v);
 const word=x=>{dv.setFloat64(0,x,true);return dv.getBigUint64(0,true);},number=w=>{dv.setBigUint64(0,w,true);return dv.getFloat64(0,true);};
 const hex=w=>w.toString(16).padStart(16,"0"),want=ok=>ok?1n:0n,eqShape=(a,b)=>JSON.stringify(nodes.get(a)?.shape)===JSON.stringify(nodes.get(b)?.shape);
 const log=(kind,data={})=>events.push({kind,...data});
 const fail=(code,at)=>{write(0n,code);log("error",{code:String(code),at});return 0n;};
 function hit(name){calls[name]=(calls[name]||0)+1;if(faults[name]===calls[name])return true;return false;}
 function geometry(n){const t=nodes.get(n);return !!t&&t.live&&t.geometry&&field(n,576)===4n&&t.shape.length<=4&&BigInt(t.shape.reduce((a,b)=>a*b,1))===field(n,8)&&field(n,216)>0n&&field(n,224)>0n;}
 function tensor(shape,values,req=true,extra={}) {
  const n=++nextNode,count=shape.reduce((a,b)=>a*b,1),words=extra.words?values.map(BigInt):values.map(word);
  if(words.length!==count)throw Error("model fixture shape/count");
  const address=100000000n+n*4096n, t={shape:[...shape],map:Array.from({length:count},(_,i)=>address+8n*BigInt(i)),live:true,geometry:true,binding:true,version:0,private:!!extra.private,gradient:null,retained:null,retain:false,expectedParents:[],op:0,...extra};
  nodes.set(n,t);words.forEach((w,i)=>write(t.map[i],w));
  set(n,8,count);set(n,32,req?1:0);set(n,40,0);set(n,64,n);set(n,200,extra.private?2:0);set(n,208,extra.private?0:1);
  set(n,216,10000n+n);set(n,224,20000n+n);set(n,320,n);set(n,576,4);
  write(1000000n+n*128n+56n,0n);return n;
 }
 const words=n=>nodes.get(n).map.map(read),nums=n=>words(n).map(number);
 function save(parent){const id=++nextSave;saves.set(id,{parent,storage:field(parent,216),version:field(parent,224),value:nodes.get(parent).version,live:true});return id;}
 function savedValid(id,parent){const q=saves.get(id),t=nodes.get(parent);return !!q&&!!t&&q.live&&q.parent===parent&&q.storage===field(parent,216)&&q.version===field(parent,224);}
 function graphSaved(id){const q=saves.get(id);log("saved_check",{id:String(id),parent:q?String(q.parent):null});if(!q||!q.live)return fail(6n,"graph_saved_check");if(nodes.get(q.parent).version!==q.value)return fail(6n,"graph_saved_check");return 1n;}
 function bindBinary(n,op,left,right){
  const t=nodes.get(n); t.private=false;t.op=Number(op);t.expectedParents=[left,right];
  set(n,208,1);set(n,200,0);set(n,40,op);set(n,48,left);set(n,56,right);set(n,72,field(left,32));set(n,80,field(right,32));
  if(op===3n){set(n,280,save(left));set(n,288,save(right));}
  log("record",{node:String(n),op:String(op),parents:[String(left),String(right)]});return n;
 }
 function privateCopy(like,gradient){if(hit("gradient_copy"))return fail(3n,"gradient_copy");const out=tensor(nodes.get(like).shape,words(gradient),false,{private:true,words:true});log("independent_copy",{out:String(out),from:String(gradient)});return out;}
 function arithmetic(op,l,r,privateResult=true) {
  if(hit("arithmetic"))return fail(3n,"arithmetic");
  if(!geometry(l)||!geometry(r)||!eqShape(l,r))return fail(2n,"arithmetic shape");
  const L=nums(l),R=nums(r),v=L.map((x,i)=>op===1n?x+R[i]:op===2n?x-R[i]:x*R[i]);
  const out=tensor(nodes.get(l).shape,v,false,{private:privateResult});log("arithmetic",{op:String(op),out:String(out),left:String(l),right:String(r)});return out;
 }
 const actualNames=[
  "f64binaryad_node_valid","f64binarydag_terminal_valid_v1","f64binarydag_local_valid_v1","binary",
  "mse_f64_v1_preflight","mse_f64_v1_backward","f64binaryad_backward","f64ad_chain_check",
  "mse_f64_v1_operand_valid","mse_f64_v1_work","mse_f64_v1_mark","mse_f64_v1_check","mse_f64_v1_edges",
  "mse_f64_v1_apply","mse_f64_v1_apply_mse","mse_f64_v1_apply_unary","mse_f64_v1_run",
  "mse_f64_v1_deposit","mse_f64_v1_deposit_pair","mse_f64_v1_partial_sum","mse_f64_v1_accumulate_fill",
  "mse_f64_v1_private_gradient","partial_push","partial_pop","partial_parent","ranknf64partial_edge",
  "ranknf64partial_count","history_order","history_key_less","f64binaryad_saved_check"
 ];
 const actual=Object.fromEntries(actualNames.map(n=>{if(!allBodies[n])throw Error("missing whole actual "+n);return[n,allBodies[n]];}));
 let machine;
 function external(name,a,call) {
  if(/^main3884calls_getw_[0-9]+$/.test(name)||name==="getw"||name==="so_uget")return read(a[1]);
  if(name==="putw"){const r=write(a[1],a[2]);return r;}
  if(name==="dptr")return ptr(a[1]);
  if(name==="valid")return want(nodes.get(a[1])?.live);
  if(name==="tensor_dtype")return field(a[1],576);
  if(name==="gradient_shape_matches")return want(eqShape(a[1],a[2]));
  if(name==="f64ad_geometry")return want(geometry(a[1]));
  if(name==="f64ad_binding_valid")return want(geometry(a[1])&&nodes.get(a[1]).binding);
  if(name==="f64permview_operand_v1"){const n=a[1],k=field(n,40);return want(geometry(n)&&nodes.get(n).binding&&field(n,32)===1n&&(k===0n||k===17n||k===44n)&&field(n,8)<=256n);}
  if(name==="f64mmad2806_previous_f64ad_node_valid")return want(geometry(a[1])&&nodes.get(a[1]).binding&&field(a[1],40)===0n);
  if(name==="f64binaryad_previous_f64ad_node_valid"||name==="f64clonejoin_previous_f64ad_node_valid"||name==="f64cloneview_node_valid_v1"||name==="f64cloneview_parent_v1")return want(geometry(a[1])&&[0n,17n].includes(field(a[1],40)));
  if(name==="f64permview_valid_v1")return want(geometry(a[1])&&field(a[1],40)===44n&&nodes.get(a[1]).binding);
  if(name==="f64ad_saved_valid")return want(savedValid(a[1],a[2]));
  if(name==="graph_saved_check")return graphSaved(a[1]);
  if(name==="retained_row")return nodes.has(a[1])?1000000n+a[1]*128n:0n;
  if(name==="terror")return fail(a[1],"terror");
  if(name==="alloc"){
   if(hit("alloc"))return fail(3n,"alloc");
   const p=SIGN+(++nextAlloc)*65536n,h=++nextHold;holds.set(h,{p,bytes:a[1],live:true});write(80n,h);
   for(let i=0n;i<a[1];i+=8n)write(p+i,0n);log("alloc",{hold:String(h),bytes:String(a[1])});
   if(options.afterAllocError)fail(BigInt(options.afterAllocError),"alloc postwrite fault");return p;
  }
  if(name==="hold_release"){const h=holds.get(a[1]);log("release",{hold:String(a[1])});if(hit("release"))return fail(8n,"release");if(!h||!h.live)return fail(8n,"invalid hold");h.live=false;return 1n;}
  if(name==="f64binaryad_add_tensor"||name==="f64binaryad_multiply_tensor")return arithmetic(a[1],a[2],a[3]);
  if(name==="f64inplacead_record")return bindBinary(a[1],a[2],a[3],a[4]);
  if(name==="f64binaryad_previous_binary"){
   log("old_forward_fallback",{operation:String(a[1])});
   if(field(a[2],32)||field(a[3],32))return fail(5n,"unchanged tracked fallback");
   if(![1n,2n,3n].includes(a[1]))return fail(7n,"old operation");
   return arithmetic(a[1],a[2],a[3],false);
  }
  if(name==="mse_f64_v1_node_valid"){
   const n=a[1],t=nodes.get(n);if(!t||!geometry(n)||field(n,40)!==63292n||!t.binding)return 0n;
   const l=field(n,48),r=field(n,56);if(!(l>0n&&r>0n&&l<n&&r<n&&eqShape(l,r)&&field(l,8)<=256n))return 0n;
   for(const p of [l,r]){const k=field(p,40);if(k>=1n&&k<=3n){if(call("f64binaryad_node_valid",[state,p])!==1n)return 0n;}else if(!geometry(p)||![0n,17n,44n].includes(k))return 0n;}
   const mode=t.mode;if(!["none","sum","mean"].includes(mode))return 0n;
   if(mode==="none"?!eqShape(n,l):JSON.stringify(t.shape)!=="[]")return 0n;
   if(field(n,328)===0n)return want(savedValid(field(n,280),l)&&savedValid(field(n,288),r));
   return want(field(n,328)===1n&&field(n,280)===0n&&field(n,288)===0n);
  }
  if(name==="f64ad_seed"){log("seed",{root:String(a[1]),seed:String(a[2])});if(hit("seed"))return fail(3n,"seed");
   const r=a[1],q=a[2];return q===0n?tensor(nodes.get(r).shape,[1],false,{private:true}):privateCopy(r,q);}
  if(name==="f64ad_empty_like")return tensor(nodes.get(a[1]).shape,Array(Number(field(a[1],8))).fill(0),false,{private:true});
  if(name==="f64inplacead_gradient_copy")return privateCopy(a[1],a[2]);
  if(name==="mse_f64_reduction_v1_contribution"){
   if(hit("contribution"))return fail(3n,"contribution");const [l,r,g,side,node]=a.slice(1),t=nodes.get(node),L=nums(l),R=nums(r),G=nums(g);
   const norm=t.mode==="mean"?2/L.length:2;
   const v=L.map((x,i)=>(norm*(side===0n?x-R[i]:R[i]-x))*(t.mode==="none"?G[i]:G[0]));
   return tensor(nodes.get(side===0n?l:r).shape,v,false,{private:true});
  }
  if(name==="f64binaryad_retain"){log("retain",{node:String(a[1])});if(hit("retain"))return fail(3n,"retain");const t=nodes.get(a[1]);if(t.retain){const w=words(a[2]);t.retained=t.retained?t.retained.map((x,i)=>word(number(x)+number(w[i]))):[...w];}return 1n;}
  if(name==="f64binaryad_computed_leaf"){log("leaf_write",{node:String(a[1])});if(hit("leaf_write"))return fail(3n,"leaf_write");const t=nodes.get(a[1]),w=words(a[2]);t.gradient=t.gradient?t.gradient.map((x,i)=>word(number(x)+number(w[i]))):[...w];return 1n;}
  if(name==="f64mixed3128_linear_step"){
   const n=a[1],g=a[2],t=nodes.get(n),p=field(n,48),parent=nodes.get(p);
   if(field(n,40)!==44n&&field(n,40)!==17n)throw Error("unsupported modeled unary");
   const out=Array(Number(field(p,8))).fill(0),G=nums(g);
   const pmap=new Map(parent.map.map((addr,i)=>[String(addr),i]));
   t.map.forEach((addr,i)=>{const j=pmap.get(String(addr));if(j===undefined)throw Error("view address");out[j]+=G[i];});
   return tensor(parent.shape,out,false,{private:true});
  }
  if(name==="release_backward_saved_body"){const n=a[1];if(field(n,280)||field(n,288)){for(const off of [280,288]){const q=saves.get(field(n,off));if(q)q.live=false;set(n,off,0);}set(n,328,1);}return 1n;}
  if(name==="ranknf64partial_clear"){log("clear",{root:String(a[2])});for(let n=1n;n<=a[2];n++){const g=read(a[1]+n*8n);if(g){set(g,200,0);write(a[1]+n*8n,0);}}return 1n;}
  if(name==="tget")return read(nodes.get(a[1]).map[Number(a[2])]);
  if(name==="taddr")return nodes.get(a[1]).map[Number(a[2])];
  if(name==="typed_store"){storeCount++;if(a[2]!==8n)throw Error("modeled width");if(hit("typed_store"))return fail(3n,"typed_store");return write(a[1],a[3]);}
  if(name==="add64")return word(number(a[0])+number(a[1]));
  if(name==="version_can_bump")return want(geometry(a[1])&&nodes.get(a[1]).version<Number.MAX_SAFE_INTEGER);
  if(name==="bump_version"){nodes.get(a[1]).version++;return 1n;}
  if(name==="f64binaryad_sum_computed")return arithmetic(1n,a[1],a[2]);
  throw Error("unmodeled actual boundary "+name);
 }
 function observe(name,a){
  if(["mse_f64_v1_check","mse_f64_v1_apply","mse_f64_v1_deposit","ranknf64partial_edge","mse_f64_v1_run","mse_f64_v1_mark"].includes(name))
   log("actual_call",{name,args:a.slice(1).map(String)});
 }
 machine=createMachine(actual,external,observe);
 function binary(op,l,r){return machine.call("binary",[state,BigInt(op),l,r]);}
 function mse(l,r,mode="mean"){
  const L=nums(l),R=nums(r),sq=L.map((x,i)=>(x-R[i])*(x-R[i])),shape=mode==="none"?nodes.get(l).shape:[];
  let values=sq;if(mode!=="none"){const lane=[0,0,0,0];sq.forEach((x,i)=>{lane[i%4]+=x;});const sum=(lane[0]+lane[1])+(lane[2]+lane[3]);values=[mode==="mean"?sum/sq.length:sum];}
  const n=tensor(shape,values,true,{mode,op:63292,expectedParents:[l,r]});set(n,40,63292);set(n,48,l);set(n,56,r);set(n,72,field(l,32));set(n,80,field(r,32));set(n,280,save(l));set(n,288,save(r));return n;
 }
 function view(parent,shape,indices){const n=tensor(shape,indices.map(i=>words(parent)[i]),true,{words:true,op:44,expectedParents:[parent]});const t=nodes.get(n);t.map=indices.map(i=>nodes.get(parent).map[i]);set(n,40,44);set(n,48,parent);set(n,72,1);set(n,216,field(parent,216));set(n,224,field(parent,224));return n;}
 function expected(root,seed){
  const count=Number(field(root,8)),pending=new Map([[root,seed?nums(seed):Array(count).fill(1)]]),grad={};
  for(let n=root;n>0n;n--){const g=pending.get(n);if(!g)continue;const t=nodes.get(n),kind=field(n,40),l=field(n,48),r=field(n,56);
   const add=(p,x)=>{if(field(p,32)!==1n)return;const prior=pending.get(p);pending.set(p,prior?prior.map((v,i)=>v+x[i]):x);};
   if(kind===0n){grad[String(n)]=g.map(word);continue;}
   if(kind===44n||kind===17n){const p=nodes.get(l),a=Array(p.map.length).fill(0),pos=new Map(p.map.map((v,i)=>[String(v),i]));t.map.forEach((v,i)=>a[pos.get(String(v))]+=g[i]);add(l,a);continue;}
   if(kind===63292n){const L=nums(l),R=nums(r),scale=t.mode==="mean"?2/L.length:2;add(l,L.map((x,i)=>(scale*(x-R[i]))*(t.mode==="none"?g[i]:g[0])));add(r,R.map((x,i)=>(scale*(x-L[i]))*(t.mode==="none"?g[i]:g[0])));continue;}
   const L=nums(l),R=nums(r);add(l,kind===3n?g.map((v,i)=>v*R[i]):[...g]);add(r,kind===1n?[...g]:kind===2n?g.map(v=>-v):g.map((v,i)=>v*L[i]));
  }return grad;
 }
 function snapshot(){return {error:String(read(0n)),hold80:String(read(80n)),nodes:[...nodes].map(([n,t])=>({node:String(n),shape:t.shape,kind:String(field(n,40)),requires:String(field(n,32)),private:t.private,raw200:String(field(n,200)),version:t.version,words:words(n).map(hex),gradient:t.gradient?.map(hex)||null,retained:t.retained?.map(hex)||null})),holds:[...holds].map(([id,x])=>({id:String(id),live:x.live,bytes:String(x.bytes)})),events:[...events],stats:machine.stats(),stores:storeCount,boundary_calls:{...calls}};}
 return {state,machine,tensor,binary,mse,view,expected,read,write,ptr,field,set,nodes,saves,holds,events,words,nums,word,number,hex,geometry,save,snapshot,actualNames,
  backward:(root,seed=0n,retain=1n)=>machine.call("f64binaryad_backward",[state,root,seed,retain]),
  queueBackward:(root,seed=0n,retain=1n)=>machine.call("mse_f64_v1_backward",[state,root,seed,retain]),
  validate:n=>machine.call("f64binaryad_node_valid",[state,n])};
}
