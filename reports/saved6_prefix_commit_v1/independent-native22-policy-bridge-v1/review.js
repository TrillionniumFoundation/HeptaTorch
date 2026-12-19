function saved6AppPeerContext(input,identity){
 "use strict";
 const checks=[],need=(ok,label,details)=>{if(!ok)throw Error("Saved6 app peer: "+label);checks.push({label,status:"PASS",...(details===undefined?{}:{details})});},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const source={bytes:11342766,sha256:"79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"},Owner={bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"};
 const {core,derivation,bridge,roster,extra}=input,files={...core.complete_files,...bridge.complete_application_files},followup=[];
 need(eq(core.source,source)&&eq(core.Owner,Owner),"core/current source and Owner");
 need(core.scope.actual_native===false&&core.scope.actual_Torch===false,"core has no actual qualification");
 for(const row of bridge.complete_core_followup_edits){
  const raw=files[row.file];need(eq(identity(raw),row.before_whole)&&raw.split(row.before).length-1===1&&row.count===1,"exact final source guard input "+row.file);
  const fresh=raw.replace(row.before,row.after);need(eq(identity(fresh),row.after_whole)&&fresh.replace(row.after,row.before)===raw,"whole final guard forward/inverse "+row.file);files[row.file]=fresh;followup.push(row);
 }
 for(const name of ["fixture_lineage.py","README.md"])files[name]=extra[name];
 const verified=[];for(const row of roster.files)if(typeof files[row.name]==="string"){need(eq(identity(files[row.name]),{bytes:row.bytes,sha256:row.sha256}),"whole final source roster "+row.name);verified.push({name:row.name,blob:row.blob,identity:identity(files[row.name])});}
 need(verified.length===22,"all22 in-scope production sources match final29 roster");
 for(const [name,raw] of Object.entries(bridge.complete_gate_files))need(eq(identity(raw),input.independent_gate_pins[name]),"independently bound original gate "+name);
 function fn(raw,name,indent=""){
  const at=raw.indexOf(indent+"def "+name+"(");need(at>=0,"complete Python definition "+name);
  const a=raw.slice(at).split("\n");let end=a.length;
  for(let n=1;n<a.length;n++){const l=a[n];if(!l.trim()||l.trimStart().startsWith("#"))continue;if(l.length-l.trimStart().length<=indent.length){end=n;break;}}
  return a.slice(0,end).join("\n").trimEnd()+"\n";
 }
 function includes(raw,tokens,label){for(const token of tokens)need(raw.includes(token),label+" :: "+token);}
 function ordered(raw,tokens,label){let at=-1;for(const token of tokens){const next=raw.indexOf(token,at+1);need(next>at,label+" :: "+token);at=next;}}
 const unchanged=[];for(const [file,name,indent] of [["native.py","call","    "],["native.py","owner","    "],["replay.py","call","    "],["replay.py","owner","    "],["reference.py","tensor",""],["qualify.py","tensor_equal",""],["torch_case.py","negative","    "]]){
  const a=fn(derivation.original_files[file],name,indent),b=fn(files[file],name,indent);need(a===b,"entire original body "+file+":"+name);unchanged.push({file,name,identity:identity(a),boundary:"complete definition, trailing blank separators excluded"});
 }
 need(files["observer.py"].slice(files["observer.py"].indexOf("class Memory:"))===derivation.original_files["observer.py"].slice(derivation.original_files["observer.py"].indexOf("class Memory:")),"whole original Memory class unchanged");
 const fixture=JSON.parse(files["fixtures.json"]),previous=JSON.parse(derivation.original_files["fixtures.json"]),contract=JSON.parse(files["contract.json"]),gate=JSON.parse(bridge.complete_gate_files["contract.json"]),policy=files["prefix-policy.py"];
 const policies=JSON.parse(policy.match(/POLICIES = json\.loads\(r'''([\s\S]*?)'''\)/)[1]);
 need(eq(Object.keys(policies),["13","21"])&&fixture.cases.length===22&&previous.cases.length===22,"exact two policies and full22");
 return {input,identity,checks,need,eq,fn,includes,ordered,files,followup,verified,unchanged,fixture,previous,contract,gate,policy,policies,source,Owner};
}
function saved6AppPeerFixtures(c){
 const {need,eq,identity,fixture,previous,policies,contract}=c,selected=[],negatives=[],preserved=[];
 const fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset_elements","version","requires_grad","is_leaf","is_view","logical_bytes","logical_bytes_hex","storage_bytes_hex"];
 const totals={public_commands:0,public_frames:0,refusals:0,owner_observations:0,tensors:0,atomic_refusals:0,prefix_commits:0};
 for(let i=0;i<22;i++){
  const item=fixture.cases[i],old=previous.cases[i],r=item.recipe,p=item.plan,e=p.complete_noninitial_event_templates;
  need(p.index===i&&p.name===r.name,"ordered complete case "+i);
  const errors=e.filter(x=>x.expected_status&&[32,57].includes(x.opcode)),oldErrors=old.plan.complete_noninitial_event_templates.filter(x=>x.expected_status&&[32,57].includes(x.opcode));
  need(eq(errors,oldErrors),"all semantic error labels/opcodes/statuses "+i);
  negatives.push(...errors.map((v,ordinal)=>({case_index:i,ordinal,...v,selected_prefix:(i===13||i===21)&&v.label==="backward-first-retained"})));
  need(e.every(v=>v.opcode!==93)&&r.active_nonleaf_retains_grad_without_enable_expected===0,"retention remains disabled "+i);
  if(i!==13&&i!==21){need(eq(item,old),"entire original20 item "+i);preserved.push(i);}
  else{
   const policy=policies[String(i)],restored=JSON.parse(JSON.stringify(r));restored.name=old.recipe.name;restored.no_gradient_committed_on_refusal=true;
   need(eq(restored,old.recipe)&&r.name===old.recipe.name+"-audited-Saved6-prefix-commit","only two explicit recipe changes "+i);
   need(eq(item.reference,old.reference)&&eq(item.saved6_prefix_contract,policy)&&eq(identity(JSON.stringify(r)),policy.recipe_identity),"entire math/policy/recipe identity "+i);
   need(eq(Object.keys(policy.expected_tensor),fields)&&policy.expected_tensor.version===0&&!policy.expected_tensor.requires_grad&&policy.expected_tensor.is_leaf&&!policy.expected_tensor.is_view,"all14 full expected fields "+i);
   need(policy.expected_status===6&&policy.opcode===57&&policy.retain===1&&policy.bound_leaf==="c"&&eq(policy.unbound_leaves,["a","b"]),"exact error-prefix domain "+i);
   need(eq(Object.keys(r.inputs),["a","b","c"])&&Object.values(r.inputs).every(v=>v.dtype===0&&v.requires===1&&v.shape.length===5),"three original extended F32 inputs "+i);
   need(r.pre_backward_mutation.input==="a"&&r.pre_backward_mutation.public_opcode===201&&r.pre_backward_mutation.no_grad===1,"original public mutation retained "+i);
   const extra=["saved6-prefix-gradient:c:query","saved6-prefix-gradient:c:read","Owner-after-Saved6-prefix-commit","clear-Saved6-prefix-binding:c","get-cleared-Saved6-binding:c","saved6-held-after-clear:c:query","saved6-held-after-clear:c:read","Owner-after-Saved6-prefix-clear","release-public:${saved6-gradient:c}","released-public-handle-refusal:${saved6-gradient:c}"];
   for(const label of extra)need(e.filter(v=>v.label===label).length===1,"one extra lifecycle event "+i+":"+label);
   need(eq(e.filter(v=>!extra.includes(v.label)).map(v=>({...v,label:v.label.replace("saved6-get-gradient:","refused-backward-zero-gradient:")})),old.plan.complete_noninitial_event_templates),"complete original event list restored "+i);
   need(eq(p.complete_tensor_observation_labels.filter(v=>!["saved6-prefix-gradient:c","saved6-held-after-clear:c"].includes(v)),old.plan.complete_tensor_observation_labels),"every original Tensor position preserved "+i);
   const at=n=>e.findIndex(v=>v.label===n);
   const sequence=["backward-first-retained","saved6-get-gradient:a","saved6-get-gradient:b","saved6-get-gradient:c","saved6-prefix-gradient:c:read","clear-Saved6-prefix-binding:c","get-cleared-Saved6-binding:c","saved6-held-after-clear:c:query","saved6-held-after-clear:c:read","release-public:${saved6-gradient:c}","released-public-handle-refusal:${saved6-gradient:c}"];
   for(let n=1;n<sequence.length;n++)need(at(sequence[n-1])<at(sequence[n]),"actual protocol ordering "+i+":"+sequence[n]);
   need(e[at("clear-Saved6-prefix-binding:c")].opcode===92&&e[at("get-cleared-Saved6-binding:c")].opcode===91&&e[at("release-public:${saved6-gradient:c}")].opcode===202&&e[at("released-public-handle-refusal:${saved6-gradient:c}")].expected_status===1,"exact public clear/drop/stale operations "+i);
   selected.push({index:i,policy,original_atomic_recipe:old.recipe,complete_new_plan:p});
  }
  const refused=e.filter(v=>v.expected_status!==0).length,prefix=(i===13||i===21)?1:0;
  need(e.length===p.public_commands&&e.length+1===p.public_frames&&refused===p.refusals,"entire public census "+i);
  need(p.owner_observations===p.public_frames+2*refused&&p.tensors===p.complete_tensor_observation_labels.length,"whole Owner and Tensor census "+i);
  need((p.prefix_commits||0)===prefix&&(p.atomic_refusals??p.refusals)===refused-prefix,"atomic versus prefix count "+i);
  for(const k of ["public_commands","public_frames","refusals","owner_observations","tensors"])totals[k]+=p[k];totals.atomic_refusals+=refused-prefix;totals.prefix_commits+=prefix;
 }
 need(preserved.length===20&&selected.length===2&&negatives.length===29&&negatives.filter(v=>v.selected_prefix).length===2,"complete29 negative scope with27 unchanged policies");
 need(eq(totals,{public_commands:2113,public_frames:2135,refusals:287,owner_observations:2709,tensors:453,atomic_refusals:285,prefix_commits:2}),"independent complete per-cold totals");
 need(eq(totals,fixture.planned_current_population.per_cold)&&eq(totals,contract.planned_population.per_cold),"fixture/contract full population equal");
 const pop=contract.planned_population;
 need(pop.native_processes===44&&pop.public_frames===2*totals.public_frames&&pop.whole_owner_reads===2*totals.owner_observations&&pop.complete_tensor_comparisons===2*totals.tensors&&pop.reference_trajectories===22&&pop.reference_supervised_numerical_processes===1,"all original44 native and one22-trajectory Torch plan");
 c.fixture_report={selected,preserved,negatives,totals};
}

function saved6AppPeerPolicy(c){
 const {need,fn,includes,ordered,files,policy,identity}=c;
 const selected=fn(policy,"selected"),request=fn(policy,"request"),snapshot=fn(policy,"snapshot"),transition=fn(policy,"transition"),cleared=fn(policy,"cleared"),gradient=fn(policy,"gradient");
 includes(selected,["if str(index) not in POLICIES:",'"saved6_prefix_contract" not in item','identity(canonical(item["recipe"])) == expected["recipe_identity"]','item["recipe"]["no_gradient_committed_on_refusal"] is False','item["recipe"]["backward_expected_error"] == 6'],"policy exact declared two cases");
 includes(request,["policy == POLICIES[str(policy[\"case_index\"])]",'label == policy["event_label"]',"len(commands) == 1 and len(commands[0]) == 4","opcode == 57 and retain == 1","0 < root < 1 << 64 and 0 < seed < 1 << 64 and root != seed"],"one literal ordinary57 request");
 includes(snapshot,["memory = memory_type(raw)","memory.q(0) == memory.q(80) == memory.q(96) == memory.q(104) == 0","memory.q(3968) == memory.q(3976) == 0","memory.q(4088) & 255 == 0","set(handles) == set(expected_roles)","len(set(handles.values())) == len(handles)","memory.capture(handles[name])[\"complete\"]",'d[5] == 25 and d[41] == 0 and d[20] == d[32] == 0',"d[35] != 0 and d[36] != 0","memory.row(5, token)","memory.row(3, saved_row[3])","fresh=version_row[2] == saved_row[4]","for node in range(1, memory.q(8)):","if d[38]:","d[52] == 0 and d[20] == d[32] == 0","for kind in range(1, 9):","for slot in range(1, memory.slots + 1):","base = 139264","row[1] in (0, 1)","token = row[0] << 32 | kind << 24 | slot","node=str(d[48]), incarnation=str(d[49]), flag=str(d[45])"],"complete actual boundary reader source");
 includes(transition,['before["owner"] != after["owner"]','== ["a", "b", "c"]','all(v == empty for v in before["complete_required_leaf_bindings"].values())','after["complete_required_leaf_bindings"]["a"] == after["complete_required_leaf_bindings"]["b"] == empty','binding["flag"] == "1" and node != "0" and binding["incarnation"] != "0"',"set(after_nodes) - set(before_nodes) == {node} and set(before_nodes) <= set(after_nodes)","g[25] == 0 and g[26] == g[50] == 1","g[45] == g[48] == g[49] == 0",'want[45], want[48], want[49] = "1", node, binding["incarnation"]','after_nodes[key] == want','now[field] == old[field]','after["complete_graph_Saved"] == before["complete_graph_Saved"]','before["complete_graph_Saved"]["m"]["a"]["fresh"] is False','if (name, side) != ("m", "a")','new_tables[kind].get(token) == row','new_tables["5"] == old_tables["5"]','set(new_tables["6"]) - set(old_tables["6"]) == {geometry_hold}',"hold[3:] == [1, 4, int(node), g[40], 64 + 16 * g[0]]"],"exact committed prefix ownership and Saved invariants");
 includes(cleared,['all(value == empty for value in after["complete_required_leaf_bindings"].values())','after["original_role_tensors"] == before["original_role_tensors"]','after["complete_graph_Saved"] == before["complete_graph_Saved"]','held["complete_descriptor_words"][25] == "1"','held["complete_descriptor_words"][26] == held["complete_descriptor_words"][50] == "0"'],"actual post-public-clear binding and lifetime source");
 includes(gradient,['{key: observed[key] for key in FIELDS} == policy["expected_tensor"]','observed["grad_fn"] is None'],"entire declared14 expected fields and leaf history");
 need(!/\b(exec|eval|setattr|putw|memcpy|fill_|backward|torch\.|subprocess)\s*\(/.test(policy),"reader contains no dynamic execution or Owner mutation calls");
 const execute=fn(files["cases.py"],"execute");
 const prefixCall=fn(files["cases.py"],"call_saved6","    ");
 ordered(prefixCall,['before_boundary = P.snapshot(before["bytes"]','replies = run.call_saved6','current = run.owner(label + ":committed")','after_boundary = P.snapshot(current["bytes"]','saved6_transition = P.transition'],'actual whole snapshots surround only selected real call');
 includes(prefixCall,['words == [57, tokens[recipe["operations"][-1]["name"]], tokens["seed"], 1]','set(current) == {"pointer", "length", "bytes", "live"}','current["length"] == len(current["bytes"]) and replies == []','complete_Owner_unchanged=False, error_prefix_policy=prefix_policy["policy"]'],"complete actual request/Owner receipt source");
 const prefixBranch=c.input.derivation.pieces.casesPrefixBranch;
 need(execute.includes(prefixBranch),"complete source-preserved lifecycle branch");
 ordered(prefixBranch,['one(call([91, tokens[name]]','live.append(token)','gradient_capture = tensor','P.gradient(observations[-1]["comparison"]','audit("Owner-after-Saved6-prefix-commit")','one(call([92, tokens["c"], 0]','one(call([91, tokens["c"]]','held = tensor','projection(held) == projection(gradient_capture)','clear_proof = P.cleared','saved6_events.append'],'public91 acquisition precedes public92 cleanup and held observation');
 includes(prefixBranch,['gradient_capture["node"] == saved6_transition["actual_partial_gradient_node"]','gradient_capture["complete_descriptor_words"][25] == "1"','gradient_capture["complete_descriptor_words"][26] ==','gradient_capture["complete_descriptor_words"][50] == "1"','("complete_tensor_row", "complete_storage_row", "complete_Version_row", "geometry")'],"same private node published once and unchanged held storage");
 includes(execute,['handles_by_role["saved6-gradient:c"]','complete_saved6_negative_events=saved6_events','complete_final_empty_Owner=final_empty'],"prefix transcript and final empty Owner retained");
 for(const name of ["native.py","replay.py"]){
  const body=fn(files[name],"call_saved6","    ");
  ordered(body,['P.request(commands, label, policy)','before = ',name==="native.py"?'response = self.run.session.exchange(request)':'request, response = self.requests[self.calls], self.responses[self.calls]','actual, replies = self.wire.parse(response)','after = '],"matching real frame/snapshot order "+name);
  includes(body,['getattr(self, "case_policy", None) == policy','actual == 6 and replies == []','before["bytes"] != after["bytes"]','before["live"] == after["live"] == 1','self.saved6_commits += 1'],"bounded selected error path "+name);
 }
 includes(fn(files["replay.py"],"call_saved6","    "),['request == self.wire.packet(commands)','self.frames[self.calls - 1] == record'],"pure reader consumes same entire actual wire and receipt");
 const trajectory=fn(files["torch_case.py"],"trajectory"),negative=fn(files["torch_case.py"],"negative","    "),compare=fn(files["torch_case.py"],"compare_trajectory");
 ordered(negative,['before = {','invoke()','except RuntimeError as error:','after = {','negative_events.append(event)','return event'],"complete actual Torch before/after retained before cleanup");
 const torchBranch=c.input.derivation.pieces.torchPrefixBranch;
 need(trajectory.includes(torchBranch),"complete exact new actual Torch branch");
 ordered(torchBranch,['event = negative(','P.gradient(event["actual_leaf_gradients_after"]["c"]','held_prefix = tensors["c"].grad','capture(held_prefix, "saved6-prefix-gradient:c"','tensors["c"].grad = None','capture(held_prefix, "saved6-held-after-clear:c"'],"actual error event persists before declared cleanup");
 need((torchBranch.match(/tensors\["c"\]\.grad = None/g)||[]).length===1&&!/event\[[^\n]+(?:=|\.clear\()/m.test(torchBranch.replace(/==/g,"__EQ__")),"cleanup changes actual future binding once and does not overwrite captured event");
 includes(compare,['for native_row, reference_row in zip(left, right):','original_tensor_equal(native_row["comparison"], reference_row["tensor"])','for phase in ("before", "after"):','for name in ("a", "b", "c"):','original_tensor_equal(native_value, reference_value)','event["actual_all_leaf_gradients_none"] is False','native_event["actual_all_leaf_gradients_none"] is False','need(phases[label]["complete_Owner_unchanged"]','event["actual_all_leaf_gradients_none"] is True'],"all Tensor population and six selected bindings plus unchanged unselected negative policy");
 const originalRunner=c.input.extra["original_runner.py"],originalCall=fn(originalRunner,"call","    ");
 includes(originalCall,['before = self.owner(', 'after = self.owner(', 'self.rollbacks += 1'],"original failure still reads both complete Owner snapshots");
 c.policy_report={source_definitions:["selected","request","snapshot","transition","gradient","cleared"].map(name=>({name,identity:identity(fn(policy,name))})),actual_memory_observer_executed:false,actual_Torch_executed:false,actual_native_executed:false,scope:{selected_cases:[13,21],complete_semantic_negatives:29,unselected_atomic_policies:27,one_public91_acquisition_per_selected_gradient:true,multiple_public_acquisition_claim:false,pool_growth_not_assumed_equal_to_source_model:true},lifecycles:[{phase:"committed error6 prefix before public91",public_count:0,private_count:1,incoming_count:1},{phase:"one actual public91",public_count:1,private_count:1,incoming_count:1},{phase:"public92 clear then held observation",public_count:1,private_count:0,incoming_count:0},{phase:"ordinary release and stale query",required_state:"released handle and original empty Owner reader"}],limitations:["Source guards are not proof that a future native run satisfies them.","The readonly policy observes all live descriptor words and object rows; it does not replace the full Owner CAS or original final-empty reader.","Two semantic policies are separately named and are not applied to any other negative event."]};
}
function saved6AppPeerBridge(c){
 const {need,eq,identity,fn,includes,ordered,files,contract,gate,source,Owner}=c;
 const old=JSON.parse(c.input.derivation.original_files["contract.json"]),bridge=JSON.parse(files["source-binding.json"]),code=files["source_binding.py"];
 for(const key of ["reference","supervision_seconds","source_gate_timeout_seconds","original_stage_inputs","archive"])need(eq(contract[key],old[key]),"entire unchanged resource/reference contract "+key);
 need(contract.source_functions===3445&&eq(contract.source,source)&&eq(contract.required_Owner,Owner),"current actual source and Owner exact");
 need(gate.functions===3445&&gate.units===63&&gate.cold_builds===2&&gate.expected_application_compiler_linker_children===128&&eq(gate.candidate,source)&&eq(gate.Owner_source,Owner),"application and native producer population/interface");
 need(eq(contract.native_gate.contract,identity(c.input.bridge.complete_gate_files["contract.json"]))&&contract.native_gate.namespace==="tools/current_runtime/saved6_prefix_native3445_v1","entire fixed producer contract");
 for(const [name,raw] of Object.entries(c.input.bridge.complete_gate_files))need(eq(contract.producer_inputs[contract.native_gate.namespace+"/"+name],identity(raw)),"exact native gate producer pin "+name);
 need(eq(bridge.current,source)&&eq(bridge.Owner,Owner)&&eq(bridge.parent,contract.historical_fixture_source),"current and historical source roles remain distinct");
 need(eq(identity(bridge.complete_previous_binding_module),bridge.previous_binding_module)&&eq(identity(bridge.complete_previous_binding),bridge.previous_binding),"complete immutable previous source validator module and input");
 need(eq(bridge.complete_stages.map(x=>x.name),["retained_freed7_four_helpers","Int64_exact_argument","Saved6_six_helpers"]),"all three source stages in order");
 for(let i=0;i<3;i++){
  const row=bridge.complete_stages[i];
  need(i===0?eq(row.parent,bridge.previous_application_source):eq(row.parent,bridge.complete_stages[i-1].current),"whole intermediate source linkage "+i);
  if(row.complete_append){need(eq(identity(row.complete_append),row.append)&&row.current.bytes===row.parent.bytes+row.append.bytes,"entire append bytes/count "+i);need(row.added_names.length===(i===0?4:6),"exact appended helper count "+i);}
  else{need(eq(identity(row.complete_before),row.before)&&eq(identity(row.complete_after),row.after)&&row.complete_before.split("\n")[0]===row.complete_after.split("\n")[0],"entire exact Int64 body/ABI pair");need(row.current.bytes===row.parent.bytes+row.after.bytes-row.before.bytes,"exact Int64 whole-length difference");}
 }
 need(eq(bridge.complete_stages[2].current,source),"full declared final source identity");
 const bind=fn(code,"bind"),prev=fn(code,"previous_binding"),restore=fn(code,"restore_append"),arg=fn(code,"restore_argument");
 ordered(bind,['original, p6 = restore_append(raw, stages[2])','retained, pi = restore_argument(original, stages[1])','previous, p4 = restore_append(retained, stages[0])','historical, prior_proof = previous_binding(previous, binding)'],"exact backward historical reconstruction order");
 includes(restore,['raw[at:] == suffix and raw.count(suffix) == 1','global_inverse == parent and identity(parent) == row["parent"]','list(table) == list(old_table) + row["added_names"]','all(table[name] == value for name, value in old_table.items())'],"unchanged whole append guard source");
 includes(arg,['global_inverse == coordinate_inverse and identity(global_inverse) == row["parent"]','list(a) == list(b) and [name for name in a if a[name] != b[name]] == [row["target"]]'],"single whole argument edit guard source");
 includes(prev,['module.SOURCE == PREVIOUS and module.PARENT == PARENT and module.BINDING == PREVIOUS_BINDING','report["reconstructed_parent_executed"] is False'],"old validators stay source-only");
 includes(bind,['len(old) == 3435 and len(new) == 3445','changed == [stages[1]["target"]]','all(old[name].splitlines()[0] == new[name].splitlines()[0] for name in old)'],"existing function/ABI guard source");
 let owner=bridge.complete_original_Owner;
 need(eq(identity(owner),{bytes:bridge.original_Owner.bytes,sha256:bridge.original_Owner.sha256}),"entire original23247 Owner");
 const ownerChanges=[];
 for(const [i,r] of bridge.complete_Owner_source_edits.entries()){
  need(eq(identity(owner),r.whole_before)&&owner.split(r.before).length-1===1&&owner.slice(r.offset,r.offset+r.before.length)===r.before,"full intermediate Owner "+i);
  const after=owner.slice(0,r.offset)+r.after+owner.slice(r.offset+r.before.length);
  need(eq(identity(after),r.whole_after)&&after===owner.replace(r.before,r.after)&&after.split(r.after).length-1===1,"Owner full forward "+i);
  need(after.replace(r.after,r.before)===owner&&after.slice(0,r.offset)+r.before+after.slice(r.offset+r.after.length)===owner,"Owner both full inverses "+i);
  ownerChanges.push({before:r.whole_before,after:r.whole_after,offset:r.offset});owner=after;
 }
 need(owner===bridge.complete_current_Owner&&eq(identity(owner),Owner),"complete actual Owner contract, all three edits");
 const cold=files["cold_binding.py"],coldFn=fn(cold,"bind");
 includes(coldFn,['source_root.name == "admission" and cold_root.name == "cold"','source_root.parent == cold_root.parent','contract["functions"] == 3445 and contract["units"] == 63','contract["expected_application_compiler_linker_children"] == 128','"PASS_COMPLETE_SAVED6_PREFIX3445_DOUBLE_COLD_BUILD_ONLY"','all(registry[k] is False for k in ("application_executed", "Torch_executed",','list(controller.NORMAL) + ["custody"]','row["argv"] == argv','row["cwd"] == str(native_baseline) and row["timeout_seconds"] == 1800','old.check_receipt(row["process_receipt"], directory)','report["status"] == row["producer_status"] == expected','rebuilt == original','admitted["complete_source_proof"] == proof and admitted["complete_source_binding"] == source_binding','len(proof["complete_strict_source_result"]["complete_Owner_import_ABIs"]) == 21','source_root / "saved6-composition/owners.hepta"','("source/units/owners.hepta", "native/owners.hepta")','reads.bind(actual_path, value["required_Owner"]) == actual_owner','reads.bind(directory / "runtime.hepta", FIXED_SOURCE) == core','reads.bind(directory / "heptatorch", original["native"])','reads.bind(root / "run.json") == registry_raw'],"complete actual cold/Owner/two image binding");
 const paths=["admission/saved6-composition/owners.hepta","cold/a/source/units/owners.hepta","cold/a/native/owners.hepta","cold/b/source/units/owners.hepta","cold/b/native/owners.hepta"];
 need(eq(contract.native_gate.complete_actual_Owner_paths,paths)&&contract.native_gate.actual_image_identity_not_prebound===true,"five actual Owner paths and no fabricated runtime ELF pin");
 for(const name of ["native.py","replay.py"]){
  includes(files[name],['binding["Owner_source"] == G.contract()["required_Owner"]','len(binding["complete_actual_Owner_files"]) == 5','memory.validate_source(source)','cases.validate_legacy_protocol_source(historical_parent, legacy_evidence)','cases.validate_created_leaf_protocol_source(historical_parent, created_evidence)'],"native/pure actual source versus historical validator separation "+name);
 }
 const ledger=JSON.parse(files["cold-reader-edits.json"]);let coldRaw=c.input.bridge.complete_gate_files["cold.py"];
 need(eq(identity(coldRaw),ledger.original)&&ledger.edits.length===4,"complete original read-only cold derivation basis");
 for(const [i,r] of ledger.edits.entries()){
  need(eq(identity(coldRaw),r.before_source)&&coldRaw.slice(r.at,r.at+r.before.length)===r.before&&coldRaw.split(r.before).length-1===1,"exact complete cold edit origin "+i);
  const next=coldRaw.replace(r.before,r.after);
  need(eq(identity(next),r.after_source)&&next.replace(r.after,r.before)===coldRaw&&next.slice(0,r.at)+r.before+next.slice(r.at+r.after.length)===coldRaw,"read-only cold complete forward and both inverses "+i);coldRaw=next;
 }
 need(coldRaw===files["complete-cold-reader.py"]&&eq(identity(coldRaw),ledger.current),"whole original cold reader retained outside four edits");
 need(!coldRaw.includes("supervisor.execute(")&&coldRaw.includes('decode(read(directory / "runner.json")[0])'),"cold reader consumes recorded process outcomes and never reexecutes compiler");
 includes(fn(c.input.bridge.complete_gate_files["source.py"],"bind"),["Owner_source=contract[\"Owner_source\"]","complete_strict_source_result=strict","return proof, binding"],"producer exact source.bind interface");
 includes(fn(c.input.bridge.complete_gate_files["source.py"],"admit"),['"saved6-composition"','"complete-source/composed.hepta"','complete_source_proof=proof, complete_source_binding=binding'],"producer exact admission lifecycle interface");
 includes(files["run.py"],['("producer-root", "native-baseline", "upstream", "source", "cold", "private-root", "output")','"--binding", str(binding)','helper.supervise(supervisor, argv, reference_execution, 300','G.dump(output / "report.json", result)'],"seven CLI arguments, actual reference budget and final report retention");
 c.bridge_report={whole_Owner_edits:ownerChanges,complete_current_Owner:Owner,current_source:source,historical_source_only:bridge.parent,previous_source_only:bridge.previous_application_source,complete_current_gate_contract:identity(c.input.bridge.complete_gate_files["contract.json"]),gate_publication_as_received:contract.native_gate.publication_commit,gate_publication_pending_as_received:contract.native_gate.publication_pending,actual_Owner_paths:paths,actual_image_identity_prebound:false,cold_reader_edits:ledger.edits,complete_reader:identity(coldRaw),actual_source_binder_executed:false,actual_ancestor_HIA_executed:false,actual_images_received:false,scope:"All bridge checks are source/interface checks. No native report, Owner snapshot, or image is simulated."};
}
function saved6AppPeerMath(c){
 const {need,eq,policies,fixture}=c,operations=[];
 function norm(n,e){if(n===0n)return {n:0n,e:0};while((n&1n)===0n){n>>=1n;e++;}return {n,e};}
 function bits(v){let n=v.n<0n?-v.n:v.n;return n===0n?0:n.toString(2).length;}
 function asRow(v){return {numerator:String(v.n),power2:v.e,significand_bits:bits(v)};}
 function finiteExact(v,label){const k=bits(v),top=v.e+k-1;need(k<=24&&(v.n===0n||(top>=-126&&top<=127)),"exact dyadic binary32 operation "+label);return v;}
 function operation(kind,a,b,label){const e=Math.min(a.e,b.e),v=kind==="multiply"?norm(a.n*b.n,a.e+b.e):norm((a.n<<BigInt(a.e-e))+(b.n<<BigInt(b.e-e)),e);finiteExact(v,label);operations.push({label,kind,left:asRow(a),right:asRow(b),result:asRow(v)});return v;}
 function fromHex(hex){need(/^[0-9a-f]{8}$/.test(hex),"full source binary32 literal");const w=BigInt("0x"+hex.match(/../g).reverse().join("")),sign=(w>>31n)?-1n:1n,ex=Number((w>>23n)&255n),m=w&0x7fffffn;need(ex!==255,"finite source binary32 literal");return norm(sign*(ex===0?m:(1n<<23n)+m),ex===0?-149:ex-127-23);}
 function hex(v){if(v.n===0n)return "00000000";const k=bits(v),ex=v.e+k-1;need(k<=24&&ex>=-126&&ex<=127,"exact output binary32 normal");const n=v.n<0n?-v.n:v.n,sign=v.n<0n?1n<<31n:0n,m=(n<<BigInt(24-k))-(1n<<23n),w=sign+(BigInt(ex+127)<<23n)+m;return [0,8,16,24].map(s=>Number((w>>BigInt(s))&255n).toString(16).padStart(2,"0")).join("");}
 function matrix(row,label){need(row.dtype===0&&row.shape.length===5&&row.shape.slice(0,-2).every(n=>n===1),"actual two-case singleton batch F32 "+label);const r=row.shape[3],k=row.shape[4],out=[];for(let i=0;i<r;i++)for(let j=0;j<k;j++){const at=(row.offset+i*row.strides[3]+j*row.strides[4])*8;need(at>=0&&at+8<=row.physical_hex.length,"literal physical layout coverage "+label);const v=fromHex(row.physical_hex.slice(at,at+8));need(hex(v)===row.physical_hex.slice(at,at+8),"roundtrip exact literal bits "+label+":"+i+":"+j);out.push(v);}return {r,k,v:out};}
 function transpose(a){return {r:a.k,k:a.r,v:Array.from({length:a.r*a.k},(_,z)=>a.v[(z%a.r)*a.k+Math.floor(z/a.r)])};}
 function multiply(a,b,label){need(a.k===b.r,"matrix contraction dimensions "+label);const out=[];for(let i=0;i<a.r;i++)for(let j=0;j<b.k;j++){let sum={n:0n,e:0};for(let k=0;k<a.k;k++){const q=operation("multiply",a.v[i*a.k+k],b.v[k*b.k+j],label+":mul:"+i+":"+j+":"+k);sum=operation("add",sum,q,label+":sum:"+i+":"+j+":"+k);}out.push(sum);}return {r:a.r,k:b.k,v:out};}
 function add(a,b,label){need(a.r===b.r&&a.k===b.k,"same complete accumulation shape "+label);return {r:a.r,k:a.k,v:a.v.map((v,i)=>operation("add",v,b.v[i],label+":"+i))};}
 function rec(a){return {rows:a.r,cols:a.k,exact_dyadics:a.v.map(asRow),logical_hex:a.v.map(hex).join("")};}
 const cases=[];
 for(const index of [13,21]){
  const item=fixture.cases[index],r=item.recipe,pol=policies[String(index)],A=matrix(r.inputs.a,index+":a"),B=matrix(r.inputs.b,index+":b"),C=matrix(r.inputs.c,index+":c"),S=matrix(r.seed,index+":seed"),M=multiply(A,B,index+":M=A*B");
  need(M.v.map(hex).join("")===item.reference.forward.m.logical_hex,"entire original cached M exact bits "+index);
  let dc,terms;
  if(index===13){dc=multiply(transpose(M),S,"13:M^T*S");terms=[dc];}
  else{const Y=multiply(M,C,"21:Y=M*C");need(Y.v.map(hex).join("")===item.reference.forward.y.logical_hex,"entire original cached Y exact bits 21");const direct=multiply(transpose(Y),S,"21:Y^T*S"),toY=multiply(S,transpose(C),"21:S*C^T"),inner=multiply(transpose(M),toY,"21:M^T*(S*C^T)");dc=add(direct,inner,"21:sharedC sum");terms=[direct,inner];}
  need(dc.v.map(hex).join("")===pol.expected_tensor.logical_bytes_hex&&pol.expected_tensor.logical_bytes_hex===pol.expected_tensor.storage_bytes_hex,"all independent committed c gradient bits "+index);
  need(eq(dc.v.map(asRow),pol.independent_math.exact_dyadics),"independent full normalized dyadics "+index);
  need(dc.r===2&&dc.k===2&&pol.expected_tensor.numel===4&&pol.expected_tensor.logical_bytes===16,"full expected derivative extent "+index);
  cases.push({index,formula:index===13?"M^T*S with cached forward M=A*B":"Y^T*S + M^T*(S*C^T) with cached forward M=A*B and Y=M*C",complete_terms:terms.map(rec),complete_derivative:rec(dc),mutation_scope:"A is mutated publicly after forward; these c derivatives use the original cached forward results before the stale inner Saved check. No mutated A is substituted into the cached forward M."});
 }
 c.math_report={status:"PASS_TWO_EXACT_DYADIC_SOURCE_FORMULAS",case_indices:[13,21],cases,complete_operations:operations,reference_reverse_function_called:false,Torch_executed:false,HIA_executed:false,owner_observation_executed:false,scope:"Independent direct chain-rule source arithmetic for c, not a prediction that any actual scheduler/Owner/Version/storage predicate has passed."};
}
function saved6AppPeerSourcePaths(c){
 const {need,eq,identity,includes,ordered}=c,q=c.input.binding_bodies,supplement=c.input.public_paths,basis=c.input.source_basis;
 const functions={},origins={};
 for(const [packet,table] of [["binding13",q.complete_functions],["public_paths",supplement.complete_functions],["final_clear_paths",c.input.final_clear_paths.complete_functions]]){
  for(const [name,row] of Object.entries(table)){
   need(eq(identity(row.complete_source),{bytes:row.bytes,sha256:row.sha256}),"complete original public function pin "+packet+":"+name);
   need(row.complete_source.startsWith("fn "+name+"(")&&row.complete_source.endsWith("end\n")&&(row.complete_source.match(/^fn /gm)||[]).length===1,"entire actual named function "+packet+":"+name);
   if(functions[name])need(functions[name]===row.complete_source,"overlapping full public bodies equal "+name);else functions[name]=row.complete_source;
   (origins[name]||(origins[name]=[])).push({packet,unit:row.unit,unit_offset:row.unit_offset,identity:identity(row.complete_source)});
  }
 }
 for(const row of q.complete_current_parent_lock_matches)need(eq(identity(functions[row.name]),row.complete_parent_lock_identity),"full old-current locked public body "+row.name);
 need(eq(q.current_source,c.source)&&q.full_current_invariance_basis.none_of_13_requested_bodies_modified===true,"public-body invariance evidence is bound to exact3445 source");
 for(const [name,row] of Object.entries(basis.complete_functions))need(eq(identity(row.body),{bytes:row.bytes,sha256:row.sha256}),"complete original boundary field source "+name);
 need(eq(identity(basis.complete_accumulate),basis.accumulate_identity),"entire actual original leaf accumulate");
 const dispatch=functions.gradient_object_command,finish=functions.ranknshared3230_assign_finish;
 includes(dispatch,['"function":"gradient_get_public"','"value":92','"function":"ranknmmad3128_gradient_public"','"function":"rankngrad3227_public_optional"','"function":"ranknshared3230_assign_finish"'],"actual public91/92 dispatcher target bindings");
 ordered(finish,['"function":"gradient_assign"','branch success finish(', '"function":"finish_command"','branch finished old(', '"function":"ranknshared3230_census"'],"public92 high-rank assignment guarded finish and census");
 includes(functions.ranknshared3230_previous_gradient_assign,['nonzero:bool = compare.ne(gradient,zero_value)','selected:bool = bool.and(high,nonzero)','"function":"rankngrad3227_previous_gradient_assign"'],"zero assignment explicitly falls through original previous path");
 includes(functions.ranknretain_v1_grad_get,['"value":384','branch a8 empty() bound(','"function":"native_softmin_protocol_public_count"','branch a16 publish(s_bound,g_bound) retain(s_bound,g_bound)','"function":"ranknmmad3128_publish"','"function":"native_softmin_protocol_public_acquire"'],"actual getter chooses first publication versus additional acquisition");
 includes(functions.ranknmmad3128_retained_publish,['"value":192','"function":"so_slot_drop"','"function":"so_slot_new"','public_word:u64 = select(already_public,previous_public_word,v163)'],"first publication preserves node and renews public Tensor token");
 includes(basis.complete_accumulate,['"value":400','"value":200','"function":"ranknmmad3128_gradient_retain"','call(s_ok2,a40,a38) {"function":"putw"}','"value":384','"value":392','"value":360'],"private first binding and descriptor offsets");
 ordered(functions.ranknmmad3128_unbind,['"value":392','"value":384','"value":360','"function":"ranknmmad3128_gradient_release"'],"normal unbind zeroes all three leaf fields before private release");
 includes(functions.ranknmmad3128_gradient_retain,['"function":"node_retain"','int.add.wrap(v45,v46)','"value":400'],"one private reference plus graph node retain");
 includes(functions.ranknmmad3128_gradient_release,['int.sub.wrap(v33,v34)','"value":400','"function":"node_release"'],"one private reference subtraction plus graph release");
 includes(functions.rankngrad3227_previous_gradient_assign,['"value":4','"function":"ranknmmad3128_leaf"','branch v9 clear(clear_gate_s,clear_gate_node) bad(clear_gate_s)','"function":"ranknmmad3128_grad_clear"'],"zero-gradient high-rank leaf reaches original clear");
 ordered(functions.ranknmmad3128_grad_clear,['"function":"ranknmmad3128_unbind"','branch a5 ok1(','"function":"graph_collect"'],"unbind success dominates normal graph collection");
 includes(functions.node_retain,['"value":208','"value":4294967295','int.add.wrap(v22,v27)'],"incoming retain original field and saturation bound");
 includes(functions.node_release,['"value":208','compare.eq(v12,v13)','int.sub.wrap(v22,v27)','"function":"gradient_gc_enqueue"'],"incoming release original underflow guard and cleanup scheduling");
 const partialNames=Object.keys(functions),calls=[...new Set(partialNames.flatMap(name=>[...functions[name].matchAll(/"function":"([^"]+)"/g)].map(x=>x[1])))],external=calls.filter(name=>!functions[name]);
 c.public_path_report={complete_selected_body_identities:partialNames.map(name=>({name,identity:identity(functions[name]),origins:origins[name]})),shared_source_basis:identity(JSON.stringify(basis)),outside_selected_body_set:external,complete_transitive_closure_claim:false,raw_Owner_executed:false,notes:["The actual high-rank public92 dispatcher calls ranknshared3230_assign_finish, which then calls gradient_assign, rather than bypassing the dispatcher.","The readonly policy identifies the private node/incarnation before publication; first publication may renew its public token. It does not require a stale private token to survive.","Only one public91 acquisition of the new c gradient is required in these two profiles; no low-rank idempotent-getter or repeated-public-acquire qualification is transferred.","Exact successful counts are runtime acceptance requirements. Source reading does not establish a live Owner transition or trap/rollback equivalence."]};
}
function saved6AppPeerFinalPublication(c){
 const {need,eq,identity}=c,finalRaw=c.input.final_contract.raw,final=JSON.parse(finalRaw),original=c.contract,diffs=[];
 function difference(a,b,path){if(eq(a,b))return;if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)){for(const k of new Set([...Object.keys(a),...Object.keys(b)]))difference(a[k],b[k],path.concat(k));}else diffs.push({path,before:a,after:b});}
 difference(original,final,[]);
 need(eq(identity(finalRaw),{bytes:c.input.final_contract.pin.bytes,sha256:c.input.final_contract.pin.sha256}),"full final published-gate contract pin");
 need(eq(diffs,[{path:["native_gate","publication_commit"],before:null,after:"9032108337b80ec7e4123495d5a5622302b643a2"},{path:["native_gate","publication_pending"],before:true,after:false},{path:["shared_cold_execution","native_gate_publication"],before:null,after:"9032108337b80ec7e4123495d5a5622302b643a2"}]),"only three explicit gate-publication fields changed");
 const reverse=JSON.parse(finalRaw);reverse.native_gate.publication_commit=null;reverse.native_gate.publication_pending=true;reverse.shared_cold_execution.native_gate_publication=null;
 need(eq(reverse,original),"final contract complete semantic inverse");
 let textual=c.files["contract.json"];
 for(const [a,b] of [['"publication_commit": null','"publication_commit": "9032108337b80ec7e4123495d5a5622302b643a2"'],['"publication_pending": true','"publication_pending": false'],['"native_gate_publication": null','"native_gate_publication": "9032108337b80ec7e4123495d5a5622302b643a2"']]){
  need(textual.split(a).length-1===1,"one exact final contract textual edit "+a);const next=textual.replace(a,b);need(next.replace(b,a)===textual,"whole final contract edit inverse "+a);textual=next;
 }
 need(textual===finalRaw,"entire final contract bytes reproduced by three edits");
 c.final_publication_report={complete_contract:c.input.final_contract.pin,complete_source_changes:diffs,other_28_production_sources_changed:false,binding_commit:"9032108337b80ec7e4123495d5a5622302b643a2",actual_build_or_application_report_received:false,workflow_scope:"Final workflow separately generated by the author; this peer validates the application's stage/check/run/cold interfaces and gate contract, not execution of a workflow."};
}
function saved6AppPeerFinalRoster(c){
 const {need,eq,identity}=c,final=JSON.parse(c.input.final_roster.raw),old=c.input.roster;
 need(final.files.length===30&&old.files.length===29&&final.native_gate_publication_commit==="9032108337b80ec7e4123495d5a5622302b643a2"&&final.native_gate_publication_pending===false,"exact final30 publication roster");
 for(const row of old.files){const now=final.files.find(x=>x.name===row.name);need(!!now,"final previous file "+row.name);if(row.name==="contract.json"){need(now.blob===c.input.final_contract.pin.blob&&eq({bytes:now.bytes,sha256:now.sha256},identity(c.input.final_contract.raw)),"final complete contract pin");}else need(eq(now,row),"whole unchanged28 production roster row "+row.name);}
 const extra=final.files.filter(r=>!old.files.some(o=>o.name===r.name));need(extra.length===1&&extra[0].path===".github/workflows/hia-saved6-prefix3445-native22.yml"&&extra[0].blob===c.input.final_workflow.pin.blob&&eq({bytes:extra[0].bytes,sha256:extra[0].sha256},identity(c.input.final_workflow.raw)),"only new exact workflow production row");
 c.final_roster_report={complete_roster:c.input.final_roster.pin,unchanged_production_rows:28,contract_exact_three_changes:true,new_workflow_only:true,all_original_sources_rescanned:false};
}

function saved6AppPeerWorkflow(c){
 const {need,eq,identity,includes}=c,w=JSON.parse(c.input.final_workflow.raw),g=JSON.parse(c.input.original_gate_workflow.raw),s=w.jobs.native.steps,old=g.jobs.native.steps;
 need(s.length===21&&old.length===13,"exact declared21 workflow and original13 gate steps");
 need(w.permissions.contents==="read"&&w.jobs.native["timeout-minutes"]===g.jobs.native["timeout-minutes"]&&w.jobs.native["runs-on"]===g.jobs.native["runs-on"]&&w.concurrency["cancel-in-progress"]===false,"unchanged job host/budget and no concurrent cancellation");
 const copied=[[1,1],[2,2],[4,3],[8,4],[9,5],[10,6],[11,7],[14,9],[15,10],[16,11],[17,12]];
 for(const [a,b] of copied)need(eq(s[a],old[b]),"whole original producer/archiver workflow object "+a+"<-"+b);
 const cold=JSON.parse(JSON.stringify(s[12]));need(cold.id==="saved6_affinity_cold","cold outcome identifier");delete cold.id;need(eq(cold,old[8]),"cold original entire object unchanged except explicit outcome id");
 const sparse=new Set(s[0].with["sparse-checkout"].trim().split("\n"));
 for(const line of old[0].with["sparse-checkout"].trim().split("\n"))need(sparse.has(line),"entire original source checkout item "+line);
 need(sparse.has("/tests/rankn_f32_dag22_saved6_native3445_v1")&&sparse.has("/.github/workflows/hia-saved6-prefix3445-native22.yml"),"new application and final workflow source present in checkout");
 const receive=s[5].run,match=receive.match(/^expected = (\{.*\})$/m);need(!!match,"complete application receiving pin dictionary");
 const pins=JSON.parse(match[1]),ns="tests/rankn_f32_dag22_saved6_native3445_v1/";
 for(const row of c.input.roster.files){const want=row.name==="contract.json"?identity(c.input.final_contract.raw):{bytes:row.bytes,sha256:row.sha256};need(eq(pins[ns+row.name],want),"all exact29 final application workflow pins "+row.name);}
 includes(s[6].run,['/stage.py --baseline "$GITHUB_WORKSPACE/.toolchain/affinity3434-reference-base"','--output "$SAVED6_PREFIX3445_NATIVE22_ROOT/staged-repository"'],"actual independent stage CLI");
 includes(s[7].run,['str(here / "check.py")','"--baseline", str(baseline)','"--producer-root", str(producer)','"--output", str(root / "source-admission")','root / "source-admission/report.json"','G.C.stage(supervisor, staged, root, "source-admission", argv, 900)','report["status"] == "PASS_COMPLETE_DECLARED22_APPLICATION_SOURCE_ONLY"'],"actual source-admission path and exact source-only status");
 need(s[13].if==="always() && steps.saved6_affinity_cold.outcome == 'success' && steps.saved6_native22_source.outcome == 'success'","application requires its actual source admission and both actual cold images");
 includes(s[13].run,['--producer-root "$GITHUB_WORKSPACE"','--native-baseline "$GITHUB_WORKSPACE/.toolchain/public32-fixed-base"','--upstream "$GITHUB_WORKSPACE/.toolchain/hepta"','--source "$SAVED6_PREFIX3445_NATIVE_ROOT/admission"','--cold "$SAVED6_PREFIX3445_NATIVE_ROOT/cold"','--private-root "$SAVED6_PREFIX3445_NATIVE22_PRIVATE"','--output "$SAVED6_PREFIX3445_NATIVE22_ROOT/application"'],"all seven exact actual application CLI arguments");
 for(const i of [14,15,16,17,18,19,20])need(s[i].if==="always()","actual failure retention tail "+i);
 includes(s[18].run,['/archive.py --root "$SAVED6_PREFIX3445_NATIVE22_ROOT"','--private-root "$SAVED6_PREFIX3445_NATIVE22_PRIVATE"','--output "$SAVED6_PREFIX3445_NATIVE22_ARTIFACT"'],"separate complete application archive CLI");
 need(s[16].with.path!==s[19].with.path&&s[16].with["if-no-files-found"]===s[19].with["if-no-files-found"]&&s[19].with["include-hidden-files"]===true,"separate full build/application artifacts retain failures");
 need(s[3].with.ref===c.contract.baseline_commit&&s[3].with["persist-credentials"]===false,"same fixed original reference checkout and credential policy");
 c.workflow_report={source:c.input.final_workflow.pin,original_gate:c.input.original_gate_workflow.pin,complete_copied_step_mappings:copied,complete_cold_only_id_change:true,steps:21,full_application_source_pins_checked:c.input.roster.files.length,source_timeout_seconds:900,job_minutes:360,seven_cli_arguments_bound:true,actual_images_required:true,build_and_application_always_archived:true,workflow_executed:false,scope:"Limited full-step/interface comparison to the already independently reviewed original native gate; no duplicate author47-edit or historical source review."};
}
function reviewSaved6ApplicationPolicyAndBridge(input,identity){
 const c=saved6AppPeerContext(input,identity);
 saved6AppPeerFixtures(c);saved6AppPeerPolicy(c);saved6AppPeerBridge(c);saved6AppPeerMath(c);saved6AppPeerSourcePaths(c);saved6AppPeerFinalPublication(c);saved6AppPeerWorkflow(c);saved6AppPeerFinalRoster(c);
 return {schema:"heptatorch.saved6-native22.independent-policy-bridge-source-peer.v1",status:"PASS_SOURCE_POLICY_MATH_AND_INTERFACES_ONLY",source:c.source,Owner:c.Owner,checks:c.checks.length,complete_checks:c.checks,complete_in_scope_files:c.verified,entire_unchanged_definitions:c.unchanged,complete_followup_source_edits:c.followup,complete_fixture_population:c.fixture_report,complete_policy_review:c.policy_report,complete_bridge_review:c.bridge_report,complete_direct_exact_math:c.math_report,complete_public_source_path_review:c.public_path_report,complete_final_publication_review:c.final_publication_report,complete_workflow_interface_review:c.workflow_report,complete_final_roster_review:c.final_roster_report,confirmed_production_blockers:[],qualifications:{Python_executed:false,HIA_VM_executed:false,actual_Owner_observer_executed:false,native_executed:false,Torch_executed:false,actual_ELF_images_received:false,ref_modified:false,runtime_qualified:false,qualification:"HOLD"},limits:["No entire HIA aggregate was loaded or reexecuted in this review.","The complete selected public-counter bodies are a scoped source set, not the full transitive HIA closure.","The author11-file72-edit derivation and1303 source review were not reexecuted; their complete pinned products were independently checked at the stated semantic/interface boundaries.","Source checks and independent exact mathematics do not substitute for the new44 native processes, one pinned-reference process, original14 fields, all complete Owner bytes, or actual cleanup acceptance."]};
}