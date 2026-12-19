function generateBool25ExactLargeReport(input,U){
"use strict";
const need=(ok,label)=>{if(!ok)throw Error(label);},normalize=x=>Array.isArray(x)?x.map(normalize):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,normalize(x[k])])):x,same=(a,b)=>JSON.stringify(normalize(a))===JSON.stringify(normalize(b));
const o=input.complete_originals,ns="tools/bool25_application_archive_receive_v1";
const expected={receive:{bytes:31696,sha256:"bc10fc8ba61a71c7edffed8b1b83c77eaa5903c6b12156cd13d46d0ab587de9e"},contract:{bytes:20414,sha256:"85ebdedb3618477ed330515e8db2a3268a17e68d4572c7efba4a49e266bbb5c3"},lock:{bytes:2506,sha256:"92d21acdea8d0888bcc2f4149c5217b442791b696a8333d75792015c05cd13c7"},workflow:{bytes:8121,sha256:"a10bbf50d976b85a1bc539f7a3c62e487b8e9c29e5059f3778a24d0fb9f03225"},readme:{bytes:4512,sha256:"d8940e3c8982f4dce431e56794111621cdd0ffe1b7e7cf0812dde4c2281cdc5b"},xz:{bytes:15557,sha256:"a01a2a5c90187e941bb2bc65d4d0eb7b3b1c7a3f38e27ade7a6e476f977eb331"},zip:{bytes:37225,sha256:"8aa9b145e77f22bb600886982cdedb6c8023765df0b181a3bc4b49c60404e8c2"},download:{bytes:51045,sha256:"b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"}};
for(const[k,p]of Object.entries(expected))need(same(U.identity(o[k]),p),"whole fixed original "+k);
const diagnosticPin={bytes:45800,sha256:"ea3ebe4de6281c0f228be5a6c05a26b25e65231b18296c4226f766783c79171f"};
need(same(U.identity(input.complete_selection_diagnostic),diagnosticPin),"complete actual selection diagnostic");
const d=JSON.parse(input.complete_selection_diagnostic),c=JSON.parse(o.contract),oldLock=JSON.parse(o.lock),w=JSON.parse(o.workflow);
need(same(d.original_manifest,c.manifest)&&same(d.whole_original_ZIP,c.zip)&&same(d.unchanged_limits,c.limits),"actual complete original identities and unchanged limits");
need(d.chosen_files.length===187&&new Set(d.chosen_files.map(x=>x.path)).size===187&&d.chosen_file_count===187,"complete187 unique selected records");
need(d.chosen_files.reduce((n,r)=>n+r.identity.bytes,0)===195063103&&d.chosen_total_bytes===195063103,"complete selected original bytes");
const oversized=d.chosen_files.filter(r=>r.identity.bytes>c.limits.maximum_original_member_bytes);
need(oversized.length===1&&oversized[0].path==="application/report.json"&&same(oversized[0].identity,{bytes:68518546,sha256:"b3ec02728fd704450aa56929f8f9abad29aab41e892b83b8eae3bdfdb08cc9cb"}),"only exact actual application report exceeds64MiB");
need(same(d.failed_bounds,["original_member_bytes"])&&d.complete_bounds.selected_file_count===true&&d.complete_bounds.selected_original_bytes===true&&d.complete_bounds.original_member_bytes===false,"preserved actual original failure");
const exception={path:oversized[0].path,identity:oversized[0].identity,manifest:c.manifest,basis:{complete_selection_diagnostic:diagnosticPin,selected_file_count:187,selected_original_bytes:195063103}};
function derive(name,original,edits){
 let current=original;const ledger=[];
 for(const e of edits){need(typeof e.before==="string"&&e.before.length>0&&current.split(e.before).length===2,name+" unique before "+e.label);const start=current.indexOf(e.before),prior=current;
 current=current.slice(0,start)+e.after+current.slice(start+e.before.length);
 need(current.split(e.after).length===2,name+" unique inverse "+e.label);
 need(current.replace(e.after,e.before)===prior&&current.slice(0,start)+e.before+current.slice(start+e.after.length)===prior,name+" global and coordinate inverse "+e.label);
 ledger.push({label:e.label,start,end:start+e.before.length,candidate_end:start+e.after.length,before:e.before,after:e.after,before_whole:U.identity(prior),after_whole:U.identity(current)});
 }
 let reverse=current;for(const e of [...ledger].reverse()){need(reverse.slice(e.start,e.candidate_end)===e.after,"exact inverse coordinate");reverse=reverse.slice(0,e.start)+e.before+reverse.slice(e.candidate_end);}
 need(reverse===original,name+" full inverse");
 return{name,original_identity:U.identity(original),candidate_identity:U.identity(current),complete_original:original,complete_candidate:current,complete_edits:ledger,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true};
}
const exceptionText=JSON.stringify({exact_original_member_size_exception:exception},null,2).slice(2,-2)+",\n";
const contract=derive("source-contract.json",o.contract,[{label:"one exact actual manifest/path/whole-identity exception outside unchanged limits",before:'  "limits_scope": ',after:exceptionText+'  "limits_scope": '}]);
const helper=[
"def original_member_within_limit(contract, name, actual):",
"    if actual[\"bytes\"] <= contract[\"limits\"][\"maximum_original_member_bytes\"]:",
"        return True",
"    exception = contract[\"exact_original_member_size_exception\"]",
"    return (exception[\"manifest\"] == contract[\"manifest\"]",
"            and name == exception[\"path\"]",
"            and actual == exception[\"identity\"])",
"",
""
].join("\n");
const receive=derive("receive.py",o.receive,[
{label:"bind entire revised exact source contract",before:"CONTRACT_PIN = "+JSON.stringify(expected.contract),after:"CONTRACT_PIN = "+JSON.stringify(contract.candidate_identity)},
{label:"one shared exact original report predicate",before:"def select(contract, rows, D, output):",after:helper+"def select(contract, rows, D, output):"},
{label:"selection preserves all other bounds and uses original manifest path and identity",before:'original_member_bytes=all(rows[n]["identity"]["bytes"]<=limits["maximum_original_member_bytes"] for n in chosen)',after:'original_member_bytes=all(original_member_within_limit(contract,n,rows[n]["identity"]) for n in chosen)'},
{label:"export applies same predicate only to stable selected original full bytes",before:'        need(len(raw)<=limits["maximum_original_member_bytes"],"whole report size bound without field removal")',after:'        need(original_member_within_limit(contract,\n                 name[len("selected/"):] if name.startswith("selected/") else None, identity(raw)),\n             "whole report size bound or exact original manifest/path/identity exception without field removal")'}
]);
const addition="\n## Exact original application report size exception\n\nThe complete selected-file diagnostic has now been received: 187 original files total 195063103 bytes. Only `application/report.json` exceeds the original 67108864-byte per-file bound. It is exactly 68518546 bytes with SHA-256 `b3ec02728fd704450aa56929f8f9abad29aab41e892b83b8eae3bdfdb08cc9cb`, in the fixed complete 30113850-byte manifest with SHA-256 `9c71821df023a9f76daf4638f30a1a58978a39843c11537ef755dff9908a9e6c`.\n\nThe new contract records that single complete identity outside the unchanged limits object. Selection and export call the same predicate. Selection checks the original manifest row; export checks the actual complete persisted bytes and their unchanged physical identity before applying the exception. Only a selected original file can use the exception; a locally generated report cannot. A different path, oversized byte extent, full hash or manifest identity does not receive the exception. The full manifest, original selection, all TAR members, ZIP/XZ readers and every other size/count/transport bound remain unchanged. The earlier selection refusal is preserved. This source preparation does not establish actual complete report receipt; the new receiving execution must still pass every original check and transport bound.\n";
const readme=derive("README.md",o.readme,[{label:"append exact actual evidence and narrow pending-receipt scope",before:o.readme,after:o.readme+addition}]);
const newLock=JSON.parse(o.lock);
newLock.files[ns+"/receive.py"]=receive.candidate_identity;newLock.files[ns+"/source-contract.json"]=contract.candidate_identity;newLock.files[ns+"/README.md"]=readme.candidate_identity;
const lockCandidate=JSON.stringify(newLock,null,2)+"\n";const lock=derive("source-lock.json",o.lock,[{label:"only three changed original whole source pins",before:o.lock,after:lockCandidate}]);
const oldExpected=Object.assign({},oldLock.files,{[ns+"/source-lock.json"]:expected.lock}),newExpected=Object.assign({},newLock.files,{[ns+"/source-lock.json"]:lock.candidate_identity});
const beforePinLine="expected = "+JSON.stringify(oldExpected),afterPinLine="expected = "+JSON.stringify(newExpected);
need(w.jobs.receive.steps[1].run.split(beforePinLine).length===2,"whole original14-file workflow pin map");
const verifyScript=w.jobs.receive.steps[1].run.replace(beforePinLine,afterPinLine),oldRun=w.jobs.receive.steps[2].run;
need(oldRun.split(expected.lock.sha256).length===2,"one original CLI source-lock pin");const newRun=oldRun.replace(expected.lock.sha256,lock.candidate_identity.sha256);
const workflow=derive("workflow.yml",o.workflow,[
{label:"whole expected map updates only receiver/contract/README/lock identities",before:JSON.stringify(w.jobs.receive.steps[1].run),after:JSON.stringify(verifyScript)},
{label:"exact revised source lock in unchanged receiving CLI",before:JSON.stringify(oldRun),after:JSON.stringify(newRun)}
]);
const derivations={receive,contract,readme,lock,workflow};
const files={[ns+"/receive.py"]:receive.complete_candidate,[ns+"/source-contract.json"]:contract.complete_candidate,[ns+"/README.md"]:readme.complete_candidate,[ns+"/source-lock.json"]:lock.complete_candidate,[c.current_workflow]:workflow.complete_candidate};
const copied=JSON.parse(contract.complete_candidate);delete copied.exact_original_member_size_exception;need(same(copied,c),"all original contract fields preserved");
need(same(JSON.parse(contract.complete_candidate).limits,c.limits),"all12 original limits unchanged");
return{schema:"heptatorch.bool25.exact-large-report-source-preparation.v1",status:"SOURCE_PREPARED_NOT_EXECUTED",complete_original_input_identities:expected,complete_actual_selection_diagnostic_identity:diagnosticPin,complete_exact_exception:exception,complete_production_files:files,complete_production_identities:Object.fromEntries(Object.entries(files).map(([k,v])=>[k,U.identity(v)])),complete_derivations:derivations,complete_shared_python_predicate:helper,all_original_limits_unchanged:true,all_original_required_and_additional_selection_unchanged:true,original_XZ_ZIP_download_sources_unchanged:true,original_failure_preserved:true,Python_executed:false,receiver_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}