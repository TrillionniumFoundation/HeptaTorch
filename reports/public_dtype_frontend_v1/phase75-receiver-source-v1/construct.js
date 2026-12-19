function buildDtypePhase75(input, U) {
    const checks = [];
    const need = (ok, label) => { if (!ok) throw Error(label); checks.push(label); };
    const rawJSON = x => JSON.stringify(x, null, 2) + "\n";
    const clone = x => JSON.parse(JSON.stringify(x));
    const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
    const cfg = input.complete_phase_spec;
    const oldNS = cfg.original_namespace, ns = cfg.namespace;
    const old = input.complete_parent_files;
    const parentDriver = old[oldNS+"/receive.py"];
    const parentContractRaw = old[oldNS+"/contract.json"];
    const parentContract = JSON.parse(parentContractRaw);
    const parentLock = JSON.parse(old[oldNS+"/source-lock.json"]);
    const priorSelection = JSON.parse(input.complete_prior_selection_raw);
    const priorHost = JSON.parse(input.complete_prior_host_receipt_raw);
    need(same(U.identity(parentDriver), {bytes:34809,sha256:"8f6cfb41eee0398e749d0958cbfee96a2050d9f82f810b4bd2437ef6ed595310"}), "complete fixed parent receiver");
    need(same(U.identity(parentContractRaw), {bytes:35786,sha256:"b4f1e2441b97ae0cadf0bfb1d55f0e593f6b158b15e395df42ced3572ba74c96"}), "complete fixed parent contract");
    need(U.identity(input.complete_prior_selection_raw).sha256 === cfg.actual_original_selection.sha256
      && U.identity(input.complete_prior_selection_raw).bytes === cfg.actual_original_selection.bytes, "actual complete 77-file reproduction identity");
    need(U.identity(input.complete_prior_host_receipt_raw).sha256 === cfg.actual_original_host_receipt.sha256
      && U.identity(input.complete_prior_host_receipt_raw).bytes === cfg.actual_original_host_receipt.bytes, "actual complete failed 11-file receipt identity");
    need(same(parentContract.limits,cfg.unchanged_limits), "every original limit unchanged");
    const original = {};
    for (const row of priorSelection.complete_selected_file_rows) {
        need(!Object.hasOwn(original,row.path), "unique original scope "+row.path);
        original[row.path]={bytes:row.size,sha256:row.sha256};
    }
    need(same(original,cfg.complete_original_scope), "all 77 actual file identities retain exact order and values");
    const deferred = Object.fromEntries(priorSelection.complete_oversize_rows.map(r=>[r.path,{bytes:r.size,sha256:r.sha256}]));
    need(same(deferred,cfg.complete_deferred_original_scope) && Object.keys(deferred).length===2, "only two actual fixed oversized journals");
    const selected = Object.fromEntries(Object.entries(original).filter(([p])=>!Object.hasOwn(deferred,p)));
    need(same(selected,cfg.complete_phase_scope) && Object.keys(selected).length===75
      && Object.values(selected).reduce((n,r)=>n+r.bytes,0)===6605222, "complete phase75 identity and byte census");
    need(Object.values(original).reduce((n,r)=>n+r.bytes,0)===78922870 && Object.keys(original).length===77, "entire original77 byte census");
    for (const [p,pin] of Object.entries(parentContract.source_pins)) need(same(selected[p],pin), "original source pin retained "+p);
    for (const p of parentContract.required_members) need(Object.hasOwn(selected,p), "whole required original report retained "+p);
    need(same(selected[cfg.first_failed_child.path],{bytes:cfg.first_failed_child.bytes,sha256:cfg.first_failed_child.sha256}), "complete actual failed child stderr retained");
    need(Object.values(selected).every(r=>r.bytes<=parentContract.limits.maximum_selected_member_bytes)
      && Object.values(selected).reduce((n,r)=>n+r.bytes,0)<=parentContract.limits.maximum_selected_total_bytes
      && Object.keys(selected).length<=parentContract.limits.maximum_export_files, "phase75 satisfies unchanged original limits");
    need(same(priorSelection.original_predicates,{file_count:true,individual_size:false,total_size:false}), "original77 refusal remains explicit");
    const manifestParts=priorHost.complete_part_storage.filter(r=>r.path==="original-manifest.json");
    need(same(manifestParts,cfg.manifest_complete_prior_parts), "every complete earlier manifest part reference preserved");
    let cursor=0;
    for (let i=0;i<manifestParts.length;i++) {
        const p=manifestParts[i];
        need(p.index===i&&p.start===cursor&&p.end-p.start===p.raw_identity.bytes&&p.raw_identity.bytes>0&&p.raw_identity.bytes<=675000, "prior manifest contiguous part "+i);
        cursor=p.end;
    }
    need(cursor===cfg.manifest_identity.bytes && same(priorSelection.manifest_identity,cfg.manifest_identity), "earlier entire manifest exact EOF and whole identity");
    const files={}, mappings=[];
    for (const [path,pin] of Object.entries(parentContract.complete_fixed_inputs)) {
        need(same(U.identity(old[path]),pin), "complete unchanged parent input "+path);
        const next=ns+path.slice(oldNS.length);
        files[next]=old[path];mappings.push({parent_path:path,current_path:next,identity:pin,entire_bytes_unchanged:true});
    }
    files[ns+"/prior-selection-reproduction.json"]=input.complete_prior_selection_raw;
    files[ns+"/prior-receiver-result.json"]=input.complete_prior_host_receipt_raw;
    const contract=clone(parentContract);
    contract.schema="heptatorch.public.dtype-child-failure-phase75-receive.v1";
    contract.complete_fixed_inputs=Object.fromEntries(Object.entries(files).map(([p,s])=>[p,U.identity(s)]));
    contract.phase={
        id:"phase75-original77-two-large-success-journals-deferred",
        original_selected_count:77,original_selected_bytes:78922870,
        phase_selected_count:75,phase_selected_bytes:6605222,
        manifest_identity:cfg.manifest_identity,
        complete_original_scope:cfg.complete_original_scope,
        complete_phase_scope:cfg.complete_phase_scope,
        complete_deferred_original_scope:cfg.complete_deferred_original_scope,
        first_failed_child:cfg.first_failed_child,
        complete_prior_manifest_parts:cfg.manifest_complete_prior_parts,
        prior_receiver:cfg.original_receiver,
        prior_selection_identity:U.identity(input.complete_prior_selection_raw),
        prior_host_identity:U.identity(input.complete_prior_host_receipt_raw),
        prior_host_receipt:cfg.actual_original_host_receipt,
        prior_selection_receipt:cfg.actual_original_selection,
        parent_receiver_source_publication:cfg.original_receiver_source_publication,
        original_failure_publication:cfg.published_original_failure,
        parent_receiver_source:U.identity(parentDriver),
        parent_contract:U.identity(parentContractRaw),
        original77_gate_still_fails:true,original77_scope_complete:false,
        two_deferred_journals_full_bytes_received:false,
        manifest_reference_policy:"fresh complete ZIP member/CRC/SHA/TAR verification; full manifest cached outside export and bound to all fixed prior full-byte parts",
        public_dtype_qualified:false
    };
    files[ns+"/contract.json"]=rawJSON(contract);
    let driver=parentDriver, edits=[];
    function replace(before, after, label, count=1) {
        const occurrences=driver.split(before).length-1;
        need(before.length>0&&occurrences===count,"unique exact edit "+label);
        const prior=driver;
        const positions=[];let at=0;
        while((at=prior.indexOf(before,at))!==-1){positions.push(at);at+=before.length;}
        driver=driver.split(before).join(after);
        edits.push({label,before,after,occurrences,original_positions:positions,whole_before:U.identity(prior),whole_after:U.identity(driver)});
    }
    replace('"""Recover complete original dtype child failure bytes without rerunning any producer."""',
      '"""Receive fixed phase75 dtype failure bytes; original77 refusal and deferred journals remain."""',"explicit phase-only module scope");
    replace(oldNS,ns,"independent namespace",driver.split(oldNS).length-1);
    replace('CONTRACT_SHA256 = "'+U.identity(parentContractRaw).sha256+'"',
      'CONTRACT_SHA256 = "'+U.identity(files[ns+"/contract.json"]).sha256+'"',"source-owned phase contract pin");
    replace('"heptatorch.public.dtype-child-failure-source-lock.v1"',
      '"heptatorch.public.dtype-child-failure-phase75-source-lock.v1"',"new independent source lock schema");
    replace("def receive_archive(D, Z, contract, zip_path, output):",
      input.complete_phase_functions+"def receive_archive(D, Z, contract, zip_path, output, cache):","three explicit phase functions and cache argument");
    replace('    manifest = D.parse_json(manifest_raw)\n    members = D.member_table(manifest, contract)',
      '    need(identity(manifest_raw) == contract["phase"]["manifest_identity"],\n         "complete fresh original manifest identity fixed by the actual prior receipt")\n    manifest = D.parse_json(manifest_raw)\n    members = D.member_table(manifest, contract)',"whole actual manifest pin before member selection");
    replace('    write_raw(output / "original-manifest.json", manifest_raw)\n    write_raw(output / "original-SHA256SUMS", sums)\n    selected = selected_names(contract, members)',
      '    manifest_reference = save_manifest_reference(contract, manifest_raw, cache, output)\n    write_raw(output / "original-SHA256SUMS", sums)\n    selected, selection = selected_phase_names(contract, members, output)',"whole cache/reference and exact unchanged-bound phase selection");
    replace('    zip_after = stable_digest(zip_path, contract["zip"], zip_physical)\n    report = dict(schema="heptatorch.public.dtype-child-failure-complete-archive.v1",\n        status="PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_SELECTED_BYTES_ONLY",',
      '    manifest_after, manifest_state = stable(cache / "original-manifest.json",\n        contract["phase"]["manifest_identity"], limits["maximum_manifest_bytes"])\n    need(manifest_after == manifest_raw\n         and manifest_state == manifest_reference["current_manifest"]["physical"],\n         "entire fresh cached manifest remains unchanged through complete TAR reception")\n    del manifest_after\n    zip_after = stable_digest(zip_path, contract["zip"], zip_physical)\n    report = dict(schema="heptatorch.public.dtype-child-failure-complete-archive.v1",\n        status="PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_EXACT_PHASE75_BYTES_ONLY",\n        phase_scope=phase_scope(contract),\n        complete_phase_selection=identity(stable(output / "phase-selection.json")[0]),\n        complete_original_manifest_reference=identity(\n            stable(output / "original-manifest-reference.json")[0]),',"final full manifest/ZIP readback and explicit phase scope");
    replace('def export_complete(D, contract, output):\n    limits = contract["limits"]',
      'def export_complete(D, contract, output):\n    limits = contract["limits"]\n    need(not (output / "original-manifest.json").exists(),\n         "the complete original manifest uses its fixed prior byte reference and separate fresh cache")',"no repeated full manifest in bounded export");
    replace('    inventory = dict(schema="heptatorch.public.dtype-child-failure-export.v1",\n        original_run=contract["original"],',
      '    inventory = dict(schema="heptatorch.public.dtype-child-failure-export.v1",\n        phase_scope=phase_scope(contract),\n        original_run=contract["original"],',"complete inventory declares exact partial scope");
    replace('        status="COMPLETE_ORIGINAL_FAILURE_BYTES_EXPORTED",',
      '        status="COMPLETE_PHASE75_FAILURE_BYTES_EXPORTED_ORIGINAL77_INCOMPLETE",\n        phase_scope=phase_scope(contract),',"complete phase export never claims original77 completion");
    replace('        manifest, members, archive = receive_archive(D, Z, contract, zip_path, output)',
      '        manifest, members, archive = receive_archive(D, Z, contract, zip_path, output, cache)',"actual cache parameter at receive call");
    replace('            status="COMPLETE_ORIGINAL_BYTES_READY_FOR_BOUNDED_EXPORT",',
      '            status="COMPLETE_PHASE75_BYTES_READY_FOR_BOUNDED_EXPORT_ORIGINAL77_INCOMPLETE",\n            phase_scope=phase_scope(contract),',"bounded result retains deferred original77 status");
    replace('    print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_DTYPE_FAILURE_BYTE_RECEIPT_ONLY",',
      '    print(json.dumps(dict(status="PASS_EXACT_PHASE75_DTYPE_FAILURE_BYTE_RECEIPT_ONLY",\n        phase_scope=phase_scope(contract),',"final phase-only status");
    let inverse=driver;
    for (let i=edits.length-1;i>=0;i--) {
        const e=edits[i];
        need(same(U.identity(inverse),e.whole_after),"reverse entire input "+e.label);
        let restored="", at=0, delta=0;
        for (const pos of e.original_positions) {
            const current=pos+delta;
            need(inverse.slice(current,current+e.after.length)===e.after,"reverse coordinate "+e.label+" "+pos);
            restored+=inverse.slice(at,current)+e.before;at=current+e.after.length;
            delta+=e.after.length-e.before.length;
        }
        inverse=restored+inverse.slice(at);
        need(same(U.identity(inverse),e.whole_before),"reverse entire output "+e.label);
    }
    need(inverse===parentDriver,"every complete parent receiver byte recovered");
    files[ns+"/receive.py"]=driver;
    files[ns+"/README.md"]=input.complete_README;
    const lock={schema:"heptatorch.public.dtype-child-failure-phase75-source-lock.v1",
        files:Object.fromEntries(Object.entries(files).map(([p,s])=>[p,U.identity(s)])),archived_code_executed:false};
    files[ns+"/source-lock.json"]=rawJSON(lock);
    let workflow=old[cfg.original_workflow], workflowEdits=[];
    function wfReplace(before,after,label,count=1) {
        need(workflow.split(before).length-1===count,"exact workflow edit "+label);
        const preceding=workflow;workflow=workflow.split(before).join(after);
        workflowEdits.push({label,before,after,occurrences:count,whole_before:U.identity(preceding),whole_after:U.identity(workflow)});
    }
    wfReplace(oldNS,ns,"whole independent namespace",workflow.split(oldNS).length-1);
    wfReplace("hia-public-dtype-child-failure-receive","hia-public-dtype-child-failure-phase75-receive","workflow trigger/concurrency path",workflow.split("hia-public-dtype-child-failure-receive").length-1);
    wfReplace("hia-public-dtype-child-failure/","hia-public-dtype-child-phase75-failure/","separate receipt output root",1);
    wfReplace("hia-public-dtype-child-failure-cache","hia-public-dtype-child-phase75-failure-cache","separate ZIP and manifest cache root",1);
    wfReplace("          name: hia-public-dtype-child-failure-${{","          name: hia-public-dtype-child-phase75-failure-${{","separate artifact name",1);
    wfReplace("          path: ${{ runner.temp }}/hia-public-dtype-child-failure\n","          path: ${{ runner.temp }}/hia-public-dtype-child-phase75-failure\n","separate uploaded output root",1);
    wfReplace(U.identity(old[oldNS+"/source-lock.json"]).sha256,U.identity(files[ns+"/source-lock.json"]).sha256,"complete new source lock pin",2);
    wfReplace('"heptatorch.public.dtype-child-failure-source-lock.v1"','"heptatorch.public.dtype-child-failure-phase75-source-lock.v1"',"source compile schema");
    wfReplace("name: Receive fixed public dtype child failure bytes","name: Receive fixed phase75 public dtype child failure bytes","workflow scope");
    wfReplace("      - name: Receive the fixed original ZIP and every complete original child diagnostic byte",
      "      - name: Receive the complete original ZIP and exact phase75 child diagnostics","phase selection step");
    wfReplace("This is a read-only receipt of run 50498801739 step28 failure.",
      "This is a read-only phase75 receipt of run 50498801739 step28 failure. The original77 selection remains incomplete; both large successful argument journals are deferred with complete fixed identities.","summary never reclassifies original77 failure");
    let wfInverse=workflow;
    for(let i=workflowEdits.length-1;i>=0;i--){
        const e=workflowEdits[i];
        need(same(U.identity(wfInverse),e.whole_after),"workflow inverse input "+e.label);
        need(wfInverse.split(e.after).length-1===e.occurrences,"workflow reverse occurrences "+e.label);
        wfInverse=wfInverse.split(e.after).join(e.before);
        need(same(U.identity(wfInverse),e.whole_before),"workflow inverse output "+e.label);
    }
    need(wfInverse===old[cfg.original_workflow],"entire original workflow recovered");
    files[cfg.workflow]=workflow;
    need(Object.keys(files).length===21 && Object.keys(lock.files).length===19,"all 21 production files and 19 locked inputs");
    need(same(contract.limits,parentContract.limits),"all original numeric limits survive final assembly");
    return {schema:"heptatorch.public.dtype-child-failure-phase75-construction.v1",
      status:"PASS_SOURCE_CONSTRUCTION_ONLY_ACTUAL_PHASE75_PENDING",
      complete_files:files,complete_file_identities:Object.fromEntries(Object.entries(files).map(([p,s])=>[p,U.identity(s)])),
      complete_parent_to_current_input_mapping:mappings,complete_driver_edits:edits,complete_workflow_edits:workflowEdits,
      complete_parent_receiver:parentDriver,complete_parent_contract:parentContractRaw,
      complete_phase_spec:cfg,source_checks:checks.length,checks,
      entire_driver_forward_and_inverse:true,entire_workflow_forward_and_inverse:true,
      original_limits_unchanged:true,original77_failure_preserved:true,
      source_only:true,Python_executed:false,ZIP_received:false,archived_code_executed:false,
      native_reexecuted:false,Torch_reexecuted:false,public_dtype_qualified:false,refs_written:false};
}
