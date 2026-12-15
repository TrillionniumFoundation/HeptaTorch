function checkOriginalTransposeComparison(roles,h,canonical) {
 const need=(x,m)=>{if(!x)throw Error(m);};
 const pin=t=>({bytes:h.utf8(t).length,sha256:h.sha256(h.utf8(t))});
 const B="runner-temp/transpose2026-ci/";
 const c=h.losslessJson(roles[B+"transpose-comparison.json"]);
 const nr=h.losslessJson(roles[B+"transpose-native/report.json"]);
 const rr=h.losslessJson(roles[B+"transpose-reference/reference/observer-report.json"]);
 const oraw=roles[B+"transpose-reference/reference/observations.jsonl"];
 const fields=["shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"].sort();
 const orders=["source_then_output","output_then_source"];
 const key=(id,order)=>JSON.stringify([id,order]);
 need(c.cases===72&&c.lifetime_instances===144&&c.snapshot_fields===17&&Array.isArray(c.comparisons)&&c.comparisons.length===144,"complete comparison population");
 need(nr.status==="PASS_NATIVE_INTEGER_MODEL_AND_OWNER_ONLY"&&nr.cases===72&&nr.lifecycle_instances===144&&nr.cases_result.length===144,"original complete native report");
 need(rr.schema==="heptatorch.transpose2026.reference72-observer.v1"&&rr.original_recipes===72&&rr.lifetime_instances===144&&rr.rows.length===144,"complete original reference observer");
 const originalNative=new Map();
 for(const r of nr.cases_result){const k=key(r.case_id,r.order);need(!originalNative.has(k),"unique original native identities");originalNative.set(k,r);}
 need(typeof oraw==="string"&&oraw.endsWith("\n"),"original JSONL ending");
 const originals=new Map(), comparisons=new Map();let start=0,lineIndex=0,snapshots=0,snapshotFields=0,referenceErrors=0;
 while(start<oraw.length){
  const end=oraw.indexOf("\n",start);need(end>=0,"complete original line EOF");
  const raw=oraw.slice(start,end+1);start=end+1;
  const ledger=rr.rows[lineIndex],r=h.losslessJson(raw),expectedId=Math.floor(lineIndex/2),order=orders[lineIndex%2],k=key(expectedId,order);
  need(ledger&&r.case_id===expectedId&&r.order===order&&ledger.case_id===expectedId&&ledger.order===order,"complete original case/order sequence");
  const rp=pin(raw);need(rp.bytes===ledger.bytes&&rp.sha256===ledger.sha256,"whole original JSONL line ledger");
  const n=originalNative.get(k);
  need(n&&n.recipe_sha256===h.sha256(h.utf8(canonical(r.recipe))),"native/reference exact same recipe");
  const cmp=c.comparisons[lineIndex];
  need(cmp.case_id===expectedId&&cmp.order===order,"complete comparator sequence");comparisons.set(k,cmp);
  const stages=new Map();
  if(r.status!=="ok"){referenceErrors++;need(cmp.equality===false&&cmp.reason==="actual upstream observation failed","original error comparison");}
  else{
   let count=0;
   for(const t of r.timeline){
    need(!stages.has(t.label),"unique complete reference stages");stages.set(t.label,t);
    for(const s of Object.values(t.snapshots)){need(canonical(Object.keys(s).sort())===canonical(fields),"all17 original reference fields");count++;}
    const expectedWeak={};for(const role of Object.keys(t.weak_liveness))expectedWeak[role]=Object.prototype.hasOwnProperty.call(t.snapshots,role);
    need(canonical(expectedWeak)===canonical(t.weak_liveness),"original wrapper liveness");
   }
   need(count===r.snapshots&&count===ledger.snapshots&&count===n.snapshots&&count===cmp.snapshots,"complete snapshot denominators");
   need(!Object.values(r.final_weak_liveness).some(Boolean),"all reference public wrappers released");
   snapshots+=count;snapshotFields+=count*17;
  }
  originals.set(k,{row:r,stages});lineIndex++;
 }
 need(lineIndex===144&&start===oraw.length&&snapshotFields===c.compared_fields,"entire JSONL and compared-field total");
 need(Array.isArray(c.native_case_inputs)&&c.native_case_inputs.length===144,"complete recorded native input list");
 const nativePaths=new Set();
 for(let i=0;i<144;i++){const x=c.native_case_inputs[i],id=Math.floor(i/2),order=orders[i%2],suffix="/case-"+String(id).padStart(3,"0")+"-"+order+"/observations.json";need(typeof x.file==="string"&&x.file.endsWith(suffix)&&!nativePaths.has(x.file)&&Number.isSafeInteger(x.bytes)&&x.bytes>0&&/^[0-9a-f]{64}$/.test(x.sha256),"exact native input identity order");nativePaths.add(x.file);}
 const byField={},byStage={},byRole={},byCase={},pairs={};let snapshotDifferences=0,relationDifferences=0,upstreamErrors=0;
 for(const d of c.differences){
  const k=key(d.case_id,d.order),entry=originals.get(k);need(entry,"difference has original case/order");
  byCase[k]=(byCase[k]||0)+1;
  if(d.kind==="upstream-error"){upstreamErrors++;need(entry.row.status!=="ok"&&d.stage===entry.row.stage&&canonical(d.error)===canonical(entry.row.error),"original upstream exception unchanged");continue;}
  const stage=entry.stages.get(d.stage);need(stage,"difference has actual reference stage");
  let expected;
  if(Object.prototype.hasOwnProperty.call(d,"role")){need(fields.includes(d.field)&&stage.snapshots[d.role],"difference references exact snapshot field");expected=stage.snapshots[d.role][d.field];snapshotDifferences++;}
  else{need(typeof d.pair==="string"&&["same_tensor","same_storage"].includes(d.field)&&stage.relations[d.pair],"difference references exact public identity relation");expected=stage.relations[d.pair][d.field];relationDifferences++;}
  need(canonical(expected)===canonical(d.reference)&&canonical(d.native)!==canonical(d.reference),"actual original reference mismatch values");
  byField[d.field]=(byField[d.field]||0)+1;byStage[d.stage]=(byStage[d.stage]||0)+1;
  const role=d.role??d.pair;byRole[role]=(byRole[role]||0)+1;
  const valueKey=canonical({field:d.field,native:d.native,reference:d.reference});pairs[valueKey]=(pairs[valueKey]||0)+1;
 }
 for(const [k,cmp]of comparisons)need(cmp.equality===!(byCase[k]>0),"comparison equality exactly agrees with original differences");
 need(c.status===(c.differences.length?"FAIL_OBSERVATION_DIFFERENCES":"PASS_COMPLETE_OBSERVATION_EQUALITY"),"original failure or success retained");
 const caseRows=[];
 for(const [k,count]of Object.entries(byCase)){const r=originals.get(k).row;caseRows.push({case_id:r.case_id,order:r.order,differences:count,recipe:r.recipe});}
 return{schema:"heptatorch.transpose2026.original-comparison-reference-crosscheck.v1",status:"PASS_COMPLETE_ORIGINAL_REFERENCE_AND_DIFFERENCE_RELATIONS",original_comparison_status:c.status,original_cases:72,lifetime_instances:144,reference_errors:referenceErrors,complete_reference_snapshots:snapshots,compared_snapshot_fields:snapshotFields,original_native_inputs_metadata:144,original_native_child_bodies_read:false,original_total_differences:c.differences.length,snapshot_field_differences:snapshotDifferences,public_relation_differences:relationDifferences,upstream_error_differences:upstreamErrors,by_field:byField,by_stage:byStage,by_role:byRole,by_case:caseRows,value_pairs:pairs,first_original_difference:c.differences[0]??null,new_product_executions:0};
}