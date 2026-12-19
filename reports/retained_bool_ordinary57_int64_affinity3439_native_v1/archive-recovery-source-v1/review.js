function reviewRetainedInt643439NativeArchiveRecovery(subject,basis,U){
 const identity=typeof U==="function"?U:U.identity,rows=[];
 function need(ok,label,detail){if(!ok)throw Error(label);rows.push({label,detail:detail===undefined?true:detail});}
 function canon(v){if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";if(v&&typeof v==="object")return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";return JSON.stringify(v);}
 const eq=(a,b)=>canon(a)===canon(b);
 const ev=s=>new Function("return ("+s+");")();
 const prod=subject.complete_production,ns=prod.namespace,files=prod.files;
 const base=ev(subject.complete_base_builder)(basis,subject.complete_original,identity);
 const generated=ev(subject.complete_assembly_program)(base,subject.complete_original,subject.complete_receiver,prod.contract.original_selected_members,identity);
 const workflow=ev(subject.complete_workflow_program)(generated,basis,identity);
 generated.files[workflow.workflow_path]=workflow.source;
 need(Object.keys(files).length===17&&eq(Object.keys(generated.files).sort(),Object.keys(files).sort()),"all17 complete production files");
 for(const [p,raw]of Object.entries(files))need(generated.files[p]===raw,"complete generated source byte equality "+p,identity(raw));
 need(eq(prod.complete_workflow_pins,workflow.complete_workflow_pins)&&eq(prod.workflow_derivation,workflow.derivation),"whole workflow generation and all exact14 structural edits");
 need(eq(prod.contract,generated.contract)&&eq(prod.source_lock,generated.source_lock)&&eq(prod.source_lock_identity,generated.source_lock_identity),"whole contract and source-lock no circular identity");
 for(const [p,pin]of Object.entries(prod.source_lock.files))need(eq(identity(files[p]),pin),"complete local source-lock identity "+p);
 const P=basis.complete_files["tools/affinity3434_application_reports_gate_v1/original_zip_receiver.py"];
 const R=basis.complete_files["tools/affinity3434_application_reports_gate_v1/original_download_codec.py"];
 need(files[ns+"/original_zip_receiver.py"]===P&&files[ns+"/original_download_codec.py"]===R,"two complete original ZIP/HTTP/zlib modules unchanged");
 need(base.derivation.edits.length===2&&base.derivation.edits[0].count===2&&base.derivation.edits[1].count===1&&base.derivation.only_schema_literals_changed===true,"archive reader only two exact schema-literal transactions");
 let stage=base.derivation.complete_original_source;
 for(const e of base.derivation.edits){
  need(eq(identity(stage),e.input)&&stage.split(e.before).length-1===e.count,"whole archive edit input");
  const next=stage.split(e.before).join(e.after);need(eq(identity(next),e.output)&&next.split(e.after).join(e.before)===stage,"whole archive forward/global inverse");
  let coordinate=next;for(const pos of e.positions.slice().reverse()){need(coordinate.slice(pos.after_byte_offset,pos.after_byte_offset+e.after.length)===e.after,"whole archive coordinate interval");coordinate=coordinate.slice(0,pos.after_byte_offset)+e.before+coordinate.slice(pos.after_byte_offset+e.after.length);}need(coordinate===stage,"whole archive coordinate inverse");stage=next;
 }
 need(stage===files[ns+"/archive_reader.py"],"complete derived archive reader equality");
 function definitions(raw){const positions=[...raw.matchAll(/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)/gm)].map(m=>({name:m[1],at:m.index}));const map={};for(let i=0;i<positions.length;i++){const x=positions[i],end=positions[i+1]?.at??raw.indexOf('if __name__ == "__main__":',x.at);let body=raw.slice(x.at,end<0?raw.length:end);body=body.trimEnd()+"\n";need(!map[x.name],"unique complete Python declaration "+x.name);map[x.name]=body;}return map;}
 const current=definitions(files[ns+"/receive.py"]),op=definitions(P);
 for(const name of ["need","identity","read_stable"])need(current[name]===op[name],"complete original bootstrap function preserved "+name,identity(current[name]));
 need(current.original_member_names===base.selector.trimEnd()+"\n","entire original72-name selector prefix plus return");
 const before=base.original_selector,after=base.selector;
 need(before.replace("def emit(root):","def original_member_names():")+"    return names\n\n"===after,"selection has only declaration replacement and return append");
 const origGate=JSON.parse(subject.complete_original.contract),origWF=JSON.parse(subject.complete_original.workflow);
 need(origGate.candidate.bytes===11299969&&origGate.candidate.sha256==="9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51"&&origGate.functions===3439&&origGate.units===62&&origGate.expected_application_compiler_linker_children===126,"entire original native contract target and exact original build population");
 need(Object.keys(origGate.base_inputs).length===215&&Object.keys(origGate.local_inputs).length===12&&Object.keys(origGate.repository_inputs).length===99,"complete original327 input record mapping");
 need(origWF.jobs.native.steps[1].with.path===prod.contract.original_base_relative_path,"original base root inferred from full workflow checkout");
 need(eq(origGate.local_inputs["archive.py"],identity(subject.complete_original.archive))&&eq(origGate.local_inputs["common.py"],identity(subject.complete_original.common)),"original writer and physical custody sources bound by native contract");
 const names=prod.contract.original_selected_members;
 need(names.length===72&&new Set(names).size===72&&prod.contract.required_original_members.every(n=>names.includes(n)),"whole72 selection and13 indispensable original reports");
 const c=prod.contract;
 need(c.run_id===50430604148&&c.job_id===155602844386&&c.workflow_id===459959619&&c.artifact_id===17290490473&&c.run_head==="7b105ca0e37a90bafe07d4a4aff632b30b747455"&&c.run_attempt===1,"exact terminal original tuple");
 const run=JSON.parse(subject.complete_original.run),jobs=JSON.parse(subject.complete_original.jobs),artifacts=JSON.parse(subject.complete_original.artifacts);
 need(run.id===c.run_id&&run.head_sha===c.run_head&&run.conclusion==="failure"&&run.status==="completed"&&run.path===c.original_workflow,"whole official failed run");
 need(jobs.total_count===1&&jobs.jobs[0].id===c.job_id&&eq(jobs.jobs[0].steps,c.complete_original_steps)&&jobs.jobs[0].conclusion==="failure","whole official failed job and all18 records");
 need(artifacts.total_count===1&&eq(artifacts.artifacts,[c.complete_fixed_artifact])&&c.complete_fixed_artifact.size_in_bytes===c.zip.bytes&&c.complete_fixed_artifact.digest==="sha256:"+c.zip.sha256,"whole fixed165782401B ZIP metadata identity");
 const steps=jobs.jobs[0].steps;need(steps.find(s=>s.number===10).conclusion==="success"&&steps.find(s=>s.number===12).conclusion==="failure"&&steps.find(s=>s.number===13).conclusion==="success","original build metadata and export failure preserved");
 need(eq(c.complete_original_steps.filter(x=>x.number<=14).map(x=>x.name),["Set up job",...origWF.jobs.native.steps.map(x=>x.name)]),"all original core workflow names and order");
 need(c.exact_first_blocked_member==="run.json"&&c.first_blocked_member_basis.includes("Inference")&&c.actual_artifact_received_during_authoring===false,"source inference never substituted for actual original member bytes");
 need(c.limits.maximum_original_stream_bytes===1048576&&c.limits.maximum_encoded_characters===4194304&&c.limits.chunk_characters===16384&&c.limits.maximum_part_bytes===900000,"unchanged original transport caps with smaller complete ranges");
 for(const [k,v]of Object.entries({maximum_outer_member_bytes:536870912,maximum_manifest_bytes:16777216,maximum_original_file_count:32768,maximum_tar_bytes:8589934592,maximum_selected_file_count:128,maximum_member_bytes:16777216,maximum_selected_original_bytes:67108864,maximum_total_export_bytes:100663296,maximum_new_proof_bytes:16777216}))need(c.limits[k]===v,"unchanged archive recovery budget "+k);
 const receive=files[ns+"/receive.py"];
 for(const [label,text]of [
  ["whole original selector",base.selector],
  ["full ZIP validation",'P.whole_zip(zip_raw, contract["zip_members"], {}'],
  ["complete gzip/TAR","proof = A.materialize_and_receive(P, archive,"],
  ["whole original source records","binding = bind_original_inputs(archive, contract, gate, gate_raw)"],
  ["entire official before/after","require(before == after and before_observed == after_observed,"],
  ["full UTF8 without normalization",'raw.decode("utf-8").encode("utf-8") == raw'],
  ["explicit empty file",'yield 0, 0, b""'],
  ["UTF8 boundary",'while end < len(raw) and raw[end] & 192 == 128:'],
  ["whole coverage/hash",'cursor == len(raw) and digest.hexdigest() == identity(raw)["sha256"]'],
  ["4MiB preflight before output",'all_encoded <= contract["limits"]["maximum_encoded_characters"]'],
  ["full immutable original file re-read",'read_stable(output / record["path"], record["identity"]) == (raw, physical)'],
  ["failure preserved",'traceback.format_exc().encode("utf-8")']])need(receive.includes(text),"complete required actual source mechanism "+label);
 need(receive.indexOf('all_encoded <= contract["limits"]["maximum_encoded_characters"]')<receive.indexOf("    for row in initial:\n        emit(row)"),"complete export cap checked before any range chunks");
 const wf=JSON.parse(files[prod.workflow_path]),old=JSON.parse(basis.complete_files[".github/workflows/hia-affinity3434-gate-report-receipt.yml"]);
 need(wf.jobs.receive.steps.length===5&&wf.jobs.receive["timeout-minutes"]===30&&wf.jobs.receive["runs-on"]==="ubuntu-24.04"&&!wf.jobs.receive.env&&eq(wf.permissions,{contents:"read",actions:"read"}),"five read-only stages, original worker/time limits and no runner.temp in job.env");
 for(const i of [0,3])need(wf.jobs.receive.steps[i].uses===old.jobs.receive.steps[i].uses,"unchanged full action commit "+i);
 const command=wf.jobs.receive.steps[1].run,a=command.indexOf("pins="),b=command.indexOf("\nroot=Path.cwd()",a),actualPins=JSON.parse(command.slice(a+5,b));
 need(eq(actualPins,prod.complete_workflow_pins),"full actual Python preflight pin dictionary");
 for(const [path,p]of Object.entries(actualPins))need(eq(identity(files[path]),p),"complete workflow input pin "+path);
 for(const i of [1,2])need(wf.jobs.receive.steps[i].run.includes(prod.source_lock_identity.sha256),"actual source-lock CLI "+i);
 need(wf.jobs.receive.steps[2].run.includes(ns+"/receive.py")&&!wf.jobs.receive.steps.some(s=>(s.run||"").includes("--phase cold")),"no original rebuild/application invocation");
 need(wf.jobs.receive.steps[3].if==="always()"&&wf.jobs.receive.steps[4].if==="always()"&&wf.jobs.receive.steps[3].with.path==="$"+"{{ runner.temp }}/retained-int64-3439-native-recovery","complete independent failure artifact preserved");
 const strict=subject.complete_host_original_strict152,at=strict.indexOf("function binaryPopulation("),end=strict.indexOf("function u64(",at),population=strict.slice(at,end);
 need(population===subject.complete_original_binary_population&&subject.complete_host_program.includes(population),"entire original strict12-field population function unchanged",identity(population));
 for(const [label,p]of Object.entries(subject.complete_host_dependency_pins))need(eq(identity(subject.complete_host_dependencies[label]),p),"whole original host codec dependency "+label);
 const host=ev(subject.complete_host_program)(identity);
 const prepared=host.prepare({sources:files,dependencies:subject.complete_host_dependencies}).report;
 need(eq(prepared,subject.complete_expected_host_preparation),"actual full host preparation matches entire frozen report");
 for(const [label,text]of [
  ["unique explicit empty range",'file.identity.bytes===0?file.part_count===1&&part.start===0&&part.end===0'],
  ["global strict population","binaryPopulation(rows,streams,4194304)"],
  ["whole file incremental SHA","eq(hash.finish(),file.identity)"],
  ["ordered part persistence","whole_readback===true"],
  ["full original selected pin",'indexed.byName.get(file.path.slice(9)).identity'],
  ["full manifest/custody","originalMetadata(s,before);originalMetadata(s,after)"],
  ["no physical provenance forgery","extracted_files_claimed_as_original_physical_files===false"],
  ["no native qualification inference","original_native_report_semantics_recomputed:false"],
  ["host does not claim original ZIP","host_original_ZIP_bytes_received:false"]])need(subject.complete_host_program.includes(text),"complete host range/archive scope "+label);
 const v=subject.complete_receiver_final_edit;
 need(v.complete_current===receive&&eq(identity(v.complete_original),v.input)&&eq(identity(v.complete_current),v.output),"complete final receiver amendment identities");
 let x=v.complete_original;for(const e of v.edits){need(x.slice(e.at,e.at+e.before.length)===e.before&&x.split(e.before).length===2,"whole final edit context");x=x.replace(e.before,e.after);}need(x===v.complete_current,"complete final forward");
 for(const e of v.edits.slice().reverse()){need(x.slice(e.at,e.at+e.after.length)===e.after&&x.replace(e.after,e.before)===v.complete_original,"whole final coordinate/global inverse");x=x.slice(0,e.at)+e.before+x.slice(e.at+e.after.length);}need(x===v.complete_original,"whole final original restored");
 const h=subject.complete_host_final_edit;
 need(h.complete_current===subject.complete_host_program&&eq(identity(h.complete_original),h.input)&&eq(identity(h.complete_current),h.output),"complete final host pins-freeze identities");
 let hv=h.complete_original;for(const e of h.edits){need(hv.slice(e.at,e.at+e.before.length)===e.before&&hv.split(e.before).length===2,"exact whole host edit context");hv=hv.replace(e.before,e.after);}need(hv===h.complete_current,"whole host forward");
 for(const e of h.edits.slice().reverse()){need(hv.slice(e.at,e.at+e.after.length)===e.after&&hv.replace(e.after,e.before)===h.complete_original,"whole host coordinate/global inverse");hv=hv.slice(0,e.at)+e.before+hv.slice(e.at+e.after.length);}need(hv===h.complete_original,"complete host old source restored");
 return {schema:"heptatorch.retained-int64-3439.native-archive-recovery.complete-source-review.v1",status:"PASS_COMPLETE_NATIVEINT643439_RECOVERY_SOURCE_AND_HOST_PREPARATION_ONLY",checks:rows.length,complete_checks:rows,production_file_count:17,production_complete_bytes:Object.values(files).reduce((n,r)=>n+identity(r).bytes,0),complete_production_identities:Object.fromEntries(Object.entries(files).map(([p,r])=>[p,identity(r)])),original_selected_name_count:72,original_required_member_count:13,original_bound_input_count:327,complete_host_preparation:prepared,Python_receiver_executed:false,original_archive_bytes_received:false,new_controls_executed:false,host_actual_receive_called:false,compiler_executed:false,native_executed:false,Torch_executed:false,original_failure_reclassified:false,runtime_qualified:false,qualification:"HOLD"};
}