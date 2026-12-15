#!/usr/bin/env node
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),assert=require("node:assert/strict");
const core=require("./parent-build-core.js"),build=require("./build-numerics.js"),typed=require("./typed-ssa-check.js");
const PARENT={bytes:6515068,sha256:"abb998b392c60fa8b9207a040ce479dc0e2576e833657c2ba22002c0e44ab236",git_blob_sha1:"a2305f8a9bc24d26d47917ab0bc21cab08119b9e"};
function pin(s){const b=Buffer.from(s);return{bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),git_blob_sha1:crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex")};}
function split(s){const i=s.indexOf("fn ");assert(i>=0);const header=s.slice(0,i),order=[],bodies={};for(const m of s.slice(i).matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)){assert(!Object.hasOwn(bodies,m[1]));order.push(m[1]);bodies[m[1]]=m[0];}assert.equal(header+order.map(n=>bodies[n]).join(""),s);return{header,order,bodies};}
function compose(parent){
 assert.deepEqual(pin(parent),PARENT);const p=split(parent);assert.equal(p.order.length,2075);
 const generated=build(core,p.bodies),names=["tad218_backward","tad218_gradient_policy"],selected=Object.fromEntries(names.map(n=>[n,generated.bodies[n]]));
 const changed=p.order.filter(n=>Object.hasOwn(selected,n)&&selected[n]!==p.bodies[n]);assert.deepEqual(changed,names);
 const all={...p.bodies,...selected},checked=typed(all,names);assert.deepEqual(checked.errors,[]);assert(checked.result.max_block_parameters<=16);
 const candidate=p.header+p.order.map(n=>all[n]).join(""),c=split(candidate);assert.equal(c.order.length,2075);assert.deepEqual(c.order,p.order);
 for(const n of p.order)if(!names.includes(n))assert.equal(c.bodies[n],p.bodies[n]);
 assert.equal(c.header+p.order.map(n=>names.includes(n)?p.bodies[n]:c.bodies[n]).join(""),parent);
 const inverse={parent:PARENT,candidate:pin(candidate),original_order:p.order,replaced:names.map(name=>({name,before:p.bodies[name],after:c.bodies[name]})),added:[]};
 const report={status:"SOURCE_AND_TYPED_SSA_ONLY_PENDING_OWN_EXECUTION",parent:PARENT,candidate:pin(candidate),parent_functions:2075,candidate_functions:2075,unchanged_functions:2073,changed,added:[],typed_structure:checked.result,actual_probe42_master:"fb337734cdb2cac327b1782b2e97f3913c34c13d",locked_zeros_source:"6a9f0f349aca32668e92a1e60bb032efabd25e8a",single_empty_edge_policy:"SOURCE_DERIVED_NOT_YET_INDEPENDENTLY_OBSERVED",formal_parser:null,own_cold:null,own_native44:null,own_native42:null,full17_qualification:null};
 return{candidate,inverse,report};
}
if(require.main===module){assert.equal(process.argv.length,4);const p=fs.readFileSync(process.argv[2],"utf8"),out=path.resolve(process.argv[3]);assert(!fs.existsSync(out));const r=compose(p);fs.mkdirSync(out);for(const[n,t]of Object.entries({"aggregate.hepta":r.candidate,"whole-inverse.json":JSON.stringify(r.inverse,null,2)+"\n","source-report.json":JSON.stringify(r.report,null,2)+"\n"}))fs.writeFileSync(path.join(out,n),t,{flag:"wx",mode:0o600});process.stdout.write(JSON.stringify(r.report)+"\n");}
module.exports={compose,pin,split};
