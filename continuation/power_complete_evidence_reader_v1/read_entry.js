(function runCompletePowerEvidenceRead(IO,H,evidence) {
"use strict";
return (async()=>{
const INPUT={"path":"continuation/power_complete_evidence_reader_v1/input.json","blob_sha":"6593b4c9d6a80bbee8f3a3552352e11d49d68393","bytes":8669,"sha256":"ea9918e48e8b729929f437ff3e318aae8c59f079ccfcb3211da8d7e886592884"};
const raw=await IO.read(INPUT),actual=H.identity(raw);if(actual.blob_sha!==INPUT.blob_sha||actual.bytes!==INPUT.bytes||actual.sha256!==INPUT.sha256)throw Error("whole fixed reader input");
// This first parse reads only fixed, safe-range source locators. Evidence JSON always uses Exact.
const numeric=JSON.parse(raw),names=["exact_json","owner_gzip","core","decoder"],bodies={};
for(const name of names){const pin=numeric.helpers[name],text=await IO.read(pin),id=H.identity(text);if(id.blob_sha!==pin.blob_sha||id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("whole reader helper "+name);bodies[name]=text;}
const Exact=Function("return ("+bodies.exact_json+"\n)")()(H),Gzip=Function("return ("+bodies.owner_gzip+"\n)")()(H),K=Function("return ("+bodies.core+"\n)")()(H),Decoder=Function(bodies.decoder+";return createFixedPowerRecoveryDecoder;")()(H);
const I=Exact.parse(raw).value,programRaw=await IO.read(numeric.program),id=H.identity(programRaw);
if(id.blob_sha!==numeric.program.blob_sha||id.bytes!==numeric.program.bytes||id.sha256!==numeric.program.sha256)throw Error("whole fixed evidence program");
const reader=Function("return ("+programRaw+"\n)")()(H,I,Exact,Gzip,K,Decoder),value=await reader.read(IO,evidence);
return{value,exact_json:reader.encodeFinding(value),reader_input:INPUT,actual_evidence_supplied:!!evidence,original_programs_executed:false};
})();
})
