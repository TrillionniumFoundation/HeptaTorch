function reviewCompleteLinkFailureRelay(files, inputs, originalWorkflowRaw, identity) {
  const checks=[];
  function need(ok,label,details=null){if(!ok)throw Error("fixed link-failure source review: "+label);checks.push({label,...details===null?{}:{details}});}
  function same(a,b,label){need(JSON.stringify(a)===JSON.stringify(b),label);}
  function sorted(v){return JSON.stringify(v,Object.keys(v).sort());}
  function json(raw){return JSON.parse(raw);}
  function defs(raw){const found=[...raw.matchAll(/^(?:def|class) ([A-Za-z_]\w*)[(:]/gm)],out={};for(let i=0;i<found.length;i++){const x=found[i];let end=i+1<found.length?found[i+1].index:raw.length;const guard=raw.indexOf('\nif __name__',x.index);if(guard>=0&&guard<end)end=guard;need(!out[x[1]],"unique complete Python source definition "+x[1]);out[x[1]]=raw.slice(x.index,end).trimEnd()+"\n";}return out;}
  function inverse(t,label){let s=t.complete_original;const l=t.ledger; same(identity(s),l.original,label+" whole original");for(const e of l.edits){need(s.split(e.before).length===2&&s.indexOf(e.before)===e.at,label+" whole forward context");same(identity(s),e.original,label+" whole before");s=s.slice(0,e.at)+e.after+s.slice(e.at+e.before.length);same(identity(s),e.current,label+" whole after");}need(s===t.current,label+" complete target");same(identity(s),l.current,label+" whole final");let g=s,p=s;for(const e of [...l.edits].reverse()){need(g.split(e.after).length===2&&p.slice(e.at,e.at+e.after.length)===e.after,label+" inverse contexts");g=g.replace(e.after,e.before);p=p.slice(0,e.at)+e.before+p.slice(e.at+e.after.length);}need(g===p&&p===t.complete_original,label+" full independent global and coordinate inverse");return s;}
  const NS="tools/current3424_link_failure_relay_v1",WF=".github/workflows/hia-current3424-link-failure-relay.yml";
  const expectedNames=["receive.py","archive_reader.py","elf_readback.py","original_inspect_stack.py","source-contract.json","actual-failure.json","source-construction.json","README.md","source-lock.json"].map(n=>NS+"/"+n).concat(WF);
  same(Object.keys(files).sort(),expectedNames.sort(),"entire ten-file production population");
  const C=json(files[NS+"/source-contract.json"]),L=json(files[NS+"/source-lock.json"]),G=json(files[NS+"/source-construction.json"]),A=json(files[NS+"/actual-failure.json"]),W=json(files[WF]),oldW=json(originalWorkflowRaw);
  need(C.run_id===50328845936&&C.job_id===155250850243&&C.run_head==="cbf60a2142ccf4df53cd70bb7b18c9e419b4ffa0"&&C.artifact_id===17251502116,"sole exact actual failed run/job/head/artifact");
  same(C.zip,{bytes:84722306,sha256:"bcfb26d83595c4b4dc31286d0c6c4a6f4b920ba3eafcf3e031d53df1703c15bd"},"entire actual original ZIP pin");
  same(C.gzip,{bytes:85428729,sha256:"7de6a3d097c0d46d9078fe67630546eb1f2b5ec0c6acbda5173697b064bb4c0d"},"entire gzip pin from complete actual log");
  for(const k of ["run_id","job_id","run_head","artifact_id","zip","gzip"])same(C[k],A[k],"actual metadata "+k);
  need(Object.keys(inputs).length===11,"eleven complete fixed input files");
  const all={...inputs,...files},lockExpected=Object.keys(all).filter(n=>n!==WF&&n!==NS+"/source-lock.json").sort();
  same(Object.keys(L.files).sort(),lockExpected,"source lock covers every complete source and data input");
  for(const n of lockExpected)same(identity(all[n]),L.files[n],"full input identity "+n);
  const P="tools/current_f32_small_reduce_failure_recovery_v1/receive.py",R="tools/explicit2492_short32_failure_recovery_v1/recover.py";
  same(identity(inputs[P]),{bytes:70540,sha256:"090ecf3932305631fe95d73bca71017f346aa1581ec49e4222669c2f1f4ac0ab"},"unchanged entire original ZIP module");
  same(identity(inputs[R]),{bytes:51045,sha256:"b09997b4bba469271263d1ab217cccfb92dfca400046c16da80d1196beafa507"},"unchanged entire original transport module");
  const originalDefs=defs(inputs[P]),currentDefs=defs(files[NS+"/receive.py"]);
  same(Object.keys(G.copied_original_definitions).sort(),["identity","need","read_stable"],"exact copied helper population");
  for(const n of ["need","identity","read_stable"]){need(G.copied_original_definitions[n].complete_source===originalDefs[n]&&currentDefs[n]===originalDefs[n],"whole unchanged helper "+n);}
  need(files[NS+"/receive.py"]===G.complete_header+G.complete_bootstrap_order.map(r=>r.complete_source+"\n").join("")+G.complete_new_literal,"entire receiver literal construction");
  for(const n of ["archive_reader.py","elf_readback.py","original_inspect_stack.py"])need(files[NS+"/"+n]===G.complete_other_modules[n],"whole explicit new module "+n);
  need(inverse(G.ELF_diagnostic_preservation_transaction,"ELF diagnostic-preservation delta")===files[NS+"/elf_readback.py"],"whole final ELF diagnostic module");
  same(identity(files[NS+"/original_inspect_stack.py"]),{bytes:4962,sha256:"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},"entire fixed original inspector, no helper modifications");
  const originalContract=json(inputs[C.original_contract_path]),plan=json(inputs[C.original_plan_path]),build=json(inputs[C.original_build_path]),lb=json(inputs[C.original_linker_build_path]),recovery=json(inputs[C.linker_source_recovery_path]);
  same(C.limits,json(inputs[C.original_relay_contract_path]).limits,"all eight original receipt limits retained");
  need(C.limits.maximum_encoded_characters===16777216&&C.limits.maximum_member_bytes===16777216&&C.limits.maximum_total_export_bytes===100663296&&C.limits.chunk_characters===16384,"original global16MiB/member16MiB/raw96MiB/16KiB bounds");
  const sourcePins={};for(const [root,key]of [[C.original_workspace+"/.toolchain/public32-fixed-base/","base_inputs"],[C.original_workspace+"/"+C.original_namespace+"/","local_inputs"],[C.original_workspace+"/","repository_inputs"]])for(const [n,p]of Object.entries(originalContract[key])){need(!sourcePins[root+n],"unique original fixed source record "+n);sourcePins[root+n]=p;}
  sourcePins[C.original_workspace+"/"+C.original_namespace+"/contract.json"]=identity(inputs[C.original_contract_path]);
  same(sourcePins,C.original_source_pins,"all248 original input records independently derived from full original contract");
  need(Object.keys(sourcePins).length===248,"exact original248 source-record population");
  same(plan.source,C.source,"whole exact original a0eb source identity");
  need(plan.units_planned===62&&plan.unit_roster.length===62&&build.units.length===62&&build.processes.length===63,"all62 original units and63 actual children");
  same(C.unit_sources,plan.unit_roster.map(u=>({name:u.name,source:u.source})),"every exact original unit source identity");
  const req=["run.json","cold/result.json","custody/result.json","cold/a/native/build.json","cold/a/native/link.request.bin","cold/a/native/link.stdout","cold/a/native/link.stderr","cold/a/native/manifest.json","cold/a/native/complete-native-argument-derivation.json","cold/a/native/complete-recorded-image16-builder.py","linker16/build.json","linker16/linker.hepta","linker16/source-admission.json","linker16/generator-session-linker-image16",...plan.unit_roster.map(u=>"cold/a/native/"+u.name+".hepta")];
  same(C.required_members,req,"entire independently derived76 original files including every unit source");
  need(C.selected_original_file_count===76&&new Set(req).size===76,"complete selected population unique");
  for(const u of plan.unit_roster)same(C.known_original_pins["cold/a/native/"+u.name+".hepta"],u.source,"independent actual HIA unit pin "+u.name);
  same(C.known_original_pins["cold/a/native/build.json"],identity(inputs[C.original_build_path]),"whole previously received build bytes");
  same(C.known_original_pins["linker16/build.json"],identity(inputs[C.original_linker_build_path]),"whole previously received linker build bytes");
  same(C.known_original_pins["cold/a/native/manifest.json"],plan.manifest_identity,"whole original manifest pin");
  const link=build.processes.at(-1);same(C.known_original_pins["cold/a/native/link.request.bin"],{bytes:link.input_bytes,sha256:link.input_sha256},"actual complete recorded request pin");
  same(C.known_original_pins["linker16/generator-session-linker-image16"],link.tool_identity,"complete actual rebuilt binary pin");
  for(const n of ["cold/a/native/link.stdout","cold/a/native/link.stderr"])same(C.known_original_pins[n],identity(""),"original empty actual "+n);
  need(Object.keys(C.known_original_pins).length===75&&!C.known_original_pins["linker16/source-admission.json"],"seventy-five independent raw pins; one original receipt resolved only from fixed ZIP");
  same(C.known_original_pins["linker16/linker.hepta"],recovery.derived,"complete actual numerical linker source pin");
  need(identity(inverse(recovery.complete_source_derivation,"entire original image16 linker derivation")).sha256===recovery.derived.sha256,"whole derived linker original bytes");
  need(recovery.original_relocation_cap===32768&&C.scope.original_linker_capacity_unchanged===32768,"unchanged original relocation cap, no raised budget");
  const log=inputs[C.original_log_path],facts=log.split(/\r?\n/).filter(l=>l.includes('"PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"')).map(l=>json(l.slice(l.indexOf("{"))));
  same(facts,[C.original_archive_log_receipt],"complete actual log directly binds gzip and2628 census");
  need(C.complete_original_file_count===2628&&C.original_archive_log_receipt.complete_files===2628,"exact original entire TAR census");
  const official=Object.fromEntries(Object.entries(A.complete_official_records).map(([k,r])=>{same(identity(r.complete_raw),r.identity,"whole frozen original official "+k);return[k,json(r.complete_raw)]}));
  const run=official.run,job=official.jobs.jobs[0],artifact=official.artifacts.artifacts[0];
  need(run.id===C.run_id&&run.head_sha===C.run_head&&run.conclusion==="failure"&&run.status==="completed"&&run.workflow_id===C.workflow_id&&run.path===C.original_workflow&&run.head_branch===C.branch,"whole original failed run binding");
  need(job.id===C.job_id&&job.run_id===C.run_id&&job.conclusion==="failure"&&job.status==="completed"&&official.jobs.total_count===1,"whole original failed job binding");
  same(job.steps.map(s=>({number:s.number,name:s.name,status:s.status,conclusion:s.conclusion})),C.expected_steps,"all18 original official step fields");
  same(C.expected_steps.map(s=>s.number),[1,2,3,4,5,6,7,8,9,10,11,12,13,14,26,27,28,29],"all exact noncontiguous step numbers");
  need(C.expected_steps.filter(s=>s.conclusion==="failure").length===1&&C.expected_steps[9].conclusion==="failure","only actual original link/build failure");
  need(artifact.id===C.artifact_id&&artifact.size_in_bytes===C.zip.bytes&&artifact.digest==="sha256:"+C.zip.sha256&&artifact.expired===false&&official.artifacts.total_count===1,"one exact entire original artifact");
  const proofPaths=["complete-ZIP-readback.json","complete-TAR-readback.json","complete-official-custody.json","complete-original-report-bindings.json","complete-original-ELF-summary.json","source-admission/source-proof.json",...["before","after"].flatMap(m=>["run","jobs","artifacts"].map(k=>"official/"+m+"/"+k+".json"))];
  same(C.complete_receiving_proof_paths,proofPaths,"all twelve complete receiver proofs");
  same(C.complete_ELF_report_paths,plan.unit_roster.map((u,i)=>"ELF/"+String(i).padStart(2,"0")+"-"+u.name+".json"),"sixty-two independently enumerated complete ELF reports");
  need(C.complete_stream_count===76+1+62+12+1&&C.complete_stream_count===152,"complete152 stream population");
  same(W.permissions,oldW.permissions,"all original read-only permissions");
  need(W.jobs.relay["timeout-minutes"]===oldW.jobs.relay["timeout-minutes"]&&W.jobs.relay["timeout-minutes"]===30,"original30-minute receiver budget");
  same(W.jobs.relay.steps.map(s=>s.id||null),oldW.jobs.relay.steps.map(s=>s.id||null),"all original evidence/receipt/retry step identities");
  same(W.on.push.branches,oldW.on.push.branches,"existing push branches");
  same(W.on.push.paths,[WF,NS+"/**"],"isolated new receiver trigger paths");
  same(W.jobs.relay.steps[0].uses,oldW.jobs.relay.steps[0].uses,"whole original pinned checkout action");
  need(W.jobs.relay.steps[0].with["persist-credentials"]===false&&W.jobs.relay.steps[0].with["sparse-checkout-cone-mode"]===false,"original sparse read-only checkout settings");
  same(W.jobs.relay.steps[0].with["sparse-checkout"].split("\n"),[NS,WF,...Object.keys(inputs)],"entire original source input checkout closure");
  const check=W.jobs.relay.steps[1].run,start=check.indexOf("pins = ")+7,end=check.indexOf("\nroot=Path.cwd()",start),pins=json(check.slice(start,end));
  const expectedPins=Object.fromEntries(Object.entries({...inputs,...files}).filter(([n])=>n!==WF).sort(([a],[b])=>a.localeCompare(b)).map(([n,r])=>[n,identity(r)]));
  same(pins,expectedPins,"all twenty whole workflow input pins");
  const lockPin=identity(files[NS+"/source-lock.json"]).sha256;
  need(check.includes("--source-lock-sha256 "+lockPin+" --check-only")&&W.jobs.relay.steps[2].run.includes("--source-lock-sha256 "+lockPin+" --output"),"both current CLI calls bind the entire same source lock");
  same(W.jobs.relay.steps[2].env,oldW.jobs.relay.steps[2].env,"original official token scope only on receipt");
  for(const i of [3,4]){same(W.jobs.relay.steps[i].uses,oldW.jobs.relay.steps[i].uses,"original immutable upload action "+i);same(W.jobs.relay.steps[i].if,oldW.jobs.relay.steps[i].if,"original unconditional upload/retry condition "+i);for(const k of ["include-hidden-files","if-no-files-found","retention-days","compression-level"])same(W.jobs.relay.steps[i].with[k],oldW.jobs.relay.steps[i].with[k],"original upload policy "+i+" "+k);}
  const final=W.jobs.relay.steps[5].run;need(final.includes(JSON.stringify(identity(files[NS+"/source-contract.json"])))&&final.includes('assert 0<artifact["size_in_bytes"]<=2<<30'),"whole finalizer contract identity and original2GiB bound");
  for(const n of ["receive.py","archive_reader.py","elf_readback.py","original_inspect_stack.py"])need(!/\bsubprocess\b|\bos\.system\s*\(|\bos\.exec\w*\s*\(/.test(files[NS+"/"+n]),"no native subprocess in "+n);
  const receive=files[NS+"/receive.py"],archive=files[NS+"/archive_reader.py"],elf=files[NS+"/elf_readback.py"];
  need(receive.includes('P.whole_zip(zip_raw, contract["zip_members"]')&&receive.includes('A.materialize_and_receive(P, archive,')&&receive.includes('E.inspect_request(request, build, plan, source_read, inspector)'),"all three complete reader interfaces explicitly connected");
  need(receive.includes('records = R.binary_chunks(row["member"], row["raw"], row["role"])')&&receive.indexOf('require(encoded <= contract["limits"]["maximum_encoded_characters"]')<receive.indexOf('for record in chunks:\n        emit(record)'),"unchanged12-field codec and global capacity checked before first payload");
  need(archive.includes("MAXIMUM_TAR_BYTES = 8589934592")&&inputs[R].includes('<= 8 << 30'),"original complete raw TAR maximum retained");
  need(archive.includes("decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail")&&archive.includes('stream.read(1) == b""')&&archive.includes("actual_header == expected_header"),"complete gzip, every header, padding and physical EOF gates present");
  need(elf.includes("first_native_linker_refusal_proven=False")&&elf.includes("original_linker_machine_instruction_decoder_replayed=False")&&elf.includes('status="OBSERVED_ORIGINAL_OBJECT_READER_REFUSAL"')&&elf.includes("complete_object_hex=raw.hex()"),"actual reader refusal retained with full original bytes and no first-cause claim");
  need(receive.includes('zip_controls = P.receiver_controls() if controls else None')&&receive.includes('archive_controls = A.controls() if controls else None'),"finite controls run once in check-only source admission");
  return {schema:"heptatorch.current3424.link-failure-relay.complete-hosted-source-review.v1",status:"PASS_COMPLETE_SOURCE_CONSTRUCTION_AND_FIXED_BINDINGS_ONLY",checks,complete_checks:checks.length,complete_production_file_identities:Object.fromEntries(Object.entries(files).map(([n,r])=>[n,identity(r)])),complete_fixed_input_identities:Object.fromEntries(Object.entries(inputs).map(([n,r])=>[n,identity(r)])),original_run:C.run_id,original_job:C.job_id,original_artifact:C.artifact_id,expected_original_files:2628,selected_original_files:76,planned_streams:152,original_relocation_cap:32768,Python_executed:false,finite_Python_controls_executed:false,original_ZIP_received:false,actual_ELF_received:false,first_native_linker_refusal_proven:false,native_executed:false,compiler_executed:false,Torch_executed:false,qualification:"HOLD"};
}
