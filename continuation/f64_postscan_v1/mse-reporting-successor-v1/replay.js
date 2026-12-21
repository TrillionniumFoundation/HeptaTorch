function createMseReportingReplay(U) {
 let used=false;
 const state={schema:"heptatorch.unified3991.reporting-source-replay-capture.v1",status:"NOT_ENTERED",complete_read_roster:[],original_return_available:false,original_throw_available:false};
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 function need(value,message){if(!value)throw Error(message);}
 function errorValue(value){if(value instanceof Error)return{name:value.name,message:value.message,stack:value.stack};if(value===undefined)return{type:"undefined"};if(value===null)return{type:"null"};return{type:typeof value,value};}
 async function replay(input,read) {
  need(!used,"one explicit immutable SOURCE replay scope");used=true;state.status="ENTERED_SOURCE_ONLY";
  try {
   need(input.schema==="heptatorch.unified3991.reporting-source-replay-input.v1"&&typeof read==="function","fixed SOURCE replay API");
   async function whole(pin,role) {
    const ordinal=state.complete_read_roster.length;
    const row={ordinal,role,expected:pin,status:"REQUESTED"};state.complete_read_roster.push(row);
    const raw=await read(pin);
    need(typeof raw==="string","complete SOURCE UTF8 returned: "+role);
    row.actual=U.identity(raw);row.status="RETURNED_COMPLETE";
    need(same(row.actual,pin),"whole SOURCE identity: "+role);
    row.status="VERIFIED";return raw;
   }
   const fixedRaw=await whole(input.fixed_input,"fixed_input"),fixed=JSON.parse(fixedRaw);
   const program=await whole(input.reviewer,"reviewer"),raws={};
   for(const [role,pin] of Object.entries(fixed.sources))raws[pin.blob_sha]=await whole(pin,"source/"+role);
   const expected=await whole(input.expected_original_return,"expected_original_return");
   const F=new Function(program+";return createMseReportingReview;")();
   const original=F(U).review(fixed,raws);
   const raw=JSON.stringify(original,null,2)+"\n";
   state.original_return_available=true;state.complete_original_return_utf8=raw;
   state.original_return_identity=U.identity(raw);state.status="ORIGINAL_RETURN_CAPTURED_BEFORE_EQUALITY";
   need(raw===expected,"complete original return byte equality");
   need(same(state.original_return_identity,input.expected_original_return),"complete original return identity");
   state.status="PASS_COMPLETE_FRESH_SOURCE_REPLAY";
   return{schema:"heptatorch.unified3991.reporting-source-replay.v1",status:state.status,reviewer:input.reviewer,fixed_input:input.fixed_input,complete_read_roster:state.complete_read_roster,read_callbacks:state.complete_read_roster.length,complete_read_bytes:state.complete_read_roster.reduce((n,r)=>n+r.actual.bytes,0),source_checks:original.check_count,original_return_captured_before_equality:true,complete_original_return_utf8:raw,original_return_identity:state.original_return_identity,complete_byte_equality:true,actual_CPython:false,actual_complete_HIA_SOURCE:false,actual_native:false,actual_Torch:false,refs_written:false};
  } catch(error) {
   state.original_throw_available=true;state.original_throw=error;state.complete_error_value=errorValue(error);state.status="FAILED_SOURCE_REPLAY";throw error;
  }
 }
 return{replay,snapshot:()=>state};
}
