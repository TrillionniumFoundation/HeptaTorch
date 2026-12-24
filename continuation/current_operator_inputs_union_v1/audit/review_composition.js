function createBackwardStructuralParser(){const count=(s,v)=>s.split(v).length-1;
 function parse(s,unit=false){
  const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(s);if(!first)throw Error("source envelope");
  let pos=first[0].length,exports=[];
  if(s.slice(pos,pos+8)==="exports("){const end=s.indexOf(")\n",pos);if(end<0)throw Error("exports");exports=s.slice(pos+8,end).split(",");pos=end+2;}
  if(!!exports.length!==unit)throw Error("unit marker");
  const header=/fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) (external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n/y;
  const definitions={},imports={},signatures={},calls={};let blocks=0;
  while(pos<s.length){
   header.lastIndex=pos;const m=header.exec(s);if(!m)throw Error("parse "+pos);
   const name=m[1],params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
   if(Object.hasOwn(signatures,name)||params.some(p=>!/^[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*$/.test(p)))throw Error("signature "+name);
   signatures[name]=[params.map(p=>p.split(":")[1]),results,effects.slice().sort()];
   if(m[5]==="external()"){imports[name]=signatures[name];pos=header.lastIndex;continue;}
   const end=s.indexOf("\nend\n",header.lastIndex);if(end<0)throw Error("unterminated "+name);
   const body=s.slice(pos,end+5),localBlocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
   if(localBlocks.length===0||localBlocks.length>256)throw Error("blocks "+name);
   definitions[name]=body;blocks+=localBlocks.length;
   calls[name]=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);
   if(calls[name].length!==count(body," = call("))throw Error("call parse "+name);
   pos=end+5;
  }
  return {definitions,imports,signatures,calls,exports,functions:Object.keys(definitions).length,blocks,instructions:count(s," = ")};
 }
return parse;
}
async function reviewOperatorInputsUnion(H, IO, sharedRuntime) {
 const inputPin = {"path":"continuation/current_operator_inputs_union_v1/input.json","blob_sha":"ce8babe36b2ba11640886598177bca8d68352da9","bytes":87660,"sha256":"202f875f675f323d5217f285e631e874f60030b7b694e735bc35e9b8f0ae0627"};
 const checkerPin = {"path":"continuation/public_backward_inputs_v1/core/module-dag-v2/peer-structural-checker.js","blob_sha":"05a85d84de94bbd220788e87a6182ffcbb84da92","bytes":6144,"sha256":"2a932a38e8ea83d27b4db84fd278467ef80249d5ed082f5544527a28cf13f008"};
 const rngPin = {path:"tools/current_runtime/source/units/rng03.hepta",blob_sha:"bd552c2a9b063d5b4f77b20571647cb2273adeb8",bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"};
 const canonical=x=>Array.isArray(x)?x.map(canonical):(x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x);
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const identity=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const checks=[], facts=[], bodies={};
 const need=(ok,message)=>{if(!ok)throw Error(message);checks.push(message);};
 async function read(pin){const raw=await IO.read(pin);need(same(H.identity(raw),identity(pin)),"whole "+pin.path);facts.push(pin);bodies[pin.path]=raw;return raw;}
 const inputRaw=await read(inputPin),I=JSON.parse(inputRaw);
 for(let start=0;start<I.files.length;start+=4){
  const pins=I.files.slice(start,start+4),results=await Promise.allSettled(pins.map(p=>IO.read(p)));
  for(let j=0;j<results.length;j++){if(results[j].status!=="fulfilled")throw results[j].reason;
   const p=pins[j],raw=results[j].value;need(same(H.identity(raw),identity(p)),"whole "+p.path);facts.push(p);bodies[p.path]=raw;
  }
 }
 const U=JSON.parse(bodies[I.parents.operator.input.path]),B=JSON.parse(bodies[I.parents.inputs.input.path]),O=JSON.parse(bodies[I.parents.ordered_client.input.path]);
 const E=JSON.parse(bodies[I.derivation.path]),D=JSON.parse(bodies[I.composition_predecessor.path]),P=JSON.parse(bodies[B.function_packet.path]);
 need(same(E.original_composition,D)&&same(E.original_composition_pin,I.composition_predecessor),"complete frozen composition predecessor");
 const registry={};
 for(const p of [...U.files,...B.fixed_dependencies,...O.fixed_dependencies,...Object.values(I.programs),I.manifest,I.derivation,I.composition_predecessor,...Object.values(I.parents).flatMap(Object.values)]){
  need(!registry[p.path]||same(registry[p.path],p),"no conflicting fixed input "+p.path);registry[p.path]=p;
 }
 need(same(I.files,Object.keys(registry).sort().map(k=>registry[k]))&&I.file_count===266&&I.python_count===130&&I.full_file_bytes===16551572,"complete fixed266/130 population");
 need(same(I.budgets,U.budgets)&&same(B.future_original46_objects,I.future_original46_objects),"all original bounds and46 object identities");
 need(typeof sharedRuntime==="string"&&same(H.identity(sharedRuntime),D.shared_runtime),"entire common6fa runtime supplied and verified");
 const parse=createBackwardStructuralParser(),base=parse(sharedRuntime);
 function replace(raw,old,value,label){need(old!==value&&raw.split(old).length===2,"one whole body "+label);const after=raw.replace(old,value);need(after.split(value).length===2&&after.replace(value,old)===raw,"complete reverse "+label);return after;}
 let operator=sharedRuntime,inputs=sharedRuntime;
 for(const r of D.operator_three_complete_routes){need(base.definitions[r.name]===r.before.body&&same(H.identity(r.before.body),identity(r.before))&&same(H.identity(r.after.body),identity(r.after)),"complete branch body "+r.name);operator=replace(operator,r.before.body,r.after.body,r.name);}
 for(const r of P.changed_functions)inputs=replace(inputs,r.before_body,r.body,r.name);
 const appended=P.new_functions.map(r=>r.body).join("");inputs+=appended;
 need(same(H.identity(operator),D.operator_runtime)&&same(H.identity(inputs),D.inputs_runtime),"complete965 andd570 branches");
 let final=inputs;
 for(const r of D.operator_three_complete_routes)final=replace(final,r.before.body,r.after.body,"combined "+r.name);
 need(same(H.identity(final),I.final_runtime),"entire final070 aggregate");
 let inverseInputs=final;
 for(const r of [...D.operator_three_complete_routes].reverse())inverseInputs=replace(inverseInputs,r.after.body,r.before.body,"inputs inverse "+r.name);
 need(inverseInputs===inputs,"entire d570 inverse bytes");
 need(final.endsWith(appended),"exact19 append bytes");
 let inverseOperator=final.slice(0,-appended.length);
 for(const r of [...P.changed_functions].reverse())inverseOperator=replace(inverseOperator,r.body,r.before_body,"operator inverse "+r.name);
 need(inverseOperator===operator,"entire965 inverse bytes");
 const parsed=parse(final),expected=new Map([...D.operator_three_complete_routes.map(r=>[r.name,r.after.body]),...P.changed_functions.map(r=>[r.name,r.body])]);
 for(const [name,body]of Object.entries(base.definitions)){
  need(parsed.definitions[name]===(expected.get(name)||body),"whole original function "+name);
  need(same(parsed.signatures[name],base.signatures[name]),"unchanged original ABI "+name);
 }
 for(const row of P.new_functions)need(parsed.definitions[row.name]===row.body,"whole appended function "+row.name);
 need(Object.keys(parsed.definitions).join("\n")===[...Object.keys(base.definitions),...P.new_functions.map(r=>r.name)].join("\n"),"whole4230 function order");
 need(same({functions:parsed.functions,blocks:parsed.blocks,instructions:parsed.instructions},I.runtime_counts),"all final runtime counts");
 const um=JSON.parse(D.manifest.operator.body),bm=JSON.parse(D.manifest.inputs.body),manifest=JSON.parse(JSON.stringify(um));
 const bRecords=Object.fromEntries(bm.units.map(r=>[r.name,r])),uRecords=Object.fromEntries(um.units.map(r=>[r.name,r]));
 manifest.name+="-public-backward-inputs-v1";manifest.runtime={path:"runtime.hepta",sha256:I.final_runtime.sha256,...I.runtime_counts};
 manifest.units=manifest.units.map(r=>B.changed_existing_units.includes(r.name)?bRecords[r.name]:r);
 manifest.units.splice(manifest.units.length-1,0,bRecords[B.new_unit]);
 const encode=x=>JSON.stringify(canonical(x),null,2)+"\n";
 need(encode(manifest)===bodies[I.manifest.path]&&manifest.units.length===53,"complete predetermined53 manifest");
 const mi=JSON.parse(JSON.stringify(manifest));mi.name=bm.name;mi.runtime=bm.runtime;mi.units=mi.units.map(r=>["scan3920v1_08","scan3920v1_13","owners"].includes(r.name)?bRecords[r.name]:r);
 need(encode(mi)===D.manifest.inputs.body,"whole inputs manifest inverse");
 const mu=JSON.parse(JSON.stringify(manifest));mu.name=um.name;mu.runtime=um.runtime;mu.units=mu.units.filter(r=>r.name!==B.new_unit).map(r=>B.changed_existing_units.includes(r.name)?uRecords[r.name]:r);
 need(encode(mu)===D.manifest.operator.body,"whole operator manifest inverse");
 const nodes=new Set(manifest.units.map(r=>r.name));
 for(const [name,owner]of Object.entries(P.complete_function_ownership))need(nodes.has(owner)&&Object.hasOwn(parsed.definitions,name),"complete final owner "+name);
 const owner=parse(bodies[D.replacement_support.owner.path],true),rng=parse(await read(rngPin),true);
 const oldOwnerPin=I.files.find(p=>p.blob_sha==="902f09f0d6c68ba0fc4f56ea73c41a0f0889f270");
 need(!!oldOwnerPin,"complete old Owner physical carrier");
 const oldOwner=parse(bodies[oldOwnerPin.path],true);
 need(same(owner.imports,oldOwner.imports)&&same(owner.exports,oldOwner.exports),"all support dependency ABIs unchanged");
 let layers=[],resolved=new Set();
 while(resolved.size<53){const level=Object.keys(P.complete_module_dependencies).filter(n=>!resolved.has(n)&&P.complete_module_dependencies[n].every(x=>resolved.has(x))).sort();need(level.length>0,"acyclic layer "+layers.length);layers.push(level);level.forEach(n=>resolved.add(n));}
 need(same(layers,P.complete_topological_layers)&&layers.length===34,"exact whole53-node34-layer graph");
 const globalOwners={...P.complete_function_ownership},externals={};
 for(const [name,unit]of [["owners",owner],["rng03",rng]])for(const symbol of unit.exports){need(!globalOwners[symbol]&&!externals[symbol],"distinct support export "+symbol);globalOwners[symbol]=name;externals[symbol]=unit.definitions[symbol];}
 const counts={runtime:0,owners:0,rng03:0};
 for(const [kind,unit]of [["runtime",parsed],["owners",owner],["rng03",rng]])for(const [fn,calls]of Object.entries(unit.calls)){
  const from=kind==="runtime"?P.complete_function_ownership[fn]:kind;
  for(const target of calls){const to=kind!=="runtime"&&Object.hasOwn(unit.definitions,target)?kind:globalOwners[target];need(!!to,"resolved complete call target "+target);if(from!==to)counts[kind]++;}
 }
 need(counts.runtime===22340&&counts.owners===58&&counts.rng03===0&&Object.values(counts).reduce((a,b)=>a+b,0)===I.external_source_call_sites,"complete actual22398 source call sites");
 const checkerRaw=await read(checkerPin),structure=Function(checkerRaw)()(parsed.definitions,externals);
 need(structure.failure_count===0&&same(structure.counts,I.structural_counts),"complete4230 SSA/control/call/effect validation");
 const NI=JSON.parse(bodies[B.none_client.input.path]),before14={};
 for(const [name,pin]of Object.entries(NI.client_before14)){const p=name==="heptatorch/_tensor.py"?NI.after_tensor:pin;need(Object.hasOwn(bodies,p.path),"whole client dependency "+p.path);before14[name]=bodies[p.path];need(same(H.identity(before14[name]),U.final_client14[name]),"complete shared client "+name);}
 const delta=JSON.parse(bodies[B.client_delta.path]),ordered=JSON.parse(bodies[O.client_delta.path]);
 need(same(ordered.edits.slice(0,-1),delta.edits)&&same(ordered.edits.at(-1),ordered.ordered_target_edit),"complete original three literals and exactly one explicit ordered successor");
 let tensor=before14["heptatorch/_tensor.py"];
 for(const e of delta.edits){need(tensor.split(e.old).length===e.count+1,"whole original client literal count");tensor=tensor.split(e.old).join(e.new);}
 need(tensor===bodies[B.final_tensor.path],"whole frozen e810 intermediate");
 tensor=replace(tensor,ordered.ordered_target_edit.old,ordered.ordered_target_edit.new,"ordered target53B");
 need(tensor===bodies[O.final_tensor.path],"whole9bf ordered endpoint");
 let inverse=tensor;for(const e of [...ordered.edits].reverse()){need(inverse.split(e.new).length===e.count+1,"whole client inverse count");inverse=inverse.split(e.new).join(e.old);}
 need(inverse===before14["heptatorch/_tensor.py"],"whole None/Tensor three-way inverse");
 const final14={...before14,"heptatorch/_tensor.py":tensor};
 for(const [name,body]of Object.entries(final14))need(same(H.identity(body),I.final_client14[name]),"full final client "+name);

 const changedKeys=new Set(["programs","client_delta","final_tensor","expected_client14","fixed_dependencies","file_count","python_count","complete_file_bytes"]);
 need(same(Object.keys(O).sort(),[...Object.keys(B),"predecessor_controls","predecessor_tensor"].sort()),"exact ordered input key extension");
 for(const key of Object.keys(B))if(!changedKeys.has(key))need(same(B[key],O[key]),"unchanged ordered HIA input field "+key);
 need(same(O.predecessor_controls,B.programs.controls)&&same(O.predecessor_tensor,B.final_tensor),"frozen original client/control predecessor pins");
 const source70=B.original_recovered_source_paths,clientNames=Object.keys(I.final_client14).sort(),source71=[...source70,...B.added_source_paths].sort();
 need(source70.length===70&&source71.length===71&&new Set(source71).size===71&&clientNames.length===14,"complete physical source/client member sets");
 const unionOutputs=["REPORT.json",...U.report_roles];
 for(const [dir,names]of [["metadata-stage/prior-composed",source70],["metadata-stage/candidate",source70],["metadata-stage/client14",clientNames],["candidate",source70],["client14",clientNames]])unionOutputs.push(...names.map(n=>dir+"/"+n));
 need(unionOutputs.length===246&&new Set(unionOutputs).size===246,"all original Union246 physical outputs retained");
 const expectedOutputs=["REPORT.json",...I.report_roles,...unionOutputs.map(n=>"operator-baseline/"+n)];
 for(const[dir,names]of [["joint-source70",source70],["joint-client14",clientNames],["candidate",source71],["client14",clientNames]])expectedOutputs.push(...names.map(n=>"inputs-baseline/"+dir+"/"+n));
 expectedOutputs.push(...source71.map(n=>"candidate/"+n),...clientNames.map(n=>"client14/"+n));
 need(expectedOutputs.length===506&&new Set(expectedOutputs).size===506,"entire506 complete output roster");
 const program=bodies[I.programs.apply.path],controls=bodies[I.programs.controls.path];
 const apiChecks=[
  [program,'O.read_all(root, OI, custody)',"full ordered dependency closure"],
  [program,'U.bind_input(root, relative(root, I["parents"]["operator"]["input"]["path"]),',"original strict Union input preflight"],
  [program,'union_readback = U.run_or_read(root, UI, I["parents"]["operator"]["input"],',"original strict Union run/read"],
  [program,'C, original, inputs_client, inputs_source, routes, original_summary, ancestry = B.calculate(',"original full inputs calculation"],
  [program,'inputs_report = B.verify_candidate(root, BI, parent_source, parent_client,',"original strict inputs physical verifier"],
  [program,'["readonly_owner"]["classifier_execution_total"] == 1438',"whole original metadata1438 gate"],
  [program,'shared_client == ancestry["joint_client14"]',"separate exact build-client identity"],
  [program,'build_client14=str(bases["union_path"] / "metadata-stage" / "client14")',"explicit metadata build-client output path"],
  [program,'need(len(raw) <= 64 << 20, "unchanged complete report64MiB bound")',"whole new reports retain64MiB ceiling"],
  [program,'retained == raw and encode(decode(retained)) == raw',"full canonical report comparison"],
  [program,'custody.read(output / "REPORT.json", identity(raw), 64 << 20)',"whole final report read"],
  [program,'len(expected_files) == len(set(expected_files)) == 506',"exact final output population"],
  [program,'compile(raw, str(relative(root, pin["path"])), "exec", dont_inherit=True, optimize=0)',"all130 actual CPython compile preflight"],
  [program,'parser.add_argument("mode", choices=("run", "read"))',"two explicit fresh run/read modes"],
  [program,'custody = Custody()',"fresh custody for each CLI"],
  [controls,'parent.exercise_routes(final14,',"legacy396 on final client"],
  [controls,'pairs.exercise(parent, final14,',"pair95 on final client"],
  [controls,'scalar.exercise(parent, final14,',"scalar302 on final client"],
  [controls,'unary.exercise(parent, final14,',"unary361 on final client"],
  [controls,'comparison.exercise(parent, final14,',"comparison469 on final client"],
  [controls,'metadata.exercise(parent, final14,',"metadata214 on final client"],
  [controls,'dtype_controls.exercise(final14,',"dtype558 on final client"],
  [controls,'clone_controls.exercise(final14,',"clone277 on final client"],
  [controls,'controls.client_controls(A, root, before14, final14, loader, old_controls, delta,',"ordered controls exact first7 arguments"],
  [controls,'previous_controls, previous_tensor)',"ordered controls complete9 argument interface"],
  [controls,'inputs_final["ordered_target_population"] == 12',"all12 new ordered observations"],
  [controls,'inputs_final["total_current_client_observations"] == 184',"all108+64+12 controls"],
  [controls,'A.encode(inputs_final["complete_predecessor64"]) == A.encode(inputs_client_report["complete_new64"])',"whole frozen64 observation projection"],
  [controls,'inputs_final["mutant_total"] == 6',"all original6 mutations"],
  [controls,'inputs_final["ordering_mutant_total"] == 3',"all new3 ordering mutations"]
 ];
 for(const [body,token,label]of apiChecks)need(body.includes(token),label);
 function functionText(raw,name){
  const marker="def "+name+"(",start=raw.indexOf(marker);need(start>=0&&(start===0||raw[start-1]==="\n"),"whole top function "+name);
  const rest=raw.slice(start+marker.length),m=/\n(?=def |class |if __name__)/.exec(rest);
  return raw.slice(start,m?start+marker.length+m.index+1:raw.length);
 }
 const copied=["need","encode","identity","unique","decode","same","relative","no_links","fields","inventory","whole_tree","put","load_module","external_calls","put_complete_report","api","read_json","emit_tree"];
 const oldProgram=bodies[I.parents.operator.program.path];
 for(const name of copied)need(functionText(program,name)===functionText(oldProgram,name),"complete original utility function unchanged "+name);
 need(functionText(program,"parsed_units")===functionText(bodies[I.parents.inputs.program.path],"parsed_units"),"complete original53-unit parser unchanged");
 need(!program.includes("subprocess.")&&!program.includes("import torch")&&!controls.includes("import torch"),"SOURCE producer has no subprocess or Torch invocation");
 const result={
  schema:"heptatorch.current-operator-inputs-union.hosted-complete-review.v1",
  status:"PASS_HOSTED_COMPLETE_SOURCE_COMPOSITION_REVIEW_ONLY",
  execution_kind:"hosted JavaScript full-source review; no CPython, compiler, HIA, Torch or subprocess execution",
  fixed_input:inputPin,complete_whole_inputs:facts,whole_input_count:facts.length,
  whole_input_bytes:facts.reduce((n,p)=>n+p.bytes,0),complete_supplied_shared_runtime:H.identity(sharedRuntime),
  complete_final_runtime:H.identity(final),runtime_counts:I.runtime_counts,
  complete_aggregate_inverses:{operator:H.identity(inverseOperator),inputs:H.identity(inverseInputs)},
  final_manifest:H.identity(bodies[I.manifest.path]),module_count:53,topological_layers:layers,
  ownership_count:Object.keys(P.complete_function_ownership).length,external_source_calls:counts,
  total_external_source_calls:I.external_source_call_sites,complete_structural_result:structure,
  complete_final_client14:Object.fromEntries(Object.entries(final14).map(([n,b])=>[n,H.identity(b)])),
  whole_client_inverses:{ordered_intermediate:B.final_tensor,final:O.final_tensor,original:NI.after_tensor},
  preserved_original_inputs_producer:I.parents.inputs,preserved_original_operator_producer:I.parents.operator,
  explicit_ordered_client_producer:I.parents.ordered_client,
  original_output_population:246,complete_expected_output_paths:expectedOutputs.sort(),complete_output_population:506,
  fixed_population:{files:266,python:130,bytes:16551572},original_budgets:I.budgets,
  all46_original_object_identities:I.future_original46_objects,
  static_interface_checks:apiChecks.map(row=>row[2]),unchanged_full_utilities:copied,
  checks_executed:checks.length,checks_ordered_digest:H.identity(JSON.stringify(checks)+"\n"),
  check_details_scope:"all predicates are reproducible from this complete script and exact inputs; digest is not a claimed separately retained full check transcript",
  known_unresolved_semantics:I.known_unresolved_semantics,
  actual_CPython:false,actual_HIA_compilation:false,actual_HIA_execution:false,actual_Torch_execution:false,
  native_numeric_qualification:false,full_PyTorch_qualification:false
 };
 return result;
}
return reviewOperatorInputsUnion;
