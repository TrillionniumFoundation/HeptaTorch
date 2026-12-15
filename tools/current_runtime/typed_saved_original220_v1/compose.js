#!/usr/bin/env node
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),assert=require("node:assert/strict");
const build=require("./build-original220.js"),typed=require("./typed-ssa-check.js");
const PARENT={bytes:6586178,sha256:"aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df",git_blob_sha1:"f2cd1aca73386a500e13656e6d0cb3c2eb06046a"};
function pin(t){const b=Buffer.from(t);return{bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),git_blob_sha1:crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex")};}
function split(t){const i=t.indexOf("fn ");assert(i>=0);const header=t.slice(0,i),order=[],bodies={};for(const m of t.slice(i).matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)){assert(!Object.hasOwn(bodies,m[1]));order.push(m[1]);bodies[m[1]]=m[0];}assert.equal(header+order.map(n=>bodies[n]).join(""),t);return{header,order,bodies};}
function compose(parent){
 assert.deepEqual(pin(parent),PARENT);const p=split(parent);assert.equal(p.order.length,2090);
 const g=build(p.bodies),changed=Object.keys(g.bodies).filter(n=>Object.hasOwn(p.bodies,n)),added=Object.keys(g.bodies).filter(n=>!Object.hasOwn(p.bodies,n));
 assert.deepEqual(changed,["rankn_views_geometry_valid","rankn_views_metadata_valid","rankn_views_base_private","saved_release","optimizer_audit","so_audit_records","command"]);
 const magic_occurrences=p.order.filter(n=>p.bodies[n].includes('"value":'+g.format.magic+'}'));
 assert.deepEqual(magic_occurrences,[]);
 const wire_occurrences=p.order.filter(n=>p.bodies[n].includes('{"value":220}'));
 assert.deepEqual(wire_occurrences,["exha_amd_seed_group_3"]);
 const all={...p.bodies,...g.bodies},check=typed(all,Object.keys(g.bodies));assert.deepEqual(check.errors,[]);assert(check.result.max_block_parameters<=16);
 const order=p.order.flatMap(n=>n==="command"?[...added,n]:[n]),candidate=p.header+order.map(n=>all[n]).join(""),c=split(candidate);
 assert.equal(c.order.length,p.order.length+added.length);assert.deepEqual(c.order,order);
 const unchanged=p.order.filter(n=>!changed.includes(n));for(const n of unchanged)assert.equal(c.bodies[n],p.bodies[n]);
 const protected_names=p.order.filter(n=>n.startsWith("typed_saved219_")||n.startsWith("tad218_")||n.startsWith("typed_autograd217_")||n.startsWith("tvjp216_")||n.startsWith("rankn_typed_view_vjp"));
 for(const n of protected_names)assert.equal(c.bodies[n],p.bodies[n]);
 for(const d of g.derivations)if(d.retained_as)assert.equal(c.bodies[d.retained_as].replace("fn "+d.retained_as+"(","fn "+d.name+"("),p.bodies[d.name]);
 const inverse={parent:PARENT,candidate:pin(candidate),original_order:p.order,added:added.map(name=>({name,body:c.bodies[name]})),replaced:changed.map(name=>({name,before:p.bodies[name],after:c.bodies[name]})),full_derivations:g.derivations};
 assert.equal(c.header+p.order.map(n=>changed.includes(n)?p.bodies[n]:c.bodies[n]).join(""),parent);
 const report={status:"SOURCE_AND_TYPED_SSA_ONLY_PENDING_FORMAL_PARSE_AND_OWN_EXECUTION",parent:PARENT,candidate:pin(candidate),parent_functions:2090,candidate_functions:order.length,unchanged_functions:unchanged.length,changed,added,typed_structure:check.result,protocol:g.format,wire_collision_census:{wire:220,all_parent_literal_occurrences:wire_occurrences,meaning:"unrelated AMD scalar lookup threshold; no dispatch",magic_occurrences},protected_function_pins:Object.fromEntries(protected_names.map(n=>[n,pin(p.bodies[n])])),owner_invariants:{descriptor312:"exact number of structurally valid original220 Saved rows",descriptor208:"old graph/view/gradient counts plus Saved-private count; original graph audit preserved",descriptor336:"old optimizer census plus original220 Saved rows, exactly equal312; scratch reset unchanged",saved_storage_version:"no independent increments: retained original Tensor owns both",geometry:"all old geometry predicates retained; positive private-reference fallback requires exact new Saved census and noAD-root fields"},legacy_scope:"old219 detached snapshot and all original numerical/AD bodies unchanged; old Saved release delegates by distinct format",formal_parser:null,own_cold:null,own_native:null,official_original_identity_reference:null,full_SavedVariable_qualification:null};
 return{candidate,inverse,report};
}
if(require.main===module){assert.equal(process.argv.length,4);const parent=fs.readFileSync(process.argv[2],"utf8"),out=path.resolve(process.argv[3]);assert(!fs.existsSync(out));const r=compose(parent);fs.mkdirSync(out);for(const[n,t]of Object.entries({"aggregate.hepta":r.candidate,"whole-inverse.json":JSON.stringify(r.inverse,null,2)+"\n","source-report.json":JSON.stringify(r.report,null,2)+"\n"}))fs.writeFileSync(path.join(out,n),t,{flag:"wx",mode:0o600});process.stdout.write(JSON.stringify(r.report)+"\n");}
module.exports={compose,pin,split};
