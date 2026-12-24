function replayI64DivRemRootWords(H, createReader, assets, request) {
 const need=(ok,m)=>{if(!ok)throw Error("root I64 divrem "+m);};
 const read=p=>{const s=assets[p.path];need(typeof s==="string","whole source "+p.path);const id=H.identity(s);need(["bytes","sha256","blob_sha"].every(k=>p[k]===id[k]),"whole source identity "+p.path);return s;};
 const before=createReader(read(request.before)),after=createReader(read(request.after));
 const fill=read(request.fill),command=read(request.command);
 const originalCommand=read(request.before_command);
 need(originalCommand.replaceAll("ac_three","ac_six").replace('ac_six:u64 = const() {"value":3}','ac_six:u64 = const() {"value":6}')===command,"whole command literal derivation");
 const U=(1n<<64n)-1n, values=request.signed_values.map(s=>{need(/^-?(0|[1-9][0-9]*)$/.test(s),"signed decimal lexeme");const x=BigInt(s);need(x>=-(1n<<63n)&&x<(1n<<63n),"bounded signed input");return x;});
 need(values.length===69&&new Set(request.signed_values).size===69,"fixed finite population");
 let comparisons=0,legacy=0,zero=0;const reached=new Set();
 for(const a of values)for(const b of values)for(const action of [4n,5n,6n]){
   const r=after.run([action,a&U,b&U]);r.blocks.forEach(x=>reached.add(x));
   if(b===0n){need(r.value===0n,"defensive pure-helper zero sentinel");zero++;continue;}
   const q=a/b,rem=a%b,floor=q-(((a<0n)!==(b<0n)&&rem!==0n)?1n:0n);
   const expected=(action===4n?floor:action===5n?a-b*floor:rem)&U;
   need(r.value===expected,"signed arithmetic word");comparisons++;
 }
 for(const a of values.slice(0,9))for(const b of values.slice(0,9))for(const action of [1n,2n,3n]){
   const expected=(action===1n?a+b:action===2n?a-b:a*b)&U;
   const x=before.run([action,a&U,b&U]),y=after.run([action,a&U,b&U]);
   need(x.value===expected&&y.value===expected,"original add/sub/mul");y.blocks.forEach(x=>reached.add(x));legacy++;
 }
 need(comparisons===14076&&zero===207&&legacy===243&&reached.size===after.block_count,"complete scalar grid and all blocks");
 return {schema:"heptatorch.root.i64-divrem.reproducible-word-review.v1",status:"PASS_COMPLETE_HIA_PURE_WORD_SOURCE_ONLY",
  before:request.before,after:request.after,fill:request.fill,command:request.command,reader:request.reader,
  signed_values:request.signed_values,comparisons,legacy_add_sub_mul:legacy,pure_zero_sentinels:zero,
  blocks:after.block_count,unique_SSA:after.unique_SSA,instructions:after.instructions,blocks_reached:[...reached].sort(),
  whole_command_derivation:true,all_numeric_words_BigInt:true,
  public_zero_behavior:"Pure-helper zero sentinel is not public success; fill sets native error7. Whole Owner rollback and next successful command require actual native observation.",
  actual_CPython:false,actual_HIA_compile:false,actual_HIA_execution:false,actual_Torch:false,full_PyTorch_qualification:false};
}
