async function reviewOptimizerPublicState(I, readWhole, U, G) {
  const checks=[], rows={}, texts={};
  const need=(condition,label)=>{if(!condition)throw Error(label);checks.push({label,passed:true});};
  for(const [role,pin] of Object.entries(I.inputs)){
    const raw=await readWhole(pin);
    need(typeof raw==="string",role+": whole UTF8 text");
    const id=U.identity(raw);
    need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,role+": complete byte/Git identity");
    rows[role]={...pin};texts[role]=raw;
  }
  const lock=JSON.parse(texts.lock), proof=JSON.parse(texts.derivation),
        old=JSON.parse(texts.archived), torch=JSON.parse(texts.torch), contract=JSON.parse(texts.HIA_contract);
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  need(lock.parent_HIA_publication===I.HIA_publication&&lock.parent_Module_publication===I.Module_publication,
       "both exact real source publications");
  need(eq(lock.source,contract.source)&&contract.complete_counts.core_functions===3924
       &&contract.complete_counts.all_calls===43728&&contract.complete_counts.external_calls===32638,
       "one own3924 source/count identity");
  need(lock.native_execution_enabled===false&&lock.native_image===null,
       "no inherited actual image admission");
  need(torch.repository==="pytorch/pytorch"&&torch.tag==="v2.15.0"&&torch.files.length===4,
       "exact fixed Torch version");
  for(const f of torch.files)need(eq(U.identity(f.body),{bytes:f.bytes,sha256:f.sha256}),"whole pinned Torch: "+f.path);
  need(Object.keys(lock.sources).length===11&&proof.entries.length===11,"complete11 public sources");
  let changed=0,added=0,unchanged=0;
  for(const entry of proof.entries){
    const name=entry.name,raw=texts["source:"+name];
    need(raw===entry.complete_after,name+": whole afterimage");
    need(eq(U.identity(raw),{bytes:entry.after.bytes,sha256:entry.after.sha256}),name+": whole after identity");
    need(lock.sources[name].blob_sha===entry.after.blob_sha,name+": source-lock binds exact after");
    if(entry.kind==="new_complete_source"){need(entry.before===null,name+": new path");added++;continue;}
    const before=old.complete_sources[entry.old_name];
    need(before===entry.complete_before,name+": full archived beforeimage");
    need(eq(U.identity(before),{bytes:entry.before.bytes,sha256:entry.before.sha256}),name+": before identity");
    if(entry.kind==="unchanged"){need(before===raw&&entry.edit===null,name+": unchanged");unchanged++;continue;}
    const e=entry.edit;
    need(before.slice(e.offset_utf16,e.offset_utf16+e.remove.length)===e.remove,name+": exact remove coordinates");
    need(before.slice(0,e.offset_utf16)+e.insert+before.slice(e.offset_utf16+e.remove.length)===raw,
         name+": whole forward");
    need(raw.slice(e.offset_utf16,e.offset_utf16+e.insert.length)===e.insert,name+": exact inverse coordinates");
    need(raw.slice(0,e.offset_utf16)+e.remove+raw.slice(e.offset_utf16+e.insert.length)===before,
         name+": whole inverse");
    changed++;
  }
  need(changed===6&&added===3&&unchanged===2,"six derived three added two unchanged");
  function has(role,needle,label){need(texts[role].includes(needle),label);}
  has("source:options.py","warnings.warn(DUPLICATE_WARNING","same-group warning retained");
  has("source:options.py","previous.intersection(local)","cross-group duplicate refusal");
  has("source:state.py","class _StateEntry(MutableMapping)","persistent writable entry");
  has("source:state.py","self._optimizer._replace_state_entry","entry mutation delegates native transaction");
  has("source:stateio.py","value._data is entry._data","shared backing dictionary associations preserved");
  has("source:stateio.py","options = self._native_groups[group_index]","state writes use committed config");
  has("source:stateio.py","(60202, self._handles[group_index], self._algorithm, 0, occurrence,","exact state command selector/owner/group");
  has("source:stateio.py","compiled[\"mask\"], Payload(qwords(compiled[\"handles\"])), 0)","full state four slots and reserved zero");
  has("source:stateio.py","packet(commands, versioned=False)","all state command limits preflight before exchange");
  has("source:owned.py","progress[\"completed_groups\"].append(index)","prior group completion separately recorded");
  has("source:owned.py","if gradient is not None","gradient presence independent of current requires_grad");
  has("source:owned.py","enumerate(group[\"params\"], start) if id(parameter) not in mapping","last duplicate state_dict ID rule");
  const owned=texts["source:owned.py"],dictBody=owned.slice(owned.indexOf("    def state_dict("),owned.indexOf("    def close("));
  need(!dictBody.includes("60201")&&!dictBody.includes("_sync")&&!dictBody.includes("_group_transaction"),
       "state_dict source contains no config transaction");
  has("source:loading.py","self._replace_all_state(state, groups)","load installs exact mapped dictionaries");
  has("source:loading.py","self._convert_loaded_steps_locked(created)","loaded Adam step conversion follows installation");
  has("source:loading.py","(19, source._handle), (60018, 1, 1, ref(1), code, 1), (41, ref(1))","native detach/cast/release source path");
  has("source:runtime.py","proof.get(\"actual_ELF_relocation_rows_per_cold\") != 32638","no old ELF count inherited");
  has("source:runtime.py","proof.get(\"all_source_call_sites\") != 43728","own complete call identity");
  has("source:runtime.py","\"main3908-optimizer-state-v1\"","explicit own profile");
  has("source:runtime.py","runtime._session.exchange(packet(commands, versioned=versioned))","same original Owner session");
  has("controls","archived writable-state loss reproduced","actual old interface defect control source");
  has("controls","archived state-read configuration write reproduced","old read mutation control source");
  has("controls","AMSGrad clear/config/rebind ordering is explicit","structural AMSGrad control source");
  has("controls","later-group missing state reports exact field","ordered failure control source");
  has("controls","actual_native=False","controls never claim native");
  has("checker","contract[\"complete_counts\"][\"all_calls\"] == 43728","checker uses actual source-contract key");
  has("checker","result = control.run(sources, before)","CI executes real new and old Python bodies against explicit models");
  has("workflow","python3.12 -I -S -B","actual isolated Python SOURCE entry");
  need(!texts.workflow.includes("workflow_dispatch:\n    inputs")&&!texts.workflow.includes("if: false"),
       "SOURCE workflow can run after Root publication");
  for(const name of ["checker","lock"])has("workflow",I.inputs[name].sha256,"workflow exact "+name+" pin");
  return {schema:"heptatorch.optimizer3924.public-state.source-review.v1",
    status:"PASS_COMPLETE_SOURCE_CONSTRUCTION_ONLY", complete_checks:checks,checks:checks.length,
    complete_read_roster:rows,counts:{public_sources:11,changed,added,unchanged},
    source:lock.source,HIA_publication:I.HIA_publication,Module_publication:I.Module_publication,
    actual_Python:false,actual_native:false,actual_Torch:false,native_image:null,
    Python_control_execution:"PENDING_REAL_CPYTHON_SOURCE_CI",
    runtime_image_admission:"PENDING_NEW3924_RUNTIME_AND_JOINT_MODULE_OPTIMIZER",
    explicit_retained_limits:lock.precise_retained_limits};
}
