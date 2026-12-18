return (function auditNativePackage(files, originals, derivations, identity) {
 function need(x,m){if(!x)throw Error(m);}
 function canon(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";}
 function eq(a,b){return canon(a)===canon(b);}
 function positions(s,p){need(p.length>0,"nonempty edit");const r=[];let i=0;while((i=s.indexOf(p,i))>=0){r.push(i);i+=p.length;}return r;}
 function inverse(d){
  let f=d.original_text;
  for(const e of d.edits){need(eq(identity(f),e.input)&&eq(positions(f,e.before),e.positions_before)&&e.positions_before.length===e.count,"complete forward input");
   f=f.split(e.before).join(e.after);need(eq(identity(f),e.output)&&eq(positions(f,e.after),e.positions_after),"complete forward output");}
  need(f===d.current_text&&eq(identity(f),d.current)&&eq(identity(d.original_text),d.original),"full current source");
  let g=f,p=f;
  for(const e of d.edits.toReversed()){need(eq(positions(g,e.after),e.positions_after),"global inverse contexts");g=g.split(e.after).join(e.before);
   for(const at of e.positions_after.toReversed()){need(p.slice(at,at+e.after.length)===e.after,"coordinate exact context");p=p.slice(0,at)+e.before+p.slice(at+e.after.length);}
   need(eq(identity(g),e.input)&&eq(identity(p),e.input),"whole two inverse stage");}
  need(g===d.original_text&&p===d.original_text,"two complete original restores");
  return {original:d.original,current:d.current,edits:d.edits.length,complete_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true};
 }
 const V="tools/current_runtime/current_f32_opcode69_view_validation_v1/",C="tools/current_runtime/current_f32_opcode69_view_cold_v1/",A="tests/current_f32_opcode69_view_native_v1/",S="tools/current_runtime/current_f32_opcode69_view_v1/";
 const OV="tools/current_runtime/current_f32_small_reduce_validation_v1/",OC="tools/current_runtime/current_f32_small_reduce_cold_v1/",OA="tests/current_f32_small_reduce_native_v1/",WF=".github/workflows/hia-current-f32-opcode69-view-native.yml",OW=".github/workflows/hia-current-f32-small-reduce-native.yml";
 function json(p){need(typeof files[p]==="string","whole candidate "+p);return JSON.parse(files[p]);}
 const source=json(V+"source-validation-contract.json"),cold=json(C+"contract.json"),app=json(A+"contract.json"),provenance=json(A+"source-provenance.json");
 const oldSource=JSON.parse(originals[OV+"source-validation-contract.json"]),oldCold=JSON.parse(originals[OC+"contract.json"]),oldApp=JSON.parse(originals[OA+"contract.json"]);
 need(Object.keys(files).length===40,"exact40 production and workflow files");
 const pinRows=[];
 function checkPin(path,pin){const raw=files[path]??originals[path];need(typeof raw==="string"&&eq(identity(raw),pin),"whole pin "+path);pinRows.push({path,identity:pin});}
 for(const [root,c,key] of [[V,source,"local_inputs"],[C,cold,"local_inputs"],[A,app,"local_inputs"]])for(const [name,pin] of Object.entries(c[key]))checkPin(root+name,pin);
 for(const [path,pin] of Object.entries(cold.current_inputs))checkPin(path,pin);
 for(const [path,pin] of Object.entries(app.producer_inputs))checkPin(path,pin);
 for(const [name,pin] of Object.entries(source.bridge_inputs))checkPin(S+name,pin);
 const bridgeIndex=json(S+"source-index.json");
 need(Object.keys(source.bridge_inputs).length===10&&Object.keys(source.local_inputs).length===5&&Object.keys(cold.local_inputs).length===5&&Object.keys(cold.current_inputs).length===32&&Object.keys(app.local_inputs).length===16&&Object.keys(app.producer_inputs).length===44,"exact input populations");
 need(eq(source.producer_inputs,oldSource.producer_inputs)&&eq(app.original_stage_inputs,oldApp.original_stage_inputs),"old source producer and17 original application pins");
 need(files[V+"fixed-source-inputs.json"]===originals[OV+"fixed-source-inputs.json"]&&files[C+"fixed-inputs.json"]===originals[OC+"fixed-inputs.json"],"whole old518 and625 inventories");
 need(eq(cold.native_limits,oldCold.native_limits)&&eq(cold.supervision_seconds,oldCold.supervision_seconds)&&eq(app.supervision_seconds,oldApp.supervision_seconds)&&eq(app.reference,oldApp.reference)&&eq(app.planned_population,oldApp.planned_population),"every original native limit budget reference predicate and population");
 for(const [k,v] of Object.entries(oldSource.supervision_seconds))need(source.supervision_seconds[k]===v,"old source seconds "+k);
 need(source.supervision_seconds.candidate3206===900&&Object.keys(source.supervision_seconds).length===4,"one new successor budget");
 need(app.candidate_source_sha256===null&&app.candidate_native===null&&app.actual_native_run===null&&app.actual_reference_run===null&&cold.candidate_sha256===null&&cold.candidate_units===null&&cold.candidate_native===null,"future unset semantics");
 const candidate={bytes:10450036,sha256:"592b1b9fbe6a29170742b2850fb494fd0a79696d851a4ec1d69f5c8b7ea6c802"};
 const parent={bytes:10443083,sha256:"95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188"};
 need(eq(source.candidate_source,candidate)&&eq(cold.candidate_source,candidate)&&eq(app.fixed_candidate_source,candidate)&&eq(cold.parent_source,parent),"whole fixed parent and candidate identities");
 const unmodified=["common.py","cases.py","fixtures.json","failure.py","native.py","reference.py","replay.py","run.py","archive.py"];
 const unchanged=unmodified.map(name=>{need(files[A+name]===originals[OA+name],"whole unchanged "+name);return {path:A+name,identity:identity(files[A+name])};});
 need(files[A+"qualify.py"].replace('reference, reads.bind, "tests/current_f32_opcode69_view_native_v1/reference.py", False)','reference, reads.bind, "tests/current_f32_small_reduce_native_v1/reference.py", False)')===originals[OA+"qualify.py"],"entire qualifier one physical source path substitution only");
 need(files[A+"stage.py"].replace('    prefix = "tests/current_f32_opcode69_view_native_v1/"','    prefix = "tests/current_f32_small_reduce_native_v1/"')===originals[OA+"stage.py"],"entire staging one namespace substitution only");
 const observer=files[A+"observer.py"],oldObserver=originals[OA+"observer.py"];
 const abiStart=observer.indexOf("SOURCE_ABI = "),abiEnd=observer.indexOf("\n\nSOURCE_ABI_SOURCE_IDENTITIES");
 const oldAbiStart=oldObserver.indexOf("SOURCE_ABI = "),oldAbiEnd=oldObserver.indexOf("\n\nSOURCE_ABI_SOURCE_IDENTITIES");
 need(abiStart>=0&&abiEnd>abiStart&&observer.slice(abiStart,abiEnd)===oldObserver.slice(oldAbiStart,oldAbiEnd),"all69 complete ABI text unchanged");
 const abi=JSON.parse(observer.slice(abiStart+"SOURCE_ABI = ".length,abiEnd).trim());
 need(Object.keys(abi).length===69,"69 complete ABI population");
 const tail=observer.indexOf("\n\nclass Memory:"),oldTail=oldObserver.indexOf("\n\nclass Memory:");
 need(tail>=0&&oldTail>=0&&observer.slice(tail)===oldObserver.slice(oldTail),"entire original Memory class unchanged");
 const list=observer.slice(observer.indexOf("SOURCE_ABI_SOURCE_IDENTITIES = ")+"SOURCE_ABI_SOURCE_IDENTITIES = ".length,observer.indexOf("\n\n\ndef validate_source"));
 need(eq(JSON.parse(list),[parent,candidate]),"exact3204 and3206 whitelist");
 const derivationResults=provenance.whole_source_derivations.map(d=>{need(d.current_text===files[A+d.receiving_file],"whole current derived app file");return {path:A+d.receiving_file,...inverse(d)};});
 const supplemental=derivations.map(d=>{need(d.current_text===files[d.receiving_path],"whole current supplemental file");return {path:d.receiving_path,...inverse(d)};});
 const prefixOld=originals[OC+"cold.py"].split("\ndef main():")[0],prefixNew=files[C+"cold.py"].split("\ndef main():")[0];
 need(prefixOld===prefixNew,"all seven cold helper bodies and constants unchanged");
 const wf=files[WF],ow=originals[OW];
 const wfPins=[...wf.matchAll(/^          expected = (\{[^\n]+\})$/gm)].map(m=>JSON.parse(m[1]));
 need(wfPins.length===2&&eq(wfPins[0],app.producer_inputs),"all44 workflow producer pins");
 const expectedApp=Object.fromEntries(Object.entries(app.local_inputs).map(([k,v])=>[A+k,v]));expectedApp[A+"contract.json"]=identity(files[A+"contract.json"]);
 need(eq(wfPins[1],expectedApp),"all17 workflow app pins including whole contract");
 need(wf.includes('"timeout-minutes": 360')&&!/^    "env":/m.test(wf)&&wf.includes('"cancel-in-progress": false'),"original outer budget valid step env and no cancellation");
 const stages=[...wf.matchAll(/^      -\n        "name": .+$/gm)].map(m=>m[0]);
 need(stages.length===12,"all twelve workflow steps");
 const checkStart=wf.indexOf('        "name": "Checkout all625'),checkEnd=wf.indexOf('        "name": "Checkout the original fixed Hepta');
 const oldStart=ow.indexOf('        "name": "Checkout all625'),oldEnd=ow.indexOf('        "name": "Checkout the original fixed Hepta');
 need(wf.slice(checkStart,checkEnd)===ow.slice(oldStart,oldEnd),"complete original fixed-main checkout unchanged");
 const firstCheckout=wf.slice(wf.indexOf('          "sparse-checkout": |'),checkStart);
 const roots=[...firstCheckout.matchAll(/^            \/([^\n]+)\/$/gm)].map(m=>m[1]+"/");
 for(const path of [...Object.keys(app.producer_inputs),...Object.keys(expectedApp)])need(roots.some(root=>path.startsWith(root)),"every whole pin checked out "+path);
 return {schema:"heptatorch.opcode69.original13.complete-hosted-package-review.v1",status:"PASS_COMPLETE_PACKAGE_SOURCE_REVIEW_ONLY",production_and_workflow_files:40,whole_pin_checks:pinRows,whole_unchanged_files:unchanged,application_derivations:derivationResults,supplemental_derivations:supplemental,original69_abi_functions:69,original_Memory_class_unchanged:true,original14_field_qualifier_unchanged_except_reference_path:true,original_fixtures_and13_population_unchanged:true,original_all_budgets_preserved:true,whole_candidate:candidate,whole_native_parent:parent,complete_workflow_steps:stages.length,workflow_producer_pins:44,workflow_application_pins:17,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
});
