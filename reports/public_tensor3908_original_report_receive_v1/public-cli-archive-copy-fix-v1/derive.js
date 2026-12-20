function deriveTensor3908PublicCliCopyRepair(input,U) {
 "use strict";const checks=[],edits=[],before=input.complete_before_files,files={};
 function need(ok,message){checks.push({check:message,passed:!!ok});if(!ok)throw Error("Tensor3908 copy repair: "+message);}
 function eq(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&eq(a[k],b[k]));}
 function id(raw,p,label){need(eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),label);}
 function edit(name,oldText,newText,expected=1){
  let text=files[name],from=0,count=0;
  while(true){const at=text.indexOf(oldText,from);if(at<0)break;edits.push({file:name,at,before:oldText,after:newText});text=text.slice(0,at)+newText+text.slice(at+oldText.length);from=at+newText.length;count++;}
  need(count===expected,"exact edit population "+name+" #"+edits.length);files[name]=text;
 }
 function block(name,raw,pin){return {name,raw,identity:U.identity(raw),original:pin};}
 for(const[name,row]of Object.entries(before)){id(row.raw,row.origin,"entire immutable before image "+name);files[name]=row.raw;}
 need(Object.keys(files).length===16,"fourteen original locked inputs plus lock and original five-step workflow");
 const lock=JSON.parse(files["source-lock.json"]),oldContract=JSON.parse(files["contract.json"]),workflowName=".github/workflows/hia-public-tensor3908-original-report-receive.yml";
 need(Object.keys(lock.files).length===14,"exact fourteen original locked source names");
 for(const[name,pin]of Object.entries(lock.files))id(files[name],pin,"all original source-lock entries "+name);
 for(const k of ["complete_manifest_review","complete_metadata_join","original_receiver_jobs"])id(input[k].raw,input[k].origin,"complete actual evidence "+k);
 const m=JSON.parse(input.complete_manifest_review.raw),join=JSON.parse(input.complete_metadata_join.raw),jobs=JSON.parse(input.original_receiver_jobs.raw);
 need(m.status==="PASS_COMPLETE_SAVED_MANIFEST_READ_ONLY_ORIGINAL_RECEIVER_FAIL_RETAINED"&&m.manifest_members===44386&&m.physical_payload_bytes===4159221547,"full original manifest source fact");
 need(join.status==="PASS_COMPLETE_ELEVEN_ORIGINAL_METADATA_FILES_ONLY"&&join.distinct_original_files===11&&join.receiver_original_conclusion==="failure","full actual metadata receipt, original CI still failure");
 need(jobs.jobs.length===1&&jobs.jobs[0].id===156003245557&&jobs.jobs[0].conclusion==="failure"&&jobs.jobs[0].steps.find(s=>s.number===4).conclusion==="failure","exact original receiver failure retained");
 const oldPath="runner-temp/hia-public-tensor-main3908-native/public-cli.json",newPath="runner-temp/hia-public-tensor-main3908-native-launcher/public-cli.json",p=input.complete_copy_provenance;
 need(m.complete_missing_required.length===1&&m.complete_missing_required[0].path===oldPath&&m.public_cli_original_required_row===null,"one exact absent original required path");
 need(m.public_cli_existing_byte_copy_row.path===newPath&&m.public_cli_existing_byte_copy_row.size===563079&&m.public_cli_existing_byte_copy_row.sha256==="8b65e1792931de4c6d1a0bf3c35dd78a02f04df92fc07401d61539ece6f4215d","exact original copied report");
 need(m.selected_count===158&&m.selected_bytes===33880354&&m.selected_oversized.length===0,"all complete selected files retain the original byte gates");
 need(eq(p.complete_selected_identities,m.complete_selected_rows.map(r=>({path:r.path,bytes:r.size,sha256:r.sha256})))&&p.selected_population===158&&p.selected_bytes===33880354,"complete158 original identities without omitted original journals");
 need(eq(p.original_manifest,m.original_manifest)&&eq(p.complete_original_requested_inputs,m.complete_requested_inputs)&&eq(p.complete_original_missing_inputs,m.complete_missing_inputs),"entire original manifest identity and inclusion facts");
 need(eq(p.original_workflow,U.identity(files["original-current-workflow.yml"]))&&p.complete_original_copy_source===m.complete_original_copy_source,"complete original copy-writer workflow bound");
 const sourceBlocks=[p.complete_original_copy_source,...p.complete_source_root_bindings];
 need(sourceBlocks.length===4&&sourceBlocks.every(b=>b.length>0&&files["original-current-workflow.yml"].split(b).length===2),"four unique whole original source blocks");
 const cap=oldContract.limits;
 need(cap.maximum_selected_member_bytes===16777216&&cap.maximum_selected_total_bytes===67108864&&cap.maximum_encoded_characters===4194304&&cap.raw_part_bytes===675000&&cap.maximum_stream_bytes===1048576&&cap.chunk_characters===16384,"all exact original byte/protocol limits");
 need(oldContract.required_members.length===16&&new Set(oldContract.required_members).size===16&&oldContract.required_members.filter(x=>x===oldPath).length===1,"all sixteen complete original requirements");
 need(U.identity(input.complete_added_python_functions).sha256==="9db336149c78bd0902957f83f0d863f9b3cf81e784cf14cc5d9f6b028bcab24c","complete narrowly scoped Python bindings");
 edit("receive.py","\ndef select_original_members(contract, members):\n","\n"+input.complete_added_python_functions+"def select_original_members(contract, members):\n");
 edit("receive.py",'        "runner-temp/hia-public-tensor-main3908-native/public-cli.json"],','        "runner-temp/hia-public-tensor-main3908-native-launcher/public-cli.json"],');
 edit("receive.py","    selected = select_original_members(contract, members)\n","    selected = select_original_members(contract, members)\n    bind_public_cli_copy_manifest(contract, manifest_raw, manifest, members, selected)\n");
 edit("receive.py",'    final_zip = R.stable_digest(path, contract["zip"], physical)\n','    copy_binding = bind_public_cli_copy_payload(R, D, contract, destinations)\n    final_zip = R.stable_digest(path, contract["zip"], physical)\n');
 edit("receive.py",'        complete_actual_source_manifest_bindings=contract["source_pins"],\n','        complete_actual_source_manifest_bindings=contract["source_pins"],\n        complete_original_public_cli_copy_binding=copy_binding,\n');
 edit("receive.py",'    contract = D.parse_json(raw["contract.json"])\n','    contract = D.parse_json(raw["contract.json"])\n    bind_public_cli_copy_source(contract, raw)\n');
 edit("contract.json",JSON.stringify(oldPath),JSON.stringify(newPath),2);
 const parsed=JSON.parse(files["contract.json"]);parsed.original_public_cli_copy=p;
 const newContract=JSON.stringify(parsed,null,2)+"\n",oldTail='  "global_coverage_counts_changed": false\n}\n';
 const suffix='  "global_coverage_counts_changed": false,\n'+JSON.stringify({original_public_cli_copy:p},null,2).slice(2,-2)+'\n}\n';
 edit("contract.json",oldTail,suffix);
 need(files["contract.json"]===newContract,"only two original JSON paths plus one explicit source/manifest proof");
 edit("README.md","The original dtype qualification and native/public-cli.json are also selected.","The original dtype qualification and the archived native-launcher/public-cli.json byte copy are also required and selected. The logical native/public-cli.json report requirement remains intact.");
 edit("README.md","Selected counts, total bytes and actual encoded size remain null until the fixed original manifest is actually read.","The complete original manifest has now been received and checked: all158 selected files total33,880,354 bytes, and every selected member is within16MiB. These are fixed manifest facts; the actual selected payload and its encoded total remain unreceived and unknown. The original top-level pending fields remain null.");
 const extra="\n## Original failed path and exact archived byte copy\n\nThe first receiver run50558465958 failed before selected-file extraction because its required native/public-cli.json path was outside the original archive includes. That original failure and all before images remain retained. The original workflow read the complete native report with read_bytes(), wrote the same bytes under native-launcher/public-cli.json with write_bytes(), recorded their complete identity in invocation.json, and archived the entire launcher directory.\n\nThe corrected receiver pins that original workflow, the complete16,446,169-byte manifest, all original requested/missing include records, the exact563,079-byte copied report (SHA2568b65e1792931de4c6d1a0bf3c35dd78a02f04df92fc07401d61539ece6f4215d), its original invocation identity, and all158 original selected file identities. It retains all sixteen required logical reports and verifies the extracted copy against the original invocation. It neither invents the missing archive path nor substitutes a regenerated report.\n\nThe five original disk controls and seven refusals are unchanged. All original archive, transport,512MiB address-space,16MiB member,64MiB total and4MiB encoded checks remain in force. This repair has SOURCE evidence only until its actual workflow runs. A future encoded-budget refusal remains a failure and retains all evidence.\n";
 files["README.md"]=files["README.md"]+extra;edits.push({file:"README.md",at:files["README.md"].length-extra.length,before:"",after:extra});
 // Exact original lock names, schema and code are preserved; only changed file identities cascade.
 for(const name of ["receive.py","contract.json","README.md"]){
  const oldBlock='    '+JSON.stringify(name)+': '+JSON.stringify(lock.files[name],null,2).replace(/\n/g,"\n    ");
  const newBlock='    '+JSON.stringify(name)+': '+JSON.stringify(U.identity(files[name]),null,2).replace(/\n/g,"\n    ");
  edit("source-lock.json",oldBlock,newBlock);
 }
 const newLock=JSON.parse(files["source-lock.json"]);need(newLock.schema===lock.schema&&eq(Object.keys(newLock.files),Object.keys(lock.files)),"original source-lock schema and all fourteen names unchanged");
 for(const[name,pin]of Object.entries(newLock.files))id(files[name],pin,"every complete repaired source-lock edge "+name);
 const oldLockSHA=U.identity(before["source-lock.json"].raw).sha256,newLockSHA=U.identity(files["source-lock.json"]).sha256;
 const oldWF=JSON.parse(before[workflowName].raw),lockOccurrences=files[workflowName].split(oldLockSHA).length-1;
 need(lockOccurrences===6,"six exact workflow lock/source/CLI SHA edges");
 edit(workflowName,oldLockSHA,newLockSHA,6);
 const newWF=JSON.parse(files[workflowName]);
 need(eq(JSON.parse(files[workflowName].split(newLockSHA).join(oldLockSHA)),oldWF),"entire original five-step workflow except exact lock SHA cascade");
 need(Object.values(newWF.jobs).length===1&&Object.values(newWF.jobs)[0].steps.length===5,"exact original five-step workflow remains");
 const changed=Object.keys(files).filter(k=>files[k]!==before[k].raw);
 need(eq(changed.slice().sort(),["receive.py","contract.json","README.md","source-lock.json",workflowName].sort()),"only five intended production files changed");
 const c=JSON.parse(files["contract.json"]);
 const inverseContract=JSON.parse(files["contract.json"]);delete inverseContract.original_public_cli_copy;
 inverseContract.selected_exact_paths=inverseContract.selected_exact_paths.map(x=>x===newPath?oldPath:x);
 inverseContract.required_members=inverseContract.required_members.map(x=>x===newPath?oldPath:x);
 need(eq(inverseContract,oldContract),"every other original contract field and limit unchanged");
 need(c.required_members.length===16&&new Set(c.required_members).size===16&&c.required_members.every((x,i)=>x===(oldContract.required_members[i]===oldPath?newPath:oldContract.required_members[i])),"all sixteen original requirements retained in original order");
 const paths=new Set(m.complete_selected_rows.map(r=>r.path));
 need(c.required_members.every(x=>paths.has(x))&&c.selected_exact_paths.every(x=>paths.has(x)),"all sixteen required paths now belong to the complete original158 selection");
 const originalSelected=m.complete_selected_rows.filter(r=>oldContract.selected_prefixes.some(x=>r.path.startsWith(x))||oldContract.selected_exact_paths.includes(r.path));
 const repairedSelected=m.complete_selected_rows.filter(r=>c.selected_prefixes.some(x=>r.path.startsWith(x))||c.selected_exact_paths.includes(r.path));
 need(eq(originalSelected,repairedSelected)&&repairedSelected.length===158,"unchanged full158 selection, no original file added or dropped");
 const copyRow=m.complete_selected_rows.find(r=>r.path===newPath),invocationRow=m.complete_existing_original_carriers.find(r=>r.path===p.captured_invocation_path);
 need(eq(p.complete_copy_identity,{bytes:copyRow.size,sha256:copyRow.sha256})&&eq(p.complete_invocation_identity,{bytes:invocationRow.size,sha256:invocationRow.sha256}),"both full original carrier identities");
 for(const name of ["disk_zip.py","check.py","original_controller.py","original_download.py","original_zip.py","original-current-workflow.yml","original-run.json","original-jobs.json","original-artifacts.json","original-archive-summary.json","original-frontend-contract.json"])
  need(files[name]===before[name].raw,"entire unchanged original source "+name);
 const inverse={...files};for(const e of edits.slice().reverse()){need(inverse[e.file].slice(e.at,e.at+e.after.length)===e.after,"exact backward edit "+e.file+"@"+e.at);inverse[e.file]=inverse[e.file].slice(0,e.at)+e.before+inverse[e.file].slice(e.at+e.after.length);}
 for(const name of Object.keys(before))need(inverse[name]===before[name].raw,"complete whole-file inverse "+name);
 return {schema:"heptatorch.tensor3908.original-public-cli-copy-repair.complete-result.v1",status:"PASS_COMPLETE_SOURCE_AND_EXACT_INVERSES_ONLY",complete_before_files:before,
 complete_after_files:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,{raw,identity:U.identity(raw),production_path:name.startsWith(".github/")?name:input.namespace+"/"+name}])),
 complete_coordinate_edits:edits,complete_changed_files:changed,complete_unchanged_files:Object.keys(files).filter(x=>!changed.includes(x)),
 source_lock_old:U.identity(before["source-lock.json"].raw),source_lock_new:U.identity(files["source-lock.json"]),workflow_lock_edges:lockOccurrences,
 complete_verified_manifest_selection:p.complete_selected_identities,required_count:16,selected_count:158,selected_bytes:33880354,
 original_limit_contract:oldContract.limits,original_memory_limits:oldContract.memory_limits,complete_checks:checks,checks:checks.length,
 original_failure_reclassified:false,Python_executed:false,original_archive_downloaded:false,selected_payload_received:false,encoded_selected_size:null,native_or_Torch_executed:false,refs_written:false};
}
