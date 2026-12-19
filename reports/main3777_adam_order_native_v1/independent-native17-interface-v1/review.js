function reviewAdamNative17Interfaces(I,U) {
  const checks=[],sections=[],need=(ok,label,detail)=>{if(!ok)throw new Error(label);checks.push(detail===undefined?{label,pass:true}:{label,pass:true,detail});};
  const identity=s=>U.identity(s),dump=o=>JSON.stringify(o,null,2)+"\n";
  const ordered=o=>Array.isArray(o)?o.map(ordered):o&&typeof o==="object"?Object.fromEntries(Object.keys(o).sort().map(k=>[k,ordered(o[k])])):o;
  const equal=(a,b)=>JSON.stringify(ordered(a))===JSON.stringify(ordered(b));
  const pin=(s,w,label)=>{need(typeof s==="string",label+" complete UTF8 source");const v=identity(s);need(v.bytes===w.bytes&&v.sha256===w.sha256,label+" whole bytes/SHA256");return v;};
  const N="tools/current_runtime/main3777_adam_order_native_v1",B="tools/current_runtime/main3777_streamed_linker_native_v1",A="tests/main3777_adam_order_public16_v1",W=".github/workflows/hia-main3777-adam-order-native16.yml";
  function positions(raw,s){const r=[];for(let p=raw.indexOf(s);p>=0;p=raw.indexOf(s,p+s.length))r.push(p);return r;}
  function transform(raw,edits,label) {
    const original=raw,intermediate=[];
    for(let j=0;j<edits.length;j++){
      const e=edits[j],loc=e.positions||[e.at];need(typeof e.before==="string"&&e.before.length>0&&typeof e.after==="string",label+" edit "+j+" full strings");
      pin(raw,e.before_source,label+" edit "+j+" before");
      need(equal(positions(raw,e.before),loc),label+" edit "+j+" all original coordinates");
      let next=raw;for(let k=loc.length-1;k>=0;k--)next=next.slice(0,loc[k])+e.after+next.slice(loc[k]+e.before.length);
      pin(next,e.after_source,label+" edit "+j+" after");
      need(next.split(e.after).join(e.before)===raw,label+" edit "+j+" whole global inverse");
      let reverse=next;for(let k=loc.length-1;k>=0;k--){const at=loc[k]+k*(e.after.length-e.before.length);need(reverse.slice(at,at+e.after.length)===e.after,label+" edit "+j+" inverse coordinate "+k);reverse=reverse.slice(0,at)+e.before+reverse.slice(at+e.after.length);}
      need(reverse===raw,label+" edit "+j+" whole coordinate inverse");
      intermediate.push({before:identity(raw),after:identity(next),label:e.label,occurrences:loc.length});raw=next;
    }
    let reverse=raw;for(let j=edits.length-1;j>=0;j--)reverse=reverse.split(edits[j].after).join(edits[j].before);
    need(reverse===original,label+" complete ordered inverse chain");return{raw,steps:intermediate};
  }
  function body(raw,name){const at=raw.indexOf("def "+name+"(");need(at>=0,"definition exists "+name);const tail=raw.slice(at+1),m=/\n(?:def |class |if __name__)/.exec(tail);return raw.slice(at,m?at+1+m.index+1:raw.length).trimEnd()+"\n";}
  function clauses(raw,label,list){const result=[];for(const s of list){const at=raw.indexOf(s);need(at>=0,label+" exact interface "+s.split("\n")[0].slice(0,100));result.push({offset:at,complete_text:s});}sections.push({label,source:identity(raw),clauses:result});}
  const stage=I.stage1,fix=I.correction,ready=I.original_ready,roster=I.original_roster;
  need(stage.schema==="heptatorch.main3777-adam-order.native-controller-draft-package.v1","fixed complete stage1 schema");
  need(ready.execution_disabled===true&&ready.actual_new_runtime_image===null,"original draft remains disabled without runtime image");
  need(fix.original_complete_draft_retained===true&&fix.no_Python_native_or_Torch_executed===true&&fix.activation_enabled===false&&fix.qualification==="HOLD","correction source-only and retains original draft");
  need(equal(fix.independent_failure_source_proof,{blob_sha:"2328edfe10232190fb86e7e75facd4ad3f166bbe",bytes:1353492,sha256:"b5f9abc3b55e01daa484b8df93fb42dd6047a0c2409c09507adb716cdd3651ac"}),"original complete interface defect retained");
  const oldFiles=stage.complete_candidate.files,files={...oldFiles,...fix.complete_new_files},baseline=stage.complete_input.baseline_files;
  const oldRows=roster.files,originalProductionRows=new Map(oldRows.map(r=>[r.path,r]));
  need(Object.keys(oldFiles).length===17,"complete17 original native files");
  const finalPins=[];
  for(const path of Object.keys(oldFiles).sort()){
    const row=originalProductionRows.get(path);need(!!row,"original published roster member "+path);
    pin(oldFiles[path],row,"old complete file "+path);
    const replacement=fix.complete_production_roster.find(r=>r.path===path),wanted=replacement||row;
    need(I.received_current_files[path]===files[path],"independent complete remote readback "+path);
    const actual=pin(files[path],wanted,"current complete file "+path);
    finalPins.push({path,blob_sha:wanted.blob_sha,...actual});
  }
  need(finalPins.length===17,"entire final native17 bound");
  const transformations=[];
  for(const[name,d]of Object.entries(stage.complete_candidate.complete_derivations)){
    const old=baseline[B+"/"+name],now=oldFiles[N+"/"+name];
    need(typeof old==="string"&&typeof now==="string","complete ancestor and draft "+name);
    pin(old,d.original,"ancestor "+name);pin(now,d.current,"draft "+name);
    if(name==="compose.py"){
      need(d.complete_original===old&&d.complete_current===now,"complete explicit compose replacement");
      transformations.push({name,method:"whole explicit replacement",original:identity(old),current:identity(now),old_retained:true});
    }else{
      const t=transform(old,d.edits,"ancestor→draft "+name);need(t.raw===now,"whole derived draft "+name);
      need(d.global_inverse===true&&d.coordinate_inverse===true,"author inverse flags matched "+name);
      transformations.push({name,method:"complete edits and both whole inverses",steps:t.steps});
    }
  }
  const sourceEdits=fix.complete_source_result.source_edits;
  need(sourceEdits.length===2,"two minimal source interface edits");
  const corrected=transform(oldFiles[N+"/source.py"],sourceEdits,"draft→corrected source");
  need(corrected.raw===files[N+"/source.py"],"whole corrected source exactly");
  for(const[name,raw]of Object.entries(oldFiles))if(!name.endsWith("/source.py")&&!name.endsWith("/contract.json"))
    need(files[name]===raw,"other fifteen native files unchanged "+name);
  const c=JSON.parse(files[N+"/contract.json"]),oldC=JSON.parse(fix.complete_old_changed_files.native_contract),bc=JSON.parse(baseline[B+"/contract.json"]);
  const app=JSON.parse(files[A+"/contract.json"]),oldApp=JSON.parse(fix.complete_old_changed_files.application_contract);
  for(const[path,current,oldRaw]of[[N+"/contract.json",c,fix.complete_old_changed_files.native_contract],[A+"/contract.json",app,fix.complete_old_changed_files.application_contract]]){
    const clone=JSON.parse(JSON.stringify(current)),forward=JSON.parse(oldRaw),edits=fix.complete_source_result.complete_contract_edits.filter(e=>e.path===path);
    for(const e of edits){let q=clone,v=forward;for(const k of e.field.slice(0,-1)){q=q[k];v=v[k];}const key=e.field.at(-1);need(equal(q[key],e.after)&&equal(v[key],e.before),"exact contract field "+path+" "+e.field.join("/"));q[key]=e.before;v[key]=e.after;}
    need(dump(clone)===oldRaw,"whole contract inverse "+path);need(dump(forward)===files[path],"whole contract forward "+path);
  }
  const wfEdits=fix.complete_source_result.complete_text_edits.filter(e=>e.path===W);
  need(wfEdits.length===5,"workflow only five exact pin edits");
  need(transform(fix.complete_old_changed_files.workflow,wfEdits,"workflow pin propagation").raw===files[W],"entire corrected workflow pins");
  for(const p of fix.complete_production_roster){pin(files[p.path],p,"four corrected outputs "+p.path);need(I.received_current_files[p.path]===files[p.path],"fresh entire corrected output "+p.path);}
  need(files[W].includes('    if: "false"\n')&&c.native_execution_enabled===false&&app.execution_enabled===false,"workflow and two contracts remain disabled");
  need(c.actual_source_preflight===null&&c.actual_runtime_native_identity===null&&app.actual_source_preflight===null&&app.actual_runtime_image===null,"no current native/preflight identity fabricated");
  need(c.runtime_qualified===false&&c.compiler_executed===false&&c.linker_executed===false&&c.application_executed===false&&c.Torch_executed===false,"all new execution flags false");
  need(equal(c.local_inputs["source.py"],identity(files[N+"/source.py"]))&&equal(app.native_contract,identity(files[N+"/contract.json"])),"corrected local and application native contract pins");
  const localKeys=Object.keys(c.local_inputs).sort(),wantedLocal=Object.keys(oldFiles).map(x=>x.slice(N.length+1)).filter(x=>x!=="contract.json").sort();
  need(equal(localKeys,wantedLocal)&&localKeys.length===16,"all sixteen exact local source paths");
  for(const name of localKeys)pin(files[N+"/"+name],c.local_inputs[name],"local fixed input "+name);
  need(Object.keys(c.base_inputs).length===215&&Object.keys(c.repository_inputs).length===232,"complete source/base input census unchanged by correction");
  const source=c.candidate,parent=c.parent_source,owner=c.Owner_source;
  need(equal(source,{bytes:12195074,sha256:"c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53"}),"exact successor source");
  need(equal(parent,{bytes:12194906,sha256:"038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"}),"exact parent source");
  need(equal(owner,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}),"unchanged complete21-import Owner");
  need(c.Owner_imports===21&&c.functions===3777&&c.units===63&&c.cold_builds===2,"actual planned source/Owner/unit counts");
  need(c.expected_application_compiler_linker_children===128&&c.current_fresh_linker_native_children===8&&c.current_fresh_linker_builds===2,"eight linker children separate from128 runtime children");
  need(c.historical_finite_linker_gate_reexecuted_this_run===false,"historical gate not silently rerun or inherited as runtime execution");
  need(c.source_publication_commit==="76019302fd5c021ad9395f123f3c1c5b4d6cddad"&&c.source_preparation_publication_commit==="2c5eaa3896d196dfab99487bf7d9fb116ec9c217","fixed exact source and source-preparation publications");
  for(const k of ["limits","source_partition_limits","source_packing_limits","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds","job_timeout_minutes","compiler","linker","qualified_streamed_linker","recorded_builder","original_Owner_source","RNG_source"]){
    need(equal(c[k],bc[k]),"whole inherited gate field unchanged "+k);
  }
  need(equal(c.limits,{source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096}),"all native hard limits intact");
  need(equal(c.source_packing_limits,{functions:65,instructions:3600,blocks:1000}),"conservative packing limits separately intact");
  need(files[N+"/qualified-linker.json"]===baseline[B+"/qualified-linker.json"]&&files[N+"/native-build-edits.json"]===baseline[B+"/native-build-edits.json"],"whole inherited qualified linker and eight-edit recorded builder contract");
  need(equal(c.recorded_builder,{bytes:19784,sha256:"2ada46c48f90ebf8363b05f08287dc8f5137a0bcf2f9cb4d705e1aa211652b9c"}),"recorded builder is the exact existing qualified construction");
  const fixInputs=I.correction_inputs;
  for(const[k,v]of Object.entries(fix.complete_input_roster))pin(fixInputs[k],v,"complete correction source "+k);
  const plan=JSON.parse(fixInputs.current_plan),parentPlan=JSON.parse(fixInputs.parent_plan),cfg=JSON.parse(fixInputs.source_contract),hosted=JSON.parse(fixInputs.hosted_report),producer=fixInputs.producer;
  need(files[N+"/complete-plan.json"]===fixInputs.current_plan,"native plan is entire fixed current plan");
  need(stage.complete_input.source_contract===fixInputs.source_contract,"same whole successor source contract");
  pin(fixInputs.current_plan,c.repository_inputs[c.source_plan_path],"bound complete current source plan");
  pin(fixInputs.parent_plan,c.repository_inputs[c.ancestor_plan_path],"bound complete parent source plan");
  pin(fixInputs.source_contract,c.repository_inputs[c.source_composition_contract_path],"bound complete source composition contract");
  pin(producer,c.repository_inputs[c.source_preparer_path],"bound complete unchanged source producer");
  need(equal(plan.source,source)&&equal(parentPlan.source,parent)&&equal(cfg.source,source)&&equal(cfg.parent_source,parent),"four complete source/parent identities aligned");
  need(equal(cfg.changed_functions,["owned_adam_element","owned_amsgrad_element4"])&&cfg.unchanged_functions===3775,"only the original two scalar tails changed");
  const simple=[],changed=[],unitChecks=[],providers=new Map();
  let nativeFunctions=0,imports=0,exports=0;
  need(plan.unit_roster.length===63&&parentPlan.unit_roster.length===63&&hosted.complete_unit_roster.length===63,"all three complete ordered63 tables");
  for(let ordinal=0;ordinal<63;ordinal++){
    const row=plan.unit_roster[ordinal],prev=parentPlan.unit_roster[ordinal],summary=hosted.complete_unit_roster[ordinal];
    need(equal(Object.keys(row).sort(),["name","path","source","functions","signatures","blocks","instructions","exports","imports","complete_defined_function_order"].sort()),"unit "+ordinal+" all ten actual ABI/cost fields");
    need(equal(Object.keys(summary).sort(),["name","path","source","changed"].sort()),"composition "+ordinal+" exactly four producer fields");
    const expected={name:row.name,path:row.path,source:row.source,changed:ordinal===39};simple.push(expected);
    need(equal(summary,expected),"whole actual-compatible composition row "+ordinal);
    need(!equal(summary,row),"old erroneous equality rejected at exact original row "+ordinal);
    need(row.name===prev.name&&row.path===prev.path,"unit order and path unchanged "+ordinal);
    if(!equal(row,prev))changed.push(ordinal);
    need(row.source.bytes<=c.limits.source_bytes&&row.functions<=c.limits.functions&&row.signatures<=256&&row.blocks<=c.limits.blocks&&row.instructions<=c.limits.instructions,"reported complete original hard limits "+ordinal);
    if(ordinal>0&&ordinal<62)need(row.functions<=65&&row.blocks<=1000&&row.instructions<=3600,"reported conservative core packing limits "+ordinal);
    need(row.functions===row.complete_defined_function_order.length,"full definition order count "+ordinal);
    for(const name of row.exports){need(!providers.has(name),"unique frozen global provider "+name);providers.set(name,row.name);}
    nativeFunctions+=row.functions;imports+=Object.keys(row.imports).length;exports+=row.exports.length;
    const path=c.source_namespace+"/"+row.path;need(equal(c.repository_inputs[path],row.source),"whole published unit input "+row.name);
    unitChecks.push({ordinal,name:row.name,source:row.source,functions:row.functions,signatures:row.signatures,blocks:row.blocks,instructions:row.instructions,exports:row.exports.length,imports:Object.keys(row.imports).length,changed:ordinal===39});
  }
  need(equal(changed,[39])&&plan.unit_roster[39].name==="main_saved6_3777_v1_38","one complete unit changes at original ordinal39");
  need(equal(cfg.original_unit_group38,parentPlan.unit_roster[39])&&equal(cfg.current_unit_group38,plan.unit_roster[39]),"whole fixed parent/current group38 records");
  need(equal(Object.keys(plan.unit_roster[39]).filter(k=>!equal(plan.unit_roster[39][k],parentPlan.unit_roster[39][k])).sort(),["instructions","source"]),"unit ABI/order/exports/imports/blocks all preserved");
  need(plan.unit_roster[39].source.bytes-parentPlan.unit_roster[39].source.bytes===168&&plan.unit_roster[39].instructions-parentPlan.unit_roster[39].instructions===2,"exact affected source/instruction deltas");
  need(nativeFunctions===3805&&exports===3788&&imports===5513&&c.total_native_defined_functions===3805&&c.global_exports===3788&&c.import_declarations===5513,"complete frozen native census matches source consumer");
  need(plan.total_call_sites===42252&&plan.predicted_external_call_sites===38028&&plan.source_call_prediction.all_calls===42252&&plan.source_call_prediction.external_calls===38028,"current call census is explicit, not old42250/38026");
  need(plan.source_call_prediction.original_strict_threshold===32768&&plan.source_call_prediction.original_global_prediction_accepted===false&&38028>=32768,"old strict global prediction remains rejected");
  need(plan.compiler_executed===false&&plan.linker_executed===false&&plan.native_executed===false&&plan.Torch_executed===false&&plan.actual_ELF_relocation_rows_received===false,"source plan does not grant any native or actual ELF qualification");
  need(equal(JSON.parse(stage.complete_input.literal_manifest),plan.manifest),"published raw manifest structurally equals current plan");
  need(stage.complete_input.literal_manifest!==plan.manifest_raw,"published raw and canonical manifest serializations kept distinct");
  pin(stage.complete_input.literal_manifest,c.literal_manifest,"entire exact published manifest bytes");
  pin(plan.manifest_raw,plan.manifest_identity,"entire exact canonical builder manifest");
  need(dump(ordered(plan.manifest))===plan.manifest_raw,"original canonical sorted manifest serialization");
  const curSource=files[N+"/source.py"],oldSource=baseline[B+"/source.py"];
  for(const name of ["originals","complete_report"])need(body(curSource,name)===body(oldSource,name),"unchanged complete original source helper "+name);
  clauses(producer,"actual unchanged producer and report-writer shape",[
    "def prepare(output, producer_root, ancestor, patch_report_path):",
    'expected_units.append(dict(name=entry["name"], path=entry["path"], source=expected, changed=ordinal == 39))',
    'complete_topological_function_order=current_topology, complete_unit_roster=expected_units,',
    'need(actual == wanted, "all full original unit ABI and cost fields " + entry["name"])',
    'sys.implementation.name == "cpython"'
  ]);
  clauses(files[N+"/compose.py"],"literal/source adapter calls real producer",[
    "def compose(output, base, contract):",
    'preparer.ROOT == common.ROOT and preparer.SOURCE == common.SOURCE',
    'preparer.PARENT_SOURCE == contract["parent_source"]',
    'preparer.CONTRACT == contract["repository_inputs"][contract["source_composition_contract_path"]]',
    'output.name == "source" and output.parent.name == "literal"',
    'report = preparer.prepare(output, common.ROOT, output.parent / "ancestor",\n                              output.parent / "focused-patch.json")',
    'report["actual_original_patch_controls"] == 4',
    'report["unchanged_complete_unit_count"] == 62',
    'report["actual_new_native_image"] is None',
    'parser.add_argument("--base", type=Path, required=True)',
    'parser.add_argument("--output", type=Path, required=True)'
  ]);
  clauses(curSource,"corrected simple-table relation and original full-table checks",[
    'cfg["current_unit_group38"] == plan["unit_roster"][39]',
    'cfg["original_unit_group38"] == parent_plan["unit_roster"][39]',
    'if previous != current] == [39]',
    'expected_units = [dict(name=row["name"], path=row["path"], source=row["source"], changed=ordinal == 39)',
    'report["complete_unit_roster"] == hosted["complete_unit_roster"] == expected_units',
    'literal_partition["complete_unit_roster"] == plan["unit_roster"]',
    'all_frozen_unit_identities_and_ABIs_reparsed',
    'all original ancestor, focused source, exact63-unit and SSA gates',
    'entire unchanged independent portable check_sources; old tools were not executed'
  ]);
  clauses(body(curSource,"admit"),"five actual source subprocesses and same workspace",[
    '("ancestor-source", [sys.executable, "-I", "-S", "-B",',
    '("focused-patch", [sys.executable, "-I", "-S", "-B",',
    '("literal-compose", [sys.executable, "-I", "-S", "-B", str(HERE / "compose.py"),',
    '("frozen-partition", [sys.executable, "-I", "-S", "-B",',
    '("independent-source", [sys.executable, "-I", "-S", "-B",',
    '"--producer-root", str(common.ROOT), "--output", str(literal_root / "ancestor")',
    '"--output", str(literal_root / "focused-patch.json")',
    '"--base", str(base), "--output", str(literal_root / "source")',
    '"--runtime", str(output / "complete-source/composed.hepta")',
    '"--source-root", str(output / "frozen63"), "--check-only"',
    'supervisor.execute(argv, directory, contract["outer_phase_timeout_seconds"], cwd=base)',
    'save(output / "source-processes.json", receipts)',
    'old.check_receipt(receipt, directory)',
    'receipt["timeout_seconds"] == 1800',
    'raw = inputs.read(literal_root / "source/aggregate.hepta", common.SOURCE)',
    'common.write_new(output / "complete-source/composed.hepta", raw)'
  ]);
  clauses(files[N+"/run.py"],"same seven native phases and preserved failures",[
    'NORMAL = ("source", "linker-source", "toolchain", "streamed-a", "streamed-b", "linker-bind", "cold")',
    '"--phase-timeout", str(contract["original_toolchain_phase_timeout_seconds"])',
    'contract["outer_phase_timeout_seconds"]',
    'timeout == 1800 and contract["original_toolchain_phase_timeout_seconds"] == 600',
    'contract["native_tool_timeout_seconds"] == 120',
    'registry["source"] == common.SOURCE and registry["context"] == workflow_context()',
    'registry["complete_workflow"] == dict(identity=identity(workflow), file=workflow_fact)',
    'prior["complete_producer_report"]',
    'old.check_receipt(prior["process_receipt"], root / "processes" / required)',
    'finally:'
  ]);
  clauses(files[N+"/partition.py"],"entire original portable source gate retained",[
    'actual == wanted, "whole actual unit ABI body order and cost: " + name',
    'external_calls < 32768',
    'total_definitions == 3805 and total_calls == 42252',
    'external_calls == 38028 and not original_global_prediction_accepted',
    '_, _, summary = build.check_sources(manifest, out, build.read_file)',
    'build.read_file(path) == raw',
    'build.json_bytes(manifest) == PLAN["manifest_raw"].encode("ascii")',
    '"actual_ELF_relocation_rows_received": False'
  ]);
  const originalNativeNames=["linker.py","native_build.py","stage.py","custody.py","cold.py","run.py","archive.py"];
  for(const name of originalNativeNames){
    const ledger=stage.complete_candidate.complete_derivations[name].edits;
    const descriptions=ledger.map(e=>e.label);
    need(ledger.length>0,"whole native file has explicit derivation "+name);
    sections.push({label:"complete inherited acceptance code "+name,original:identity(baseline[B+"/"+name]),current:identity(files[N+"/"+name]),permitted_edits:descriptions,whole_inverse_verified:true});
  }
  need(files[N+"/archive.py"].includes("import json")&&files[N+"/archive.py"].includes("900000")&&files[N+"/archive.py"].includes("16384"),"archive retains real JSON import and bounded UTF8/chunk transport");
  need(files[N+"/native_build.py"].includes("finally:")&&files[N+"/custody.py"].includes("snapshot_inputs"),"builder and original input custody finalization retained");
  const wrong=fix.complete_source_result;
  need(wrong.old_shape_rejection_proven===true&&wrong.old_shape_rejection_observed_in_native===false,"source mismatch has not been mislabeled actual runtime failure");
  need(equal(simple,wrong.complete_expected_composition_rows)&&equal(changed,wrong.complete_changed_unit_ordinals),"independent actual-table derivation agrees with correction evidence");
  return{
    schema:"heptatorch.main3777-adam-order.independent-native17-interface-peer.v1",
    status:"PASS_FINITE_CORRECTED_SOURCE_INTERFACES_ONLY",
    checks:checks.length,complete_checks:checks,
    complete_final_native_files:finalPins,
    complete_stage1_transformations:transformations,
    complete_minimal_source_correction:corrected.steps,
    complete_source_interfaces:sections,
    exact_frozen_unit_checks:unitChecks,
    source,parent_source:parent,Owner_source:owner,
    complete_current_plan:identity(fixInputs.current_plan),
    complete_parent_plan:identity(fixInputs.parent_plan),
    original_manifest:{published:identity(stage.complete_input.literal_manifest),canonical:identity(plan.manifest_raw),structurally_equal:true,byte_identical:false},
    source_table_correction:{whole_simple_rows:identity(JSON.stringify(simple)+"\n"),complete_ABI_table_retained:true,changed_unit_ordinals:changed,original_defect_preserved:fix.independent_failure_source_proof,original_defect_executed_in_native:false},
    planned_counts:{core_functions:3777,units:63,definitions:nativeFunctions,global_exports:exports,import_declarations:imports,current_calls:42252,current_cross_unit_calls:38028,current_source_processes:5,current_tool_build_children:8,current_runtime_build_children:128},
    original_native_limits:c.limits,original_source_partition_limits:c.source_partition_limits,conservative_packing_limits:c.source_packing_limits,
    qualified_existing_linker:c.linker,qualified_recorded_builder:c.recorded_builder,
    new_runtime_image:null,source_plan_ELF_rows_received:false,
    Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
    no_aggregate_loaded_or_reparsed:true,no_old_case_or_qualification_reexecuted:true,
    current_workflow_execution_enabled:false,production_changed_by_peer:false,ref_written:false,
    scope:[
      "Whole original/final17 native-source files and the exact four-file shape correction were reviewed.",
      "Current complete fixed plan records were used; this peer did not emit or parse whole HIA modules.",
      "The inherited linker/build acceptance functions remain byte-bound through complete inverse ledgers.",
      "Application contract and workflow review is limited here to exact correction pin propagation and disabled state; the original Adam16 adapter is a separate peer.",
      "A qualified historical linker is a dependency. No successor runtime image, process, numerical result or new qualification is inferred.",
      "Python syntax and runtime execution were not performed; the proof is finite pure-JavaScript source/data review."
    ],
    qualification:"HOLD"
  };
}