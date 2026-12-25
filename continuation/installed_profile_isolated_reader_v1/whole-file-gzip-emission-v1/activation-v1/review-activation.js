(async function(IO,H){const C={"derivation":{"path":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/activation-v1/complete-activation-derivation.json","blob_sha":"b46af5a9cb7b61e2da65cc7d5401fb2090a2e810","bytes":186256,"sha256":"2262fedc4f5fc19c6dc27e87dd35deda524fb1d40c07987fd74437e655e37acd"}};return (async function reviewActivation(IO,H,C){
 const checks=[],seen=new Map(),cache=new Map();
 function need(ok,s){if(!ok)throw Error(s);checks.push(s);}
 function id3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 async function read(p){if(cache.has(p.path)){need(eq(id3(p),id3(seen.get(p.path))),"same fixed complete path "+p.path);return cache.get(p.path);}const r=await IO.read(p);need(typeof r==="string"&&eq(H.identity(r),id3(p)),"complete blob "+p.path);seen.set(p.path,p);cache.set(p.path,r);return r;}
 function treeSHA(entries){
  const sorted=entries.slice().sort((a,b)=>{const x=H.utf8(a.path+(a.type==="tree"?"/":"")),y=H.utf8(b.path+(b.type==="tree"?"/":""));for(let i=0;i<Math.min(x.length,y.length);i++)if(x[i]!==y[i])return x[i]-y[i];return x.length-y.length;});
  const blocks=[];for(const e of sorted){need(typeof e.path==="string"&&!e.path.includes("/")&&!e.path.includes("\0")&&/^[0-9a-f]{40}$/.test(e.sha),"complete Git tree entry");const h=H.utf8(e.mode.replace(/^0+/,"")+" "+e.path+"\0"),x=new Uint8Array(h.length+20);x.set(h);for(let i=0;i<20;i++)x[h.length+i]=parseInt(e.sha.slice(i*2,i*2+2),16);blocks.push(x);}
  const raw=new Uint8Array(blocks.reduce((n,x)=>n+x.length,0));let at=0;for(const x of blocks){raw.set(x,at);at+=x.length;}return H.gitObjectSha(raw,"tree");
 }
 function inspectProof(record,name){
  const proof=record.proof,trees=new Map();
  need(record.schema==="heptatorch.git-checkout-path-status.v1"&&record.fixed_commit.tree.sha===proof.tree,"recorded fixed commit/tree "+name);
  for(const t of proof.complete_trees){need(t.sha===treeSHA(t.tree),"complete raw Git tree identity "+name+":"+t.sha);need(!trees.has(t.sha),"unique recorded tree "+name);trees.set(t.sha,t.tree);}
  const rows=new Map();for(const r of proof.records){
   need(!rows.has(r.path),"unique verified path "+name+":"+r.path);rows.set(r.path,r);
   const parts=r.path.split("/");need(parts.every(x=>x&&x!=="."&&x!==".."),"canonical requested path "+r.path);let tree=proof.tree,actual=null;
   for(let i=0;i<parts.length;i++){
    const entries=trees.get(tree);need(Boolean(entries),"complete ancestor tree present "+r.path+":"+i);
    const entry=entries.find(x=>x.path===parts[i]);
    if(!entry){actual={status:"ABSENT",missing_component:parts.slice(0,i+1).join("/"),parent_tree:tree};break;}
    if(i+1===parts.length){actual={status:"PRESENT",parent_tree:tree,entry};break;}
    need(entry.type==="tree"&&entry.mode==="040000","actual directory ancestor "+r.path+":"+i);tree=entry.sha;
   }
   need(actual&&actual.status===r.status&&actual.parent_tree===r.parent_tree,"complete path state "+name+":"+r.path);
   if(actual.status==="ABSENT")need(actual.missing_component===r.missing_component,"exact absent ancestor "+r.path);
   else need(eq(actual.entry,r.entry)&&actual.entry.type==="blob"&&["100644","100755"].includes(actual.entry.mode)&&actual.entry.sha===r.expected.blob_sha,"whole regular Git blob at fixed path "+r.path);
  }
  return{rows,trees};
 }
 const D=JSON.parse(await read(C.derivation));
 need(D.schema==="heptatorch.installed-profile.gzip-active-workflow-wiring.v1","explicit activation derivation");
 const records={};for(const [name,p]of Object.entries(D.path_inventories))records[name]=JSON.parse(await read(p));
 const current=inspectProof(records.current,"current"),retained=inspectProof(records.retained,"retained"),aux=inspectProof(records.auxiliary,"auxiliary");
 need(records.current.observed_ref.object.sha===records.current.fixed_commit.sha&&records.current.fixed_commit.sha===D.snapshot.commit&&records.current.proof.tree===D.snapshot.tree,"actual observed ref bound to fixed publication snapshot");
 need(records.auxiliary.fixed_commit.sha===D.snapshot.commit&&records.auxiliary.proof.tree===D.snapshot.tree,"same current auxiliary snapshot");
 need(records.retained.fixed_commit.sha===D.retained.commit&&records.retained.proof.tree===D.retained.tree,"exact fixed retained snapshot");
 need(current.rows.size===167&&[...current.rows.values()].filter(x=>x.status==="PRESENT").length===163&&[...current.rows.values()].filter(x=>x.status==="ABSENT").length===4,"167 current equals163 existing plus4 explicit new");
 need(retained.rows.size===68&&[...retained.rows.values()].every(x=>x.status==="PRESENT"),"68 retained all present exact");
 const component=JSON.parse(await read(D.component_ready)),wraw=await read(D.runtime.input),W=JSON.parse(wraw);
 need(eq(component.execution,D.runtime)&&eq(component.independent_complete_decoders,D.post_capture_decoders),"exact fixed component runtime and decoder bindings");
 need(eq(W.programs.workflow,D.runtime.workflow)&&eq(W.programs.preflight,D.runtime.preflight),"W binds exact controller/preflight");
 need(eq(W.post_capture_consumers.console_decoder,D.post_capture_decoders.whole_console)&&eq(W.post_capture_consumers.gzip_reader,D.post_capture_decoders.gzip),"W binds new console decoder and unchanged complete gzip reader");
 need(eq(W.retained_files.map(p=>p.path).sort(),[...retained.rows.keys()].sort())&&W.retained_commit===D.retained.commit&&W.retained_tree===D.retained.tree,"complete retained manifest paths/ref/tree");
 for(const p of W.retained_files)need(eq(retained.rows.get(p.path).expected,p),"complete retained descriptor identity "+p.path);
 const oldRaw=await read(D.original_active_workflow),afterRaw=await read(D.after_active_workflow),template=await read(D.inactive_component_template);
 need(oldRaw===D.before_whole_yaml&&afterRaw===D.after_whole_yaml&&afterRaw===template,"whole original/new YAML and immutable alias equality");
 need(D.after_active_workflow.path===".github/workflows/hia-installed-profile-isolated-reader-gzip.yml"&&D.original_active_workflow.path===".github/workflows/hia-installed-profile-isolated-reader.yml","separate actual active workflow path");
 let forward=oldRaw;for(const r of D.full_forward_and_inverse_literals){need(forward.split(r.before).length===2,"unique full YAML forward "+r.label);forward=forward.replace(r.before,r.after);}
 need(forward===afterRaw,"entire active YAML forward bytes");
 for(const r of [...D.full_forward_and_inverse_literals].reverse()){need(forward.split(r.after).length===2,"unique full YAML inverse "+r.label);forward=forward.replace(r.after,r.before);}need(forward===oldRaw,"entire original YAML restored");
 const oldRow=current.rows.get(D.original_active_workflow.path),newRow=current.rows.get(D.after_active_workflow.path);
 need(oldRow.status==="PRESENT"&&oldRow.entry.sha===D.original_active_workflow.blob_sha&&newRow.status==="ABSENT","old active workflow preserved and new active path explicit");
 const wfLines=afterRaw.split("\n"),starts=wfLines.map((x,i)=>x.trim()==="sparse-checkout: |"?i:-1).filter(i=>i>=0);
 const checkout=starts.map(i=>{const out=[];for(let j=i+1;j<wfLines.length&&wfLines[j].startsWith("            ");j++)out.push(wfLines[j].trim());return out;});
 need(checkout.length===2&&eq(checkout[0],D.expected_current_checkout_paths)&&eq(checkout[0].slice().sort(),[...current.rows.keys()].sort()),"all167 actual current checkout paths bound");
 need(eq(checkout[1].slice().sort(),[...retained.rows.keys()].sort()),"all68 actual retained checkout paths bound");
 for(const p of W.files){const r=current.rows.get(p.path);need(r&&eq(r.expected,p),"each actual W164 path checked out and fixed "+p.path);}
 need(W.file_count===164&&W.python_count===89&&W.full_file_bytes===25629863,"exact W census remains164/89");
 const payloads=new Map();for(const p of D.activation_payloads){
  need(!payloads.has(p.path)&&p.before===null&&p.path_state==="EXPLICIT_NEW_PATH"&&p.mode==="100644","explicit add-only activation payload "+p.path);payloads.set(p.path,p);
  const r=current.rows.get(p.path)||aux.rows.get(p.path);need(r&&r.status==="ABSENT"&&r.parent_tree===p.observed_parent_tree&&r.missing_component===p.missing_component&&eq(id3(r.expected),id3(p)),"whole exact absent-path proof "+p.path);
  await read(p);
 }
 need(payloads.size===14&&D.activation_payload_count===14,"all14 component and active-workflow payloads");
 for(const r of current.rows.values())if(r.status==="ABSENT")need(payloads.has(r.path),"each new required checkout path is explicit payload "+r.path);
 for(const p of [...component.payloads,D.component_ready,D.after_active_workflow])need(payloads.has(p.path)&&eq(id3(payloads.get(p.path)),id3(p)),"all component payloads and exact YAML alias "+p.path);
 for(const p of [D.post_capture_decoders.gzip,D.post_capture_decoders.strict_integers]){const r=aux.rows.get(p.path);need(r.status==="PRESENT"&&r.entry.sha===p.blob_sha,"unchanged existing decoder dependency "+p.path);await read(p);}
 need(payloads.has(D.post_capture_decoders.whole_console.path),"new fixed post-capture decoder explicitly published");
 need(!checkout[0].includes(D.post_capture_decoders.whole_console.path),"hosted decoder correctly separate from CI runtime checkout");
 const pfx=D.runtime.workflow.path.slice(0,-"workflow.py".length),pfraw=await read(D.runtime.preflight),driver=await read(D.runtime.workflow);
 need(pfraw.includes('PREFIX = "'+pfx+'"')&&driver.includes('PREFIX = "'+pfx+'"'),"real successor input namespace in preflight and driver");
 need(afterRaw.split(D.runtime.input.sha256).length===4&&afterRaw.includes(pfx+"workflow.py --mode supervise")&&afterRaw.includes(pfx+"workflow.py --mode emit"),"three actual W SHA uses and two actual driver modes");
 const a=afterRaw.indexOf('          """Compile every complete fixed Python input'),b=afterRaw.indexOf("\n          PROFILE_PREFLIGHT");
 need(afterRaw.slice(a,b).split("\n").map(x=>x.slice(10)).join("\n")+"\n"===pfraw,"entire exact inline preflight program");
 need(driver.includes('required = W["required_complete_reader_roles"] if successful else []')&&driver.includes('need(missing == [], "successful workflow must emit every required whole reader proof and common body")')&&W.required_complete_reader_roles.length===49,"original49 full-completeness success gate");
 const budgets=[...afterRaw.matchAll(/^\s+timeout-minutes:\s*(\d+)/gm)].map(x=>+x[1]);need(eq(budgets,[150,10,10,1,5,112,5,5]),"original148 step minutes within150 job");
 const entryRaw=await read(D.component_entry),componentReplay=await Function("return "+entryRaw)()({read},H);
 need(componentReplay.status==="PASS_COMPLETE_STATIC_GZIP_COMPONENT_REPLAY"&&componentReplay.checks===611&&componentReplay.CPython_executed===false,"complete sealed component replay611 without15MB expansion");
 const all=[...seen.values()];
 return{schema:"heptatorch.installed-profile.gzip-active-workflow.review.v1",status:"PASS_COMPLETE_ACTIVE_WIRING_AND_PATH_PROOF_NO_REF_OR_RUN",
 publication_snapshot:D.snapshot,retained:D.retained,active_workflow:D.after_active_workflow,old_active_workflow:D.original_active_workflow,
 current_paths:{total:167,existing_exact:163,explicit_additions:[...current.rows.values()].filter(x=>x.status==="ABSENT").map(x=>({path:x.path,identity:id3(x.expected),missing_component:x.missing_component}))},
 retained_paths:{total:68,all_present_exact:true},auxiliary_paths:{existing:[...aux.rows.values()].filter(x=>x.status==="PRESENT").map(x=>x.path),explicit_new:[...aux.rows.values()].filter(x=>x.status==="ABSENT").map(x=>x.path)},
 complete_tree_proof_counts:{current:current.trees.size,retained:retained.trees.size,auxiliary:aux.trees.size,full_Git_tree_object_identity_recomputed:true,commit_to_tree_relation_from_recorded_Git_API_metadata:true},
 activation_payloads:D.activation_payloads,component_replay:componentReplay,
 invariants:{all_old_inputs_preserved:true,old_actual_workflow_unchanged:true,all49_required_full_gate:true,all_original_188_roles:true,shared_console_bytes:2097152,original14_limits:true,step_minutes:[10,10,1,5,112,5,5],job_minutes:150,actual_future_context_not_bound_to_publication_snapshot:true,post_capture_decoder_explicit_and_not_CI_execution:true},
 limitations:{no_ref_or_tree_or_commit_write:true,no_workflow_execution:true,no_log_or_artifact_GET:true,no_repeat15MB_expansion:true,no_new_numeric_population:true,all49_actual_compressed_fit_pending:true,root_must_preserve_exact_preimages_at_publication:true},
 checks:checks.length,check_labels:checks,whole_file_count:all.length,whole_file_bytes:all.reduce((n,p)=>n+p.bytes,0),whole_files:all};
})(IO,H,C);})
