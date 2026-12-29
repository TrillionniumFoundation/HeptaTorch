function verifyNegatives(check,input,putw,B,E){
 const need=(v,s)=>{if(!v)throw Error(s);},rows=[];
 function run(id,expected,mutate){
  const v=JSON.parse(JSON.stringify(input));mutate(v);
  const changes=[];
  for(const n of [...new Set([...Object.keys(input.functions),...Object.keys(v.functions)])].sort()){
   const a=input.functions[n],b=v.functions[n];if(JSON.stringify(a)!==JSON.stringify(b))changes.push({function:n,before:a||null,after:b||null});
  }
  let error=null;try{check(v,B);}catch(e){error=String(e.message);}
  need(error===expected,"exact negative rejection "+id+" received "+error);
  rows.push({id,status:"REJECTED",error,changed_functions:changes,roots_before:input.roots,roots_after:v.roots,mutant_input:B.pin(E(v))});
 }
 function edit(v,n,a,b){const r=v.functions[n];need(r.text.split(a).length===2,"unique mutation "+n);const text=r.text.replace(a,b);v.functions[n]={...r,...B.pin(text),text};}
 run("direct_valid_buffer_store","effect-only write or unreviewed intrinsic",v=>edit(v,"getw","  v20:u8 = buffer.load(v10,v19)\n","  v20:u8 = buffer.load(v10,v19)\n  _ = buffer.store(v10,v19,v20)\n"));
 run("indirect_complete_putw_call","effect-only write or unreviewed intrinsic",v=>{
  edit(v,"getw","block b0(v0:mutbuf,v1:u64)\n","block b0(v0:mutbuf,v1:u64)\n  audit_mutation_write:u64 = call(v0,v1,v1) {\"function\":\"putw\"}\n");
  v.functions.putw={...B.pin(putw),text:putw,body_origin:{kind:"complete_original_write_callee_for_negative_only"}};
 });
 run("missing_transitive_source_body","closed direct call",v=>{delete v.functions.so_data_base;});
 run("unknown_external_retarget","closed direct call",v=>edit(v,"getw",'{"function":"object_address"}','{"function":"external_address"}'));
 run("new_unreviewed_intrinsic","write or unreviewed intrinsic external.mul.wrap",v=>edit(v,"so_data_base","int.mul.wrap(v0,v1)","external.mul.wrap(v0,v1)"));
 run("omitted_validation_root","exact new fallback validation roots",v=>{v.roots=v.roots.slice(0,-1);});
 return {schema:"r54.c8fd.readonly-closure.static-negative-controls.v1",status:"PASS_ALL_SIX_REJECTED",count:rows.length,rows,all_changed_whole_bodies_repinned:true,model_or_native_executed:false};
}
