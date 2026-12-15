#!/usr/bin/env node
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),assert=require("node:assert/strict");
const core=require("./parent-build-core.js"),build=require("./build-add-layout.js"),typed=require("./typed-ssa-check.js");
const PARENT={bytes:6515895,sha256:"fc6fbb572ec66b837271e9db32a145eb4b8a0d01a8c3f3f5003257eec2b1b3ba",git_blob_sha1:"38e71f732a4c3d2dec89be9698aa303ec637f850"};
function pin(s){const b=Buffer.from(s);return{bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),git_blob_sha1:crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex")};}
function split(s){const i=s.indexOf("fn ");assert(i>=0);const header=s.slice(0,i),order=[],bodies={};for(const m of s.slice(i).matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)){assert(!Object.hasOwn(bodies,m[1]));order.push(m[1]);bodies[m[1]]=m[0];}assert.equal(header+order.map(n=>bodies[n]).join(""),s);return{header,order,bodies};}
function compose(parent){
 assert.deepEqual(pin(parent),PARENT);const p=split(parent);assert.equal(p.order.length,2075);
 const g=build(core,p.bodies),added=Object.keys(g.added),changed=Object.keys(g.changed);
 assert.deepEqual(added,["tad218_add_layout_compare","tad218_add_output"]);assert.deepEqual(changed,["tad218_create_add"]);
 for(const n of added)assert(!Object.hasOwn(p.bodies,n));
 const all={...p.bodies,...g.changed,...g.added},selected=[...added,...changed],checked=typed(all,selected);
 assert.deepEqual(checked.errors,[]);assert(checked.result.max_block_parameters<=16);
 const order=p.order.flatMap(n=>n==="tad218_create_add"?[...added,n]:[n]);
 const candidate=p.header+order.map(n=>all[n]).join(""),c=split(candidate);assert.equal(c.order.length,2077);assert.deepEqual(c.order,order);
 for(const n of p.order)if(!changed.includes(n))assert.equal(c.bodies[n],p.bodies[n]);
 const inverse={parent:PARENT,candidate:pin(candidate),original_order:p.order,added:added.map(name=>({name,body:c.bodies[name]})),replaced:changed.map(name=>({name,before:p.bodies[name],after:c.bodies[name]})),single_call_edit:g.edits};
 assert.equal(c.header+p.order.map(n=>changed.includes(n)?p.bodies[n]:c.bodies[n]).join(""),parent);
 const report={status:"SOURCE_AND_TYPED_SSA_ONLY_PENDING_OWN_EXECUTION",parent:PARENT,candidate:pin(candidate),parent_functions:2075,candidate_functions:2077,unchanged_functions:2074,changed,added,typed_structure:checked.result,scope:"existing equal-shape CPU Half/BFloat16 rank5..64 finite Add of two accepted view chains; input state and all arithmetic/backward/Owner protocols unchanged",locked_source_commit:"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",layout_policy:"contiguous then same-stride dense fast paths, otherwise exact left-first ambiguous insertion sort and inverse-permutation dense strides",output_stride_workspace:"only fresh output geometry, low6 axis plus high stride*64, no extra Owner allocation",formal_parser:null,own_cold:null,own_native44:null,own_native42:null,full17_qualification:null};
 return{candidate,inverse,report};
}
if(require.main===module){assert.equal(process.argv.length,4);const parent=fs.readFileSync(process.argv[2],"utf8"),out=path.resolve(process.argv[3]);assert(!fs.existsSync(out));const r=compose(parent);fs.mkdirSync(out);for(const[n,t]of Object.entries({"aggregate.hepta":r.candidate,"whole-inverse.json":JSON.stringify(r.inverse,null,2)+"\n","source-report.json":JSON.stringify(r.report,null,2)+"\n"}))fs.writeFileSync(path.join(out,n),t,{flag:"wx",mode:0o600});process.stdout.write(JSON.stringify(r.report)+"\n");}
module.exports={compose,pin,split};
