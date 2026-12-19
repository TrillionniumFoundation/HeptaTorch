function reviewDtypePhase75(input, built, U) {
    const checks=[];
    function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
    const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
    const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
    const cfg=input.complete_phase_spec,oldNS=cfg.original_namespace,ns=cfg.namespace;
    const old=input.complete_parent_files,current=built.complete_files;
    const oldContract=JSON.parse(old[oldNS+"/contract.json"]),contract=JSON.parse(current[ns+"/contract.json"]);
    const oldLock=JSON.parse(old[oldNS+"/source-lock.json"]),lock=JSON.parse(current[ns+"/source-lock.json"]);
    const before=old[oldNS+"/receive.py"],after=current[ns+"/receive.py"];
    const sourceRows=JSON.parse(input.complete_prior_selection_raw);
    const priorHost=JSON.parse(input.complete_prior_host_receipt_raw);
    const phase=contract.phase;
    function definitions(source){
        const matches=[...source.matchAll(/^def ([A-Za-z0-9_]+)\(/gm)],map={};
        for(let i=0;i<matches.length;i++){
            const end=i+1<matches.length?matches[i+1].index:source.length;
            map[matches[i][1]]=source.slice(matches[i].index,end);
        }
        return map;
    }
    const oldDefs=definitions(before),newDefs=definitions(after);
    need(Object.keys(oldDefs).length===18&&Object.keys(newDefs).length===21,"18 complete original definitions and three explicit phase definitions");
    const unchanged=["need","identity","physical","stable","stable_digest","write_raw","save","frozen_module","source_after","official","selected_names","historical_member","process_diagnostic","main"];
    for(const name of unchanged)need(oldDefs[name]===newDefs[name],"entire original function/EOF byte equal "+name);
    const modified=["source_proof","receive_archive","export_complete","run"];
    need(Object.keys(oldDefs).every(k=>unchanged.includes(k)||modified.includes(k)),"all original definitions accounted for");
    for(const name of ["phase_scope","selected_phase_names","save_manifest_reference"])need(input.complete_phase_functions.includes(newDefs[name]),"entire added phase function "+name);
    for(const [k,v]of Object.entries(oldContract))if(!["schema","complete_fixed_inputs"].includes(k))need(same(contract[k],v),"complete original contract field preserved "+k);
    need(contract.schema==="heptatorch.public.dtype-child-failure-phase75-receive.v1","independent current contract schema");
    need(lock.schema==="heptatorch.public.dtype-child-failure-phase75-source-lock.v1"&&lock.archived_code_executed===false,"independent source lock scope");
    need(Object.keys(contract.complete_fixed_inputs).length===16&&Object.keys(lock.files).length===19&&Object.keys(current).length===21,"all independent production/input populations");
    for(const [p,pin]of Object.entries(oldContract.complete_fixed_inputs)){
        const next=ns+p.slice(oldNS.length);
        need(current[next]===old[p],"whole unchanged inherited source or official input "+p);
        need(same(contract.complete_fixed_inputs[next],pin)&&same(lock.files[next],pin),"input contract/lock exact pin "+next);
    }
    for(const [p,pin]of Object.entries(lock.files)){
        need(Object.hasOwn(current,p)&&same(U.identity(current[p]),pin),"complete new source lock pin "+p);
        need(p.startsWith(ns+"/")&&!p.includes(".."),"one independent locked namespace "+p);
    }
    need(after.includes('CONTRACT_SHA256 = "'+U.identity(current[ns+"/contract.json"]).sha256+'"'),"executable owns entire phase contract SHA");
    need(current[ns+"/prior-selection-reproduction.json"]===input.complete_prior_selection_raw
      && current[ns+"/prior-receiver-result.json"]===input.complete_prior_host_receipt_raw,"both complete actual prior sources preserved without resserialization");
    need(same(phase.prior_selection_identity,U.identity(input.complete_prior_selection_raw))
      && same(phase.prior_host_identity,U.identity(input.complete_prior_host_receipt_raw)),"both runtime prior-evidence pins are complete raw identities");
    need(phase.prior_receiver.run_id===50508787482&&phase.prior_receiver.job_id===155848182136
      &&phase.prior_receiver.head==="fa7fe761d3d97650f60f9d0c93e56336972533a4"&&phase.prior_receiver.conclusion==="failure","exact failed parent receiver tuple");
    need(phase.original77_gate_still_fails===true&&phase.original77_scope_complete===false
      &&phase.two_deferred_journals_full_bytes_received===false&&phase.public_dtype_qualified===false,"original failure and two complete journals stay incomplete");
    need(same(phase.manifest_identity,{bytes:16259769,sha256:"069f8e6b19113c43faef97935293e5322e0a475547409c96434632db83e15887"}),"actual whole original manifest identity");
    const parts=priorHost.complete_part_storage.filter(r=>r.path==="original-manifest.json");
    need(parts.length===25&&same(parts,phase.complete_prior_manifest_parts),"all 25 whole immutable manifest part references");
    let offset=0;
    for(let i=0;i<parts.length;i++){
        const p=parts[i];
        need(p.index===i&&p.start===offset&&p.end-p.start===p.raw_identity.bytes,"full prior manifest contiguous geometry "+i);
        need(p.raw_identity.bytes<=675000&&p.storage.bytes<=900000&&/^[0-9a-f]{40}$/.test(p.storage.blob)
          &&/^[0-9a-f]{64}$/.test(p.storage.sha256)&&/^[0-9a-f]{64}$/.test(p.raw_identity.sha256),"full part transport identities "+i);
        offset=p.end;
    }
    need(offset===phase.manifest_identity.bytes,"exact prior manifest whole EOF");
    const oldSelection=oldDefs.selected_names;
    const prefix=oldSelection.slice(0,oldSelection.indexOf('    need(all(name in members'));
    const phaseSelection=newDefs.selected_phase_names;
    need(phaseSelection.includes(prefix.slice(prefix.indexOf('    selected = set'))),"original whole selection enumeration retained verbatim");
    need(phaseSelection.includes("        selected_names(contract, members)\n")
      &&phaseSelection.includes('except ValueError as error:')
      &&phaseSelection.includes('"the original per-file, count and total bounds"')
      &&phaseSelection.includes('else:\n        raise ValueError("the unchanged original 77-file selection unexpectedly passed")'),"original unchanged complete selection must still raise only its exact refusal");
    need(phaseSelection.includes('phase_members = {name: row for name, row in members.items() if name not in deferred}')
      &&phaseSelection.includes("phase_selected = selected_names(contract, phase_members)"),"same original bound checker runs after only two exact deferred keys");
    need(phaseSelection.includes('not (set(deferred) & (set(contract["source_pins"]) | set(contract["required_members"])))')
      &&phaseSelection.includes('if pin["bytes"] > limit["maximum_selected_member_bytes"]} == deferred'),"no source/required file exclusion or generic oversized exception");
    const receive=newDefs.receive_archive;
    for(const token of ["Z.zip_directory(raw, contract[\"ZIP_members\"]","Z.whole_zip(raw, contract[\"ZIP_members\"]",
      "D.member_table(manifest, contract)","D.parse_tar(archive, manifest, members, visitor)",
      'whole_tar == tar_pin and set(visited) == set(by_terminal)',
      'stable(destination, pin, limits["maximum_selected_member_bytes"])',
      'stable_digest(zip_path, contract["zip"], zip_physical)'])
      need(receive.includes(token),"original complete archive verification retained "+token);
    need(receive.includes('manifest_reference = save_manifest_reference(contract, manifest_raw, cache, output)')
      &&!receive.includes('write_raw(output / "original-manifest.json", manifest_raw)'),"whole original manifest moves to verified outside cache reference only");
    need(receive.includes('manifest_after == manifest_raw')
      &&receive.includes('manifest_state == manifest_reference["current_manifest"]["physical"]'),"complete fresh manifest bytes and physical state rechecked after entire TAR");
    const ref=newDefs.save_manifest_reference;
    for(const token of ['identity(manifest_raw) == phase["manifest_identity"]',
      'prior_result["original_run_failure_preserved"] is True',
      'parts == phase["complete_prior_manifest_parts"]',
      'destination = cache / "original-manifest.json"',
      'written = write_raw(destination, manifest_raw)',
      'current_manifest=dict(path=str(destination), **written)',
      'complete_prior_bytes_reemitted=False'])
      need(ref.includes(token),"fresh whole manifest/reference API "+token);
    const exportFn=newDefs.export_complete;
    for(const token of ['len(paths) <= limits["maximum_export_files"]','raw_total <= limits["maximum_export_raw_bytes"]',
      'len(payload) <= limits["maximum_stream_bytes"]','len(row["encoded"]) <= limits["chunk_characters"]',
      'len(row) == 12','D.binary_chunks(member, payload, role)','or [0]',
      'total_encoded <= limits["maximum_encoded_characters"]',
      'total_raw <= limits["maximum_export_raw_bytes"]',
      'write_raw(output / "transport-inventory.json", inventory_raw)'])
      need(exportFn.includes(token),"original all-output strict transport bound "+token);
    need(exportFn.indexOf('total_encoded <= limits["maximum_encoded_characters"]')<exportFn.indexOf('    for row in inventory_chunks:\n        print('),"whole budget gate precedes every emitted chunk");
    need(exportFn.includes('need(not (output / "original-manifest.json").exists()')
      &&exportFn.includes('phase_scope=phase_scope(contract)')
      &&exportFn.includes('COMPLETE_PHASE75_FAILURE_BYTES_EXPORTED_ORIGINAL77_INCOMPLETE'),"full inventory cannot re-emit manifest or claim original77 completion");
    const run=newDefs.run;
    need(run.includes('receive_archive(D, Z, contract, zip_path, output, cache)')
      &&run.includes('diagnostic = process_diagnostic(D, contract, manifest, members, output)'),"entire current archive-to-unchanged-Owner diagnostic call shape");
    need(run.includes('before == after')&&run.includes('source_after(root, lock, source, output)'),"full official/source before-after custody remains");
    need(run.includes('error.add_note("Failure evidence write also failed: "')
      &&run.includes('error.add_note("Complete bounded failure export also failed: "'),"complete actual failures retain primary exceptions");
    need(run.includes('all_original')===false&&newDefs.phase_scope.includes('all_original_77_members_received=False'),"phase status remains explicit and original77 completion false");
    const wf=current[cfg.workflow],oldWF=old[cfg.original_workflow];
    const stepNames=[...wf.matchAll(/^      - name: (.+)$/gm)].map(m=>m[1]);
    need(stepNames.length===5,"same five-step independent read-only workflow");
    need(wf.includes("permissions:\n  contents: read\n  actions: read")&&wf.includes("timeout-minutes: 90"),"original permissions and job budget");
    need(!wf.includes("if: false")&&!wf.includes("workflow_run:"),"one independently triggered phase workflow");
    need(wf.includes("ref: $"+"{{ github.sha }}")&&wf.includes("/"+cfg.workflow),"exact-head checkout covers this actual workflow");
    need(wf.split(U.identity(current[ns+"/source-lock.json"]).sha256).length-1===2,"both compile and receive own the full same source lock");
    need(wf.includes('python3.12 -I -S -B '+ns+'/receive.py')
      &&["--producer-root","--output","--cache","--source-lock-sha256"].every(k=>wf.includes(k)),"same four CLI arguments and isolated Python");
    need(wf.includes('compile(source, str(root / name), "exec", dont_inherit=True, optimize=0)')
      &&wf.includes('if name.endswith(".py"):'),"full actual source compile without archived main execution");
    need(wf.split("GH_TOKEN:").length-1===1
      &&wf.includes("        env:\n          GH_TOKEN: $"+"{{ github.token }}"),"token exists only in receiving step");
    need(!/^    env:[\s\S]*?\${{ runner\./m.test(wf.slice(0,wf.indexOf("    steps:"))),"no runner context at job env scope");
    need(wf.split("if: always()").length-1===2
      &&wf.includes("if-no-files-found: error")&&wf.includes("retention-days: 14"),"always preserve actual failure output and require artifact identity");
    need(wf.includes('path: $'+'{{ runner.temp }}/hia-public-dtype-child-phase75-failure\n')
      &&wf.includes('--cache "$RUNNER_TEMP/hia-public-dtype-child-phase75-failure-cache"'),"whole ZIP and manifest cache outside uploaded phase output");
    for(const [k,v]of Object.entries(built.complete_file_identities))need(same(v,U.identity(current[k])),"final complete production identity "+k);
    function auditRows(rows, declared, limits) {
        if(!same(limits,oldContract.limits))throw Error("original limits changed");
        const map={};for(const r of rows){if(Object.hasOwn(map,r.path))throw Error("duplicate original path");map[r.path]={bytes:r.size,sha256:r.sha256};}
        if(!same(map,cfg.complete_original_scope))throw Error("entire original77 identity mismatch");
        if(!same(declared.complete_deferred_original_scope,cfg.complete_deferred_original_scope))throw Error("two fixed complete deferred identities mismatch");
        const kept=Object.fromEntries(Object.entries(map).filter(([p])=>!Object.hasOwn(declared.complete_deferred_original_scope,p)));
        if(!same(kept,declared.complete_phase_scope)||!same(declared.complete_phase_scope,cfg.complete_phase_scope))throw Error("entire exact phase75 mismatch");
        if(Object.keys(kept).length!==75||Object.values(kept).reduce((n,r)=>n+r.bytes,0)!==6605222)throw Error("phase75 census");
        if(!Object.hasOwn(kept,cfg.first_failed_child.path))throw Error("original failed child omitted");
        if(Object.values(kept).some(r=>r.bytes>limits.maximum_selected_member_bytes))throw Error("original per-file limit");
        return {original_count:Object.keys(map).length,selected_count:Object.keys(kept).length,selected_bytes:Object.values(kept).reduce((n,r)=>n+r.bytes,0)};
    }
    const actualRows=sourceRows.complete_selected_file_rows;
    const dataReview=auditRows(actualRows,phase,contract.limits);
    need(dataReview.original_count===77&&dataReview.selected_count===75&&dataReview.selected_bytes===6605222,"actual original77 strict data partition review");
    const failures=[];
    function reject(label, mutate) {
        const rows=JSON.parse(JSON.stringify(actualRows)),p=JSON.parse(JSON.stringify(phase)),limits=JSON.parse(JSON.stringify(contract.limits));
        mutate(rows,p,limits);
        let reason=null;try{auditRows(rows,p,limits);}catch(e){reason=String(e);}
        need(reason!==null,"specific scope mutation rejected "+label);failures.push({label,rejected:true,complete_error:reason});
    }
    reject("missing whole original failed child stderr",rows=>rows.splice(rows.findIndex(r=>r.path===cfg.first_failed_child.path),1));
    reject("changed oversized journal SHA",rows=>{rows.find(r=>r.size===31844208).sha256="0".repeat(64);});
    reject("changed oversized journal length",rows=>{rows.find(r=>r.size===40473440).size--;});
    reject("third deferred original source",(_,p)=>{const name=Object.keys(oldContract.source_pins)[0];p.complete_deferred_original_scope[name]=cfg.complete_original_scope[name];});
    reject("phase scope drops an original required report",(_,p)=>{delete p.complete_phase_scope[oldContract.required_members[0]];});
    reject("per-member bound raised",(_,__,limits)=>{limits.maximum_selected_member_bytes++;});
    reject("selected-total bound raised",(_,__,limits)=>{limits.maximum_selected_total_bytes++;});
    return {schema:"heptatorch.public.dtype-child-failure-phase75-finite-source-review.v1",
      status:"PASS_SOURCE_AND_ACTUAL_SCOPE_DATA_ONLY_NEW_RECEIVER_PENDING",
      checks:checks.length,complete_checks:checks,
      complete_original_function_identity_rows:Object.entries(oldDefs).map(([name,s])=>({name,parent:U.identity(s),current:U.identity(newDefs[name]),entire_bytes_unchanged:s===newDefs[name]})),
      complete_original_contract_limits:oldContract.limits,complete_phase_contract_limits:contract.limits,
      complete_actual_selection_review:dataReview,specific_data_rejections:failures,
      complete_workflow_step_names:stepNames,complete_production_identities:built.complete_file_identities,
      whole_prior_manifest_reference_count:25,failed_child_identity:cfg.first_failed_child,
      original77_failure_preserved:true,two_complete_journals_pending:true,
      ZIP_received:false,Python_executed:false,native_reexecuted:false,Torch_reexecuted:false,
      archived_code_executed:false,public_dtype_qualified:false,refs_written:false};
}
