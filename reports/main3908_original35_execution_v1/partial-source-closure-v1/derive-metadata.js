function deriveOriginal35PartialSourceAlignment(input,U,gitBlob) {
 "use strict";
 const checks=[],need=(v,label)=>{if(!v)throw Error("partial source alignment: "+label);checks.push(label);};
 const id=raw=>({blob_sha:gitBlob(raw),...U.identity(raw)}),small=p=>({bytes:p.bytes,sha256:p.sha256});
 const same=(a,b)=>{if(a===b)return true;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>same(v,b[i]));if(!a||!b||typeof a!=="object"||typeof b!=="object")return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return same(x,y)&&x.every(k=>same(a[k],b[k]));};
 const read=(row,label)=>{need(row&&typeof row.raw==="string"&&same(id(row.raw),row.pin),label+" complete original bytes/SHA/Git");need(!/[^\x00-\x7f]/.test(row.raw),label+" original ASCII bytes and character offsets coincide");return row.raw;};
 const clone=v=>JSON.parse(JSON.stringify(v)),render=v=>JSON.stringify(v,null,2)+"\n";
 const NS="tools/current_runtime/main3908_original35_qualification_v1",TEST="tests/main3908_original35_candidate_v1";
 const LP=NS+"/source-ledger.json",SP=NS+"/source-contract.json",WP=".github/workflows/hia-main3908-original35-source-preflight.yml",CP=TEST+"/coordinator-contract.json",FP=TEST+"/f64_view.py",CHECK=NS+"/source-check.py";
 const CW=".github/workflows/hia-main3908-original35-complete-source-preflight.yml";
 const before={
  [LP]:read(input.ledger,"partial ledger"),[SP]:read(input.contract,"partial contract"),
  [WP]:read(input.workflow,"partial workflow"),[CP]:read(input.coordinator,"active17 coordinator")
 };
 const checker=read(input.checker,"unchanged partial checker"),completeChecker=read(input.complete_checker,"unchanged complete checker");
 const originalF64=read(input.original_F64,"original canonical F64"),repair=JSON.parse(read(input.F64_repair,"existing complete F64 repair"));
 const baseActivation=JSON.parse(read(input.parent_activation,"unchanged three-file receipt activation"));
 const completeWorkflow=read(input.complete_workflow,"original complete-source workflow");
 need(input.schema==="heptatorch.main3908.original35.partial-source-alignment-input.v1","fixed complete source input");
 need(input.coordinator.pin.blob_sha==="d65ed03a38ac305226ccef286a634b90601af332"&&input.parent_activation.pin.blob_sha==="1c2d27c918957c678d23900d635843406222bd7a","the reviewed active17 is the immutable immediate parent");
 need(input.ledger.pin.blob_sha==="e6d978e3ec6ad9d0e3a1ddcd2d10696e06506b37"&&input.contract.pin.blob_sha==="0042db7645ebe136d3302439d24fd7192a650104"&&input.workflow.pin.blob_sha==="3b1f5c09447c5ef292057780b32145dab96f0177","exact original partial package");
 need(input.checker.pin.blob_sha==="d1511029ee2dcb55ea6e3d3aa1a7710b23d2e7ab"&&input.complete_checker.pin.blob_sha==="bc278b20330a2b85c8ee33d6b8dc059a7375d88b","both existing Python checkers remain entire immutable inputs");
 const ledger=JSON.parse(before[LP]),contract=JSON.parse(before[SP]),base=JSON.parse(before[CP]);
 need(JSON.stringify(ledger)===before[LP]&&render(contract)===before[SP]&&render(base)===before[CP],"preserve exact original compact ledger and pretty contract formats");
 need(ledger.rows.length===19&&Object.keys(contract.package_files).length===30,"all19 original derivations and30 source-contract package inputs");
 need(base.complete_source_file_count===402&&base.original_source_file_count===285&&base.current_source_file_count===117&&base.complete_source_bytes===40005352,"exact parent active402 scope");
 const paths=[LP,SP,WP];
 for(const p of paths)need(same(base.package_files[p],id(before[p])),"all partial metadata are existing active402 members "+p);
 need(same(base.package_files[CHECK],input.checker.pin),"unchanged partial checker is also an active402 member");
 need(same(baseActivation.complete_active_identities[CP],input.coordinator.pin)&&baseActivation.complete_active_files[CP]===before[CP],"the original3-file activation binds this exact coordinator");
 need(repair.path===FP&&repair.complete_edits.length===1&&repair.original.blob_sha==="be9095b5c6947a50614a95ef8daeaa5cbef79f07"&&repair.current.blob_sha==="dedc167bd653e437f533b214788e9dbd60c23ec4","one already-reviewed F64 representation edit");
 need(same(id(repair.complete_before),repair.original)&&same(id(repair.complete_after),repair.current)&&same(base.package_files[FP],repair.current),"complete existing F64 before/after and active source pin");
 const fIndex=ledger.rows.findIndex(row=>row.path===FP),oldF64=ledger.rows[fIndex];
 need(fIndex===17&&oldF64.original_path==="tests/f64_view/run.py"&&oldF64.edits.length===11,"the eighteenth original ledger row is the exact F64 derivation");
 function originalReplay(row,raw){
  need(same(U.identity(raw),row.before),"original derivation initial whole source");
  let current=raw;
  for(const edit of row.edits){
   need(same(U.identity(current),edit.input),"original full edit input "+edit.label);
   const found=[];let at=0;while((at=current.indexOf(edit.before,at))>=0){found.push(at);at+=edit.before.length;}
   need(edit.before&&found.length===edit.count&&same(found,edit.character_offsets),"original complete ordered occurrences "+edit.label);
   current=current.split(edit.before).join(edit.after);
   need(same(U.identity(current),edit.output),"original full edit output "+edit.label);
  }
  need(same(U.identity(current),row.after),"original complete derivation endpoint");
  let reverse=current;
  for(const edit of [...row.edits].reverse()){
   need(reverse.split(edit.after).length-1===edit.count,"original complete inverse occurrence "+edit.label);
   reverse=reverse.split(edit.after).join(edit.before);
   need(same(U.identity(reverse),edit.input),"original complete inverse input "+edit.label);
  }
  need(reverse===raw,"original full inverse retains every byte");
  return current;
 }
 need(originalReplay(oldF64,originalF64)===repair.complete_before,"all11 old F64 edits still reach the unchanged old reader");
 const e=repair.complete_edits[0];
 need(e.byte_offset===e.character_offset&&repair.complete_before.slice(e.byte_offset,e.byte_offset+e.before.length)===e.before&&repair.complete_before.slice(0,e.byte_offset)+e.after+repair.complete_before.slice(e.byte_offset+e.before.length)===repair.complete_after,"the one existing F64 edit is exact");
 const appended={label:e.label,before:e.before,after:e.after,count:1,character_offsets:[e.character_offset],input:e.complete_input,output:e.complete_output};
 const newF64={...clone(oldF64),after:small(repair.current),edits:[...clone(oldF64.edits),appended]};
 need(originalReplay(newF64,originalF64)===repair.complete_after,"all12 final F64 ledger edits and their whole inverse are exact");
 need(same(newF64.unchanged_top_level_definitions,oldF64.unchanged_top_level_definitions),"every original unchanged-definition obligation is retained");
 const allEdits=[],records=[];
 function begin(path){return {path,before: id(before[path]),current:before[path],edits:[]};}
 function edit(w,label,left,right){
  need(left&&left!==right,"nonempty changed edit "+label);
  const offset=w.current.indexOf(left);need(offset>=0&&w.current.indexOf(left,offset+left.length)<0,"unique complete source edit "+label);
  const inputPin=U.identity(w.current),next=w.current.slice(0,offset)+right+w.current.slice(offset+left.length);
  const row={label,byte_offset:offset,character_offset:offset,before:left,after:right,complete_input:inputPin,complete_output:U.identity(next)};
  w.edits.push(row);allEdits.push({path:w.path,...row});w.current=next;
 }
 function finish(w){
  const after=w.current;let rev=after;
  for(const e of [...w.edits].reverse()){
   need(rev.slice(e.byte_offset,e.byte_offset+e.after.length)===e.after&&same(U.identity(rev),e.complete_output),"entire ordered reverse span "+w.path+" "+e.label);
   rev=rev.slice(0,e.byte_offset)+e.before+rev.slice(e.byte_offset+e.after.length);
   need(same(U.identity(rev),e.complete_input),"entire ordered reverse identity "+w.path+" "+e.label);
  }
  need(rev===before[w.path],"complete beforeimage preserved "+w.path);
  let again=rev;for(const e of w.edits)again=again.slice(0,e.byte_offset)+e.after+again.slice(e.byte_offset+e.before.length);
  need(again===after,"complete second forward "+w.path);
  const row={path:w.path,before:w.before,after:id(after),complete_before:before[w.path],complete_after:after,complete_edits:w.edits,whole_forward:true,whole_reverse:true,whole_second_forward:true};
  records.push(row);return row;
 }
 const ledgerWork=begin(LP);edit(ledgerWork,"append the existing one-expression F64 repair to its original full ledger row",JSON.stringify(oldF64),JSON.stringify(newF64));
 const lr=finish(ledgerWork),newLedger=JSON.parse(lr.complete_after);
 for(let i=0;i<19;i++)if(i!==fIndex)need(JSON.stringify(newLedger.rows[i])===JSON.stringify(ledger.rows[i]),"other complete ledger row unchanged "+i);
 need(same({...newLedger,rows:ledger.rows},ledger),"ledger schema, parent and all other metadata unchanged");
 const property=(key,value,indent)=>{
  const lines=JSON.stringify(value,null,2).split("\n"),pad=" ".repeat(indent);
  return pad+JSON.stringify(key)+": "+lines[0]+lines.slice(1).map(line=>"\n"+pad+line).join("");
 };
 const contractWork=begin(SP);
 edit(contractWork,"bind the final F64 source without weakening its identity check",property(FP,contract.package_files[FP],4),property(FP,small(repair.current),4));
 edit(contractWork,"bind the complete extended F64 source ledger",property(LP,contract.package_files[LP],4),property(LP,small(lr.after),4));
 const sr=finish(contractWork),newContract=JSON.parse(sr.complete_after),expectedContract=clone(contract);
 expectedContract.package_files[FP]=small(repair.current);expectedContract.package_files[LP]=small(lr.after);
 need(same(newContract,expectedContract),"exactly two partial source-contract pins change; every scope/resource predicate remains");
 const workflowWork=begin(WP),oldSha=input.contract.pin.sha256,newSha=sr.after.sha256;
 need(workflowWork.current.split(oldSha).length-1===2,"exactly two old partial-contract SHA occurrences");
 edit(workflowWork,"whole source contract shell verification pin",'"'+oldSha+'" "tools/current_runtime/main3908_original35_qualification_v1/source-contract.json"','"'+newSha+'" "tools/current_runtime/main3908_original35_qualification_v1/source-contract.json"');
 edit(workflowWork,"whole source contract checker CLI pin",'--contract-sha256 "'+oldSha+'"','--contract-sha256 "'+newSha+'"');
 const wr=finish(workflowWork);
 need(wr.complete_after.split(newSha).join(oldSha)===before[WP]&&wr.after.bytes===input.workflow.pin.bytes,"all partial workflow steps, timeouts, checkout and artifact bytes otherwise unchanged");
 const finalPins={[LP]:lr.after,[SP]:sr.after,[WP]:wr.after};
 const metadata={
  schema:"heptatorch.main3908.original35.partial-source-alignment-manifest.v1",
  parent_active_coordinator:input.coordinator.pin,
  parent_three_file_activation:input.parent_activation.pin,
  changed_existing_source_paths:paths,
  complete_before:Object.fromEntries(paths.map(path=>[path,id(before[path])])),
  complete_after:finalPins,
  unchanged_partial_checker:{path:CHECK,...input.checker.pin},
  original19_source_derivations_preserved:true,original_F64_11_edits_preserved:true,
  existing_F64_representation_edit_appended:1,
  original_ABI_and_context_controls_preserved:true,
  Python_source_files_changed_by_this_layer:0,HIA_source_files_changed_by_this_layer:0,
  fresh_active402_CPython_required:true,old402_receipt_reused_as_fresh:false,
  native_or_numeric_qualification_granted:false
 };
 const expectedCoordinator=clone(base);
 for(const path of paths)expectedCoordinator.package_files[path]=finalPins[path];
 expectedCoordinator.complete_source_bytes=Object.values({...expectedCoordinator.original_files,...expectedCoordinator.package_files}).reduce((n,row)=>n+row.bytes,0);
 expectedCoordinator.unchanged_existing_source_files=base.unchanged_existing_source_files-3;
 expectedCoordinator.explicitly_aligned_existing_source_metadata_files=3;
 expectedCoordinator.complete_source_activation.complete_other400_inputs_unchanged=false;
 expectedCoordinator.complete_source_activation.complete_other397_inputs_unchanged=true;
 expectedCoordinator.complete_partial_source_alignment=metadata;
 const cw=begin(CP);
 for(const path of paths)edit(cw,"bind final existing partial metadata "+path,property(path,base.package_files[path],4),property(path,finalPins[path],4));
 edit(cw,"exact complete402 byte sum",property("complete_source_bytes",base.complete_source_bytes,2),property("complete_source_bytes",expectedCoordinator.complete_source_bytes,2));
 edit(cw,"count the three explicitly aligned metadata sources",property("unchanged_existing_source_files",base.unchanged_existing_source_files,2),property("unchanged_existing_source_files",expectedCoordinator.unchanged_existing_source_files,2));
 edit(cw,"preserve original activation history and state the current397 unchanged inputs",property("complete_source_activation",base.complete_source_activation,2),property("complete_source_activation",expectedCoordinator.complete_source_activation,2));
 const close="\n}\n";need(cw.current.endsWith(close)&&cw.current.indexOf(close)===cw.current.length-close.length,"one root coordinator closing boundary");
 edit(cw,"record exact subsequent alignment and its unchanged Python/HIA scope",close,",\n"+property("explicitly_aligned_existing_source_metadata_files",3,2)+",\n"+property("complete_partial_source_alignment",metadata,2)+"\n}\n");
 const cr=finish(cw),coordinator=JSON.parse(cr.complete_after);
 need(same(coordinator,expectedCoordinator),"final coordinator has only the enumerated partial metadata and explicit accounting changes");
 const allBase={...base.original_files,...base.package_files},allFinal={...coordinator.original_files,...coordinator.package_files};
 need(same(Object.keys(allBase).sort(),Object.keys(allFinal).sort())&&Object.keys(allFinal).length===402,"no source path added or removed from active402");
 for(const [path,pin]of Object.entries(allFinal))if(!paths.includes(path))need(same(pin,allBase[path]),"all399 other active17 source inputs are unchanged "+path);
 need(coordinator.unchanged_existing_source_files+coordinator.explicitly_repaired_existing_source_files+coordinator.explicitly_activated_existing_source_files+coordinator.explicitly_aligned_existing_source_metadata_files===106,"all106 inherited source paths have exact disjoint accounting");
 need(checker.includes('for path, pin in contract["package_files"].items():')&&checker.includes('raw = inputs.read(relative(package, path), pin)')&&checker.includes('fact["identity"] == {"bytes": expected["bytes"], "sha256": expected["sha256"]}'),"original strict per-file partial identity checks remain operative");
 need(checker.includes("parser_boundary(")&&checker.includes("context_boundary(")&&checker.includes('report["complete_original_derivations"].append(replay(row, before, current[row["path"]]))'),"all original actual parser, context and full-source inverse controls remain");
 need(!completeChecker.includes("parser_boundary(")&&!completeChecker.includes("context_boundary("),"partial controls are not claimed to be replaced by complete-source compilation");
 need(same(coordinator.source_preflight,base.source_preflight)&&coordinator.complete_source_activation.active402_CPython_source_preflight_required_before_native===true,"fresh active402 remains mandatory and source-only");
 const completeFixed=completeWorkflow.split("4f1443b0b1c9a9d3c2fe8431f5f1d17d2cbc637e25e8380acf7e9ed87e060c16");
 need(completeFixed.length===3,"two original complete-workflow contract hashes");
 const completeAfter=completeFixed.join(cr.after.sha256);
 need(U.identity(completeAfter).bytes===31587&&completeAfter.includes('--contract-sha256 "'+cr.after.sha256+'"'),"complete workflow binds the final coordinator at both unchanged positions");
 const proof={
  schema:"heptatorch.main3908.original35.partial-source-alignment.v1",
  status:"SOURCE_DERIVATION_REQUIRES_FRESH_ACTIVE402_AND_PARTIAL_CPYTHON",
  parent_active_coordinator:input.coordinator.pin,parent_three_file_activation:input.parent_activation.pin,
  changed_existing_source_paths:paths,complete_derivations:records,
  unchanged_partial_checker:{path:CHECK,...input.checker.pin},
  manifest_alignment:metadata,complete_coordinator:{path:CP,...cr.after},
  original19_source_derivations:19,old_F64_edits:11,current_F64_edits:12,
  unchanged_other18_ledger_rows:true,unchanged_other399_active_source_inputs:true,
  unchanged_other397_original402_source_inputs:true,
  fixed_source_paths:402,complete_source_bytes:coordinator.complete_source_bytes,
  original35_groups:35,original35_comparisons:16365,separate_F64_cases:1124,separate_F64_sessions:1175,
  Python_executed:false,native_executed:false,Torch_executed:false,
  original402_receipt_modified:false,original17_peer_modified:false,
  old402_source_receipt_reused_as_fresh:false,native_or_numeric_qualification_granted:false
 };
 const files=Object.fromEntries(records.map(row=>[row.path,row.complete_after]));
 files[CW]=completeAfter;
 return {
  schema:"heptatorch.main3908.original35.partial-source-alignment-generation.v1",
  status:"PASS_COMPLETE_PARTIAL_METADATA_SOURCE_ALIGNMENT_ONLY",
  complete_files:files,complete_identities:Object.fromEntries(Object.entries(files).map(([p,raw])=>[p,id(raw)])),
  complete_runtime_proof:proof,complete_runtime_proof_raw:render(proof),
  complete_workflow_before:completeWorkflow,complete_workflow_after:completeAfter,
  complete_workflow_before_identity:input.complete_workflow.pin,
  complete_workflow_after_identity:id(completeAfter),
  complete_workflow_changed_offsets:[30608,31032],complete_workflow_other_bytes_unchanged:true,
  complete_checks:checks,check_count:checks.length,
  complete_existing_f64_repair_reused:input.F64_repair.pin,
  original_partial_checker_unchanged:input.checker.pin,complete_checker_unchanged:input.complete_checker.pin,
  Python_executed:false,native_executed:false,Torch_executed:false,refs_changed:false,workflow_dispatched:false,
  native_qualified:false,numeric_qualified:false,whole_project_status:"HOLD"
 };
}