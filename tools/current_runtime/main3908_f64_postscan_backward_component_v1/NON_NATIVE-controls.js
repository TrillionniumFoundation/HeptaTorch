"use strict";
function runPostScanBackwardSourceModels(I,U) {
 const MASK=(1n<<64n)-1n,checks=[],scenarios=[];
 function need(v,label){checks.push({label,pass:!!v});if(!v){const e=Error(label);e.complete_partial_result={schema:"heptatorch.f64-postscan.NON_NATIVE.partial.v1",checks,scenarios};throw e;}}
 function parseFunction(name,raw){
  const h=/^fn ([^(]+)\(([^)]*)\).*entry\(([^)]*)\)\n/.exec(raw),blocks={},ms=[...raw.matchAll(/^block ([^(]+)\(([^)]*)\)\n/gm)];
  need(h&&h[1]===name,"actual HIA text parsed "+name);
  for(let i=0;i<ms.length;i++)blocks[ms[i][1]]={args:ms[i][2]?ms[i][2].split(",").map(x=>x.split(":")[0]):[],lines:raw.slice(ms[i].index+ms[i][0].length,i+1<ms.length?ms[i+1].index:raw.length-4).split("\n").filter(Boolean)};
  return {args:h[2].split(",").map(x=>x.split(":")[0]),entry:h[3],blocks};
 }
 const originalBodies=I.unchanged_bodies;
 function parsedBodies(loop){const out={};for(const[name,raw]of Object.entries({...originalBodies,f64clonejoin_previous_backward:loop}))out[name]=parseFunction(name,raw);return out;}
 const beforeFunctions=parsedBodies(I.before),afterFunctions=parsedBodies(I.after);let functions=afterFunctions;
 const dv=new DataView(new ArrayBuffer(8)),bits=x=>{dv.setFloat64(0,x,true);return dv.getBigUint64(0,true);},number=x=>{dv.setBigUint64(0,x,true);return dv.getFloat64(0,true);},hex=x=>x.toString(16).padStart(16,"0");
 const count=shape=>shape.reduce((a,b)=>a*b,1),strides=shape=>{let n=1;const out=Array(shape.length);for(let i=shape.length-1;i>=0;i--){out[i]=n;n*=Math.max(1,shape[i]);}return out;};
 const add=(a,b)=>bits(number(a)+number(b)),mul=(a,b)=>bits(number(a)*number(b));
 function state(options={}){return{nodes:new Map(),saved:new Map(),next:1,error:0n,events:[],writes:[],blocks:[],steps:0,allocations:0,options,gradients:new Map(),gradient_versions:new Map()};}
 function make(s,shape,values,options={}){const n=BigInt(s.next++),f=new Map(),st=options.stride||strides(shape),set=(k,v)=>f.set(BigInt(k),BigInt(v));
  for(const[k,v]of[[0,shape.length],[8,count(shape)],[32,options.requires===undefined?1:options.requires],[40,options.kind||0],[48,options.parent||0],[56,options.right||0],[64,n],[72,options.parent?1:0],[80,options.right?1:0],[176,options.axis||0],[192,n+100n],[208,2],[216,options.storage||n+1000n],[224,options.version_id||n+2000n],[240,1],[304,1],[320,1],[576,4]])set(k,v);
  shape.forEach((v,i)=>set(96+8*i,v));st.forEach((v,i)=>set(128+8*i,v));
  const words=values?values.map(v=>typeof v==="bigint"?v:bits(v)):Array(count(shape)).fill(0n),x={id:n,p:n*1024n,shape:[...shape],stride:st,words,fields:f,retain:!!options.retain,version:options.version||0,geometry:options.geometry!==false,mapping:options.mapping||Array.from({length:count(shape)},(_,i)=>i),storage_owner:options.storage_owner||n};
  s.nodes.set(n,x);return n;
 }
 function node(s,n){const v=s.nodes.get(n);if(!v)throw Error("NON_NATIVE invalid node "+n);return v;}
 function field(s,n,k){return node(s,n).fields.get(BigInt(k))||0n;}
 function get(s,a){if(a===0n)return s.error;return field(s,a/1024n,a%1024n);}
 function shapeMatches(s,a,b){return s.nodes.has(a)&&s.nodes.has(b)&&JSON.stringify(node(s,a).shape)===JSON.stringify(node(s,b).shape);}
 function geometry(s,n){const x=s.nodes.get(n);return !!x&&x.geometry&&x.shape.length<=4&&field(s,n,576)===4n&&field(s,n,32)<=1n;}
 function binarySelected(s,n){if(!s.nodes.has(n))return false;return[1n,3n].includes(field(s,n,40))&&field(s,n,72)===1n&&field(s,n,80)===1n;}
 function saved(s,target){const id=90000000n+BigInt(s.saved.size);s.saved.set(id,{node:target,version:node(s,target).version});return id;}
 function saveForUnary(s,n,op,parent){if(op===13||op===6||op===51)node(s,n).fields.set(280n,saved(s,parent));else if([12,14,15].includes(op))node(s,n).fields.set(296n,saved(s,n));}
 function unary(s,parent,op,options={}){const p=node(s,parent);let words;if(op===12){need(p.words.every(w=>number(w)===0),"exp fixture uses exactly zero input");words=p.words.map(()=>bits(1));}else if(op===14){need(p.words.every(w=>number(w)===0),"sigmoid fixture uses exactly zero input");words=p.words.map(()=>bits(0.5));}else if(op===15){need(p.words.every(w=>number(w)===0),"tanh fixture uses exactly zero input");words=p.words.slice();}else if(op===13){need(p.words.every(w=>number(w)===1),"log fixture uses exactly one input");words=p.words.map(()=>0n);}else if(op===17)words=p.words.slice();else if(op===6)words=p.words.map(w=>w^(1n<<63n));else if(op===51)words=p.words.map(w=>mul(w,w));else throw Error("model unary");
  const n=make(s,p.shape,words,{...options,kind:op,parent});saveForUnary(s,n,op,parent);return n;}
 function scanWords(input,shape,axis,reverse=false){if(shape.length===0||(reverse&&shape[axis]===1))return input.slice();const output=Array(input.length),inner=shape.slice(axis+1).reduce((a,b)=>a*b,1),extent=shape[axis];if(!input.length)return output;for(let lane=0;lane<input.length/extent;lane++){const base=Math.floor(lane/inner)*inner*extent+lane%inner;let accum=0n;for(let j=0;j<extent;j++){const k=reverse?extent-1-j:j,at=base+k*inner;accum=add(accum,input[at]);output[at]=accum;}}return output;}
 function scan(s,parent,dim,options={}){const p=node(s,parent),rank=p.shape.length,axis=dim<0?dim+Math.max(1,rank):dim;need(axis>=0&&axis<Math.max(1,rank),"finite model normalized axis");return make(s,p.shape,scanWords(p.words,p.shape,axis),{...options,kind:63290,parent,axis:axis+1});}
 function sum(s,parent,options={}){let v=0n;for(const w of node(s,parent).words)v=add(v,w);return make(s,[],[v],{...options,kind:7,parent});}
 function binary(s,left,right,op,options={}){const a=node(s,left),b=node(s,right);need(shapeMatches(s,left,right),"model binary exact shape");const n=make(s,a.shape,a.words.map((v,i)=>op===1?add(v,b.words[i]):mul(v,b.words[i])),{...options,kind:op,parent:left,right});if(op===3){node(s,n).fields.set(280n,saved(s,left));node(s,n).fields.set(288n,saved(s,right));}return n;}
 function allocation(s,parent,words=null){s.allocations++;s.events.push({call:"allocate",ordinal:s.allocations,parent:String(parent)});if(s.options.fail_allocation===s.allocations){s.error=9n;return 0n;}const p=node(s,parent);return make(s,p.shape,words,{requires:0});}
 function contribute(s,n,words){const old=s.gradients.get(n);s.gradients.set(n,old?old.map((v,i)=>add(v,words[i])):words.slice());if(old)s.gradient_versions.set(n,(s.gradient_versions.get(n)||0)+1);s.events.push({call:"gradient_accumulate",node:String(n),first:!old,words:words.map(hex)});return 1n;}
 function retain(s,n,g){s.events.push({call:"f64binaryad_retain",node:String(n),gradient:String(g)});if(s.options.fail_retain_node===n){s.error=9n;return 0n;}if(node(s,n).retain)contribute(s,n,node(s,g).words);return 1n;}
 function savedCheck(s,id){const row=s.saved.get(id);s.events.push({call:"graph_saved_check",saved:String(id)});if(!row||node(s,row.node).version!==row.version){s.error=5n;return 0n;}return 1n;}
 function external(name,a,s) {
  if(name==="getw"||/^main3884calls_getw_[0-9]+$/.test(name))return get(a[0],a[1]);
  if(name==="dptr")return node(s,a[1]).p;
  if(name==="terror"){if(s.error===0n)s.error=a[1];s.events.push({call:name,code:String(a[1])});return 0n;}
  if(name==="valid")return s.nodes.has(a[1])?1n:0n;
  if(name==="f64ad_geometry")return geometry(s,a[1])?1n:0n;
  if(name==="f64ad_node_valid"){if(!geometry(s,a[1])||s.options.invalid_node)return 0n;if(field(s,a[1],40)===63290n)return invoke("cumsumad_f64_v1_check",[s,a[1]],s);return [0n,1n,3n,6n,7n,12n,13n,14n,15n,17n,25n,44n,51n,63291n].includes(field(s,a[1],40))?1n:0n;}
  if(name==="f64ad_binding_valid")return geometry(s,a[1])?1n:0n;
  if(name==="is_contiguous")return 1n;
  if(name==="gradient_shape_matches")return shapeMatches(s,a[1],a[2])?1n:0n;
  if(name==="f64binaryad_node_valid")return binarySelected(s,a[1])?1n:0n;
  if(name==="f64binaryad_saved_check"){const n=a[1];s.events.push({call:name,node:String(n)});if(field(s,n,328)!==0n){s.error=5n;return 0n;}if(field(s,n,40)!==3n)return 1n;const first=savedCheck(s,field(s,n,280));return first===1n?savedCheck(s,field(s,n,288)):0n;}
  if(name==="f64inplacead_saved_check"){s.events.push({call:name,node:String(a[1])});if(field(s,a[1],328)!==0n){s.error=5n;return 0n;}return savedCheck(s,field(s,a[1],280));}
  if(name==="graph_saved_check")return savedCheck(s,a[1]);
  if(name==="f64clonejoin_copy_valid")return 0n;
  if(name==="f64ad_seed"||name==="f64seedversion_original_seed"){s.events.push({call:name,node:String(a[1]),seed:String(a[2])});return allocation(s,a[1],a[2]?node(s,a[2]).words:Array(count(node(s,a[1]).shape)).fill(bits(1)));}
  if(name==="f64ad_empty_like")return allocation(s,a[1]);
  if(name==="tget")return node(s,a[1]).words[Number(a[2])];
  if(name==="taddr"){const x=node(s,a[1]);return 1000000000n+x.storage_owner*1000000n+BigInt(x.mapping[Number(a[2])])*8n;}
  if(name==="typed_store"){need(a[2]===8n,"actual new/vector paths use eight-byte stores");const d=a[1]-1000000000n,n=d/1000000n,i=Number((d%1000000n)/8n);if(s.options.fail_write===s.writes.length+1){s.error=9n;return 0n;}node(s,n).words[i]=a[3];s.writes.push({node:String(n),index:i,word:hex(a[3])});return 1n;}
  if(name==="publiccumsum3595_add")return add(a[0],a[1]);
  if(name==="half_mul_f64"){need(a[2]===0n,"old unary multiplication mode retained");return mul(a[0],a[1]);}
  if(name==="half_div_f64")return bits(number(a[0])/number(a[1]));
  if(name==="half_addsub_f64"){need(a[3]===0n&&[1n,2n].includes(a[2]),"old finite add/sub ABI retained");return bits(a[2]===1n?number(a[0])+number(a[1]):number(a[0])-number(a[1]));}
  if(name==="native_elu_fma64"){const x=number(a[0]),y=number(a[1]),z=number(a[2]);need(x===0&&y===0&&z===1,"finite tanh model uses only exact zero/one fused operands");return bits(1);}
  if(name==="u1524_rankn_i64_dim_inner")return BigInt(node(s,a[1]).shape.slice(Number(a[2])+1).reduce((x,y)=>x*y,1));
  if(name==="retained_row")return 3000000000000n+a[1]*128n;
  if(name==="so_uget"){const address=a[1]-3000000000000n,n=address/128n,offset=address%128n;if(offset!==56n)throw Error("model retained row offset");return node(s,n).retain?1n:0n;}
  if(name==="f64binaryad_retain")return retain(s,a[1],a[2]);
  if(name==="f64ad_accumulate")return contribute(s,a[1],node(s,a[2]).words);
  if(name==="release_backward_saved"){const n=a[1];s.events.push({call:name,node:String(n)});if(s.options.fail_release_node===n){s.error=9n;return 0n;}if(field(s,n,280)||field(s,n,288)||field(s,n,296))node(s,n).fields.set(328n,1n);return 1n;}
  if(name==="f64permview_valid_v1")return field(s,a[1],40)===44n?1n:0n;
  if(name==="f64stridedview_unique_v1")return new Set(node(s,a[1]).mapping).size===node(s,a[1]).mapping.length?1n:0n;
  if(name==="cumprodad3845_field")return field(s,a[1],Number(a[2]));
  if(name==="rankn_as_strided_vjp_overlap_add"){need(a[2]===4n,"original alias merge retains F64 dtype");return add(a[0],a[1]);}
  if(name==="f64inplacead_step"){const n=a[1],p=field(s,n,48),op=field(s,n,40),g=node(s,a[2]).words;let out;if(op===6n)out=g.map(w=>w^(1n<<63n));else if(op===51n)out=g.map((w,i)=>mul(w,mul(bits(2),node(s,p).words[i])));else throw Error("unsupported modeled inplace step");return allocation(s,p,out);}
  if(name==="f64binaryad_backward"){const n=a[1],left=field(s,n,48),right=field(s,n,56),g=node(s,a[2]).words;s.events.push({call:name,node:String(n),left:String(left),right:String(right),words:g.map(hex)});if(external("f64binaryad_saved_check",[s,n],s)!==1n)return 0n;const gl=field(s,n,40)===1n?g:g.map((w,i)=>mul(w,node(s,right).words[i])),gr=field(s,n,40)===1n?g:g.map((w,i)=>mul(w,node(s,left).words[i]));if(left===right)contribute(s,left,gl.map((w,i)=>add(w,gr[i])));else{contribute(s,left,gl);contribute(s,right,gr);}retain(s,n,a[2]);if(a[3]===0n)external("release_backward_saved",[s,n],s);return 1n;}
  if(name==="linear_f64_bias_preflight"||name==="f64mmad2806_preflight"){s.events.push({call:name,node:String(a[1])});if(s.options.terminal_saved_fail){s.error=5n;return 0n;}return 1n;}
  if(name==="linear_f64_bias_backward"||name==="f64mmad2806_backward"){s.events.push({call:name,node:String(a[1]),words:node(s,a[2]).words.map(hex),retain:String(a[3])});return 1n;}
  if(name==="f64savedjoin_canonical_backward"){s.events.push({call:name,node:String(a[1]),seed:String(a[2]),retain:String(a[3])});return 1n;}
  throw Error("NON_NATIVE unsupported modeled external "+name);
 }
 function invoke(name,args,s){
  if(!functions[name])return external(name,args,s);
  const f=functions[name];let block=f.entry,values=args;
  while(true){if(++s.steps>2000000)throw Error("NON_NATIVE bounded evaluator budget");const b=f.blocks[block],v=new Map(b.args.map((n,i)=>[n,values[i]]));s.blocks.push({function:name,block});let transition=false;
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
    else if(op==="select")r=a[0]?a[1]:a[2];else throw Error("NON_NATIVE unsupported operation "+op);
    v.set(m[1],r);
   }
   if(!transition)throw Error("NON_NATIVE missing terminator");
  }
 } function snapshot(s){return{error:String(s.error),allocations:s.allocations,events:s.events.map(x=>({...x,...(x.words?{words:x.words.slice()}:{})})),writes:s.writes.map(x=>({...x})),complete_block_trace:s.blocks.map(x=>({...x})),gradient_words:[...s.gradients].map(([n,w])=>({node:String(n),words:w.map(hex),version:s.gradient_versions.get(n)||0})),nodes:[...s.nodes.values()].map(x=>({id:String(x.id),shape:x.shape,words:x.words.map(hex),version:x.version,retain:x.retain,fields:[...x.fields].map(([k,v])=>[String(k),String(v)])})),HIA_block_transitions:s.steps};}
 function record(label,mode,build,options={},retainFlag=1n){functions=mode==="before"?beforeFunctions:afterFunctions;const s=state(options),g=build(s);const original=[...s.nodes.values()].map(x=>({id:x.id,words:x.words.slice(),version:x.version,storage:field(s,x.id,216),version_id:field(s,x.id,224)}));const result=invoke("f64ad_backward",[s,g.root,g.seed||0n,retainFlag],s);const capture={label,mode,return_value:String(result),graph:Object.fromEntries(Object.entries(g).filter(([k])=>k!=="expected").map(([k,v])=>[k,typeof v==="bigint"?String(v):v])),complete_snapshot:snapshot(s)};scenarios.push(capture);return{s,g,result,capture,original};}
 function originalData(r){need(r.original.every(x=>node(r.s,x.id).version===x.version&&JSON.stringify(node(r.s,x.id).words.map(hex))===JSON.stringify(x.words.map(hex))&&field(r.s,x.id,216)===x.storage&&field(r.s,x.id,224)===x.version_id),r.capture.label+" input data/Storage/Version unchanged");}
 function grad(r,n,w,label){need(JSON.stringify((r.s.gradients.get(n)||[]).map(hex))===JSON.stringify(w.map(v=>typeof v==="bigint"?hex(v):hex(bits(v)))),r.capture.label+" "+label);}
 function basic(shape,dim,op,seedWords=null,options={}){return s=>{const x=make(s,shape,null),scanNode=scan(s,x,dim,{retain:!!options.scanRetain}),u=unary(s,scanNode,op,{retain:!!options.unaryRetain}),root=seedWords?u:sum(s,u),seed=seedWords?make(s,shape,seedWords,{requires:0}):0n;return{x,scan:scanNode,unary:u,root,seed};};}
 for(const[op,name,scale]of[[12,"exp",1],[14,"sigmoid",0.25],[15,"tanh",1]]){const old=record("original counterexample "+name,"before",basic([2],0,op)),fixed=record("fixed counterexample "+name,"after",basic([2],0,op));need(old.result===1n&&fixed.result===1n,"both source model paths return success "+name);grad(old,old.g.x,[scale,scale],"observed old-source wrong gradient");grad(fixed,fixed.g.x,[2*scale,scale],"correct reverse-scan gradient");need(!old.s.events.some(x=>x.call==="f64binaryad_backward"),"original counterexample is unary path "+name);need(fixed.s.blocks.some(x=>x.function==="cumsumad_f64_v1_pullback")&&!old.s.blocks.some(x=>x.function==="cumsumad_f64_v1_pullback"),"actual old/after body selects vector pullback only after fix "+name);originalData(fixed);}
 for(const[shape,dim]of[[[],0],[[3],-1],[[2,1],1],[[1,2,2],-1],[[1,2,1,3],3],[[0,2],0]]){const r=record("rank/axis/empty "+JSON.stringify(shape)+"/"+dim,"after",basic(shape,dim,12));const axis=dim<0?dim+Math.max(1,shape.length):dim,expected=scanWords(Array(count(shape)).fill(bits(1)),shape,axis,true);need(r.result===1n&&r.s.error===0n,r.capture.label+" accepted");grad(r,r.g.x,expected,"complete raw gradient words");originalData(r);}
 const nontrivial=record("nontrivial explicit upstream","after",basic([4],0,12,[1,-2,3,-4]));grad(nontrivial,nontrivial.g.x,[-2,-3,-1,-4],"finite reverse accumulation");
 const nz=0x8000000000000000n;
 const signed=record("singleton signed zero first contribution","after",basic([2,1],-1,15,[nz,0n],{scanRetain:true}));grad(signed,signed.g.x,[nz,0n],"first contribution preserves complete signs");grad(signed,signed.g.scan,[nz,0n],"retained scan receives incoming words");
 const repeatState=signed.s,repeatGraph=signed.g;functions=afterFunctions;const repeat=invoke("f64ad_backward",[repeatState,repeatGraph.root,repeatGraph.seed,1n],repeatState);scenarios.push({label:"singleton repeated retained graph",mode:"after",return_value:String(repeat),complete_snapshot:snapshot(repeatState)});need(repeat===1n,"singleton repeat succeeds");grad(signed,signed.g.x,[nz,0n],"negative-zero plus negative-zero");need((repeatState.gradient_versions.get(repeatGraph.x)||0)===1,"existing leaf gradient Version modeled once");
 repeatState.gradients.set(repeatGraph.x,[0n,0n]);const againstPositive=invoke("f64ad_backward",[repeatState,repeatGraph.root,repeatGraph.seed,1n],repeatState);scenarios.push({label:"singleton existing positive-zero accumulation",mode:"after",return_value:String(againstPositive),complete_snapshot:snapshot(repeatState)});grad(signed,signed.g.x,[0n,0n],"ordinary accumulation differs from raw first-write");
 repeatState.gradients.delete(repeatGraph.x);repeatState.gradient_versions.delete(repeatGraph.x);const clear=invoke("f64ad_backward",[repeatState,repeatGraph.root,repeatGraph.seed,1n],repeatState);scenarios.push({label:"singleton clear and first-write rebind",mode:"after",return_value:String(clear),complete_snapshot:snapshot(repeatState)});grad(signed,signed.g.x,[nz,0n],"clear restores raw first contribution");
 const nestedBuilders=[
  ["exp after sum after scan",s=>{const x=make(s,[2],null),a=scan(s,x,0),b=sum(s,a),root=unary(s,b,12);return{x,root};},[2,1]],
  ["exp after scalar scan after sum",s=>{const x=make(s,[2],null),a=sum(s,x),b=scan(s,a,0),root=unary(s,b,12);return{x,root};},[1,1]],
  ["alternating exp/scan/tanh/scan",s=>{const x=make(s,[2],null),a=scan(s,x,0),b=unary(s,a,15),c=scan(s,b,0),d=unary(s,c,12),root=sum(s,d);return{x,root};},[3,1]],
  ["exp after sum of alternating scan/tanh/scan",s=>{const x=make(s,[2],null),a=scan(s,x,0),b=unary(s,a,15),c=scan(s,b,0),d=sum(s,c),root=unary(s,d,12);return{x,root};},[3,1]],
  ["sum broadcasting negative-zero before singleton scan",s=>{const x=make(s,[2,1],null),a=scan(s,x,1),b=sum(s,a),root=unary(s,b,15),seed=make(s,[],[nz],{requires:0});return{x,root,seed};},[nz,nz]],
  ["post-scan clone step",s=>{const x=make(s,[2],null),a=scan(s,x,0),b=unary(s,a,17),root=sum(s,b);return{x,root};},[2,1]],
  ["clone parent below post-scan unary",s=>{const x=make(s,[2],null),a=unary(s,x,17),b=scan(s,a,0),c=unary(s,b,12),root=sum(s,c);return{x,root};},[2,1]]
 ];
 for(const[label,build,expected]of nestedBuilders){const r=record(label,"after",build);need(r.result===1n&&r.s.error===0n,label+" accepted");grad(r,r.g.x,expected,"whole gradient");originalData(r);}
 for(const[op,name]of[[1,"add"],[3,"mul"]]){const r=record("scan parent double tracked "+name,"after",s=>{const x=make(s,[2],null),y=make(s,[2],op===1?[0,0]:[2,3]),b=binary(s,x,y,op),a=scan(s,b,0),u=unary(s,a,12),root=sum(s,u);return{x,y,binary:b,root};});need(r.result===1n,"double tracked terminal succeeds "+name);grad(r,r.g.x,op===1?[2,1]:[4,3],"left contribution");grad(r,r.g.y,op===1?[2,1]:[0,0],"right contribution");need(r.s.events.filter(e=>e.call==="f64binaryad_backward").length===1,"one original binary terminal dispatch "+name);originalData(r);}
 const shared=record("shared binary parent merges both edges","after",s=>{const x=make(s,[2],null),b=binary(s,x,x,1),a=scan(s,b,0),u=unary(s,a,12),root=sum(s,u);return{x,root};});grad(shared,shared.g.x,[4,2],"shared parent contribution combined once");need(shared.s.events.filter(e=>e.call==="gradient_accumulate"&&e.node===String(shared.g.x)).length===1,"shared binary terminal performs one modeled leaf merge");
 for(const[kind,call]of[[25,"f64mmad2806_backward"],[63291,"linear_f64_bias_backward"]]){const r=record("scan parent original terminal "+kind,"after",s=>{const p=make(s,[2],null,{kind}),a=scan(s,p,0),u=unary(s,a,12),root=sum(s,u);return{terminal:p,root};});need(r.result===1n&&r.s.events.some(e=>e.call===call&&JSON.stringify(e.words)===JSON.stringify([bits(2),bits(1)].map(hex))),"original terminal receives full reverse-scan vector "+kind);originalData(r);}
 const permutation=record("scan parent original permutation route","after",s=>{const x=make(s,[2,2],null),p=make(s,[2,2],null,{kind:44,parent:x,storage_owner:x,mapping:[0,2,1,3],storage:field(s,x,216),version_id:field(s,x,224)}),a=scan(s,p,1),u=unary(s,a,12),root=sum(s,u);return{x,permutation:p,root};});grad(permutation,permutation.g.x,[2,2,1,1],"inverse permutation after scan vector");need(permutation.s.blocks.some(x=>x.function==="f64permview_gradient_v1"),"exact old permutation body executed");
 const disabled=record("captured scan leaf disabled after forward","after",s=>{const g=basic([2],0,12,null,{scanRetain:true})(s);node(s,g.x).fields.set(32n,0n);return g;});need(disabled.result===1n&&!disabled.s.gradients.has(disabled.g.x),"current disabled parent does not receive leaf binding");grad(disabled,disabled.g.scan,[1,1],"scan retains its own incoming gradient despite disabled parent");
 for(const op of[12,14,15]){const build=s=>{const x=make(s,[2],null),u=unary(s,x,op),root=sum(s,u);return{x,root};},old=record("unchanged unary "+op,"before",build),fixed=record("unchanged unary "+op,"after",build);need(old.result===fixed.result&&JSON.stringify(old.capture.complete_snapshot.gradient_words)===JSON.stringify(fixed.capture.complete_snapshot.gradient_words),"old unary complete gradient preservation "+op);need(!fixed.s.blocks.some(x=>x.function==="cumsumad_f64_v1_pullback"),"no scan invocation on old unary "+op);}
 for(const mode of["unary-output","binary-left","binary-right"]){const r=record("stale Saved "+mode,"after",s=>{if(mode==="unary-output"){const g=basic([2],0,12,[1,1])(s);node(s,g.unary).version++;return g;}const x=make(s,[2],null),y=make(s,[2],[2,3]),b=binary(s,x,y,3),a=scan(s,b,0),root=unary(s,a,12),seed=make(s,[2],[1,1],{requires:0});node(s,mode==="binary-left"?x:y).version++;return{x,y,root,seed};});need(r.result===0n&&r.s.error===5n,"stale Saved refused "+mode);need(r.s.allocations===0&&r.s.gradients.size===0&&r.s.writes.length===0,"whole chain preflight precedes new allocation/gradient effects "+mode);}
 const freed=record("release false first pass","after",basic([2],0,12,[1,1]),{},0n);need(freed.result===1n,"first non-retained pass");const oldAlloc=freed.s.allocations,oldWrites=freed.s.writes.length;functions=afterFunctions;const refused=invoke("f64ad_backward",[freed.s,freed.g.root,freed.g.seed,0n],freed.s);scenarios.push({label:"released Saved second pass",mode:"after",return_value:String(refused),complete_snapshot:snapshot(freed.s)});need(refused===0n&&freed.s.error===5n&&freed.s.allocations===oldAlloc&&freed.s.writes.length===oldWrites,"released Saved refused before new effects");
 for(const nth of[1,2,3]){const r=record("private allocation failure "+nth,"after",basic([2],0,12,[1,1]),{fail_allocation:nth});need(r.result===0n&&r.s.error===9n&&r.s.gradients.size===0,"allocation failure returns original modeled failure without leaf write "+nth);}
 const writeFail=record("scan private write failure","after",basic([2],0,12,[1,1]),{fail_write:3});need(writeFail.result===0n&&writeFail.s.error===9n&&writeFail.s.gradients.size===0,"scan store failure stops before downstream gradient");
 const sumFail=record("sum private write failure","after",s=>{const x=make(s,[2],null),a=scan(s,x,0),b=sum(s,a),root=unary(s,b,12);return{x,root};},{fail_write:2});need(sumFail.result===0n&&sumFail.s.error===9n&&sumFail.s.gradients.size===0,"sum broadcast store failure stops before downstream gradient");
 return{schema:"heptatorch.f64-postscan.backward.NON_NATIVE-source-controls.v1",status:"PASS_FINITE_NON_NATIVE_SOURCE_MODELS",checks:checks.length,scenario_captures:scenarios.length,complete_checks:checks,complete_scenarios:scenarios,actual_HIA_bodies_interpreted:Object.keys(afterFunctions),scope:{not_native_execution:true,not_Torch_reference:true,not_CPython:true,not_full_Owner_transaction_emulation:true,abstract_validated_node_geometry:true,abstract_original_accumulation_and_terminal_helpers:true,old_scan_counterexample_is_SOURCE_branch_result:true,fused_model_only_exact_zero_one:true},future_actual_required:["same-image public57","two cold images and ELF/stack","real Saved Version/retained/Owner rollback","raw signed-zero native/Torch comparison"]};
}
