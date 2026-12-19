function reviewAdam16ArchiveBinding(input,generatorRaw,derived,diagnosis,U){
 const checks=[],need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok)throw Error("Adam16 archive exact-binding source review: "+label);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pinEq=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const original=input.complete_original_sources,ns="tests/main3777_adam_order_public16_v1",wfPath=".github/workflows/hia-main3777-adam-order-native16.yml";
 need(input.fixed_run===50492067279&&input.fixed_job===155796647099&&input.fixed_head==="b8019f2040c0902b457d20ef266fa64ae16a77cf"&&input.fixed_attempt===1,"one fixed original failed production tuple");
 const expectedOriginal={
  "archive.py":[5489,"7c72b76ec86a3620d636e981b5531025c2507529599b19d5ec8de5f8a2e01642"],
  "build_admission.py":[13308,"3f2a34d73fabcbb436594ab67ef9bdae623036e9c45fbbdc145592bff0d64fbe"],
  "native.py":[17024,"b702f71dba83a4c8a44f907e04ca15819af072c23c372896a14eda14548d895f"],
  "run_native.py":[7035,"46da0f249e3fa103787916c8a6153360eed907d821c02f9f0bd2491b6ffd13f8"],
  "controller.py":[13646,"de035938d5dbe137db3f390b072f47dd0ee6bd171b0dad735defd80b21b65258"],
  "contract.json":[17639,"4e1843ecac3c79e76d2456595001ed2a796412b2ac184d96b81fa520d554f41d"],
  "cases.json":[50144,"df2acae232d181da2bf6d40c51de05d15f662c472edfd8ec7fb3fb3910ec1e55"],
  "workflow":[84153,"327e51f5648d642e44332d977c3d4d5e70100c654ca7f4267de7d06488afde38"],
  "native_archive.py":[13207,"563114db2d1085d26debed98b1d84c6f98c6e56f31417a131843149205cdc1b2"],
  "producer_common.py":[6162,"96c205a4f429e899aaa443382268402545cab978417b2686e16abcc0a4d70465"]
 };
 need(same(Object.keys(original).sort(),Object.keys(expectedOriginal).sort()),"exact ten complete original source files");
 for(const [name,[bytes,sha256]]of Object.entries(expectedOriginal)){
  const row=original[name];need(typeof row.raw==="string"&&/^[0-9a-f]{40}$/.test(row.blob_sha),"immutable original source locator "+name);
  need(pinEq(U.identity(row.raw),{bytes,sha256})&&pinEq(row,{bytes,sha256}),"entire fixed original source "+name);
 }
 const gi=input.complete_generator_input;
 need(gi.current_build_admission===original["build_admission.py"].raw&&gi.original_archive===original["archive.py"].raw&&gi.original_contract===original["contract.json"].raw&&gi.original_workflow===original.workflow.raw&&gi.workflow_path===wfPath,"every complete generator input equals its fixed original source");
 need(pinEq(U.identity(generatorRaw),{bytes:3707,sha256:"da665a7e6e385ff6bf7fb15e31c600e2f200279dd140ce10fe06c274e4cda2a8"}),"entire original exact-edit generator");
 const generated=new Function("return ("+generatorRaw+");")()(gi,U);
 need(same(generated,derived),"complete independent generator output byte ordering and all values");
 need(same(Object.keys(derived.files).sort(),[ns+"/archive.py",ns+"/contract.json",wfPath].sort()),"only three production files change");
 need(derived.complete_source_edits.length===3,"all three full before-after ledgers");
 let editCount=0,occurrenceCount=0;
 for(const ledger of derived.complete_source_edits){
  need(pinEq(U.identity(ledger.complete_before),ledger.input)&&pinEq(U.identity(ledger.complete_after),ledger.output),"entire ledger source identities "+ledger.path);
  need(derived.files[ledger.path]===ledger.complete_after,"ledger final file equals publication "+ledger.path);
  need(/^[\x00-\x7f]*$/.test(ledger.complete_before)&&/^[\x00-\x7f]*$/.test(ledger.complete_after),"fixed byte offsets are exact ASCII offsets "+ledger.path);
  let forward=ledger.complete_before;
  for(const edit of ledger.edits){
   need(pinEq(U.identity(forward),edit.input)&&forward.split(edit.before).length-1===edit.count,"one whole edit input and exact multiplicity "+edit.label);
   need(!forward.includes(edit.after),"new full replacement absent before "+edit.label);
   const positions=[];let start=0,delta=0;
   for(;;){const at=forward.indexOf(edit.before,start);if(at<0)break;positions.push({before_byte_offset:at,after_byte_offset:at+delta});delta+=edit.after.length-edit.before.length;start=at+edit.before.length;}
   need(same(positions,edit.positions),"independent complete replacement positions "+edit.label);
   const before=forward;forward=forward.split(edit.before).join(edit.after);
   need(pinEq(U.identity(forward),edit.output),"whole edit output "+edit.label);
   need(forward.split(edit.after).join(edit.before)===before,"whole global edit inverse "+edit.label);
   let reversed=forward;for(const pos of [...positions].reverse()){need(reversed.slice(pos.after_byte_offset,pos.after_byte_offset+edit.after.length)===edit.after,"exact coordinate match "+edit.label);reversed=reversed.slice(0,pos.after_byte_offset)+edit.before+reversed.slice(pos.after_byte_offset+edit.after.length);}
   need(reversed===before,"complete coordinate edit inverse "+edit.label);
   editCount++;occurrenceCount+=edit.count;
  }
  need(forward===ledger.complete_after,"all whole forward edits "+ledger.path);
  let reverse=ledger.complete_after;for(const edit of [...ledger.edits].reverse())reverse=reverse.split(edit.after).join(edit.before);
  need(reverse===ledger.complete_before,"complete full ledger inverse "+ledger.path);
 }
 need(editCount===4&&occurrenceCount===6,"exact four source edits and six replacement sites");
 const beforeArchive=original["archive.py"].raw,afterArchive=derived.files[ns+"/archive.py"];
 const binding=raw=>JSON.parse(raw.match(/^BINDING=(\{[^\n]+\})$/m)[1]);
 const current=U.identity(original["build_admission.py"].raw),oldBinding=binding(beforeArchive),newBinding=binding(afterArchive),controllerBinding=binding(original["controller.py"].raw);
 need(pinEq(newBinding,current)&&pinEq(controllerBinding,current)&&!pinEq(oldBinding,current),"archive and unchanged controller now share the entire current build reader");
 const oldLine=beforeArchive.match(/^BINDING=[^\n]+$/m)[0],newLine=afterArchive.match(/^BINDING=[^\n]+$/m)[0];
 need(afterArchive.replace(newLine,oldLine)===beforeArchive,"every archive byte except the single exact binding row unchanged");
 need(pinEq(newBinding,current)&&!pinEq(oldBinding,current)&&!pinEq(newBinding,U.identity(original["build_admission.py"].raw+"\n")),"metadata-only guard model accepts exact current source and rejects stale or changed full source");
 need(original["build_admission.py"].raw.includes("def common_module(producer_root):")&&afterArchive.includes("C=B.common_module(args.producer_root.resolve(strict=True));C.environment()"),"complete original common-module call signature retained");
 const common=JSON.parse(original["build_admission.py"].raw.match(/^COMMON\s*=\s*(\{[^\n]+\})$/m)[1]);
 need(pinEq(common,U.identity(original["producer_common.py"].raw)),"actual current build reader still pins complete producer common source");
 const beforeC=JSON.parse(original["contract.json"].raw),afterC=JSON.parse(derived.files[ns+"/contract.json"]);
 need(Object.keys(beforeC.files).length===23&&Object.keys(afterC.files).length===23,"entire original 23-file application population");
 for(const [name,pin]of Object.entries(beforeC.files)){
  need(pinEq(afterC.files[name],name==="archive.py"?U.identity(afterArchive):pin),"complete contract file pin "+name);
 }
 for(const key of Object.keys(beforeC))if(key!=="files")need(same(beforeC[key],afterC[key]),"entire original contract field unchanged "+key);
 const restoredContract=JSON.parse(derived.files[ns+"/contract.json"]);restoredContract.files["archive.py"]=beforeC.files["archive.py"];
 need(same(restoredContract,beforeC),"all remaining contract values and key ordering unchanged");
 need(pinEq(U.identity(original["cases.json"].raw),afterC.files["cases.json"])&&JSON.parse(original["cases.json"].raw).cases.length===16,"all complete sixteen original case objects retained");
 for(const name of ["build_admission.py","native.py","run_native.py","controller.py"])need(pinEq(U.identity(original[name].raw),afterC.files[name]),"unchanged runtime and admission source "+name);
 const beforeWF=original.workflow.raw,afterWF=derived.files[wfPath],oldCPin=U.identity(original["contract.json"].raw),newCPin=U.identity(derived.files[ns+"/contract.json"]);
 need(afterWF.split(U.identity(afterArchive).sha256).join(U.identity(beforeArchive).sha256).split(newCPin.sha256).join(oldCPin.sha256)===beforeWF,"whole workflow exact inverse restores all steps, conditions and budgets");
 need(afterWF.split(newCPin.sha256).length-1===3&&afterWF.split(U.identity(afterArchive).sha256).length-1===1,"one archive workflow pin and three exact application contract references");
 const readWFpin=(wf,path)=>{const escaped=path.replace(/[.*+?^$()|[\]\\{}]/g,"\\$&");const m=wf.match(new RegExp('"'+escaped+'":\\s*(\\{[^{}]+\\})'));if(!m)throw Error("missing complete workflow source pin "+path);return JSON.parse(m[1]);};
 for(const path of [ns+"/archive.py",ns+"/contract.json",ns+"/build_admission.py"]){
  const expected=path.endsWith("/build_admission.py")?current:U.identity(derived.files[path]);
  need(pinEq(readWFpin(afterWF,path),expected),"entire actual workflow source pin "+path);
 }
 const oldSteps=beforeWF.split(/^      -\r?$/m).slice(1),newSteps=afterWF.split(/^      -\r?$/m).slice(1);
 need(oldSteps.length===20&&newSteps.length===20,"all original twenty workflow step objects retained");
 for(let i=0;i<oldSteps.length;i++)need(newSteps[i].split(U.identity(afterArchive).sha256).join(U.identity(beforeArchive).sha256).split(newCPin.sha256).join(oldCPin.sha256)===oldSteps[i],"entire original workflow step "+i);
 const archiveStep=newSteps.find(s=>s.includes('id: "application_archive"'));
 need(archiveStep.includes('if: "always() && steps.adam.outcome != \'skipped\'"')&&archiveStep.includes('python3.12 -I -S -B '+ns+'/archive.py')&&archiveStep.includes('--root "$RUNNER_TEMP/hia-main3777-adam16-application"')&&archiveStep.includes('--output "$RUNNER_TEMP/hia-main3777-adam16-application-artifact"'),"unchanged always archive step retains the complete attempted application tree");
 need(afterArchive.includes('names = files_below(root)')&&afterArchive.includes('need(names and "run.json" in names')&&afterArchive.includes('archive.addfile(member, io.BytesIO(raw))')&&afterArchive.includes('"complete independent archive readback and unchanged original payload"'),"original full membership, all payloads, original modes and independent readback retained");
 need(afterArchive.includes('earlier_failure_conclusions_changed=False')&&afterArchive.includes('original_application_status=attempted["status"]')&&afterArchive.includes('original_application_qualification=attempted["qualification"]')&&afterArchive.includes('qualification="TRANSPORT_ONLY"'),"original failed application identity and transport-only archive outcome retained");
 need(diagnosis.status==="PASS_COMPLETE_ORIGINAL_FAILURE_LOG_DIAGNOSIS_ONLY"&&diagnosis.original_run===input.fixed_run&&diagnosis.original_job===input.fixed_job&&diagnosis.original_head===input.fixed_head,"complete actual failure diagnostic is the fixed original run");
 for(const side of diagnosis.complete_sides){
  need(same(side.passed_observation_indices,[0,4,8,12])&&side.failed_observation_indices.length===12,"actual four observation successes and twelve failures retained "+side.side);
  need(side.individual_case_reports_received===false&&side.raw_case_frames_received===false&&side.actual_pure_reference_comparison_received===false,"unreceived complete case and pure comparison evidence stays unknown "+side.side);
 }
 need(diagnosis.original_numeric_failure_not_inferred===true&&diagnosis.original_failures_reclassified===false&&diagnosis.native_TAR_downloaded===false,"original numeric failure and unobserved TAR scope are not altered");
 for(const key of ["original_case_objects_changed","original_numeric_or_refusal_predicates_changed","original_resource_budgets_changed","original_workflow_order_or_conditions_changed","original_failures_replaced","Python_executed","application_executed"])need(derived[key]===false,"source derivation preserves explicit scope "+key);
 return {schema:"heptatorch.main3777-adam16.archive-binding-source-review.v1",status:"PASS_SOURCE_BINDINGS_AND_COMPLETE_INVERSES_ONLY",checks:checks.length,complete_checks:checks,original_run:input.fixed_run,original_head:input.fixed_head,complete_original_sources:Object.fromEntries(Object.entries(original).map(([name,row])=>[name,{path:row.path,blob_sha:row.blob_sha,...U.identity(row.raw)}])),complete_production:Object.entries(derived.files).map(([path,raw])=>({path,...U.identity(raw)})),source_edits:editCount,replacement_sites:occurrenceCount,complete_original_contract_members:23,unchanged_contract_members:22,original_workflow_steps:20,actual_failure_diagnosis:U.identity(JSON.stringify(diagnosis,null,2)+"\n"),case_numeric_failure_reason:"UNKNOWN_WITHOUT_ORIGINAL_CASE_REPORTS_AND_WIRE",Python_executed:false,native_executed:false,Torch_executed:false,archive_executed:false,original_failed_application_requalified:false,qualification:"SOURCE_ONLY"};
}