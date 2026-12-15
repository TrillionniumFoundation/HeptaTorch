function verifyCommon2303(inputs,H){
 const need=(x,m)=>{if(!x)throw Error(m)}, pin=t=>{const b=H.utf8(t);return{bytes:b.length,sha256:H.sha256(b),git_blob_sha1:H.gitBlob(b)}};
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&a.git_blob_sha1===b.git_blob_sha1;
 const header="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
 function parse(t,n){const ms=[...t.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)];const f=Object.fromEntries(ms.map(x=>[x[1],x[0]]));need(ms.length===n&&Object.keys(f).length===n&&header+ms.map(x=>x[0]).join("")===t,"complete function extent "+n);return f}
 const c=parse(inputs.candidate,2303),p=parse(inputs.parent2296,2296),n=parse(inputs.narrow2276,2276),o=parse(inputs.parent2269,2269);
 const six=["rankn_narrow_copy_shape","rankn_narrow_copy_fill","rankn_narrow_copy_make","rankn_narrow_copy_tensor","rankn_narrow_copy_command","rankn_narrow_copy_emit_response"],previous="rankn_narrow_copy_previous_command",added=[...six,previous];
 const rename=(s,a,b)=>{const prefix="fn "+a+"(";need(s.startsWith(prefix)&&s.split(prefix).length===2,"single declaration");return "fn "+b+"("+s.slice(prefix.length)};
 need(Object.keys(c).join() === [...Object.keys(p),...added].join(),"complete candidate ordering");
 const rows=[];for(const [name,body]of Object.entries(p)){if(name==="command")continue;need(c[name]===body,"whole parent body "+name);rows.push({name,...pin(body)})}
 need(rows.length===2295,"2295 preserved");for(const name of six)need(c[name]===n[name],"whole original narrow "+name);
 need(rename(c[previous],previous,"command")===p.command,"entire fallback2296");
 need(c.command===n.command&&c.command===inputs.changes,"whole exact narrow dispatcher");
 need(six.map(x=>c[x]).join("")+c[previous]===inputs.kernels,"entire authored kernel extent");
 const parentRecovered=header+Object.keys(p).map(name=>name==="command"?rename(c[previous],previous,"command"):c[name]).join("");
 need(parentRecovered===inputs.parent2296,"complete2296 source inverse");
 need(Object.keys(n).join() === [...Object.keys(o),...added].join(),"independent order");
 for(const [name,body]of Object.entries(o))if(name!=="command")need(n[name]===body,"whole independent parent "+name);
 const oldRecovered=header+Object.keys(o).map(name=>name==="command"?rename(n[previous],previous,"command"):n[name]).join("");
 need(oldRecovered===inputs.parent2269,"complete2269 source inverse");
 const inv=inputs.inverse;need(inv.replaced.length===1&&inv.replaced[0].name==="command"&&inv.replaced[0].before===p.command&&inv.replaced[0].after===c.command,"complete replaced record");
 need(inv.added.map(x=>x.name).join()===added.join(),"all added records");for(const x of inv.added)need(x.body===c[x.name]&&same(pin(x.body),x),"whole added body and pin "+x.name);
 need(inv.original_narrow_previous_command===n[previous],"old fallback preserved");
 need(same(pin(parentRecovered),inv.parent2296)&&same(pin(oldRecovered),inv.parent2269)&&same(pin(inputs.candidate),inv.candidate),"inverse identities");
 const registry=JSON.parse(inputs.registry),before=JSON.parse(inputs.parent_registry),regCopy=JSON.parse(inputs.registry);
 need(registry.extensions.at(-1).opcode===60002&&registry.scope.at(-1)===60002,"extension explicit60002");
 regCopy.extensions.pop();regCopy.scope.pop();need(JSON.stringify(regCopy)===JSON.stringify(before),"entire semantic registry inverse");
 need(inv.parent_registry_before===inputs.parent_registry&&inv.combined_registry_after===inputs.registry,"full registry body carriers");
 const report=inputs.source_report;need(report.functions===2303&&report.blocks===24661&&report.instructions===100102,"exact source counts");
 need((inputs.candidate.match(/^block /gm)||[]).length===24661&&(inputs.candidate.match(/ = /g)||[]).length===100102,"whole source count actual");
 need(Object.keys(report.preserved2295).length===2295,"full preserved census");
 for(const row of rows)need(same(row,report.preserved2295[row.name]),"full preserved reported pin "+row.name);
 const adm=[];for(const [name,row]of Object.entries(inputs.admission.whole_functions)){need(row.text===c[name]&&pin(row.text).bytes===row.bytes&&pin(row.text).sha256===row.sha256,"complete shared-admission body "+name);adm.push({name,...pin(row.text)})}
 need(adm.length===14,"14 complete admission dependencies");
 const module={exports:{}};new Function("module",inputs.typed_checker)(module);const typed=module.exports(c,["command",...added]);need(typed.errors.length===0,"original typed checker actual");need(JSON.stringify(typed.result)===JSON.stringify(inputs.typed_result.result),"original typed result exact");
 for(const x of Object.values(inputs.product_files)){if(x.text!==undefined)need(same(pin(x.text),x),"review complete product text")}
 for(const x of Object.values(inputs.evidence_files)){if(x.text!==undefined)need(same(pin(x.text),x),"review complete evidence text")}
 return{schema:"heptatorch.root-main2303-composition-review.v737",status:"PASS_SOURCE_COMPOSITION_AND_SHARED_BODY_BINDING",source:pin(inputs.candidate),parent2296:pin(parentRecovered),parent2269:pin(oldRecovered),all2295_unchanged_functions:rows,six_narrow_bodies_unchanged:six.map(name=>({name,...pin(c[name])})),shared_admission_bodies:adm,original_typed_checker_result:typed,whole_parent_inverses:true,full_registry_semantic_inverse:true,native_execution:false,reference_execution:false,qualification_transferred:false}
}