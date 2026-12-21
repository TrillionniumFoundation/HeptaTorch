function reviewMseQueueBridge(input,U,G,Interpreter,capture){
 "use strict";
 if(typeof capture!=="function")throw Error("complete pre-assertion capture required");
 const checks=[],cases=[],derivations=[],all=new Map();let activeFixture=null;
 try {
 function need(v,label){checks.push({label,pass:!!v});if(!v){const e=Error(label);e.complete_partial={checks,cases,derivations};throw e;}}
 const ident=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 const parse=raw=>{const m=new Map();for(const x of raw.matchAll(/^fn (\w+)\([^\n]*\) entry\(\w+\)$/gm)){const end=raw.indexOf("\nend\n",x.index)+5;if(end<5||m.has(x[1]))throw Error("complete unique function "+x[1]);m.set(x[1],raw.slice(x.index,end));}return m;};
 for(const key of ["bridge","combined","original_component","generator","derivation_input"])need(same(ident(input[key].complete_raw),input[key].pin),"whole input "+key);
 for(const r of input.original_functions){need(!all.has(r.name),"unique original "+r.name);need(same(ident(r.complete_body),r.identity),"whole original body "+r.name);need(r.end-r.offset===r.identity.bytes,"whole original range "+r.name);all.set(r.name,r.complete_body);}
 const bridge=parse(input.bridge.complete_raw),combined=parse(input.combined.complete_raw),original=parse(input.original_component.complete_raw),D=JSON.parse(input.derivation_input.complete_raw);
 need(bridge.size===4&&combined.size===34&&original.size===23,"four bridges / thirty-four combined / original twenty-three");
 for(const [name,body]of bridge){need(combined.get(name)===body,"bridge actual combined body "+name);all.set(name,body);}
 need(D.deposit===all.get("ranknf64partialversion_deposit"),"original complete physical deposit");
 function derive(before,pairs,label){
  let after=before;const edits=[];
  for(const [from,to,count]of pairs){need(after.split(from).length-1===count,label+" exact occurrences "+from);for(let i=0;i<count;i++){const offset=after.indexOf(from);edits.push({offset,before:from,after:to});after=after.slice(0,offset)+to+after.slice(offset+from.length);}}
  let reverse=after;for(const e of [...edits].reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,label+" inverse coordinate "+e.offset);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
  need(reverse===before,label+" complete inverse");derivations.push({label,before,after,edits});return after;
 }
 const dep=derive(D.deposit,[
 ["fn ranknf64partialversion_deposit(","fn mse_f64_v1_deposit(",1],
 ['{"function":"ranknmmad3128_gradient"}','{"function":"mse_f64_v1_private_gradient"}',2],
 ['{"function":"ranknmmad3128_shape_equal"}','{"function":"gradient_shape_matches"}',1],
 ['  v26:u64 = const() {"value":1}\n  v27:bool = compare.le(v25,v26)\n','  v26:u64 = const() {"value":2}\n  v27:bool = compare.le(v25,v26)\n',1],
 ['{"function":"ranknmmad3128_accumulate_fill"}','{"function":"mse_f64_v1_accumulate_fill"}',1],
 ['{"function":"ranknf64partialversion_sum"}','{"function":"mse_f64_v1_partial_sum"}',1]],"independent seven-edit deposit");
 need(dep===bridge.get("mse_f64_v1_deposit"),"actual full deposit afterimage");
 for(const [key,before]of Object.entries(D.consumers)){
  const name=parse(before).keys().next().value;need(original.get(name)===before,"actual old consumer "+name);
  const pairs=key==="apply"?[['{"function":"ranknf64partialversion_leaf"}','{"function":"f64binaryad_computed_leaf"}',1]]:[['{"function":"ranknf64partialversion_deposit"}','{"function":"mse_f64_v1_deposit"}',key==="deposit_pair"?2:1]];
  const after=derive(before,pairs,"consumer "+key);need(combined.get(name)===after,"actual combined consumer "+name);
 }
 for(const name of ["mse_f64_v1_node_valid","mse_f64_v1_make"]){
  const old=original.get(name),now=combined.get(name);let first=0,last=0;while(first<Math.min(old.length,now.length)&&old[first]===now[first])first++;while(last<Math.min(old.length,now.length)-first&&old[old.length-1-last]===now[now.length-1-last])last++;
  const from=old.slice(first,old.length-last),to=now.slice(first,now.length-last);
  need(from.includes('{"value":4}')&&from.includes('{"value":8}')&&to.includes('"function":"mse_f64_v1_sum_profile_lanes"'),"explicit prior lane-profile change "+name);
  need(derive(old,[[from,to,1]],"historical lane binding "+name)===now,"whole lane binding afterimage "+name);
 }
 need(combined.get("mse_f64_v1_sum_profile_lanes").includes('{"value":4}'),"current fixed CPU reduction profile lane4");
 for(const [name,body]of original)if(!["mse_f64_v1_node_valid","mse_f64_v1_make"].includes(name)&&!Object.values(D.consumers).some(raw=>raw.startsWith("fn "+name+"(")))need(combined.get(name)===body,"other original body unchanged "+name);
 all.set("mse_f64_v1_deposit_pair",combined.get("mse_f64_v1_deposit_pair"));
 const hia=[...all.values()].join("");
 const bits=x=>{const d=new DataView(new ArrayBuffer(8));d.setFloat64(0,x,true);return d.getBigUint64(0,true);};
 const value=x=>{const d=new DataView(new ArrayBuffer(8));d.setBigUint64(0,x,true);return d.getFloat64(0,true);};

 function fixture(family=220n){
  const S={byte_length:1073741824,error:0n,mem:new Map(),slots:new Set(),trace:[],external:[],writes:[],setup:[],nextSlot:2000n,nextAllocation:0x10000000n,storeOrdinal:0,failStoreAt:0};
  const H=1n<<63n,ptr=n=>0x100000n+n*1024n,row=(kind,token)=>0x400000n+kind*0x1000000n+token*128n;
  const get=p=>p===0n?S.error:(S.mem.get(p)||0n);
  const direct=(p,v)=>{if(p===0n)S.error=BigInt(v);else S.mem.set(p,BigInt(v));};
  const put=(p,v)=>{S.writes.push({address:String(p),word:String(v)});direct(p,v);return 1n;};
  const field=(n,o)=>get(ptr(n)+BigInt(o));
  function slot(kind){const token=S.nextSlot++;S.slots.add(kind+":"+token);return token;}
  function addr(n,i){
   const rank=Number(field(n,0));let linear=i,offset=0n;
   for(let axis=rank-1;axis>=0;axis--){const size=field(n,96+axis*8);if(!size)throw Error("NON_NATIVE empty address");const coordinate=linear%size;linear/=size;offset+=coordinate*field(n,128+axis*8);}
   return field(n,16)+offset*8n;
  }
  direct(8n,1);direct(120n,5000);direct(4088n,family);
  let vm;
  function external(name,args){
   const [s,a,b,c,d]=args;let out;
   if(name==="dptr")out=ptr(a);
   else if(name==="getw"||name==="so_uget"||name==="backward_getw"||/^main3884calls_getw_/.test(name))out=get(a);
   else if(name==="putw"||name==="so_uput")out=put(a,b);
   else if(name==="terror"){if(S.error===0n)S.error=a;out=0n;}
   else if(name==="dtype_width")out=({0:4n,1:2n,2:8n,4:8n,5:2n,6:2n})[String(s)]||0n;
   else if(name==="object_address")out=a&~H;
   else if(name==="descriptor_page"||name==="storage_capacity")out=1n;
   else if(name==="memory_fill"){for(let j=0n;j<b;j+=8n)put(a+j,c);out=1n;}
   else if(name==="so_slot_new")out=slot(a);
   else if(name==="so_slot_lookup")out=S.slots.has(a+":"+b)?row(a,b):0n;
   else if(name==="so_slot_drop"){out=S.slots.delete(a+":"+b)?1n:0n;}
   else if(name==="alloc"){
    const base=S.nextAllocation;S.nextAllocation+=a+64n;const storage=slot(2n),hold=slot(6n),r=row(2n,storage);
    put(r+16n,base);put(r+24n,a);put(r+40n,1n);put(r+48n,1n);put(r+56n,0n);put(row(6n,hold)+16n,storage);put(80n,hold);out=H+base;
   }
   else if(name==="incoming_same_shape")out=vm.run("ua2019_gradient_shape_matches",[s,a,b]);
   else if(name==="taddr")out=addr(a,b);
   else if(name==="tget")out=get(addr(a,b));
   else if(name==="typed_store"){
    if(b!==8n)throw Error("NON_NATIVE only F64 store");
    S.storeOrdinal++;out=S.failStoreAt&&S.storeOrdinal===S.failStoreAt?0n:put(a,c);
   }
   else if(name==="version_can_bump"){const vr=row(3n,field(a,224));out=S.slots.has("3:"+field(a,224))&&get(vr+16n)<18446744073709551615n?1n:0n;}
   else if(name==="bump_version"){const vr=row(3n,field(a,224));out=put(vr+16n,get(vr+16n)+1n);}
   else if(name==="tversion")out=get(row(3n,field(a,224))+16n);
   else if(name==="add64")out=bits(value(s)+value(a));
   else if(name==="half_addsub_f64")out=bits(b===2n?value(s)-value(a):value(s)+value(a));
   else if(name==="half_mul_nan_word")out=0n; // finite F64 words; this marker cannot select the F64 arithmetic branch.
   else if(name==="dtype_original_gradient_gc_enqueue")out=1n; // no modeled drain or reclamation.
   else if(name==="so_storage_release"||name==="so_version_release")out=1n; // call-order only, no reclamation claim.
   else throw Error("unmodelled external reached "+name);
   S.external.push({name,args:args.map(x=>typeof x==="bigint"?{u64:String(x)}:"NON_NATIVE_MEMORY"),returned:{u64:String(out)}});
   return out;
  }
  vm=Interpreter(hia,external,x=>S.trace.push(x));
  function make(shape,words=[],options={}){
   const shapeAt=0x50000n;for(let i=0;i<4;i++)direct(shapeAt+BigInt(i*8),shape[i]===undefined?0:shape[i]);
   const n=vm.run("typed_descriptor",[S,BigInt(shape.length),shapeAt,0n,1n,4n]);
   if(!n)throw Error("actual descriptor fixture allocation failed");
   for(let i=0;i<words.length;i++)direct(addr(n,BigInt(i)),bits(words[i]));
   if(options.requires!==undefined)direct(ptr(n)+32n,options.requires);
   if(options.kind!==undefined)direct(ptr(n)+40n,options.kind);
   S.setup.push({kind:"actual-HIA-typed-descriptor-plus-explicit-input-fields",node:String(n),shape,words_hex:words.map(x=>bits(x).toString(16).padStart(16,"0")),options});
   return n;
  }
  function snapshot(result){
   return {returned:{u64:String(result)},status:{u64:String(S.error)},complete_fixture_setup:S.setup,complete_call_block_trace:S.trace,complete_external_calls:S.external,complete_model_writes:S.writes,final_slots:[...S.slots].sort(),
    final_memory:[...S.mem].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0).map(([p,v])=>({address:String(p),word:String(v)}))};
  }
  activeFixture={S,H,ptr,row,get,put,direct,field,slot,addr,make,vm,snapshot};return activeFixture;
 }
 function record(label,M,result,expected){
  const full={label,scope:"NON_NATIVE_ACTUAL_HIA_WITH_EXPLICIT_MEMORY_AND_PRIMITIVES",...M.snapshot(result)};
  capture(label,full);cases.push(full);expected();
 }

 const queue=0x20010000n;
 for(const shape of [[],[2],[1,1,1,2]]){
  const M=fixture(),parent=M.make(shape,shape.length?[3,4]:[3],{requires:1,kind:63292}),gradient=M.vm.run("f64ad_seed",[M.S,parent,0n]),rawBefore=M.field(gradient,200);
  const r=M.vm.run("mse_f64_v1_deposit",[M.S,queue,parent,parent,gradient,0n]);
  record("actual-allocator-seed-and-deposit-rank-"+shape.length,M,r,()=>{
   need(rawBefore===2n,"real allocator raw ownership2 rank"+shape.length);
   need(r===1n&&M.S.error===0n,"new deposit succeeds rank"+shape.length);
   need(M.field(gradient,0)===BigInt(shape.length),"rank preserved "+shape.length);
   need(M.field(gradient,200)===1n&&M.get(queue+parent*8n)===gradient,"single queue hold installed "+shape.length);
   need(M.get(M.addr(gradient,0n))===bits(1),"actual seed one "+shape.length);
  });
 }
 {
  const M=fixture(),parent=M.make([],[1],{requires:1}),left=M.make([],[2]),right=M.make([],[3]),r=M.vm.run("mse_f64_v1_deposit_pair",[M.S,queue,parent,parent,parent,left,right]);
  record("same-parent-two-sides-owned-merge",M,r,()=>{
   need(r===1n&&M.S.error===0n,"same parent pair succeeds");need(M.get(queue+parent*8n)===left,"one canonical parent queue slot");
   need(M.get(M.addr(left,0n))===bits(5),"two contributions summed once");
   need(M.field(left,200)===1n&&M.field(right,200)===0n,"owned merge retains one queue hold");
   need(M.get(M.row(3n,M.field(left,224))+16n)===1n,"owned prior version bumped");
  });
 }
 {
  const M=fixture(),parent=M.make([],[1],{requires:1}),left=M.make([],[2]),right=M.make([],[3]);
  const first=M.vm.run("mse_f64_v1_deposit",[M.S,queue,parent,parent,left,0n]),r=M.vm.run("mse_f64_v1_deposit",[M.S,queue,parent,parent,right,1n]),sum=M.get(queue+parent*8n);
  record("borrowed-prior-gets-new-summed-gradient",M,r,()=>{
   need(first===1n&&r===1n&&M.S.error===0n,"borrowed merge succeeds");need(sum!==left&&sum!==right&&sum>0n,"borrowed merge creates distinct gradient");
   need(M.get(M.addr(sum,0n))===bits(5),"borrowed sum word");need(M.get(M.addr(left,0n))===bits(2)&&M.get(M.addr(right,0n))===bits(3),"both original data unchanged");
   need(M.field(left,200)===0n&&M.field(right,200)===0n&&M.field(sum,200)===1n,"borrowed hold transfer exact");
  });
 }
 for(const [label,offset,word]of [["raw3",200,3],["tracked",32,1],["node-reference",208,1],["gradient-reference",400,1]]){
  const M=fixture(),parent=M.make([],[1],{requires:1}),gradient=M.make([],[2]);M.direct(M.ptr(gradient)+BigInt(offset),word);M.S.setup.push({kind:"explicit-invalid-input",offset,word});
  const writes=M.S.writes.length,r=M.vm.run("mse_f64_v1_deposit",[M.S,queue,parent,parent,gradient,1n]);
  record("reject-"+label,M,r,()=>{need(r===0n&&M.S.error===9n,"reject "+label);need(M.get(queue+parent*8n)===0n,"no queue publication "+label);need(M.S.writes.length===writes,"no model write before rejection "+label);});
 }
 {
  const M=fixture(),parent=M.make([2],[1,2],{requires:1}),gradient=M.make([1],[3]),writes=M.S.writes.length,r=M.vm.run("mse_f64_v1_deposit",[M.S,queue,parent,parent,gradient,1n]);
  record("reject-real-shape-mismatch",M,r,()=>{need(r===0n&&M.S.error===9n,"shape mismatch rejected");need(M.S.writes.length===writes&&M.get(queue+parent*8n)===0n,"shape refusal before publication");});
 }
 for(const family of [220n,217n]){
  const M=fixture(family),parent=M.make([],[1],{requires:1}),gradient=M.make([],[2]),deposit=M.vm.run("mse_f64_v1_deposit",[M.S,queue,parent,parent,gradient,1n]),leaf=M.vm.run("f64binaryad_computed_leaf",[M.S,parent,gradient]);
  const retained={binding:M.field(parent,384),nodeRefs:M.field(gradient,208),gradRefs:M.field(gradient,400)};
  M.put(M.ptr(gradient)+200n,0n);M.S.setup.push({kind:"explicit-post-queue-hold-clear-input",node:String(gradient),source:"unchanged mse_f64_v1_run clear stage"});
  const binding=M.vm.run("gradient_binding",[M.S,parent]),unbound=M.vm.run("gradient_unbind",[M.S,parent]);
  record("scalar-leaf-binding-retain-and-unbind-family-"+family,M,unbound,()=>{
   need(deposit===1n&&leaf===1n&&M.S.error===0n,"actual scalar leaf accepts new private queue family"+family);
   need(retained.binding===gradient&&retained.nodeRefs===1n&&retained.gradRefs===1n,"first complete physical retain family"+family);
   need(binding===gradient,"binding survives queue hold clear family"+family);need(unbound===1n&&M.field(parent,384)===0n&&M.field(parent,392)===0n&&M.field(parent,360)===0n,"complete binding clear family"+family);
   need(M.field(gradient,208)===0n&&M.field(gradient,400)===0n,"complete reference release family"+family);
  });
 }

 {
  const M=fixture(),parent=M.make([],[1],{requires:1,kind:13}),a=M.make([],[2]),b=M.make([],[3]);
  M.direct(M.row(1n,M.field(parent,192))+56n,1);
  const first=M.vm.run("f64binaryad_retain",[M.S,parent,a]),old=M.field(parent,384),oldWord=M.get(M.addr(old,0n));
  const second=M.vm.run("f64binaryad_retain",[M.S,parent,b]),next=M.field(parent,384);
  record("retained-nonleaf-copies-and-replaces-distinct-gradient",M,second,()=>{
   need(first===1n&&second===1n&&M.S.error===0n,"real retained leaf chain succeeds");
   need(old!==a&&next!==old&&next!==b,"both retained bindings are distinct private values");
   need(oldWord===bits(2)&&M.get(M.addr(next,0n))===bits(5),"retained values sum correctly");
   need(M.field(old,208)===0n&&M.field(old,400)===0n,"previous retained reference released");
   need(M.field(next,208)===1n&&M.field(next,400)===1n,"replacement retained reference acquired");
   need(M.field(a,208)===0n&&M.field(a,400)===0n&&M.field(b,208)===0n&&M.field(b,400)===0n,"incoming queue contributions are not retained directly");
  });
 }
 for(const owned of [0n,1n]){
  const M=fixture(),parent=M.make([2],[1,2],{requires:1}),left=M.make([2],[2,4]),right=M.make([2],[3,5]);
  const first=M.vm.run("mse_f64_v1_deposit",[M.S,queue,parent,parent,left,owned]);
  M.S.failStoreAt=M.S.storeOrdinal+2;
  const r=M.vm.run("mse_f64_v1_deposit",[M.S,queue,parent,parent,right,1n]);
  record("explicit-store-refusal-"+(owned?"owned-inplace":"borrowed-new-output"),M,r,()=>{
   need(first===1n&&r===0n,"store refusal propagated "+owned);
   need(M.get(queue+parent*8n)===left,"queue slot not replaced after failed store "+owned);
   need(M.field(left,200)===1n&&M.field(right,200)===2n,"hold cleanup not falsely reported "+owned);
   need(M.get(M.addr(left,0n))===bits(owned?5:2)&&M.get(M.addr(left,1n))===bits(4),"partial write accurately exposed "+owned);
  });
 }
 {
  const M=fixture(),gradient=M.make([],[2]),writes=M.S.writes.length,r=M.vm.run("rankn_previous_private_tensor",[M.S,gradient,M.field(gradient,320)+1n]);
  record("shared-physical-private-uid-predicate-rejects",M,r,()=>{
   need(r===0n&&M.S.error===0n,"original physical UID predicate returns0");need(M.S.writes.length===writes&&M.field(gradient,208)===0n&&M.field(gradient,400)===0n,"wrong uid leaves refs unchanged");
  });
 }
 const run=combined.get("mse_f64_v1_run");
 need(run===original.get("mse_f64_v1_run"),"whole queue traversal and Saved release unchanged");
 need(run.indexOf('"function":"mse_f64_v1_apply"')<run.indexOf('"function":"release_backward_saved_body"'),"actual application before Saved release");
 need(all.get("release_backward_saved_body").includes('"function":"saved_release"'),"full original Saved release present");
 const result={schema:"heptatorch.mse-scalar-queue.independent-peer.v1",status:"PASS_FINITE_SOURCE_AND_NON_NATIVE_QUEUE_LEAF_BOUNDARIES",source_only:true,
  candidate:input.combined.pin,original_blocked_peer:input.original_blocked_peer,
  counts:{complete_original_functions:input.original_functions.length,actual_hia_functions:all.size,checks:checks.length,NON_NATIVE_cases:cases.length},
  complete_executed_hia_identity:ident(hia),checks,derivations,cases,
  findings:[
   {id:"SCALAR_ALLOCATOR_QUEUE",status:"CLOSED_IN_FINITE_CONTROL",text:"The original complete descriptor and seed bodies produce rank0 and raw200=2; the new private bridge admits that actual source path and installs raw200=1."},
   {id:"PHYSICAL_F64_LEAF",status:"CLOSED_IN_FINITE_CONTROL",text:"The original scalar F64 computed_leaf, gradient_layout, binding, cycle, private_tensor and retain/release bodies run for family220 and217, including real body-selected UID and reference fields."},
   {id:"DUPLICATE_PARENT",status:"CLOSED_IN_FINITE_CONTROL",text:"Two actual deposit_pair edges to one parent combine into one queue slot. Borrowed prior creates a distinct sum; owned prior uses the original in-place ownership policy."},
   {id:"OWNER_ATOMICITY",status:"NOT_ESTABLISHED",text:"An injected second store failure in an owned merge leaves its first modeled word changed and returns0. This is preserved, not called an atomic transaction; the real Owner trial-discard/GC/publication behavior remains unexecuted."}
  ],
  limits:{memory_and_slot_allocation:"explicit NON_NATIVE primitives; real typed descriptor/geometry/private/leaf HIA bodies executed by a finite JS interpreter",binary64:"JS primitives on finite exactly representable values; no native rounding or NaN qualification",gc:"original enqueue wrapper only; drain/reclamation primitives not executed",wrong_uid:"only the shared original physical predicate was executed; arbitrary view/clone structural fallback validators were not modeled",saved_release:"complete body/source ordering checked; real Saved/Storage reclamation not executed",Owner_atomicity:false,actual_native:false,actual_CPython:false,actual_Torch:false,actual_opcode16:false,whole64_graph:false,author39_models_rerun:false,production_changes:false}};
 const raw=JSON.stringify(result,null,2)+"\n";capture("complete-return-before-comparison",raw);return raw;
 } catch(error) {
  const failure={schema:"heptatorch.mse-queue-peer.complete-failure.v1",original_exception:{type:typeof error,name:error?.name??null,message:error?.message??null,stack:error?.stack??null},checks,cases,derivations,active_fixture:activeFixture?activeFixture.snapshot(0n):null};
  capture("complete-failure-before-rethrow",failure);throw error;
 }
}
