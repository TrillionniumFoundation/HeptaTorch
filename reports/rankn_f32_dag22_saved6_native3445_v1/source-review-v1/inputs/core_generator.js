return function deriveSaved6ApplicationCore(input,U){
  const need=(ok,m)=>{if(!ok)throw Error(m)};
  const clone=x=>JSON.parse(JSON.stringify(x));
  const files=clone(input.original_files), ledgers=[];
  const id=s=>U.identity(s), eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function edit(file,before,after,label,count=1){
    let old=files[file];need(typeof old==="string"&&before!==after,label+":source");
    const hits=[];for(let at=old.indexOf(before);at!==-1;at=old.indexOf(before,at+before.length))hits.push(at);
    need(hits.length===count,label+":exact population "+hits.length+"/"+count);
    const fresh=old.split(before).join(after);
    const inverse=fresh.split(after).join(before);need(inverse===old,label+":whole global inverse");
    let positional=fresh;const out=[];let delta=0;
    for(const at of hits){out.push(at+delta);delta+=after.length-before.length;}
    for(let n=out.length-1;n>=0;n--){const at=out[n];need(positional.slice(at,at+after.length)===after,label+":coordinate");positional=positional.slice(0,at)+before+positional.slice(at+after.length);}
    need(positional===old,label+":coordinate inverse");
    ledgers.push({file,label,before,after,count,source_offsets:hits,target_offsets:out,before_whole:id(old),after_whole:id(fresh),global_inverse:true,coordinate_inverse:true});files[file]=fresh;
  }
  const oldns="rankn_f32_dag22_bool_ordinary57_native3435_v1",newns="rankn_f32_dag22_saved6_native3445_v1";
  const oldschema="rankn-f32-dag22-bool-ordinary57-affinity3435",newschema="rankn-f32-dag22-saved6-native3445";
  const oldsha="598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a";
  const newsha=input.new_source.sha256;
  const sourceDict='dict(bytes=11275912, sha256="'+oldsha+'")',newSourceDict='dict(bytes=11342766, sha256="'+newsha+'")';
  const sourceJSON='{"bytes": 11275912, "sha256": "'+oldsha+'"}',newSourceJSON='{"bytes": 11342766, "sha256": "'+newsha+'"}';
  const policySHA=id(input.policy).sha256;
  const loader='\n_prefix_path = Path(__file__).resolve().with_name("prefix-policy.py")\n_prefix_raw = _prefix_path.read_bytes()\nassert hashlib.sha256(_prefix_raw).hexdigest() == "'+policySHA+'"\n_prefix_spec = importlib.util.spec_from_file_location("saved6_fixed_prefix_policy", _prefix_path)\nP = importlib.util.module_from_spec(_prefix_spec)\n_prefix_spec.loader.exec_module(P)\nassert _prefix_path.read_bytes() == _prefix_raw\n';
  // Original20 complete fixture rows are preserved; selected2 are separately named.
  const oldFixture=JSON.parse(files["fixtures.json"]),fixture=JSON.parse(input.fixtures);
  need(fixture.cases.length===22&&oldFixture.cases.length===22,"full22");
  for(let i=0;i<22;i++)if(i!==13&&i!==21)need(eq(fixture.cases[i],oldFixture.cases[i]),"entire unselected item "+i);
  for(const i of [13,21]){
    const r=clone(fixture.cases[i].recipe);r.name=oldFixture.cases[i].recipe.name;r.no_gradient_committed_on_refusal=true;
    need(eq(r,oldFixture.cases[i].recipe),"only named contract recipe changes "+i);
    need(eq(fixture.cases[i].reference,oldFixture.cases[i].reference),"complete original numeric reference "+i);
  }
  files["fixtures.json"]=input.fixtures;files["prefix-policy.py"]=input.policy;
  files["plan.py"]+=input.plan_append;
  ledgers.push({file:"plan.py",label:"append independent selected plan only",before_whole:id(input.original_files["plan.py"]),after_whole:id(files["plan.py"]),complete_append:input.plan_append,exact_prefix:true});
  edit("common.py",oldschema,newschema,"independent application common schema");
  edit("common.py",sourceDict,newSourceDict,"independent common current source");
  edit("common.py",'and value["planned_population"]["native_processes"] == 44','and value["planned_population"]["native_processes"] == 44\n         and value["planned_population"]["Saved6_prefix_commits"] == 4\n         and value["planned_population"]["original_semantic_negatives"] == 29',"same44 plus exact new error policy population");
  // Every original Memory method remains byte identical; only whole-source guard changes.
  edit("observer.py",sourceDict,newSourceDict,"observer current-source pin only");
  edit("cases.py","import hashlib\n","import hashlib\nimport importlib.util\n","cases fixed policy import");
  edit("cases.py","FIXTURE = "+JSON.stringify(id(input.original_files["fixtures.json"])),loader+"\nFIXTURE = "+JSON.stringify(id(input.fixtures)),"cases complete immutable fixture and policy");
  edit("cases.py",'"heptatorch.rankn-f32-dag22.native-fixtures.v1"','"heptatorch.saved6-prefix-complete22.native-fixtures.v1"',"separate literal fixture schema");
  edit("cases.py",sourceDict,newSourceDict,"complete original147 birth current source only");
  edit("cases.py",sourceJSON,newSourceJSON,"native actual image source guard only");
  edit("cases.py",'    recipe, reference = item["recipe"], item["reference"]\n','    recipe, reference = item["recipe"], item["reference"]\n    prefix_policy = P.selected(item)\n    saved6_events, saved6_transition = [], None\n',"explicit selected-only policy");
  edit("cases.py",'    def one(replies):\n',input.pieces.casesPrefixCall+'\n\n    def one(replies):\n',"new complete selected error transport adapter");
  edit("cases.py",'        first = call([57, root, seed, 1], "backward-first-retained", expected)\n','        first = (call_saved6([57, root, seed, 1], "backward-first-retained") if prefix_policy is not None\n                 else call([57, root, seed, 1], "backward-first-retained", expected))\n',"two complete named Version6 requests only");
  const oldError='        else:\n            for name, row in recipe["inputs"].items():\n                if row["requires"]:\n                    need(one(call([91, tokens[name]], "refused-backward-zero-gradient:" + name))["value"] == 0,\n                         "failed backward commits no leaf gradient")\n            cycles.append(dict(expected_error=expected, observed_status=str(expected), whole_Owner_atomic_refusal=True))';
  edit("cases.py",oldError,input.pieces.casesPrefixBranch+'\n'+oldError,"selected actual gradient capture public clear held lifecycle; old refusal block intact");
  edit("cases.py",'                owner_observations=1 + len(phases) + 2 * refusals, rollback_frames=refusals,','                owner_observations=1 + len(phases) + 2 * refusals,\n                rollback_frames=refusals - len(saved6_events), status_error_frames=refusals,\n                saved6_prefix_commits=len(saved6_events), complete_saved6_negative_events=saved6_events,',"separate actual errors atomicity and commit census");
  edit("cases.py",'    result = dict(schema="heptatorch.rankn-f32-dag22.native-trajectory.v1",','    need(len(saved6_events) == (1 if prefix_policy is not None else 0)\n         and (plan.get("prefix_commits", 0) == len(saved6_events))\n         and plan.get("atomic_refusals", refusals) == refusals - len(saved6_events),\n         "complete planned atomic versus selected error-prefix census")\n    result = dict(schema="heptatorch.rankn-f32-dag22-saved6.native-trajectory.v1",',"explicit bounded result semantics");
  // Torch original tensor callback and negative() before/after capture remain intact.
  edit("torch_case.py","import warnings\n","import warnings\nimport hashlib\nimport importlib.util\nfrom pathlib import Path\n"+loader,"Torch fixed policy module");
  edit("torch_case.py",'    recipe, reference, plan = item["recipe"], item["reference"], item["plan"]\n','    recipe, reference, plan = item["recipe"], item["reference"], item["plan"]\n    prefix_policy = P.selected(item)\n',"Torch exact named compatibility policy");
  edit("torch_case.py",'        if expected_error:\n            negative("backward-first-retained",\n                     lambda: root.backward(seed, retain_graph=True), expected_error)',input.pieces.torchPrefixBranch.trimEnd(),"record real Torch prefix before normal cleanup");
  edit("torch_case.py",sourceJSON,newSourceJSON,"comparator exact current source");
  edit("torch_case.py",'    phases = {row["label"]: row for row in actual_native["complete_frames"]}\n','    prefix_policy = P.selected(item)\n    need(len(actual_native["complete_saved6_negative_events"]) == (1 if prefix_policy is not None else 0),\n         "every selected native prefix event and no hidden policy for other cases")\n    phases = {row["label"]: row for row in actual_native["complete_frames"]}\n',"comparator full selected event population");
  const oldloop=files["torch_case.py"].slice(files["torch_case.py"].indexOf('    for event in actual_reference["negative_events"]:'),files["torch_case.py"].indexOf('    need(actual_native["complete_final_empty_Owner"]'));
  edit("torch_case.py",oldloop,input.pieces.torchCompareBranch+"\n","complete six bindings original14 original27 atomic and exact math");
  edit("torch_case.py",'                native_Owner_atomicity_preserved=True, current_native_full_PyTorch_qualification=False)','                all_unselected_native_Owner_atomicity_preserved=True,\n                selected_Saved6_prefixes_compared=1 if prefix_policy is not None else 0,\n                current_native_full_PyTorch_qualification=False)',"result does not mislabel selected error as atomic");
  edit("torch_case.py",'"heptatorch.rankn-f32-dag22.actual-reference-trajectory.v1"','"heptatorch.rankn-f32-dag22-saved6.actual-reference-trajectory.v1"',"new reference result scope");
  for(const file of ["native.py","replay.py"]){
    const anchor=file==="native.py"?"import traceback\n":"import zlib\n";
    edit(file,anchor,anchor+loader,"separate fixed selected-policy module "+file);
    edit(file,oldschema,newschema,"new image result schema "+file,files[file].split(oldschema).length-1);
    const oldStatus="PASS_ALL_TWENTYTWO_BOOL_ORDINARY57_3435_DOUBLE_COLD_NATIVE_TRAJECTORIES";
    edit(file,oldStatus,"PASS_ALL_TWENTYTWO_SAVED6_3445_DOUBLE_COLD_NATIVE_TRAJECTORIES","independent bounded native result "+file,files[file].split(oldStatus).length-1);
  }
  edit("native.py",'        self.original, self.failure, self.record = original, failure, record\n','        self.original, self.failure, self.record = original, failure, record\n        self.saved6_commits = 0\n',"actual selected counter starts empty");
  edit("native.py",'    def owner(self, label):\n        return self.run.owner(label)\n',input.pieces.nativePrefixMethod+'\n    def owner(self, label):\n        return self.run.owner(label)\n',"one explicit additional real native transport method");
  edit("native.py",'                           rollback_frames=self.run.rollbacks, complete_owner_storage=self.run.cas.report())','                           rollback_frames=self.run.rollbacks, saved6_prefix_commits=self.saved6_commits,\n                           status_error_frames=self.run.rollbacks + self.saved6_commits,\n                           complete_owner_storage=self.run.cas.report())',"actual complete process selected counters");
  edit("native.py",'    fixture = cases.load()\n','    fixture = cases.load()\n    prefix_code = G.verify_actual(P, HERE / "prefix-policy.py", G.contract()["local_inputs"]["prefix-policy.py"])\n',"whole actual selected contract source and CodeType");
  edit("native.py",'dict(cases=cases_code, source_binding=source_binding_code, observer=memory_code, failure=failure_code, **original_code)','dict(cases=cases_code, source_binding=source_binding_code, observer=memory_code, failure=failure_code,\n                                            prefix_policy=prefix_code, **original_code)',"actual native code census includes complete new policy");
  edit("native.py",'                    trajectory = cases.execute(adapter, item)\n','                    adapter.case_policy = P.selected(item)\n                    trajectory = cases.execute(adapter, item)\n',"bind actual process policy before application");
  edit("native.py",'                           and record["owner_observations"] == trajectory["public_frames"] + 2 * trajectory["rollback_frames"],','                           and record["saved6_prefix_commits"] == trajectory["saved6_prefix_commits"]\n                           and record["status_error_frames"] == trajectory["status_error_frames"]\n                           and record["owner_observations"] == trajectory["public_frames"] + 2 * trajectory["status_error_frames"],',"all actual Owner reads including selected before after");
  edit("native.py",'sum(row["frames"] for row in result["cases"]) == 4230','sum(row["frames"] for row in result["cases"]) == 4270',"native complete planned44 frame census");
  edit("native.py",'sum(row["owner_observations"] for row in result["cases"]) == 5370','sum(row["owner_observations"] for row in result["cases"]) == 5418',"native complete planned whole Owner census");
  edit("native.py",'and sum(row["rollback_frames"] for row in result["cases"]) == 570,','and sum(row["rollback_frames"] for row in result["cases"]) == 570\n               and sum(row["saved6_prefix_commits"] for row in result["cases"]) == 4\n               and sum(row["status_error_frames"] for row in result["cases"]) == 574,',"original atomic count and all four selected commits");
  edit("native.py",'public_frames=4230, complete_owner_observations=5370, original_protocol_refusals=570,','public_frames=4270, complete_owner_observations=5418, original_protocol_refusals=574,\n                      complete_atomic_refusals=570, saved6_prefix_commits=4,',"explicit actual bounded counters");
  edit("replay.py",'        self.calls = self.owners = self.rollbacks = 0\n','        self.calls = self.owners = self.rollbacks = 0\n        self.saved6_commits = 0\n',"pure selected count starts zero");
  edit("replay.py",'    def observe(self, label, handles):\n',input.pieces.replayPrefixMethod+'\n    def observe(self, label, handles):\n',"consume all actual prefix request response and Owner bytes");
  edit("replay.py",'               and self.rollbacks == self.record["rollback_frames"],','               and self.rollbacks == self.record["rollback_frames"]\n               and self.saved6_commits == self.record["saved6_prefix_commits"]\n               and self.rollbacks + self.saved6_commits == self.record["status_error_frames"],',"pure EOF includes real selected counters");
  edit("replay.py",'    report = G.parse(reads.bind(native_root / "report.json"))\n','    report = G.parse(reads.bind(native_root / "report.json"))\n    prefix_code = G.verify_actual(P, HERE / "prefix-policy.py", G.contract()["local_inputs"]["prefix-policy.py"])\n',"pure complete new policy CodeType");
  edit("replay.py",'report["public_frames"] == 4230 and report["complete_owner_observations"] == 5370','report["public_frames"] == 4270 and report["complete_owner_observations"] == 5418',"pure whole actual process population");
  edit("replay.py",'and report["original_protocol_refusals"] == 570 and len(report["cases"]) == 44,','and report["original_protocol_refusals"] == 574 and report["complete_atomic_refusals"] == 570\n           and report["saved6_prefix_commits"] == 4 and len(report["cases"]) == 44,',"pure explicit errors without dropping any old refusal");
  edit("replay.py",'dict(cases=cases_code, source_binding=source_binding_code, observer=memory_code, failure=failure_code, **original_code)','dict(cases=cases_code, source_binding=source_binding_code, observer=memory_code, failure=failure_code,\n                prefix_policy=prefix_code, **original_code)',"pure consumes every actual native code proof");
  edit("replay.py",'        observed = cases.execute(replay, item)\n','        replay.case_policy = P.selected(item)\n        observed = cases.execute(replay, item)\n',"same exact case policy for data-only replay");
  edit("replay.py",'public_frames=4230, complete_owner_observations=5370, original_refusals=570,','public_frames=4270, complete_owner_observations=5418, original_refusals=574,\n                complete_atomic_refusals=570, saved6_prefix_commits=4,',"pure reports actual independent bounded source scope");
  // Reference actual before/after remains real; only two declared post-error lifecycle captures are added.
  for(const file of ["reference.py","qualify.py"]){
    edit(file,oldschema,newschema,"separate complete Saved6 evidence schema "+file,files[file].split(oldschema).length-1);
    if(files[file].includes(oldns))edit(file,oldns,newns,"separate actual reference path "+file,files[file].split(oldns).length-1);
  }
  edit("reference.py",'    adapter, adapter_code = G.local("torch_case.py")\n','    adapter, adapter_code = G.local("torch_case.py")\n    prefix_code = G.verify_actual(adapter.P, HERE / "prefix-policy.py", G.contract()["local_inputs"]["prefix-policy.py"])\n    G.need(prefix_code == G.verify_actual(cases.P, HERE / "prefix-policy.py", G.contract()["local_inputs"]["prefix-policy.py"]),\n           "same complete actual new policy on fixture and actual Torch adapters")\n',"complete real new policy CodeType custody");
  edit("reference.py",'complete_actual_code=dict(helper=helper_code, cases=cases_code, adapter=adapter_code))','complete_actual_code=dict(helper=helper_code, cases=cases_code, adapter=adapter_code, prefix_policy=prefix_code))',"reference complete actual policy proof");
  edit("reference.py",'== 449,\n               "all declared22 recipes and all449 native-facing whole Tensor observations")','== 453,\n               "all declared22 recipes and all453 whole Tensor observations including two error-prefix lifecycles")',"all reference observations including held after clear");
  edit("reference.py",'complete_tensor_observations=449,','complete_tensor_observations=453,',"complete actual reference count");
  edit("qualify.py",'pure["public_frames"] == 4230 and pure["complete_owner_observations"] == 5370','pure["public_frames"] == 4270 and pure["complete_owner_observations"] == 5418',"qualification whole raw population");
  edit("qualify.py",'and pure["original_refusals"] == 570 and len(pure["trajectories"]) == 44','and pure["original_refusals"] == 574 and pure["complete_atomic_refusals"] == 570\n           and pure["saved6_prefix_commits"] == 4 and len(pure["trajectories"]) == 44',"all errors retained with explicit prefix count");
  edit("qualify.py",'    tensors = frames = refusals = 0\n','    tensors = frames = refusals = prefixes = errors = 0\n',"actual independent comparison counters");
  edit("qualify.py",'        refusals += 2 * left["rollback_frames"]\n','        refusals += 2 * left["rollback_frames"]\n        prefixes += 2 * left["saved6_prefix_commits"]\n        errors += 2 * left["status_error_frames"]\n',"all actual refusal and commit counts consumed");
  edit("qualify.py",'    G.need(tensors == 898 and frames == 4230 and refusals == 570 and len(states) == 2685,','    G.need(tensors == 906 and frames == 4270 and refusals == 570\n           and prefixes == 4 and errors == 574 and len(states) == 2709,',"entire new finite plan realized and no omitted error or state");
  edit("qualify.py",'actual_public_frames=frames, actual_protocol_refusals=refusals,','actual_public_frames=frames, actual_protocol_refusals=errors,\n                actual_atomic_refusals=refusals, actual_Saved6_prefix_commits=prefixes,',"avoid claiming selected commit as atomic refusal");
  edit("qualify.py",'same_transaction_pointer_length_live_and_bytes_preserved=True,','unselected_error_transaction_pointer_length_live_and_bytes_preserved=True,\n                selected_Saved6_actual_before_after_complete_bindings_compared=True,',"explicit separate error contract");
  edit("qualify.py","PASS_ALL_TWENTYTWO_BOOL_ORDINARY57_3435_DOUBLE_COLD_NATIVE_TRAJECTORIES","PASS_ALL_TWENTYTWO_SAVED6_3445_DOUBLE_COLD_NATIVE_TRAJECTORIES","current actual source native qualification");
  edit("qualify.py",'        G.need(reference["complete_actual_code"] == dict(helper=helper_code, cases=cases_code, adapter=adapter_code),','        prefix_code = G.verify_actual(adapter.P, HERE / "prefix-policy.py", G.contract()["local_inputs"]["prefix-policy.py"])\n        G.need(prefix_code == G.verify_actual(cases.P, HERE / "prefix-policy.py", G.contract()["local_inputs"]["prefix-policy.py"]),\n               "complete policy code agrees across actual adapters")\n        G.need(reference["complete_actual_code"] == dict(helper=helper_code, cases=cases_code, adapter=adapter_code,\n                                                         prefix_policy=prefix_code),',"every actual reference policy field consumed");
  edit("qualify.py","PASS_ACTUAL_DECLARED22_BOOL_ORDINARY57_3435_NATIVE_AND_REFERENCE","PASS_ACTUAL_DECLARED22_SAVED6_3445_NATIVE_AND_REFERENCE","new scoped complete actual comparison status");
  edit("qualify.py","PASS_BOUNDED_DECLARED22_BOOL_ORDINARY57_3435_ONLY","PASS_BOUNDED_DECLARED22_SAVED6_3445_ONLY","no historical qualification transfer");
  // Every other Python file imports the exact updated common module at admission.
  for(const file of ["native.py","replay.py","reference.py","qualify.py"]){
    edit(file,'COMMON_SHA = "'+id(input.original_files["common.py"]).sha256+'"','COMMON_SHA = "'+id(files["common.py"]).sha256+'"',"exact generated common pin "+file);
  }
  // Complete independent static planned census; these are not actual runtime results.
  const sum=key=>fixture.cases.reduce((a,c)=>a+c.plan[key],0);
  need(sum("public_frames")===2135&&sum("owner_observations")===2709&&sum("refusals")===287&&sum("tensors")===453,"all22 declared event populations");
  need(fixture.cases.reduce((a,c)=>a+(c.plan.prefix_commits??0),0)===2,"exact selected prefix event population");
  for(const f of ["cases.py","torch_case.py","native.py","replay.py","reference.py","qualify.py"]){
    need(!/(?:^|[\s,(])native_Owner_atomicity_preserved=True/.test(files[f]),"no false entire-Owner atomicity claim");
  }
  return {schema:"heptatorch.saved6-prefix.complete22-core-source.v1",files,ledgers,source_only:true};
};