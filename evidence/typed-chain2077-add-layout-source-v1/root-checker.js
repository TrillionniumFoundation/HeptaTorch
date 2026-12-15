"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),assert=require("node:assert/strict");
const root=path.resolve(process.argv[2]),review=JSON.parse(fs.readFileSync(path.join(root,"review.json"),"utf8"));
function pin(b){if(typeof b==="string")b=Buffer.from(b);return {bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),git_blob_sha1:crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex")};}
const triple=p=>({bytes:p.bytes,sha256:p.sha256,git_blob_sha1:p.git_blob_sha1});
for(const [name,row] of Object.entries(review.files)){assert.deepEqual(pin(row.text),triple(row));const p=path.join(root,"source",name);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,row.text,{flag:"wx"});assert.deepEqual(pin(fs.readFileSync(p)),triple(row));}
const aggregate=fs.readFileSync("/workspace/scratch/96be4b2d4f31/scope_audit_218_v300/add-layout2077-v1/generated/aggregate.hepta","utf8");
const composer=require(path.join(root,"source","compose.js")),parts=composer.split(aggregate),inverse=JSON.parse(review.files["generated/whole-inverse.json"].text);
assert.deepEqual(pin(aggregate),triple(inverse.candidate));
const replacements=new Map(inverse.replaced.map(x=>[x.name,x]));
assert.equal(replacements.size,1);assert.equal(inverse.added.length,2);
for(const a of inverse.added)assert.equal(parts.bodies[a.name],a.body);
for(const r of inverse.replaced)assert.equal(parts.bodies[r.name],r.after);
const parent=parts.header+inverse.original_order.map(n=>replacements.has(n)?replacements.get(n).before:parts.bodies[n]).join("");
assert.deepEqual(pin(parent),triple(inverse.parent));
const regenerated=composer.compose(parent);
assert.equal(regenerated.candidate,aggregate);
assert.equal(JSON.stringify(regenerated.inverse,null,2)+"\n",review.files["generated/whole-inverse.json"].text);
assert.equal(JSON.stringify(regenerated.report,null,2)+"\n",review.files["generated/source-report.json"].text);
const old=composer.split(parent);for(const n of old.order)if(n!=="tad218_create_add")assert.equal(parts.bodies[n],old.bodies[n]);
const call=inverse.single_call_edit[0];assert.equal(old.bodies[call.name].replace(call.old,call.new),parts.bodies[call.name]);
const semanticNames=["tad218_shape_budget","tad218_common","tad218_chain_leaf","tad218_chain_current","rankn_i64_default_dense","u1555_rankn_typed_view_vjp_base_contiguous","rankn_half_arithmetic_fill","rankn_half_unary_store","tad218_output"];
const semanticBodies=Object.fromEntries(semanticNames.map(n=>[n,{...pin(parts.bodies[n]),text:parts.bodies[n]}]));
const output={schema:"heptatorch.root2077.original-composer-whole-inverse.v324",status:"PASS_COMPLETE_SOURCE_REGENERATION_ONLY",parent:pin(parent),source:pin(aggregate),whole_inverse:pin(review.files["generated/whole-inverse.json"].text),source_report:pin(review.files["generated/source-report.json"].text),functions:parts.order.length,unchanged_functions:2074,added:inverse.added.map(x=>x.name),changed:[...replacements.keys()],three_complete_outputs_byte_equal:true,all14_source_review_bodies_rechecked:Object.keys(review.files).length,typed_structure:regenerated.report.typed_structure,semantic_bodies:semanticBodies,native_executed:false,compiler_executed:false,Torch_executed:false,full17_qualified:false};
fs.writeFileSync(path.join(root,"root-result.json"),JSON.stringify(output,null,2)+"\n",{flag:"wx"});
console.log(JSON.stringify({...output,semantic_bodies:Object.fromEntries(Object.entries(semanticBodies).map(([n,{text,...p}])=>[n,p]))}));
