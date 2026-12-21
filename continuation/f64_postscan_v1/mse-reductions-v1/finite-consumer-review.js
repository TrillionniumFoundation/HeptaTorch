"use strict";
function createMseReductionConsumerReview(U) {
 const stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;
 const equal=(a,b)=>JSON.stringify(stable(a))===JSON.stringify(stable(b));
 const encode=x=>JSON.stringify(stable(x),null,2)+"\n";
 function functionText(raw,name){const start=raw.indexOf("def "+name+"(");if(start<0)throw Error("missing function "+name);let end=raw.indexOf("\ndef ",start+4);if(end<0)end=raw.length;return raw.slice(start,end).trimEnd()+"\n\n";}
 function signature(raw,name){const re=new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):\\n","gm"),all=[...raw.matchAll(re)];if(all.length!==1)throw Error("one complete function "+name);const args=all[0][1].split(",").map(x=>x.trim());if(args.some(x=>!/^[A-Za-z_]\w*$/.test(x)))throw Error("plain exact interface "+name);return args;}
 function jsonLiteral(raw,prefix){let start=raw.indexOf(prefix);if(start<0)throw Error("missing JSON literal");start+=prefix.length;const first=raw[start];if(first!=="{")throw Error("JSON dictionary literal");let depth=0,quote=false,escape=false;
 for(let i=start;i<raw.length;i++){const c=raw[i];if(quote){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quote=false;}else if(c==='"')quote=true;else if(c==="{")depth++;else if(c==="}"&&--depth===0)return JSON.parse(raw.slice(start,i+1));}throw Error("complete JSON dictionary");}
 async function run(input,readWhole,capture) {
  if(typeof capture!=="function")throw Error("complete original result callback required");
  const checks=[],reads=[],cache=new Map();
  function check(ok,label){if(!ok)throw Error(label);checks.push(label);}
  async function read(pin){let raw=cache.get(pin.blob_sha);if(raw===undefined){raw=await readWhole(pin);cache.set(pin.blob_sha,raw);reads.push({pin,complete_read:true});}
   const got=U.identity(raw);check(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,"whole identity "+pin.blob_sha);return raw;}
  const mapRaw=await read(input.map),map=JSON.parse(mapRaw),ledger=JSON.parse(await read(input.derivations));
  const outputs={};
  for(const row of ledger.textual){const before=await read(row.before),after=await read(row.after);let value=before;
   for(const e of row.edits){check(value.slice(e.offset,e.offset+e.before.length)===e.before,"actual edit before "+row.role+"/"+e.label);value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);}
   check(value===after,"whole textual forward "+row.role);
   for(const e of row.edits.slice().reverse()){check(value.slice(e.offset,e.offset+e.after.length)===e.after,"actual inverse before "+row.role+"/"+e.label);value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);}
   check(value===before,"whole textual inverse "+row.role);outputs[row.role]={before,after};}
  for(const row of ledger.canonical_json){const before=await read(row.before),after=await read(row.after),original=JSON.parse(before);let value=JSON.parse(before);
   for(const e of row.edits){check(Object.hasOwn(value,e.key)===e.before_present&&(!e.before_present||equal(value[e.key],e.before)),"actual field before "+row.role+"/"+e.key);if(e.after_present)value[e.key]=e.after;else delete value[e.key];}
   check(encode(value)===after,"whole JSON forward "+row.role);
   for(const e of row.edits.slice().reverse()){check(Object.hasOwn(value,e.key)===e.after_present&&(!e.after_present||equal(value[e.key],e.after)),"actual field inverse "+row.role+"/"+e.key);if(e.before_present)value[e.key]=e.before;else delete value[e.key];}
   check(encode(value)===encode(original),"complete JSON inverse values "+row.role);
   if(row.original_formatting){check(row.original_formatting.before_raw===before&&row.original_formatting.canonical_raw===encode(value)&&equal(JSON.parse(row.original_formatting.before_raw),value),"complete original JSON formatting inverse "+row.role);}
   else check(encode(value)===before,"whole original JSON bytes "+row.role);
   outputs[row.role]={before,after};}
  const source=JSON.parse(outputs["source-contract"].after),parent=JSON.parse(outputs["source-contract"].before),native=JSON.parse(outputs["native-contract"].after),oldNative=JSON.parse(outputs["native-contract"].before),manifest=JSON.parse(outputs.manifest.after),D=JSON.parse(outputs.reconstruction.after);
  const lineage=await read(map.lineage),controls=await read(map.lineage_controls),checker=outputs["source-checker"].after,consumer=outputs["consumer-checker"].after;
  const parentChecker=await read(map.parent_source_checker),parentLineage=await read(ledger.new_sources[0].copied_functions_parent);
  for(const name of ledger.new_sources[0].copied_functions)check(functionText(lineage,name)===functionText(parentLineage,name),"whole original utility "+name);
  const B=JSON.parse(lineage.slice(lineage.indexOf("BINDING = json.loads(r'''")+"BINDING = json.loads(r'''".length,lineage.indexOf("''')",lineage.indexOf("BINDING = json.loads(r'''"))));
  check(equal(B,source.parent3991_binding),"complete literal parent binding");
  check(equal(B.parent_units,parent.complete_units)&&equal(B.current_units,source.complete_units),"both whole64 exact unit maps");
  check(equal(source.immediate_parent_checker,map.parent_source_checker)&&equal(source.immediate_parent_contract,map.parent_source_contract),"unchanged parent checker and contract");
  check(parent.reporting_successor.parent_reporting_checker.blob_sha==="aad9f3f988244bc24aadc420cad8a45b15a4ba33"&&parent.reporting_successor.parent_reporting_proof.parent_reporting_successor.executed_checker.blob_sha==="2c35bd043b9f19a6d884058a74c51c362f2a4f73","exact corrected parent reporting chain");
  check(checker.includes('type(value["imports"]) is int')&&checker.includes('imports += len(parsed["imports"])')&&checker.includes('value["imports"] == sum(row["imports"] for row in value["complete_unit_metrics"])'),"strict current integer imports census");
  check(equal(jsonLiteral(checker,"CONTRACT = "),{bytes:map.source_contract.bytes,sha256:map.source_contract.sha256})&&equal(jsonLiteral(checker,"SOURCE = "),source.source),"complete fixed checker literals");
  check(equal(source.source,map.source)&&equal(native.candidate_source,map.source),"one exact3997 source");
  check(equal(native.source_contract,map.source_contract)&&equal(native.source_checker,map.source_checker),"new native binds exact SOURCE producer");
  check(equal(source.limits,parent.limits)&&equal(native.original_source_object_stack_limits,oldNative.original_source_object_stack_limits)&&native.strict_external_call_limit===32768,"all original hard limits unchanged");
  check(native.native_execution_enabled===false&&native.actual_source_qualification===null&&native.actual_native_image===null&&native.native_qualification===null&&native.qualification.old_image_qualification_transferred===false,"no inherited actual qualification");
  check(equal(native.regression_population,oldNative.regression_population),"all original native/reference populations unchanged");
  check(equal(native.MSE_component,source.authored_component)&&equal(native.MSE_reductions_profile,source.MSE_reductions_profile),"exact mean-successor component and new modes");
  const I=JSON.parse(await read(map.source_interface));
  check(equal(I.complete_units,source.complete_units)&&equal(I.source,source.complete_source_identity)&&equal(I.complete_counts,source.complete_counts),"interface/contract complete image binding");
  const storage=JSON.parse(await read(map.plan_manifest));let joined="",offset=0;
  check(storage.schema==="heptatorch.f64-mse-reductions.complete-physical-parts.v1"&&storage.complete_ordered_parts.length===7&&storage.logical_aggregate_GET_permitted===false,"strict7 physical plan pieces");
  for(const [ordinal,pin]of storage.complete_ordered_parts.entries()){const part=await read(pin);check(pin.ordinal===ordinal&&pin.start===offset&&pin.end_exclusive===offset+pin.bytes&&pin.bytes>0&&pin.bytes<=675000,"continuous actual whole plan piece "+ordinal);joined+=part;offset+=pin.bytes;}
  check(equal(U.identity(joined),storage.whole)&&equal(storage.whole,source.complete_plan_identity),"complete plan identity from all physical pieces");
  const plan=JSON.parse(joined);joined="";
  check(plan.schema==="heptatorch.f64-mse-reductions.complete-source-plan.v1"&&equal(plan.source_interface,map.source_interface)&&equal(plan.source,source.complete_source_identity),"plan/interface/source schema");
  check(equal(plan.complete_counts,{core_functions:3997,native_definitions:4025,global_exports:4008,units:64,all_calls:45063,external_calls:32397}),"new complete plan counts");
  check(equal(plan.qualification_calls,{storage:source.owners_probe_storage,all_calls:45071,external_calls:32404}),"separate complete Owner-probe prediction");
  check(equal(plan.whole_current_aggregate_definition_order,I.complete_aggregate_definition_order)&&plan.whole_current_aggregate_definition_order.length===3997&&equal(plan.whole_current_topological_function_order,I.complete_topological_function_order),"full original aggregate and global DFS orders");
  check(equal(plan.unit_roster.map(r=>r.source),source.complete_units)&&plan.unit_roster.length===64,"all actual unit plan identities");
  const core=plan.unit_roster.filter(r=>!["rng03","owners"].includes(r.name));
  check(core.reduce((n,r)=>n+r.metrics.definitions,0)===3997&&plan.unit_roster.reduce((n,r)=>n+r.metrics.definitions,0)===4025,"core/native census");
  check(core.reduce((n,r)=>n+r.metrics.blocks,0)===manifest.runtime.blocks&&core.reduce((n,r)=>n+r.metrics.instructions,0)===manifest.runtime.instructions,"manifest exact core blocks/instructions");
  check(plan.unit_roster.reduce((n,r)=>n+r.metrics.all_calls,0)===45063&&plan.unit_roster.reduce((n,r)=>n+r.metrics.external_calls,0)===32397,"plan main call census");
  check(plan.complete_provider_ABIs.length===4008&&plan.old_function_moves===0&&plan.actual_native===false,"provider count and zero moves");
  check(equal(D,source.complete_aggregate_reconstruction_descriptor)&&equal(D.complete_units,source.complete_units)&&equal(D.plan_manifest,map.plan_manifest)&&D.core_functions===3997,"full reconstruction descriptor");
  check(checker.includes(storage.schema)&&!checker.includes('C["aggregate_parts"]')&&!checker.includes('C.get("aggregate_parts"'),"exact physical source mode; no obsolete fallback");
  check(equal(native.packing_strategy,source.packing_strategy)&&source.packing_strategy.legacy_heuristic.applies_to_this_strategy===false&&source.packing_strategy.legacy_heuristic.legacy_profiles_unchanged===true,"explicit independent packing strategy");
  const actualInterfaces=jsonLiteral(consumer,"interfaces = "),modules={checker,lineage,controls,parent:parentChecker};
  for(const [role,rows]of Object.entries(actualInterfaces))for(const [name,args]of Object.entries(rows))check(equal(signature(modules[role],name),args),"actual consumer Python API "+role+"/"+name);
  for(const [role,name,args]of [["prepare.py","prepare",["spec","output","inputs"]],["build.py","source_admission",["spec","source","inputs"]],["build.py","inspect_build",["B","inspector","elf","spec","source","directory","inputs"]]])check(equal(signature(outputs["native/"+role].after,name),args),"native callable "+role+"/"+name);
  const prepare=outputs["native/prepare.py"].after,build=outputs["native/build.py"].after;
  check(functionText(checker,"run").includes('finally:')&&lineage.includes("returned = original.run(directory)")&&lineage.includes("returned is None and original.encode(report) == raw"),"original None return and complete finally report protocol");
  check(prepare.includes('report["complete_parent3991_source"]["complete_report_identity"]')&&build.includes('current["complete_parent3991_source"]["complete_report_identity"]')&&build.includes('comparison["whole_parent3991_SOURCE_reports_compared"] is True'),"new parent3991 report chain in actual prepare/build");
  check(prepare.includes("all_four_source_inverse_layers_completed=True")&&build.includes('prepared["all_four_source_inverse_layers_completed"] is True'),"all four inverse layers required");
  check(functionText(build,"source_admission").trimEnd().endsWith("return q"),"source_admission returns one actual qualification dict");
  check(build.includes("relocations == 32404 < 32768")&&build.includes('== 32397 < 32768')&&build.includes('object_sets[0] == object_sets[1]'),"actual new ELF counts and both whole cold object sets");
  check(build.includes('budget["maximum_path_bytes"] <= 8384512')&&build.includes('budget["required_stack_bytes"] <= 8388608')&&build.includes('budget["reserved_helper_and_startup_bytes"] == 4096'),"original actual stack bounds");
  for(const [name,pin]of Object.entries(native.local_inputs)){const text=outputs["native/"+name].after;check(equal(U.identity(text),pin),"complete local native source "+name);if(text.includes('_common ='))check(text.includes(native.local_inputs["common.py"].sha256),"exact imported common "+name);}
  check(outputs["native/cases.json"].before===outputs["native/cases.json"].after&&outputs["native/portable.py"].before===outputs["native/portable.py"].after&&outputs["native/probe.hepta"].before===outputs["native/probe.hepta"].after,"original cases/compiler driver/probe complete bytes");
  const result={schema:"heptatorch.f64-mse-reductions.finite-consumer-source-review.v1",status:"PASS_FINITE_SOURCE_DERIVATIONS_AND_REAL_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,complete_reads:reads,complete_source:map.source,complete_source_contract:map.source_contract,complete_native_contract:map.native_contract,source_only:true,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,whole_graph_reexecuted:false,SSA_reexecuted:false,qualification_granted:false};
  const raw=JSON.stringify(result)+"\n";capture("complete-original-result",raw);
  return result;
 }
 return {run};
}
