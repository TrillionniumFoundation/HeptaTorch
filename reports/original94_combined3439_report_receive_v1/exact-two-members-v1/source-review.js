function reviewOriginal94ExactMemberException(input,built,archiveReader,identity){
"use strict";
const ns="tools/original94_combined3439_report_receive_v1/",wf=".github/workflows/hia-original94-combined3439-report-receive.yml",checks=[];
function need(x,label){if(!x)throw Error(label);checks.push({label,passed:true});}
function canonical(x){return Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;}
const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),eq=(a,b,l)=>need(equal(a,b),l);
function defs(s){const m=[...s.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)],r={};for(let i=0;i<m.length;i++){let e=m[i+1]?.index??s.length;const t=s.indexOf("\nif __name__",m[i].index);if(t>=0&&t<e)e=t;r[m[i][1]]=s.slice(m[i].index,e);}return r;}
const old=input.complete_original_files,files=built.complete_files,oc=JSON.parse(old[ns+"source-contract.json"]),c=JSON.parse(files[ns+"source-contract.json"]),d=JSON.parse(input.complete_actual_diagnostic);
eq(Object.keys(files).sort(),[ns+"receive.py",ns+"source-contract.json",ns+"source-construction.json",ns+"source-lock.json",ns+"README.md",wf].sort(),"exactly six complete changed files");
const changed=Object.keys(c).filter(k=>!equal(c[k],oc[k])).sort();
eq(changed,["original_manifest_identity_previously_received","limits_scope","manifest","exact_original_member_size_exceptions","exact_member_exception_basis"].sort(),"only explicit contract fields changed");
for(const k of Object.keys(oc).filter(k=>!changed.includes(k)))eq(c[k],oc[k],"complete original contract field "+k);
need(c.original_manifest_identity_previously_received===true,"received manifest status truthful");
eq(c.manifest,d.complete_original_inventory_identity,"full actual manifest bound");
eq(c.exact_original_member_size_exceptions.length,2,"two exceptions only");
for(const r of c.exact_original_member_size_exceptions){eq(r.manifest,c.manifest,"same exact manifest "+r.path);const v=d.chosen_files.find(x=>x.path===r.path);need(!!v,"actual original path "+r.path);eq(r.identity,v.identity,"actual whole identity "+r.path);need(r.identity.bytes>c.limits.maximum_original_member_bytes,"actual oversized member "+r.path);}
eq(c.exact_original_member_size_exceptions.map(r=>({path:r.path,identity:r.identity})),d.oversized_members,"all and only two actual oversized rows");
eq(c.limits,oc.limits,"all original limits unchanged");
eq([c.limits.maximum_original_member_bytes,c.limits.maximum_selected_original_bytes,c.limits.maximum_selected_file_count,c.limits.maximum_complete_TAR_proof_bytes,c.limits.maximum_encoded_characters],[16777216,67108864,512,67108864,16777216],"original numeric member/total/count/TAR/transport limits");
eq(Object.keys(c.original_native_input_pins).length,327,"all327 original source identities");
function admit(name,p){return p.bytes<=c.limits.maximum_original_member_bytes||c.exact_original_member_size_exceptions.some(e=>equal(e.manifest,c.manifest)&&name===e.path&&equal(p,e.identity));}
const rows=d.chosen_files.map(r=>({path:r.path,identity:r.identity,default_limit:r.identity.bytes<=c.limits.maximum_original_member_bytes,exact_exception:c.exact_original_member_size_exceptions.some(e=>r.path===e.path&&equal(r.identity,e.identity)&&equal(e.manifest,c.manifest)),metadata_admitted:admit(r.path,r.identity)}));
for(const r of rows)need(r.metadata_admitted,"actual selected metadata row "+r.path);
eq(rows.filter(r=>!r.default_limit).map(r=>r.path),c.exact_original_member_size_exceptions.map(r=>r.path),"only two rows use exceptions");
eq([rows.length,rows.reduce((n,r)=>n+r.identity.bytes,0)],[100,58186038],"full actual population and total");
need(rows.length<=c.limits.maximum_selected_file_count&&rows.reduce((n,r)=>n+r.identity.bytes,0)<=c.limits.maximum_selected_original_bytes,"metadata still fits original count and total");
const src=files[ns+"receive.py"],od=defs(old[ns+"receive.py"]),nd=defs(src);
eq(Object.keys(nd).filter(k=>!(k in od)),["original_member_within_limit"],"one added pure function");
eq(Object.keys(od).filter(k=>od[k]!==nd[k]).sort(),["selection_diagnostic","select","archive","export"].sort(),"only four original functions changed");
const unchanged=Object.keys(od).filter(k=>od[k]===nd[k]);for(const k of unchanged)need(od[k]===nd[k],"entire unchanged function "+k);
need(nd.original_member_within_limit===built.complete_shared_python_predicate,"same complete shared predicate");
for(const t of ['if actual["bytes"] <= contract["limits"]["maximum_original_member_bytes"]:',"return True",'exception["manifest"] == contract["manifest"]','and name == exception["path"]','and actual == exception["identity"]','for exception in contract["exact_original_member_size_exceptions"]'])need(nd.original_member_within_limit.includes(t),"complete strict predicate "+t);
need(!/open\(|stable\(|write\(|exec\(|eval\(/.test(nd.original_member_within_limit),"predicate has no IO or execution");
need(nd.select.includes('all(original_member_within_limit(contract,name,table[name]["identity"]) for name in selected)')&&nd.select.includes('all(original_member_within_limit(contract,n,table[n]["identity"]) for n in selected)'),"both member tests use actual full manifest rows");
need(nd.select.includes('len(selected)<=limits["maximum_selected_file_count"]')&&nd.select.includes('sum(table[n]["identity"]["bytes"] for n in selected)<=limits["maximum_selected_original_bytes"]'),"unchanged hard selected count/total");
need(nd.archive.indexOf('identity(manifest_raw)==contract["manifest"]')<nd.archive.indexOf("selected,historical=select("),"manifest pin established before member exception");
need(nd.archive.includes('manifest_raw,_=stable(outer/"complete-archive.json",manifest_pin)')&&nd.archive.includes('and len(manifest_raw)<=contract["limits"]["maximum_manifest_bytes"]'),"complete stable actual ZIP member and unchanged manifest cap");
const e=nd.export;
need(e.indexOf('inventory_expected==contract["manifest"]')<e.indexOf("original_member_within_limit("),"export rebinds exact full manifest");
const call='name[len("selected/"):] if name.startswith("selected/") else None, identity(raw)';
need(e.includes(call),"only real selected original paths enter exceptions; local reports use None");
need(e.indexOf('raw,physical=stable(output/name,original["identity"])')<e.indexOf(call)&&e.indexOf('original["current_transport_physical"]')<e.indexOf(call),"whole bytes and physical readback precede exception");
need(e.includes('if name=="complete-TAR-readback.json":\n            need(len(raw)<=limits["maximum_complete_TAR_proof_bytes"],'),"original separate64MiB proof bound");
for(const t of ['need(observed==encoded','len(inventory_raw)<=limits["maximum_part_bytes"]','encoded<=limits["maximum_encoded_characters"]','total+len(inventory_raw)<=limits["maximum_total_export_bytes"]','cursor==len(raw)','stable(output/record["path"],record["identity"])==(raw,physical)','complete_original_bytes_preserved=True','byte_encoding="raw"'])need(e.includes(t),"unchanged complete transport gate "+t);
need(od.cross_bind_reports===nd.cross_bind_reports&&od.main===nd.main&&od.source_admission===nd.source_admission&&od.metadata===nd.metadata,"full report semantics/official custody/execution untouched");
eq(identity(archiveReader),{bytes:15761,sha256:"37bcf7e089eeceb4d165a2d6b191716f9920dac3fc3dff4ad6ce5c98b3127938"},"original full strict gzip/PAX reader");
const con=JSON.parse(files[ns+"source-construction.json"]),ocon=JSON.parse(old[ns+"source-construction.json"]);
need(con.complete_header+con.complete_copied_functions.join("")+con.complete_new_literal===src,"runtime gate generates every source byte");
for(const k of ["complete_copied_functions","copied_function_names","archive_reader","complete_export_derivation","complete_selection_diagnostic_derivation"])eq(con[k],ocon[k],"full original construction component "+k);
need(src.includes("CONTRACT_PIN = "+JSON.stringify(identity(files[ns+"source-contract.json"])))&&con.complete_header.includes("CONTRACT_PIN = "+JSON.stringify(identity(files[ns+"source-contract.json"]))),"both source contract pins exact");
const ol=JSON.parse(old[ns+"source-lock.json"]),cl=JSON.parse(files[ns+"source-lock.json"]);
eq(Object.keys(cl.files),Object.keys(ol.files),"entire locked dependency population preserved");
eq(Object.keys(cl.files).filter(k=>!equal(cl.files[k],ol.files[k])).sort(),[ns+"receive.py",ns+"source-contract.json",ns+"source-construction.json",ns+"README.md"].sort(),"exact four lock identity updates");
for(const [path,p]of Object.entries(cl.files))eq(p,files[path]?identity(files[path]):ol.files[path],"full current source or unchanged dependency pin "+path);
const ow=JSON.parse(old[wf]),cw=JSON.parse(files[wf]),os=ow.jobs.receive.steps,cs=cw.jobs.receive.steps;
eq(cs.length,5,"five original steps");
for(let i=0;i<5;i++){const a=JSON.parse(JSON.stringify(os[i])),b=JSON.parse(JSON.stringify(cs[i]));if(i===1||i===2){delete a.run;delete b.run;}eq(a,b,"all workflow step fields except pin strings "+i);}
const gate=cs[1].run.match(/expected=(\{[^\n]*\})\n/);need(!!gate,"actual full preflight table");
eq(JSON.parse(gate[1]),{[ns+"receive.py"]:identity(src),[ns+"source-lock.json"]:identity(files[ns+"source-lock.json"])},"current preflight pin dictionary");
need(cs[2].run.includes("--source-lock-sha256 "+identity(files[ns+"source-lock.json"]).sha256),"executing CLI exact lock");
const other=JSON.parse(JSON.stringify(cw));other.jobs.receive.steps=os;eq(other,ow,"all nonstep workflow settings preserved");
need(!Object.hasOwn(cw.jobs.receive,"env"),"no job-level runner environment");
const derivations=[];
for(const[name,p]of Object.entries(built.complete_derivations)){
 let a=p.complete_original;for(const x of p.complete_edits){need(a.slice(x.start,x.end)===x.before,"complete forward edit "+name+":"+x.label);a=a.slice(0,x.start)+x.after+a.slice(x.end);}
 need(a===p.complete_candidate,"entire forward source "+name);
 let g=a,k=a;for(const x of [...p.complete_edits].reverse()){
  need(g.indexOf(x.after)===x.start&&g.indexOf(x.after,x.start+1)<0,"whole inverse edit "+name+":"+x.label);
  g=g.replace(x.after,x.before);need(k.slice(x.start,x.candidate_end)===x.after,"coordinate inverse edit "+name+":"+x.label);k=k.slice(0,x.start)+x.before+k.slice(x.candidate_end);
 }
 need(g===p.complete_original&&k===p.complete_original,"both complete original sources recovered "+name);
 derivations.push({name,original:p.original_identity,current:p.candidate_identity,edits:p.complete_edits.length,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true});
}
return{schema:"heptatorch.original94.exact-two-report-exception.source-review.v1",status:"PASS_COMPLETE_SOURCE_INTERFACE_AND_ACTUAL_METADATA_REVIEW_ONLY",checks:checks.length,complete_checks:checks,complete_derivation_summaries:derivations,complete_actual_selected_metadata:rows,complete_original_numeric_limits:oc.limits,complete_current_numeric_limits:c.limits,complete_exception:c.exact_original_member_size_exceptions,actual_manifest:c.manifest,unchanged_complete_functions:unchanged,complete_changed_file_identities:Object.entries(files).map(([path,raw])=>({path,...identity(raw)})),receiver_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,original_report_payloads_received:false,original_failure_preserved:true,export_size_or_encoded_success_predicted:false,qualification:"HOLD"};
}