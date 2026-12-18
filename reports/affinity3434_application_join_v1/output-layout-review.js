function reviewJoinOutputCorrection(packet, identity) {
  const checks = [];
  const need = (ok, name, detail = null) => {
    if (!ok) throw new Error(name);
    checks.push({name, pass:true, detail});
  };
  const equal = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const original = packet.complete_original_files;
  const current = packet.complete_files;
  const replay = (ledger, name) => {
    let raw = ledger.complete_original_source;
    need(equal(identity(raw), ledger.input), name+": complete original identity");
    const stages = [];
    for (const [i,e] of ledger.edits.entries()) {
      need(raw.split(e.before).length === 2, name+":"+i+": whole before unique");
      need(raw.indexOf(e.before) === e.offset, name+":"+i+": whole source coordinate");
      need(equal(identity(raw), e.input_identity), name+":"+i+": complete input");
      raw = raw.replace(e.before,e.after);
      need(raw.split(e.after).length === 2, name+":"+i+": whole after unique");
      need(equal(identity(raw),e.output_identity), name+":"+i+": complete output");
      stages.push({index:i,offset:e.offset,before:identity(e.before),after:identity(e.after),
                   input:e.input_identity,output:e.output_identity});
    }
    need(raw === ledger.complete_candidate_source, name+": complete forward byte equality");
    need(equal(identity(raw),ledger.output),name+": complete candidate identity");
    let coordinate=raw, global=raw;
    for (const e of [...ledger.edits].reverse()) {
      need(coordinate.slice(e.offset,e.offset+e.after.length)===e.after,name+": reverse coordinate exact");
      coordinate=coordinate.slice(0,e.offset)+e.before+coordinate.slice(e.offset+e.after.length);
      need(global.split(e.after).length===2,name+": reverse global unique");
      global=global.replace(e.after,e.before);
    }
    need(coordinate===ledger.complete_original_source && global===coordinate,name+": both complete inverses");
    return {input:ledger.input,output:ledger.output,stages,coordinate_inverse:true,global_inverse:true};
  };
  need(packet.complete_author_source_segments.length===8,"original eight authored segments");
  need(packet.complete_author_source_segments.join("")===original["join.py"],"original segments reconstruct original full Python source");
  need(original["join.py"]===packet.complete_output_correction.complete_original_source,"code ledger original binding");
  need(original["README.md"]===packet.complete_readme_correction.complete_original_source,"README ledger original binding");
  const code = replay(packet.complete_output_correction,"output admission");
  const readme = replay(packet.complete_readme_correction,"documentation");
  need(current["join.py"]===packet.complete_output_correction.complete_candidate_source,"current Python byte binding");
  need(current["README.md"]===packet.complete_readme_correction.complete_candidate_source,"current README byte binding");
  const oldMain=original["join.py"].indexOf("\ndef main():\n");
  const newMain=current["join.py"].indexOf("\ndef main():\n");
  need(oldMain>0 && newMain===oldMain && original["join.py"].slice(0,oldMain)===current["join.py"].slice(0,newMain),
       "all complete report/image/count/manifest/summary readers before main remain byte identical");
  need(packet.complete_output_correction.edits.length===2,"only two exact Python edits");
  need(packet.complete_output_correction.edits.every(e=>e.offset>oldMain),"both edits are inside main");
  const fixed = [
    'need(gate_root.is_dir() and output == gate_root / "application-join"',
    'and not output.exists() and not output.is_symlink()',
    'for root in (producer, *roots.values()))',
    'output.mkdir(parents=False, exist_ok=False)',
    '"producer, gate and three actual application roots are distinct and nonoverlapping"',
  ];
  for (const text of fixed) need(current["join.py"].split(text).length===2,"fixed output layout: "+text);
  need(!current["join.py"].includes('output.mkdir(parents=True'),"no creation of parent evidence directories");
  need(current["README.md"].includes('--output "$LEGACY3434_AFFINITY_ROOT/application-join"'),"exact documented CLI output");
  need(current["README.md"].includes("original proof emit list and its budgets are unchanged"),"archive and proof emit scope distinguished");
  const oldManifest=JSON.parse(original["manifest.json"]), manifest=JSON.parse(current["manifest.json"]);
  const oldFiles=oldManifest.files, newFiles=manifest.files;
  delete oldManifest.files; delete manifest.files;
  need(equal(oldManifest,manifest),"all manifest semantic fields remain unchanged");
  need(equal(Object.keys(newFiles),["join.py","README.md"]),"manifest exact two noncircular source pins");
  for(const name of ["join.py","README.md"]) {
    need(equal(oldFiles[name],identity(original[name])),"original manifest complete pin: "+name);
    need(equal(newFiles[name],identity(current[name])),"current manifest complete pin: "+name);
  }
  const manifestCorrection=packet.complete_manifest_correction;
  need(manifestCorrection.complete_original_source===original["manifest.json"] &&
       manifestCorrection.complete_candidate_source===current["manifest.json"],"complete manifest derivation bytes");
  need(equal(manifestCorrection.input,identity(original["manifest.json"])) &&
       equal(manifestCorrection.output,identity(current["manifest.json"])),"complete manifest derivation identities");
  need(packet.production_files.length===3,"exact three production files");
  for(const row of packet.production_files) {
    const name=row.path.slice(row.path.lastIndexOf("/")+1);
    need(row.path==="tools/current_runtime/affinity3434_application_join_v1/"+name,"fixed production namespace: "+name);
    need(equal({bytes:row.bytes,sha256:row.sha256},identity(current[name])),"whole production file: "+name);
    need(row.complete_readback===true && /^[a-f0-9]{40}$/.test(row.blob),"fresh whole blob readback: "+name);
  }
  need(packet.no_runtime_or_bytecode_validation_claim===true,"no Python/native/bytecode execution claim");
  return {schema:"heptatorch.affinity3434.application-join.output-correction-review.v1",
    status:"PASS_COMPLETE_SOURCE_OUTPUT_LAYOUT_CORRECTION_ONLY",
    complete_checks:checks,check_count:checks.length,complete_code_derivation:code,
    complete_readme_derivation:readme,complete_production_files:packet.production_files,
    original_artifact_preserved:packet.supersedes,original_readers_unchanged:true,
    exact_fresh_gate_child:"application-join",only_output_directory_created:true,
    existing_full_gate_archive_includes_output:true,original_fixed_proof_emit_names_unchanged:true,
    Python_executed:false,native_executed:false,Torch_executed:false,
    actual_three_profile_qualification:false};
}