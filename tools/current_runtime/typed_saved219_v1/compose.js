#!/usr/bin/env node
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),assert=require("node:assert/strict");
const build=require("./build-saved219.js"),typed=require("./typed-ssa-check.js");
const PARENT={bytes:6533180,sha256:"faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8",git_blob_sha1:"d3b06766b3dcf30ec4715aa2063ec1ee7dc2fa38"};
function pin(t){const b=Buffer.from(t);return{bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),git_blob_sha1:crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex")};}
function split(t){const i=t.indexOf("fn ");assert(i>=0);const header=t.slice(0,i),order=[],bodies={};for(const m of t.slice(i).matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)){assert(!Object.hasOwn(bodies,m[1]));order.push(m[1]);bodies[m[1]]=m[0];}assert.equal(header+order.map(n=>bodies[n]).join(""),t);return{header,order,bodies};}
function compose(parent){
 assert.deepEqual(pin(parent),PARENT);const p=split(parent);assert.equal(p.order.length,2077);
 const g=build(p.bodies),changed=Object.keys(g.bodies).filter(n=>Object.hasOwn(p.bodies,n)),added=Object.keys(g.bodies).filter(n=>!Object.hasOwn(p.bodies,n));
 assert.deepEqual(changed,["so_audit_records","command"]);
 const all={...p.bodies,...g.bodies},selected=Object.keys(g.bodies),check=typed(all,selected);
 assert.deepEqual(check.errors,[]);assert(check.result.max_block_parameters<=16);
 const order=p.order.flatMap(n=>n==="command"?[...added,n]:[n]),candidate=p.header+order.map(n=>all[n]).join(""),c=split(candidate);
 assert.equal(c.order.length,p.order.length+added.length);assert.deepEqual(c.order,order);
 for(const n of p.order)if(!changed.includes(n))assert.equal(c.bodies[n],p.bodies[n]);
 assert.equal(c.bodies.typed_saved219_previous_command.replace("fn typed_saved219_previous_command(","fn command("),p.bodies.command);
 const inverse={parent:PARENT,candidate:pin(candidate),original_order:p.order,added:added.map(name=>({name,body:c.bodies[name]})),replaced:changed.map(name=>({name,before:p.bodies[name],after:c.bodies[name]})),full_derivations:g.derivations};
 assert.equal(c.header+p.order.map(n=>changed.includes(n)?p.bodies[n]:c.bodies[n]).join(""),parent);
 const report={status:"SOURCE_AND_TYPED_SSA_ONLY_PENDING_OWN_EXECUTION",parent:PARENT,candidate:pin(candidate),parent_functions:p.order.length,candidate_functions:order.length,unchanged_functions:p.order.length-changed.length,changed,added,typed_structure:check.result,protocol:g.format,scope:"CPU noAD six public dtypes, valid nonnegative rank0..64 geometry including empty/overlap, bounded offset/storage; detached Saved snapshot only, not full autograd SavedVariable",owner_changes:"only exact role5 private-hold audit call accepts separately tagged full-geometry format; old 128-byte Saved behavior and all role/refcount/release logic remain",old_wires_46_56:"unchanged; reject new dynamic Saved holds",numeric_bodies:"all 2077-parent numerical functions byte-identical",formal_parser:null,own_cold:null,own_native:null,official_reference:null,full_contract_qualification:null};
 return{candidate,inverse,report};
}
if(require.main===module){assert.equal(process.argv.length,4);const parent=fs.readFileSync(process.argv[2],"utf8"),out=path.resolve(process.argv[3]);assert(!fs.existsSync(out));const r=compose(parent);fs.mkdirSync(out);for(const[n,t]of Object.entries({"aggregate.hepta":r.candidate,"whole-inverse.json":JSON.stringify(r.inverse,null,2)+"\n","source-report.json":JSON.stringify(r.report,null,2)+"\n"}))fs.writeFileSync(path.join(out,n),t,{flag:"wx",mode:0o600});process.stdout.write(JSON.stringify(r.report)+"\n");}
module.exports={compose,pin,split};
