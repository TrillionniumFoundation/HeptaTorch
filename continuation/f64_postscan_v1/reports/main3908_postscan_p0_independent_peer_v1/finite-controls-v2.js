function runPostscanFiniteControls(component,cut,extra,U,history) {
 const MASK=(1n<<64n)-1n,checks=[],cases=[],functions={};
 function need(v,label){if(!v)throw Error("postscan finite control: "+label);checks.push(label);}
 const bodyMap=Object.fromEntries(cut.complete_functions.map(x=>[x.name,x.body]));
 for(const x of extra)bodyMap[x.name]=x.body;
 const selected=["f64ad_node_valid","f64ad_chain_check","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward","f64binaryad_retain","f64mixed3128_linear_step","f64ad_step","f64clone_seed_previous_f64ad_step","f64inplacead_previous_f64ad_step","f64ad_vjp_word","f64mmad2806_previous_f64ad_vjp_word","cumsumad_f64_v1_pullback","cumsumad_f64_v1_check","release_backward_saved"];
  function parseFunction(name,raw){
  const h=/^fn ([^(]+)\(([^)]*)\).*entry\(([^)]*)\)\n/.exec(raw),blocks={},ms=[...raw.matchAll(/^block ([^(]+)\(([^)]*)\)\n/gm)];
  need(h&&h[1]===name,"actual HIA text parsed "+name);
  for(let i=0;i<ms.length;i++)blocks[ms[i][1]]={args:ms[i][2]?ms[i][2].split(",").map(x=>x.split(":")[0]):[],lines:raw.slice(ms[i].index+ms[i][0].length,i+1<ms.length?ms[i+1].index:raw.length-4).split("\n").filter(Boolean)};
  return {args:h[2].split(",").map(x=>x.split(":")[0]),entry:h[3],blocks};
 }
 for(const name of selected){need(typeof bodyMap[name]==="string","complete interpreted function "+name);functions[name]=parseFunction(name,bodyMap[name]);}
 const replacement=component.replacements[0];
 const buf=new ArrayBuffer(8),dv=new DataView(buf);
 const word=x=>{dv.setFloat64(0,x,false);return dv.getBigUint64(0,false);};
 const number=x=>{dv.setBigUint64(0,x,false);return dv.getFloat64(0,false);};
 const hex=x=>x.toString(16).padStart(16,"0");
 const pp=id=>id*4096n,rr=id=>0x100000000n+id*256n,aa=(id,i)=>0x200000000n+id*4096n+i*8n;
 const getNode=(s,id)=>{const n=s.nodes.get(id);if(!n)throw Error("NON_NATIVE missing descriptor "+id);return n;};
 function node(s,id,kind,shape,values,more={}) {
  const count=shape.length?shape.reduce((a,b)=>a*b,1):1;
  if(count!==values.length)throw Error("NON_NATIVE fixture shape mismatch");
  const n={id,kind:BigInt(kind),shape,words:values.map(word),requires:1n,parent:0n,right:0n,retain:false,freed:0n,geometry:true,owner:true,...more};s.nodes.set(id,n);
  const p=pp(id),mem=(off,v)=>s.mem.set(p+BigInt(off),BigInt(v));mem(0,shape.length);mem(8,count);mem(32,n.requires);mem(40,n.kind);mem(48,n.parent);mem(56,n.right);mem(72,kind===0?0:1);mem(80,(kind===1||kind===3)?1:0);
  for(let i=0;i<shape.length;i++)mem(96+8*i,shape[i]);
  mem(176,kind===63290?(n.axis??0)+1:0);mem(208,10);mem(216,10000n+id);mem(224,20000n+id);mem(240,1);mem(328,n.freed);mem(576,4);
  if(kind===3){mem(280,30000n+id*2n);mem(288,30001n+id*2n);}
  if([12,14,15].includes(kind))mem(296,40000n+id);
  if(kind===13)mem(280,40000n+id);
  s.mem.set(rr(id)+56n,n.retain?1n:0n);
  return n;
 }
 function fresh(){return {nodes:new Map(),mem:new Map(),error:0n,next:100n,gradients:new Map(),calls:[],blocks:[],steps:0,allocations:[],stores:[],released:[],savedChecks:[],seedCalls:[],failure:{},deposits:[]};}
 function alloc(s,parent,words,why){const src=getNode(s,parent);if(s.failure.allocateFor===parent){s.error=9n;s.calls.push({name:"NON_NATIVE allocation failure",node:String(parent),why});return 0n;}const id=s.next++;node(s,id,0,[...src.shape],new Array(words.length).fill(0),{requires:0n});getNode(s,id).words=[...words];s.allocations.push({id:String(id),like:String(parent),why});return id;}
 function deposit(s,nodeid,gradient,why){if(s.failure.retainAt===nodeid&&why==="retained"){s.error=9n;return 0n;}const n=getNode(s,nodeid),g=getNode(s,gradient);if(g.words.length!==n.words.length){s.error=9n;return 0n;}const old=s.gradients.get(nodeid);s.gradients.set(nodeid,old?old.map((w,i)=>word(number(w)+number(g.words[i]))):[...g.words]);s.deposits.push({node:String(nodeid),why,words:g.words.map(hex)});return 1n;}
 function external(name,args,s) {
  const a=args;
  if(name==="dptr")return pp(a[1]);
  if(name==="getw"||/^main3884calls_getw_/.test(name)){return a[1]===0n?s.error:(s.mem.get(a[1])??0n);}
  if(name==="so_uget")return s.mem.get(a[1])??0n;
  if(name==="terror"){s.error=a[1];s.calls.push({name,code:String(a[1])});return 0n;}
  if(name==="valid")return s.nodes.has(a[1])?1n:0n;
  if(name==="f64ad_geometry"){const n=s.nodes.get(a[1]);return n&&n.geometry&&n.owner?1n:0n;}
  if(name==="f64ad_binding_valid")return getNode(s,a[1]).owner?1n:0n;
  if(name==="gradient_shape_matches"){const x=s.nodes.get(a[1]),y=s.nodes.get(a[2]);return x&&y&&JSON.stringify(x.shape)===JSON.stringify(y.shape)?1n:0n;}
  if(name==="f64leafviewad_previous_node_valid_v1"){const n=s.nodes.get(a[1]);if(!n||!n.geometry||!n.owner)return 0n;if(n.kind===1n||n.kind===3n)return invoke("f64binaryad_node_valid",a,s);return [0n,12n,13n,14n,15n,17n,25n,63291n].includes(n.kind)?1n:0n;}
  if(name==="f64leafviewad_selected_v1"||name==="f64permview_valid_v1")return 0n;
  if(name==="f64permview_operand_v1"){const n=s.nodes.get(a[1]);return n&&n.kind===0n&&n.geometry&&n.owner?1n:0n;}
  if(name==="is_contiguous")return 1n;
  if(name==="f64ad_saved_valid")return 1n;
  if(name==="graph_saved_check"){s.savedChecks.push(String(a[1]));if((s.failure.savedIds||[]).includes(String(a[1]))){s.error=5n;return 0n;}return 1n;}
  if(name==="f64inplacead_saved_check"){s.calls.push({name,node:String(a[1])});return 1n;}
  if(name==="f64ad_seed"||name==="f64seedversion_original_seed"){s.seedCalls.push({name,node:String(a[1]),seed:String(a[2])});return a[2]===0n?alloc(s,a[1],getNode(s,a[1]).words.map(()=>word(1)),"implicit seed"):a[2];}
  if(name==="f64ad_empty_like")return alloc(s,a[1],getNode(s,a[1]).words.map(()=>0n),"scratch");
  if(name==="tget"){const n=getNode(s,a[1]);if(a[2]>=BigInt(n.words.length))throw Error("NON_NATIVE tget OOB");return n.words[Number(a[2])];}
  if(name==="taddr"){const n=getNode(s,a[1]);if(a[2]>=BigInt(n.words.length))throw Error("NON_NATIVE taddr OOB");return aa(a[1],a[2]);}
  if(name==="typed_store"){if(a[2]!==8n)throw Error("NON_NATIVE width");const at=a[1]-0x200000000n,id=at/4096n,index=Number(at%4096n/8n),n=getNode(s,id);const ordinal=s.stores.length+1;s.stores.push({ordinal,node:String(id),index,word:hex(a[3])});if(s.failure.storeAt===ordinal){s.error=9n;return 0n;}n.words[index]=a[3];if(s.failure.errorAfterStoreAt===ordinal)s.error=9n;return 1n;}
  if(name==="u1524_rankn_i64_dim_inner"){const n=getNode(s,a[1]);return BigInt(n.shape.slice(Number(a[2])+1).reduce((v,x)=>v*x,1));}
  if(name==="publiccumsum3595_add")return word(number(a[0])+number(a[1]));
  if(name==="half_mul_f64")return word(number(a[0])*number(a[1]));
  if(name==="half_div_f64")return word(number(a[0])/number(a[1]));
  if(name==="half_addsub_f64")return word(a[2]===2n?number(a[0])-number(a[1]):number(a[0])+number(a[1]));
  if(name==="native_elu_fma64")return word(number(a[0])*number(a[1])+number(a[2]));
  if(name==="retained_row")return rr(a[1]);
  if(name==="gradient_binding")return s.gradients.has(a[1])?999n:0n;
  if(name==="f64inplacead_gradient_copy"){return alloc(s,a[1],a[2]===0n?getNode(s,a[1]).words.map(()=>word(1)):getNode(s,a[2]).words,"retained copy");}
  if(name==="f64savedfix_accumulate_body")return deposit(s,a[1],a[2],"retained");
  if(name==="f64ad_accumulate")return deposit(s,a[1],a[2],"leaf");
  if(name==="dtype_original_release_backward_saved"){const n=getNode(s,a[1]);s.released.push(String(a[1]));n.freed=1n;s.mem.set(pp(a[1])+328n,1n);s.mem.set(pp(a[1])+280n,0n);s.mem.set(pp(a[1])+288n,0n);s.mem.set(pp(a[1])+296n,0n);return 1n;}
  if(name==="dtype_mask_release")return 1n;
  if(name==="f64binaryad_add_leaf"||name==="f64binaryad_computed_leaf"){return getNode(s,a[1]).requires===0n?1n:deposit(s,a[1],a[2],"binary leaf");}
  if(name==="f64binaryad_add_tensor"||name==="f64binaryad_multiply_tensor"||name==="f64binaryad_sum_computed"){
   const x=name==="f64binaryad_sum_computed"?a[1]:a[2],y=name==="f64binaryad_sum_computed"?a[2]:a[3],xx=getNode(s,x),yy=getNode(s,y);
   const out=xx.words.map((v,i)=>word(name==="f64binaryad_multiply_tensor"?number(v)*number(yy.words[i]):number(v)+number(yy.words[i])));
   return alloc(s,x,out,"binary temporary");
  }
  if(name==="linear_f64_bias_preflight"||name==="f64mmad2806_preflight")return 1n;
  if(name==="linear_f64_bias_backward"||name==="f64mmad2806_backward"){s.calls.push({name,node:String(a[1]),gradient:String(a[2]),retain:String(a[3])});return 1n;}
  if(name==="f64savedjoin_canonical_backward"){s.calls.push({name,node:String(a[1])});return 1n;}
  throw Error("NON_NATIVE unimplemented primitive "+name);
 }
  function invoke(name,args,s){
  if(!functions[name])return external(name,args,s);
  const f=functions[name];let block=f.entry,values=args;
  while(true){if(++s.steps>2000000)throw Error("NON_NATIVE bounded evaluator budget");s.blocks.push({fn:name,block});const b=f.blocks[block],v=new Map(b.args.map((n,i)=>[n,values[i]]));let transition=false;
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
 }
 function snapshot(s,result){
  return {result:String(result),error:String(s.error),steps:s.steps,gradients:[...s.gradients].map(([n,w])=>({node:String(n),words:w.map(hex)})),calls:s.calls,blocks:s.blocks,allocations:s.allocations,stores:s.stores,released:s.released,saved_checks:s.savedChecks,seed_calls:s.seedCalls,deposits:s.deposits,all_descriptors:[...s.nodes.values()].map(n=>({id:String(n.id),kind:String(n.kind),shape:n.shape,requires:String(n.requires),parent:String(n.parent),right:String(n.right),retain:n.retain,freed:String(n.freed),words:n.words.map(hex)}))};
 }
 function run(label,setup,mode="after",retain=0n){
  functions.f64clonejoin_previous_backward=parseFunction("f64clonejoin_previous_backward",replacement[mode]);const s=fresh(),cfg=setup(s);let result,thrown=null;
  try{result=invoke("f64clonejoin_previous_backward",[0n,cfg.root,cfg.seed,retain],s);}catch(e){thrown={name:e.name,message:e.message,stack:e.stack};result=0n;}
  const out=snapshot(s,result);out.label=label;out.mode=mode;out.scope="NON_NATIVE actual HIA control-flow with explicit JS memory/Owner/arithmetic primitives";out.thrown=thrown;cases.push(out);history(out);need(thrown===null,label+" interpreted without unsupported path");return out;
 }
 const words=xs=>xs.map(x=>hex(word(x))),grad=(r,id)=>r.gradients.find(x=>x.node===String(id))?.words;
 function eq(actual,expected,label){need(JSON.stringify(actual)===JSON.stringify(expected),label);}
 function base(s,{nested=false,clone=false,noGrad=false,shape=[3]}={}){const size=shape.reduce((a,b)=>a*b,1);node(s,1n,0,shape,new Array(size).fill(0),{requires:noGrad?0n:1n});let parent=1n;if(clone){node(s,2n,17,shape,new Array(size).fill(0),{parent,retain:false});parent=2n;}node(s,3n,63290,shape,new Array(size).fill(0),{parent,retain:true});parent=3n;if(nested){node(s,4n,63290,shape,new Array(size).fill(0),{parent,retain:true});parent=4n;}node(s,6n,12,shape,new Array(size).fill(1),{parent,retain:true});node(s,7n,0,shape,size===3?[1,2,4]:new Array(size).fill(1),{requires:0n});return {root:6n,seed:7n};}
 const old=run("old-scan-default-tanh-counterexample",s=>base(s),"before"),fixed=run("new-scan-reverse-prefix",s=>base(s));
 eq(grad(old,1),words([1,2,4]),"old actual body reaches wrong pointwise result");eq(grad(fixed,1),words([7,6,4]),"new actual body computes reverse-prefix");
 need(old.blocks.some(x=>x.fn==="f64mmad2806_previous_f64ad_vjp_word"&&x.block==="tanh"),"old actual branch enters default tanh");
 need(!fixed.blocks.some(x=>x.fn==="f64mmad2806_previous_f64ad_vjp_word"&&x.block==="tanh"),"scan does not enter old tanh");
 eq(grad(fixed,3),words([1,2,4]),"scan retained gradient keeps incoming contribution");eq(fixed.released,["6"],"scan has no invented Saved release");
 const nested=run("nested-scan",s=>base(s,{nested:true}));eq(grad(nested,1),words([17,10,4]),"two scan pullbacks compose");
 const cloned=run("scan-to-clone-computed-flag",s=>base(s,{clone:true}));eq(grad(cloned,1),words([7,6,4]),"clone after scan preserves computed contribution");
 need(cloned.seed_calls.some(x=>x.name==="f64seedversion_original_seed"&&x.node==="1"),"computed flag reaches original clone seed-version route");
 const stopped=run("scan-parent-requires-grad-disabled",s=>base(s,{noGrad:true}));need(grad(stopped,1)===undefined,"disabled parent receives no gradient");eq(grad(stopped,3),words([1,2,4]),"disabled-parent scan retains its own incoming gradient");need(!stopped.blocks.some(x=>x.fn==="cumsumad_f64_v1_pullback"),"disabled parent skips pullback");
 function sum(s,{empty=false,noGrad=false}={}){const shape=empty?[0]:[3],count=empty?0:3;node(s,1n,0,shape,new Array(count).fill(0),{requires:noGrad?0n:1n});node(s,2n,63290,shape,new Array(count).fill(0),{parent:1n});node(s,3n,7,[],[0],{parent:2n,retain:true});node(s,4n,12,[],[1],{parent:3n,retain:true});node(s,5n,0,[],[2],{requires:0n});return{root:4n,seed:5n};}
 const summed=run("post-sum-to-scan",s=>sum(s));eq(grad(summed,1),words([6,4,2]),"sum broadcast then scan exact dyadic gradient");eq(grad(summed,3),words([2]),"sum retains scalar incoming seed");
 const empty=run("empty-sum-parent",s=>sum(s,{empty:true}));eq(grad(empty,1),[],"empty parent receives empty gradient");need(empty.result==="1"&&empty.stores.length===1,"empty vector paths perform no vector stores");
 function binary(s){node(s,1n,0,[2],[2,3]);node(s,2n,0,[2],[5,7]);node(s,3n,3,[2],[10,21],{parent:1n,right:2n,retain:true});node(s,4n,63290,[2],[10,31],{parent:3n,retain:true});node(s,5n,12,[2],[1,1],{parent:4n,retain:true});node(s,6n,0,[2],[1,1],{requires:0n});return{root:5n,seed:6n};}
 const bi=run("mid-chain-two-parent-binary",s=>binary(s));eq(grad(bi,1),words([10,7]),"binary left typed contribution");eq(grad(bi,2),words([4,3]),"binary right typed contribution");eq(bi.released,["5","3"],"unary and binary Saved release only");
 need(bi.saved_checks.includes("30006")&&bi.saved_checks.includes("30007"),"both original binary Saved checked");need(bi.blocks.some(x=>x.fn==="f64binaryad_backward"),"mid-chain binary delegates to original actual body");
 const held=run("retain-graph-keeps-saved",s=>binary(s),"after",1n);eq(held.released,[],"retain_graph preserves Saved");eq(grad(held,1),grad(bi,1),"retain_graph does not change leaf contribution");
 const unaryFail=run("preflight-unary-saved-version-failure",s=>{const c=base(s);s.failure.savedIds=["40006"];return c;});need(unaryFail.result==="0"&&unaryFail.error==="5","unary stale Saved rejected");need(unaryFail.allocations.length===0&&unaryFail.deposits.length===0&&unaryFail.released.length===0&&unaryFail.seed_calls.length===0,"unary preflight failure precedes mutable work");
 const rightFail=run("preflight-right-binary-saved-failure",s=>{const c=binary(s);s.failure.savedIds=["30007"];return c;});need(rightFail.result==="0"&&rightFail.error==="5","right Saved failure retained");eq(rightFail.saved_checks,["40005","30006","30007"],"whole chain checks root and both parents in order");need(rightFail.allocations.length===0&&rightFail.deposits.length===0&&rightFail.released.length===0,"right Saved rejection before gradient publication");
 const freed=run("preflight-freed-binary",s=>{const c=binary(s);const n=getNode(s,3n);n.freed=1n;s.mem.set(pp(3n)+328n,1n);s.mem.set(pp(3n)+280n,0n);s.mem.set(pp(3n)+288n,0n);return c;});need(freed.result==="0"&&freed.error==="5"&&freed.deposits.length===0,"freed binary retains status5 before gradients");
 const storeFail=run("sum-store-failure",s=>{const c=sum(s);s.failure.storeAt=2;return c;});need(storeFail.result==="0"&&storeFail.error==="9"&&grad(storeFail,1)===undefined,"sum failed store stops before leaf");need(storeFail.stores.length===2,"failed store not retried");
 const stateFail=run("sum-successful-store-with-error-state",s=>{const c=sum(s);s.failure.errorAfterStoreAt=2;return c;});need(stateFail.result==="0"&&stateFail.error==="9"&&stateFail.stores.length===2&&grad(stateFail,1)===undefined,"sum inspects state even when store returns1");
 const allocFail=run("scan-pullback-allocation-failure",s=>{const c=base(s);s.failure.allocateFor=1n;return c;});need(allocFail.result==="0"&&allocFail.error==="9"&&grad(allocFail,1)===undefined,"pullback allocation failure stops");eq(allocFail.released,["6"],"post-preflight failure honestly preserves earlier original release");
 const retainFail=run("scan-retained-gradient-failure",s=>{const c=base(s);s.failure.retainAt=3n;return c;});need(retainFail.result==="0"&&retainFail.error==="9"&&grad(retainFail,1)===undefined,"retain failure stops before parent");
 const badSeed=run("non-scalar-implicit-seed-rejected",s=>{const c=base(s);c.seed=0n;return c;});need(badSeed.error==="2"&&badSeed.allocations.length===0&&badSeed.saved_checks.length===0,"shape rejection precedes chain and allocation");
 const badOwner=run("original-owner-admission-rejection",s=>{const c=base(s);getNode(s,6n).owner=false;return c;});need(badOwner.error==="7"&&badOwner.allocations.length===0&&badOwner.deposits.length===0,"original Owner admission failure stays rejection");
 function ordinary(s){node(s,1n,0,[2],[0,0]);node(s,2n,12,[2],[2,4],{parent:1n,retain:true});node(s,3n,0,[2],[1,2],{requires:0n});return{root:2n,seed:3n};}
 const prior=run("ordinary-unary-before",s=>ordinary(s),"before"),next=run("ordinary-unary-after",s=>ordinary(s));
 eq({gradient:grad(prior,1),retained:grad(prior,2),released:prior.released,error:prior.error},{gradient:grad(next,1),retained:grad(next,2),released:next.released,error:next.error},"ordinary unary observable projection unchanged");
 return {schema:"heptatorch.f64-postscan.independent-NON_NATIVE-controls.v1",status:"PASS_FINITE_SOURCE_MODELS_ONLY",checks,cases,interpreter_functions:selected,arithmetic:"JS binary64 primitives; selected dyadic fixtures only; no native FMA, compiler, actual Torch or memory allocator",validation_boundary:"Actual chain/binary/cumsum predicates interpreted; original geometry/Owner/primitive storage are explicit NON_NATIVE stubs, not actual qualification",actual_native:false,actual_Torch:false,actual_CPython:false,production_changed:false};
}
