function reviewBool25ExactLargeReport(input,candidate,generatorSource,U){
"use strict";
const checks=[],need=(ok,label,detail=null)=>{if(!ok)throw Error(label);checks.push({label,detail});};
const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x,same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
const generated=new Function("return ("+generatorSource+");")()(input,U);
need(JSON.stringify(generated)===JSON.stringify(candidate),"complete generator output byte-equivalent");
const o=input.complete_originals,ns="tools/bool25_application_archive_receive_v1",f=candidate.complete_production_files,r=f[ns+"/receive.py"],c=JSON.parse(f[ns+"/source-contract.json"]),old=JSON.parse(o.contract),d=JSON.parse(input.complete_selection_diagnostic),ex=c.exact_original_member_size_exception;
need(Object.keys(f).length===5,"exact five changed production files");
for(const[name,row]of Object.entries(candidate.complete_derivations)){
 let x=row.complete_original;
 for(const e of row.complete_edits){need(x.slice(e.start,e.end)===e.before,name+" forward "+e.label);x=x.slice(0,e.start)+e.after+x.slice(e.end);}
 need(x===row.complete_candidate,name+" whole forward");
 for(const e of [...row.complete_edits].reverse()){need(x.split(e.after).length===2,name+" unique inverse "+e.label);const a=x.replace(e.after,e.before),b=x.slice(0,e.start)+e.before+x.slice(e.candidate_end);need(a===b,name+" global/coordinate inverse "+e.label);x=b;}
 need(x===row.complete_original,name+" whole inverse");
}
function defs(s){const m=[...s.matchAll(/^def ([A-Za-z0-9_]+)\(/gm)],e=s.indexOf('\nif __name__=="__main__":');return Object.fromEntries(m.map((x,i)=>[x[1],s.slice(x.index,i+1<m.length?m[i+1].index:e<0?s.length:e)]));}
const a=defs(o.receive),b=defs(r),changed=Object.keys(a).filter(k=>a[k]!==b[k]);
need(Object.keys(b).length===Object.keys(a).length+1,"one new shared predicate");
need(same(changed.sort(),["export","select"]),"only two old function bodies change",{old_functions:Object.keys(a).length,unchanged:Object.keys(a).filter(k=>a[k]===b[k])});
need(b.original_member_within_limit===candidate.complete_shared_python_predicate,"complete shared Python predicate");
need(b.select.includes('original_member_bytes=all(original_member_within_limit(contract,n,rows[n]["identity"]) for n in chosen)'),"select uses original full manifest identity");
need(b.export.includes('need(original_member_within_limit(contract,\n                 name[len("selected/"):] if name.startswith("selected/") else None, identity(raw))'),"export uses same predicate and actual complete identity");
need(b.export.indexOf('stable(output/name,original["identity"])')<b.export.indexOf("original_member_within_limit(")&&b.export.indexOf("same full selected original file and physical identity before export")<b.export.indexOf("original_member_within_limit("),"complete byte/physical check precedes exported exception");
const reduced=JSON.parse(JSON.stringify(c));delete reduced.exact_original_member_size_exception;need(same(reduced,old),"all old contract fields and selectors retained");
need(same(c.limits,old.limits)&&same(c.limits,d.unchanged_limits),"all original limits unchanged");
for(const[k,v]of Object.entries({maximum_original_member_bytes:67108864,maximum_selected_original_bytes:268435456,maximum_selected_file_count:2048,maximum_part_bytes:900000,maximum_original_stream_bytes:1048576,maximum_encoded_characters:33554432,maximum_total_export_bytes:402653184}))need(c.limits[k]===v,"unchanged "+k,v);
need(same(ex.manifest,c.manifest)&&same(c.manifest,d.original_manifest)&&same(c.zip,d.whole_original_ZIP),"same complete original manifest/ZIP");
need(same(ex.basis.complete_selection_diagnostic,U.identity(input.complete_selection_diagnostic)),"complete actual diagnostic basis");
need(d.chosen_files.length===187&&new Set(d.chosen_files.map(x=>x.path)).size===187&&d.chosen_file_count===187,"all187 original selected records");
need(d.chosen_files.reduce((s,x)=>s+x.identity.bytes,0)===195063103&&d.chosen_total_bytes===195063103,"complete actual selected byte extent");
const over=d.chosen_files.filter(x=>x.identity.bytes>67108864);
need(over.length===1&&same(over[0],{path:ex.path,identity:ex.identity}),"single actual oversized original member");
need(ex.path==="application/report.json"&&same(ex.identity,{bytes:68518546,sha256:"b3ec02728fd704450aa56929f8f9abad29aab41e892b83b8eae3bdfdb08cc9cb"}),"exact narrow identity");
need(d.chosen_files.find(x=>x.path==="application/qualification/report.json").identity.bytes===64471487,"qualification remains under original64MiB");
function predicate(contract,path,id){if(id.bytes<=contract.limits.maximum_original_member_bytes)return true;const e=contract.exact_original_member_size_exception;return same(e.manifest,contract.manifest)&&path===e.path&&same(id,e.identity);}
function exportPredicate(contract,path,id){return predicate(contract,path.startsWith("selected/")?path.slice(9):null,id);}
const controls=[];function test(label,path,id,expected,mode="select",contract=c){const actual=mode==="export"?exportPredicate(contract,path,id):predicate(contract,path,id);need(actual===expected,label,{expected,actual});controls.push({label,path,identity:id,mode,expected,actual,manifest:contract.manifest});}
test("exact actual original",ex.path,ex.identity,true);
test("exact selected export","selected/"+ex.path,ex.identity,true,"export");
test("original64MiB equality","ordinary.json",{bytes:67108864,sha256:"0".repeat(64)},true);
test("other file above64MiB","ordinary.json",{bytes:67108865,sha256:"0".repeat(64)},false);
test("wrong path","application/other-report.json",ex.identity,false);
test("selected prefix is not original path","selected/"+ex.path,ex.identity,false);
test("wrong oversized bytes minus1",ex.path,{...ex.identity,bytes:68518545},false);
test("wrong oversized bytes plus1",ex.path,{...ex.identity,bytes:68518547},false);
test("wrong whole SHA",ex.path,{...ex.identity,sha256:"0".repeat(64)},false);
test("extra identity field",ex.path,{...ex.identity,extra:1},false);
test("wrong manifest bytes",ex.path,ex.identity,false,"select",{...c,manifest:{...c.manifest,bytes:c.manifest.bytes+1}});
test("wrong manifest SHA",ex.path,ex.identity,false,"select",{...c,manifest:{...c.manifest,sha256:"0".repeat(64)}});
test("generated report cannot use exception",ex.path,ex.identity,false,"export");
test("nested selected prefix rejected","selected/selected/"+ex.path,ex.identity,false,"export");
test("wrong exported identity","selected/"+ex.path,{...ex.identity,sha256:"0".repeat(64)},false,"export");
need(d.chosen_files.every(x=>predicate(c,x.path,x.identity)&&exportPredicate(c,"selected/"+x.path,x.identity)),"all187 unchanged actual rows agree at select/export");
need(!d.chosen_files.every(x=>x.identity.bytes<=67108864),"old same-population failure preserved");
need(d.chosen_file_count<=c.limits.maximum_selected_file_count&&d.chosen_total_bytes<=c.limits.maximum_selected_original_bytes,"actual original count/total still satisfy unchanged bounds");
const l=JSON.parse(f[ns+"/source-lock.json"]),ol=JSON.parse(o.lock);need(same(Object.keys(l.files),Object.keys(ol.files))&&Object.keys(l.files).length===13,"original13 source lock members");
need(same(Object.keys(l.files).filter(k=>!same(l.files[k],ol.files[k])).sort(),[ns+"/README.md",ns+"/receive.py",ns+"/source-contract.json"].sort()),"only three revised source pins");
for(const[name,key]of[["archive_xz.py","xz"],["original_zip_receiver.py","zip"],["original_download.py","download"]])need(same(l.files[ns+"/"+name],U.identity(o[key])),"whole unchanged "+name);
need(r.includes("CONTRACT_PIN = "+JSON.stringify(U.identity(f[ns+"/source-contract.json"]))),"receiver exact new contract identity");
const w=JSON.parse(f[old.current_workflow]),ow=JSON.parse(o.workflow),s=w.jobs.receive.steps,os=ow.jobs.receive.steps;
need(s.length===6,"six original workflow steps");
for(const i of[0,3,4,5])need(same(s[i],os[i]),"full unchanged workflow step"+i);
const wc=JSON.parse(JSON.stringify(w));wc.jobs.receive.steps[1].run=os[1].run;wc.jobs.receive.steps[2].run=os[2].run;need(same(wc,ow),"workflow only two pin strings change");
const pins=JSON.parse(s[1].run.match(/^expected = (.+)$/m)[1]);need(same(pins,{...l.files,[ns+"/source-lock.json"]:U.identity(f[ns+"/source-lock.json"])}),"all14 workflow source pins");
need(s[2].run.includes("--source-lock-sha256 "+U.identity(f[ns+"/source-lock.json"]).sha256),"CLI exact new lock");
need(s[3].if==="always()"&&s[4].if==="always()"&&s[4].with["if-no-files-found"]==="error"&&b.main===a.main,"whole always failure preservation");
return{schema:"heptatorch.bool25.exact-large-report-source-review.v1",status:"PASS_FINITE_SOURCE_AND_METADATA_PREDICATE_REVIEW_ONLY",checks:checks.length,complete_checks:checks,complete_finite_metadata_controls:controls,control_scope:"Pure hosted JavaScript evaluation tied to the complete seven-line Python predicate; no Python or receiver execution.",actual_diagnostic:U.identity(input.complete_selection_diagnostic),selected_file_count:187,selected_original_bytes:195063103,complete_exception:ex,complete_production:candidate.complete_production_identities,original_failure_reclassified:false,all_original_limits_unchanged:true,Python_executed:false,receiver_executed:false,native_executed:false,Torch_executed:false,original_manifest_decoded_here:false,actual_complete_selected_reports_received:false,qualification:"HOLD",remaining:"Actual receiver must validate whole ZIP/XZ/TAR/all files and satisfy unchanged full-export and encoded budgets."};
}