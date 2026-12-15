function reviewSavedControlsV395(data,H){
 const need=(v,m)=>{if(!v)throw Error(m);};
 const pin=(text,w,label)=>{const b=H.utf8(text);need(b.length===w.bytes&&H.sha256(b)===w.sha256&&(!w.git_blob_sha1||H.gitBlob(b)===w.git_blob_sha1),label);};
 const inverse=(before,after,edits,oldKey,newKey,label)=>{let f=before;for(const e of edits){need(f.split(e[oldKey]).length===2,label+" forward unique");f=f.replace(e[oldKey],e[newKey]);}need(f===after,label+" complete forward");let z=after;for(const e of [...edits].reverse()){need(z.split(e[newKey]).length===2,label+" reverse unique");z=z.replace(e[newKey],e[oldKey]);}need(z===before,label+" complete reverse");};
 const {review:r,first,tail,source,tailSource,pure,reportText,terminal,aggregate,baseNodes:nodes,inverse:inv}=data;
 pin(aggregate,data.master.source_candidate,"whole2090");const bodies=new Map();
 for(const match of aggregate.matchAll(/^fn\s+([A-Za-z0-9_]+)[^\n]*\n[\s\S]*?^end(?=\n|$)/gm)){need(!bodies.has(match[1]),"unique function");bodies.set(match[1],match[0]);}
 need(bodies.size===2090,"all2090 bodies");
 for(const [name,body]of Object.entries(inv.source_functions))need(bodies.get(name)===body,"exact HIA cause "+name);
 need(inv.before===source.files["controls.py"]&&inv.after===tailSource.files["controls.py"].text,"original controller before/after");
 pin(inv.before,inv.before_pin,"original controller");pin(inv.after,inv.after_pin,"AD tail controller");
 inverse(inv.before,inv.after,inv.edits,"old","new","six AD harness edits");
 const planBody=text=>text.slice(text.indexOf("def plans("),text.indexOf("def legacy_audit("));
 need(planBody(inv.before)===planBody(inv.after),"whole original19 planner unchanged");
 for(const name of ["run-supervised.py","original-process.py"])need(source.files[name]===tailSource.files[name].text,"unchanged control helper "+name);
 pin(r.parent_pure.text,r.parent_pure.pin,"whole original pure36");
 need(r.parent_pure.text.includes(r.unchanged_helpers)&&r.files["replay_controls19.py"].includes(r.unchanged_helpers),"all three original replay helpers");
 inverse(r.source_draft_corrections.before,r.source_draft_corrections.after,r.source_draft_corrections.edits,"before","after","four pure draft edits");
 need(r.source_draft_corrections.after===r.files["replay_controls19.py"],"whole final pure source");
 for(const [name,text]of Object.entries(r.files))pin(text,r.actual_leaves[name].pin,"whole pure source "+name);
 need(pure.original_report_text===reportText&&terminal.report_text===reportText,"actual report exact original text twice");
 need(terminal.exit_code===0&&pure.all_original_SDKs.terminal.exit_code===0&&terminal.stderr===""&&terminal.stderr_EOF===true&&terminal.stdout_EOF===true,"actual pure terminal0/EOF");
 need(terminal.native_executed===false&&terminal.Torch_executed===false,"actual replay only");
 const report=H.losslessJson(reportText),stdout=JSON.parse(terminal.stdout);
 need(report.status==="PASS_SPLIT_NATIVE_RECORD_REPLAY_ONLY"&&report.original19_native_status==="FAILED"&&stdout.status===report.status,"no replacement of original failed19");
 need(JSON.stringify(stdout.counts)===JSON.stringify(report.counts),"complete actual stdout counts");
 const frozen=JSON.parse(r.files["replay_controls19.py"].match(/^FROZEN_FILES=(.+)$/m)[1]);
 const manifestRows=[],bindings=[];let files=0,totalBytes=0;
 for(const [name,actual,expectedExit,completed]of [["first",first,1,13],["tail",tail,0,6]]){
  const c=r.original_captures[name];need(c.manifest_text===actual.files["complete-manifest.json"]&&c.archive_base64===actual.archive.base64,"same original archive/manifest "+name);
  const m=H.losslessJson(c.manifest_text),zip=H.b64decode(c.archive_base64);
  need(zip.length===m.archive.bytes&&H.sha256(zip)===m.archive.sha256&&H.gitBlob(zip)===m.archive.git_blob_sha1,"entire compressed archive "+name);
  const p=JSON.parse(actual.files["process/runner.json"]),q=JSON.parse(actual.files["native/report.json"]);
  need(p.exit_code===expectedExit&&actual.original_sdk.terminal.exit_code===expectedExit&&q.completed===completed,"original native terminal "+name);
  need(p.started===true&&p.forced_cleanup===false&&p.stderr_EOF===true&&p.stdout_EOF===true,"full original bounded process "+name);
  need(p.stdout_bytes===H.utf8(actual.files["process/runner.stdout"]).length&&p.stdout_sha256===H.sha256(H.utf8(actual.files["process/runner.stdout"]))&&actual.files["process/runner.stderr"]==="","complete original stdout/stderr "+name);
  const prefix="/tmp/heptatorch_scope_saved219_controls_pure_v1/restored/"+name+"/";
  let count=0,bytes=0;for(const [path,w]of Object.entries(m.members)){
   const observed=report.complete_inputs[prefix+path];need(observed&&observed.bytes===w.bytes&&observed.sha256===w.sha256,"every restored original body "+name+"/"+path);
   need(observed.physical_metadata.length===7&&observed.physical_metadata[6]===1&&(observed.physical_metadata[3]&511)===w.mode,"actual restored regular mode "+name+"/"+path);
   count++;bytes+=w.bytes;
  }
  need(count===m.files&&bytes===m.bytes,"whole member census "+name);files+=count;totalBytes+=bytes;
  const manifestObserved=report.complete_inputs["/tmp/heptatorch_scope_saved219_controls_pure_v1/input/"+name+"-manifest.json"];
  need(manifestObserved.bytes===H.utf8(c.manifest_text).length&&manifestObserved.sha256===H.sha256(H.utf8(c.manifest_text)),"actual manifest input "+name);
  for(const [path,w]of Object.entries(frozen)){
   const member=m.members["fixed36-execution-source/"+path];need(member.bytes===w.bytes&&member.sha256===w.sha256,"fixed36 source "+path);
   if(name==="first"){const current="tests/typed_saved219_v1/native36/"+path,slash=current.lastIndexOf("/"),entry=nodes[current.slice(0,slash)]?.tree.find(x=>x.path===current.slice(slash+1));need(entry?.type==="blob"&&entry.sha===member.git_blob_sha1&&entry.size===member.bytes,"current whole tree binding "+path);bindings.push({path:current,bytes:member.bytes,sha256:member.sha256,git_blob_sha1:member.git_blob_sha1});}
  }
  manifestRows.push({group:name,files:count,bytes,compressed_bytes:zip.length,compressed_sha256:H.sha256(zip),original_exit:expectedExit,completed});
 }
 need(files===297&&totalBytes===2182982&&Object.keys(report.complete_inputs).length===299,"all297 originals plus2 manifests");
 need(report.counts.cases===19&&report.counts.frames===150&&report.counts.owners===472&&report.counts.decoded_owner_bytes===65009232,"complete split replay counts");
 need(report.original_failed_prefix.frames===3&&report.original_failed_prefix.owners===8&&report.original_failed_prefix.actual_status===9&&report.original_failed_prefix.expected_status===7&&report.original_failed_prefix.after_refusal_Owner_capture_present===false&&report.original_failed_prefix.successful_child_terminal_present===false,"retained failed14 prefix");
 const plans=JSON.parse(first.files["native/plans.json"]),tailPlans=JSON.parse(tail.files["native/plans.json"]);
 need(plans.length===19&&tailPlans.length===6&&JSON.stringify(plans.slice(13))===JSON.stringify(tailPlans),"original exact six tail recipes");
 const restore=pure.all_original_SDKs.archive_restore;need(restore.exit_code===0&&JSON.parse(restore.output).status==="PASS_ALL_ORIGINAL_MEMBERS","actual whole restore0");
 return {schema:"heptatorch.root-saved219-controls-source-and-original-custody.v395",head:data.head,tree:data.tree,whole_candidate:data.master.source_candidate,whole_HIA_functions:bodies.size,cause_HIA_bodies:Object.keys(inv.source_functions),whole_harness_forward_inverse_edits:inv.edits.length,whole_pure_forward_inverse_edits:r.source_draft_corrections.edits.length,unchanged_helpers:3,original_fixed36_current_bindings:bindings,complete_original_archives:manifestRows,actual_replayed_input_files:299,original_pure_exit_code:0,original_restorer_exit_code:0,original_pure_report:data.master.pure.report,original_split_counts:report.counts,original19_remains:"FAILED",failed14_preserved:true,original_completed13_not_rerun:true,independent_tail6:6,root_whole_compressed_bytes_checked:true,root_new_Python_receiver_executed:false,root_new_native_executed:false,root_new_Torch_executed:false,full_SavedVariable_closed:false};
}
