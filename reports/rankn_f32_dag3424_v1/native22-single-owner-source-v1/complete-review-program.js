function reviewNative22SingleOwnerSources(input,identity,editHelpers) {
 const need=(ok,msg)=>{if(!ok)throw Error("native22 source review: "+msg);};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x));
 const NS="tests/rankn_f32_dag22_native3424_v1/",get=n=>input.files[NS+n],old=n=>input.originalFiles[NS+n];
 const current={bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"};
 const previous={bytes:11231760,sha256:"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"};
 const p=JSON.parse(get("source-provenance.json")),op=JSON.parse(old("source-provenance.json")),contract=JSON.parse(get("contract.json"));
 const fileProof=[];
 need(Object.keys(input.files).length===25&&Object.keys(input.originalFiles).length===24,"entire25 current and24 historical file populations");
 for(const [label,files,roster]of [["current",input.files,input.roster.files],["immutable previous",input.originalFiles,input.oldRoster.files]]){
  need(eq(Object.keys(files).sort(),roster.map(x=>x.path).sort())&&new Set(roster.map(x=>x.path)).size===roster.length,label+" exact full file set");
  for(const r of roster){need(eq(identity(files[r.path]),{bytes:r.bytes,sha256:r.sha256}),label+" entire file "+r.path);fileProof.push({role:label,path:r.path,identity:identity(files[r.path]),blob:r.blob});}
 }
 need(p.schema===op.schema&&eq(p.source,current)&&eq(op.source,previous)&&p.qualification==="HOLD"&&contract.qualification==="HOLD","separate exact current/historical sources and HOLD");
 need(eq(p.complete_original_native_sources,op.complete_original_native_sources)
      &&eq(p.protected_original_definitions,op.protected_original_definitions)
      &&eq(p.unchanged_entire_original_files,op.unchanged_entire_original_files)
      &&eq(p.complete_original69_ABI,op.complete_original69_ABI),"all complete original source populations unchanged");
 for(const k of ["complete_source_model_runner","complete_original_source_capture","complete_original_source_session","complete_original_final_empty_reader","complete_original_independent_reference","original17_cases","original17_reference_results","complete_static_plan_generator"])
  need(eq(p[k],op[k]),"entire historical source or mathematical reference unchanged "+k);
 const inverses=[],oldRows=new Map(op.whole_source_derivations.map(x=>[x.file,x]));
 for(const row of p.whole_source_derivations){
  const raw=get(row.file);need(typeof raw==="string","whole current file exists "+row.file);
  need(!/[^\x00-\x7f]/.test(row.complete_original)&&row.ledger.edits.every(e=>!/[^\x00-\x7f]/.test(e.before+e.after)),"production Python ascii inverse operands "+row.file);
  editHelpers.replay(row.complete_original,row.ledger,raw);
  const prior=oldRows.get(row.file);
  if(prior){
   need(row.complete_original===prior.complete_original&&eq(row.ledger.original,prior.ledger.original)
        &&eq(row.ledger.edits.slice(0,prior.ledger.edits.length),prior.ledger.edits),"all earlier historical edits preserved "+row.file);
   editHelpers.replay(prior.complete_original,prior.ledger,old(row.file));
   const tail={original:prior.ledger.current,current:row.ledger.current,edits:row.ledger.edits.slice(prior.ledger.edits.length)};
   editHelpers.replay(old(row.file),tail,raw);
  }else need(row.file==="README.md"&&row.complete_original===old(row.file),"only new documentation row may lack earlier derivation");
  inverses.push({file:row.file,original:row.ledger.original,current:row.ledger.current,edits:row.ledger.edits.length,
   prior_historical_prefix_preserved:!!prior,whole_forward_equal:true,whole_global_inverse_equal:true,whole_positional_inverse_equal:true});
 }
 need(inverses.length===15&&oldRows.size===14,"every historical14 and new README full derivation");
 const fixtureLineage=p.created_leaf_protocol;
 need(fixtureLineage.complete_previous_fixture_text===old("fixtures.json"),"entire old complete fixture retained");
 editHelpers.replay(fixtureLineage.complete_previous_fixture_text,fixtureLineage.complete_fixture_ledger,get("fixtures.json"));
 need(eq(identity(get("source-provenance.json")),contract.source_provenance),"complete production provenance contract pin");
 function definition(raw,qualified){
  const names=qualified.split("."),lines=raw.split("\n");
  let start=0,end=lines.length,indent=-1;
  for(const name of names){
   const matches=[];
   for(let i=start;i<end;i++){
    const m=/^([ ]*)(?:async )?(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)\b/.exec(lines[i]);
    if(m&&m[2]===name&&m[1].length>indent)matches.push({at:i,indent:m[1].length});
   }
   need(matches.length===1,"unique entire textual definition "+qualified);
   start=matches[0].at;indent=matches[0].indent;let stop=end;
   for(let i=start+1;i<end;i++){
    const l=lines[i];if(!l.trim()||/^\s*#/.test(l))continue;
    const n=l.length-l.trimStart().length;
    if(n<=indent){stop=i;break;}
   }
   end=stop;
  }
  while(end>start&&lines[end-1].trim()==="")end--;
  return lines.slice(start,end).join("\n")+"\n";
 }
 const protectedRows=[];
 for(const row of p.protected_original_definitions)for(const name of row.names){
  const original=definition(p.complete_original_native_sources[row.original_file],name),fresh=definition(get(row.file),name);
  need(original===fresh,"entire unchanged protected original definition "+row.file+":"+name);
  protectedRows.push({file:row.file,name,complete_definition:identity(fresh)});
 }
 need(protectedRows.length===29,"all29 protected complete original functions/classes");
 for(const name of p.unchanged_entire_original_files)need(get(name)===p.complete_original_native_sources[name],"entire original failure/archive unchanged "+name);
 const oldSourceLiteral='SOURCE = dict(bytes=11231760, sha256="fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e")';
 const newSourceLiteral='SOURCE = dict(bytes=11231517, sha256="a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94")';
 need(old("observer.py").split(oldSourceLiteral).length===2&&old("observer.py").replace(oldSourceLiteral,newSourceLiteral)===get("observer.py"),"entire original Memory/69ABI/14fields unchanged except explicit one new source identity");
 const oldOp=definition(old("cases.py"),"recognize_legacy_inline_work"),newOp=definition(get("cases.py"),"recognize_legacy_inline_work");
 need(oldOp===newOp,"entire original legacy-op25 classifier unchanged");
 const historical=definition(get("cases.py"),"historical_fe13_recognize_original147_created_leaf");
 const production=definition(get("cases.py"),"recognize_original147_created_leaf");
 const renamed=historical.replace("def historical_fe13_recognize_original147_created_leaf(","def recognize_original147_created_leaf(");
 const oldSourceLine='source = dict(bytes=11231760, sha256="fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e")';
 const newSourceLine='source = dict(bytes=11231517, sha256="a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94")';
 need(renamed.split(oldSourceLine).length===2&&renamed.replace(oldSourceLine,newSourceLine)===production,"all strict factory provenance predicates unchanged; production only exact a0eb source");
 need(!production.includes("source_override")&&!production.includes("expected_source")&&!production.includes("globals("),"no production source identity override");
 const controls=definition(get("cases.py"),"created_leaf_reader_controls");
 need(controls.split("historical_fe13_recognize_original147_created_leaf(").length===4
      &&!/(^|[^A-Za-z_])recognize_original147_created_leaf\(/m.test(controls)
      &&controls.includes('current_HIA_execution_inferred=False'),"three existing historical control calls use only separately named historical reader");
 need(get("fixture_lineage.py").includes('releases = {"release-public:${" + name + "}" for name in names}')
      &&!get("fixture_lineage.py").includes('releases = {"release-public: + name + "'),"all three literal generation-bearing release labels constructed correctly");
 const e=JSON.parse(get("created-leaf-protocol-evidence.json")),legacy=JSON.parse(get("legacy-protocol-evidence.json"));
 need(eq(e.source,current)&&eq(e.historical_source,previous)&&eq(legacy.source,previous)
      &&get("legacy-protocol-evidence.json")===old("legacy-protocol-evidence.json"),"current source binding retains entire original historical legacy evidence");
 const index=JSON.parse(input.sourceIndexRaw);
 need(eq(identity(input.sourceIndexRaw),{bytes:33013,sha256:"9a0c66affe483f9e3021899bd73327ec1c2d417a8d975a2a06508cdfc10c30b9"})
      &&e.complete_single_owner_source_index_text===input.sourceIndexRaw,"whole root two-function repair index");
 need(eq(index.source,current)&&eq(index.original,previous)&&index.function_count===3424&&index.unchanged_existing_functions===3422
      &&eq(index.changed_functions,["ranknf32dag_run","ranknf32dag_execute"])&&index.original3394_ABI_changes===0,"exact source repair closure and original ABI scope");
 const transactions=index.whole_source_position_transactions;
 need(transactions.length===2&&eq(transactions.map(x=>[x.offset,x.before.length,x.after.length]),[[11211484,6418,6181],[11219506,8684,8678]]),"complete ordered exact two body edits");
 for(const x of transactions)need(eq(identity(x.before),x.original)&&eq(identity(x.after),x.derived),"every original and current repaired whole body identity");
 function mapped(at,size){
  need(Number.isSafeInteger(at)&&Number.isSafeInteger(size)&&at>=0&&size>0,"full body extent");
  for(const e of transactions){if(at+size<=e.offset)continue;need(at>=e.offset+e.before.length,"unmodified contract body cannot overlap repaired worker");at+=e.after.length-e.before.length;}
  return at;
 }
 const created=[];
 need(Object.keys(e.complete_original_functions).length===127
      &&eq(identity(JSON.stringify(e.complete_original_functions)),{bytes:460579,sha256:"27a0ec209dbf9d0fcb84cd854bc5e940b69a6c48f20c204d7da1feb3e34990ae"}),"all127 complete pinned original contract sources");
 for(const [name,row]of Object.entries(e.complete_original_functions)){
  need(eq(identity(row.body),row.identity)&&row.body.startsWith("fn "+name+"(")&&mapped(row.offset,row.body.length)===row.offset,"entire original created-leaf source precedes repair "+name);
  created.push({name,offset:row.offset,identity:row.identity});
 }
 const docs=[];
 need(Object.keys(e.complete_original_protocol_documents).length===6,"all6 complete original normative documents");
 for(const [path,row]of Object.entries(e.complete_original_protocol_documents)){
  need(eq(identity(row.complete_source),row.identity)&&/^[0-9a-f]{40}$/.test(row.ref)&&/^[0-9a-f]{40}$/.test(row.blob),"whole UTF8 original normative document "+path);
  docs.push({path,ref:row.ref,blob:row.blob,identity:row.identity});
 }
 const legacy35=[];
 for(const [name,row]of Object.entries(legacy.complete_original_HIA_contract_sources)){
  need(eq(identity(row.body),row.identity)&&row.body.startsWith("fn "+name+"("),"entire original inline contract source "+name);
  legacy35.push({name,original_offset:row.offset,current_offset:mapped(row.offset,row.body.length),identity:row.identity});
 }
 need(legacy35.length===35&&legacy35.every(x=>x.original_offset===x.current_offset),"all35 original inline/query/drop body coordinates precede repair");
 const norm=JSON.parse(legacy.complete_original_legacy_contract_packet_text);
 need(eq(identity(legacy.complete_original_legacy_contract_packet_text),{bytes:272236,sha256:"af6ba57ed55f53c4136b19476b57c91d0db6e5d717a1c8ebe1b7a0b16d941a3c"}),"whole fixed original legacy-freed10 normative packet");
 const legacy48=norm.complete_current_bodies.map(row=>{
  need(eq(identity(row.body),row.identity)&&row.body.startsWith("fn "+row.name+"("),"entire original ordinary57 body "+row.name);
  return{name:row.name,original_offset:row.offset,current_offset:mapped(row.offset,row.body.length),identity:row.identity};
 });
 need(legacy48.length===48&&eq(legacy48,p.single_owner_source_binding.complete_legacy48_coordinate_map),"all48 complete mapped original error-contract bodies");
 const moved=legacy48.filter(x=>x.original_offset!==x.current_offset);
 need(eq(moved.map(x=>[x.name,x.original_offset,x.current_offset]),[["ranknf32dag_extended",11228427,11228184],["ranknf32dag_previous_backward_command",11229426,11229183]]),"only two later unchanged error-contract bodies shift by243 bytes");
 const expectedMapper='def original3424_contract_offset_after_single_owner(at, size):\n    """Map unchanged original body coordinates through the two exact source edits."""\n    need(type(at) is int and type(size) is int and at >= 0 and size > 0,\n         "complete original HIA body coordinate and extent")\n    for start, before, after in ((11211484, 6418, 6181), (11219506, 8684, 8678)):\n        if at + size <= start:\n            continue\n        need(at >= start + before,\n             "original protocol body must not overlap either repaired worker body")\n        at += after - before\n    return at\n';
 need(definition(get("cases.py"),"original3424_contract_offset_after_single_owner")===expectedMapper,"complete fixed production coordinate mapping; no unknown edits admitted");
 const native=JSON.parse(input.producerFiles["tools/current_runtime/rankn_f32_dag_single_owner_native3424_v1/contract.json"]);
 const nativeCold=input.producerFiles["tools/current_runtime/rankn_f32_dag_single_owner_native3424_v1/cold.py"];
 const coldLedger=JSON.parse(get("cold-reader-edits.json"));
 const normalized={original:coldLedger.original,current:coldLedger.current,edits:coldLedger.edits.map(x=>({at:x.at,before:x.before,after:x.after,original:x.before_source,current:x.after_source}))};
 need(normalized.edits.length===4,"exact four original readonly cold operations");
 const oldCold=JSON.parse(old("cold-reader-edits.json"));
 need(eq(coldLedger.edits.map(x=>[x.at,x.before,x.after]),oldCold.edits.map(x=>[x.at,x.before,x.after])),"all original readonly transformations retained without new gates or budgets");
 editHelpers.replay(nativeCold,normalized,get("complete-cold-reader.py"));
 need(old("complete-cold-reader.py").replace("d3cc11daf06dad8bc3e325782d016a19eec49507e0f2b610d4a1b85a48cd7faa",native.local_inputs["common.py"].sha256)===get("complete-cold-reader.py"),"whole readonly cold reader only rebased its common pin");
 return{schema:"heptatorch.native22.single-owner.whole-source-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_AND_INVERSE_REVIEW_ONLY",
  complete_file_inputs:fileProof,complete_whole_derivations:inverses,
  complete_fixture_derivation:{original:fixtureLineage.complete_fixture_ledger.original,current:fixtureLineage.complete_fixture_ledger.current,edits:fixtureLineage.complete_fixture_ledger.edits.length,whole_forward_and_both_inverses_equal:true},
  complete_original_protected_definitions:protectedRows,
  exact_original69_ABI_and_Memory_and14fields_preserved:true,original_failure_and_archive_entire_files_preserved:true,
  complete_unchanged_original_op25_reader:identity(newOp),
  historical_created_leaf_reader:identity(historical),current_created_leaf_reader:identity(production),
  historical_reader_and_current_only_source_identity_bridge:true,
  complete_original127_contract_bodies:created,complete_original6_protocol_documents:docs,
  complete_legacy35_contract_bodies:legacy35,complete_legacy48_error_bodies:legacy48,
  closed_coordinate_movement:moved,complete_source_repair_index:identity(input.sourceIndexRaw),
  complete_original_four_readonly_cold_edits:coldLedger,
  whole_new_HIA_source_loaded:false,all_original_source_bodies_against_current_whole_HIA_pending_actual_cold_binding:true,
  Python_AST_or_CodeType_executed:false,Python_source_admission_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
  original202_interoperability:"OPEN",qualification:"HOLD"};
}

function reviewNative22SingleOwnerFixtures(input,identity) {
 const need=(ok,msg)=>{if(!ok)throw Error("native22 fixture review: "+msg);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),clone=x=>JSON.parse(JSON.stringify(x));
 const NS="tests/rankn_f32_dag22_native3424_v1/",p=JSON.parse(input.files[NS+"source-provenance.json"]);
 const fixtureRaw=input.files[NS+"fixtures.json"],fixture=JSON.parse(fixtureRaw),oldRaw=input.originalFiles[NS+"fixtures.json"],old=JSON.parse(oldRaw);
 function blocks(raw){
  const obj=JSON.parse(raw);need(JSON.stringify(obj,null,2)+"\n"===raw,"entire canonical fixture text");
  const marker='\n  "cases": [\n',at=raw.indexOf(marker);need(at>=0&&raw.lastIndexOf(marker)===at,"one complete literal case array");
  let i=at+marker.length;const result=[];
  for(;;){
   while(/\s/.test(raw[i]||""))i++;
   if(raw[i]==="]")break;
   need(raw[i]==="{","complete case starts object");const start=i;let depth=0,string=false,escape=false;
   for(;i<raw.length;i++){
    const c=raw[i];
    if(string){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')string=false;continue;}
    if(c==='"'){string=true;continue;}
    if(c==="{"||c==="[")depth++;
    if(c==="}"||c==="]"){depth--;if(depth===0){i++;break;}}
   }
   need(depth===0&&!string,"entire literal case consumed");const text=raw.slice(start,i);result.push({value:JSON.parse(text),text});
   while(/\s/.test(raw[i]||""))i++;
   if(raw[i]===","){i++;continue;}need(raw[i]==="]","exact case separator");break;
  }
  need(eq(result.map(x=>x.value),obj.cases),"all case rows are fully parsed in source order");return result;
 }
 const currentBlocks=blocks(fixtureRaw),oldBlocks=blocks(oldRaw);
 need(currentBlocks.length===22&&oldBlocks.length===22,"all22 full rows");
 const original17Raw=p.native22_fixture_lineage.complete_original17_fixtures_text,original17=JSON.parse(original17Raw),original17Blocks=blocks(original17Raw);
 need(original17.cases.length===17&&eq(identity(original17Raw),p.native22_fixture_lineage.original17_fixtures_identity),"entire original17 literal fixture and pin");
 const retained=[],allMath=[];
 for(let i=0;i<22;i++){
  const a=old.cases[i],b=fixture.cases[i];
  need(eq(a.recipe,b.recipe)&&eq(a.reference,b.reference),"all22 full mathematical inputs/reference unchanged "+i);
  if(i!==20)need(eq(a,b)&&oldBlocks[i].text===currentBlocks[i].text,"other21 entire literal row unchanged "+i);
  allMath.push({index:i,name:b.recipe.name,recipe:identity(JSON.stringify(b.recipe)),reference:identity(JSON.stringify(b.reference)),whole_previous_draft_row_unchanged:i!==20});
 }
 for(const i of [...Array(15).keys(),16]){
  need(eq(fixture.cases[i],original17.cases[i])&&currentBlocks[i].text===original17Blocks[i].text,"entire original17 retained literal block "+i);
  retained.push({index:i,complete_literal_block:identity(currentBlocks[i].text)});
 }
 const originalCases=p.original17_cases,originalRefs=p.original17_reference_results;
 need(originalCases.length===17&&originalRefs.length===17,"all original source17 cases and exact independent results");
 const planBase=new Function("return ("+p.complete_static_plan_generator+"\n);")();
 const reference=new Function("return ("+p.complete_original_independent_reference+"\n);")();
 for(let i=0;i<17;i++){
  const row=original17.cases[i];
  need(eq(row.recipe,originalCases[i])&&eq(row.reference,originalRefs[i].reference)&&row.recipe.name===originalRefs[i].name,"whole original source case/reference "+i);
  need(eq(planBase(row.recipe,i),row.plan),"all original17 complete unchanged event plans "+i);
 }
 const expectedPositive=clone(originalCases[15]);
 need(eq(expectedPositive.forward_refusal,{name:"third",error:7})&&expectedPositive.backward_not_reached_after_forward_refusal===true,"original case15 boundary remains expected7 and backward unreached");
 expectedPositive.name="f32-three-matmul-shared-c-positive";
 delete expectedPositive.forward_refusal;delete expectedPositive.backward_not_reached_after_forward_refusal;
 expectedPositive.retained_first_cycle=true;expectedPositive.freeing_second_cycle=true;
 expectedPositive.wrong_seed=clone(originalCases[14].wrong_seed);expectedPositive.wrong_seed_expected_error=originalCases[14].wrong_seed_expected_error;
 const positive=p.native22_fixture_lineage.complete_positive_source.complete_derived;
 need(eq(expectedPositive,positive.fixture)&&eq(expectedPositive,fixture.cases[15].recipe)
      &&eq(fixture.cases[15].reference,originalRefs[15].reference),"entire separate shared-C positive and unchanged full numerical reference");
 const coverage=p.native22_fixture_lineage.complete_coverage_source.complete_derived;
 need(coverage.cases.length===6&&coverage.references.length===6&&coverage.derivations.length===6,"all6 original coverage source cases");
 const expectedFields=[["name","operations"],["name","operations"],["name","inputs","operations"],["name","inputs","seed","wrong_seed"],["name","retained_first_cycle","freeing_second_cycle","pre_backward_mutation","backward_expected_error","no_gradient_committed_on_refusal"],[]];
 const coverageProof=[];
 for(let i=0;i<6;i++){
  const d=coverage.derivations[i],base=i===5?originalCases[16]:expectedPositive,forward=clone(base),target=coverage.cases[i];
  need(eq(d.complete_base,base)&&eq(identity(JSON.stringify(base)),d.base_identity)
       &&eq(d.complete_edits.map(x=>x.field),expectedFields[i]),"complete exact coverage base and fields "+i);
  for(const edit of d.complete_edits){
   need(Object.hasOwn(forward,edit.field)===edit.before_present&&(!edit.before_present||eq(forward[edit.field],edit.before)),"coverage whole previous field "+i+":"+edit.field);
   if(edit.after_present)forward[edit.field]=clone(edit.after);else delete forward[edit.field];
  }
  need(eq(forward,target)&&eq(identity(JSON.stringify(target)),d.derived_identity),"complete coverage forward "+i);
  const inverse=clone(forward);
  for(const edit of d.complete_edits.slice().reverse()){
   need(Object.hasOwn(inverse,edit.field)===edit.after_present&&(!edit.after_present||eq(inverse[edit.field],edit.after)),"coverage whole current field for inverse "+i+":"+edit.field);
   if(edit.before_present)inverse[edit.field]=clone(edit.before);else delete inverse[edit.field];
  }
  need(eq(inverse,base),"complete coverage inverse "+i);
  const targetReference=coverage.references[i];need(targetReference.name===target.name,"complete independent reference source role "+i);
  if(i<5){
   let applied=clone(target);
   if(i===3){
    const legacy=p.native22_fixture_lineage.legacy_inline_protocol;
    need(eq(legacy.original_case,target)&&target.freed_backward_expected_error===7,"original coverage3 expected7 remains untouched");
    applied.name=legacy.current_case.name;applied.freed_backward_expected_error=10;
    need(eq(applied,legacy.current_case)&&legacy.complete_independent_original_contract_review.status==="PASS_ORIGINAL_LEGACY_STATUS10_CONTRACT_SOURCE_ONLY","independent earlier normative contract alone derives separate freed10 fixture");
   }
   need(eq(fixture.cases[17+i].recipe,applied)&&eq(fixture.cases[17+i].reference,targetReference.reference),"complete applied native22 added case "+i);
  }else need(eq(target,fixture.cases[16].recipe)&&eq(targetReference.reference,fixture.cases[16].reference),"F64 coverage5 is exactly original case16 and not appended twice");
  coverageProof.push({coverage_index:i,source_case:identity(JSON.stringify(target)),base:identity(JSON.stringify(base)),fields:expectedFields[i],whole_forward_equal:true,whole_inverse_equal:true,appended_native_index:i<5?17+i:null,deduplicated_original_index:i===5?16:null});
 }
 need(new Set(fixture.cases.map(x=>x.recipe.name)).size===22&&fixture.cases[20].recipe.name==="f32-three-matmul-all-rank2-legacy-inline-freed10-contract","22 unique exact named cases");
 const mathematical=[];
 for(let i=0;i<22;i++){
  const ref=reference(fixture.cases[i].recipe);need(eq(ref,fixture.cases[i].reference),"whole independent finite IEEE reference output "+i);
  mathematical.push({index:i,name:fixture.cases[i].recipe.name,complete_reference:ref,identity:identity(JSON.stringify(ref))});
 }
 const changes=[];
 const expectedCase20=clone(old.cases[20].plan);
 const inputNames=Object.keys(fixture.cases[20].recipe.inputs);
 need(eq(inputNames,["a","b","c"]),"exact three source-bound created input roles");
 const queryLabels=new Set(inputNames.flatMap(n=>["input:"+n+":query","input:"+n+":read","input-final-before-release:"+n+":query","input-final-before-release:"+n+":read"]));
 const releaseLabels=new Set(inputNames.map(n=>"release-public:${"+n+"}"));
 for(const e of expectedCase20.complete_noninitial_event_templates){
  const before=clone(e);
  if(queryLabels.has(e.label)){need(e.opcode==="original-dtype/private-aware-202-or-147"&&e.expected_status===0,"only prior successful factory input query/read");e.opcode=147;}
  else if(releaseLabels.has(e.label)){need(e.opcode===202&&e.expected_status===0,"only prior successful factory input release");e.opcode="observed-original147-created-inline-leaf-release147/5";}
  if(!eq(before,e))changes.push({label:e.label,before,after:clone(e)});
 }
 need(changes.length===15&&eq(changes,p.created_leaf_protocol.complete_case20_event_changes)&&eq(expectedCase20,fixture.cases[20].plan),"all and only twelve query/read plus three created-input release events");
 const inversed=clone(expectedCase20);
 for(const change of changes){
  const hits=inversed.complete_noninitial_event_templates.map((x,i)=>[x,i]).filter(([x])=>x.label===change.label);need(hits.length===1&&eq(hits[0][0],change.after),"entire plan event inverse");
  inversed.complete_noninitial_event_templates[hits[0][1]]=clone(change.before);
 }
 need(eq(inversed,old.cases[20].plan),"entire case20 event plan inverse");
 const plans=[],totals={public_frames:0,public_commands:0,refusals:0,owner_observations:0,tensors:0};
 for(let i=0;i<22;i++){
  const row=fixture.cases[i],plan=planBase(row.recipe,i);
  if(i===20){
   const ops=new Set(row.recipe.operations.map(x=>"release-public:${"+x.name+"}"));let opCount=0,qCount=0,rCount=0;
   for(const e of plan.complete_noninitial_event_templates){
    if(ops.has(e.label)){need(e.opcode===202&&e.expected_status===0,"original successful operation release");e.opcode="recognized-legacy-inline-op25-release147/5-or-original202/4";opCount++;}
    if(queryLabels.has(e.label)){need(e.opcode==="original-dtype/private-aware-202-or-147"&&e.expected_status===0,"original successful input query/read");e.opcode=147;qCount++;}
    else if(releaseLabels.has(e.label)){need(e.opcode===202&&e.expected_status===0,"original successful created input release");e.opcode="observed-original147-created-inline-leaf-release147/5";rCount++;}
   }
   need(opCount===3&&qCount===12&&rCount===3,"exact full case20 independent event population");
  }
  need(eq(plan,row.plan)&&plan.complete_noninitial_event_templates.every(x=>x.opcode!==93),"entire reconstructed ordered public event plan "+i);
  for(const k of Object.keys(totals))totals[k]+=plan[k];
  plans.push(plan);
 }
 need(eq(totals,{public_frames:2115,public_commands:2093,refusals:285,owner_observations:2685,tensors:449}),"all22 original planned counts unchanged");
 const semantic=fixture.cases.reduce((n,row)=>n+(row.recipe.forward_refusal?0:1+Number(Object.hasOwn(row.recipe,"wrong_seed"))),0);
 need(semantic===29&&fixture.cases.every(x=>!x.recipe.forward_refusal),"all29 semantic negative reference paths and zero untranslated wire refusal fixtures");
 need(eq(fixture.public_protocol_profile,p.created_leaf_protocol.fixture_profile)
      &&eq(fixture.public_protocol_profile,p.native22_fixture_lineage.legacy_inline_protocol.fixture_profile),"all complete profile consumers match explicit v3");
 return{schema:"heptatorch.native22.single-owner.complete-fixture-review.v1",status:"PASS_COMPLETE_HOSTED22_MATHEMATICS_AND_EVENT_PLANS_ONLY",
  original17_literal_file:identity(original17Raw),old24_fixture:identity(oldRaw),current_fixture:identity(fixtureRaw),
  complete_preserved_original16_literal_rows:retained,complete22_recipe_reference_pins:allMath,complete6_coverage_forward_inverse:coverageProof,
  complete22_independent_finite_reference_replay:mathematical,complete22_ordered_event_plans:plans,
  complete_case20_fifteen_event_changes:changes,complete_case20_plan_forward_and_inverse:true,
  planned_per_cold:totals,planned_native_processes:44,planned_reference_trajectories:22,planned_reference_supervised_processes:1,
  planned_semantic_reference_exceptions:semantic,original17_case15_expected7_preserved:true,all_original_actual_failures_preserved:true,
  original202_interoperability:"OPEN",HIA_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}

function reviewNative22SingleOwnerGate(input,identity,editHelpers) {
 const need=(ok,msg)=>{if(!ok)throw Error("native22 gate review: "+msg);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const NS="tests/rankn_f32_dag22_native3424_v1/",WF=".github/workflows/hia-rankn-f32-dag22-native3424.yml";
 const GATE="tools/current_runtime/rankn_f32_dag_single_owner_native3424_v1";
 const get=n=>input.files[NS+n],old=n=>input.originalFiles[NS+n];
 const c=JSON.parse(get("contract.json")),before=JSON.parse(old("contract.json")),nativeRaw=input.producerFiles[GATE+"/contract.json"],native=JSON.parse(nativeRaw);
 const current={bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"};
 need(eq(identity(nativeRaw),{bytes:45640,sha256:"7a7cc65aff70e3c9428239526a86332e2ad285c4437a0c71569313e926de0136"})
      &&eq(c.source,current)&&eq(c.native_gate.source,current)&&eq(native.candidate,current),"entire new native contract and all current complete source pins");
 need(c.native_gate.namespace===GATE&&c.native_gate.publication_commit==="cbf60a2142ccf4df53cd70bb7b18c9e419b4ffa0"
      &&c.native_gate.source_publication_commit===native.source_publication_commit
      &&native.source_publication_commit==="c5bc57e7899fb8042b5326f9e1acfa76d446209e"
      &&c.native_gate.whole_source_publication_commit==="8ffa529d852dc652e76a7d6beb70858eb715bf0c","exact three distinct new published source/gate heads");
 need(c.baseline_commit===before.baseline_commit&&c.baseline_commit==="efc7dff6c52bcc0021f2aaa618b54f226c55f02d"
      &&native.baseline_commit===c.native_gate.baseline_commit&&native.baseline_commit==="6c31c2b753f923276a2e9138709f6cb3974bcfda"
      &&native.upstream_commit===c.native_gate.upstream_commit&&native.upstream_commit==="f33d8da316de8fdf27b504371f1a5310997ff548","independent reference/native/upstream immutable inputs");
 const sourceFiles=Object.keys(input.files).filter(x=>x.startsWith(NS)).map(x=>x.slice(NS.length));
 need(eq(Object.keys(c.local_inputs).sort(),sourceFiles.filter(x=>x!=="contract.json").sort())&&Object.keys(c.local_inputs).length===23,"entire production namespace exactly23 pinned inputs plus contract");
 for(const [name,pin]of Object.entries(c.local_inputs))need(eq(identity(get(name)),pin),"all complete23 local pins "+name);
 need(eq(Object.keys(c.producer_inputs).sort(),Object.keys(input.producerFiles).sort())&&Object.keys(c.producer_inputs).length===12,"entire12 declared producer sources");
 for(const [path,pin]of Object.entries(c.producer_inputs))need(eq(identity(input.producerFiles[path]),pin),"all complete12 producer pins "+path);
 for(const [name,pin]of Object.entries(native.local_inputs))need(eq(identity(input.producerFiles[GATE+"/"+name]),pin),"original producer local closed pin "+name);
 need(eq(c.source_provenance,c.local_inputs["source-provenance.json"])&&eq(c.native_gate.contract,identity(nativeRaw)),"source provenance and native contract consuming pins");
 for(const k of ["planned_population","reference","supervision_seconds","archive","original_stage_inputs","source_gate_timeout_seconds","original69_ABI","source_check_status","actual_success_status","bounded_qualification_status"])
  need(eq(c[k],before[k]),"all exact original application limits and predicates unchanged "+k);
 for(const [appKey,nativeKey]of [["original_limits","limits"],["source_partition_limits","source_partition_limits"],["native_tool_timeout_seconds","native_tool_timeout_seconds"],["outer_phase_timeout_seconds","outer_phase_timeout_seconds"],["original_toolchain_phase_timeout_seconds","original_toolchain_phase_timeout_seconds"]])
  need(eq(c.native_gate[appKey],before.native_gate[appKey])&&eq(c.native_gate[appKey],native[nativeKey]),"all original producer budgets "+appKey);
 need(c.native_gate.units===native.units&&native.units===62&&native.cold_builds===2&&c.native_gate.cold_builds===2
      &&c.native_gate.compiler_linker_children===native.expected_application_compiler_linker_children&&native.expected_application_compiler_linker_children===126,"exact same62/2/126 source-bound cold census");
 need(eq(c.native_gate.image_paths,["cold/a/native/heptatorch","cold/b/native/heptatorch"]),"both actual cold images consumed unchanged");
 need(c.supervision_seconds.actual_reference===300&&c.planned_population.reference_supervised_numerical_processes===1
      &&c.planned_population.reference_trajectories===22&&c.planned_population.native_processes===44,"one300-second Torch process with22 reference trajectories and44 planned native processes");
 need(c.supervision_seconds.actual_native===1800&&c.source_gate_timeout_seconds===900,"original complete application and source budgets");
 const commonPin=identity(get("common.py")),commonSha=commonPin.sha256;
 need(eq(commonPin,{bytes:11570,sha256:"4436f2cff4d02bd8701882a947ea56449f3a0ea51c37011b6084f9a20a8a4593"}),"whole current application custody module");
 const importPins=[];
 for(const name of ["native.py","reference.py","replay.py","run.py","stage.py","qualify.py","cold_binding.py","check.py"]){
  const matches=[...get(name).matchAll(/^COMMON_SHA = "([0-9a-f]{64})"$/gm)];
  need(matches.length===1&&matches[0][1]===commonSha,"every actual source import is bound to current entire common "+name);
  importPins.push({file:name,common:commonPin});
 }
 for(const name of ["reference.py","run.py","stage.py","qualify.py"])
  need(old(name).replace(before.local_inputs["common.py"].sha256,commonSha)===get(name),"entire original protocol/runtime/qualifier module only updates common pin "+name);
 const oldSource='{"bytes": 11231760, "sha256": "fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"}',newSource='{"bytes": 11231517, "sha256": "a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"}';
 need(old("torch_case.py").split(oldSource).length===2&&old("torch_case.py").replace(oldSource,newSource)===get("torch_case.py"),"entire22 independent Torch math/comparison paths only explicit current source pin changes");
 need(get("check.py").includes('len({path.name')===false,"no accidental alternate loose input census");
 need(get("check.py").includes('{path.name for path in HERE.iterdir()} == set(value["local_inputs"]) | {"contract.json"}'),"source admission rejects hidden local code");
 need(get("check.py").split("created_leaf_reader_controls(created_evidence, memory.Memory)").length===2
      &&get("check.py").split("legacy_inline_reader_controls(legacy_evidence, memory.Memory)").length===2,"existing data controls each called once in source admission");
 for(const name of ["native.py","reference.py","replay.py","run.py","cold_binding.py"])
  need(!get(name).includes("created_leaf_reader_controls(")&&!get(name).includes("legacy_inline_reader_controls("),"no duplicated reader-control runs in real cold/native/reference/replay phases "+name);
 for(const name of ["check.py","cold_binding.py"]){
  need(get(name).includes(GATE)&&!get(name).includes("tools/current_runtime/rankn_f32_dag_native3424_v1"),"current native namespace bound without old producer import "+name);
 }
 need(get("cold_binding.py").includes('registry["status"] == "PASS_COMPLETE_CURRENT3424_DOUBLE_COLD_BUILD_ONLY"')
      &&get("cold_binding.py").includes('original["status"] == "PASS_EXACT_CURRENT3424_DOUBLE_COLD_BUILD_ONLY"')
      &&get("cold_binding.py").includes('cases.validate_legacy_protocol_source(core, legacy_evidence)')
      &&get("cold_binding.py").includes('cases.validate_created_leaf_protocol_source(core, created_evidence)'),"actual full cold registry and whole a0eb contract body binding remain required");
 editHelpers.replay(input.contractDerivation.complete_original,input.contractDerivation.ledger,get("contract.json"));
 need(input.contractDerivation.complete_original===old("contract.json"),"entire old contract is exact inverse base");
 editHelpers.replay(input.workflowDerivation.complete_original,input.workflowDerivation.ledger,input.files[WF]);
 need(input.workflowDerivation.complete_original===input.originalFiles[WF],"entire old24 workflow is exact inverse base");
 editHelpers.replay(input.workflowGeneratorDerivation.complete_original,input.workflowGeneratorDerivation.ledger,input.workflowGenerator);
 need(input.workflowGeneratorDerivation.complete_original===input.originalWorkflowGenerator
      &&eq(identity(input.originalWorkflowGenerator),{bytes:10424,sha256:"562a1914529df0a1fa93266351335de18ec79b283145a9dd587868df5cd22506"})
      &&input.workflowGeneratorDerivation.ledger.edits.length===2,"complete original workflow generator only two closed namespace/root edits");
 const nativeWF=input.producerFiles[native.workflow_path],nw=JSON.parse(nativeWF),wf=JSON.parse(input.files[WF]);
 need(eq(identity(nativeWF),{bytes:25383,sha256:"612ea81a05d1676cd4a37f0de5dd6edf8419badf340ca990dac6e0846096f6cf"}),"entire fixed13-stage new native workflow");
 const generated=new Function("return ("+input.workflowGenerator+"\n);")()(nativeWF,get("contract.json"),get("common.py"),identity);
 need(generated.workflow===input.files[WF],"entire current21-stage workflow regenerated from full new native workflow and exact app contract");
 const steps=wf.jobs.native.steps,original=nw.jobs.native.steps;
 need(steps.length===21&&original.length===13&&wf.jobs.native["timeout-minutes"]===360
      &&wf.concurrency["cancel-in-progress"]===false,"original360-minute budget/no cancellation with13+8 complete stages");
 const preserved=original.slice(1).map((step,i)=>{
  const hits=steps.map((x,j)=>[x,j]).filter(([x])=>eq(x,step));need(hits.length===1,"whole original native stage is preserved once "+step.name);
  return{original_index:i+1,current_index:hits[0][1],name:step.name,complete_step:identity(JSON.stringify(step))};
 });
 need(eq(wf.on.push.paths,["tests/rankn_f32_dag22_native3424_v1/**",WF])&&eq(wf.on.push.branches,["hia/continuation-20261215"]),"exact application-only trigger and original authorized continuation branch");
 need(eq(steps[0],generated.current_checkout)&&eq(generated.original_checkout,original[0]),"complete first checkout transformed only by fixed generator");
 const sourceStep=steps.find(s=>s.name.includes("source-only"))||steps.find(s=>s.run&&s.run.includes("source-admission"));
 need(sourceStep&&sourceStep.run.includes("source-admission")&&generated.complete_app_source_supervisor_script.includes("900"),"complete source-only application gate in original900-second supervisor");
 const application=steps.find(s=>s.run&&s.run.includes('/run.py"')&&s.run.includes('--private-root "$F32DAG22_PRIVATE"'));
 need(application&&application.env.F32DAG3424_ROOT==="${{ runner.temp }}/hia-current3424-single-owner-native"
      &&application.run.includes('--source "$F32DAG3424_ROOT/admission" --cold "$F32DAG3424_ROOT/cold"'),"same actual new source/cold evidence directory consumed by app");
 need(steps.every(s=>!s.env||!("F32DAG3424_ROOT"in s.env)||s.env.F32DAG3424_ROOT==="${{ runner.temp }}/hia-current3424-single-owner-native"),"no application alias points at old native evidence");
 need(eq(Object.keys(generated.complete_application_pin_map).sort(),[...Object.keys(c.local_inputs).map(n=>NS+n),NS+"contract.json","tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"].sort()),"all23 local inputs, contract and original custody source preflight pinned");
 for(const [path,pin]of Object.entries(generated.complete_application_pin_map)){
  if(path.startsWith(NS))need(eq(pin,identity(input.files[path])),"every complete actual preflight application file "+path);
  else need(eq(pin,{bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"}),"entire unchanged original custody implementation");
 }
 const archive=steps.find(s=>s.name==="Archive all attempted application frames whole Owners private inputs and original failures");
 need(archive&&archive.if==="always()"&&steps.filter(s=>s.uses&&s.uses===original[11].uses).length===2,"both whole native and application evidence archives retained even on failure");
 need(c.candidate_native===null&&c.actual_native_run===null&&c.actual_reference_run===null&&c.runtime_qualified===false&&c.full_pytorch_rewrite_complete===false
      &&c.qualification==="HOLD"&&c.scope.original202_interoperability==="OPEN","no current source/native/Torch qualification inferred");
 need(eq(c.known_actual_source_boundaries.slice(0,before.known_actual_source_boundaries.length),before.known_actual_source_boundaries)
      &&c.known_actual_source_boundaries.at(-2).actual_complete_case_status==="FAIL"
      &&c.known_actual_source_boundaries.at(-1).current_a0eb_execution_inferred===false,"all prior actual failures and explicit historical fe13 success remain separate");
 return{schema:"heptatorch.native22.single-owner.complete-gate-review.v1",status:"PASS_COMPLETE_CURRENT_SOURCE_CONTRACT_WORKFLOW_INTERFACES_ONLY",
  application_contract:identity(get("contract.json")),original_native_contract:identity(nativeRaw),
  source_publication:c.native_gate.whole_source_publication_commit,source_gate_publication:c.native_gate.source_publication_commit,native_gate_publication:c.native_gate.publication_commit,
  complete_local_inputs:c.local_inputs,complete_native_producer_inputs:c.producer_inputs,complete_original_reference_stage_inputs:c.original_stage_inputs,
  complete_import_pins:importPins,complete_original_limits:c.native_gate.original_limits,complete_original_partition_limits:c.native_gate.source_partition_limits,
  complete_original_supervision_seconds:c.supervision_seconds,original_source_gate_timeout_seconds:c.source_gate_timeout_seconds,
  original62_units_two_cold126_children:true,complete_planned_application_population:c.planned_population,complete_original_reference_predicates:c.reference,
  original_native_workflow:identity(nativeWF),current_application_workflow:identity(input.files[WF]),
  complete_original_native_stage_preservation:preserved,complete_current_step_roster:steps.map((s,i)=>({index:i,name:s.name,identity:identity(JSON.stringify(s))})),
  complete_current_application_pin_map:generated.complete_application_pin_map,
  complete_contract_inverse:{original:input.contractDerivation.ledger.original,current:input.contractDerivation.ledger.current,edits:input.contractDerivation.ledger.edits.length,whole_forward_and_both_inverses_equal:true},
  complete_workflow_inverse:{original:input.workflowDerivation.ledger.original,current:input.workflowDerivation.ledger.current,edits:input.workflowDerivation.ledger.edits.length,whole_forward_and_both_inverses_equal:true},
  complete_workflow_generator_inverse:{original:input.workflowGeneratorDerivation.ledger.original,current:input.workflowGeneratorDerivation.ledger.current,edits:2,whole_forward_and_both_inverses_equal:true},
  whole_actual_source_and_cold_reports_required:true,whole_native_transport_Owner_argv_env_EOF_and14fields_required:true,
  all44_native_processes_and22_Torch_trajectories_pending:true,original202_interoperability:"OPEN",
  Python_executed:false,HIA_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}

function reviewCompleteNative22SingleOwner(input,identity,editHelpers) {
 const source=reviewNative22SingleOwnerSources(input,identity,editHelpers);
 const fixtures=reviewNative22SingleOwnerFixtures(input,identity);
 const gate=reviewNative22SingleOwnerGate(input,identity,editHelpers);
 return {schema:"heptatorch.native22.single-owner.complete-author-review.v1",
  status:"PASS_COMPLETE_SOURCE_CONTRACT_PLAN_WORKFLOW_REVIEW_ONLY",
  current_source:{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"},
  complete_source:source,complete_fixture:fixtures,complete_gate:gate,
  scope:"Complete hosted source review and finite independent mathematical reference replay. Python admission, HIA, compiler, native processes and Torch are not executed here.",
  original17_namespace_case15_and_all_failures_unchanged:true,
  original202_interoperability:"OPEN",qualification:"HOLD"};
}
