function prepareTensor3908OriginalReceiptDriver(input,U){
  const checks=[],edits=[];
  function need(v,label){if(!v)throw Error("Tensor3908 receipt derivation: "+label);checks.push(label);}
  function replace(source,before,after,label){need(typeof before==="string"&&before.length>0,"nonempty edit "+label);const parts=source.split(before);need(parts.length===2,"unique complete edit "+label);const at=parts[0].length;edits.push({ordinal:edits.length,label,offset:at,before,after});return parts[0]+after+parts[1];}
  function func(raw,name){const m=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)];const i=m.findIndex(r=>r[1]===name);need(i>=0,"complete parent function "+name);return raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length);}
  const parent=input.parent_receiver,controller=input.original_controller;
  need(U.identity(parent).bytes===11828&&U.identity(parent).sha256==="2cef37fbdce73385d987b187016ffa90f474b4c75dcd45746376993183788df4","whole fixed previously reviewed parent receiver");
  need(U.identity(controller).bytes===44356&&U.identity(controller).sha256==="08f4b831f63da8273513e3724547c096ae7e26ca3600be352ec8d3556f60b171","whole unchanged original controller");
  let official=func(controller,"official"),officialEdits=[];
  function orepl(before,after,label){const p=official.split(before);need(p.length===2,"official one exact edit "+label);officialEdits.push({label,offset:p[0].length,before,after});official=p[0]+after+p[1];}
  orepl("def official(D, contract, token, output, label):\n","def official(R, D, contract, token, output, label):\n    stable, save = R.stable, R.save\n","local unchanged physical reader and report writer");
  orepl('fixed["path"], fixed["event"], "completed", "failure")','fixed["path"], fixed["event"], fixed["run_status"], fixed["run_conclusion"])',"fixed actual whole run conclusion");
  orepl('"the exact original completed failed attempt and whole job list"','"the exact complete original attempt and whole job list"',"actual wording");
  orepl('and job["status"] == "completed" and job["conclusion"] == "failure",\n         "the exact original failed job")','and job["status"] == fixed["run_status"] and job["conclusion"] == fixed["run_conclusion"],\n         "the exact original completed job")',"fixed actual whole job conclusion");
  orepl('need(len(failures) == 1 and failures[0]["number"] == fixed["failure_step"],\n         "the original step44 baseline refusal remains a failure")','need([row["number"] for row in failures] == fixed["failure_steps"]\n         and [{key: row[key] for key in ("number", "name", "status", "conclusion")}\n              for row in job["steps"]] == fixed["complete_steps"],\n         "every original step name, state, conclusion and failure remains exact")',"all actual original steps and failures");
  orepl('"the fixed original artifact identity and originating failed run"','"the fixed original artifact identity and originating completed run"',"originating actual wording");
  let inverseOfficial=official;for(let i=officialEdits.length-1;i>=0;i--){const e=officialEdits[i];need(inverseOfficial.slice(e.offset,e.offset+e.after.length)===e.after,"official reverse exact "+i);inverseOfficial=inverseOfficial.slice(0,e.offset)+e.before+inverseOfficial.slice(e.offset+e.after.length);}
  need(inverseOfficial===func(controller,"official"),"complete original official function restored");
  const selection=String.raw`
def select_original_members(contract, members):
    prefixes = contract["selected_prefixes"]
    exact = contract["selected_exact_paths"]
    need(prefixes == [
        "runner-temp/hia-public-tensor-main3908-frontend/",
        "runner-temp/hia-public-tensor-main3908-native-launcher/"],
        "the two complete original Tensor application and launcher subtrees")
    need(exact == [
        "runner-temp/hia-public-dtype-frontend/qualification.json",
        "runner-temp/hia-public-tensor-main3908-native/public-cli.json"],
        "the original prerequisite and complete public launcher report")
    selected = sorted(name for name, row in members.items()
                      if row["kind"] == "file" and
                      (any(name.startswith(prefix) for prefix in prefixes) or name in exact))
    need(selected and len(selected) == len(set(selected))
         and set(contract["required_members"]) <= set(selected),
         "complete original reports and all journal, wire, Owner and observation bytes")
    for prefix in prefixes:
        need(any(name.startswith(prefix) for name in selected),
             "both complete original subtrees are present")
    need(set(exact) <= set(selected), "both independently required original whole reports")
    return selected

`;
  let source=parent;
  source=replace(source,'"""Receive the complete fixed failed Autograd subtree without executing its code."""','"""Receive the fixed ordinary Tensor3908 reports and complete journals without execution."""',"module purpose");
  for(const [before,after,label]of [
    ['"Autograd533 original receiver: "','"Tensor3908 original receiver: ',"error namespace"],
    ['"autograd533_"','"tensor3908_receipt_"',"isolated module namespace"],
    ['"heptatorch.autograd533.receiver-source-lock.v1"','"heptatorch.public.tensor3908.receiver-source-lock.v1"',"source-lock schema"]
  ])source=replace(source,before,after,label);
  source=replace(source,"def receive(R, D, Z, contract, output, cache):",official+selection+"def receive(R, D, Z, contract, output, cache):","complete independently bound official and exact subtree selector");
  source=replace(source,'before = R.official(D, contract, token, output, "before")','before = official(R, D, contract, token, output, "before")',"complete current before official");
  source=replace(source,'selected = sorted(name for name, row in members.items()\n                      if name.startswith(contract["selected_prefix"]) and row["kind"] == "file")\n    need(selected and set(contract["required_members"]) <= set(selected),\n         "complete original failed application, Owner, request, stdout and stderr")','selected = select_original_members(contract, members)',"exact all journal and report population");
  source=replace(source,'schema="heptatorch.autograd533.complete-subtree-selection.v1",\n        original_prefix=contract["selected_prefix"]','schema="heptatorch.public.tensor3908.complete-subtree-selection.v1",\n        original_prefixes=contract["selected_prefixes"], original_exact_paths=contract["selected_exact_paths"]',"explicit complete source scope");
  source=replace(source,'after = R.official(D, contract, token, output, "after")','after = official(R, D, contract, token, output, "after")',"complete current after official");
  source=replace(source,'schema="heptatorch.autograd533.complete-original-subtree-receipt.v1",\n        status="PASS_COMPLETE_ORIGINAL_AUTOGRAD_FAILURE_BYTES_ONLY"','schema="heptatorch.public.tensor3908.complete-original-subtree-receipt.v1",\n        status="PASS_COMPLETE_ORIGINAL_TENSOR3908_REPORT_BYTES_ONLY"',"transport-only current status");
  source=replace(source,'selected_prefix=contract["selected_prefix"], complete_selected_files=received','selected_prefixes=contract["selected_prefixes"], selected_exact_paths=contract["selected_exact_paths"],\n        complete_selected_files=received',"complete actual selection fields");
  source=replace(source,'Torch_reexecuted=False, autograd_qualified=False)','Torch_reexecuted=False, public_tensor_qualified=False)',"no qualification transfer");
  source=replace(source,'need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated','need(__debug__ and sys.implementation.name == "cpython"\n         and sys.version_info[:2] == (3, 12) and sys.flags.isolated',"explicit existing CPython host requirement");
  source=replace(source,'contract["schema"] == "heptatorch.public.tensor-autograd533-failure-receive.v1"','contract["schema"] == "heptatorch.public.tensor3908-original-receive.v1"',"fixed current contract schema");
  source=replace(source,'"exact repository, source branch and fixed original failed run"','"exact repository, source branch and fixed original completed run"',"fixed actual provenance");
  source=replace(source,'temp / "hia-autograd533-original-receipt"','temp / "hia-public-tensor3908-original-receipt"',"isolated output");
  source=replace(source,'temp / "hia-autograd533-original-cache"','temp / "hia-public-tensor3908-original-cache"',"isolated cache");
  source=replace(source,'native_reexecuted=False, autograd_qualified=False), sort_keys=True)','native_reexecuted=False, public_tensor_qualified=False), sort_keys=True)',"summary transport-only");
  source=replace(source,'status="FAIL_ORIGINAL_AUTOGRAD_RECEIPT"','status="FAIL_ORIGINAL_TENSOR3908_RECEIPT"',"complete receive failure");
  source=replace(source,'native_reexecuted=False, autograd_qualified=False))','native_reexecuted=False, public_tensor_qualified=False))',"failure transport-only");
  let reverse=source;for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"reverse exact edit "+i);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
  need(reverse===parent,"complete exact parent driver reverse recovery");
  const unchanged=[
    'raw, physical = R.stable(path, contract["zip"], contract["limits"]["whole_ZIP_bytes"])',
    'rows, geometry = Z.zip_directory(raw, contract["ZIP_members"],',
    'whole_zip = Z.whole_zip(raw, contract["ZIP_members"],',
    'tar = D.parse_tar(archive, manifest, members, visitor)',
    'final_zip = R.stable_digest(path, contract["zip"], physical)',
    'need(before == after, "all original official job and artifact fields unchanged")',
    'return R.export_complete(D, contract, output)',
    'and total <= contract["limits"]["maximum_selected_total_bytes"]',
    'and all(members[name]["size"] <= contract["limits"]["maximum_selected_member_bytes"]',
    'len(selected) <= contract["limits"]["maximum_export_files"] - 20'
  ];for(const text of unchanged)need(parent.includes(text)&&source.includes(text),"unchanged strict archive and export guard "+text);
  return {schema:"heptatorch.public-tensor3908.receiver-driver-preparation.v1",status:"SOURCE_ONLY_FIXED_ACTUAL_ARCHIVE_BINDING_PENDING",
    complete_parent:parent,complete_current:source,complete_edits:edits,
    complete_original_official:func(controller,"official"),complete_current_official:official,complete_official_edits:officialEdits,
    parent_identity:U.identity(parent),current_identity:U.identity(source),checks,check_count:checks.length,
    actual_terminal_metadata:null,actual_archive_read:false,Python_executed:false,native_reexecuted:false,public_tensor_qualified:false};
}
