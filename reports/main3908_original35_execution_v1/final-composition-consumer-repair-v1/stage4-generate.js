function generateOriginal35ReceiptConsumerClosure(input,U,G,T){
"use strict";
const EX="tools/current_runtime/main3908_original35_execution_v1/",COORD="tests/main3908_original35_candidate_v1/coordinator-contract.json";
const PROOF=EX+"basis/final-composition-consumer-repair.json",NATIVE=".github/workflows/hia-main3908-original35-native.yml",COMPLETE=".github/workflows/hia-main3908-original35-complete-source-preflight.yml";
function need(v,s){if(!v)throw Error("Original35 final consumer closure: "+s);}
function id(raw){return{blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)};}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function render(v){return JSON.stringify(v,null,2)+"\n";}
function begin(path){const old=input.before[path];need(old&&eq(id(old.raw),old.pin),"complete old source "+path);return{path,before:old.pin,complete_before:old.raw,complete_after:old.raw,complete_edits:[]};}
function edit(row,label,before,after){const raw=row.complete_after,at=raw.indexOf(before);need(before&&before!==after&&at>=0&&raw.indexOf(before,at+before.length)<0,"exact unique span "+label);const next=raw.slice(0,at)+after+raw.slice(at+before.length);row.complete_edits.push({label,before,after,byte_offset:T.encode(raw.slice(0,at)).length,character_offset:at,complete_input:U.identity(raw),complete_output:U.identity(next)});row.complete_after=next;}
function json(row,label,path,value){const obj=JSON.parse(row.complete_after);need(render(obj)===row.complete_after,"entire strict ASCII JSON rendering");let node=obj;for(const k of path.slice(0,-1))node=node[k];node[path.at(-1)]=value;const old=row.complete_after,next=render(obj);let a=0;while(a<old.length&&a<next.length&&old[a]===next[a])a++;let b=old.length,c=next.length;while(b>a&&c>a&&old[b-1]===next[c-1]){b--;c--;}while(a>0&&(!old.slice(a,b)||old.indexOf(old.slice(a,b))!==a||old.lastIndexOf(old.slice(a,b))!==a))a--;edit(row,label,old.slice(a,b),next.slice(a,c));need(row.complete_after===next,"complete structured change "+label);}
function finish(row){row.after=id(row.complete_after);let s=row.complete_after;for(const e of row.complete_edits.slice().reverse()){need(eq(U.identity(s),e.complete_output)&&s.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"reverse output identity");s=s.slice(0,e.character_offset)+e.before+s.slice(e.character_offset+e.after.length);need(eq(U.identity(s),e.complete_input),"reverse input identity");}need(s===row.complete_before,"whole complete before recovered");row.whole_forward=row.whole_reverse=row.whole_second_forward=true;return row;}
const files=new Map(input.source_rows.map(row=>[row.path,row]));
need(files.size===16&&files.has(COORD)&&files.has(EX+"source_receipts.py")&&files.has(EX+"activation.py"),"all sixteen current repaired source files");
const proof=input.proof;need(eq(id(proof.raw),proof.pin)&&JSON.parse(proof.raw).complete_current402_source_bytes===40008060,"entire runtime source alignment proof");
const contract=begin(EX+"contract.json");
const oldSpec=JSON.parse(contract.complete_before),coordinator=JSON.parse(files.get(COORD).complete_after);
for(const name of ["activation.py","check_source.py","run.py","source_receipts.py"])json(contract,"exact execution Python pin "+name,["execution_sources",name],files.get(EX+name).after);
json(contract,"complete final current402 package pin map",["active402_package_inputs"],coordinator.package_files);
json(contract,"new complete source repair proof",["support_files","basis/final-composition-consumer-repair.json"],proof.pin);
json(contract,"explicit required source receipt repair",["source_receipt_shape_repair"],{path:PROOF,...proof.pin});
finish(contract);files.set(contract.path,contract);
const updated=JSON.parse(contract.complete_after),restored=JSON.parse(contract.complete_after);
restored.execution_sources=oldSpec.execution_sources;restored.active402_package_inputs=oldSpec.active402_package_inputs;restored.support_files=oldSpec.support_files;delete restored.source_receipt_shape_repair;
need(eq(restored,oldSpec)&&updated.active402_CPython_preflight_required===true&&updated.original402_source_receipt_reused_as_active402===false,"all phase, budget, numerical and historical qualification fields unchanged");
const native=begin(NATIVE);
const match=native.complete_before.match(/\n          pins = (\{[\s\S]*?\n          \})\n/);need(match,"complete literal workflow input map");
const oldMap=JSON.parse(match[1].split("\n").map((s,i)=>i===0?s:s.slice(10)).join("\n"));
need(Object.keys(oldMap).length===509&&Object.values(oldMap).reduce((n,p)=>n+p.bytes,0)===85007907,"exact original509 fixed inputs");
const newMap={...oldMap};
for(const [path,row] of files){need(eq(oldMap[path],{bytes:row.before.bytes,sha256:row.before.sha256}),"workflow old full source pin "+path);newMap[path]={bytes:row.after.bytes,sha256:row.after.sha256};}
need(!Object.prototype.hasOwnProperty.call(newMap,PROOF),"source proof is a new exact input");newMap[PROOF]={bytes:proof.pin.bytes,sha256:proof.pin.sha256};
const sorted=Object.fromEntries(Object.keys(newMap).sort().map(k=>[k,newMap[k]]));
const encoded=JSON.stringify(sorted,null,2).split("\n").map((s,i)=>i===0?s:"          "+s).join("\n");
edit(native,"entire final fixed input map, with only exact changed identities and one added proof",match[1],encoded);
const anchor="            /"+EX+"basis/partial-source-alignment.json\n";need(native.complete_after.split(anchor).length===2,"unique current sparse before");
edit(native,"sparse checkout includes the complete new pinned source proof",anchor,"            /"+PROOF+"\n"+anchor);
const sha=contract.before.sha256,newsha=contract.after.sha256;
const lines=native.complete_after.split("\n").filter(line=>line.includes("--contract-sha256 "+sha));
need(lines.length===12&&new Set(lines).size===12,"twelve distinct exact source/phase/finalize/archive commands");
for(const line of lines)edit(native,"exact final execution contract CLI",line,line.replace("--contract-sha256 "+sha,"--contract-sha256 "+newsha));
finish(native);
function steps(raw){return [...raw.matchAll(/^      - name: (.+)$/gm)].map(m=>m[1]);}
need(eq(steps(native.complete_before),steps(native.complete_after))&&steps(native.complete_after).length===18,"eighteen actual workflow steps stay identical and ordered");
need(native.complete_after.includes("timeout-minutes: 360")&&native.complete_after.includes("    if: true\n"),"original native timeout and explicit activation remain");
const complete=begin(COMPLETE),co=files.get(COORD);
const checkLines=complete.complete_after.split("\n").filter(line=>line.includes(co.before.sha256));
need(checkLines.length===2&&new Set(checkLines).size===2,"complete source gate has exactly two coordinator consumers");
for(const line of checkLines)edit(complete,"bind final coordinator in the unchanged complete source gate",line,line.replace(co.before.sha256,co.after.sha256));
finish(complete);
need(eq(steps(complete.complete_before),steps(complete.complete_after))&&steps(complete.complete_after).length===4&&complete.complete_after.includes("timeout-minutes: 15"),"unchanged four-step fifteen-minute complete source gate");
const changed=Object.keys(oldMap).filter(path=>!eq(oldMap[path],sorted[path]));
need(changed.length===17&&Object.keys(sorted).length===510,"seventeen changed existing fixed inputs and one exact new proof");
return{schema:"heptatorch.original35.final-composition-consumer-closure.v1",status:"SOURCE_ONLY_REQUIRES_FRESH_ACTUAL_CPYTHON_AND_ORIGINAL35",
complete_derivations:[contract,native,complete],new_support_file:{path:PROOF,pin:proof.pin,complete_raw:proof.raw},
complete_fixed_input_map:sorted,complete_fixed_input_count:Object.keys(sorted).length,
complete_fixed_input_bytes:Object.values(sorted).reduce((n,p)=>n+p.bytes,0),
changed_existing_fixed_input_paths:changed,unchanged_existing_fixed_input_count:Object.keys(oldMap).length-changed.length,
native_steps:steps(native.complete_after),complete_source_steps:steps(complete.complete_after),
fresh_active402_source_count:402,fresh_active402_source_bytes:coordinator.complete_source_bytes,
previous_failure_status:"FAIL",old402_receipt_changed:false,old_three_file_activation_changed:false,old_partial_alignment_changed:false,
native_executed:false,Torch_executed:false,Python_executed:false,refs_written:false};}