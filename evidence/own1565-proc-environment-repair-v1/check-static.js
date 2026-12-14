return function verifyRepairDraft(modules,workflow,U){
  function need(v,m){if(!v)throw Error(m);}
  function same(a,b){return U.canonical(a)===U.canonical(b);}
  const lock=JSON.parse(modules["source-lock.json"]);
  need(lock.schema==="heptatorch.own1565.proc-environment-repair-source-lock.v1","lock schema");
  need(same(Object.keys(lock.files).sort(),Object.keys(modules).filter(n=>n!=="source-lock.json").sort()),"all exact input leaves");
  for(const [name,pin] of Object.entries(lock.files))need(same(U.pin(modules[name]),pin),"complete input pin "+name);
  const d=JSON.parse(modules["common-complete-inverse.json"]),e=d.edits;
  need(e.length===1&&d.before.text.split(e[0].before).length===2
    &&d.after.text.split(e[0].after).length===2
    &&d.before.text.replace(e[0].before,e[0].after)===d.after.text
    &&d.after.text.replace(e[0].after,e[0].before)===d.before.text
    &&d.after.text===modules["ci_common.py"],"sole proc_text whole inverse");
  for(const side of [d.before,d.after])need(same(U.pin(side.text),{bytes:side.bytes,sha256:side.sha256,git_blob_sha1:side.git_blob_sha1}),"whole common pin");
  const funcs=s=>Object.fromEntries([...s.matchAll(/^def (\w+)\(/gm)].map((m,i,all)=>[m[1],s.slice(m.index,i+1<all.length?all[i+1].index:s.length)]));
  const a=funcs(d.before.text),b=funcs(d.after.text);
  need(Object.keys(a).length===24&&same(Object.keys(a),Object.keys(b)),"complete24 common function names");
  need(same(Object.keys(a).filter(k=>a[k]!==b[k]),["proc_text"]),"23 complete functions unchanged");
  const consumers=JSON.parse(modules["witness-and-installer-complete-inverses.json"]).modules;
  need(consumers.length===2,"two pin-only consumers");
  for(const m of consumers){
    need(m.edits.length===1&&m.edits[0].before===d.before.sha256&&m.edits[0].after===d.after.sha256,
      "only common SHA consumer change");
    need(m.before.text.replace(m.edits[0].before,m.edits[0].after)===m.after.text
      &&m.after.text.replace(m.edits[0].after,m.edits[0].before)===m.before.text
      &&m.after.text===modules[m.name],"complete consumer inverse "+m.name);
  }
  need(workflow.includes("branches: ['codex/hia-native-20261210-closure']")
    &&!workflow.includes("workflow_dispatch")&&!workflow.includes("\n  pull_request:")
    &&workflow.includes("--lock-sha256 "+U.pin(modules["source-lock.json"]).sha256),"branch-only exact lock binding");
  for(const value of ["--property=CPUQuota=100%","--property=MemoryMax=536870912","--property=MemorySwapMax=0",
    "--property=RuntimeMaxSec=300","--property=KillMode=control-group","--wait --pipe --collect"])
    need(workflow.includes(value),"actual bounded launcher "+value);
  for(const n of ["run_repair_validation.py","runtime_probe.py"])
    need(modules[n].includes(d.after.sha256),"exact new common identity "+n);
  need(modules["run_repair_validation.py"].includes('first["runtime"]["compatibility"] == last["runtime"]["compatibility"]')
    &&modules["run_repair_validation.py"].includes('strict complete repaired environment compatibility equality'),
    "whole new compatibility comparison retained");
  need(modules["runtime_probe.py"].includes('module.runtime_identity(None, output)')
    &&modules["runtime_probe.py"].includes('module.C.proc_text.__globals__["open"] = RecordedFile')
    &&modules["runtime_probe.py"].includes('self.stream = builtins.open(path, mode, buffering=buffering)')
    &&modules["runtime_probe.py"].includes('complete_runtime(output, lock["files"]["environment_witness.py"])'),
    "unchanged actual runtime code with pass-through read trace and before-exec complete pin");
  const baseline=JSON.parse(modules["baseline.json"]);
  need(baseline.original_conclusion==="failure"&&baseline.original_mapped_set_has_no_EOF_proof===true
    &&baseline.minimum_free_bytes===17179869184
    &&baseline.original_product_SCOPE_unchanged.product_rerun===false,"historical and resource boundary");
  const original=JSON.parse(modules["original-artifact-members.json"]);
  need(original.files.length===23&&original.total_bytes===2074596
    &&U.pin(modules["original-artifact.zip.base64"]).sha256==="a33353cb1c158c6bc3b635cf218952a1465a9cb24c0bb746e425b8006eb8b27f",
    "complete previously verified carrier and all23 members");
  return{schema:"heptatorch.own1565.proc-environment-repair-static-check.v1",
    status:"PASS_COMPLETE_STATIC_TEXT_BINDINGS_ONLY",source_leaves:Object.keys(modules).length,
    source_bytes:Object.values(modules).reduce((n,s)=>n+U.utf8(s).length,0),
    workflow:U.pin(workflow),common_changed_functions:["proc_text"],common_unchanged_functions:23,
    consumer_common_pin_only_changes:2,whole_environment_equality:true,
    original_product_unchanged_and_not_rerun:true,actual_CI:null,Python_AST_executed:false,
    H_executed:false,ref_written:false,dispatch_or_rerun:false};
};