function reviewMseSavedQueueBoundary(input,U,G,Interpreter,capture){
 if(typeof capture!=="function")throw Error("complete pre-assertion capture required");
 const checks=[],cases=[],functions=new Map();
 function need(v,label){const r={label,pass:!!v};checks.push(r);if(!v){const e=Error(label);e.complete_partial={checks,cases};throw e;}}
 function ident(raw){return {blob_sha:G(raw,U),...U.identity(raw)};}
 function same(a,b){return ["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);}
 for(const r of [...input.cut.original_functions,...input.cut.new_functions,input.additional_layout]){
  need(!functions.has(r.name),"unique actual body "+r.name);
  need(same(ident(r.complete_body),r.identity),"complete actual body identity "+r.name);
  functions.set(r.name,r.complete_body);
 }
 const actualNames=["ranknf64partialversion_deposit","ranknmmad3128_basic","ranknmmad3128_plain","ranknmmad3128_gradient","f64ad_seed","f64seedversion_original_seed","f64ad_empty_like","typed_descriptor","unifiedhalf2876_previous_typed_descriptor","f64ad_previous_typed_descriptor","scalar_previous_typed_descriptor","integer_pointwise_layout","ranknmmad3128_accumulate","mse_f64_v1_backward","mse_f64_v1_contribution","mse_f64_v1_check","graph_saved_check","so_saved_check"];
 const hia=actualNames.map(n=>{need(functions.has(n),"selected complete function "+n);return functions.get(n);}).join("");
 const facts=[
 ["new output scalar gate",functions.get("mse_f64_v1_node_valid"),'{"value":63292}'],
 ["root deposit original helper",functions.get("mse_f64_v1_backward"),'"function":"ranknf64partialversion_deposit"'],
 ["seed delegates to original seed",functions.get("f64ad_seed"),'"function":"f64seedversion_original_seed"'],
 ["seed preserves shape through empty_like",functions.get("f64seedversion_original_seed"),'"function":"f64ad_empty_like"'],
 ["empty_like uses typed descriptor",functions.get("f64ad_empty_like"),'"function":"typed_descriptor"'],
 ["actual basic lower rank bound",functions.get("ranknmmad3128_basic"),'v221:bool = compare.ge(v5,v220)'],
 ["actual basic lower bound is one",functions.get("ranknmmad3128_basic"),'v220:u64 = const() {"value":1}'],
 ["actual basic retains lower bound",functions.get("ranknmmad3128_basic"),'v259:bool = bool.and(v258,v221)'],
 ["descriptor writes original raw public ownership two",functions.get("scalar_previous_typed_descriptor"),'v479:u64 = const() {"value":2}'],
 ["actual deposit ownership gate",functions.get("ranknf64partialversion_deposit"),'v27:bool = compare.le(v25,v26)'],
 ["actual deposit ownership limit one",functions.get("ranknf64partialversion_deposit"),'v26:u64 = const() {"value":1}'],
 ["leaf accumulation validates the same gradient",functions.get("ranknmmad3128_accumulate"),'"function":"ranknmmad3128_gradient"']
 ];
 for(const [label,raw,text]of facts)need(raw.includes(text),label);
 const bits=x=>{const d=new DataView(new ArrayBuffer(8));d.setFloat64(0,x,true);return d.getBigUint64(0,true);};
 const value=x=>{const d=new DataView(new ArrayBuffer(8));d.setBigUint64(0,x,true);return d.getFloat64(0,true);};
 function fixture(){
  const S={byte_length:1073741824,mem:new Map(),trace:[],external:[],writes:[],error:0n,nextSlot:2000n,nextAllocation:0x10000000n,lastHold:7000n};
  const ptr=n=>0x100000n+n*1024n;
  const get=p=>p===0n?S.error:(S.mem.get(p)||0n);
  const put=(p,v)=>{S.writes.push({address:String(p),value:String(v)});if(p===0n)S.error=v;else S.mem.set(p,v);return 1n;};
  const direct=(p,v)=>S.mem.set(p,BigInt(v));
  const field=(n,o)=>get(ptr(n)+BigInt(o));
  function node(n,rank,ownership,kind=0n,requires=0n){
   direct(ptr(n),rank);direct(ptr(n)+8n,1);direct(ptr(n)+32n,requires);direct(ptr(n)+40n,kind);direct(ptr(n)+64n,n);
   direct(ptr(n)+96n,1);direct(ptr(n)+128n,1);direct(ptr(n)+200n,ownership);direct(ptr(n)+224n,n+3000n);
   direct(ptr(n)+240n,1);direct(ptr(n)+304n,1);direct(ptr(n)+320n,n+4000n);direct(ptr(n)+576n,4);
  }
  direct(8n,100);direct(80n,S.lastHold);direct(120n,5000);
  function external(name,args){
   const [s,a,b,c,d]=args;let out;
   if(name==="dptr")out=ptr(a);
   else if(name==="getw"||name==="so_uget"||/^main3884calls_getw_/.test(name))out=get(a);
   else if(name==="putw"||name==="so_uput")out=put(a,b);
   else if(name==="terror"){if(S.error===0n)S.error=a;out=0n;}
   else if(name==="dtype_width")out=s===4n?8n:0n;
   else if(name==="object_address")out=a;
   else if(name==="descriptor_page"||name==="storage_capacity")out=1n;
   else if(name==="memory_fill"){for(let j=0n;j<b;j+=8n)direct(a+j,c);out=1n;}
   else if(name==="so_slot_new")out=S.nextSlot++;
   else if(name==="so_slot_lookup")out=0x400000n+a*0x100000n+b*128n;
   else if(name==="so_slot_drop")out=1n;
   else if(name==="alloc"){out=S.nextAllocation;S.nextAllocation+=a+16n;S.lastHold++;direct(80n,S.lastHold);direct(0x400000n+6n*0x100000n+S.lastHold*128n+16n,S.lastHold+10000n);}
   else if(name==="is_dense"||name==="is_contiguous"||name==="incoming_same_shape")out=1n;
   else if(name==="ranknmmad3128_geometry"||name==="ranknmmad3128_shape_equal"||name==="ranknmmad3128_leaf"||name==="ranknmmad3128_binding"||name==="ranknmmad3128_gradient_retain")out=1n;
   else if(name==="ranknmmad3128_dtype")out=s===4n?1n:0n;
   else if(name==="native_softmin_protocol_public_count")out=1n; // Explicit optimistic predicate model; no encoding claim.
   else if(name==="so_version_live")out=a===0n?0n:0x800000n+a*128n;
   else if(name==="tget")out=get(0x30000000n+a*4096n+b*8n);
   else if(name==="taddr")out=0x30000000n+a*4096n+b*8n;
   else if(name==="typed_store")out=put(a,c);
   else if(name==="bump_version"||name==="version_can_bump")out=1n;
   else if(name==="integer_i64_to_f64")out=bits(Number(s));
   else if(name==="half_div_f64")out=bits(value(s)/value(a));
   else if(name==="half_mul_f64")out=bits(value(s)*value(a));
   else if(name==="half_addsub_f64")out=bits(b===2n?value(s)-value(a):value(s)+value(a));
   else if(name==="mse_f64_v1_node_valid")out=1n;
   else if(name==="mse_f64_v1_work")out=0x20000000n;
   else if(name==="mse_f64_v1_mark")out=1n;
   else if(name==="retained_row")out=0x700000n+a*128n;
   else if(name==="so_saved_live")out=a===0n?0n:0x600000n+a*128n;
   else throw Error("unmodelled external reached "+name);
   S.external.push({name,args:args.map(x=>typeof x==="bigint"?{u64:String(x)}:"NON_NATIVE_MEMORY"),returned:{u64:String(out)}});
   return out;
  }
  const vm=Interpreter(hia,external,x=>S.trace.push(x));
  function snapshot(result){
   return {returned:{u64:String(result)},status:{u64:String(S.error)},complete_call_block_trace:S.trace,complete_external_calls:S.external,complete_model_writes:S.writes,
    final_memory:[...S.mem].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0).map(([p,v])=>({address:String(p),word:String(v)}))};
  }
  return {S,ptr,get,put,direct,field,node,vm,snapshot};
 }
 function record(label,M,result,expected){
  const full={label,scope:"NON_NATIVE_ACTUAL_HIA_WITH_EXPLICIT_OPTIMISTIC_EXTERNALS",...M.snapshot(result)};
  capture(label,full);cases.push(full);expected();
 }
 for(const [rank,raw,expected]of [[0n,0n,0n],[1n,0n,1n],[1n,1n,1n],[1n,2n,0n]]){
  const M=fixture();M.node(9n,rank,2n);M.node(100n,rank,raw);
  const r=M.vm.run("ranknf64partialversion_deposit",[M.S,0x20010000n,9n,9n,100n,0n]);
  const label="isolated-deposit-rank-"+rank+"-raw200-"+raw;
  record(label,M,r,()=>{need(r===expected,label+" return");need(M.S.error===(expected?0n:9n),label+" status");need(M.get(0x20010000n+72n)===(expected?100n:0n),label+" slot write");});
 }
 for(const rank of [0n,1n]){
  const M=fixture();M.node(9n,rank,2n,rank===0n?63292n:13n,1n);
  const r=M.vm.run("f64ad_seed",[M.S,9n,0n]);
  record("complete-real-seed-rank-"+rank,M,r,()=>{need(r===100n,"real seed allocated "+rank);need(M.field(r,0)===rank,"real seed preserves rank "+rank);need(M.field(r,200)===2n,"real seed keeps original raw ownership2 "+rank);need(M.get(0x30000000n+r*4096n)===bits(1),"real seed word is one "+rank);});
 }
 {
  const M=fixture();M.node(9n,0n,2n,63292n,1n);
  const r=M.vm.run("mse_f64_v1_backward",[M.S,9n,0n,1n]);
  record("actual-backward-deposit-before-first-push",M,r,()=>{need(r===0n&&M.S.error===9n,"actual backward refused by original queue");need(M.field(100n,0)===0n&&M.field(100n,200)===2n,"actual seed remains scalar/public-hold2");need(!M.S.trace.some(x=>x.event==="call"&&x.name==="partial_push"),"queue never begins");need(!M.S.trace.some(x=>x.event==="call"&&x.name==="mse_f64_v1_run"),"run never begins");});
 }
 {
  const M=fixture();M.node(1n,1n,2n,0n,1n);M.node(2n,1n,2n);M.node(9n,0n,1n);
  M.direct(0x30000000n+4096n,bits(2));M.direct(0x30000000n+8192n,bits(1));M.direct(0x30000000n+9n*4096n,bits(1));
  const gradient=M.vm.run("mse_f64_v1_contribution",[M.S,1n,2n,9n,0n]);
  const r=M.vm.run("ranknf64partialversion_deposit",[M.S,0x20010000n,9n,1n,gradient,1n]);
  record("real-vector-contribution-then-original-deposit",M,r,()=>{need(gradient===100n&&M.field(gradient,0)===1n,"real vector contribution");need(M.field(gradient,200)===2n,"contribution original ownership2");need(M.get(0x30000000n+gradient*4096n)===bits(2),"contribution actual word two");need(r===0n&&M.S.error===9n,"vector deposit ownership refused");need(M.get(0x20010008n)===0n,"no vector slot published");});
 }
 {
  const M=fixture();M.node(1n,0n,2n,0n,1n);M.node(100n,0n,1n);
  const r=M.vm.run("ranknmmad3128_accumulate",[M.S,1n,100n]);
  record("scalar-leaf-contribution-uses-same-rank-gate",M,r,()=>{need(r===0n&&M.S.error===9n,"old accumulate scalar gradient rejected");need(M.field(1n,384)===0n,"no leaf binding published");need(!M.S.trace.some(x=>x.event==="call"&&x.name==="ranknmmad3128_gradient_retain"),"no retain reached");});
 }
 for(const bad of [null,91n,92n]){
  const M=fixture();M.node(9n,0n,2n,63292n,1n);M.direct(M.ptr(9n)+280n,91);M.direct(M.ptr(9n)+288n,92);
  for(const token of [91n,92n]){const row=0x600000n+token*128n,ver=token+5000n;M.direct(row+24n,ver);M.direct(row+32n,5);M.direct(0x800000n+ver*128n+16n,token===bad?6:5);}
  const r=M.vm.run("mse_f64_v1_check",[M.S,9n,1n]);
  record("two-real-Saved-version-checks-"+(bad===null?"valid":String(bad)),M,r,()=>{need(r===(bad===null?1n:0n),"Saved return "+bad);need(M.S.error===(bad===null?0n:6n),"real version mismatch maps to6 "+bad);const seen=M.S.trace.filter(x=>x.event==="call"&&x.name==="graph_saved_check").map(x=>x.args[1].u64);need(JSON.stringify(seen)===JSON.stringify(bad===91n?["91"]:["91","92"]),"ordered Saved calls "+bad);need(M.S.writes.length===0,"Saved preflight has no descriptor writes "+bad);});
 }
 const result={schema:"heptatorch.mse-saved-queue.independent-boundary-controls.v1",source_only:true,status:"CONFIRMED_SOURCE_INTERFACE_BLOCKERS",control_status:"PASS_REPRODUCED_ACTUAL_HIA_PREDICATES",complete_component:input.cut.new_component,actual_hia_functions:actualNames,complete_executed_hia_identity:ident(hia),counts:{source_and_model_assertions:checks.length,cases:cases.length},checks,cases,
 findings:[{id:"SCALAR_ROOT_REJECTED",production_claim:"Every valid new MSE root is rank0/count1. The full original seed chain preserves rank0. The first original deposit cannot pass actual basic rank>=1."},{id:"ORIGINAL_F64_HOLD2_REJECTED",production_claim:"The full typed allocator writes raw+200=2. Seed and real vector contribution leave it2; original deposit requires <=1, independently of rank."},{id:"SCALAR_OPERAND_LEAF_REJECTED",production_claim:"The reused accumulation also calls the same rank>=1 gradient validator before leaf binding."},{id:"REAL_SAVED_STATUS",production_claim:"Original so_saved_check version mismatch returns5; original graph_saved_check maps that to terror6. Author external model returned5 directly, so it does not qualify actual status."}],
 limits:{explicit_external_models:["linear address memory/getw/putw","allocator/storage/Saved live-row primitives","optimistic geometry/shape/leaf, public-count and graph admission gates","limited binary64 arithmetic primitives","mock work allocation and mark"],native_owner_atomicity_proven:false,global_object_address_proven:false,actual_native:false,actual_Torch:false,actual_CPython:false,actual_public_opcode16:false,whole64_graph_replayed:false,author19case_suite_rerun:false,production_sources_modified:false}};
 return JSON.stringify(result,null,2)+"\n";
}
