function checkSingleOwnerInputRefusals(input){
 const ev=s=>new Function("return ("+s+"\n);")(),U=new Function(input.complete_identity_utility)(),id=U.identity,need=(v,m)=>{if(!v)throw Error("single-Owner refusals: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const pins={primary:{bytes:2075426,sha256:"916e8569fb593df2978c16c824c3a4bb5dafdcec613f2530de915d43cd3c8842"},retained:{bytes:2426731,sha256:"2073cd17666aded5ab9a981db0c2b46a5004d7734a07868bd455338d174a3b67"}},p=JSON.parse(input.complete_primary_raw),r=JSON.parse(input.complete_retained_raw);
 need(same(id(input.complete_primary_raw),pins.primary)&&same(id(input.complete_retained_raw),pins.retained),"both entire new frozen execution packets");
 need(same(id(input.complete_old_source),{bytes:11231760,sha256:"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"}),"whole old3424 refusal input");
 need(same(id(input.complete_new_source),{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}),"whole new3424 admitted-source input");
 const rows=[];
 for(const [name,packet,source,fixture_index,expected]of [["primary rejects complete old source",p,input.complete_old_source,undefined,"complete3424 executor: exact entire3424 source"],["retained rejects complete old source",r,input.complete_old_source,0,"exact retained executor: entire fixed3424 HIA source"],["new retained source still refuses unadmitted fixture1",r,input.complete_new_source,1,"exact retained executor: explicit admitted fixture index"]]){
  let error=null,result;
  try{result=ev(packet.complete_executor)({packet,complete_source:source,fixture_index});}catch(e){error=e.message;}
  need(error===expected&&result===undefined,"exact original pre-HIA gate "+name);
  rows.push({name,expected,error,complete_original_gate_preserved:true,rejected_before_original_source_parser_and_HIA_VM:true});
 }
 return{schema:"heptatorch3424.single-owner-regression-source-refusals.v1",status:"PASS_THREE_ACTUAL_SOURCE_ADMISSION_REFUSALS",primary:pins.primary,retained:pins.retained,controls:rows,old_source_HIA_execution_relabelled:false,HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false};
}