function rootValidateViewChain218(review,parent,candidate,h){
 const need=(ok,msg)=>{if(!ok)throw Error(msg);};
 const pin=s=>{need(typeof s==="string","full UTF8 text");const b=h.utf8(s);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)};};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const match=(s,p,label)=>{const q=pin(s);for(const k of ["bytes","sha256","git_blob_sha1"])need(q[k]===p[k],label+" "+k);return q;};
 const split=s=>{const at=s.indexOf("fn ");need(at>=0,"HIA full header");const header=s.slice(0,at),order=[],bodies={};for(const m of s.slice(at).matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)){need(!Object.hasOwn(bodies,m[1]),"unique HIA function "+m[1]);order.push(m[1]);bodies[m[1]]=m[0];}need(header+order.map(n=>bodies[n]).join("")===s,"whole HIA source consumed");return{header,order,bodies};};
 const body=x=>typeof x==="string"?x:x.text||x.body;
 match(parent,review.parent,"exact parent");match(candidate,review.candidate,"exact candidate");
 for(const[n,f]of Object.entries(review.files))match(f.text,f,"complete source file "+n);
 const contract=JSON.parse(review.files["source-contract.json"].text),inv=JSON.parse(review.files["whole-inverse.json"].text),p=split(parent),c=split(candidate);
 need(p.order.length===2044&&c.order.length===2073,"actual complete function counts");
 for(const[n,f]of Object.entries(contract.files))match(review.files[n].text,f,"contract file "+n);
 const moduleLoad=source=>{const module={exports:null};eval(source);need(typeof module.exports==="function","single reviewed pure source generator");return module.exports;};
 const core=moduleLoad(review.files["build-core.js"].text),numeric=moduleLoad(review.files["build-numerics.js"].text),commands=moduleLoad(review.files["build-commands.js"].text),check=moduleLoad(review.files["typed-ssa-check.js"].text);
 const r=commands(core,numeric,p.bodies),names=Object.keys(r.bodies);
 const changed=p.order.filter(n=>r.bodies[n]!==undefined&&r.bodies[n]!==p.bodies[n]),added=names.filter(n=>!Object.hasOwn(p.bodies,n)),unchanged=p.order.filter(n=>!changed.includes(n));
 need(same(changed.slice().sort(),["command","tensor_row_release","u1542_rankn_adview_descriptor_valid","u1542_rankn_adview_public_state_valid"].sort()),"only exact four delegation bodies changed");
 need(added.length===29&&unchanged.length===2040&&names.length===33,"new and unchanged denominators");
 const all={...p.bodies,...r.bodies},assembled=p.header+p.order.map(n=>all[n]).join("")+added.map(n=>all[n]).join("");
 need(assembled===candidate,"full generated candidate byte equality");
 need(c.header===p.header&&same(c.order.slice(0,2044),p.order)&&same(c.order.slice(2044),added),"complete header and order preserved");
 for(const n of unchanged)need(c.bodies[n]===p.bodies[n],"unchanged body "+n);
 need(inv.header===p.header&&same(inv.order,p.order)&&same(inv.added_order,added),"whole inverse orders");
 need(inv.replaced.length===4&&inv.added.length===29&&inv.unchanged.length===2040,"whole inverse denominators");
 for(const row of inv.replaced){need(changed.includes(row.name)&&row.before===p.bodies[row.name]&&row.after===c.bodies[row.name],"whole replaced text "+row.name);match(row.before,row.before_pin,"old replaced pin");match(row.after,row.after_pin,"new replaced pin");}
 for(const row of inv.added){need(added.includes(row.name)&&row.text===c.bodies[row.name],"whole added body "+row.name);match(row.text,row.pin,"added body pin");}
 for(const row of inv.unchanged){need(unchanged.includes(row.name),"unchanged identity member");match(c.bodies[row.name],row,"unchanged full body "+row.name);}
 const reversed=inv.header+inv.order.map(n=>inv.replaced.find(x=>x.name===n)?.before||c.bodies[n]).join("");
 need(reversed===parent,"complete reverse reconstructs parent");
 for(const[n,f]of Object.entries(review.new_or_replaced_bodies)){need(r.bodies[n]===body(f),"review full generated body "+n);}
 for(const[n,f]of Object.entries(review.complete_parent_dependencies)){need(p.bodies[n]===body(f),"complete parent dependency "+n);}
 for(const row of contract.protected){need(p.bodies[row.name]===c.bodies[row.name],"protected byte equality "+row.name);match(c.bodies[row.name],row,"protected body");}
 for(const n of changed){const backup="tad218_previous_"+n;need(c.bodies[backup]===p.bodies[n].replace(/^fn \w+\(/,"fn "+backup+"("),"whole old declaration rename only "+n);}
 for(const[n,pinRow]of Object.entries(contract.functions_full_identity))match(c.bodies[n],pinRow,"contract full HIA function "+n);
 const typed=check(all,names);need(same(typed,JSON.parse(review.files["static-typed-result.json"].text))&&typed.errors.length===0,"actual full new-function typed structural result");
 return{schema:"heptatorch.view-chain218.root-source-replay.v1",status:"PASS_WHOLE_DETERMINISTIC_SOURCE_INVERSE_AND_TYPED_STRUCTURE_ONLY",parent:pin(parent),candidate:pin(candidate),complete_source_files:Object.keys(review.files).length,parent_functions:p.order.length,candidate_functions:c.order.length,replaced_functions:changed,added_functions:added,unchanged_functions:unchanged.length,complete_parent_dependencies:Object.keys(review.complete_parent_dependencies).length,protected_functions:contract.protected.length,typed,full_forward_candidate_equal:true,full_reverse_parent_equal:true,all_replaced_bodies_retained_under_declaration_only_backup_names:true,formal_parser:null,source_gate:null,cold:null,native:null,official_Torch_reference:null,complete_Owner_rollback:null,default_application_changed:false,full_contracts_increased:false};
}
