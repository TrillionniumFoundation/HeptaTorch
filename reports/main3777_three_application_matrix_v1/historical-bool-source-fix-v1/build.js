function createCurrent3777BoolHistoricalCheckoutRepair(){
"use strict";

function patchCurrentBoolChecker(ctx) {
 const {s,U,edit,need}=ctx;
 const ns="tests/bool_not25_existing_images3435_v1",checkout=".toolchain/main3777-bool25-historical";
 let raw=s.new_check,ledger=[];
 function apply(before,after,label){const r=edit(raw,before,after,label);raw=r.raw;ledger.push(r.row);}
 const first=[
 '    origin = value["historical_application"]',
 '    root = output / "historical-root"'
 ].join("\n");
 const next=[
 '    origin = value["historical_application"]',
 '    checkout = value["historical_source_checkout"]',
 '    G.need(value["profile_name"] == "bool25"',
 '           and checkout["publication"] == origin["publication"] == "18f0367eec1feb33136857abf5932028988214ad"',
 '           and checkout["path"] == ".toolchain/main3777-bool25-historical"',
 '           and checkout["namespace"] == origin["namespace"] == "tests/bool_not25_existing_images3435_v1",',
 '           "one exact separate historical Bool25 source checkout")',
 '    historical_root = args.historical_bool25_root',
 '    G.need(historical_root != args.producer_root',
 '           and historical_root == relative(args.producer_root, checkout["path"]).resolve(strict=True),',
 '           "actual CLI names the independent immutable historical checkout")',
 '    prefix = origin["namespace"] + "/"',
 '    historical_namespace_inputs = {path: pin for path, pin in value["historical_inputs"].items() if path.startswith(prefix)}',
 '    G.need(len(historical_namespace_inputs) == 29 and historical_namespace_inputs == checkout["complete_namespace_inputs"],',
 '           "all29 original namespace files retain their exact full identities")',
 '    historical_here = relative(historical_root, origin["namespace"])',
 '    G.need({p.name for p in historical_here.iterdir()} == {path[len(prefix):] for path in historical_namespace_inputs}',
 '           and all("/" not in path[len(prefix):] for path in historical_namespace_inputs),',
 '           "complete immutable historical namespace without extra or missing files")',
 '    current_repaired = {}',
 '    G.need(len(checkout["current_repaired_inputs"]) == 5',
 '           and set(checkout["current_repaired_inputs"]) <= set(historical_namespace_inputs),',
 '           "exact five current repaired files are separately preserved")',
 '    for path, pin in sorted(checkout["current_repaired_inputs"].items()):',
 '        current_repaired[path] = G.identity(reads.bind(relative(args.producer_root, path), pin))',
 '    root = output / "historical-root"'
 ].join("\n");
 apply(first,next,"bind exact fixed18f checkout and complete29 namespace; separately bind five current repaired files");
 apply('        original = relative(args.producer_root, path)',
       '        source_root = historical_root if path.startswith(prefix) else args.producer_root\n        original = relative(source_root, path)',
       "resolve only historical Bool namespace through its actual independent checkout");
 apply('    return dict(original_publication=origin["publication"], original_contract=origin["contract"],',
       '    return dict(original_publication=origin["publication"], original_contract=origin["contract"],\n                complete_historical_source_checkout=dict(publication=checkout["publication"],\n                    path=str(historical_root), namespace=origin["namespace"],\n                    complete_namespace_inputs=historical_namespace_inputs, current_repaired_inputs=current_repaired,\n                    original_namespace_files=29, current_repaired_files_preserved=5),',
       "record both distinct physical source origins without changing original report");
 apply('    for name in ("baseline", "producer-root", "original-root", "reference-source", "output"):',
       '    for name in ("baseline", "producer-root", "original-root", "reference-source", "historical-bool25-root", "output"):',
       "explicit required historical checkout CLI");
 apply('    for name in ("baseline", "producer_root", "original_root", "reference_source"):',
       '    for name in ("baseline", "producer_root", "original_root", "reference_source", "historical_bool25_root"):',
       "resolve actual historical checkout before any source admission");
 need(raw.includes('result = module.main()')&&raw.includes('sys.argv = old_argv')&&raw.includes('G.need(G.identity(source) == expected'),"unchanged complete historical main acceptance and finally argv");
 return {raw,ledger,namespace:ns,checkout};
}

function bindCurrentBoolRepairMetadata(ctx,checker) {
 const {s,U,edit,need}=ctx,ns=checker.namespace,now=JSON.parse(s.actual_old_contract),old=JSON.parse(s.old_contract);
 const oldContract=JSON.parse(s.new_contract),oldProvenance=JSON.parse(s.new_provenance);
 need(JSON.stringify(oldContract,null,2)+"\n"===s.new_contract&&JSON.stringify(oldProvenance,null,2)+"\n"===s.new_provenance,"complete original JSON serialization is reproduced before metadata changes");
 const historical=Object.fromEntries(Object.entries(oldContract.historical_inputs).filter(([p])=>p.startsWith(ns+"/")));
 need(Object.keys(historical).length===29&&Object.keys(old.local_inputs).length===28,"all29 fixed historical namespace files");
 const currentNames=["check.py","contract.json","README.md","receipt_materialize.py","source-provenance.json"];
 const current=Object.fromEntries(currentNames.map(name=>[ns+"/"+name,name==="contract.json"?U.identity(s.actual_old_contract):now.local_inputs[name]]));
 for(const name of currentNames){
  const oldKey=name==="check.py"?"fixed_original_check":name==="contract.json"?"old_contract":"historical:"+name;
  const newKey=name==="check.py"?"actual_check":name==="contract.json"?"actual_old_contract":"current:"+name;
  need(JSON.stringify(historical[ns+"/"+name])===JSON.stringify(U.identity(s[oldKey])),"whole old historical source retained "+name);
  need(JSON.stringify(current[ns+"/"+name])===JSON.stringify(U.identity(s[newKey])),"whole actual repaired source separately retained "+name);
 }
 const checkout={schema:"heptatorch.main3777-bool25.fixed-historical-checkout.v1",publication:ctx.I.historical_publication,path:checker.checkout,namespace:ns,complete_namespace_inputs:historical,current_repaired_inputs:current,historical_namespace_files:29,current_repaired_files:5,historical_checker_and_contract_unchanged:true,current_repaired_original_files_unchanged:true,original_failure_publication:ctx.I.failure_publication,original_failed_matrix_run:50470077051,original_failure_reclassified:false};
 const note=[
  "",
  "## Fixed historical source inputs",
  "",
  "The matrix checks out commit 18f0367eec1feb33136857abf5932028988214ad into `.toolchain/main3777-bool25-historical`. All 29 files in its original Bool25 namespace are bound by the unchanged original contract before the complete original `check.py` is invoked. The source CLI requires `--historical-bool25-root` for that independent checkout. Other current source dependencies still come from the current producer workspace.",
  "",
  "The five later repaired files in the current original Bool25 namespace are checked separately and remain untouched. The workflow retains all 467 original pin roles, resolves the historical Bool25 roles to the fixed checkout, and also verifies those five current files. The complete failed matrix run 50470077051 remains published at 350be76a73f8afdfefdb5a6cb485540d12854d8c.",
  "",
  "This source repair changes no runtime adapter, case object, numerical comparison, refusal, Owner predicate, image identity, process budget or build limit. The repaired matrix has not been executed by this generator.",
  ""
 ].join("\n");
 const readmeEdit=edit(s.new_readme,s.new_readme,s.new_readme+note,"append exact historical checkout and current-file custody scope");
 const derivation={schema:"heptatorch.main3777-bool25.historical-root-source-repair.v1",failure_publication:ctx.I.failure_publication,original_failed_matrix_run:50470077051,original_failed_step:8,original_workflow:U.identity(s.workflow),complete_historical_source_checkout:checkout,original_check:U.identity(s.new_check),current_check:U.identity(checker.raw),complete_checker_edits:checker.ledger,original_readme:U.identity(s.new_readme),current_readme:U.identity(readmeEdit.raw),complete_readme_edits:[readmeEdit.row],original_case_objects_changed:false,original_numerical_thresholds_changed:false,original_25_commands_changed:false,original_three_refusals_changed:false,original_Runtime_and_Owner_identities_changed:false,current_repaired_original_files_changed:false,old_failure_reclassified:false,Python_executed:false,native_executed:false,Torch_executed:false};
 const provenance=JSON.parse(s.new_provenance);
 provenance.complete_authored_files["check.py"]=U.identity(checker.raw);
 provenance.complete_authored_files["README.md"]=U.identity(readmeEdit.raw);
 provenance.complete_historical_checkout_repair=derivation;
 const provenanceRaw=JSON.stringify(provenance,null,2)+"\n";
 const contract=JSON.parse(s.new_contract);
 contract.local_inputs["check.py"]=U.identity(checker.raw);
 contract.local_inputs["README.md"]=U.identity(readmeEdit.raw);
 contract.local_inputs["source-provenance.json"]=U.identity(provenanceRaw);
 contract.source_provenance=U.identity(provenanceRaw);
 contract.historical_source_checkout=checkout;
 const contractRaw=JSON.stringify(contract,null,2)+"\n";
 const provEdit=edit(s.new_provenance,s.new_provenance,provenanceRaw,"two authored pins plus explicit entire historical checkout repair provenance");
 const contractEdit=edit(s.new_contract,s.new_contract,contractRaw,"three local pins, source provenance pin and fixed historical checkout contract");
 return {checkout,current_repaired_inputs:current,historical_inputs:historical,files:{
  "check.py":checker.raw,"README.md":readmeEdit.raw,"source-provenance.json":provenanceRaw,"contract.json":contractRaw
 },ledgers:{"check.py":checker.ledger,"README.md":[readmeEdit.row],"source-provenance.json":[provEdit.row],"contract.json":[contractEdit.row]}};
}

function patchCurrentBoolWorkflow(ctx,metadata) {
 const {s,U,need,edit}=ctx,namespace="tests/bool_not25_existing_images3435_v1",app="tests/main3777_bool25_v1",checkout=metadata.checkout;
 let raw=s.workflow;const ledger=[];
 function apply(before,after,label){const x=edit(raw,before,after,label);raw=x.raw;ledger.push(x.row);}
 function steps(source){const at=[...source.matchAll(/^      -\n/gm)].map(m=>m.index);return at.map((p,i)=>source.slice(p,at[i+1]??source.length));}
 const originalSteps=steps(raw);need(originalSteps.length===38,"complete original38 workflow steps");
 const historicalStep=[
 "      -",
 '        name: "Check out exact18f historical Bool25 source inputs without modifying current repairs"',
 '        uses: "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"',
 "        with:",
 '          ref: "18f0367eec1feb33136857abf5932028988214ad"',
 '          path: ".toolchain/main3777-bool25-historical"',
 "          persist-credentials: false",
 "          fetch-depth: 1",
 '          filter: "blob:none"',
 "          sparse-checkout: |",
 "            tests/bool_not25_existing_images3435_v1",
 ""
 ].join("\n");
 apply(originalSteps[0],originalSteps[0]+historicalStep,"independent exact18f historical checkout after unchanged current checkout");
 const originalContract=JSON.parse(s.new_contract);
 for(const [name,file]of Object.entries(metadata.files)){
  const path=app+"/"+name,oldPin=name==="contract.json"?U.identity(s.new_contract):originalContract.local_inputs[name],newPin=U.identity(file);
  const block=(pin)=>'            '+JSON.stringify(path)+': {\n              "bytes": '+pin.bytes+',\n              "sha256": "'+pin.sha256+'"\n            }';
  apply(block(oldPin),block(newPin),"bind complete repaired current production "+path);
 }
 const prefix=[
  '          historical_namespace = "tests/bool_not25_existing_images3435_v1/"',
  '          historical_root = Path(".toolchain/main3777-bool25-historical")',
  "          current_repaired_inputs = "+JSON.stringify(metadata.current_repaired_inputs,null,2).split("\n").join("\n          "),
  '          assert len([name for name in pins if name.startswith(historical_namespace)]) == 29',
  '          assert len(current_repaired_inputs) == 5',
  '          for name, pin in pins.items():',
  '              path = historical_root / name if name.startswith(historical_namespace) else Path(name)'
 ].join("\n");
 apply('          for name, pin in pins.items():\n              path = Path(name)',prefix,
       "resolve all29 historical pin roles to fixed checkout; keep every other physical role current");
 const printLine=raw.split("\n").find(l=>l.includes("print(json.dumps({'status':'PASS_COMPLETE_MAIN3777_STREAMED_LINKER_PRODUCTION_PINS'"));
 need(!!printLine,"complete original pin-check success print");
 const extra=[
 '          for name, pin in current_repaired_inputs.items():',
 '              path = Path(name)',
 '              assert path.is_file() and not path.is_symlink(), name',
 '              current_raw = path.read_bytes()',
 "              assert {'bytes':len(current_raw),'sha256':hashlib.sha256(current_raw).hexdigest()} == pin, name",
 "              if name.endswith('.py'):",
 "                  ast.parse(current_raw, filename=name)",
 "                  compile(current_raw, name, 'exec', dont_inherit=True, optimize=0)",
 printLine,
 "          print(json.dumps({'status':'PASS_EXACT_BOOL25_HISTORICAL_AND_CURRENT_SOURCE_IDENTITIES','historical_files':29,'current_repaired_files':5,'current_source_files_overwritten':False,'native_executed':False},sort_keys=True))"
 ].join("\n");
 apply(printLine,extra,"add complete actual5 current repaired file checks without removing original467 checks");
 const boolStep=steps(raw).find(st=>st.includes('        id: "bool25_source"'));
 need(!!boolStep,"whole current Bool source process workflow step");
 const anchor='                  "--producer-root", str(producer), "--original-root", str(original_root),';
 need(boolStep.split(anchor).length===2,"unique Bool source process producer CLI anchor");
 const newBoolStep=boolStep.replace(anchor,anchor+'\n                  "--historical-bool25-root", str(producer / ".toolchain/main3777-bool25-historical"),');
 apply(boolStep,newBoolStep,"pass real historical source checkout to the actual supervised Bool checker");
 const currentSteps=steps(raw);
 need(currentSteps.length===39&&!/^    env:/m.test(raw),"39 workflow steps and no job-level runner environment");
 const oldByName=new Map(originalSteps.map(st=>[st.match(/^        name: ("[^\n]*")$/m)[1],st]));
 const changedSteps=[];
 for(const st of currentSteps){const name=st.match(/^        name: ("[^\n]*")$/m)[1];if(oldByName.has(name)&&oldByName.get(name)!==st)changedSteps.push(name);}
 need(changedSteps.length===2&&changedSteps.some(n=>n.includes("Admit every main3777 body"))&&changedSteps.some(n=>n.includes("current bool25 source gates")),"only existing pin-admission and Bool source process steps changed");
 return {raw,ledger,old_step_count:38,new_step_count:39,complete_new_checkout_step:historicalStep,complete_changed_existing_step_names:changedSteps,unchanged_original_steps:36};
}

function buildCurrent3777BoolHistoricalCheckoutRepair(I,U) {
 "use strict";
 const checks=[],need=(v,label)=>{if(!v)throw Error(label);checks.push({label,pass:true});};
 need(I&&I.schema==="heptatorch.main3777-bool25-historical-checkout-repair.inputs.v1","exact complete fixed input schema");
 need(JSON.stringify(U.identity(JSON.stringify(I,null,2)+"\n"))===JSON.stringify({bytes:2798688,sha256:"691d7c6a1ac70466557449b1a4e04d8d176ce6f703cb711668ba3d96ba10bee3"}),"entire immutable input packet");
 const s=I.complete_sources;
 for(const [key,raw]of Object.entries(s)){const p=U.identity(raw),want=I.origins[key];need(p.bytes===want.bytes&&p.sha256===want.sha256,"entire source origin "+key);}
 const canonical=x=>x&&typeof x==="object"?Array.isArray(x)?x.map(canonical):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const edit=(raw,before,after,label)=>{
  need(typeof before==="string"&&before&&typeof after==="string"&&after&&before!==after,"nonempty distinct exact source edit "+label);
  need(raw.split(before).length===2,"unique original source context "+label);
  const at=raw.indexOf(before),changed=raw.slice(0,at)+after+raw.slice(at+before.length);
  need(changed.split(after).length===2&&changed.replace(after,before)===raw,"entire forward/global inverse "+label);
  need(changed.slice(at,at+after.length)===after&&changed.slice(0,at)+before+changed.slice(at+after.length)===raw,"entire coordinate inverse "+label);
  return {raw:changed,row:{label,position_utf16:at,before_byte_offset:U.utf8(raw.slice(0,at)).length,after_byte_offset:U.utf8(changed.slice(0,at)).length,before,after,before_source:U.identity(raw),after_source:U.identity(changed),whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true}};
 };
 const ctx={I,s,U,need,edit},checker=patchCurrentBoolChecker(ctx),metadata=bindCurrentBoolRepairMetadata(ctx,checker),workflow=patchCurrentBoolWorkflow(ctx,metadata);
 const base="tests/main3777_bool25_v1",wfPath=".github/workflows/hia-main3777-three-application-matrix.yml",files={};
 for(const[name,raw]of Object.entries(metadata.files))files[base+"/"+name]=raw;
 files[wfPath]=workflow.raw;
 const originalFiles=Object.fromEntries([["check.py","new_check"],["README.md","new_readme"],["source-provenance.json","new_provenance"],["contract.json","new_contract"]].map(([n,k])=>[base+"/"+n,s[k]]));
 originalFiles[wfPath]=s.workflow;
 const ledgers=Object.fromEntries(Object.entries(metadata.ledgers).map(([n,v])=>[base+"/"+n,v]));ledgers[wfPath]=workflow.ledger;
 const reverseProof=[];
 for(const[path,current]of Object.entries(files)){
  let global=current,coordinate=current;
  for(const row of [...ledgers[path]].reverse()){
   need(global.split(row.after).length===2&&coordinate.slice(row.position_utf16,row.position_utf16+row.after.length)===row.after,"all final inverse contexts "+path);
   global=global.replace(row.after,row.before);
   coordinate=coordinate.slice(0,row.position_utf16)+row.before+coordinate.slice(row.position_utf16+row.after.length);
  }
  need(global===originalFiles[path]&&coordinate===originalFiles[path],"whole original production restored twice "+path);
  reverseProof.push({path,original:U.identity(originalFiles[path]),current:U.identity(current),edits:ledgers[path].length,entire_global_inverse:true,entire_coordinate_inverse:true});
 }
 const oldContract=JSON.parse(s.new_contract),newContract=JSON.parse(metadata.files["contract.json"]),oldProv=JSON.parse(s.new_provenance),newProv=JSON.parse(metadata.files["source-provenance.json"]);
 const strippedContract=JSON.parse(metadata.files["contract.json"]);
 delete strippedContract.historical_source_checkout;
 for(const name of ["check.py","README.md","source-provenance.json"])strippedContract.local_inputs[name]=oldContract.local_inputs[name];
 strippedContract.source_provenance=oldContract.source_provenance;
 need(same(strippedContract,oldContract),"only exact declared current contract pins and checkout field changed");
 const strippedProv=JSON.parse(metadata.files["source-provenance.json"]);
 delete strippedProv.complete_historical_checkout_repair;
 for(const name of ["check.py","README.md"])strippedProv.complete_authored_files[name]=oldProv.complete_authored_files[name];
 need(same(strippedProv,oldProv),"all original full derivations protected definitions and authored inputs preserved");
 need(same(oldContract.historical_application,newContract.historical_application)&&same(oldContract.historical_inputs,newContract.historical_inputs),"full unchanged old historical source contract namespace and all dependencies");
 need(same(newContract.current3777_actual_gate_qualification,oldContract.current3777_actual_gate_qualification)&&same(newContract.required_runtime_identity,oldContract.required_runtime_identity),"all actually required current runtime identities unchanged");
 const sourceRoster=JSON.parse(s.roster),newRoster=[],unchanged=[];
 for(const row of sourceRoster.files){
  if(Object.hasOwn(files,row.path))newRoster.push({path:row.path,...U.identity(files[row.path]),publication_blob_pending:true});
  else{newRoster.push(row);unchanged.push(row);need(!Object.hasOwn(files,row.path),"unchanged current production path "+row.path);}
 }
 need(sourceRoster.files.length===88&&newRoster.length===88&&unchanged.length===83,"five complete production files changed, other83 immutable identities preserved");
 const audit=JSON.parse(s.actual_root_audit);
 need(audit.actual_run===50470077051&&audit.actual_job===155728900242&&audit.actual_head===I.parent_matrix_publication&&audit.file_count===467&&audit.matching_files===462&&audit.missing_files===0,"whole published root actual467-pin failure audit");
 need(audit.mismatching_files.length===5&&same([...audit.mismatching_files].sort(),Object.keys(metadata.current_repaired_inputs).sort()),"only five actual repaired historical source roles conflict");
 const pinStart=workflow.raw.indexOf("          pins = {"),pinEnd=workflow.raw.indexOf("\n          historical_namespace =",pinStart);
 need(pinStart>=0&&pinEnd>pinStart,"entire new original-role pin table delimited");
 const wfPins=JSON.parse(workflow.raw.slice(pinStart+"          pins = ".length,pinEnd).trim());
 need(Object.keys(wfPins).length===467,"all467 original physical input roles still verified");
 for(const row of audit.complete_files){
  const expected=wfPins[row.path];need(!!expected,"original workflow pin role retained "+row.path);
  if(row.path.startsWith(checker.namespace+"/"))need(same(expected,oldContract.historical_inputs[row.path]),"all29 historical pin identities remain original "+row.path);
  else if(Object.hasOwn(files,row.path))need(same(expected,U.identity(files[row.path])),"changed producer identity updated exactly "+row.path);
  else need(same(expected,row.expected_original_workflow_identity)&&same(expected,row.current_whole_identity),"other current source pin still matches actual whole original "+row.path);
 }
 need(!s.native_contract.includes("bool_not25_existing_images3435_v1"),"native controller contract has no historical Bool namespace dependency to redirect");
 const parentPaths=[...Object.values(oldProv.complete_file_derivations).map(x=>x.parent.path),...Object.values(oldProv.complete_unchanged_files).map(x=>x.path),...Object.values(oldProv.complete_definition_parents).map(x=>x.path)];
 need(!parentPaths.some(path=>Object.hasOwn(metadata.current_repaired_inputs,path)),"current program derivation and protected-function parents never read the five conflicting files");
 for(const path of Object.keys(metadata.current_repaired_inputs)){
  const row=audit.complete_files.find(r=>r.path===path);need(same(metadata.current_repaired_inputs[path],row.current_whole_identity),"extra unchanged current five full identities bound "+path);
 }
 return{schema:"heptatorch.main3777-bool25-historical-checkout-repair.complete-generation.v1",status:"PASS_EXACT_SOURCE_REPAIR_GENERATION_ONLY",checks:checks.length,complete_checks:checks,complete_input_identity:U.identity(JSON.stringify(I,null,2)+"\n"),complete_original_files:originalFiles,complete_files:files,complete_source_edit_ledgers:ledgers,complete_global_and_coordinate_inverse_results:reverseProof,complete_new_production_roster:newRoster,complete_83_unchanged_production_files:unchanged,complete_historical_source_checkout:metadata.checkout,complete_original_467_pin_roles:wfPins,workflow_steps:{original:38,current:39,old_steps_byte_identical:36,new_checkout_steps:1,changed_old_steps:workflow.complete_changed_existing_step_names},original_failure_publication:I.failure_publication,original_failed_run:50470077051,original_failure_reclassified:false,original_five_current_files_changed:false,original_historical_contract_and_checker_changed:false,original_25_commands_changed:false,original_three_refusals_changed:false,original_case_objects_changed:false,original_runtime_image_or_Owner_changed:false,original_native_process_budgets_changed:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,workflow_dispatched:false,refs_written:false,qualification:"SOURCE_READY_ACTUAL_MATRIX_PENDING"};
}

return {build:buildCurrent3777BoolHistoricalCheckoutRepair};
}