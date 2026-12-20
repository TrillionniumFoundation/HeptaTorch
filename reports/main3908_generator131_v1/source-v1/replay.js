async function replayMain3908Generator131Ready(ready,readBlob,U){
  function need(ok,why){if(!ok)throw Error("Generator131 source replay: "+why)}
  const received=[],cache=new Map();
  async function read(row,label){
    const sha=row.blob_sha||row.blob;need(/^[0-9a-f]{40}$/.test(sha),"fixed complete blob "+label);
    let raw=cache.get(sha);
    if(raw===undefined){raw=await readBlob(sha);need(typeof raw==="string","whole raw string "+label);cache.set(sha,raw)}
    const got=U.identity(raw);need(got.bytes===row.bytes&&got.sha256===row.sha256,"whole bytes/SHA "+label);
    received.push({label,blob_sha:sha,...got});return raw;
  }
  need(ready.schema==="heptatorch.main3908.generator131.source-ready.v1"&&ready.native_execution_enabled===false,"disabled fixed source Ready");
  const inputRaw=await read(ready.inputs.review_input,"complete review input"),input=JSON.parse(inputRaw);
  const program=await read(ready.inputs.reviewer,"complete finite reviewer");
  const expected=await read(ready.inputs.expected_review,"complete expected finite result");
  const reviewer=new Function(program+";return reviewMain3908Generator131Sources;")();
  const result=reviewer(input,U),observed=JSON.stringify(result,null,2)+"\n";
  need(observed===expected,"complete finite source result byte-for-byte");
  const rosterRaw=await read(ready.production_roster,"complete production roster"),roster=JSON.parse(rosterRaw);
  need(roster.schema==="heptatorch.main3908.generator131.production-roster.v1"&&roster.files.length===19,"exact19 production files");
  const byName={};for(const row of roster.files){
    need(row.path.startsWith(ready.namespace+"/"),"new independent namespace");
    const local=row.path.slice(ready.namespace.length+1);need(!Object.hasOwn(byName,local),"unique production path");
    const raw=await read(row,row.path);byName[local]=raw;
    need(raw===(local==="contract.json"?input.complete_contract:input.complete_sources[local]),"full reviewed production bytes "+local);
  }
  need(Object.keys(byName).length===Object.keys(input.complete_sources).length+1,"complete production population");
  const contract=JSON.parse(byName["contract.json"]);
  need(contract.native_execution_enabled===false&&contract.actual_source_qualification===null,"native remains disabled");
  const corrections=await read(ready.inputs.correction_history,"full original failures and narrow corrections");
  const history=JSON.parse(corrections);
  const generator=await read(ready.inputs.patch_generator,"complete patch generator");
  need(generator===input.complete_patch_generator,"whole patch generator bound");
  const T=new Function(generator+";return createMain3908Generator131PatchTools;")()(U);
  const correction=history.complete_exporter_correction.complete_ledger;
  need(JSON.stringify(T.apply(correction.complete_before,correction.edits))===JSON.stringify(correction),"whole exporter interface correction exact forward and inverse");
  need(correction.complete_after===byName["common.py"],"correction reaches current common");
  need(history.complete_author_anchor_failure.production_changed===false,"author exact-anchor failure retained without native execution");
  const original740=ready.original740_sources;
  for(const [name,row] of Object.entries(original740)){
    const raw=await read(row,"original740 "+name);
    need(raw===input.complete_original740[name],"complete original740 before-image "+name);
  }
  const stable=received.slice().sort((a,b)=>a.label.localeCompare(b.label)||a.blob_sha.localeCompare(b.blob_sha));
  return {schema:"heptatorch.main3908.generator131.whole-source-replay.v1",
    status:"PASS_COMPLETE_DISABLED_SOURCE_REPLAY_ONLY",complete_review:result,
    whole_review_identity:U.identity(observed),complete_production_roster:roster,
    whole_correction_history:U.identity(corrections),complete_read_roster:stable,
    unique_complete_inputs:cache.size,production_files:19,source_checks:result.checks,
    actual_Python_executed:false,actual_native_executed:false,actual_Torch_executed:false,
    native_execution_enabled:false,actual_source_receipt:null,qualification:"HOLD"};
}
