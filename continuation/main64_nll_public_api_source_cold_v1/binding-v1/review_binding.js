async function reviewNLLMaterializerCold(IO,H,I){
  let checks=0;const reads=[];
  function need(ok,m){checks++;if(!ok)throw Error("NLL M/Q review: "+m);}
  function norm(v){if(Array.isArray(v))return v.map(norm);if(v&&typeof v==="object"){const r={};for(const k of Object.keys(v).sort())r[k]=norm(v[k]);return r;}return v;}
  const eq=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
  const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  async function read(p,role){const raw=await IO.read(p);need(eq(H.identity(raw),id(p)),"complete source identity "+role);reads.push({role,...p});return raw;}
  need(I.schema==="heptatorch.main64-nll-mq-binding.review-input.v1","review schema");
  const settled=await Promise.allSettled(Object.entries(I.sources).map(async([k,p])=>[k,await read(p,k)]));
  const raw={};for(const s of settled){need(s.status==="fulfilled","complete small source read");raw[s.value[0]]=s.value[1];}
  const manifest=JSON.parse(await read(I.derivation.parts_manifest,"derivation-manifest"));
  need(eq(manifest.whole_identity,I.derivation.identity)&&manifest.logical_path===I.derivation.logical_path&&manifest.whole_blob_created===false&&eq(manifest.parts,I.derivation.parts),"whole derivation carrier metadata");
  let joined="",offset=0;
  for(let n=0;n<manifest.parts.length;n++){const p=manifest.parts[n];need(p.ordinal===n&&p.byte_offset===offset&&p.pin.bytes<=400000,"ordered complete UTF8 part");joined+=await read(p.pin,"derivation-part-"+n);offset+=p.pin.bytes;}
  need(offset===I.derivation.identity.bytes&&eq(H.identity(joined),I.derivation.identity),"entire derivation joined identity");
  const D=JSON.parse(joined);
  need(eq(D.outputs,{M:I.sources.M,MI:I.sources.MI,Q:I.sources.Q,QI:I.sources.QI})&&D.boundaries.metadata_only===true&&D.boundaries.actual_CPython===false&&D.boundaries.actual_SOURCE===false&&D.boundaries.refs_written===false,"actual execution sources and limited derivation");
  const before={M:raw.beforeM,MI:raw.beforeMI,Q:raw.beforeQ,QI:raw.beforeQI};
  const after={M:raw.M,MI:raw.MI,Q:raw.Q,QI:raw.QI};
  for(const k of Object.keys(before))need(D.complete_before[k]===before[k]&&D.complete_after[k]===after[k],"entire original/successor source "+k);
  function nocc(s,p){return s.split(p).length-1;}
  for(const role of ["M","Q"]){
    let forward=before[role];
    for(const e of D.program_edits[role]){need(nocc(forward,e.before)===1,"unique complete forward "+role+"/"+e.role);forward=forward.replace(e.before,e.after);}
    need(forward===after[role],"whole program forward "+role);
    let inverse=after[role];
    for(const e of D.program_edits[role].slice().reverse()){need(nocc(inverse,e.after)===1,"unique complete inverse "+role+"/"+e.role);inverse=inverse.replace(e.after,e.before);}
    need(inverse===before[role],"whole program inverse "+role);
  }
  const oldMI=JSON.parse(raw.beforeMI),oldQI=JSON.parse(raw.beforeQI),MI=JSON.parse(raw.MI),QI=JSON.parse(raw.QI),FI=JSON.parse(raw.FI),FD=JSON.parse(raw.FD),FR=JSON.parse(raw.FR),BI=JSON.parse(raw.BI),OI=JSON.parse(raw.OI),OMI=JSON.parse(raw.originalMI),OQI=JSON.parse(raw.originalQI),oldFI=JSON.parse(raw.parentFI),CD=JSON.parse(raw.CD),C=JSON.parse(raw.originalC),FM=JSON.parse(raw.finalManifest),oldDomain=JSON.parse(raw.domainRecord);
  for(const [key,old,value]of [["MI",oldMI,MI],["QI",oldQI,QI]]){
    need(eq(Object.keys(old).sort(),Object.keys(value).sort()),"exact unchanged input key set "+key);
    const actual=Object.keys(old).filter(k=>!eq(old[k],value[k]));
    need(eq(actual,D.input_field_edits[key].map(e=>e.key)),"exact full input changed-key set "+key);
    const rebuilt=JSON.parse(JSON.stringify(old));
    for(const e of D.input_field_edits[key]){need(eq(rebuilt[e.key],e.before),"entire JSON before "+key+"."+e.key);rebuilt[e.key]=e.after;}
    need(eq(rebuilt,value),"all complete JSON forward "+key);
    for(const e of D.input_field_edits[key].slice().reverse()){need(eq(rebuilt[e.key],e.after),"entire JSON after "+key+"."+e.key);rebuilt[e.key]=e.before;}
    need(eq(rebuilt,old),"all complete JSON inverse "+key);
  }
  function assignment(s,name){const m=new RegExp("^"+name+" = ","m").exec(s);need(!!m,"named whole header "+name);const part=s.slice(m.index);const n=/\n(?=[A-Z][A-Z0-9_]* = |def )/.exec(part);need(!!n,"header boundary "+name);return part.slice(name.length+3,n.index).trim();}
  function pjson(s,name){return JSON.parse(assignment(s,name));}
  const known=pjson(raw.M,"KNOWN"),batch=pjson(raw.M,"BATCH"),final=pjson(raw.M,"FINAL_SOURCE");
  need(eq(known,MI.fixed)&&eq(batch,MI.batch)&&eq(final,MI.final_source)&&eq(pjson(raw.M,"ORIGINAL_OBJECT_INPUT"),OI.program&&I.sources.OI),"whole M role bindings");
  need(eq(MI.program,I.sources.M)&&eq(QI.program,I.sources.Q)&&eq(QI.materializer,I.sources.M)&&eq(QI.materializer_input,I.sources.MI),"actual program input self identities");
  need(pjson(raw.M,"PROFILE")===MI.profile&&MI.profile==="main64-nll-public-api-observing-source-v1"&&pjson(raw.Q,"PROFILE")===QI.profile&&QI.profile==="main64-nll-public-api-source-v1","one new profile per source/materializer");
  need(raw.Q.includes('and admission["profile"] == '+JSON.stringify(MI.profile)),"exact Q M-profile gate");
  const qmap={MATERIALIZER:"M",MATERIALIZER_INPUT:"MI",SOURCE_BATCH:"B",SOURCE_BATCH_INPUT:"BI",FINAL_SOURCE_PROGRAM:"P",FINAL_SOURCE_INPUT:"FI",FINAL_SOURCE_DERIVATION:"FD",FINAL_SOURCE_READY:"FR"};
  for(const [k,v]of Object.entries(qmap))need(eq(pjson(raw.Q,k),I.sources[v]),"every actual Q authority "+k);
  need(eq(final,{program:I.sources.P,input:I.sources.FI,derivation:I.sources.FD,ready:I.sources.FR})&&eq(FI.program,I.sources.P)&&eq(FI.derivation,I.sources.FD)&&eq(FR.program,I.sources.P)&&eq(FR.input,I.sources.FI)&&eq(FR.derivation,I.sources.FD)&&eq(FD.program,I.sources.P),"entire final four-way authority binding");
  const count=FD.after_counts;
  need(eq(count,{functions:4403,blocks:44563,instructions:207897,units:64,external_calls:24137})&&eq(count,MI.final_census)&&eq(count,FR.after_counts),"actual five-field source census");
  for(const k of Object.keys(count)){need(eq(MI.final_census_paths[k],["after_counts",k])&&QI.build_scope[k]===count[k],"explicit final census source "+k);}
  for(const s of ['counts["functions"] == 4403','B["functions"] == B["complete_core_bodies_matched"] == 4403','current_counts=dict(functions=4403, source_files=82, units=64,'])need(raw.Q.includes(s),"actual physical4403 count gate");
  need(eq(FI.source82,FD.source82_after)&&eq(FI.source82,FR.source82)&&eq(FI.source82,MI.source82_before)&&eq(FI.client14,MI.client14)&&eq(FI.client14,FR.client14)&&eq(FI.client14,FD.client14_after),"whole actual source/client authorities");
  need(eq(MI.source_runtime,FI.source_runtime)&&eq(FI.source_runtime,FD.after_runtime)&&eq(FI.source_runtime,FR.after_runtime)&&eq(H.identity(raw.finalManifest),FI.source82["tools/current_runtime/source/manifest.json"])&&eq(MI.manifest_runtime,FM.runtime),"full aggregate and actual manifest metadata");
  need(eq(Object.keys(MI.source82_before).sort(),Object.keys(MI.source82_after).sort())&&Object.keys(MI.source82_before).length===82,"both complete82 maps");
  const changed=Object.keys(MI.source82_before).filter(k=>!eq(MI.source82_before[k],MI.source82_after[k]));
  need(eq(changed,["tools/current_runtime/build.py"])&&eq(MI.source82_after[changed[0]],oldMI.source82_after[changed[0]])&&eq(MI.source82_before[changed[0]],oldMI.source82_before[changed[0]]),"exact original complete observing-builder substitution");
  need(eq(known.nll_client_before_input,I.sources.parentFI)&&eq(known.nll_client_component_derivation,I.sources.CD)&&eq(CD.fixed_current_source_input,I.sources.parentFI)&&eq(FI.client14,CD.complete_client14_after)&&eq(oldFI.client14,OMI.client14),"historical14 and successor14 authorities remain separate");
  const changes=Object.keys(oldFI.client14).filter(p=>!eq(oldFI.client14[p],FI.client14[p])).sort();
  need(eq(changes,["heptatorch/_functional.py","heptatorch/_tensor.py","heptatorch/nn.py"])&&Object.keys(FI.client14).length===14,"three current changes and eleven retained");
  const source13=Object.keys(FI.source82).filter(p=>p.startsWith("client/heptatorch/"));
  need(source13.length===13,"SOURCE13 is independent of current14");
  for(const p of source13)need(eq(FI.source82[p],changes.includes(p.slice(7))?FI.client14[p.slice(7)]:oldFI.source82[p]),"three source replacements or ten retained "+p);
  need(raw.M.includes('before_source_input = batch_binding[4][8][2][3][4]')&&raw.Q.includes('before_source_input = binding[4][4][8][2][3][4]'),"actual two input slots");
  need(raw.M.includes('before_source_input=before_source_input')&&raw.Q.includes('before_source_input=before_source_input')&&raw.M.includes('nll_read_client_succession(')&&raw.Q.includes('M.nll_expected_client_readback(client_contract, output)'),"full physical M reader and Q complete-result contract");
  need(raw.M.includes('nll-public-4400-history/shared-ua-entry/client14')&&raw.M.includes('nll-public-4400-history/shared-ua-entry/source82'),"actual old history roots");
  need(BI.stage_rows.length===9&&BI.process_seconds===600&&eq(BI.stage_rows[8].program,I.sources.P)&&eq(BI.stage_rows[8].input,I.sources.FI)&&eq(BI.stage_rows[8].ready,I.sources.FR),"actual ninth stage");
  need(raw.B.includes('input4400 = stage_binding[3][4]')&&raw.B.includes('parent_input = stage_binding[3][3][4]')&&raw.B.includes('reader = S.read_stage if index == 8 else S.read_source'),"actual three-parent read chain and stage21 dispatch");
  need(eq(OI.program,I.sources.O)&&eq(OI.original_contract,I.sources.originalC)&&eq(OI.source_input,I.sources.FI)&&eq(OI.source_derivation,I.sources.FD)&&eq(OI.source_ready,I.sources.FR)&&eq(OI.source82,FI.source82),"unmodified original O with real production authority");
  const eligible={},originalNames=new Set;let changedOriginal=0,newUnits=0;
  const prefix="tools/current_runtime/source/units/";
  for(const p of Object.keys(C.after_source70))if(p.startsWith(prefix))originalNames.add(p.slice(prefix.length,-6));
  need(originalNames.size===52&&FM.units.length===64,"actual original52/current64");
  const seen=new Set;
  for(const u of FM.units){need(!seen.has(u.name)&&u.path==="units/"+u.name+".hepta","complete current unique unit");seen.add(u.name);const p="tools/current_runtime/source/"+u.path,cur=FI.source82[p],old=C.after_source70[p];need(cur&&cur.sha256===u.sha256,"whole manifest unit identity");if(!old)newUnits++;else if(eq({bytes:cur.bytes,sha256:cur.sha256},old))eligible[u.name]={source_path:p,source:cur,object:C.products[u.name+".o"]};else changedOriginal++;}
  need([...originalNames].every(n=>seen.has(n))&&Object.keys(eligible).length===22&&changedOriginal===30&&newUnits===12,"complete original source-equality partition22/30/12/42");
  need(eq(eligible,QI.unchanged_original_objects)&&eq(eligible,D.object_domain.unchanged_original_objects)&&eq(eligible,oldDomain.eligible_gate_map_after),"no eligible original object gate omitted");
  function union(groups){const x=new Map;for(const group of groups)for(const p of group){need(p&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&typeof p.path==="string"&&/^[a-f0-9]{40}$/.test(p.blob_sha)&&/^[a-f0-9]{64}$/.test(p.sha256),"every complete runtime descriptor");if(p.bytes===0)need(p.blob_sha==="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"&&p.sha256==="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","original empty files retained");need(!x.has(p.path)||eq(x.get(p.path),p),"no runtime path conflict");x.set(p.path,p);}return [...x.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);}
  const expectedM=union([OMI.files,BI.files,Object.values(known),Object.values(batch),Object.values(final),[I.sources.OI,I.sources.M]]);
  const additions=["previous_observing_program","previous_observing_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready"].map(k=>QI[k]);
  const expectedQ=union([OQI.files,MI.files,BI.files,FI.files,additions,[I.sources.M,I.sources.MI,I.sources.Q]]);
  need(eq(expectedM,MI.files)&&eq(expectedQ,QI.files),"exact independently generated two runtime unions");
  for(const [label,v]of [["MI",MI],["QI",QI]])need(v.files.length===v.file_count&&v.files.filter(p=>p.path.endsWith(".py")).length===v.python_count&&v.files.reduce((n,p)=>n+p.bytes,0)===v.full_file_bytes,"whole descriptor census "+label);
  for(const [old,v]of [[oldMI,MI],[oldQI,QI]])for(const k of ["compiler","linker","retained_files","retained_commit","retained_tree","qualification"])need(eq(old[k],v[k]),"unchanged tools/retention/qualification "+k);
  need(eq(QI.budget,oldQI.budget)&&eq(QI.limits,oldQI.limits)&&eq(MI.original14_limits,oldMI.original14_limits)&&eq(FI.original14_limits,QI.limits)&&Object.keys(QI.limits).length===14,"all original caps and complete budget remain");
  need(QI.budget.phase_count===16&&QI.budget.additional_final_SOURCE_batch_run_seconds===600&&QI.budget.builder_seconds_each===330&&QI.budget.tool_seconds_each===120&&QI.budget.job_minutes===249&&QI.budget.outer_shell_timeout_seconds===12514,"specific original time and phase gates");
  need(eq(QI.build_scope.source_chain_order,oldQI.build_scope.source_chain_order)&&QI.build_scope.products_per_build===68&&QI.build_scope.tool_processes_per_build===65&&QI.build_scope.merged_client14_bytes===351053,"unchanged stage and cold domains; complete new14 bytes");
  function defs(s){const m=[...s.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],r={};for(let i=0;i<m.length;i++){let end=i+1<m.length?m[i+1].index:s.length;const p=s.slice(m[i].index,end).search(/^if __name__/m);if(p>=0)end=m[i].index+p;r[m[i][1]]=s.slice(m[i].index,end).trimEnd()+"\n";}return r;}
  const functions={};
  for(const name of ["M","Q"]){const a=defs(before[name]),b=defs(after[name]);const actualChanged=Object.keys(a).filter(k=>a[k]!==b[k]).sort();const expectedChanged=(name==="M"?["source_contract","parent_source","calculate","read_source"]:["source_state","final_source_authority","verify_cold"]).sort();need(eq(actualChanged,expectedChanged),"exact entire modified function scope "+name);need(Object.keys(a).length===(name==="M"?13:17)&&Object.keys(b).length===17,"exact original/new function counts");functions[name]={before:Object.keys(a).length,after:Object.keys(b).length,changed:actualChanged,whole_unchanged:Object.keys(a).filter(k=>a[k]===b[k])};for(const k of Object.keys(a))need(eq(H.identity(a[k]),D.functions[name][k].before)&&eq(H.identity(b[k]),D.functions[name][k].after),"complete function identities "+name+"."+k);}
  for(const [name,body]of Object.entries(defs(raw.clientFunctions)))need(defs(raw.M)[name]===body,"each full sealed client helper");
  need(!raw.M.includes("parse_reuse_policy")&&!raw.Q.includes("parse_reuse_policy"),"no stale fixed parse reuse dictionary comparison");
  const correction=JSON.parse(raw.authoringCorrection);
  need(correction.failure_happened_before_output_creation===true&&correction.source_runtime_changed===false&&correction.previous_invocation.status==="STOPPED_FAILURE_NOT_RETRIED","explicit first author check failure boundary");
  need(raw.composer.split(correction.replacement_assertion).length===2&&raw.composer.replace(correction.replacement_assertion,correction.original_assertion)===raw.oldComposer,"entire authoring-only order correction inverse");
  return{
    schema:"heptatorch.main64-nll-mq-binding.finite-source-review.v1",
    status:"PASS_FINITE_SOURCE_BINDING_AND_EXACT_INVERSE",
    scope:"Actual small M/Q programs, whole before/after JSON descriptors, actual upstream authority, and complete derivation parts only",
    author_relation:"Reviewer is the author of this M/Q binding and its original materializer/client-succession component. Independent peer and root review remain separate.",
    checks,whole_sources:reads,whole_count:reads.length,whole_bytes:reads.reduce((s,p)=>s+p.bytes,0),
    actual_outputs:D.outputs,derivation:I.derivation,functions,
    runtime:{MI:{files:MI.file_count,python:MI.python_count,bytes:MI.full_file_bytes},QI:{files:QI.file_count,python:QI.python_count,bytes:QI.full_file_bytes}},
    source_counts:count,object_counts:{original52:52,current64:64,eligible22:22,changed_original30:30,new12:12,without_original_equality42:42},
    client_domains:{historical_current14:14,new_current14:14,current_changed3:changes,current_unchanged11:11,source13_changed3:3,source13_unchanged10:10,new_current14_bytes:351053},
    all_original14_limits_and_complete_budget_equal:true,whole_program_forward_inverse_equal:true,whole_input_field_inverse_equal:true,
    first_author_check_failure:{program:correction.previous_program,reason:correction.reason,stopped_before_output_creation:true,PNLL_behavior_failure:false},
    actual_CPython:false,actual_SOURCE:false,actual_native:false,actual_two_cold:false,physical_O_admission:false,qualification_transferred:false,old_CLOSED_entries_called:false,refs_written:false,
    pending:["independent peer/root review","actual report sizes within original32/64MiB gates","actual600s and cold builds","new Outer/PF/W/workflow binding; original536/209/25 and2MiB retained"]
  };
}
