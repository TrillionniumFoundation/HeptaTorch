#!/usr/bin/env node
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),assert=require("node:assert/strict");
const buildCore=require("./build-core.js"),buildNumerics=require("./build-numerics.js"),buildCommands=require("./build-commands.js"),typedCheck=require("./typed-ssa-check.js");
const PARENT={"bytes":6413558,"sha256":"7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a","git_blob_sha1":"932e2c1da47df1707e1fc9b56612204fa9a395a7"},CANDIDATE={"bytes":6508671,"sha256":"1f25e2e588c9d136295ef92b8051f201d18e145d171c9d0596e6c45286fdd00c","git_blob_sha1":"09b4e734accbd53d363ff9a9a31dcb9a4dc51ad9"};
const CHANGED=["command","tensor_row_release","u1542_rankn_adview_descriptor_valid","u1542_rankn_adview_public_state_valid"];
function pin(s){const b=Buffer.from(s,"utf8");return{bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),git_blob_sha1:crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex")};}
function split(s){const start=s.indexOf("fn ");assert(start>=0);const header=s.slice(0,start),matches=[...s.slice(start).matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)];const order=[],bodies={};for(const m of matches){assert(!Object.hasOwn(bodies,m[1]));order.push(m[1]);bodies[m[1]]=m[0];}assert.equal(header+order.map(n=>bodies[n]).join(""),s);return{header,order,bodies};}
function compose(parent){assert.deepEqual(pin(parent),PARENT);const p=split(parent);assert.equal(p.order.length,2044);
 const r=buildCommands(buildCore,buildNumerics,p.bodies),names=Object.keys(r.bodies),changed=p.order.filter(n=>r.bodies[n]&&r.bodies[n]!==p.bodies[n]),added=names.filter(n=>!Object.hasOwn(p.bodies,n));
 assert.deepEqual(changed.slice().sort(),CHANGED.slice().sort());assert.equal(added.length,29);
 const all={...p.bodies,...r.bodies},check=typedCheck(all,names);assert.deepEqual(check.errors,[]);assert(check.result.max_block_parameters<=16);
 const candidate=p.header+p.order.map(n=>all[n]).join("")+added.map(n=>all[n]).join("");assert.deepEqual(pin(candidate),CANDIDATE);
 const c=split(candidate);assert.equal(c.order.length,2073);assert.deepEqual(c.order.slice(0,p.order.length),p.order);assert.deepEqual(c.order.slice(p.order.length),added);
 assert.equal(p.header+p.order.map(n=>changed.includes(n)?p.bodies[n]:c.bodies[n]).join(""),parent);
 for(const n of p.order)if(!changed.includes(n))assert.equal(c.bodies[n],p.bodies[n]);
 const inverse={parent:PARENT,candidate:CANDIDATE,replaced:changed.map(n=>({name:n,before:p.bodies[n],after:all[n]})),added:added.map(n=>({name:n,text:all[n]})),original_order:p.order};
 const report={status:"PASS_DETERMINISTIC_SOURCE_AND_LOCAL_TYPED_SSA_ONLY",parent:PARENT,candidate:CANDIDATE,parent_functions:2044,candidate_functions:2073,changed,added,unchanged_functions:2040,typed_structure:check.result,formal_parser:null,cold:null,oracle:null,native:null,owner_rollback:null};
 return{candidate,inverse,report};}
if(require.main===module){assert.equal(process.argv.length,4,"node compose.js PARENT.hepta NEW_OUTPUT_DIRECTORY");const parent=fs.readFileSync(process.argv[2],"utf8"),out=path.resolve(process.argv[3]);assert(!fs.existsSync(out));const r=compose(parent);fs.mkdirSync(out,{recursive:false});for(const[n,t]of Object.entries({"aggregate.hepta":r.candidate,"whole-inverse.json":JSON.stringify(r.inverse,null,2)+"\n","source-report.json":JSON.stringify(r.report,null,2)+"\n"}))fs.writeFileSync(path.join(out,n),t,{flag:"wx",mode:0o600});process.stdout.write(JSON.stringify(r.report)+"\n");}
module.exports={compose,pin,split};
