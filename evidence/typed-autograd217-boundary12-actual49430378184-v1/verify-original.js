(i,h) => {
 const need=(v,m)=>{if(!v)throw Error(m)},eq=(a,b,m)=>need(h.canonical(a)===h.canonical(b),m);
 const head="9b628ffb9c41ae378ee9f02dfd72a2310edc16c6",rid=49430378184,jid=152153662596;
 const source="c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26",elf="97fa28c104a41353418fc58435fcba5f630fc156853e0863568caf54889c1349";
 const counts={cases:12,checkpoints:168,fields:9588,frames:168,owners:588,snapshots:564};
 const pin=h.pin(i.log);need(pin.bytes===98095&&pin.sha256==="b4b372f62f2e5a406302ec00078762aeba48e06d6006d93476057eb9992731fe"&&pin.git_blob_sha1==="9a103a8a8e21fb7d08c4f2aca90ab12067f03f40","whole log");
 const run=JSON.parse(i.run.structuredContent.content),jobs=JSON.parse(i.jobs.structuredContent.content),artifacts=i.artifacts.structuredContent.artifacts;
 need(run.id===rid&&run.head_sha===head&&run.run_attempt===1&&run.event==="push"&&run.status==="completed"&&run.conclusion==="success","actual run");
 need(run.path===".github/workflows/typed-autograd217-boundary12.yml","workflow");
 need(jobs.total_count===1&&jobs.jobs.length===1,"one job");const j=jobs.jobs[0];
 need(j.id===jid&&j.run_id===rid&&j.head_sha===head&&j.status==="completed"&&j.conclusion==="success","job");
 const nums=[1,2,3,4,5,6,7,8,9,10,11,12,14,28,29];need(j.steps.length===16,"steps complete");
 for(const n of nums){const a=j.steps.filter(x=>x.number===n);need(a.length===1&&a[0].status==="completed"&&a[0].conclusion==="success","step"+n)}
 need(j.steps.filter(x=>x.number===13&&x.conclusion==="skipped").length===1,"retry skipped");
 const rows=[];for(const [n,line]of i.log.split(/(?<=\n)/).entries()){const m=/^(\d{4}-\d\d-\d\dT[^ ]+Z) (\{.*\})\r?\n?$/.exec(line);if(m)rows.push({line:n+1,raw_line:line,json_text:m[2],v:JSON.parse(m[2])})}
 need(rows.length===53,"53 original JSON records");const one=s=>{const a=rows.filter(x=>x.v.status===s);need(a.length===1,"unique "+s);return a[0].v};
 need(one("PASS_RUNTIME_DISCOVERY_ISOLATION_AND_EXIT_PROPAGATION").cases===3,"isolation");
 const first=one("PASS_ALL40_FROZEN_INPUTS_AND28_PYTHON_AST");eq(first.files,i.expected40,"40 full pins");need(first.Python_modules===28&&first.Torch_executed===false&&first.native_executed===false,"actual28 AST");
 need(Object.keys(i.expected40).length===40&&h.pin(h.canonical(i.expected40)).sha256==="7c55cd17b56f7cdfd53bad71fa63bdba8fe0c01f6cbb22a8beab0837186a5a73","40 independent canonical");
 const root="tools/current_runtime/typed_autograd217_version_layout_v1/";eq(h.pin(i.contract),i.expected40[root+"source-contract.json"],"contract text");
 const contract=JSON.parse(i.contract),derive=one("PASS_SOURCE_DERIVATION_ONLY");eq(derive.files,contract.runtime_files,"15 derived");
 need(Object.keys(derive.files).length===15&&derive.parsed_python.length===12,"15 runtime12 Python");
 for(const [path,p]of Object.entries(derive.files))eq(p,i.expected40[root+path],"derived "+path);
 eq(derive.expected_denominators,contract.expected_denominators,"full denominators");
 eq(derive.expected_denominators.separate12,{cases:12,checkpoints:168,frames:168,owners:588,semantic_fields:9588,semantic_snapshots:564},"separate12");
 need(derive.actual_candidate.sha256===source&&derive.actual_candidate.bytes===6412437&&derive.actual_ELF.sha256===elf&&derive.actual_ELF.bytes===7860224,"derive source/ELF");
 need(derive.actual_cold.run_id===49417399671&&derive.actual_cold.job_id===152108475513&&derive.actual_cold.git_blob_sha1==="ecc2cd0f8367bf30260d611506fbca789d4d9a1a","prior cold");
 need(derive.H_executed===false&&derive.Torch_executed===false&&derive.native_executed===false,"derivation only");
 need(Object.keys(derive.input_ledger).length===21,"21 inputs");
 for(const [path,r]of Object.entries(derive.input_ledger)){const at=path.indexOf(root);need(at>=0,"input path");eq(r.pin,i.expected40[path.slice(at)],"input pin");need(r.physical_metadata.length===7,"metadata shape only")}
 const reference=derive.files["boundary12/actual-reference12.jsonl"];need(reference.bytes===420122&&reference.sha256==="284da2cbc29d2e281c077741d925f9e6156dffdf190fa7b2d85c43d39c3c60eb","frozen official12");
 const cold=one("PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY");
 need(cold.units===37&&cold.tool_processes===38&&cold.source_sha256===source&&cold.source_bytes===6412437&&cold.native_sha256===elf&&cold.native_bytes===7860224&&cold.result_executable_executed===false&&cold.toolchain_bootstrapped===false,"fresh37 cold");
 const cases=rows.filter(x=>x.v.status==="PASS_BOUNDARY_NATIVE_AND_REFERENCE").map(x=>x.v),diags=rows.filter(x=>x.v.case_id!==undefined&&x.v.status===undefined).map(x=>x.v);
 need(cases.length===12&&diags.length===12,"all children/diagnostics");
 for(let k=0;k<12;k++){const expected={case_id:k,dtype:k<6?5:6,layout:["canonical","zero-singleton","positive-singleton"][Math.floor(k%6/2)],view_kind:k%2?"empty":"nonempty"};
 for(const[key,value]of Object.entries(expected)){need(cases[k][key]===value&&diags[k][key]===value,"case"+k+key)}
 need(cases[k].child_exit===0&&cases[k].frames===14&&cases[k].owners===49,"native child");
 need(diags[k].checkpoints===14&&diags[k].frames===14&&diags[k].owners===49&&diags[k].snapshots===47&&diags[k].fields===799&&diags[k].differences===0,"799 fields")}
 need(17*47*12===9588,"fields arithmetic");
 const n=one("PASS_BOUNDARY12_NATIVE_AND_REFERENCE"),p=one("PASS_COMPLETE_BOUNDARY12_REPLAY_AND_REFERENCE");eq(n.counts,counts,"native counts");eq(p.counts,counts,"pure counts");
 need(n.differences===0&&p.native_executed===false&&p.Torch_executed===false,"strict comparison and pure");
 const reports=rows.filter(x=>x.v.path&&x.v.present===true).map(x=>x.v);
 need(reports.length===3,"three report diagnostics");
 const pr=reports.find(x=>x.path==="replay12/report.json"),nr=reports.find(x=>x.path==="native12/report.json");
 need(nr.bytes===4670294&&nr.sha256==="f79937f47cbee9499c638d7b1f199ae8dc210f6015aafcabb138f7d114362b94","native report");
 need(pr.bytes===3622&&pr.sha256==="d9800d303266ed8e7fe28a57cf411a9effeac03ea4742e53b8885f30e4c5d1fc"&&pr.actual.all_input_bodies_and_physical_metadata_rechecked===true,"full pure report");
 for(const r of[nr,pr]){eq(r.actual.counts,counts,"report counts");need(r.actual.source_sha256===source&&r.actual.native_sha256===elf,"report candidate")}
 const post=one("PASS_ALL117_ARTIFACTS40_INPUTS15_DERIVED_FILES_AFTER_EXECUTION");need(post.artifacts===117&&post.derived_files===15&&post.original_source_files===40&&post.native_sha256===elf&&post.original4_executed===false&&post.Torch_executed===false,"post117/40/15");
 const ids=rows.filter(x=>x.v.schema==="heptatorch.boundary12.workflow-identity-and-outcomes.v1");need(ids.length===1,"workflow result");const id=ids[0].v;
 need(id.commit===head&&id.run_id===rid&&id.run_attempt===1&&id.candidate_source_sha256===source&&id.required_native_sha256===elf&&id.original4_not_invoked===true&&id.new_Torch_reference_not_invoked===true,"identity and scope");
 eq(id.outcomes,{after:"success",cold:"success",derive:"success",native12:"success",replay12:"success",source:"success"},"all outcomes");
 need(id.frozen_official_reference.sha256===reference.sha256&&id.frozen_official_reference.original_log_git==="478ad35449b21ba99ed4049e970e0960b383d0b8","official original log");
 const archive=one("EVIDENCE_ARCHIVED");need(archive.members===695&&archive.missing_inputs.length===0,"full archive");
 need(artifacts.length===1,"one artifact");const a=artifacts[0];
 need(a.id===16829720100&&a.size_in_bytes===21786954&&a.digest==="sha256:0f4fb093b9a7b940eeda717d924b294d638368c7a1183bbefc30f438a9c8d686"&&a.workflow_run.id===rid&&a.workflow_run.head_sha===head&&!a.expired,"artifact API");
 for(const text of["Uploaded bytes 21786954","SHA256 digest of uploaded artifact zip is "+a.digest.slice(7),"Artifact ID 16829720100"])need(i.log.includes(text),"upload original line");
 return {schema:"heptatorch.corrected-boundary12-original-log-api-verification.v1",status:"PASS",run_id:rid,job_id:jid,head,original_log:pin,actual_JSON_rows:53,counts,strict_differences:0,actual_AST:28,source_sha256:source,native_sha256:elf,native_bytes:7860224,fresh_objects:37,tool_processes:38,post_artifacts:117,original_inputs:40,derived_files:15,reports:reports.map(x=>({path:x.path,bytes:x.bytes,sha256:x.sha256})),artifact:{id:a.id,bytes:a.size_in_bytes,digest:a.digest},archive,scope:{original4_executed:false,new_Torch_reference_executed:false,ZIP_independently_downloaded:false,native_raw_bodies_independently_retrieved:false,physical_ns_authority:"original raw log JSON text, never the parsed JavaScript numbers"},old_failed_run_preserved:49428975748,no_H_rerun_dispatch_or_ref:true};
}