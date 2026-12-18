function buildCurrent3393SourcePipeline(input, identity, derive) {
"use strict";
const need=(ok,message)=>{if(!ok)throw Error("current3393 production source: "+message);};
const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
const same=(a,b,label)=>need(JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),label);
const namespace="tools/current_runtime/current_f32_opcode69_partition3393_v1";
const component="tools/current_runtime/current_f32_opcode69_view3393_v1";
const workflow=".github/workflows/hia-current-f32-opcode69-source3393.yml";
const originalNS="tools/current_runtime/rankn_graph147_partition_v1";
const originalComponent="tools/current_runtime/rankn_graph147_query_v1";
const old=input.originals,index=input.source_index,plan=JSON.parse(input.plan_raw);
same(index.source,{bytes:11123221,sha256:"d2227485e76ed2a8077490b33231f996a6254da4c4ed603674e28636841c7c94"},"whole3393 identity");
same(index.parent,{bytes:11120421,sha256:"6de5aee85232dcce0c897e092f9e3a1143e74466201894a283e2b6a3292a901f"},"whole3392 identity");
same(plan.source,index.source,"new plan whole source");
need(plan.units_planned===62&&plan.complete_function_count===3393&&plan.total_native_defined_functions===3421&&plan.global_exports===3404&&plan.original_contiguous_grouping.units===65,"whole source and unit census");
const expectedOriginals={
 composer:{bytes:6388,sha256:"8889d9d547d3e5baf7a94b44722e5f170011666d2370d26a3663608e54a9fcac"},
 checker:{bytes:24162,sha256:"80c63fca40e2a17b8f21270e83521d9110581ab8cfd67dfa49054b2f5fb99716"},
 workflow:{bytes:4607,sha256:"7c92daf358ac4da312efe0f06916f64a4901302367a11ad84ab47d385c73995f"},
 partition:{bytes:7662,sha256:"5851138f41553803746ce156beed2d7bc8eb5e521d8845ceedf66f16d8f884d2"},
 builder:{bytes:18770,sha256:"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},
 original_partition:{bytes:6372,sha256:"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"},
 partition_derivation:{bytes:19989,sha256:"89e1d906e482874aabbb6d722c258a1c37128aa2de767f167725278b96c88d26"},
 strict_composer:{bytes:24885,sha256:"209981c03b46808a96614bb95cea71290589cbd186bbb18865f936e534cd4247"},
 rng:{bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},
 owners:{bytes:19708,sha256:"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},
 basis_source:{bytes:9493,sha256:"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},
 basis_calls:{bytes:12760,sha256:"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},
 basis_slots:{bytes:3762,sha256:"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"}
};
for(const[name,p]of Object.entries(expectedOriginals))same(identity(old[name]),p,"whole original "+name);
same(identity(input.helper),{bytes:2792,sha256:"198ae5254cd0991e52eed3467bf05c711893c47b777e3fa2b92f5073b34f3bfb"},"whole bridge helper");
same(identity(input.rng_command),{bytes:25166,sha256:"803cfad98a90d3b20e00896006bf14db8ce7065588a00d138fea448fb9c1fcc1"},"whole changed command");
const ledgers={},files={};
function transform(label,original,specifications){const result=derive(original,specifications,identity);ledgers[label]=result;return result.current_text;}
function dynamicSteps(original,operations){let current=original;const specs=[];for(const[before,after,label]of operations){const count=current.split(before).length-1;need(count>0,"existing full transaction "+label);specs.push([before,after,count,label]);current=current.split(before).join(after);}return specs;}
const pin=p=>({bytes:p.bytes,sha256:p.sha256});
const oldConstants=old.composer.slice(old.composer.indexOf("PARENT = "),old.composer.indexOf("FIELDS = "));
const newConstants="PARENT = "+JSON.stringify(index.parent)+"\nCANDIDATE = "+JSON.stringify(index.source)+"\nPARTS = "+JSON.stringify(index.parent_parts.map(pin))+"\nHELPER = "+JSON.stringify(identity(input.helper))+"\nREPLACEMENT = "+JSON.stringify(identity(input.rng_command))+'\nORIGINAL_COMMAND = {"bytes":25158,"sha256":"d99d606eadf6472643f49968319131dd488d9a687493033bfea5f6e6b78bfdaa"}\n';
files[component+"/compose.py"]=transform("composer",old.composer,dynamicSteps(old.composer,[
 ['"""Reconstruct the exact graph-held F32 public147 repair from the fixed3391 source."""','"""Reconstruct the exact F32 opcode69 ownership bridge from fixed whole3392 source."""',"isolated production3393 scope"],
 [oldConstants,newConstants,"bind every complete3392 parent part and exact3393 output"],
 ["reports/rankn_shared147_query_v1/source-v1","reports/rankn_graph147_query_v1/source-v1","read complete fixed3392 literal parent"],
 ["rankn_command","rng_command","one original opcode69 dispatcher body"],
 ["rankngraph147_query_lookup","owner69_f32_strided_view","same reviewed complete helper"],
 ["complete fixed3391 parent","complete fixed3392 parent","exact parent population label"],
 ["entire exact3392 HIA candidate","entire exact3393 HIA candidate","exact candidate population label"],
 ["len(headers) == len(set(headers)) == 3392","len(headers) == len(set(headers)) == 3393","unique whole3393 function census"],
 ["heptatorch.rankn147.graph-f32-query.literal-composition.v1","heptatorch.current3393.opcode69.literal-composition.v1","dedicated literal source schema"],
 ["original_functions=3391, functions=3392","original_functions=3392, functions=3393","actual source populations"]
]));
files[component+"/helper.hepta"]=input.helper;
files[component+"/rng_command.hepta"]=input.rng_command;
for(const[name,raw]of Object.entries({"partition_portable.py":old.partition,"build_portable.py":old.builder,"original_partition_portable.py":old.original_partition,"partition-derivation.json":old.partition_derivation,"complete-plan.json":input.plan_raw,"plan.js":input.plan_code}))files[namespace+"/"+name]=raw;
const config=JSON.parse(JSON.stringify(input.original_config));
config.namespace=namespace;config.component=component;config.parent=index.parent;config.candidate=index.source;
config.parent_parts=index.parent_parts.map(p=>({path:p.path,...pin(p)}));
config.candidate_parts=index.parts.map(p=>({path:p.path,...pin(p)}));
config.new_component_files=config.new_component_files.map(row=>{const path=namespace+row.path.slice(originalNS.length);return {path,...identity(files[path])};});
config.existing_inputs=config.existing_inputs.map(row=>{if(!row.path.startsWith(originalComponent+"/"))return row;const name=row.path.slice(originalComponent.length+1).replace("rankn_command","rng_command"),path=component+"/"+name;return {path,...identity(files[path])};});
config.prefix=plan.prefix;config.profile=plan.manifest.name;config.strict_affected=input.strict_contract.strict_affected;config.exact_call_bridge=input.strict_contract.exact_call_bridge;
same(config.original_limits,plan.unchanged_original_builder_limits,"all original budgets");
need(config.parent_parts.length+config.candidate_parts.length+config.new_component_files.length+config.existing_inputs.length===22,"exact22 physical source inputs");
const helpers={};
for(const name of ["parameters","typed_affected","exact_call_bridge"]){const at=old.strict_composer.indexOf("def "+name+"(");need(at>=0,"whole original helper "+name);const end=old.strict_composer.indexOf("\ndef ",at+1);need(end>at,"whole original helper boundary "+name);helpers[name]=old.strict_composer.slice(at,end+1);}
need(identity(helpers.typed_affected).bytes===6857,"unchanged strict helper extent");
const header=old.strict_composer.split("\n").find(x=>x.startsWith("HEADER = re.compile("));need(header,"whole original strict header grammar");
const addedChecks='identity = pin\nADDED = "owner69_f32_strided_view"\n'+header+"\n\n\n"+helpers.parameters+helpers.typed_affected+helpers.exact_call_bridge;
let intermediate=old.checker;
const preparedOps=dynamicSteps(intermediate,[
 ["3392","3393","advance actual candidate labels and all original body gates"],
 ["3391","3392","advance actual parent population"],
 ["3390","3391","advance unchanged complete original body census"],
 ["3403","3404","exact new global export population"],
 ["3420","3421","exact native-defined population including unchanged support"],
 ["rankn_command","rng_command","whole original changed dispatcher"],
 ["rankngraph147_query_lookup","owner69_f32_strided_view","whole new helper identity"],
 ["import os\n","import os\nimport re\n","strict original affected-function parser import"]
]);
for(const[before,after]of preparedOps)intermediate=intermediate.split(before).join(after);
const transformedConfig=intermediate.split("\n").find(x=>x.startsWith("CONFIG = json.loads("));need(transformedConfig,"complete original config line");
const newConfig="CONFIG = json.loads(r'''"+JSON.stringify(config)+"''')";
const strictGate='    strict = typed_affected(current, (ADDED,))\n    need(strict == CONFIG["strict_affected"], "complete actual bridge typed CFG SSA and effect gate")\n    bridge = exact_call_bridge(old, current, {"replacements": [{"name": "rng_command"}]})\n    need(bridge == CONFIG["exact_call_bridge"], "complete actual unchanged caller context and callee ABI")\n';
const moreSpecs=dynamicSteps(intermediate,[
 [transformedConfig,newConfig,"fixed22 inputs plus exact helper and call ABI evidence"],
 ["def run(args):\n",addedChecks+"\n\ndef run(args):\n","reuse all three whole original strict helper functions"],
 ['    source_gate = dict(functions=3393,',strictGate+'    source_gate = dict(functions=3393,',"execute current helper and dispatcher gates against actual parsed whole sources"],
 ["ssa_slot_limit=2047, complete_internal_call_arity_and_DAG=True, unchanged_external_calls=external)","ssa_slot_limit=2047, complete_internal_call_arity_and_DAG=True, unchanged_external_calls=external,\n        strict_affected=strict, exact_call_bridge=bridge)","retain full actual strict gate results"]
]);
files[namespace+"/check.py"]=transform("checker",old.checker,[...preparedOps,...moreSpecs]);
const originalWorkflow=JSON.parse(old.workflow),originalSparse=originalWorkflow.jobs.source.steps[0].with["sparse-checkout"];
const newSparse=[namespace,component,"reports/rankn_graph147_query_v1/source-v1","reports/current_f32_opcode69_view_source_v1/current3393-source-v1","tools/current_runtime/source/units/rng03.hepta","tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta","tools/current_runtime/rankn_f32_retain3379_v1/basis-source-checker.py","tools/current_runtime/rankn_f32_retain3379_v1/basis-call-checker.py","tools/current_runtime/rankn_f32_retain3379_v1/basis-ssa-slot-checker.py"].join("\n");
files[workflow]=transform("workflow",old.workflow,dynamicSteps(old.workflow,[
 ["3392","3393","dedicated actual source run and transport names"],
 [".github/workflows/hia-rankn-graph147-source.yml",workflow,"isolated actual source workflow"],
 [originalNS,namespace,"isolated actual checker namespace"],
 [JSON.stringify(originalSparse.replaceAll(originalNS,namespace)),JSON.stringify(newSparse),"checkout complete parent candidate modules and original fixed support"],
 [JSON.stringify({bytes:24162,sha256:"80c63fca40e2a17b8f21270e83521d9110581ab8cfd67dfa49054b2f5fb99716"}).replaceAll('"','\\"'),JSON.stringify(identity(files[namespace+"/check.py"])).replaceAll('"','\\"'),"pin complete actual checker including all strict gates"],
 ['        "'+namespace+'/**"\n','        "'+namespace+'/**",\n        "'+component+'/**",\n        "reports/current_f32_opcode69_view_source_v1/current3393-source-v1/aggregate.part-*.hepta"\n',"trigger only the dedicated fixed source pipeline inputs"]
]));
const derivedWF=JSON.parse(files[workflow]);
need(derivedWF.jobs.source["timeout-minutes"]===45&&derivedWF.jobs.source.steps.length===5&&!derivedWF.jobs.source.env,"original source job budget step count and step-only contexts");
need(derivedWF.jobs.source.steps[2].env.SOURCE_OUTPUT==="$"+"{{ runner.temp }}/hia-current3393-python-source"&&derivedWF.jobs.source.steps[3].with.path==="$"+"{{ runner.temp }}/hia-current3393-python-source/","identical source output and upload root");
same(derivedWF.permissions,{contents:"read"},"unchanged minimal permissions");
same(files[namespace+"/partition_portable.py"],old.partition,"whole original62 partitioner algorithm");
same(files[namespace+"/build_portable.py"],old.builder,"whole original portable builder");
same(files[namespace+"/original_partition_portable.py"],old.original_partition,"whole original contiguous partitioner");
same(files[namespace+"/partition-derivation.json"],old.partition_derivation,"whole original grouping derivation");
const knownRaw={};
for(const row of config.new_component_files){knownRaw[row.path]=files[row.path];same(identity(files[row.path]),pin(row),"entire new bound input "+row.path);}
for(const row of config.existing_inputs){
 if(Object.hasOwn(files,row.path))knownRaw[row.path]=files[row.path];
 else if(row.path.endsWith("/rng03.hepta"))knownRaw[row.path]=old.rng;
 else if(row.path.endsWith("/owners.hepta"))knownRaw[row.path]=old.owners;
 else if(row.path.endsWith("/basis-source-checker.py"))knownRaw[row.path]=old.basis_source;
 else if(row.path.endsWith("/basis-call-checker.py"))knownRaw[row.path]=old.basis_calls;
 else if(row.path.endsWith("/basis-ssa-slot-checker.py"))knownRaw[row.path]=old.basis_slots;
 else throw Error("unknown whole dependency "+row.path);
 same(identity(knownRaw[row.path]),pin(row),"entire fixed dependency "+row.path);
}
const review={schema:"heptatorch.current3393.production-source-pipeline.hosted-review.v1",status:"PASS_HOSTED_PRODUCTION_SOURCE_BINDINGS_ACTUAL_PYTHON_PENDING",parent:index.parent,candidate:index.source,functions:3393,parent_functions:3392,unchanged_whole_parent_bodies:3391,units:62,original_contiguous_units:65,native_defined_functions:3421,global_exports:3404,complete_import_declarations_checked:plan.complete_import_declarations_checked,original_limits:config.original_limits,source_process_timeout_seconds:600,workflow_minutes:45,source_processes:4,complete_inline_member_bytes:1048576,complete_inline_encoded_characters:4194304,complete_inline_chunk_characters:16384,original_strict_helpers_unchanged:Object.fromEntries(Object.entries(helpers).map(([name,raw])=>[name,identity(raw)])),exact_strict_affected:config.strict_affected,exact_call_bridge:config.exact_call_bridge,whole_original_partition_algorithm_unchanged:true,whole_original_builder_unchanged:true,whole_original_grouping_inverse_unchanged:true,original_parser_block_SSA_slot_call_gates_retained:true,all22_inputs_pinned:true,new_helper_types_and_call_ABI_gate_added:true,complete_derivations:Object.fromEntries(Object.entries(ledgers).map(([name,row])=>[name,{original:row.original,current:row.current,edits:row.edits.length,whole_forward:row.whole_forward,whole_global_inverse:row.whole_global_inverse,whole_coordinate_inverse:row.whole_coordinate_inverse}])),Python_executed:false,HIA_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,workflow_dispatched:false,refs_changed:false,qualification:"HOLD"};
files[namespace+"/README.md"]="# Exact3393 F32 opcode69 source gate\n\nThis package reconstructs the complete current3393 HIA source and runs the original Python source checks and the unchanged dependency-constrained partitioner. The production source is 11,123,221 bytes with SHA-256 d2227485e76ed2a8077490b33231f996a6254da4c4ed603674e28636841c7c94.\n\nThe fixed parent is whole3392, 11,120,421 bytes with SHA-256 6de5aee85232dcce0c897e092f9e3a1143e74466201894a283e2b6a3292a901f. The composer reads all four original parent parts, substitutes the complete rng_command body, and appends the complete owner69_f32_strided_view helper. Both complete inverses must restore every original parent byte. The other 3,391 original functions retain their bodies and ABI. The graph147 and shared-query repairs already present in the parent remain included.\n\n## Executable entry point\n\nRun from the repository checkout with a fresh output directory:\n\n    python3.12 -I -S -B tools/current_runtime/current_f32_opcode69_partition3393_v1/check.py --repository \"$PWD\" --output /absolute/fresh/evidence\n\nThe workflow .github/workflows/hia-current-f32-opcode69-source3393.yml calls this exact entry point. All 22 physical inputs, including both complete source populations and every original parser/checker/support module, are pinned and reread. The workflow separately pins and compiles the entire check.py before execution.\n\nThe four recorded Python subprocesses are the production literal composer, the original contiguous partitioner, the unchanged dependency-constrained partitioner, and the original builder with --check-only. Each retains its complete arguments, working directory, exit status, timeout, stdout and stderr. Each process keeps the original 600-second timeout; the workflow keeps 45 minutes.\n\n## Required source checks\n\nThe source checker executes the original production parser on both whole sources, the original block and SSA checker on every one of the 3,393 current functions, the original per-function 2,047 SSA slot bound, and the original complete call arity and graph check. It also reuses the complete original typed_affected and exact_call_bridge helpers. Their current input is the actual parsed3393 source. The new helper must match the exact nine-block, 40-instruction, ten-call record, and the complete original opcode69 caller must differ only by the five-argument ABI-equivalent callee substitution.\n\nThe independent hosted plan predicts 62 complete native units, 3,421 defined functions including unchanged support, 3,404 global exports and 3,901 import declarations. Actual Python must reproduce every whole unit identity, all imported ABIs, export providers, dependency layers and the complete manifest. The original contiguous algorithm must still emit 65 units and refuse them at its unchanged 64-object limit. The unchanged packed algorithm must pass with 62 units, followed by the unchanged builder's independent source check.\n\nThe original per-unit and linker budgets remain fixed. Packing retains 65 functions, 3,600 assignments and 1,000 blocks per core group, and the original 256-signature bound. rng03 and owners remain their separate complete modules. No model support is appended to the HIA aggregate.\n\n## Complete evidence and qualification\n\nEvery attempted source unit and process stream remains in the upload directory. The existing complete report export keeps its 1 MiB whole-member cap, 4 MiB total base64 cap, 16 KiB chunks, full zlib EOF and byte roundtrip checks. Upload and artifact identity steps run after failures. Publishing independent reports outside the two source namespaces does not trigger another run; the report-tree trigger is restricted to aggregate.part-*.hepta.\n\nThis committed implementation and its hosted whole-source plan do not claim that Python, the compiler, linker, native program or Torch has run. Actual Python success is a source-only result. This workflow does not execute a native binary or claim PyTorch equivalence. The dedicated3204-versus3206 original13 regression pipeline remains separate. The independently tracked mutation201/Saved case13 regression also remains open for this fixed3393 source. Overall qualification is HOLD.\n";
return {files,config,ledgers,review,strict_helpers:helpers,original_pins:expectedOriginals};
}
