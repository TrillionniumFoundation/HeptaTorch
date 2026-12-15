#!/usr/bin/env node
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),assert=require("node:assert/strict");
const core=require("./parent-build-core.js"),build=require("./build-numerics.js"),typed=require("./typed-ssa-check.js");
const PARENT={bytes:6508671,sha256:"1f25e2e588c9d136295ef92b8051f201d18e145d171c9d0596e6c45286fdd00c",git_blob_sha1:"09b4e734accbd53d363ff9a9a31dcb9a4dc51ad9"};
function pin(s){const b=Buffer.from(s);return{bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),git_blob_sha1:crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex")};}
function split(s){const i=s.indexOf("fn ");assert(i>=0);const header=s.slice(0,i),order=[],bodies={};for(const m of s.slice(i).matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)){assert(!Object.hasOwn(bodies,m[1]));order.push(m[1]);bodies[m[1]]=m[0];}assert.equal(header+order.map(n=>bodies[n]).join(""),s);return{header,order,bodies};}
function compose(parent){
 assert.deepEqual(pin(parent),PARENT);
 const p=split(parent);assert.equal(p.order.length,2073);
 const generated=build(core,p.bodies),names=["tad218_leaf_edge","tad218_gradient_policy","tad218_backward"],selected=Object.fromEntries(names.map(n=>[n,generated.bodies[n]]));
 const added=names.filter(n=>!Object.hasOwn(p.bodies,n)),changed=p.order.filter(n=>Object.hasOwn(selected,n)&&selected[n]!==p.bodies[n]);
 assert.deepEqual(added,["tad218_leaf_edge","tad218_gradient_policy"]);assert.deepEqual(changed,["tad218_backward"]);
 const all={...p.bodies,...selected},checked=typed(all,names);assert.deepEqual(checked.errors,[]);assert(checked.result.max_block_parameters<=16);
 const candidate=p.header+p.order.map(n=>all[n]).join("")+added.map(n=>all[n]).join(""),c=split(candidate);assert.equal(c.order.length,2075);
 assert.deepEqual(c.order,p.order.concat(added));for(const n of p.order)if(n!=="tad218_backward")assert.equal(c.bodies[n],p.bodies[n]);
 assert.equal(c.header+p.order.map(n=>n==="tad218_backward"?p.bodies[n]:c.bodies[n]).join(""),parent);
 const inverse={parent:PARENT,candidate:pin(candidate),original_order:p.order,replaced:[{name:"tad218_backward",before:p.bodies.tad218_backward,after:c.bodies.tad218_backward}],added:added.map(n=>({name:n,text:c.bodies[n]}))};
 const report={status:"DRAFT_SOURCE_AND_LOCAL_TYPED_SSA_ONLY",parent:PARENT,candidate:pin(candidate),parent_functions:2073,candidate_functions:2075,unchanged_functions:2072,changed,added,typed_structure:checked.result,original30_reference:"ACTUAL_LOG_SUMMARIES_ONLY",expanded_probe42_actual:null,formal_parser:null,own_source:null,own_cold:null,own_native:null,qualification:null,unobserved_metadata_policy:"SOURCE_DERIVATION_REQUIRES_INDEPENDENT_PROBE42"};
 return{candidate,inverse,report};
}
if(require.main===module){assert.equal(process.argv.length,4);const p=fs.readFileSync(process.argv[2],"utf8"),out=path.resolve(process.argv[3]);assert(!fs.existsSync(out));const r=compose(p);fs.mkdirSync(out);for(const[n,t]of Object.entries({"aggregate.hepta":r.candidate,"whole-inverse.json":JSON.stringify(r.inverse,null,2)+"\n","source-report.json":JSON.stringify(r.report,null,2)+"\n"}))fs.writeFileSync(path.join(out,n),t,{flag:"wx",mode:0o600});process.stdout.write(JSON.stringify(r.report)+"\n");}
module.exports={compose,pin,split};
