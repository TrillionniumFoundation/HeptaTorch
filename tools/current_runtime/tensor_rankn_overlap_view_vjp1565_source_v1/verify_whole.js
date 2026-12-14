(function verify(p,u){
const need=(a,m)=>{if(!a)throw Error(m)},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const parse=t=>{const a=[...t.matchAll(/^fn (\w+)\([^\n]*\n.*?^end\n/gms)],b=Object.fromEntries(a.map(m=>[m[1],m[0]]));need(a.length===Object.keys(b).length,"duplicate");return{names:a.map(m=>m[1]),bodies:b}};
const once=(t,a,b)=>{need(t.split(a).length===2,"replacement count");return t.replace(a,b)};
const pin=f=>({bytes:f.bytes,sha256:f.sha256,git_blob_sha1:f.git_blob_sha1});
const c=p.checkpoint,d=JSON.parse(c.files.find(f=>f.name==="whole-derivation.json").text),old=parse(p.parent),cur=parse(p.candidate),files=Object.fromEntries(c.files.map(f=>[f.name,f]));
need(same(u.pin(p.parent),c.parent)&&same(u.pin(p.candidate),c.candidate),"whole pin");
for(const f of [...c.files,c.generator])need(same(u.pin(f.text),pin(f)),"inline pin "+f.name);
need(old.names.length===1556&&cur.names.length===1565,"counts");
need(same(cur.names.slice(0,1556),old.names)&&same(cur.names.slice(1556),d.added_functions),"order");
let f=once(p.parent,d.command_before,d.command_after);
for(const n of d.added_functions){need(cur.bodies[n]===files["added/"+n+".hepta"].text,"new body");f+=cur.bodies[n]}
need(f===p.candidate,"forward");
for(const n of d.added_functions)f=once(f,cur.bodies[n],"");
f=once(f,d.command_after,d.command_before);need(f===p.parent,"inverse");
const sameOld=old.names.filter(n=>n!=="command");need(sameOld.length===1555&&sameOld.every(n=>old.bodies[n]===cur.bodies[n]),"unchanged");
need(cur.bodies.rankn_overlap_view_vjp_previous_command===once(old.bodies.command,"fn command(","fn rankn_overlap_view_vjp_previous_command("),"delegation");
for(const x of d.complete_clone_derivations){
need(x.before===old.bodies[x.parent_name]&&x.after===cur.bodies[x.new_name],"endpoints");
if(x.edits){let a=x.before;for(const e of x.edits)a=once(a,e.before,e.after);need(a===x.after,"clone forward");for(const e of [...x.edits].reverse())a=once(a,e.after,e.before);need(a===x.before,"clone inverse")}
else{for(const [tag,key]of[["-","before"],["+","after"]])need(x.complete_ndiff.filter(z=>z[0]===" "||z[0]===tag).map(z=>z.slice(2)).join("")===x[key],"ndiff")}}
const close=roots=>{const set=new Set(),q=[...roots];while(q.length){const n=q.pop();if(set.has(n))continue;set.add(n);for(const m of(cur.bodies[n]||"").matchAll(/"function":"([^"]+)"/g))if(!set.has(m[1]))q.push(m[1])}return[...set].sort()};
const full=close(d.added_functions),op=close(d.added_functions.filter(n=>n!=="rankn_overlap_view_vjp_previous_command"));
need(full.length===1315&&full.filter(n=>cur.bodies[n]).length===1312,"full closure");
need(same(full.filter(n=>!cur.bodies[n]),["rng_unit64","round_bf16","round_f16"]),"external");
need(op.length===143&&op.filter(n=>cur.bodies[n]).length===141,"operation closure");
need(same(p.dependencies.map(x=>x.name),op.filter(n=>old.bodies[n])),"dependencies");
for(const x of [...p.dependencies,...p.owner_dependencies])need(x.text===old.bodies[x.name]&&same(u.pin(x.text),pin(x)),"parent dependency "+x.name);
for(const x of p.support){const prior=p.original1555.complete_files.find(z=>z.path===x.original_path);need(prior&&x.text===prior.text&&same(u.pin(x.text),pin(x)),"support "+x.name)}
return{schema:"heptatorch.overlap-vjp167.recovered-whole-text-verification.v1",status:"PASS_STATIC_TEXT_HASH_INVERSE_ONLY",parent:c.parent,candidate:c.candidate,parent_functions:1556,candidate_functions:1565,added:d.added_functions,modified_original:["command"],unchanged_original_bodies:1555,whole_forward_inverse:true,complete_clone_forward_inverse:4,old166_body_byteexact:true,operation_closure:{all:143,defined:141,parent_bodies:p.dependencies.length,external:["round_bf16","round_f16"]},full_delegated_closure:{all:1315,defined:1312,external:["rng_unit64","round_bf16","round_f16"]},Owner_and_arithmetic_support_byteexact:true,HIA_executed:false,model_executed:false,compiler_executed:false,Torch_executed:false,H_executed:false,formal_SOURCE:null,cold:null,reference:null,native:null}
})
