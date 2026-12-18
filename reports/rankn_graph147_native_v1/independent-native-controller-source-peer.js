return (function peerCurrent3392Controller(packet, fresh, identity) {
 function need(v,m){if(!v)throw Error("current3392 native peer: "+m);}
 function canon(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";}
 function eq(a,b){return canon(a)===canon(b);}
 const P="tools/current_runtime/rankn_graph147_native_v1/",files=Object.fromEntries(packet.files.map(x=>[x.path,x.content])),rows=[];
 for(const row of packet.files){need(eq(identity(row.content),{bytes:row.bytes,sha256:row.sha256}),"whole candidate "+row.path);rows.push({path:row.path,identity:identity(row.content)});}
 const contract=JSON.parse(files[P+"contract.json"]),workflow=JSON.parse(files[".github/workflows/hia-rankn-graph147-native.yml"]),plan=JSON.parse(fresh[contract.source_plan_path]);
 const changes=[];
 for(const [name,ledger]of Object.entries(packet.complete_derivations.files)){
  const original=packet.complete_original_derivation_sources[name];need(typeof original==="string"&&eq(identity(original),ledger.original),"whole original derivation "+name);let f=original;
  for(const e of ledger.edits){need(f.split(e.before).length===2&&f.indexOf(e.before)===e.at&&eq(identity(f),e.before_source),"forward complete context "+name);f=f.replace(e.before,e.after);need(eq(identity(f),e.after_source),"forward full stage "+name);}
  need(f===files[P+name]&&eq(identity(f),ledger.current),"whole current module "+name);
  let g=f,c=f;for(const e of ledger.edits.toReversed()){need(g.split(e.after).length===2&&c.slice(e.at,e.at+e.after.length)===e.after,"inverse contexts "+name);g=g.replace(e.after,e.before);c=c.slice(0,e.at)+e.before+c.slice(e.at+e.after.length);need(eq(identity(g),e.before_source)&&eq(identity(c),e.before_source),"complete both inverse stages "+name);}
  need(g===original&&c===original,"two whole original restorations "+name);changes.push({name,original:ledger.original,current:ledger.current,edits:ledger.edits.length,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true});
 }
 need(changes.reduce((n,r)=>n+r.edits,0)===27,"27 exact source changes");
 need(eq(JSON.parse(files[P+"source-derivations.json"]),packet.complete_derivations),"physical full source ledger");
 const oldPath="tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py",old=fresh[oldPath];
 need(old===packet.whole_original_cold_module&&eq(identity(old),contract.base_inputs[oldPath]),"fresh full unchanged native checker module");
 const checker=fresh[contract.source_checker_path];
 need(checker===packet.complete_whole3392_source_checker&&eq(identity(checker),contract.repository_inputs[contract.source_checker_path]),"fresh whole actual source checker");
 need(eq(identity(fresh[contract.source_plan_path]),contract.repository_inputs[contract.source_plan_path]),"fresh whole complete62 plan");
 const cfg=packet.complete_3392_source_config;
 need(checker.includes("CONFIG = json.loads(r'''"+JSON.stringify(cfg)+"''')"),"whole exact checker configuration");
 need(eq(plan.source,contract.candidate)&&plan.complete_function_count===3392&&plan.units_planned===62&&plan.total_native_defined_functions===3420&&plan.global_exports===3403&&plan.all_core_bodies_matched===true,"actual complete plan schema");
 need(plan.manifest.name===contract.partition_name&&plan.prefix===contract.partition_prefix&&plan.unit_roster.length===62&&eq(identity(plan.manifest_raw),plan.manifest_identity)&&eq(JSON.parse(plan.manifest_raw),plan.manifest),"entire current partition manifest and profile");
 const expectedRepo={};
 for(const r of [...cfg.parent_parts,...cfg.candidate_parts,...cfg.new_component_files,...cfg.existing_inputs]){need(!Object.hasOwn(expectedRepo,r.path),"unique full source input");expectedRepo[r.path]={bytes:r.bytes,sha256:r.sha256};}
 need(Object.keys(expectedRepo).length===22,"complete source checker22 inputs");expectedRepo[contract.source_checker_path]=identity(checker);
 need(eq(expectedRepo,contract.repository_inputs),"native23 repository pins include every checker input and checker");
 for(const [name,pin]of Object.entries(contract.local_inputs))need(eq(identity(files[P+name]),pin),"whole local pin "+name);
 need(Object.keys(contract.local_inputs).length===10&&Object.keys(contract.base_inputs).length===215,"complete native inventory");
 const commonSHA=identity(files[P+"common.py"]).sha256;
 for(const name of ["native_build.py","source.py","cold.py","stage.py","run.py","archive.py"])need(files[P+name].includes('hashlib.sha256(_common_raw).hexdigest() != "'+commonSHA+'"'),"entire actual common module pin "+name);
 const steps=workflow.jobs.native.steps;
 need(steps.length===13&&workflow.jobs.native["timeout-minutes"]===360&&workflow.concurrency["cancel-in-progress"]===false&&!workflow.jobs.native.env,"workflow jobs budget context and concurrency");
 const pre=steps[3].run.match(/^expected = (\{[^\n]+\})$/m);need(pre,"complete workflow pins");const wp=JSON.parse(pre[1]);
 const expectedLocal=Object.fromEntries(Object.entries(contract.local_inputs).map(([k,v])=>[P+k,v]));expectedLocal[P+"contract.json"]=identity(files[P+"contract.json"]);
 need(eq(wp,expectedLocal)&&steps[3].run.includes('compile(raw, str(path), "exec", dont_inherit=True, optimize=0)'),"all11 complete receiving pins and actual Python compilation");
 const basePaths=steps[1].with["sparse-checkout"].trim().split("\n").map(x=>x.replace(/^\//,""));
 need(basePaths.length===new Set(basePaths).size&&eq(basePaths.filter(x=>x!==".gitignore").sort(),Object.keys(contract.base_inputs).sort()),"complete original215 checkout plus only .gitignore");
 const roots=steps[0].with["sparse-checkout"].split("\n");
 for(const path of [...Object.keys(contract.repository_inputs),...Object.keys(expectedLocal),contract.workflow_path])need(roots.some(root=>path===root||path.startsWith(root+"/")),"all current complete inputs in checkout "+path);
 need(steps[1].with.ref===contract.baseline_commit&&steps[2].with.ref===contract.upstream_commit,"actual fixed checkout versions");
 const phases=["source","toolchain","linker32","linker16","cold","custody"];
 for(let i=0;i<phases.length;i++){const step=steps[4+i];need(step.run.includes("--phase "+phases[i]+" ")&&step.env.GRAPH147_ROOT==="${{ runner.temp }}/hia-current3392-native"&&step.run.includes('ulimit -s 8192'),"same exact invocation roots budgets and order "+phases[i]);if(i===5)need(step.if==="always()","attempted custody on failure");}
 need(steps[10].if==="always()"&&steps[10].run.includes("--contract-sha256 "+identity(files[P+"contract.json"]).sha256)&&steps[11].if==="always()"&&steps[11].with.path==="${{ runner.temp }}/hia-current3392-native-artifact/","whole archive contract binding and upload path");
 const source=files[P+"source.py"];
 need(!source.includes('partition["profile"]')&&source.includes('independent["profile"] == contract["partition_name"]'),"real original partition schema and builder-only profile");
 const sourceFields=["functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies","source_sha256"],oldKeys=packet.actual_earlier3391_producer_report_keys["packed62/partition.json"];
 need(sourceFields.every(k=>oldKeys.includes(k))&&!oldKeys.includes("profile"),"all source projection fields observed in original producer schema");
 need(files[P+"cold.py"].includes("old.check_receipt, SOURCE_MODULE.check_partition, old.check_native")&&old.includes('report["units_planned"] == len(report["units"]) == contract["units"]'),"original dynamic native checker preserved");
 need(contract.outer_phase_timeout_seconds===1800&&contract.native_tool_timeout_seconds===120&&contract.original_toolchain_phase_timeout_seconds===600&&contract.units===62&&contract.expected_application_compiler_linker_children===126,"original fixed process budgets and exact new population");
 need(eq(contract.source_partition_limits,plan.unchanged_original_builder_limits)&&eq(contract.source_partition_limits,cfg.original_limits),"all original source limits");
 need(contract.limits.objects===64&&contract.limits.image_bytes===16777216&&contract.limits.link_bytes===33554432&&contract.limits.stack_bytes===8388608,"original image16 budgets");
 need(!files[P+"run.py"].includes('NORMAL = ("source", "toolchain", "linker32", "linker16", "cold", "runtime"')&&files[P+"run.py"].includes('application_executed=False'),"build-only scope explicit");
 const archive=files[P+"archive.py"];
 need(archive.includes('need(len(raw) <= 1048576')&&archive.includes('need(total <= 4194304')&&archive.includes('raw == original and identity(raw) == row["identity"]')&&archive.includes('fact["stat"] == row["physical"]'),"whole artifact readback and original finite inline bounds");
 return {schema:"heptatorch.current3392.native-controller.independent-source-peer.v1",status:"PASS_INDEPENDENT_SOURCE_AND_INTERFACE_REVIEW_ONLY",packet:{blob:"215fe4488324a15a7de8e1103eb1bafb3cbc364b",bytes:308848,sha256:"3b6a72f1d2c9f4d8442157d3c462fea4e692ad7157d37e5dd191a56e8e0e2209"},complete_candidate_files:rows,complete_derivations:changes,source_fields_schema:sourceFields,full_source_plan:identity(fresh[contract.source_plan_path]),fixed_base_inputs:215,exact_current_inputs:23,receiving_pins:11,local_pins:10,workflow_steps:13,expected_compiler_linker_children:126,all_original_native_budgets_preserved:true,original_native_checkers_imported_unchanged:true,actual_source_checker_and_plan_full_remote_read:true,whole_source_partition_profile_schema_correct:true,whole_archive_readback_and_bounded_export_source_reviewed:true,source_findings:[],no_confirmed_source_blocker:true,Python_executed:false,HIA_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
});
