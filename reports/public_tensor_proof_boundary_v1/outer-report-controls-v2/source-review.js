function reviewOuterReportProofControls(input,U){
"use strict";
const checks=[],need=(ok,label,detail=null)=>{checks.push({index:checks.length+1,label,passed:!!ok,detail});if(!ok)throw Error("outer proof controls: "+label);},id=s=>U.identity(s),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function once(s,x){const p=s.indexOf(x);return p>=0&&s.indexOf(x,p+x.length)<0;}
function definition(s,name){const p=s.indexOf("def "+name+"(");need(p>=0&&(p===0||s[p-1]==="\n"),"complete definition "+name);const rest=s.slice(p),m=/\n(?:def |class |if __name__)/.exec(rest.slice(1));return(m?rest.slice(0,m.index+1):rest).trimEnd();}
need(input.schema==="heptatorch.public.tensor.outer-report-proof-controls.complete-input.v1","fixed schema");
need(input.control_path==="tools/public_tensor_proof_boundary_v1/check.py","same existing control namespace");
const before=input.complete_before_control,after=input.complete_candidate_control;
need(eq(id(before),{bytes:15007,sha256:"ddab21a1e48667161eed874b80b65bfdda0a581aea005e0b76515ef4cc80e768"}),"complete original control identity");
need(eq(id(after),{bytes:38489,sha256:"311d0c3dd58584fff2cc952c9f752468f1c916a85334065237806a9bf404c497"}),"complete candidate identity");
const edits=input.complete_edits;
need(edits.length===8&&new Set(edits.map(e=>e.purpose)).size===8,"eight explicit unique edits");
let forward=before;
for(const e of edits){need(once(forward,e.before)&&forward.indexOf(e.before)===e.offset,"forward "+e.purpose);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
need(forward===after,"entire forward reproduction");
let inverse=after,global=after;
for(const e of [...edits].reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"coordinate inverse "+e.purpose);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);need(once(global,e.after),"global inverse "+e.purpose);global=global.replace(e.after,e.before);}
need(inverse===before&&global===before,"both inverses restore every original byte");
for(const n of ["need","identity","load_common","invoke","leaves","changed","set_leaf"])need(once(after,definition(before,n)),"entire unchanged original helper "+n);
for(const x of ['ROOT = HERE.parents[1]','and sys.version_info[:2] == (3, 12) and sys.flags.isolated','and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize','old_record = invoke(old_namespace[function_name]','for path, value in leaves(persisted_proof):','for name, value in negative_runtime_fields.items():','complete_records=records, complete_profile_source_bindings=source_bindings,','actual_application_archives_received=False, Tensor_or_autograd_application_qualified=False,','text = raw.decode("ascii")','with args.output.open("xb") as stream:','status="PUBLIC_TENSOR_PROOF_BOUNDARY_REPORT_CHUNK"'])need(before.includes(x)&&after.includes(x),"old gate preserved",x);
need(once(after,"import ast\n")&&once(after,"import tempfile\n"),"only necessary added imports");
const cli=input.complete_original_CLI;
need(eq(id(cli),{bytes:17317,sha256:"b8a2f4b26196904b9b03590ccf41f0525c24858f2730d8a64e6bf58c1e8bd543"}),"full unchanged CLI");
const verify=definition(cli,"verify_completed"),readFile=definition(cli,"read_file"),fixture=definition(after,"outer_cli_fixture");
need(readFile.includes("return tuple(getattr(info, key) for key in STAT_FIELDS)")&&verify.includes('"image_physical_facts": image_facts'),"actual original tuple-producing source chain");
for(const x of ['current.verify_completed(SimpleNamespace(profile=profile, output=root))','current.read_file(path, identity(raw))','current.read_file(root / name, original["identity"])[1] == original','for ordinal, name in enumerate(current.PHASES):','name="NON_NATIVE_VERIFY_COMPLETED_SERIALIZATION_FIXTURE"','native_processes_started=0','received != proof and c.canonical(received) == c.canonical(proof)'])need(fixture.includes(x),"full original CLI fixture interface",x);
const keys=["run_schema","run_status","source","native","functions","units","limits","phases","failed_phases","runtime_qualified","full_pytorch_rewrite_complete","application_executed","Torch_executed","units_per_cold","independently_produced_objects","application_compiler_linker_children","separately_recorded_fresh_linker_children","original_global_source_prediction_accepted","original_build_reports","complete_compared_files","processes","source_sha256","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies","native_sha256","native_bytes","stack","linker_image16_derivation","qualified_streamed_linker_derivation"];
for(const key of keys)need(fixture.includes(key),"required complete original fixture field",key);
const ast=definition(after,"outer_return_expression"),obs=definition(after,"outer_observation_fixture"),invoke=definition(after,"outer_invoke"),outer=definition(after,"check_outer_reader");
for(const x of ['tree = ast.parse(source, filename=filename)','fn.body[-1] is returns[0]','not expression.args','keyword.arg is not None','compile(ast.Expression(body=expression)','ast.get_source_segment(source, returns[0])'])need(ast.includes(x),"complete original final-return AST",x);
need(obs.includes('eval(code, {"__builtins__": dict(dict=dict, len=len, sum=sum)}, environment)')&&obs.includes('list(result) == fields and result["complete_original_build_readback"] is proof'),"exact original return expression retains full live proof");
for(const name of ["side","report_file","fixture_file","proof","sessions","report","wanted_cases","rollback","cases","captures","host","returned_report","controls","fixture"])need(obs.includes(name+"="),"real original return-expression local",name);
for(const x of ["FunctionType(original.__code__, globals_copy","original.__defaults__, original.__closure__","process_receipt=receipt, review_observation=observation","c.dump(args.application / \"report.json\", producer)","c.whole(args.application / \"report.json\")","len(checks) == 5","checks[-1][\"message\"] in OUTER_MESSAGES","raise BoundaryReached()","stopped_before_result_writer=True, native_processes_started=0"])need(invoke.includes(x),"actual original read-code fixture boundary",x);
for(const x of ['old_source = source.replace(OUTER_NEW, OUTER_OLD)','old_source.replace(OUTER_OLD, OUTER_NEW) == source','dict(a=persisted["a"], b=live["b"])','("both-live-original-CLI-tuples", live)','("both-already-serialized-complete-lists", persisted)','outer_reverse_keys(live[side])','for index, side in enumerate(("a", "b")):','for path, value in leaves(conclusion):','del report["complete_readback"][index][field]','outer_get(report["complete_readback"][index], path).reverse()','report["records"][index]["actual"]["qualification_pid"] += 1','not args.output.exists()','full_review_observation_executed=False','only_original_final_return_expression_evaluated=True','original_process_receipt_replaced_by_explicit_non_native_fixture=True'])need(outer.includes(x),"old rejection / complete new controls / honest scope",x);
const paths=["tests/public_tensor_frontend_v1/readback.py","tests/public_tensor_autograd_frontend_v1/baseline_readback.py","tests/public_tensor_autograd_frontend_v1/readback.py"];
const pins=[{bytes:31189,sha256:"9504b59f857ab0c8963bf95cd70b60ddbbb7dec265cb6891b9bac12ab0aaf90c"},{bytes:31333,sha256:"147a91dd46ee4d9aa9349f9832192f75ea5e3b199aa8c59f1f7ef56ccfb0c7eb"},{bytes:56749,sha256:"8625e967f3e4b99cbd96b94213a32c537162048444f18758086fd571d8e8e636"}];
need(eq(Object.keys(input.complete_current_readers),paths),"all three complete original reader inputs");
const readers=[];
for(let i=0;i<paths.length;i++){
 const raw=input.complete_current_readers[paths[i]],read=definition(raw,"read"),observation=definition(raw,"review_observation");
 need(eq(id(raw),pins[i]),"complete current reader identity "+paths[i]);
 const marker='c.canonical(result) == c.canonical(report["complete_readback"][index])';
 need(once(read,marker),"one exact whole canonical outer boundary "+paths[i]);
 need(read.includes("c = helper()")&&read.includes("c.installation(args.installation)")&&read.includes('args.application / "report.json"')&&read.includes("owned = process_receipt(record, c, contract)")&&read.includes('review_observation(contract, installed, record["output"], record["side"])')&&read.includes("c.recheck(observed)"),"real helper / whole report / process / observation / stop interfaces "+paths[i]);
 need(read.indexOf(marker)<read.indexOf("c.recheck(observed)")&&read.indexOf("c.recheck(observed)")<read.indexOf("c.dump(args.output, result)"),"exact stop after both boundaries and before output "+paths[i]);
 need(observation.includes("complete_original_build_readback=proof"),"entire original proof in actual return "+paths[i]);
 if(i===2)need(read.includes('and result["actual_observer_pid"] == record["actual"]["qualification_pid"]')&&observation.includes('actual_observer_pid=report["actual_parent_pid"]'),"independent autograd PID conjunct retained");
 readers.push({path:paths[i],identity:id(raw),complete_read_function:read,complete_final_return:observation.slice(observation.lastIndexOf("\n    return "))});
}
const commons=Object.entries(input.complete_current_common);need(commons.length===2,"both original common implementations");
for(const[path,raw]of commons)need(raw.includes('json.dumps(value, sort_keys=True, indent=2, allow_nan=False)')&&raw.includes("temporary.replace(path)")&&raw.includes('"complete output readback"'),"real canonical writer and stable reader "+path);
const wf=JSON.parse(input.complete_original_workflow),steps=wf.jobs.controls.steps;
need(steps.length===3&&steps[1].run.includes("python3.12 -I -S -B tools/public_tensor_proof_boundary_v1/check.py --output"),"existing CPython workflow invocation remains the integration target");
need(input.actual_CPython_controls_executed===false&&input.native_executed===false&&input.Tensor_or_Autograd_qualified===false&&input.refs_mutated===false,"source execution limits remain explicit");
return{schema:"heptatorch.public.tensor.outer-report-proof-controls.source-review.v1",status:"PASS_COMPLETE_EIGHT_EDITS_AND_FINITE_OUTER_CONTROL_SOURCE_ONLY",checks:checks.length,complete_checks:checks,control_path:input.control_path,before_identity:id(before),candidate_identity:id(after),complete_before:before,complete_candidate:after,complete_edits:edits,entire_forward_equal:true,entire_coordinate_inverse_equal:true,entire_global_inverse_equal:true,complete_three_reader_interfaces:readers,complete_original_CLI_identity:id(cli),actual_CPython_controls_executed:false,Python_syntax_compilation_executed:false,actual_native_processes:0,numerical_kernels_executed:false,archives_received:false,production_files_changed:1,workflows_or_contracts_changed:false,refs_mutated:false};
}