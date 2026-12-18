function createPublicReference161ReplayLoader() {
 const fail=s=>{throw Error("native161 replay loader: "+s);};
 return {
  async prepare(p,readBlob){
   const id=new Function(p.complete_identity_utility)().identity,norm=v=>Array.isArray(v)?v.map(norm):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])])):v;
   const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b)),receipts=[],cache=new Map();
   async function read(pin,label){if(!pin||typeof pin.blob!=="string"||!Number.isSafeInteger(pin.bytes)||typeof pin.sha256!=="string")fail("locator:"+label);
    let raw=cache.get(pin.blob);if(raw===undefined){raw=await readBlob(pin.blob);cache.set(pin.blob,raw);}
    if(typeof raw!=="string"||!same(id(raw),{bytes:pin.bytes,sha256:pin.sha256}))fail("whole read:"+label);
    receipts.push({label,blob:pin.blob,bytes:pin.bytes,sha256:pin.sha256,whole_string_received:true});return raw;}
   if(p.schema!=="heptatorch.public-reference161.complete-native-publication-package.v1")fail("schema");
   const baseline={};for(const [name,pin]of Object.entries(p.complete_input_pins.baseline))baseline[name]=await read(pin,"base:"+name);
   const source=JSON.parse(await read(p.complete_input_pins.current_source_contracts,"current-source-contracts"));
   const executionRaw=await read(p.complete_input_pins.execution_input,"execution-input"),execution=JSON.parse(executionRaw);
   const index=JSON.parse(await read(p.complete_input_pins.actual_report_index,"actual-report-index"));
   if(!same(index,p.actual_binding_metadata.complete_index)||!same(index.complete_report,p.actual_binding_metadata.whole_report)||!same(index.input,id(executionRaw)))fail("index/input/fullreport custody");
   let offset=0;const parts=[];
   for(const [i,row]of index.parts.entries()){if(row.ordinal!==i||row.byte_offset!==offset)fail("complete part order/range");const raw=await read(row,"actual-part:"+i);offset+=id(raw).bytes;parts.push(raw);}
   const joined=parts.join("");if(offset!==index.whole_envelope.bytes||!same(id(joined),index.whole_envelope))fail("whole envelope");
   const actual=JSON.stringify(JSON.parse(joined).complete_report);if(!same(id(actual),index.complete_report))fail("whole inner report");
   const fixture=JSON.parse(p.complete_files["fixtures.json"]).cases[0];
   if(!same(execution.complete_case,fixture.recipe)||!same(execution.complete_reference,fixture.reference)||!same(execution.canonical91_owned141_extension.complete_plan,p.complete_extension_plan))fail("full executed fixture/plan");
   const plan=new Function("return ("+execution.complete_public_reference_plan_generator+");")()();if(!same(plan,p.complete_extension_plan))fail("whole original39 plan generator");
   for(const [name,pin]of Object.entries(execution.fixed_code_identities))if(typeof execution[name]!=="string"||!same(id(execution[name]),pin))fail("whole fixed execution source:"+name);
   const roster=JSON.parse(await read(p.complete_input_pins.production_roster,"complete-production-roster"));if(!same(roster,p.complete_roster))fail("full frozen roster");
   for(const [name,code]of Object.entries(p.complete_programs))if(typeof code!=="string"||!same(id(code),p.complete_code_identities.programs[name]))fail("whole generator:"+name);
   if(!same(id(p.complete_reviewer),p.complete_code_identities.reviewer)||!same(id(p.complete_author_review),p.complete_code_identities.author_review))fail("whole reviewer/result");
   const input={complete_files:p.complete_files,complete_workflow:p.complete_workflow,complete_baseline:baseline,complete_programs:p.complete_programs,
    complete_current_source_inputs:source,complete_actual_report:actual,actual_binding_metadata:p.actual_binding_metadata,
    complete_extension_plan:p.complete_extension_plan,complete_native_helper:p.complete_native_helper,complete_Torch_helper:p.complete_Torch_helper,
    complete_source_wire_python:p.complete_source_wire_python,evidence:p.evidence,complete_roster:p.complete_roster};
   return {input,identity:id,complete_received_inputs:receipts,source_execution_input_verified:true,
    original_engine_or_session_or_HIA_invoked:false,Python_executed:false,native_executed:false,Torch_executed:false};
  },
  async replay(p,readBlob){
   const ready=await this.prepare(p,readBlob),review=new Function(p.complete_reviewer+"\nreturn reviewPublicReference161Publication;")();
   const result=review(ready.input,ready.identity),raw=JSON.stringify(result)+"\n";
   if(raw!==p.complete_author_review)fail("whole replay result differs");
   return {schema:"heptatorch.public-reference161.complete-loader-replay.v1",status:"PASS_COMPLETE_NATIVE161_SOURCE_PUBLICATION_REPLAY",
    result_identity:ready.identity(raw),check_count:result.check_count,complete_result:result,complete_received_inputs:ready.complete_received_inputs,
    source_execution_input_verified:true,HIA_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,workflow_triggered:false};
  }
 };
}