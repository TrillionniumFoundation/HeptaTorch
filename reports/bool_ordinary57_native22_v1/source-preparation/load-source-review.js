async function loadCombined22ApplicationReview(packet, fetchRaw, identity) {
"use strict";
const expectedSchema="heptatorch.boolordinary57_3435.original22.complete-source-review-package.v1";
if(packet.schema!==expectedSchema||typeof fetchRaw!=="function"||typeof identity!=="function")throw Error("exact source-review package and reader interface");
const raw={};
const entries=Object.entries(packet.reproduction_inputs);
const results=await Promise.allSettled(entries.map(async([name,pin])=>{
 if(!/^[0-9a-f]{40}$/.test(pin.blob)||!Number.isInteger(pin.bytes)||pin.bytes<=0||!/^[0-9a-f]{64}$/.test(pin.sha256))throw Error("complete immutable source locator "+name);
 const body=await fetchRaw(pin.blob);
 if(typeof body!=="string")throw Error("whole unmodified textual blob "+name);
 const got=identity(body);
 if(got.bytes!==pin.bytes||got.sha256!==pin.sha256)throw Error("whole immutable source bytes "+name);
 raw[name]=body;
 return{name,blob:pin.blob,identity:got};
}));
const errors=results.flatMap((r,i)=>r.status==="fulfilled"?[]:[{name:entries[i][0],error:String(r.reason)}]);
if(errors.length)throw Error("complete source receipt failed: "+JSON.stringify(errors));
return{complete_application_input:JSON.parse(raw.application_input),
 complete_parent_workflow:raw.parent_workflow,complete_parent_gate_contract:raw.parent_gate_contract,
 expected_complete_application_files:JSON.parse(raw.expected_application_files),
 expected_complete_workflow:raw.expected_workflow,expected_complete_author_report:raw.expected_author_report,
 complete_reads:results.map(r=>r.value)};
}