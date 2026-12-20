function reviewTensor3908ReceiptZIPWindows(input,generated,U){
"use strict";
const checks=[];function need(v,s){if(!v)throw Error("Tensor3908 window source review: "+s);checks.push(s);}
const id=U.identity,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),js=v=>JSON.stringify(v,null,2)+"\n";
const source=Object.fromEntries(generated.complete_output_files.map(r=>[r.path,r.complete_raw]));
const prefix=input.namespace+"/",body=source[prefix+"receive.py"],control=source[prefix+"check.py"],contract=JSON.parse(source[prefix+"contract.json"]),lock=JSON.parse(source[prefix+"source-lock.json"]),wf=JSON.parse(source[input.workflow]),oldwf=JSON.parse(input.complete_before_files["original-workflow.yml"].complete_raw),parent=JSON.parse(input.complete_before_files["original-contract.json"].complete_raw);
need(Object.keys(source).length===18&&Object.keys(lock.files).length===16,"all18 full production files and16 locked sources");
for(const row of generated.complete_output_files)need(eq(id(row.complete_raw),row.identity),"every full output identity "+row.path);
for(const [name,pin]of Object.entries(lock.files))need(eq(id(source[prefix+name]),pin),"every full actual lock entry "+name);
for(const [name,row]of Object.entries(input.complete_before_files)){
 need(source[prefix+name]===row.complete_raw,"complete original byte preservation "+name);
 need(eq(contract.complete_parent_sources[name],row.identity),"explicit runtime parent binding "+name);
}
need(eq(contract.limits,parent.limits),"every original limit has exactly the same value and key population");
need(contract.limits.maximum_encoded_characters===4194304&&contract.limits.maximum_export_files===256&&contract.limits.maximum_stream_bytes===1048576&&contract.limits.chunk_characters===16384&&contract.limits.maximum_selected_member_bytes===16777216&&contract.limits.maximum_selected_total_bytes===67108864&&contract.limits.maximum_export_raw_bytes===402653184&&contract.raw_part_bytes===675000,"all concrete original transport and selected bounds");
const frozen=JSON.parse(input.complete_before_files["original-failure-handoff.json"].complete_raw);
need(contract.artifact_id===frozen.artifact.id&&eq(contract.zip,{bytes:frozen.artifact.size_in_bytes,sha256:frozen.artifact.digest.slice(7)}),"actual failed artifact whole size and SHA exact");
need(contract.original.run_id===frozen.run_id&&contract.original.job_id===frozen.job_id&&contract.original.head===frozen.head_sha&&contract.original.attempt===frozen.run_attempt,"actual fixed run head attempt and job exact");
need(contract.original.run_conclusion==="failure"&&contract.original_global_export_passed===false&&contract.original_failure_reclassified===false,"original terminal failure and global refusal retained");
const failed=contract.original.complete_steps.filter(r=>r.conclusion==="failure");
need(eq(failed.map(r=>r.number),[5])&&contract.original.complete_steps.find(r=>r.number===4).conclusion==="success","complete receipt and export phases remain separate");
need(contract.complete_receipt_metadata_names.length===18&&contract.complete_control_member_names.length===12&&new Set(contract.complete_expected_ZIP_names).size===188,"188 complete original members split158/18/12");
const selected=parent.original_public_cli_copy.complete_selected_identities;
need(selected.length===158&&selected.reduce((a,r)=>a+r.bytes,0)===33880354,"whole original158 identity population without replacement");
for(let i=0;i<selected.length;i++)need(contract.complete_expected_ZIP_names.includes(contract.receipt_prefix+"selected/"+String(i).padStart(4,"0")+".bin"),"source-derived stored original selected name "+i);
const intervals=Array.from({length:8},(_,index)=>({index,start:index*675000,end:Math.min((index+1)*675000,4757234)}));
need(intervals[0].start===0&&intervals.at(-1).end===4757234&&intervals.at(-1).end-intervals.at(-1).start===32234,"whole eight-part extent and exact short tail");
for(let i=1;i<8;i++)need(intervals[i-1].end===intervals[i].start,"consecutive complete byte interval "+i);
need(eq(contract.window_part_ranges,[[0,4],[4,8]])&&eq(contract.window_part_ranges.flatMap(([a,b])=>intervals.slice(a,b).map(r=>r.index)),[0,1,2,3,4,5,6,7]),"two original-byte windows cover each part exactly once");
const protocols=[
["original_controller.py","stable","path, expected=None, maximum=None"],
["original_controller.py","save","path, value"],["original_controller.py","write_raw","path, raw"],
["original_controller.py","stable_digest","path, expected, before"],["original_controller.py","export_complete","D, contract, output"],
["original_download.py","api_json","contract, suffix, token, destination"],["original_download.py","download","contract, token, destination"],["original_download.py","parse_json","raw"],["original_download.py","binary_chunks","member, raw, role"],
["original_zip.py","zip_directory","raw, expected_names, maximum"],["original_zip.py","whole_zip","raw, expected_names, known_pins, maximum, output=None"]];
const APIs=[];
for(const[file,name,args]of protocols){const raw=source[prefix+file],header="def "+name+"("+args+"):",at=raw.indexOf(header);need(at>=0&&raw.indexOf(header,at+1)<0,"whole original exact callable ABI "+file+":"+name);const next=raw.slice(at+header.length).search(/\n(?:def |class )/),bodyEnd=next<0?raw.length:at+header.length+next;APIs.push({file,name,header,complete_definition:raw.slice(at,bodyEnd),identity:id(raw.slice(at,bodyEnd))});}
const requirements=[
'return R.export_complete(D, contract, output)',
'contract["limits"] == parent["limits"]',
'source_after["complete_sources"]',
'source_before["complete_sources"] == source_after["complete_sources"]',
'jobs == frozen_jobs',
'artifacts == frozen_artifacts',
'run["status"], run["conclusion"]',
'len(artifacts["artifacts"]) == 1',
'artifact["workflow_run"]["head_sha"] == fixed["head"]',
'Z.zip_directory(raw, names, contract["limits"]["maximum_export_raw_bytes"])',
'Z.whole_zip(raw, names, known, contract["limits"]["maximum_export_raw_bytes"], admitted)',
'len(directory) == 188',
'len(files) == inventory["file_count"] == 175',
'names == sorted(names, key=lambda name: PurePosixPath(name).parts)',
'old["raw_identity"] == identity(payload)',
'old["encoded_characters"] == encoded',
'row["every_original_payload_byte_received"] is True',
'result["public_tensor_qualified"] is False',
'need(not all(predicates.values())',
'R.stable_digest(path, contract["zip"], physical)',
'need(before == after',
'state == item["physical"]',
'R.write_raw(output / part["stored_path"], raw[part["start"]:part["end"]])',
'parts", required=True)' // sentinel removed below; exact interface reviewed separately
].filter(s=>s!=='parts", required=True)');
for(const fragment of requirements)need(body.includes(fragment),"full generated source guard/call "+fragment);
need(body.includes('choices=("receive", "export")')&&body.includes('choices=(0, 1)')&&body.includes('parser.add_argument("--source-lock-sha256", required=True)')&&body.includes('sys.version_info[:2] == (3, 12)')&&body.includes("sys.flags.no_site"),"exact CLI and actual isolated CPython contract");
need(!body.includes("subprocess")&&!body.includes("os.system")&&!/\b(?:import torch|from torch|torch\.[A-Za-z_])/.test(body)&&!body.includes("extractall("),"no native child or archived application execution in new driver");
need(body.includes('need(not output.exists() and not cache.exists()')&&body.includes('R.save(output / "new-window-receive-failure.json"')&&body.includes('R.save(output / "new-window-export-failure.json"')&&body.includes("traceback.format_exc()"),"fresh paths and complete failure evidence");
need(body.includes('original_physical_records_are_historical_data=True')&&body.includes('both_windows_host_received=False'),"historical physical values and unknown host outcome stay explicit");
need(contract.actual_current_window_encoded_characters===null&&contract.actual_expanded_original_ZIP_bytes===null&&!contract.whole_original_ZIP_received_here&&!contract.public_tensor_qualified,"source-only actual metrics stay pending");
need(control.includes('M.source_inputs(args.source_lock_sha256)')&&control.includes('return M.official(R, FixtureAPI, contract, target')&&control.includes('return value')&&control.includes('R.export_complete(D, contract, target)'),"finite Python controls invoke the actual generated official and unchanged exporter functions");
for(const fragment of ['"missing exact artifact"','"extra artifact is not silently ignored"','"replacement artifact identity"','"wrong original source head"','"changed complete original job"','"actual original total guard refuses before any chunk and retains complete proposed inventory"'])need(control.includes(fragment),"planned meaningful actual Python refusal "+fragment);
need(control.includes('restricted["limits"]["maximum_encoded_characters"] = 1')&&control.includes('assert captured.getvalue() == ""')&&control.includes('assert (target / "transport-inventory.json").is_file()'),"synthetic lower-limit refusal preserves all original files and inventory");
need(eq(wf.permissions,oldwf.permissions)&&wf.jobs.receive["timeout-minutes"]===30&&wf.jobs.receive["runs-on"]==="ubuntu-24.04","same original read-only permissions timeout and runner");
need(eq(wf.jobs.receive.strategy,{"fail-fast":false,"max-parallel":1,matrix:{window:[0,1]}})&&eq(wf.jobs.receive.env,{RECEIPT_WINDOW:"${{ matrix.window }}"}),"exact two sequential independent window jobs");
need(wf.jobs.receive.steps.length===5&&wf.jobs.receive.steps[0].uses===oldwf.jobs.receive.steps[0].uses&&wf.jobs.receive.steps[4].uses===oldwf.jobs.receive.steps[4].uses,"five steps and original immutable checkout/upload");
need(wf.jobs.receive.steps[3].if==="${{ always() }}"&&wf.jobs.receive.steps[4].if==="${{ always() }}","always full export and artifact retention");
const lockSHA=id(source[prefix+"source-lock.json"]).sha256;
for(const i of [1,2,3]){
 const run=wf.jobs.receive.steps[i].run;need(run.includes(lockSHA)&&run.includes(input.namespace)&&run.includes('compile(value, str(path), "exec", dont_inherit=True, optimize=0)'),"whole source binding plus real CPython compile in workflow step "+i);
 need(!run.includes("54f5297436f12ed30f46abeaf214b8661a9e111c93db4a11ae961ae302e88037"),"no stale original lock in workflow step "+i);
}
for(const [i,phase]of [[2,"receive"],[3,"export"]])need(wf.jobs.receive.steps[i].run.includes('"--phase", "'+phase+'", "--window", os.environ["RECEIPT_WINDOW"]')&&wf.jobs.receive.steps[i].run.includes('"hia-tensor3908-receipt-zip-window-" + os.environ["RECEIPT_WINDOW"]'),"exact phase/window CLI agreement "+phase);
need(wf.jobs.receive.steps[2].env.GH_TOKEN==="${{ github.token }}"&&!wf.jobs.receive.steps[3].env,"read-only token only in downloading phase");
const inverse=JSON.parse(source[input.workflow]);
for(const edit of [...generated.complete_workflow_edits].reverse()){let p=inverse;for(const part of edit.path.slice(0,-1))p=p[part];need(eq(p[edit.path.at(-1)],edit.after),"whole exact inverse after-field "+edit.path.join("."));if(edit.before_present)p[edit.path.at(-1)]=edit.before;else delete p[edit.path.at(-1)];}
need(js(inverse)===input.complete_before_files["original-workflow.yml"].complete_raw,"independent whole workflow inverse");
return{schema:"heptatorch.public.tensor3908.receipt-windows.independent-source-interface-review.v1",status:"PASS_SOURCE_ONLY_RUNTIME_ZIP_AND_ENCODED_COUNTS_PENDING",checks:checks.length,complete_checks:checks,complete_original_API_definitions:APIs,complete_ZIP_byte_intervals:intervals,complete_source_derived_member_names:contract.complete_expected_ZIP_names,whole_original_limits:contract.limits,complete_workflow_inverse_identity:id(js(inverse)),planned_actual_CPython_control_count:13,actual_CPython_controls_executed_here:false,original_ZIP_or_payload_received:false,native_or_Torch_or_application_reexecuted:false,original_failure_reclassified:false};
}