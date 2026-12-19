function buildOriginal94NativeArchiveSplit(inputs,identity){
const checks=[],files={},edits=[];function need(v,m){if(!v)throw Error(m);checks.push({name:m,pass:true});}
const old=inputs.original_archive, donor=inputs.proven_split_archive;let current=old;
function change(before,after,label){const at=current.indexOf(before);need(at>=0&&current.indexOf(before,at+1)<0,label+" unique");const prior=current;current=current.slice(0,at)+after+current.slice(at+before.length);edits.push({label,at,before,after,before_source:identity(prior),after_source:identity(current)});}
const namespace="tools/current_runtime/retained_bool_ordinary57_int64_archive_split3439_v1";
const production=namespace+"/archive.py";
function body(raw,name){const marker="def "+name+"(";const start=raw.indexOf(marker);need(start>=0&&raw.indexOf(marker,start+1)<0,"one full "+name);const next=raw.indexOf("\ndef ",start+1),main=raw.indexOf('\nif __name__',start+1);return raw.slice(start,Math.min(next<0?raw.length:next+1,main<0?raw.length:main+1));}
const donorNames=["inline_report_parts_prefix","verify_inline_report_parts","prepare_inline_report_parts","expanded_inline_member_names"];
const helpers=donorNames.map(n=>body(donor,n)).join("");
const emitStart=old.indexOf("def emit(root):\n"),loop=old.indexOf("    rows, total = [], 0\n",emitStart);
need(emitStart>=0&&loop>emitStart,"whole original inline selector");
const selector=old.slice(emitStart+"def emit(root):\n".length,loop);
change("HERE = Path(__file__).resolve().parent\n",'HERE = Path(__file__).resolve().parent.parent / "retained_bool_ordinary57_int64_affinity_native3439_v1"\n',"locate unchanged original common and contract");
change(old.slice(emitStart,loop),"def inline_member_names(root):\n"+selector+"    return names\n\n\n"+helpers+"def emit(root):\n    names = expanded_inline_member_names(root)\n","preserve original full selector and reuse exact bounded split helpers");
change('    parser.add_argument("--contract-sha256", required=True)\n','    parser.add_argument("--contract-sha256", required=True)\n    parser.add_argument("--archive-source-sha256", required=True)\n',"bind actual controller source from workflow");
const sourceLines=[
"    inputs = common.bind_inputs(base, decode(contract_raw))",
"    archive_source_path = Path(__file__).resolve(strict=True)",
"    archive_source, archive_source_fact = read(archive_source_path)",
'    need(identity(archive_source)["sha256"] == args.archive_source_sha256,',
'         "whole workflow-pinned actual archive controller")',
"    inputs.read(archive_source_path, identity(archive_source))",
'    archive_source_copy = common.relative(root, "inline-proof-controller/archive.py")',
"    common.write_new(archive_source_copy, archive_source)",
'    archive_source_copy.chmod(archive_source_fact["mode"])',
"    copied, copied_fact = read(archive_source_copy, identity(archive_source))",
'    need(copied == archive_source and copied_fact["mode"] == archive_source_fact["mode"],',
'         "whole executed controller preserved independently inside attempted evidence")',
"    output.mkdir(parents=True, exist_ok=False)",
"    inline_preparation_error = None",
"    try:",
"        prepare_inline_report_parts(root)",
"    except BaseException as error:",
"        inline_preparation_error = error",
"    names = files_below(root)"
].join("\n");
change("    inputs = common.bind_inputs(base, decode(contract_raw))\n    output.mkdir(parents=True, exist_ok=False)\n    names = files_below(root)",sourceLines,"bind full actual archiver and prepare parts before complete archive");
change('    save(output / "complete-archive.json", result)\n    emit(root)\n',
'    result["executed_archive_controller"] = dict(identity=identity(archive_source), source_physical=archive_source_fact,\n        archived_path="inline-proof-controller/archive.py", archived_physical=copied_fact,\n        original_inline_payload_bytes=1048576, original_inline_encoded_total=4194304, part_bytes=900000)\n    save(output / "complete-archive.json", result)\n    if inline_preparation_error is not None:\n        raise inline_preparation_error\n    emit(root)\n',
"preserve full archive on preparation failure and report source provenance");
let coordinate=current,global=current;
for(const e of edits.slice().reverse()){need(coordinate.slice(e.at,e.at+e.after.length)===e.after,"whole coordinate inverse "+e.label);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);const at=global.indexOf(e.after);need(at>=0&&global.indexOf(e.after,at+1)<0,"whole unique inverse "+e.label);global=global.slice(0,at)+e.before+global.slice(at+e.after.length);}
need(coordinate===old&&global===old,"both complete original archive inverses");
for(const n of donorNames)need(body(current,n)===body(donor,n),"complete donor helper byte equality "+n);
need(body(current,"files_below")===body(old,"files_below"),"complete original file walk preserved");
need(body(current,"inline_member_names")==="def inline_member_names(root):\n"+selector+"    return names\n\n\n","every original selected member expression preserved");
const oldEmit=body(old,"emit"),newEmit=body(current,"emit");
need(newEmit.slice(newEmit.indexOf("    rows, total = [], 0\n"))===oldEmit.slice(oldEmit.indexOf("    rows, total = [], 0\n")),"complete original bounded zlib/chunk/EOF emit loop preserved");
files[production]=current;
const wf=JSON.parse(inputs.original_workflow),oldWF=JSON.parse(inputs.original_workflow),steps=wf.jobs.native.steps;
need(steps.length===24,"whole original24 workflow steps");
steps[0].with["sparse-checkout"]+="/"+production+"\n";
wf.on.push.paths.push(namespace+"/**");
const gate=steps[3],m=gate.run.match(/^expected=(\{[^\n]+\})$/m);need(!!m,"whole original94 receiving gate pins");
const expected=JSON.parse(m[1]);need(!Object.prototype.hasOwnProperty.call(expected,production),"new explicit source pin");
const nextExpected={...expected,[production]:identity(current)};gate.run=gate.run.replace(m[0],"expected="+JSON.stringify(nextExpected));
const archiveStep=steps[13],originalPath="tools/current_runtime/retained_bool_ordinary57_int64_affinity_native3439_v1/archive.py";
need(archiveStep.run.split(originalPath).length===2,"one old native archive invocation");
archiveStep.run=oldWF.jobs.native.steps[13].run.replace(originalPath,production);
const suffix=" --archive-source-sha256 "+identity(current).sha256;
need(archiveStep.run.endsWith("\n"),"original archive command full EOF");
archiveStep.run=archiveStep.run.slice(0,-1)+suffix+"\n";
archiveStep.name="Archive all attempted native bytes and emit complete bounded report parts";
need(archiveStep.if===oldWF.jobs.native.steps[13].if,"always preserve failed native attempts");
for(let i=0;i<24;i++)if(![0,3,13].includes(i))need(JSON.stringify(steps[i])===JSON.stringify(oldWF.jobs.native.steps[i]),"unchanged complete original workflow step "+i);
need(JSON.stringify(wf.permissions)===JSON.stringify(oldWF.permissions)&&JSON.stringify(wf.concurrency)===JSON.stringify(oldWF.concurrency),"permissions and unique-run concurrency preserved");
need(wf.jobs.native["runs-on"]===oldWF.jobs.native["runs-on"]&&wf.jobs.native["timeout-minutes"]===360,"unchanged runner and overall budget");
need(JSON.stringify(steps[6])===JSON.stringify(oldWF.jobs.native.steps[6]),"original112 native receiving source pins unchanged");
need(JSON.stringify(steps.slice(16))===JSON.stringify(oldWF.jobs.native.steps.slice(16)),"all original94 application and evidence steps byte equivalent");
const wfPath=".github/workflows/hia-int64-original94-combined3439.yml";files[wfPath]=JSON.stringify(wf,null,2)+"\n";
return {files,derivation:{schema:"heptatorch.original94.native-archive-split.complete-derivation.v1",original:identity(old),current:identity(current),complete_original:old,complete_current:current,edits,complete_donor:identity(donor),full_donor_helper_names:donorNames,complete_global_and_coordinate_inverse:true},report:{schema:"heptatorch.original94.native-archive-split.source-review.v1",status:"PASS_COMPLETE_SOURCE_ONLY",checks:checks.length,complete_checks:checks,original_failure:inputs.actual_failure,production:identity(current),workflow:identity(files[wfPath]),complete_original_selector_preserved:true,complete_original_compression_and_limits_preserved:true,original_native_and_original94_files_unchanged:true,original94_workflow_steps:24,changed_workflow_step_indices:[0,3,13],source_gate_new_entry:production,compiler_linker_arguments_or_budgets_changed:false,original_failure_reclassified:false,Python_executed:false,native_executed:false,qualification:"HOLD"}};
}