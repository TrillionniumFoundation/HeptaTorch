function reviewMain3777AdamOrderPreflight(I,A,U) {
"use strict";
const checks=[], need=(value,label)=>{if(!value)throw Error("Adam preflight finite source review: "+label);checks.push({label,passed:true});};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const canon=x=>Array.isArray(x)?x.map(canon):(x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x);
const eq=(a,b)=>same(canon(a),canon(b));
const ns="tools/current_runtime/main3777_adam_order_source_v1", oldns="tools/current_runtime/main3777_streamed_linker_source_v1";
const files=A.complete_files, s=files[ns+"/prepare.py"], v=files[ns+"/preflight.py"];
const C=JSON.parse(I.complete_source_contract), L=JSON.parse(I.complete_parent_lock), P=JSON.parse(I.complete_parent_input_pins), M=A.complete_execution_contract, W=A.complete_workflow, OW=JSON.parse(I.complete_parent_workflow);
const job=W.jobs.source_preflight, steps=job.steps, oldJob=OW.jobs.source_preflight;
function body(raw,name){const start=raw.indexOf("def "+name+"(");need(start>=0,"complete function present "+name);const tail=raw.slice(start+4), next=tail.search(/^(?:def |class |if __name__)/m);return raw.slice(start,next<0?raw.length:start+4+next);}
function has(raw,token,label){need(raw.includes(token),label);}
function defHas(raw,name,token,label){has(body(raw,name),token,label);}
function identity(raw,pin,label){need(typeof raw==="string"&&eq(U.identity(raw),pin),label);}
need(Object.keys(files).length===5,"exact five new source-only production files");
need(eq(Object.keys(files).sort(),[ns+"/prepare.py",ns+"/preflight.py",ns+"/preflight-inputs.json",ns+"/PREFLIGHT.md",I.workflow_path].sort()),"no existing source or patch file overwritten");
need(s===I.complete_prepare&&eq(JSON.parse(files[ns+"/preflight-inputs.json"]),M)&&eq(JSON.parse(files[I.workflow_path]),W),"whole producer, input contract and JSON-compatible workflow exactly assembled");
need(I.source_publication==="76019302fd5c021ad9395f123f3c1c5b4d6cddad"&&M.source_publication===I.source_publication,"exact published successor source commit");
need(eq(M.source,C.source)&&M.source.bytes===12195074&&M.source.sha256==="c55d5622e9b5c7ff249b8f254175187d34876fec56748a888859d60cc11e2d53","complete successor identity");
need(eq(M.parent_source,C.parent_source)&&M.parent_source.bytes===12194906&&M.parent_source.sha256==="038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42","separate exact ancestor identity");
need(eq(M.Owner_source,C.Owner_source)&&eq(M.Owner_source,L.Owner_source)&&M.Owner_source.bytes===26483,"unchanged complete Owner identity");
need(M.input_count===185&&Object.keys(M.inputs).length===185&&M.input_bytes===82843097&&Object.values(M.inputs).reduce((n,p)=>n+p.bytes,0)===M.input_bytes,"complete185 input extent");
need(M.Python_source_count===9&&Object.keys(M.inputs).filter(p=>p.endsWith(".py")).length===9,"exact nine Python inputs");
need(Object.keys(P.inputs).length===99,"all99 original ancestor inputs remain explicit");
for(const [path,pin]of Object.entries(P.inputs))need(eq(M.inputs[path],pin),"unchanged original full input "+path);
need(eq(M.limits,P.limits)&&eq(M.original_builder_limits,L.original_builder_limits)&&eq(M.original_packing_limits,L.original_packing_limits),"all original report, portable-builder and packing limits unchanged");
for(const name of ["identity","unique","decode","physical","read","write","context"])need(body(v,name)===body(I.complete_parent_verify,name),"entire original preflight helper unchanged "+name);
const oldExport=body(I.complete_parent_verify,"export").replaceAll("heptatorch.main3777.source-preflight.","heptatorch.main3777-adam-order.source-preflight.").replaceAll("COMPLETE_MAIN3777_SOURCE_PREFLIGHT","COMPLETE_MAIN3777_ADAM_ORDER_SOURCE_PREFLIGHT");
need(body(v,"export")===oldExport,"whole original export algorithm retained with exact schema/status substitution only");
const patchPins=JSON.parse(I.complete_patch_files["source-lock.json"]).files;
need(Object.keys(I.complete_patch_files).length===9&&C.original_patch_inputs.length===9,"entire original nine-file focused patch population");
for(const [path,raw]of Object.entries(I.complete_patch_files)){const pin=path==="source-lock.json"?U.identity(raw):patchPins[path];identity(raw,pin,"complete unchanged historical patch "+path);need(eq(M.inputs[ns+"/patch/"+path],pin),"runtime contract fixes whole patch input "+path);}
need(eq(M.source_contract.identity,U.identity(I.complete_source_contract))&&eq(M.inputs[M.source_contract.path],U.identity(I.complete_source_contract)),"immutable composing contract fixed without self-rewriting");
need(eq(M.original_input_manifest.identity,U.identity(I.complete_parent_input_pins))&&eq(M.inputs[M.original_input_manifest.path],U.identity(I.complete_parent_input_pins)),"whole original input manifest fixed separately");
for(const [key,path]of [["complete_parent_prepare",oldns+"/prepare.py"],["complete_parent_lock",oldns+"/source-lock.json"],["complete_parent_builder",oldns+"/build_portable.py"],["complete_parent_partition",oldns+"/partition.py"],["complete_original_report_writer",L.core_composer.path]])identity(I[key],M.inputs[path],"complete original executed API "+path);
identity(s,M.inputs[ns+"/prepare.py"],"new producer fixed in input contract");
defHas(s,"bootstrap","exec(compile(raw, str(path), \"exec\", dont_inherit=True, optimize=0), parent.__dict__)","fixed original module imported at actual __file__");
defHas(s,"bootstrap","identity(raw) == PARENT_PREPARE","complete parent producer pin before import");
defHas(s,"bootstrap","stable(path) == raw","whole parent producer readback after import");
for(const name of ["bootstrap_builder","decode","join_source","abi","function_fact"])has(I.complete_parent_prepare,"def "+name+"(","real original module API "+name);
for(const name of ["read","relative","module","finish"])has(I.complete_parent_prepare,"    def "+name+"(","real original Inputs API "+name);
has(I.complete_parent_prepare,'{"bytes": expected["bytes"], "sha256": expected["sha256"]}',"original Inputs accepts complete metadata rows through explicit identity projection");
has(s,'parent.decode(plan["manifest_raw"].encode("ascii", "strict"))',"plan string manifest converted to bytes for original decode API");
has(I.complete_parent_builder,"return raw, units, summary","actual portable checker triple result");
has(I.complete_parent_builder,"units.append((entry, unit_raw, unit))","actual portable unit triple layout");
has(s,'checked_source, units, summary = builder.check_sources(manifest, output, bind)',"new producer consumes exact original check_sources result");
has(s,'for ordinal, (entry, raw, unit) in enumerate(units):',"new producer consumes exact per-unit tuple");
has(s,'imports={fn: parent.abi(sig) for fn, sig in unit["imports"].items()}',"full imports mapping and ABI values preserved");
has(I.complete_parent_builder,'for imported, sig in unit["imports"].items():',"original checker iterates complete imports mapping");
has(I.complete_parent_builder,'require(actual == sig and provider != entry["name"]',"all imported signatures and effects checked against providers");
for(const [token,label]of [
['structure.check_function(name, body)',"every current core body executes original structure checker"],
['structure.check_function(fn, body)',"every support body executes original structure checker"],
['need(ssa.LIMIT == 2047',"fixed original SSA2047 limit"],
['slots[name] = ssa.highest_slot(body)',"all core SSA slots checked"],
['current_slots[fn] = ssa.highest_slot(body)',"all support SSA slots checked"],
['external = calls.check_calls(text, text)',"complete current arity and DAG checker"],
['external == parent.EXPECTED_EXTERNAL',"exact nine original external APIs"],
['parsed["signatures"] == before_parsed["signatures"]',"all3777 original ABIs retained"],
['list(parsed["definitions"]) == list(before_parsed["definitions"])',"full original function order retained"],
['source, source_ledger = exact_rewrite(parent_raw, pairs, "runtime")',"whole two-body runtime replacement"],
['recomposed, unit_ledger = exact_rewrite(previous, pairs, "group38")',"same whole two-body unit38 replacement"],
['current == previous',"all62 other complete units byte-identical"],
['unit["functions"] == 10 and len(unit["imports"]) == 21',"unchanged10-definition21-import Owner"],
['unit["exports"] == ["step", "close"]',"unchanged two Owner exports"],
['fact == old_facts["core"][ordinal]',"all3775 unchanged full normalized facts"],
['rebuilt == facts and support == old_facts["support"]',"full current normalized facts and unchanged support"],
['all_calls == 42252 and external_calls == contract["predicted_external_calls"] == 38028',"actual source call multiplicities recomputed"],
['and import_count == 5513 and not (external_calls < 32768)',"complete imports and original strict relocation prediction remains false"],
['actual == wanted',"every unit cost, definition order and ABI field matches fixed record"],
['summary["module_dependencies"] == plan["module_dependencies"]',"complete original module DAG unchanged"]
])has(s,token,label);
for(const token of ['value.count(before) == 1','before.split(b"\\n", 1)[0] == after.split(b"\\n", 1)[0]','current == value.replace(before, after, 1)','inverse.count(after) == 1','inverse[offset:offset + len(after)] == after','identity(inverse) == row["whole_after"]','identity(inverse) == row["whole_before"]','need(inverse == raw'])defHas(s,"exact_rewrite",token,"whole byte inverse condition "+token);
for(const token of ['sorted({target.decode("ascii")','stack = [(root, False)]','if name in external:','if name in visited:','need(name not in active','stack.extend((target, False) for target in reversed(graph[name]))'])defHas(s,"topology",token,"iterative exact sorted postorder condition "+token);
has(s,'current_topology == plan["whole_original_topological_function_order"]',"entire actual postorder equals fixed parent order");
for(const key of ["actual_two_parent_composition_executed","all348_main_added_bodies_unchanged","all3727_main_ABIs_unchanged","published_literal_parts_equal","complete_original_body_facts_equal","original_block_checker_executed","original_ssa_slot_checker_executed","original_call_DAG_and_arity_checked","all_inputs_unchanged","Python_executed"])defHas(s,"checked_parent",'"'+key+'"',"original ancestor predicate still admitted "+key);
has(s,'report["functions"] == 3700',"historical focused3700 scope retained explicitly");
has(s,'for label in ("restored_old_tail", "changed_denominator")',"all four original control labels and order preserved");
has(s,'report["complete_common3700_source_producer_executed"] is False',"no new execution claim for old whole3700");
for(const key of ["composition.json","partition.json","source-admission.json"])has(s,'composer.write_report(output / "'+key+'"',"full original bounded writer for "+key);
for(const t of ['path.write_bytes(raw)','require(path.read_bytes() == raw','while offset < len(raw):','end = min(offset + 900000, len(raw))','require(b"".join(joined) == raw','"full_report_preserved": True'])has(I.complete_original_report_writer,t,"whole original report preservation "+t);
has(s,'except BaseException as error:',"whole failure report saved on producer exceptions");
has(s,'with (output / "failure.json").open("xb")',"fresh full failure output");
has(s,'need(stable(output / "failure.json") == raw',"complete failure output readback");
has(s,'sys.implementation.name == "cpython"',"explicit actual interpreter implementation");
has(s,'output.parent.resolve(strict=True) == output.parent',"canonical new output parent");
has(s,'need(not (output == ROOT or ROOT in output.parents)',"no generated outputs inside producer checkout");
has(s,'ancestor.parent == output.parent and ancestor.name == "ancestor"',"fixed separate actual ancestor output");
has(s,'patch_report_path.name == "focused-patch.json"',"fixed whole patch report");
has(v,'rows == before_report["complete_inputs"]',"all input identities and physical states rechecked");
has(v,'build["processes"] == [] and build["units"] == []',"independent check-only has no actual native children");
has(v,'"native_sha256" not in build',"no inherited executable identity");
has(v,'frozen == prepared == independent',"full three-way63 unit comparison");
has(v,'ordinal == 39 or frozen == parent_unit',"all62 unchanged old units retained");
has(v,'index["maximum_part_bytes"] == manifest["limits"]["part_bytes"] == 900000',"original exact report part cap");
has(v,'offset == len(raw) and b"".join(parts) == raw',"all complete report pieces and physical EOF");
need(eq(M.expected,{functions:3777,blocks:40065,instructions:171458,units:63,global_exports:3788,complete_source_call_sites:42252,predicted_external_source_call_sites:38028,unchanged_units:62,changed_units:1,original_patch_controls:4,original_ancestor_inputs:99}),"all actual producer and downstream planned report counts agree");
need(M.actual_new_native_image===null&&M.old_strict_global_prediction_accepted===false,"execution contract retains null native and old prediction refusal");
need(steps.length===9&&job["runs-on"]===oldJob["runs-on"]&&job["timeout-minutes"]===oldJob["timeout-minutes"]&&job["timeout-minutes"]===30,"independent nine-step job with original runner and30-minute budget");
need(eq(W.permissions,OW.permissions)&&eq(W.permissions,{contents:"read"}),"unchanged read-only workflow permission");
need(eq(W.on.push.branches,OW.on.push.branches)&&eq(W.on.push.paths,[ns+"/**",I.workflow_path]),"isolated path trigger on same branch");
const checkout=steps[0]["with"], oldCheckout=oldJob.steps[0]["with"], sparse=checkout["sparse-checkout"].split("\n");
for(const key of ["persist-credentials","fetch-depth","sparse-checkout-cone-mode","ref"])need(checkout[key]===oldCheckout[key],"original exact checkout option "+key);
need(steps[0].uses===oldJob.steps[0].uses&&checkout.ref==="${{ github.sha }}","fixed checkout action and current full workflow head");
need(sparse.length===188&&new Set(sparse).size===188,"exact188 unique sparse paths");
for(const p of Object.keys(M.inputs))need(sparse.includes("/"+p),"every complete fixed input is checked out "+p);
for(const p of [ns+"/preflight.py",ns+"/preflight-inputs.json",ns+"/PREFLIGHT.md"])need(sparse.includes("/"+p),"new controller/doc checked out "+p);
const boot=steps[1].run.match(/^expected = (\{.*\})$/m);need(!!boot,"complete inline bootstrap pins present");
need(eq(JSON.parse(boot[1]),{[ns+"/preflight.py"]:U.identity(v),[ns+"/preflight-inputs.json"]:U.identity(files[ns+"/preflight-inputs.json"])}),"whole inline bootstrap equals final files");
has(steps[2].run,"python3.12 -I -S -B "+oldns+'/prepare.py --producer-root "$GITHUB_WORKSPACE" --output "$RUNNER_TEMP/hia-main3777-adam-order-source-preflight/ancestor"',"unchanged ancestor CLI uses isolated ancestor output");
const run=steps[3].run;
need(run.indexOf(ns+"/patch/check_source.py")>=0&&run.indexOf(ns+"/patch/check_source.py")<run.indexOf(ns+"/prepare.py"),"original four controls execute before current whole producer");
for(const arg of ["--producer-root","--ancestor-output","--focused-patch-report","--output"]){has(run,arg,"actual new producer CLI argument "+arg);has(s,'parser.add_argument("'+arg+'"',"new producer parses workflow argument "+arg);}
for(const arg of ["--package","--output"])has(I.complete_patch_files["check_source.py"],"p.add_argument('"+arg+"'","old focused checker actually accepts "+arg);
has(steps[4].run,oldns+"/build_portable.py","original unchanged independent builder source");
has(steps[4].run,"--check-only","independent builder forced source-only");
need(!steps[4].run.includes("--compiler")&&!steps[4].run.includes("--linker"),"no native tool arguments supplied");
for(const [idx,phase]of [[1,"before"],[5,"after"],[6,"export"]])has(steps[idx].run,ns+"/preflight.py --phase "+phase,"phase CLI matches actual controller "+phase);
for(const idx of [1,2,3,4,5,6]){has(steps[idx].run,"set -euo pipefail\nulimit -s 8192\n","original shell and stack gate step"+idx);need(steps[idx].shell==="bash","fixed shell step"+idx);}
need(steps[6].if==="${{ always() }}"&&steps[7].if==="${{ always() }}","full export and archive run after success or failure");
need(steps[7].uses===oldJob.steps.find(x=>x.id==="evidence").uses,"unchanged fixed upload action");
for(const key of ["if-no-files-found","include-hidden-files","retention-days","compression-level"])need(steps[7]["with"][key]===oldJob.steps.find(x=>x.id==="evidence")["with"][key],"unchanged full archive option "+key);
need(steps[7]["with"].path==="${{ runner.temp }}/hia-main3777-adam-order-source-preflight/","whole output root archived including every sidecar and failure");
need(steps[8].if==="always() && steps.evidence.outputs.artifact-id != ''"&&Object.keys(steps[8].env).length===3,"official full artifact identity only after actual upload");
for(const n of ["input-custody-before.json","ancestor/composition.json","ancestor/source-admission.json","focused-patch.json","source/composition.json","source/source-admission.json","source/partition.json","source/manifest.json","source/facts.json","source/reference-composition.json","source/failure.json","independent/build.json","independent/manifest.json","input-custody-after.json","result.json","workflow-context.json"])need(A.complete_report.report_population.includes(n),"whole evidence export includes "+n);
need(A.complete_report.report_population.length===21,"exact bounded21 report names with truthful optional missing failure");
for(const key of ["Python_executed","HIA_VM_executed","compiler_executed","linker_executed","native_executed","Torch_executed"])need(A.complete_report[key]===false,"author construction has not claimed actual execution "+key);
return {schema:"heptatorch.main3777-adam-order.finite-source-interface-review.v1",status:"PASS_SOURCE_ONLY",complete_input:U.identity(JSON.stringify(I)+"\n"),complete_production_files:Object.fromEntries(Object.entries(files).sort().map(([p,r])=>[p,U.identity(r)])),check_count:checks.length,complete_checks:checks,source:M.source,parent_source:M.parent_source,Owner_source:M.Owner_source,original_limits_unchanged:true,all99_original_inputs_preserved:true,inputs:185,Python_sources:9,workflow_steps:9,full_report_names:21,whole_aggregate_loaded:false,root116380_repeated:false,Python_syntax_compile_executed:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,actual_new_native_image:null,qualification:"HOLD",scope:"Finite whole-source/API/field/CLI/physical-custody and report preservation review; original two-body source construction is already immutable. Actual CPython execution, source preflight and successor native qualification remain pending."};
}
