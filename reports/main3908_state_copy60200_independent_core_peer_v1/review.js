async function reviewStateCopyCoreBoundary(fixed, readWhole, U, gitBlobSha) {
  const checks=[], texts=Object.create(null), reads=[];
  function need(ok,label,details=null){checks.push({label,passed:!!ok,details});if(!ok)throw Object.assign(new Error(label),{complete_checks:checks});}
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  for(let at=0;at<fixed.inputs.length;at+=4){
    const batch=fixed.inputs.slice(at,at+4);
    const settled=await Promise.allSettled(batch.map(p=>readWhole(p)));
    for(let j=0;j<batch.length;j++){
      const p=batch[j],r=settled[j];
      need(r.status==="fulfilled","whole SOURCE return "+p.role);
      const raw=r.value; need(typeof raw==="string","whole SOURCE text "+p.role);
      const id=U.identity(raw);
      need(id.bytes===p.bytes&&id.sha256===p.sha256&&gitBlobSha(raw,U)===p.blob_sha,"complete SOURCE identity "+p.role);
      texts[p.role]=raw; reads.push({...p,observed:id});
    }
  }
  const core=JSON.parse(texts.core), boundary=JSON.parse(texts.boundary), contract=JSON.parse(texts.contract);
  const lock=JSON.parse(texts.source_lock), functions=Object.create(null);
  function definitions(raw,pin){
    for(const m of raw.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\bentry\([^\n]*\)[^\n]*\n[\s\S]*?^end\n/gm)){
      const body=m[0], name=m[1], row={name,pin,offset:m.index,identity:U.identity(body),body};
      if(functions[name])need(functions[name].body===body,"unique whole function "+name);
      else functions[name]=row;
    }
  }
  for(const p of fixed.inputs.filter(p=>p.role.startsWith("provider_")||p.role==="owners"))definitions(texts[p.role],p);
  need(boundary.complete_bodies.length===46,"exact46 complete helper bodies");
  const selected=[];
  for(const row of boundary.complete_bodies){
    const p=fixed.inputs.find(p=>p.blob_sha===row.pin.blob_sha);
    need(!!p,"whole provider available "+row.name);
    const source=texts[p.role];
    need(source.slice(row.offset,row.end)===row.complete_body,"exact source offset/end "+row.name);
    need(same(U.identity(row.complete_body),row.identity),"complete helper identity "+row.name);
    need(functions[row.name]?.body===row.complete_body,"actual entry definition "+row.name);
    need(lock.complete_inputs.some(x=>x.blob_sha===p.blob_sha&&x.bytes===p.bytes&&x.sha256===p.sha256),"original source-lock provider "+row.name);
    selected.push({name:row.name,provider:p,offset:row.offset,end:row.end,identity:row.identity});
  }
  need(boundary.complete_original_owners.complete_text===texts.owners,"whole unchanged original Owner");
  need(boundary.complete_original_entry_unit.complete_text===core.before,"whole old command and entry unit");
  let restored=core.after;
  const edits=[[core.new_exports,core.old_exports],[core.added_import_declarations,""],[core.kernels,""],[core.router,core.old_command],[core.previous_command,""]];
  for(const [after,before] of edits){need(after.length>0&&restored.split(after).length===2,"unique exact inverse "+checks.length);restored=restored.replace(after,before);}
  need(restored===core.before,"complete unit inverse exact");
  need(core.previous_command===core.old_command.replace("fn command(","fn state_copy60200_previous_command("),"only original command definition renamed");
  const allNew=[...core.kernels.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\bentry\([^\n]*\)[^\n]*\n[\s\S]*?^end\n/gm)];
  need(allNew.length===8&&allNew.map(x=>x[0]).join("")===core.kernels,"eight whole added kernel bodies");
  const names=new Set(allNew.map(x=>x[1]));const body=n=>functions[n]?.body||allNew.find(x=>x[1]===n)?.[0];
  const calls=raw=>[...raw.matchAll(/"function":"([^"]+)"/g)].map(x=>x[1]);
  const contains=(n,parts)=>parts.forEach((s,i)=>need(body(n)?.includes(s),"whole function predicate "+n+"/"+i));
  need(same(calls(body("state_copy60200_copy_words")),["taddr","taddr","typed_load","typed_store"]),"copy loop exact four calls and argument ordering");
  contains("state_copy60200_copy_words",["call(v13,v14,v18)","call(v13,v15,v18)","call(v13,v19,v16)","call(v13,v20,v16,v21)"]);
  contains("state_copy60200_tensor",['"function":"state_copy60200_layout"','"function":"version_can_bump"',"branch v17 choose",'"function":"bump_version"',"branch v25 commit"]);
  need(body("state_copy60200_tensor").indexOf('"function":"version_can_bump"')<body("state_copy60200_tensor").indexOf('"function":"state_copy60200_copy_words"'),"Version preflight precedes first data write");
  need((body("state_copy60200_tensor").match(/"function":"bump_version"/g)||[]).length===1,"single shared Version bump including self/empty");
  contains("state_copy60200_command",['"function":"public_node"',"call(v50,v54,v53)",'{"value":192}']);
  need(!/owner\.|buffer\.new|buffer\.try_new/.test(core.kernels),"no allocation or ownership transfer in new kernel bodies");
  const copyMutations=[...body("state_copy60200_copy_words").matchAll(/"function":"([^"]+)"/g)].map(x=>x[1]);
  need(!copyMutations.some(x=>/alloc|retain|release|version|putw|graph/.test(x)),"data loop has no descriptor/Version/AD metadata mutation");
  contains("typed_store",["object_address","buffer.store",'{"value":1}']);
  need(!body("typed_store").includes('"function":"terror"'),"typed store no ordinary failure-status branch");
  contains("object_address",['{"value":9223372036854775808}','{"value":139264}',"so_data_base"]);
  contains("so_state_header",['"function":"so_state_size"',"buffer.len",'{"value":139264}']);
  contains("so_state_size",['{"value":65536}','{"value":1073741824}']);
  contains("rankn_previous_public_node",["resolve_handle","so_tensor_live",'{"value":192}','{"value":304}']);
  contains("so_tensor_live",["so_storage_live","so_version_live",'{"value":232}']);
  contains("scalar_previous_typed_descriptor",['"function":"alloc"','{"value":216}','{"value":224}']);
  contains("rankn_make_descriptor",['"function":"so_storage_live"','{"value":9223372036854775808}','{"value":232}',"int.mul.wrap(offset_g80,width_g80)"]);
  contains("rankn_checked_linear_offset",["int.div","int.rem"]);
  contains("rankn_clone_common_available",["so_storage_live",'{"value":232}',"dtype_width"]);
  contains("version_can_bump",['{"value":224}',"so_version_live",'{"value":18446744073709551615}']);
  contains("bump_version",["version_can_bump","so_version_live","so_uput",'{"value":16}']);
  contains("so_saved_check",["so_saved_live","so_version_live",'{"value":32}','{"value":16}',"compare.ne"]);
  contains("clone_state",["buffer.copy_range","so_state_migrate"]);
  contains("step_impl",["make_trial","ordinary_status","branch ok commit","owner.drop(trialf)","ret(originalf,resultf)","semantic_commit","ret(cnext,semantic_error_result)"]);
  contains("make_trial",["buffer.try_new","clone_state"]);
  need(texts.observer.includes('s.need(bytes(expected) == after.raw'),"whole Owner output comparison, not selected field summary");
  need(texts.observer.includes('struct.pack_into("<Q", expected, at, version)'),"whole mutation comparison contains exact shared Version word");
  need(texts.run.includes("exact_refusal=False")&&texts.run.includes("stale-original-Saved-refused"),"stale-Saved semantic error is not misreported as ordinary exact rollback");
  need(texts.run.includes('run.O.mutation_only(')&&texts.run.includes('before.tensor(gradient) == after.tensor(gradient)'),"actual future full mutation and retained-gradient predicates");
  need(texts.owned_entry.includes('[command, (999,)]')&&texts.owned_entry.includes('after == before["bytes"]'),"future late ordinary error compares complete original Owner bytes");
  need(texts.owned_entry.includes('for cap in (0, 31, 32, 63):')&&texts.owned_entry.includes('"self-overflow"'),"future output-capacity and self/empty Version-overflow cases retained");
  need(texts.public.includes("return destination")&&texts.public.includes("session._handle(source)"),"public thin adapter returns same Python object and uses same-session handle gate");
  need(texts.main_tensor.includes("tensor._session is not self")&&texts.main_tensor.includes("tensor._released"),"whole original session operand/lifetime gate retained");
  need(texts.main_nn.includes("class Parameter(Tensor)")&&texts.main_nn.includes("commands = [(19, handle)]")&&texts.main_nn.includes("(90, reference(1), 1)"),"original Parameter detach-and-leaf source pattern matches future test");
  need(contract.native_execution_enabled===false&&contract.actual_source_qualification===null&&contract.actual_native_image===null,"native and actual qualification disabled");
  need(contract.semantics.rank_min===0&&contract.semantics.rank_max===4&&same(Object.keys(contract.semantics.dtypes),["0","1","2","4","5","6"]),"fixed rank and raw same-dtype domain");
  const claims=fixed.findings.map(x=>({...x,sources:x.functions.map(n=>({name:n,identity:U.identity(body(n)),provider:functions[n]?.pin||fixed.inputs.find(p=>p.role==="core")}))}));
  need(claims.length===9,"nine explicitly scoped manual source conclusions");
  return JSON.stringify({schema:"heptatorch.state-copy60200.independent-core-boundary-review.v1",status:"PASS_FINITE_SOURCE_CORE_BOUNDARY_ONLY",complete_checks:checks,checks:checks.length,complete_source_reads:reads,complete46_helper_bindings:selected,new_kernel_functions:allNew.map(x=>({name:x[1],identity:U.identity(x[0]),calls:calls(x[0])})),complete_inverse:{before:U.identity(core.before),restored:U.identity(restored),after:U.identity(core.after),exact:true},findings:claims,scope:{valid_original_Owner_required:true,arbitrary_private_corruption:false,ordinary_error_rollback_only:true,original_retained_Saved_semantic_commit_preserved:true,all_recursive_HIA_closure_claimed:false,full_author_package_admitted:false,CPython_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,actual_payload_reads:0,START_created:0,refs_written:0}},null,2)+"\n";
}