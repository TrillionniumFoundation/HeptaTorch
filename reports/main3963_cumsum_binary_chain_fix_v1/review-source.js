function reviewCumsumBinaryChainSuccessor(input,U,G,T){
 const rows=[],checks=[];const need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,rows};throw e;}};
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const same=(raw,p,label)=>{const got=identity(raw);for(const key of["blob_sha","bytes","sha256"])need(got[key]===p[key],label+"/"+key);};
 const old=input.original_component,next=input.current_component,fix=input.fix;
 need(old.schema==="heptatorch.unified3960.tracked-f64-cumsum.function-component.v2"&&next.schema==="heptatorch.unified3960.tracked-f64-cumsum.function-component.v3","exact immutable component layers");
 need(old.edit_count===47&&next.edit_count===48&&next.source_only&&next.native_executed===false&&next.CPython_executed===false&&next.Torch_executed===false,"source-only successor with one explicit added edit");
 need(old.replacements.length===next.replacements.length&&next.replacements.length===6&&old.additions.length===next.additions.length&&next.additions.length===3,"same nine-function component population");
 const headers={},originalBodies={};
 for(const[name,row]of Object.entries(input.providers)){const parsed=T.parse("hia-asm.v1 hepta.hia.program.v8 provider\n"+row.complete_body,false),p=parsed.rows[0];need(parsed.rows.length===1&&p.name===name,"whole original provider body "+name);same(row.complete_body,row.identity,"original provider "+name);headers[name]=p.ABI;originalBodies[name]=row.complete_body;}
 const saved=input.original_saved,whole=input.original_saved_unit;
 need(whole.slice(saved.offset,saved.end)===saved.body,"entire newly called saved checker from its unchanged original unit offset");
 same(saved.body,saved.identity,"original saved provider");
 const sp=T.parse("hia-asm.v1 hepta.hia.program.v8 saved_provider\n"+saved.body,false).rows[0];
 need(sp.name==="f64binaryad_saved_check","new provider is original dual-Saved checker");headers[sp.name]=sp.ABI;
 const currentParsed=T.parse("hia-asm.v1 hepta.hia.program.v8 candidate\n"+Object.values(next.body_map).join(""),false);
 need(currentParsed.rows.length===9,"all nine current whole bodies parsed");
 for(const r of currentParsed.rows)headers[r.name]=r.ABI;
 let edits=0;const allRows=[...next.replacements,...next.additions];
 for(const row of allRows){
  const after=row.complete_after||row.complete_body,before=row.complete_before||(row.derived_from?originalBodies[row.derived_from]:next.new_F64_pullback_initial_body);
  const oldrow=[...old.replacements,...old.additions].find(x=>x.name===row.name);
  need(!!oldrow&&next.body_map[row.name]===after,"complete body map "+row.name);
  need(row.name==="f64ad_chain_check"||JSON.stringify(row)===JSON.stringify(oldrow),"all eight other full rows unchanged "+row.name);
  let current=before;
  for(const edit of row.edits){
   same(current,edit.complete_before,"edit input "+row.name);
   need(Number.isSafeInteger(edit.offset)&&edit.offset>=0&&current.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"exact complete literal forward "+row.name);
   current=current.slice(0,edit.offset)+edit.after+current.slice(edit.offset+edit.before.length);
   same(current,edit.complete_after,"edit output "+row.name);edits++;
  }
  need(current===after,"complete final implementation "+row.name);
  for(const edit of [...row.edits].reverse()){
   need(current.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"exact literal inverse "+row.name);
   current=current.slice(0,edit.offset)+edit.before+current.slice(edit.offset+edit.after.length);
   same(current,edit.complete_before,"inverse full body "+row.name);
  }
  need(current===before,"whole original function recovered "+row.name);
  const parsed=currentParsed.rows.find(x=>x.name===row.name);
  need(JSON.stringify(parsed.ABI)===JSON.stringify(row.ABI),"complete typed ABI "+row.name);
  for(const called of parsed.calls)need(!!headers[called],"declared complete provider "+row.name+"/"+called);
  rows.push({name:row.name,before:row.complete_before?identity(before):null,after:identity(after),ABI:parsed.ABI,complete_calls:parsed.calls,complete_block_count:parsed.blocks,complete_instruction_count:parsed.instructions,edits:row.edits.length,whole_inverse:true});
 }
 need(edits===48,"all48 whole-body forward and reverse edits");
 const chain=next.body_map.f64ad_chain_check,prior=old.body_map.f64ad_chain_check;
 same(prior,fix.before_identity,"prior chain");same(chain,fix.after_identity,"fixed chain");
 const e=fix.edits[0];
 need(fix.edits.length===1&&chain.slice(0,e.offset)+e.before+chain.slice(e.offset+e.after.length)===prior,"exact single-edit complete-chain inverse");
 need(chain.slice(0,e.offset)===prior.slice(0,e.offset)&&chain.slice(e.offset+e.after.length)===prior.slice(e.offset+e.before.length),"every original nonbinary branch and statement unchanged");
 need(saved.body.includes('"function":"graph_saved_check"')&&saved.body.includes('{"value":280}')&&saved.body.includes('{"value":288}')&&saved.body.includes('{"value":328}')&&saved.body.includes('{"value":5}'),"entire original saved body retains both slots, freed flag and original error");
 return{schema:"heptatorch.cumsum-binary-chain.complete-source-review.v1",status:"PASS_COMPLETE_COMPONENT_SOURCE_ONLY",
 checks:checks.length,complete_checks:checks,complete_functions:rows,complete_headers:headers,total_edits:48,
 actual_native:false,actual_CPython:false,actual_Torch:false,global64_graph_recomputed:false,
 previous_known_blocker_preserved:true,whole_original_component_preserved:true};
}
