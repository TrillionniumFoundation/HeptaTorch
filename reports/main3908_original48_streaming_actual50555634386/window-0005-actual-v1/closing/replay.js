async function replayMain3908Fixed1071Window5ClosingReceipt(ready,readRaw,U){
"use strict";
const reads=[],checks=[];function need(v,s){if(!v)throw Error("W5 closing replay: "+s);checks.push(s);}
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
async function get(label,p){const raw=await readRaw(p);need(typeof raw==="string"&&JSON.stringify(U.identity(raw))===JSON.stringify(id(p)),"complete frozen "+label);reads.push({ordinal:reads.length,label,...p});return raw;}
const generator=await get("generator",ready.complete_ledger_generator),parent=await get("W4 ledger",ready.complete_parent_ledger_source),source=await get("W5 ledger",ready.complete_ledger_source),derivationRaw=await get("source derivation",ready.complete_ledger_source_derivation);
const generated=new Function(generator+"\nreturn deriveMain3908Window5ActualLedger;")()(parent,U);
need(JSON.stringify(generated,null,2)+"\n"===derivationRaw,"complete full source derivation exact");
need(generated.complete_after===source&&generated.complete_coordinate_inverse===parent&&generated.complete_search_inverse===parent,"complete forward and both reverse source bytes");
const parserRaw=await get("lossless parser",ready.complete_bootstrap.lossless_json),parseJSON=new Function(parserRaw)(),inputRaw=await get("input map",ready.complete_ledger_input),input=JSON.parse(inputRaw),complete_raw={};
for(const[name,pin]of Object.entries(input.pins))complete_raw[name]=await get("actual metadata "+name,pin);
const result=new Function(source+"\nreturn reviewMain3908Fixed1071Window5Ledger;")()({...input,complete_raw},U,parseJSON),raw=JSON.stringify(result,null,2)+"\n",expected=await get("whole expected ledger",ready.complete_expected_ledger);
need(raw===expected,"complete observed metadata ledger exact");
need(result.checks===439&&result.original_parts===25&&result.original_files===1&&result.window6_prior_part_indexes.length===11,"actual25 parts one whole file eleven deferred indexes");
return{schema:"heptatorch.main3908.fixed1071.window5-closing-fresh-replay.v1",status:"PASS_ENTIRE_METADATA_LEDGER_AND_SOURCE_INVERSES_ONLY",checks:checks.length,complete_checks:checks,complete_read_roster:reads,complete_result:result,raw_payloads_read:0,receiveWindow_or_loader_calls:0,original_decoders_called:0,refs_written:false};
}
