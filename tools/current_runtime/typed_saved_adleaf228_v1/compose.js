#!/usr/bin/env node
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),assert=require("node:assert/strict");
const build=require("./build-adleaf228.js"),typed=require("./typed-ssa-check.js");
const PARENT={bytes:6683011,sha256:"fabe5e55243be8fd30dcfef233a068846f746eb5ea772724beac8339ccc2daaa",git_blob_sha1:"1b1425b9d1512c89a5aed028962bda32c88ab90f"};
function pin(t){const b=Buffer.from(t);return{bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),git_blob_sha1:crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex")};}
function split(t){const i=t.indexOf("fn ");assert(i>=0);const header=t.slice(0,i),order=[],bodies={};for(const m of t.slice(i).matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)){assert(!Object.hasOwn(bodies,m[1]));order.push(m[1]);bodies[m[1]]=m[0];}assert.equal(header+order.map(n=>bodies[n]).join(""),t);return{header,order,bodies};}
const externals=b=>[...new Set(Object.values(b).flatMap(s=>[...s.matchAll(/\"function\":\"(\w+)\"/g)].map(m=>m[1])).filter(n=>!Object.hasOwn(b,n)))].sort();
function compose(parent){
 assert.deepEqual(pin(parent),PARENT);const p=split(parent);assert.equal(p.order.length,2115);
 assert(!p.order.some(n=>n.startsWith("saved_adleaf228_")));
 const g=build(p.bodies),changed=Object.keys(g.bodies).filter(n=>Object.hasOwn(p.bodies,n)),added=Object.keys(g.bodies).filter(n=>!Object.hasOwn(p.bodies,n));
 assert.deepEqual(changed,["saved_release","optimizer_audit","so_audit_records","command"]);
 const magic_occurrences=p.order.filter(n=>p.bodies[n].includes('"value":'+g.format.magic+'}'));assert.deepEqual(magic_occurrences,[]);
 const wire_occurrences=p.order.filter(n=>p.bodies[n].includes('{"value":228}'));assert.deepEqual(wire_occurrences,["exha_amd_seed_group_3"]);assert(!wire_occurrences.some(n=>n.includes("command")));
 const all={...p.bodies,...g.bodies};assert.deepEqual(externals(all),externals(p.bodies));
 for(const n of changed)assert.equal(g.bodies[n].split("\n")[0],p.bodies[n].split("\n")[0]);
 const check=typed(all,Object.keys(g.bodies));assert.deepEqual(check.errors,[]);assert(check.result.max_block_parameters<=16);
 const order=p.order.flatMap(n=>n==="command"?[...added,n]:[n]),candidate=p.header+order.map(n=>all[n]).join(""),c=split(candidate);
 assert.equal(c.order.length,p.order.length+added.length);assert.deepEqual(c.order,order);
 const unchanged=p.order.filter(n=>!changed.includes(n));for(const n of unchanged)assert.equal(c.bodies[n],p.bodies[n]);
 const protected_names=p.order.filter(n=>n.startsWith("typed_saved219_")||n.startsWith("typed_saved220_")||n.startsWith("tad218_")||n.startsWith("typed_autograd217_")||n.startsWith("tvjp216_")||n.startsWith("gradient_")||n==="graph_audit"||n==="graph_collect_since"||n==="private_tensor_retain"||n==="private_tensor_release");
 for(const n of protected_names)assert.equal(c.bodies[n],p.bodies[n]);
 for(const d of g.derivations)if(d.retained_as)assert.equal(c.bodies[d.retained_as].replace("fn "+d.retained_as+"(","fn "+d.name+"("),p.bodies[d.name]);
 const inverse={parent:PARENT,candidate:pin(candidate),original_order:p.order,added:added.map(name=>({name,body:c.bodies[name]})),replaced:changed.map(name=>({name,before:p.bodies[name],after:c.bodies[name]})),full_derivations:g.derivations};
 assert.equal(c.header+p.order.map(n=>changed.includes(n)?p.bodies[n]:c.bodies[n]).join(""),parent);
 const report={status:"SOURCE_AND_TYPED_SSA_ONLY_PENDING_FORMAL_PARSE_AND_OWN_EXECUTION",parent:PARENT,candidate:pin(candidate),parent_functions:2115,candidate_functions:order.length,unchanged_functions:unchanged.length,changed,added,typed_structure:check.result,protocol:g.format,wire_collision_census:{wire:228,all_parent_literal_occurrences:wire_occurrences,magic_occurrences,main_snapshot:"d6c2eb25df7d05956ed127cee01b6a3c83f56da2",known_main_reserved:[220,221,225,226,227],limitation:"the current complete parent is the product being extended; complete current-main command/family route census is separately retained"},protected_function_pins:Object.fromEntries(protected_names.map(n=>[n,pin(p.bodies[n])])),original_external_dependencies:externals(all),owner_invariants:{descriptor312:"all old private owners plus one private reference per new Saved record",descriptor208:"unchanged exact graph audit: parents376 + private312 + gradient400 + children600",descriptor336:"old optimizer and original220 census, then new Saved census; exact equality with312 and reset remain unchanged",saved_storage_version:"no independent increments: one retained original Tensor owns both",gradient_identity:"node+UID and actual384/392 binding are unchanged by save/unpack; subsequent .grad updates use original native AD functions",public_token:"live public references acquire same token; after last public release, original node+UID is republished under a fresh public generation"},formal_parser:null,own_cold:null,own_native:null,official_requires_grad_identity_reference:null,full_SavedVariable_qualification:null};
 return{candidate,inverse,report};
}
if(require.main===module){assert.equal(process.argv.length,4);const parent=fs.readFileSync(process.argv[2],"utf8"),out=path.resolve(process.argv[3]);assert(!fs.existsSync(out));const r=compose(parent);fs.mkdirSync(out);for(const[n,t]of Object.entries({"aggregate.hepta":r.candidate,"whole-inverse.json":JSON.stringify(r.inverse,null,2)+"\n","source-report.json":JSON.stringify(r.report,null,2)+"\n"}))fs.writeFileSync(path.join(out,n),t,{flag:"wx",mode:0o600});process.stdout.write(JSON.stringify(r.report)+"\n");}
module.exports={compose,pin,split};
