function checkNormal99Preparation(packet,identity){
 const p=packet.complete_execution_input,b=JSON.parse(packet.complete_original_input_raw),fail=m=>{throw Error("normal99 source preparation: "+m);};
 for(const k of ["complete_source_parser","complete_original_engine","complete_original_session","complete_original_byte_delta","complete_tensor_capture","complete_original_final_empty_Owner_reader","complete_identity_utility"])if(p[k]!==b[k])fail("whole unchanged original "+k);
 for(const [k,v]of Object.entries(p.fixed_code_identities))if(JSON.stringify(identity(p[k]))!==JSON.stringify(v))fail("whole new/original input pin "+k);
 let code=p.complete_engine_observation_derivation.complete_original;
 for(const e of p.complete_engine_observation_derivation.ledger.edits){if(code.slice(e.at,e.at+e.before.length)!==e.before||code.split(e.before).length!==2)fail("unique engine forward");code=code.slice(0,e.at)+e.after+code.slice(e.at+e.before.length);if(JSON.stringify(identity(code))!==JSON.stringify(e.current))fail("whole engine stage");}
 if(code!==p.complete_instrumented_engine)fail("entire observed engine");
 for(const e of [...p.complete_engine_observation_derivation.ledger.edits].reverse()){if(code.slice(e.at,e.at+e.after.length)!==e.after||code.split(e.after).length!==2)fail("both engine inverse premise");code=code.slice(0,e.at)+e.before+code.slice(e.at+e.after.length);}
 if(code!==p.complete_original_engine)fail("entire original engine restored");
 const plan=eval("("+p.complete_plan_builder+")")(p.complete_fixture,identity);
 if(JSON.stringify(plan)!==JSON.stringify(p.complete_public_plan)||plan.events.length!==99||plan.capture_boundaries.length!==9)fail("entire unchanged normal99 plan");
 return packet.complete_source_preparation_report;
}
