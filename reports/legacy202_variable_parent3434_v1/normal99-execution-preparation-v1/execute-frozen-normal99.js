function executeFrozenLegacy202VariableParent99(input){
"use strict";
const p=input.packet,U=new Function(p.complete_identity_utility)(),identity=U.identity;
const need=(v,m)=>{if(!v)throw Error("fixed normal99 execution input: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(p.schema==="heptatorch.legacy202-variable-parent3434.normal99-execution-input.v1","new isolated normal public namespace");
const required={bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"};
need(eq(identity(input.complete_source),required)&&eq(p.complete_source_index.source,required),"entire exact current3434 source");
for(const [key,pin]of Object.entries(p.fixed_code_identities))need(typeof p[key]==="string"&&eq(identity(p[key]),pin),"whole fixed original or new host source "+key);
need(JSON.stringify(JSON.parse(p.complete_fixture_raw))===JSON.stringify(p.complete_fixture)&&JSON.stringify(JSON.parse(p.complete_public_plan_raw))===JSON.stringify(p.complete_public_plan),"exact complete serialized original fixture and event plan");
const reconstructed=eval("("+p.complete_plan_builder+")")(p.complete_fixture,identity);
need(JSON.stringify(reconstructed)===JSON.stringify(p.complete_public_plan),"whole original99 public plan regenerated without changing any event");
const derivation=p.complete_engine_observation_derivation;let engine=derivation.complete_original;
need(engine===p.complete_original_engine&&eq(identity(engine),derivation.ledger.original),"whole unchanged original model");
for(const e of derivation.ledger.edits){
 need(eq(identity(engine),e.original)&&engine.slice(e.at,e.at+e.before.length)===e.before&&engine.split(e.before).length===2,"whole model observation forward premise");
 const next=engine.slice(0,e.at)+e.after+engine.slice(e.at+e.before.length);
 need(eq(identity(next),e.current)&&next.split(e.after).length===2&&next.replace(e.after,e.before)===engine,"full observation forward and unique inverse");
 engine=next;
}
need(engine===p.complete_instrumented_engine&&engine===derivation.current&&eq(identity(engine),derivation.ledger.current),"complete observation-only model");
const primitives=eval("("+p.complete_source_parser+")")(identity),parsed=primitives.strictSource(input.complete_source);
need(parsed.functions===3434,"all complete current functions");
return eval("("+p.complete_runner+")")({packet:p,definitions:parsed.definitions,complete_source:input.complete_source,identity,onProgress:input.onProgress});
}
