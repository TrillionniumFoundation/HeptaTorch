"use strict";
function reviewOneSidedF64Sub(input,H){
 const MASK=18446744073709551615n,HIGH=9223372036854775808n;
 const checks=[],cases=[],negative=[],functions={},source={};
 const stringify=x=>JSON.stringify(x,(_,v)=>typeof v==="bigint"?v.toString():v);
 const eq=(a,b)=>stringify(a)===stringify(b);
 function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,cases,negative};throw e;}}
 const K=JSON.parse(input.complete_component);
 need(eq(H.identity(input.complete_component),input.component),"whole candidate component");
 for(const r of input.functions){need(eq(H.identity(r.complete_body),r.body),"actual complete function "+r.name);source[r.name]=r.complete_body;functions[r.name]=parseFunction(r.name,r.complete_body);}
 const original={},candidate={};
 for(const r of K.complete_replacements){need(source[r.name]===r.complete_before,"actual baseline replaced body "+r.name);original[r.name]=parseFunction(r.name,r.complete_before);candidate[r.name]=parseFunction(r.name,r.complete_after);}
 function mode(after){for(const n of Object.keys(original))functions[n]=after?candidate[n]:original[n];}

 function parseFunction(name,raw){
  const h=/^fn ([^(]+)\(([^)]*)\).*entry\(([^)]*)\)\n/.exec(raw),blocks={},ms=[...raw.matchAll(/^block ([^(]+)\(([^)]*)\)\n/gm)];
  need(h&&h[1]===name,"actual HIA text parsed "+name);
  for(let i=0;i<ms.length;i++)blocks[ms[i][1]]={args:ms[i][2]?ms[i][2].split(",").map(x=>x.split(":")[0]):[],lines:raw.slice(ms[i].index+ms[i][0].length,i+1<ms.length?ms[i+1].index:raw.length-4).split("\n").filter(Boolean)};
  return {args:h[2].split(",").map(x=>x.split(":")[0]),entry:h[3],blocks};
 }
 function invoke(name,args,s){
  if(!functions[name])return external(name,args,s);
  const f=functions[name];s.calls[name]=(s.calls[name]||0)+1;let block=f.entry,values=args;
  while(true){if(++s.steps>2000000)throw Error("NON_NATIVE bounded evaluator budget");const b=f.blocks[block],v=new Map(b.args.map((n,i)=>[n,values[i]]));let transition=false;
   const read=x=>{if(!v.has(x))throw Error("unbound "+x);return v.get(x);},as=x=>x?x.split(",").map(read):[];
   for(const line of b.lines){let m;if((m=/^  ret\(([^)]*)\)$/.exec(line)))return read(m[1]);
    if((m=/^  jump ([^(]+)\(([^)]*)\)$/.exec(line))){block=m[1];values=as(m[2]);transition=true;break;}
    if((m=/^  branch ([^ ]+) ([^(]+)\(([^)]*)\) ([^(]+)\(([^)]*)\)$/.exec(line))){const q=read(m[1]);block=q?m[2]:m[4];values=as(q?m[3]:m[5]);transition=true;break;}
    m=/^  ([^:]+):[^ ]+ = ([^(]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);if(!m)throw Error("unsupported actual HIA line "+line);const a=as(m[3]),op=m[2];let r;
    if(op==="const")r=BigInt(/^\{"value":([0-9]+)\}$/.exec(m[4])[1]);
    else if(op==="call")r=invoke(JSON.parse(m[4]).function,a,s);
    else if(op==="compare.eq")r=a[0]===a[1];else if(op==="compare.ne")r=a[0]!==a[1];else if(op==="compare.lt")r=a[0]<a[1];else if(op==="compare.le")r=a[0]<=a[1];else if(op==="compare.gt")r=a[0]>a[1];else if(op==="compare.ge")r=a[0]>=a[1];
    else if(op==="bool.and")r=a[0]&&a[1];else if(op==="bool.or")r=a[0]||a[1];else if(op==="bool.not")r=!a[0];
    else if(op==="bit.or")r=a[0]|a[1];else if(op==="bit.and")r=a[0]&a[1];else if(op==="bit.xor")r=a[0]^a[1];
    else if(op==="int.add.wrap")r=(a[0]+a[1])&MASK;else if(op==="int.sub.wrap")r=(a[0]-a[1])&MASK;else if(op==="int.mul.wrap")r=(a[0]*a[1])&MASK;else if(op==="int.div.checked"){if(a[1]===0n)throw Error("NON_NATIVE divide by zero");r=a[0]/a[1];}
    else if(op==="int.rem.checked"){if(a[1]===0n)throw Error("NON_NATIVE remainder by zero");r=a[0]%a[1];}
    else if(op==="buffer.len")r=s.buffer_length;else if(op==="int.cast")r=a[0]&MASK;
    else if(op==="select")r=a[0]?a[1]:a[2];else throw Error("NON_NATIVE unsupported operation "+op);
    v.set(m[1],r);
   }
   if(!transition)throw Error("NON_NATIVE missing terminator");
  }
 }


 function get(s,p){return s.memory.get(p)||0n;}
 function put(s,p,w){s.memory.set(p,w&MASK);return 0n;}
 function ptr(n){return 4096n+1024n*n;}
 function row(s,k,h){return s.slots.get(k+":"+h)||0n;}
 const dview=new DataView(new ArrayBuffer(8));
 function number(w){dview.setBigUint64(0,w,true);return dview.getFloat64(0,true);}
 function word(x){dview.setFloat64(0,x,true);return dview.getBigUint64(0,true);}
 function hex(w){return w.toString(16).padStart(16,"0");}
 function count(s,n){return get(s,ptr(n)+8n);}
 function shapeOf(s,n){const rank=get(s,ptr(n));return Array.from({length:Number(rank)},(_,i)=>get(s,ptr(n)+96n+8n*BigInt(i)));}
 function dataWords(s,n){return Array.from({length:Number(count(s,n))},(_,i)=>get(s,address(s,n,BigInt(i))));}
 function address(s,n,i){return get(s,ptr(n)+16n)+8n*i;}
 function allocate(s,shape,requires,words,options={}){
  const n=s.next_node++,p=ptr(n),dims=shape.map(BigInt),c=dims.reduce((a,b)=>a*b,1n),th=1000n+n;
  let sh=2000n+n,vh=3000n+n,base=1000000n+n*8192n;
  if(options.alias){const q=ptr(options.alias);sh=get(s,q+216n);vh=get(s,q+224n);base=get(s,q+16n)-HIGH;}
  const tr=700000n+th*128n,sr=800000n+sh*128n,vr=900000n+vh*128n;
  for(const[o,v]of [[0,BigInt(dims.length)],[8,c],[16,HIGH+base],[32,BigInt(requires)],[64,n],[192,th],[200,BigInt(options.raw===undefined?1:options.raw)],[216,sh],[224,vh],[232,0n],[240,1n],[304,1n],[320,1n],[576,4n]])put(s,p+BigInt(o),v);
  let stride=1n;for(let j=dims.length-1;j>=0;j--){put(s,p+96n+8n*BigInt(j),dims[j]);put(s,p+128n+8n*BigInt(j),stride);stride*=dims[j]||1n;}
  s.slots.set("1:"+th,tr);s.slots.set("2:"+sh,sr);s.slots.set("3:"+vh,vr);
  for(const[o,v]of [[16,sh],[24,vh],[32,0n],[40,c*8n],[48,n],[56,0n]])put(s,tr+BigInt(o),v);
  if(!options.alias){for(const[o,v]of [[16,base],[24,c*8n],[32,c*8n],[40,1n],[48,1n]])put(s,sr+BigInt(o),v);put(s,vr+16n,7n);put(s,vr+24n,1n);}
  else{put(s,sr+40n,get(s,sr+40n)+1n);put(s,vr+24n,get(s,vr+24n)+1n);}
  if(!options.alias)for(let i=0;i<Number(c);i++)put(s,HIGH+base+8n*BigInt(i),words?.[i]||0n);
  put(s,8n,s.next_node);return n;
 }
 function fresh(f){
  const s={memory:new Map(),slots:new Map(),next_node:1n,buffer_length:16777216n,steps:0,calls:{},external_calls:{},saved:new Map(),next_saved:8000n,accum_events:[],retain_events:[],allocation_events:[],release_events:[],fail:f.fail||null};
  let left,right;
  if(f.shared_storage&&f.requires[1]===1&&f.requires[0]===0){right=allocate(s,f.shape,1,f.right.map(w=>BigInt("0x"+w)));left=allocate(s,f.shape,0,f.left.map(w=>BigInt("0x"+w)),{alias:right});}
  else{left=allocate(s,f.shape,f.requires[0],f.left.map(w=>BigInt("0x"+w)));right=f.same_node?left:allocate(s,f.shape,f.requires[1],f.right.map(w=>BigInt("0x"+w)),f.shared_storage?{alias:left}:{});}
  const seed=f.implicit?0n:allocate(s,f.shape,0,f.seed.map(w=>BigInt("0x"+w)));
  return{s,left,right,seed};
 }
 function snapshot(s){
  return{complete_memory:[...s.memory].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0).map(([p,w])=>[p.toString(),w.toString()]),
   complete_slots:[...s.slots].sort((a,b)=>a[0]<b[0]?-1:1).map(([k,v])=>[k,v.toString()]),
   complete_saved:[...s.saved].map(([k,v])=>[k.toString(),{node:v.node.toString(),version:v.version.toString()}]),
   accum_events:s.accum_events.slice(),retain_events:s.retain_events.slice(),allocation_events:s.allocation_events.slice(),release_events:s.release_events.slice(),status:get(s,0n).toString()};
 }
 function stateResult(s){return{...snapshot(s),actual_text_calls:{...s.calls},declared_primitive_calls:{...s.external_calls},steps:s.steps};}


 function external(name,a,s){
  s.external_calls[name]=(s.external_calls[name]||0)+1;
  if(name==="dptr")return ptr(a[1]);
  if(name==="getw"||/^main3884calls_getw_[0-9]+$/.test(name)||name==="so_uget")return get(s,a[1]);
  if(name==="putw"||name==="so_uput")return put(s,a[1],a[2]);
  if(name==="terror"){if(get(s,0n)===0n)put(s,0n,a[1]);return 0n;}
  if(name==="valid")return a[1]>0n&&a[1]<s.next_node&&get(s,ptr(a[1])+304n)===1n?a[1]:0n;
  if(name==="tensor_dtype")return get(s,ptr(a[1])+576n);
  if(name==="dtype_width")return [4n,8n,1n,8n,8n,2n,2n][Number(a[0])]||0n;
  if(name==="so_slot_lookup")return row(s,a[1],a[2]);
  if(name==="so_tensor_live")return row(s,1n,a[1]);
  if(name==="so_storage_live"){const r=row(s,2n,a[1]);return r&&get(s,r+40n)>0n?r:0n;}
  if(name==="so_version_live"){const r=row(s,3n,a[1]);return r&&get(s,r+24n)>0n?r:0n;}
  if(name==="rankn_shape_base")return ptr(a[1])+96n;
  if(name==="rankn_stride_base")return ptr(a[1])+128n;
  if(name==="u1555_rankn_geometry_count"){
   const rank=a[1],shape=a[2],stride=a[3],length=a[4],offset=a[5];let n=1n,last=offset;
   if(rank>4n||offset>length)return 0n;
   for(let j=0n;j<rank;j++){const d=get(s,shape+8n*j);if(d>262144n)return 0n;n*=d;}
   if(n===0n)return 1n;
   for(let j=0n;j<rank;j++)last+=(get(s,shape+8n*j)-1n)*get(s,stride+8n*j);
   return n<=16777216n&&last<length?n+1n:0n;
  }
  if(name==="gradient_shape_matches")return eq(shapeOf(s,a[1]),shapeOf(s,a[2]))&&get(s,ptr(a[1])+576n)===get(s,ptr(a[2])+576n)?1n:0n;
  if(name==="f64permview_valid_v1"){if(get(s,ptr(a[1])+408n)!==0n)return 0n;return 0n;}
  if(name==="bshape"){
   const left=shapeOf(s,a[1]),right=shapeOf(s,a[2]);if(!eq(left,right)){put(s,0n,2n);return 0n;}
   for(let i=0;i<left.length;i++)put(s,128n+8n*BigInt(i),left[i]);return BigInt(left.length);
  }
  if(name==="typed_descriptor"){
   if(s.fail==="allocation"){s.fail=null;return 0n;}
   if(a[5]!==4n||a[1]>4n)throw Error("allocator outside declared F64 finite model");
   const shape=Array.from({length:Number(a[1])},(_,i)=>get(s,a[2]+8n*BigInt(i)));
   const n=allocate(s,shape,a[3],null,{raw:2});s.allocation_events.push({node:n.toString(),raw200:"2",shape:shape.map(String)});return n;
  }
  if(name==="half_mul_result_dtype")return 4n;
  if(name==="half_mul_promote"){if(get(s,ptr(a[1])+576n)!==a[2])throw Error("promotion outside fixed F64 domain");return a[1];}
  if(name==="integer_pointwise_layout")return eq(shapeOf(s,a[1]),shapeOf(s,a[2]))&&eq(shapeOf(s,a[1]),shapeOf(s,a[3]))?1n:0n;
  if(name==="half_mul_inner_extent")return count(s,a[1]);
  if(name==="half_mul_nan_word")return 65535n;
  if(name==="bindex")return a[3];
  if(name==="tget")return get(s,address(s,a[1],a[2]));
  if(name==="taddr")return address(s,a[1],a[2]);
  if(name==="typed_store"){if(a[2]!==8n)throw Error("word width");if(s.fail==="store"){s.fail=null;return 0n;}put(s,a[1],a[3]);return 1n;}
  if(name==="add64")return word(number(a[0])+number(a[1]));
  if(name==="half_mul_is_scalar")return get(s,ptr(a[1]))===0n?1n:0n;
  if(name==="half_mul_element"){const v=word(number(get(s,address(s,a[2],a[6])))*number(get(s,address(s,a[3],a[6]))));put(s,address(s,a[1],a[6]),v);return 1n;}
  if(name==="is_dense")return 1n;
  if(name==="bump_version"){const vr=row(s,3n,get(s,ptr(a[1])+224n));if(!vr)return 0n;put(s,vr+16n,get(s,vr+16n)+1n);return 1n;}
  if(name==="tversion"){const vr=row(s,3n,get(s,ptr(a[1])+224n));return vr?get(s,vr+16n):0n;}
  if(name==="to_view_refresh")return 1n;
  if(name==="to_view_edge_flag_at")return get(s,a[1]);
  if(name==="node_retain"){put(s,ptr(a[1])+208n,get(s,ptr(a[1])+208n)+1n);s.retain_events.push({node:a[1].toString()});return 1n;}
  if(name==="mse3608_selected")return 0n;
  if(name==="gradient_parent_count")return 2n;
  if(name==="graph_parent_at")return get(s,ptr(a[1])+48n+8n*a[2]);
  if(name==="gradient_parent_at")return get(s,ptr(a[1])+72n+8n*a[2])?get(s,ptr(a[1])+48n+8n*a[2]):0n;
  if(name==="softmin_output_previous_route_new_edges")return 1n;
  if(name==="saved_create"){const h=s.next_saved++;s.saved.set(h,{node:a[1],version:external("tversion",[s,a[1]],s)});return h;}
  if(name==="f64ad_saved_valid"){const v=s.saved.get(a[1]);return v&&v.node===a[2]?1n:0n;}
  if(name==="graph_saved_check"){const v=s.saved.get(a[1]);if(v&&v.version===external("tversion",[s,v.node],s))return 1n;put(s,0n,6n);return 0n;}
  if(name==="release_backward_saved"){const p=ptr(a[1]);for(const off of [280n,288n]){s.saved.delete(get(s,p+off));put(s,p+off,0n);}put(s,p+328n,1n);s.release_events.push({node:a[1].toString()});return 1n;}
  if(name==="retained_row")return row(s,1n,get(s,ptr(a[1])+192n));
  if(name==="gradient_binding")return get(s,ptr(a[1])+384n);
  if(name==="private_tensor"){const p=ptr(a[1]);return get(s,p+200n)===1n&&get(s,p+320n)===a[2]?p:0n;}
  if(name==="f64inplacead_gradient_layout")return a[2];
  if(name==="f64savedfix_accumulate_body"){
   const n=a[1],g=a[2],p=ptr(n),old=get(s,p+384n),incoming=dataWords(s,g);
   if(s.fail==="accumulate"){s.fail=null;return 0n;}
   let dest=g;if(old){const prev=dataWords(s,old);dest=allocate(s,shapeOf(s,n),0,prev.map((w,i)=>word(number(w)+number(incoming[i]))));}
   put(s,ptr(dest)+200n,1n);put(s,ptr(dest)+400n,get(s,ptr(dest)+400n)+1n);
   put(s,p+384n,dest);put(s,p+392n,1n);put(s,p+360n,1n);
   s.accum_events.push({node:n.toString(),contribution:incoming.map(hex),prior:old.toString(),binding:dest.toString()});return 1n;
  }
  if(name==="f64binaryad_sum_computed"){const av=dataWords(s,a[1]),bv=dataWords(s,a[2]);return allocate(s,shapeOf(s,a[1]),0,av.map((w,i)=>word(number(w)+number(bv[i]))));}
  throw Error("undeclared NON_NATIVE primitive or semantic frontier: "+name);
 }


 function grad(s,n){const g=get(s,ptr(n)+384n);return g?{binding:String(g),words:dataWords(s,g).map(hex),shape:shapeOf(s,g).map(String),data:String(get(s,ptr(g)+16n))}:null;}
 function invokeChecked(name,args,s){try{return invoke(name,args,s);}catch(e){e.complete_model_state=stateResult(s);throw e;}}
 function runFixture(f,after){
  mode(after);const q=fresh(f),s=q.s,seedBefore=q.seed?dataWords(s,q.seed).map(hex):[];
  const y=invokeChecked("binary",[s,BigInt(f.operation||2),q.left,q.right],s);
  const result={name:f.name,after,operation:f.operation||2,requires:f.requires.slice(),left:String(q.left),right:String(q.right),seed:String(q.seed),output:String(y),initial_seed:seedBefore,forward_words:y?dataWords(s,y).map(hex):null,forward_state:stateResult(s),backwards:[]};
  if(!y||f.backward===false)return result;
  if(f.root_retain)put(s,row(s,1n,get(s,ptr(y)+192n))+56n,1n);
  result.initial_flags=[get(s,ptr(y)+72n),get(s,ptr(y)+80n)].map(String);
  result.initial_saved=[get(s,ptr(y)+280n),get(s,ptr(y)+288n)].map(String);
  result.original_alias={same_storage:get(s,ptr(q.left)+216n)===get(s,ptr(q.right)+216n),same_version:get(s,ptr(q.left)+224n)===get(s,ptr(q.right)+224n),different_node:q.left!==q.right};
  if(f.mutate_values){
   const changes=[];
   for(const n of [q.left,q.right]){const old=external("tversion",[s,n],s);for(let i=0n;i<count(s,n);i++)put(s,address(s,n,i),word(Number(i)+17));external("bump_version",[s,n],s);changes.push({node:String(n),before:String(old),after:String(external("tversion",[s,n],s))});}
   result.complete_forward_value_mutations=changes;
  }
  const times=f.repeat?2:1;
  for(let j=0;j<times;j++){
   const ret=invokeChecked("f64binaryad_backward",[s,y,q.seed,j+1<times?1n:0n],s);
   result.backwards.push({return:String(ret),left:grad(s,q.left),right:grad(s,q.right),root:grad(s,y),seed:q.seed?dataWords(s,q.seed).map(hex):null,complete_state:stateResult(s)});
   if(ret!==1n)break;
   if(q.seed){
    const observed=[grad(s,q.left),grad(s,q.right),grad(s,y)],initial=dataWords(s,q.seed);if(count(s,q.seed)>0n)put(s,address(s,q.seed,0n),word(123.5));
    const afterSeedWrite=[grad(s,q.left),grad(s,q.right),grad(s,y)];
    result.backwards[result.backwards.length-1].seed_isolation={before:observed,after_seed_write:afterSeedWrite,all_gradients_unchanged:eq(observed,afterSeedWrite),nonempty_write_performed:count(s,q.seed)>0n};
    if(count(s,q.seed)>0n)put(s,address(s,q.seed,0n),initial[0]);
   }
  }
  return result;
 }
 for(const f of input.cases){
  const old=runFixture(f,false);cases.push({name:f.name,original:old});
  need(old.output==="0"&&old.forward_state.status==="5","confirmed original one-sided unsupported "+f.name);
  need(old.forward_state.allocation_events.length===0&&old.forward_state.accum_events.length===0,"original fails before allocation/gradient "+f.name);
  const now=runFixture(f,true);cases[cases.length-1].candidate=now;
  need(now.output!=="0"&&now.forward_state.status==="0","candidate actual forward "+f.name);
  need(eq(now.initial_flags,f.requires.map(String)),"actual history records exact edge flags "+f.name);
  need(eq(now.initial_saved,["0","0"]),"op2 has no Saved captures "+f.name);
  need(now.forward_state.complete_saved.length===0,"no Saved objects created "+f.name);
  need(eq(now.forward_state.retain_events.map(x=>x.node).sort(),[now.left,now.right].sort()),"actual record retains both handles "+f.name);
  const expectedForward=f.left.map((w,i)=>hex(word(number(BigInt("0x"+w))-number(BigInt("0x"+f.right[i])))));
  need(eq(now.forward_words,expectedForward),"declared Float64 forward reference "+f.name);
  if(f.shared_storage)need(now.original_alias.same_storage&&now.original_alias.same_version&&now.original_alias.different_node,"shared Storage/Version distinct nodes "+f.name);
  if(f.mutate_values)need(now.complete_forward_value_mutations.every(x=>BigInt(x.after)===BigInt(x.before)+1n),"both forward values and Versions changed "+f.name);
  let expected=f.seed.map(w=>f.requires[0]?w:hex(BigInt("0x"+w)^HIGH));
  for(let j=0;j<now.backwards.length;j++){
   const b=now.backwards[j],tracked=f.requires[0]?b.left:b.right,plain=f.requires[0]?b.right:b.left;
   need(b.return==="1"&&b.complete_state.status==="0","actual backward succeeds "+f.name+" #"+j);
   need(!!tracked&&eq(tracked.words,expected),"exact tracked gradient words "+f.name+" #"+j);
   need(plain===null,"constant operand receives no gradient "+f.name+" #"+j);
   need(eq(b.seed,f.seed),"input seed original words preserved "+f.name+" #"+j);
   need(b.seed_isolation.all_gradients_unchanged,"gradient buffers independent of seed "+f.name+" #"+j);
   need(b.complete_state.complete_saved.length===0&&b.complete_state.release_events.length===0,"no Saved dependency or release introduced "+f.name+" #"+j);
   need(getWord(b.complete_state,ptr(BigInt(now.left))+32n)===String(f.requires[0])&&getWord(b.complete_state,ptr(BigInt(now.right))+32n)===String(f.requires[1]),"operand requires flags never changed "+f.name+" #"+j);
   if(f.root_retain)need(!!b.root&&b.root.binding!==now.seed,"root retain uses distinct gradient node "+f.name+" #"+j);
   expected=expected.map((w,i)=>hex(word(number(BigInt("0x"+w))+number(f.requires[0]?BigInt("0x"+f.seed[i]):BigInt("0x"+f.seed[i])^HIGH))));
  }
  need(now.backwards.length===(f.repeat?2:1),"all requested backward attempts completed "+f.name);
 }
 function getWord(state,p){const r=state.complete_memory.find(x=>x[0]===String(p));return r?r[1]:"0";}
 const regression=[];
 for(const f of input.regressions){
  const before=runFixture(f,false),after=runFixture(f,true);regression.push({name:f.name,original:before,candidate:after});
  if(f.requires[0]===f.requires[1]){
   need(before.output===after.output&&eq(before.forward_words,after.forward_words),"unchanged original forward "+f.name);
   need(eq(before.forward_state.complete_memory,after.forward_state.complete_memory)&&eq(before.forward_state.complete_saved,after.forward_state.complete_saved),"complete forward state unchanged "+f.name);
   need(before.backwards.length===after.backwards.length,"original backward count preserved "+f.name);
   for(let j=0;j<before.backwards.length;j++){
    const a=before.backwards[j],b=after.backwards[j];
    need(a.return===b.return&&a.return==="1","original backward success preserved "+f.name);
    need(eq(a.complete_state.complete_memory,b.complete_state.complete_memory)&&eq(a.complete_state.complete_saved,b.complete_state.complete_saved)&&eq(a.complete_state.accum_events,b.complete_state.accum_events)&&eq(a.complete_state.release_events,b.complete_state.release_events),"complete original mutation state preserved "+f.name);
   }
  }else{
   need(before.output==="0"&&after.output!=="0","implicit scalar one-sided admitted "+f.name);
   need(after.backwards[0].return==="1"&&eq(after.backwards[0].left.words,["3ff0000000000000"]),"original implicit seed path preserved "+f.name);
  }
 }
 const base=input.cases.find(x=>x.name==="left_scalar");
 const guards=[
  {name:"left_tracking_flag_2",phase:"forward",target:"left",offset:32,value:2},
  {name:"constant_kind_2",phase:"forward",target:"right",offset:40,value:2},
  {name:"constant_ad_flag",phase:"forward",target:"right",offset:360,value:1},
  {name:"constant_gradient_pointer",phase:"forward",target:"right",offset:384,value:1},
  {name:"constant_gradient_incarnation",phase:"forward",target:"right",offset:392,value:1},
  {name:"constant_wrong_base",phase:"forward",target:"right",offset:64,value:1},
  {name:"constant_view_flag",phase:"forward",target:"right",offset:408,value:1},
  {name:"captured_left_flag_2",phase:"backward",target:"root",offset:72,value:2},
  {name:"captured_right_flag_2",phase:"backward",target:"root",offset:80,value:2},
  {name:"captured_neither_edge",phase:"backward",target:"root",offset:72,value:0},
  {name:"constant_became_tracked",phase:"backward",target:"right",offset:32,value:1},
  {name:"tracked_became_constant",phase:"backward",target:"left",offset:32,value:0},
  {name:"sub_has_injected_Saved",phase:"backward",target:"root",offset:280,value:9000}
 ];
 for(const g of guards){
  mode(true);const q=fresh(base),s=q.s;let y=0n;
  if(g.phase==="backward"){y=invokeChecked("binary",[s,2n,q.left,q.right],s);need(y!==0n,"guard starts from admitted forward "+g.name);}
  const n=g.target==="root"?y:q[g.target];put(s,ptr(n)+BigInt(g.offset),BigInt(g.value));
  const before=stateResult(s),ret=g.phase==="forward"?invokeChecked("binary",[s,2n,q.left,q.right],s):invokeChecked("f64binaryad_backward",[s,y,q.seed,0n],s);
  const after=stateResult(s);negative.push({guard:g,return:String(ret),before,after});
  need(ret===0n,"strict guard rejected "+g.name);
  need(after.accum_events.length===before.accum_events.length,"guard before any gradient publication "+g.name);
  need(after.allocation_events.length===before.allocation_events.length,"guard before gradient allocation "+g.name);
 }
 for(const name of ["dead_constant_Version","mismatched_shape","implicit_non_scalar","operand_over_256","allocation_failure","seed_copy_failure","multiply_Saved_mutation"]){
  mode(true);const spec=JSON.parse(JSON.stringify(base));
  if(name==="implicit_non_scalar"){spec.shape=[2];spec.left=[...base.left,...base.left];spec.right=[...base.right,...base.right];spec.seed=[...base.seed,...base.seed];}
  if(name==="operand_over_256"){spec.shape=[257];spec.left=Array(257).fill(base.left[0]);spec.right=Array(257).fill(base.right[0]);spec.seed=Array(257).fill(base.seed[0]);}
  if(name==="multiply_Saved_mutation"){spec.requires=[1,1];spec.operation=3;}
  const q=fresh(spec),s=q.s;let y=0n,ret;
  if(name==="dead_constant_Version")put(s,row(s,3n,get(s,ptr(q.right)+224n))+24n,0n);
  if(name==="mismatched_shape")put(s,ptr(q.right),1n);
  if(name==="allocation_failure")s.fail="allocation";
  if(["dead_constant_Version","mismatched_shape","operand_over_256","allocation_failure"].includes(name))ret=invokeChecked("binary",[s,2n,q.left,q.right],s);
  else{
   y=invokeChecked("binary",[s,BigInt(spec.operation||2),q.left,q.right],s);need(y!==0n,"failure fixture actual forward "+name);
   if(name==="multiply_Saved_mutation")external("bump_version",[s,q.right],s);
   if(name==="seed_copy_failure")s.fail="allocation";
   ret=invokeChecked("f64binaryad_backward",[s,y,name==="implicit_non_scalar"?0n:q.seed,0n],s);
  }
  const state=stateResult(s);negative.push({name,return:String(ret),complete_state:state});
  need(ret===0n,"bounded failure rejected "+name);
  need(state.accum_events.length===0,"failure has no model gradient publication "+name);
  if(name==="multiply_Saved_mutation")need(state.status==="6","original multiply Saved Version error preserved");
 }
 function publicState(s){
  const {complete_memory,complete_slots,complete_saved,...rest}=s;
  return {...rest,complete_saved,memory_word_count:complete_memory.length,slot_count:complete_slots.length,
   complete_sparse_memory_identity:H.identity(JSON.stringify(complete_memory)+"\n"),
   complete_slot_table_identity:H.identity(JSON.stringify(complete_slots)+"\n"),
   projection_scope:"Complete sparse memory and slots are compared internally; this return records their exact identities, all Saved/retain/allocation/accumulation/release events, actual function-call census, primitive-call census and status."};
 }
 function publicCase(c){
  const out={...c,forward_state:publicState(c.forward_state),backwards:c.backwards.map(b=>({...b,complete_state:publicState(b.complete_state)}))};return out;
 }
 return {
  schema:"heptatorch.f64-sub-one-sided.actual-text-nonnative-review.v1",
  status:"PASS_FINITE_SOURCE_AND_EXPLICIT_NON_NATIVE_ONLY",
  actual_CPython:false,actual_native:false,actual_Torch:false,
  basis:{component:input.component,source:K.basis,complete_function_inputs:input.functions.map(({name,source,start,end,body})=>({name,source,start,end,body}))},
  limits:{equal_shape:true,rank:[0,4],numel_max:256,one_sided_population:input.cases.length,unchanged_or_implicit_controls:input.regressions.length,negative_cases:negative.length},
  semantics:"Actual complete HIA function control flow is interpreted. Float64 add/mul, allocation, contiguous address calculation, Storage/Version slots, accumulation internals and resource frontiers are explicitly declared JS/memory primitives. No native Owner transaction, compiler, process, CPython or Torch execution is claimed.",
  no_Saved_subtraction:true,original_Saved_function_unchanged:true,root_seed_copy_and_rhs_raw_negation:true,
  checks:checks.length,complete_checks:checks,complete_positive_cases:cases.map(c=>({...c,original:publicCase(c.original),candidate:publicCase(c.candidate)})),complete_regression_cases:regression.map(c=>({...c,original:publicCase(c.original),candidate:publicCase(c.candidate)})),complete_negative_cases:negative.map(c=>({...c,...(c.before?{before:publicState(c.before),after:publicState(c.after)}:{complete_state:publicState(c.complete_state)})}))
 };
}
