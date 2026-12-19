function createRetained3439RecoveryReplay(){
 function need(ok,why){if(!ok)throw Error(why);}
 function build(packet){
  const U=new Function(packet.complete_identity_utility)();
  for(const [label,pin]of Object.entries(packet.complete_host_dependency_pins)){
   const got=U.identity(packet.complete_host_dependencies[label]);
   need(got.bytes===pin.bytes&&got.sha256===pin.sha256,"complete host dependency "+label);
  }
  const host=new Function("return ("+packet.complete_host_program+");")()(U.identity);
  return {U,host,inputs:{sources:packet.complete_production.files,dependencies:packet.complete_host_dependencies}};
 }
 async function replay(packet,readBlob){
  need(typeof readBlob==="function","whole immutable base reader");
  const made=build(packet),raw=await readBlob(packet.base_packet.blob);
  const pin=made.U.identity(raw);need(pin.bytes===packet.base_packet.bytes&&pin.sha256===packet.base_packet.sha256,"whole original receiver source capsule");
  const basis=JSON.parse(raw),review=new Function("return ("+packet.complete_source_review_program+");")();
  const actual=review(packet,basis,made.U);
  need(JSON.stringify(actual)===JSON.stringify(packet.complete_expected_source_review),"complete source review result byte-object equality");
  return {complete_source_review:actual,complete_source_review_identity:made.U.identity(JSON.stringify(actual,null,2)+"\n"),
    complete_base_source_identity:pin,actual_receive_called:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
 }
 return Object.freeze({replay,build});
}
