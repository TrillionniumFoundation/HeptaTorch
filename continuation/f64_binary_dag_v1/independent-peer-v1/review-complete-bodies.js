'use strict';

function defs(raw){return [...raw.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>({name:m[1],body:m[0],start:m.index,end:m.index+m[0].length}));}

function createBinaryDagPeerMachine(bodyMap, hooks) {
  const functions=new Map(),mask=(1n<<64n)-1n,names=s=>s.trim()?s.split(",").map(x=>x.trim().split(":")[0]):[];
  for(const [name,raw] of Object.entries(bodyMap)){const h=raw.match(/^fn (\w+)\(([^)]*)\).* entry\((\w+)\)\n/);if(!h||h[1]!==name)throw Error("header "+name);const blocks=new Map();let block;for(const line of raw.slice(h[0].length).trimEnd().split("\n")){const b=line.match(/^block (\w+)\(([^)]*)\)$/);if(b){block={args:names(b[2]),lines:[]};blocks.set(b[1],block)}else if(line!=="end"){if(!block)throw Error("outside block");block.lines.push(line.trim())}}functions.set(name,{entry:h[3],args:names(h[2]),blocks})}
  let operations=0;const calls=[],blocks=[];
  function invoke(name,args){calls.push(name);if(!functions.has(name)){if(!hooks[name])throw Error("explicit dependency missing "+name);return hooks[name](...args)}const f=functions.get(name);if(args.length!==f.args.length)throw Error("arity "+name);const env=new Map(f.args.map((x,i)=>[x,args[i]]));let label=f.entry,incoming=args;const vals=s=>names(s).map(x=>{if(!env.has(x))throw Error("SSA "+name+" "+x);return env.get(x)});
    for(;;){if(++operations>2000000)throw Error("finite budget");const b=f.blocks.get(label);if(!b||b.args.length!==incoming.length)throw Error("block arity "+name+" "+label);blocks.push(name+"."+label);b.args.forEach((x,i)=>env.set(x,incoming[i]));let advanced=false;
      for(const line of b.lines){if(++operations>2000000)throw Error("finite budget");let m=line.match(/^(\w+):\w+ = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/);
        if(m){const a=vals(m[3]),op=m[2];let v;if(op==="const"){const n=m[4]?.match(/"value":(\d+)/);if(!n)throw Error("integer literal");v=BigInt(n[1])}else if(op==="call")v=invoke(JSON.parse(m[4]).function,a);else if(op==="select")v=a[0]?a[1]:a[2];else if(op.startsWith("compare.")){const q=op.slice(8);v=q==="eq"?a[0]===a[1]:q==="ne"?a[0]!==a[1]:q==="lt"?a[0]<a[1]:q==="le"?a[0]<=a[1]:q==="gt"?a[0]>a[1]:q==="ge"?a[0]>=a[1]:(()=>{throw Error(op)})()}else if(op==="bool.and")v=!!a[0]&&!!a[1];else if(op==="bool.or")v=!!a[0]||!!a[1];else if(op==="bool.not")v=!a[0];else if(op==="int.add.wrap")v=(a[0]+a[1])&mask;else if(op==="int.sub.wrap")v=(a[0]-a[1])&mask;else if(op==="int.mul.wrap")v=(a[0]*a[1])&mask;else if(op==="int.shl.checked"){if(a[1]>=64n)throw Error("shift");v=(a[0]<<a[1])&mask}else if(op==="int.div.checked"){if(a[1]===0n)throw Error("division by zero");v=a[0]/a[1]}else if(op==="int.shr.checked"){if(a[1]>=64n)throw Error("shift");v=a[0]>>a[1]}else if(op==="bit.and")v=a[0]&a[1];else if(op==="bit.or")v=a[0]|a[1];else if(op==="bit.xor")v=a[0]^a[1];else throw Error("primitive "+op);env.set(m[1],v);continue}
        m=line.match(/^ret\(([^)]*)\)$/);if(m){const a=vals(m[1]);if(a.length!==1)throw Error("return");return a[0]}m=line.match(/^jump (\w+)\(([^)]*)\)$/);if(m){label=m[1];incoming=vals(m[2]);advanced=true;break}m=line.match(/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/);if(m){if(!env.has(m[1]))throw Error("branch");const yes=env.get(m[1]);label=yes?m[2]:m[4];incoming=vals(yes?m[3]:m[5]);advanced=true;break}throw Error("line "+line)
      }if(!advanced)throw Error("no transfer")
    }
  }
  return{invoke,calls,blocks,operationCount:()=>operations};
}

function createBinaryDagPeerHarness(bodies, machineFactory, options={}) {
  const memory=new Map(),nodes=new Map(),saved=new Map(),holds=new Map(),events=[];
  const state={}, buf=new ArrayBuffer(8), dv=new DataView(buf), mask=(1n<<64n)-1n;
  let serial=0n, savedSerial=1000n, holdSerial=7000n, arena=1000000000n, machine;
  const ptr=n=>100000n+n*1024n, get=a=>memory.get(a)||0n, put=(a,v)=>(memory.set(a,v),1n);
  const field=(n,o)=>get(ptr(n)+BigInt(o)), set=(n,o,v)=>put(ptr(n)+BigInt(o),BigInt(v));
  const bits=x=>{dv.setFloat64(0,x,false);return dv.getBigUint64(0,false)};
  const number=w=>{dv.setBigUint64(0,w,false);return dv.getFloat64(0,false)};
  const arithmetic=(a,b,op)=>bits(op===1n?number(a)+number(b):op===2n?number(a)-number(b):number(a)*number(b));
  const error=code=>{if(get(0n)===0n)put(0n,code);events.push({event:"terror",requested:String(code),first:String(get(0n))});return 0n};
  put(80n,777n);
  function make(values,shape=[values.length],requires=true,privateValue=false){
    const id=++serial, words=values.map(x=>typeof x==="bigint"?x:bits(x)), node={id,shape:[...shape],words,gradient:null,retained:null,version:0n,geometry:true,retain:false};
    nodes.set(id,node); set(id,0,shape.length);set(id,8,words.length);set(id,32,requires?1:0);set(id,64,id);set(id,192,privateValue?0:1);set(id,200,privateValue?2:0);set(id,208,privateValue?0:1);set(id,216,id+10000n);set(id,224,id+20000n);set(id,240,1);set(id,304,1);set(id,320,id);set(id,576,4);return id;
  }
  function capture(n){const id=++savedSerial;saved.set(id,{node:n,version:nodes.get(n).version,live:true});return id}
  function record(y,op,left,right){
    set(y,32,1);set(y,40,op);set(y,48,left);set(y,56,right);set(y,72,field(left,32));set(y,80,field(right,32));set(y,200,0);set(y,192,1);set(y,208,1);
    if(op===3n){set(y,280,capture(left));set(y,288,capture(right))}
    events.push({event:"record",node:String(y),operation:String(op),parents:[String(left),String(right)],flags:[String(field(y,72)),String(field(y,80))]});return y;
  }
  function copy(target,gradient){const t=nodes.get(target);const v=gradient===0n?t.words.map(()=>bits(1)):nodes.get(gradient).words;return make(v,t.shape,false,true)}
  function addLeaf(n,g,retained=false){const node=nodes.get(n), w=nodes.get(g).words, key=retained?"retained":"gradient";node[key]=node[key]===null?[...w]:node[key].map((a,i)=>arithmetic(a,w[i],1n));events.push({event:retained?"retained_write":"leaf_write",node:String(n),words:node[key].map(x=>x.toString(16).padStart(16,"0"))});return 1n}
  function terminal(n){const x=nodes.get(n);return x&&x.geometry&&field(n,576)===4n&&field(n,32)===1n&&field(n,40)===0n&&x.words.length<=256?1n:0n}
  const hooks={
    dptr:(_s,n)=>{if(!nodes.has(n))throw Error("model dptr missing "+n);return ptr(n)},
    getw:(_s,a)=>get(a),putw:(_s,a,v)=>put(a,v),terror:(_s,c)=>error(c),
    f64ad_geometry:(_s,n)=>{const x=nodes.get(n);return x&&x.geometry&&x.shape.length<=4&&field(n,32)<=1n&&field(n,64)===n&&field(n,576)===4n?1n:0n},
    f64permview_operand_v1:(_s,n)=>terminal(n),
    f64mmad2806_previous_f64ad_node_valid:(_s,n)=>nodes.has(n)&&field(n,40)===0n&&nodes.get(n).geometry?1n:0n,
    f64ad_binding_valid:()=>1n,
    f64ad_saved_valid:(_s,id,n)=>{const x=saved.get(id);return x&&x.live&&x.node===n?1n:0n},
    graph_saved_check:(_s,id)=>{const x=saved.get(id);if(!x||!x.live)return error(5n);if(x.version!==nodes.get(x.node).version)return error(6n);events.push({event:"saved_check",saved:String(id),node:String(x.node)});return 1n},
    gradient_shape_matches:(_s,a,b)=>nodes.has(a)&&nodes.has(b)&&JSON.stringify(nodes.get(a).shape)===JSON.stringify(nodes.get(b).shape)?1n:0n,
    valid:(_s,n)=>nodes.has(n)?n:0n,tensor_dtype:(_s,n)=>field(n,576),
    alloc:(_s,bytes)=>{if(options.failAllocator)return error(3n);const at=arena;arena+=bytes+64n;const id=++holdSerial,row=2000000000n+id*64n;holds.set(id,{row,live:true});put(row+16n,id);put(80n,id);for(let i=0n;i<bytes;i+=8n)put(at+i,0n);events.push({event:"alloc",hold:String(id),bytes:String(bytes)});return at},
    so_slot_lookup:(_s,kind,id)=>kind===6n&&holds.get(id)?.live?holds.get(id).row:0n,
    so_storage_release:(_s,id)=>options.failHoldRelease?1n:0n,
    so_slot_drop:(_s,kind,id)=>{const h=holds.get(id);if(kind!==6n||!h?.live)return 1n;h.live=false;events.push({event:"hold_release",hold:String(id)});return 0n},
    saved_release:(_s,id)=>{if(id===0n)return 1n;const s=saved.get(id);if(!s?.live)return error(9n);s.live=false;events.push({event:"saved_release",saved:String(id)});return 1n},
    backward_getw:(_s,a)=>get(a),
    f64binaryad_previous_binary:()=>error(7n),
    f64binaryad_add_tensor:(_s,op,a,b)=>{if(nodes.get(a).words.length!==nodes.get(b).words.length)return error(2n);return make(nodes.get(a).words.map((v,i)=>arithmetic(v,nodes.get(b).words[i],op)),nodes.get(a).shape,false,true)},
    f64binaryad_multiply_tensor:(_s,op,a,b)=>hooks.f64binaryad_add_tensor(_s,3n,a,b),
    f64inplacead_record:(_s,y,op,a,b)=>record(y,op,a,b),
    f64ad_seed:(_s,n,g)=>{events.push({event:"seed",node:String(n)});return copy(n,g)},
    f64inplacead_gradient_copy:(_s,n,g,p)=>{if(p!==2n)throw Error("copy policy");return copy(n,g)},
    f64ad_empty_like:(_s,n)=>make(nodes.get(n).words.map(()=>0n),nodes.get(n).shape,false,true),
    tget:(_s,n,i)=>nodes.get(n).words[Number(i)],
    taddr:(_s,n,i)=>3000000000n+n*4096n+i*8n,
    typed_store:(_s,a,width,v)=>{if(width!==8n)throw Error("width");const o=a-3000000000n,n=o/4096n,i=Number((o%4096n)/8n);if(!nodes.has(n)||i>=nodes.get(n).words.length)throw Error("store bounds");nodes.get(n).words[i]=v;return 1n},
    add64:(a,b)=>arithmetic(a,b,1n),
    version_can_bump:()=>1n,bump_version:(_s,n)=>(nodes.get(n).version++,1n),
    retained_row:(_s,n)=>4000000000n+n*128n,
    so_uget:(_s,a)=>{const o=a-4000000000n;if(o>=0n&&o%128n===56n){return nodes.get(o/128n)?.retain?1n:0n}return get(a)},
    f64binaryad_retain:(_s,n,g)=>nodes.get(n).retain?addLeaf(n,g,true):1n,
    f64binaryad_computed_leaf:(_s,n,g)=>addLeaf(n,g),
    f64binaryad_add_leaf:(_s,n,g)=>addLeaf(n,g),
    f64binaryad_sum_computed:(_s,a,b)=>hooks.f64binaryad_add_tensor(_s,1n,a,b),
    release_backward_saved:(_s,n)=>machine.invoke("release_backward_saved_body",[_s,n]),
    ranknf64partial_clear:(_s,grads,root)=>{for(let i=1n;i<=root;i++)if(get(grads+i*8n)!==0n)return error(9n);events.push({event:"clear_all_private_gradients",root:String(root)});return 1n},
    mse_f64_v1_node_valid:(_s,n)=>field(n,40)===63292n?1n:0n,
    f64binaryad_previous_f64ad_node_valid:(_s,n)=>field(n,40)===0n?1n:0n,
    f64permview_valid_v1:()=>0n,f64cloneview_parent_v1:()=>0n,
    f64ad_node_valid:(_s,n)=>field(n,40)===0n||field(n,40)===63292n?1n:machine.invoke("f64binaryad_node_valid",[_s,n]),
    f64binaryad_previous_f64ad_backward:()=>error(7n)
  };
  for(const name of ["main3884calls_getw_48","main3884calls_getw_49","main3884calls_getw_27","main3884calls_getw_23"])hooks[name]=hooks.getw;
  machine=machineFactory(bodies,hooks);
  const bin=(op,a,b)=>machine.invoke("binary",[state,BigInt(op),a,b]);
  const backward=(n,g=0n,retain=0n)=>machine.invoke("f64ad_backward",[state,n,g,retain]);
  const inspect=n=>{const x=nodes.get(n);const words=v=>v===null?null:v.map(w=>w.toString(16).padStart(16,"0"));return{id:String(n),kind:String(field(n,40)),shape:x.shape,values:words(x.words),gradient:words(x.gradient),retained:words(x.retained),freed:String(field(n,328)),version:String(x.version)}};
  return{make,record,bin,backward,inspect,machine,state,nodes,saved,holds,events,field,set,get,put,bits,number,error,mutate(n,values){const x=nodes.get(n);x.words=values.map(v=>bits(v));x.version++},retain(n){nodes.get(n).retain=true},resetError(){put(0n,0n)},terminal};
}

function runBinaryDagPeerControls(bodies,machineFactory,harnessFactory) {
 const results=[],assertions=[]; const assert=(ok,label)=>{assertions.push({label,passed:!!ok});if(!ok)throw Error(label)};
 const hex=x=>{const b=new ArrayBuffer(8),d=new DataView(b);d.setFloat64(0,x,false);return d.getBigUint64(0,false).toString(16).padStart(16,"0")};
 function run(label,fn){const options={},h=harnessFactory(bodies,machineFactory,options),start=assertions.length;let ids=[];fn(h,options,a=>{ids=a},assert,hex);results.push({label,qualification:"EXPLICIT_NON_NATIVE_ACTUAL_HIA_TEXT",assertions:assertions.slice(start),nodes:ids.map(h.inspect),error:String(h.get(0n)),events:h.events,interpreted_operations:h.machine.operationCount(),interpreted_functions:[...new Set(h.machine.calls.filter(n=>Object.hasOwn(bodies,n)))].sort()})}
 const grad=(h,n,values,check,label)=>check(JSON.stringify(h.inspect(n).gradient)===JSON.stringify(values.map(hex)),label);
 run("shared parent receives both edges before one apply",(h,o,keep,check)=>{
  const a=h.make([2],[],true),b=h.make([3],[],true),u=h.bin(1,a,b),y=h.bin(3,u,u);h.retain(u);h.retain(y);check(h.backward(y)===1n,"nested shared mul succeeds");grad(h,a,[10],check,"left leaf gets 10");grad(h,b,[10],check,"right leaf gets 10");check(h.inspect(u).retained[0]===hex(10),"shared intermediate retained once with full 10");check(h.events.filter(e=>e.event==="retained_write"&&e.node===String(u)).length===1,"shared intermediate applied once");keep([a,b,u,y])
 });
 run("asymmetric diamond merges later sibling contribution",(h,o,keep,check)=>{
  const a=h.make([2],[],true),b=h.make([3],[],true),u=h.bin(3,a,b),v=h.bin(1,u,b),y=h.bin(3,v,u);h.retain(u);check(h.backward(y)===1n,"diamond succeeds");grad(h,a,[45],check,"diamond da=45");grad(h,b,[36],check,"diamond db=36");check(h.inspect(u).retained[0]===hex(15),"u receives 9 plus 6");keep([a,b,u,v,y])
 });
 run("distinct ready branches share one leaf",(h,o,keep,check)=>{
  const a=h.make([2],[],true),b=h.make([3],[],true),c=h.make([5],[],true),u=h.bin(3,a,b),v=h.bin(3,a,c),y=h.bin(1,u,v);check(h.backward(y)===1n,"two-branch backward succeeds");grad(h,a,[8],check,"a gets 3+5");grad(h,b,[2],check,"b gets 2");grad(h,c,[2],check,"c gets 2");check(h.events.filter(e=>e.event==="leaf_write"&&e.node===String(a)).length===1,"shared leaf published once");keep([a,b,c,u,v,y])
 });
 run("shared subtraction preserves signed zero seed",(h,o,keep,check)=>{
  const a=h.make([2,-3]),b=h.make([4,5]),u=h.bin(1,a,b),y=h.bin(2,u,u),g=h.make([0,-0],[2],false);const before=h.inspect(g).values;h.retain(u);check(h.backward(y,g)===1n,"u-u backward succeeds");grad(h,a,[0,0],check,"left zero derivative");grad(h,b,[0,0],check,"right zero derivative");check(JSON.stringify(h.inspect(g).values)===JSON.stringify(before),"seed +/-0 words unchanged");keep([a,b,u,y,g])
 });
 run("single tracked right nested subtraction unary sign flip",(h,o,keep,check)=>{
  const a=h.make([1,2,3,4]),b=h.make([2,3,4,5]),c=h.make([10,10,10,10],[4],false),u=h.bin(1,a,b),y=h.bin(2,c,u),g=h.make([0,-0,2,-2],[4],false);const before=h.inspect(g).values;check(h.backward(y,g)===1n,"constant-minus-DAG succeeds");grad(h,a,[-0,0,-2,2],check,"a receives exact negated seed");grad(h,b,[-0,0,-2,2],check,"b receives exact negated seed");check(h.inspect(c).gradient===null,"constant untouched");check(JSON.stringify(h.inspect(g).values)===JSON.stringify(before),"non-asymmetric seed untouched");keep([a,b,c,u,y,g])
 });
 run("no-Saved data mutation does not invalidate nested add/sub",(h,o,keep,check)=>{
  const a=h.make([2],[]),b=h.make([3],[]),c=h.make([7],[],false),u=h.bin(1,a,b),y=h.bin(2,u,c);h.mutate(a,[90]);h.mutate(b,[-30]);h.mutate(c,[11]);check(h.backward(y)===1n,"mutation on no-Saved DAG succeeds");grad(h,a,[1],check,"mutated a derivative 1");grad(h,b,[1],check,"mutated b derivative 1");check(h.inspect(c).gradient===null,"mutated constant no grad");keep([a,b,c,u,y])
 });
 run("no-Saved nested repeated backward remains reusable",(h,o,keep,check)=>{
  const a=h.make([2],[]),b=h.make([3],[]),u=h.bin(1,a,b),y=h.bin(2,u,a);h.retain(u);h.retain(y);check(h.backward(y)===1n,"first no-Saved backward");check(h.backward(y)===1n,"second no-Saved backward");grad(h,a,[0],check,"repeated cancelling a");grad(h,b,[2],check,"repeated b accumulates 2");check(h.inspect(u).retained[0]===hex(2),"retained intermediate accumulates");check(h.inspect(y).freed==="0"&&h.inspect(u).freed==="0","no-Saved flags not marked freed");keep([a,b,u,y])
 });
 run("retain_graph then release and repeated failure",(h,o,keep,check)=>{
  const a=h.make([2],[]),b=h.make([3],[]),u=h.bin(3,a,b),y=h.bin(1,u,a);check(h.backward(y,0n,1n)===1n,"first retain_graph succeeds");check(h.inspect(u).freed==="0","Saved still live");check(h.backward(y)===1n,"second release succeeds");grad(h,a,[8],check,"two da=(3+1)*2");grad(h,b,[4],check,"two db=2*2");const n=h.events.filter(e=>/write$/.test(e.event)).length;check(h.backward(y)===0n&&h.get(0n)===5n,"third rejects freed Saved status5");check(h.events.filter(e=>/write$/.test(e.event)).length===n,"third performs no gradient publication");keep([a,b,u,y])
 });
 run("deep Saved version failure before seed or leaf write",(h,o,keep,check)=>{
  const a=h.make([2],[]),b=h.make([3],[]),c=h.make([5],[]),u=h.bin(3,a,b),y=h.bin(1,u,c);h.retain(y);h.mutate(a,[9]);check(h.backward(y)===0n&&h.get(0n)===6n,"deep version mismatch retains status6");check(!h.events.some(e=>e.event==="seed"||/write$/.test(e.event)),"preflight rejects before any seed/retained/leaf operation");check(h.inspect(y).retained===null,"SOURCE ordering boundary: binary retained root remains absent");keep([a,b,c,u,y])
 });
 run("deep malformed captured flag rejected structurally",(h,o,keep,check)=>{
  const a=h.make([2],[]),b=h.make([3],[]),u=h.bin(1,a,b),v=h.bin(1,u,a);h.set(u,72,2n);const y=h.bin(1,v,b);check(y===0n&&h.get(0n)===7n,"deep captured flag=2 rejected");check(!h.events.some(e=>e.event==="seed"||/write$/.test(e.event)),"invalid admission publishes no gradient");keep([a,b,u,v])
 });
 run("parent not older prevents cycle admission",(h,o,keep,check)=>{
  const a=h.make([2],[]),b=h.make([3],[]),u=h.bin(1,a,b),v=h.bin(1,u,a);h.set(u,48,v);const z=h.bin(1,v,b);check(z===0n&&h.get(0n)===7n,"future/cyclic parent rejected");keep([a,b,u,v])
 });
 run("arithmetic consuming MSE node remains outside domain",(h,o,keep,check)=>{
  const a=h.make([2],[]),m=h.make([3],[]);h.set(m,40,63292n);check(h.bin(1,m,a)===0n&&h.get(0n)===7n,"MSE parent not admitted by new binary helper");keep([a,m])
 });
 run("validator allocation failure preserves error and old hold",(h,o,keep,check)=>{
  const a=h.make([2],[]),b=h.make([3],[]),u=h.bin(1,a,b),v=h.bin(1,u,a);const old=h.get(80n);o.failAllocator=true;const z=h.bin(1,v,b);check(z===0n&&h.get(0n)===3n,"allocator status3 is not fallback status7");check(h.get(80n)===old,"old hold restored on failed scratch allocation");keep([a,b,u,v])
 });
 run("validator cleanup failure rejects and restores old hold",(h,o,keep,check)=>{
  const a=h.make([2],[]),b=h.make([3],[]),u=h.bin(1,a,b),v=h.bin(1,u,a);const old=h.get(80n);o.failHoldRelease=true;const z=h.bin(1,v,b);check(z===0n&&h.get(0n)===9n,"hold release failure is not accepted");check(h.get(80n)===old,"old hold restored after release failure");keep([a,b,u,v])
 });
 run("empty nested DAG uses explicit empty seed",(h,o,keep,check)=>{
  const a=h.make([],[0]),b=h.make([],[0]),u=h.bin(1,a,b),v=h.bin(2,a,b),y=h.bin(3,u,v),g=h.make([],[0],false);check(h.backward(y)===0n&&h.get(0n)===2n,"empty implicit seed rejected shape2");h.resetError();check(h.backward(y,g)===1n,"explicit empty seed succeeds");grad(h,a,[],check,"empty a gradient shape remains [0]");grad(h,b,[],check,"empty b gradient shape remains [0]");keep([a,b,u,v,y,g])
 });
 run("shared Storage constant alias remains a distinct untracked edge",(h,o,keep,check)=>{
  const a=h.make([2],[]),b=h.make([3],[]),c=h.make([2],[],false);h.set(c,216,h.field(a,216));h.set(c,224,h.field(a,224));const u=h.bin(1,a,b),y=h.bin(2,u,c);check(h.backward(y)===1n,"alias constant accepted");grad(h,a,[1],check,"tracked a is not cancelled by untracked alias");grad(h,b,[1],check,"b receives 1");check(h.inspect(c).gradient===null,"alias constant receives none");keep([a,b,c,u,y])
 });
 run("existing terminal path stays selected",(h,o,keep,check)=>{
  const a=h.make([2],[]),b=h.make([3],[]),y=h.bin(3,a,b);check(h.backward(y)===1n,"old terminal mul backward succeeds");grad(h,a,[3],check,"old da=3");grad(h,b,[2],check,"old db=2");check(!h.machine.calls.includes("mse_f64_v1_backward"),"old path does not enter new queue");keep([a,b,y])
 });
 return{schema:"independent-f64-binary-dag-actual-text-finite-controls.v1",status:"EXPLICIT_NON_NATIVE",cases:results.length,assertion_count:assertions.length,passed:assertions.every(x=>x.passed),actual_HIA_native:false,actual_CPython:false,actual_Torch:false,actual_Owner_allocator:false,controls:results};
}

function runIndependentBinaryDagSelectors(bodies, machineFactory) {
 const results=[];
 for(const kind of [1n,2n,3n]){
  const words=new Map([[0n,0n],[80n,0n],[96n,0n],[104n,0n],[4088n,0n],[1000n,0n],[1032n,1n],[1040n,kind],[1328n,0n],[1576n,4n]]),writes=[];
  const hooks={
   retainedfreed57_v1_request:()=>1n,saved6prefix_v1_request:()=>1n,
   getw:(_s,a)=>words.get(a)||0n,main3884calls_getw_26:(_s,a)=>words.get(a)||0n,
   so_uget:(_s,a)=>a===16n?8n:0n,getr:(_q,a)=>a===40n?1n:2n,
   rankn_previous_public_node:(_s,h)=>h,dptr:()=>1000n,tensor_dtype:()=>4n,
   putw:(_s,a,v)=>{words.set(a,v);writes.push({address:String(a),value:String(v)});return 1n}
  };
  const m=machineFactory(bodies,hooks),result=m.invoke("saved6prefix_v1_prepare",[{}, {}, 512n]);
  if(result!==0n||m.calls.includes("f64binaryad_retain"))throw Error("unexpected selector "+kind);
  results.push({kind:String(kind),status:"EXPLICIT_NON_NATIVE_SELECTOR_ONLY",result:String(result),complete_calls:m.calls,complete_blocks:m.blocks,complete_writes:writes,root_gradient_call:false});
 }
 return results;
}

function captureIndependentBinaryDagFailure(bodies,machineFactory,harnessFactory) {
 const h=harnessFactory(bodies,machineFactory,{}),a=h.make([2],[]),b=h.make([3],[]),c=h.make([5],[]),u=h.bin(3,a,b),y=h.bin(1,u,c);
 h.retain(y);h.mutate(a,[9]);
 const before=[a,b,c,u,y].map(h.inspect),out=h.backward(y);
 return {
  schema:"f64-binary-dag-retained-deep-saved-source-boundary.v1",
  status:"SOURCE_ORDERING_CONFIRMED_NON_NATIVE_ONLY",
  operation:"u=a*b; y=u+c; y.retain_grad(); mutate(a); y.backward()",
  before,after:[a,b,c,u,y].map(h.inspect),result:String(out),first_error:String(h.get(0n)),
  events:h.events,complete_interpreted_call_names:h.machine.calls,complete_interpreted_block_names:h.machine.blocks,
  not_run:["CPython","Torch","HIA native","Owner trial/rollback"],
  claim:"All reachable Saved checks precede queue seed/retain/leaf publication; retained y remains absent in this explicit primitive/memory model.",
  comparison_status:"THIS IS A TORCH_QUALIFICATION_GAP, NOT A TORCH_PASS"
 };
}

async function runIndependentBinaryDagPeer(input, readWhole, U) {
 const checks=[],check=(condition,label)=>{checks.push({passed:!!condition,label});if(!condition)throw Error(label)},raws={};
 const idsame=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const fetched=await Promise.allSettled(Object.entries(input.physical_inputs).map(async([role,pin])=>({role,pin,raw:await readWhole(pin)})));
 for(const item of fetched){if(item.status!=="fulfilled")throw item.reason;const {role,pin,raw}=item.value;check(typeof raw==="string"&&idsame(U.identity(raw),pin),"complete physical identity "+role);raws[role]=raw}
 const C=JSON.parse(raws.component),I=JSON.parse(raws.fixed_input),S=JSON.parse(raws.source_contract),bodies={};
 function unitRaw(id){for(const [role,pin]of Object.entries(input.physical_inputs))if(pin.blob_sha===id.blob_sha)return raws[role];return undefined}
 function typed(raw){const m=raw.match(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\)/);if(!m)throw Error("typed header");return {name:m[1],parameters:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],results:m[3]?m[3].split(","):[],effects:m[4].split(",").sort()}}
 function exactEdit(raw,edits,inverse,label){for(const e of inverse?[...edits].reverse():edits){const from=inverse?e.after:e.before,to=inverse?e.before:e.after;check(typeof from==="string"&&from.length>0&&raw.split(from).length===2,"unique "+label);raw=raw.replace(from,to)}return raw}
 check(C.replacements.length===6&&C.additions.length===2,"exact six replacements and two additions");
 for(const r of C.replacements){
  const raw=unitRaw(r.parent_unit);check(typeof raw==="string"&&raw.slice(...r.parent_range)===r.before,"complete whole-unit before "+r.name);
  check(idsame(U.identity(r.before),r.before_identity)&&idsame(U.identity(r.after),r.after_identity),"before/after identities "+r.name);
  check(exactEdit(r.before,r.edits,false,r.name+" forward")===r.after,"complete forward "+r.name);
  check(exactEdit(r.after,r.edits,true,r.name+" inverse")===r.before,"complete inverse "+r.name);
  check(JSON.stringify(typed(r.before))===JSON.stringify(typed(r.after)),"unchanged complete typed ABI "+r.name);
  bodies[r.name]=r.after;
 }
 for(const r of C.additions){
  check(idsame(U.identity(r.body),r.identity),"complete helper identity "+r.name);
  const base=r.source_body;check(idsame(U.identity(base.raw),base.identity),"complete helper predecessor identity "+r.name);
  const src=unitRaw(base.unit);if(src!==undefined)check(src.slice(...base.range)===base.raw,"helper whole-unit predecessor "+r.name);
  const renamed=base.raw.replace("fn "+base.name+"(","fn "+r.name+"(");
  check(exactEdit(renamed,r.edits||[],false,r.name+" helper")===r.body,"complete helper derivation "+r.name);
  check(exactEdit(r.body,r.edits||[],true,r.name+" helper inverse")===renamed,"complete helper inverse "+r.name);
  bodies[r.name]=r.body;
 }
 for(const row of I.actual_functions.filter(x=>typeof x.raw==="string")){
  check(idsame(U.identity(row.raw),row.identity),"unchanged complete function identity "+row.name);
  const unit=S.complete_units.find(x=>x.name===row.source.unit_name);
  check(unit&&idsame(unit,row.source.unit),"original Source C binds complete helper unit "+row.name);
  const raw=unitRaw(row.source.unit);if(raw!==undefined)check(raw.slice(...row.source.range)===row.raw,"actual complete helper range "+row.name);
  bodies[row.name]=row.raw;
 }
 const allocator=I.allocator_source_correspondence;
 check(idsame(U.identity(allocator.raw),allocator.identity)&&allocator.raw.includes('{"function":"memory_fill"}'),"allocator source zero-fill is a declared non-executed boundary");
 for(const [role,name]of [["unit26","hold_release"],["unit26","release_backward_saved_body"],["unit53","f64ad_backward"]]){
  const found=defs(raws[role]).filter(x=>x.name===name);check(found.length===1,"unique actual full "+name);bodies[name]=found[0].body;
 }
 const selectorBodies={};
 for(const [role,name]of [["unit57","saved6prefix_v1_prepare"],["unit26","saved6prefix_v1_select"]]){
  const found=defs(raws[role]).filter(x=>x.name===name);check(found.length===1,"unique actual full "+name);selectorBodies[name]=found[0].body;
 }
 const controls=runBinaryDagPeerControls(bodies,createBinaryDagPeerMachine,createBinaryDagPeerHarness);
 const selector_controls=runIndependentBinaryDagSelectors(selectorBodies,createBinaryDagPeerMachine);
 const boundary=captureIndependentBinaryDagFailure(bodies,createBinaryDagPeerMachine,createBinaryDagPeerHarness);
 return {schema:"independent-f64-binary-dag-source-peer-return.v1",status:"FINITE_SOURCE_CHECKS_COMPLETE_WITH_RETAINED_FAILURE_PREFIX_GAP",qualification:false,physical_inputs:input.physical_inputs,binding_checks:checks,binding_check_count:checks.length,controls,selector_controls,selector_case_count:selector_controls.length,selector_assertion_count:selector_controls.length*2,boundary,model_frontiers:input.model_frontiers,actual_execution:{CPython:false,Torch:false,native:false,Owner:false,full_graph:false}};
}
