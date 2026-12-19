function reproduceMain3722SourceGateDraft(input,U) {
  const checks=[];
  const need=(ok,label,details)=>{if(!ok)throw Error("main3722 source preparation: "+label);checks.push({label,passed:true,...(details===undefined?{}:{details})});};
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  for(const [key,want]of Object.entries(input.pins))need(equal(U.identity(input.sources[key]),want),"whole fixed input "+key,want);
  function derive(key){
    let raw=input.sources["original_"+key];const ledger=input.derivations[key];
    need(equal(U.identity(raw),ledger.original),"entire original "+key);
    for(const row of ledger.edits){
      need(row.before&&row.after&&raw.split(row.before).length===2&&raw.indexOf(row.before)===row.at&&equal(U.identity(raw),row.original),"exact whole edit context "+key+"/"+row.label);
      raw=raw.slice(0,row.at)+row.after+raw.slice(row.at+row.before.length);
      need(equal(U.identity(raw),row.derived),"whole intermediate identity "+key+"/"+row.label);
    }
    need(raw===input.sources[key]&&equal(U.identity(raw),ledger.derived),"whole generated "+key);
    let global=raw,coordinate=raw;
    for(const row of [...ledger.edits].reverse()){
      need(global.split(row.after).length===2&&coordinate.slice(row.at,row.at+row.after.length)===row.after,"complete inverse context "+key+"/"+row.label);
      global=global.replace(row.after,row.before);coordinate=coordinate.slice(0,row.at)+row.before+coordinate.slice(row.at+row.after.length);
    }
    need(global===input.sources["original_"+key]&&coordinate===global,"both entire original sources restored "+key);
    return raw;
  }
  const compose=derive("compose"),source=derive("source"),lock=JSON.parse(input.sources.lock),published=JSON.parse(input.sources.published_composition);
  const fields=/SOURCE_FIELDS = \([\s\S]*?\)\n/.exec(input.sources.original_source)?.[0];
  need(fields&&source.includes(fields),"original eight SOURCE_FIELDS kept byteexact");
  const wholeFn=(s,n)=>{const start=s.indexOf("def "+n+"(");need(start>=0,"whole function exists "+n);const rem=s.slice(start+1),next=/^def \w+\(/m.exec(rem);return s.slice(start,next?start+1+next.index:s.length);};
  need(wholeFn(source,"originals")===wholeFn(input.sources.original_source,"originals"),"entire original cold and supervisor loader, including original checks");
  for(const code of [compose,source])need(code.includes('"'+input.pins.common.sha256+'"')&&code.includes('if _common_path.read_bytes() != _common_raw:'),"whole new common pin and unchanged postimport custody");
  need(!source.includes('def original_parent(')&&!source.includes("parent.admit(")&&!source.includes("532")&&!compose.includes("532"),"independent ordinary source without previous retained admission/closure transfer");
  need(equal(lock.complete_derivation,published.complete_derivation)&&equal(lock.source,published.source)&&equal(lock.parent,published.parents.main),"all32 complete original source stages copied without edits");
  need(lock.functions===3722&&lock.parent_functions===3692&&lock.unchanged_original_functions===3690&&lock.complete_derivation.length===32,"exact current original/changed/addition populations");
  need(equal(lock.changed_functions,["backward_command","gradient_assign"])&&lock.added_functions.length===30&&new Set(lock.added_functions).size===30,"two whole replacements and thirty unique appended names");
  for(let i=0;i<32;i++){
    const row=lock.complete_derivation[i],previous=i?lock.complete_derivation[i-1].derived:lock.parent;
    need(equal(previous,row.original)&&row.derived.bytes===row.original.bytes-row.before.length+row.after.length,"actual recorded stage identity chain and complete byte arithmetic "+i);
    need(/^[\x00-\x7f]*$/.test(row.before+row.after)&&row.after.startsWith("fn "+row.name+"(")&&row.after.endsWith("\nend\n"),"whole ASCII named HIA body "+i);
    need(row.kind===(i<2?"replace":"append")&&(i<2?row.before.length>0:row.before===""&&row.offset_in_stage===row.original.bytes),"fixed replace/append semantics "+i);
  }
  need(equal(lock.complete_derivation.at(-1).derived,lock.source),"last actual whole stage equals fixed3722");
  const directory=JSON.parse(input.sources.parent_directory),parentIndex=JSON.parse(input.sources.parent_index),sourceIndex=JSON.parse(input.sources.source_index);
  need(lock.parent_index.path==="reports/main3692_exact_recovery_v1/source-v1/stages/main3692/source-index.json"&&equal(U.identity(input.sources.parent_index),{bytes:lock.parent_index.bytes,sha256:lock.parent_index.sha256}),"correct published complete parent index path and whole bytes");
  for(const [name,idx]of [["parent_parts",parentIndex],["source_parts",sourceIndex]]){
    let offset=0;need(lock[name].length===idx.parts.length&&idx.parts.length===4,"four ordered fixed parts "+name);
    lock[name].forEach((row,i)=>{
      need(row.ordinal===i&&row.offset===offset&&row.blob===idx.parts[i].blob&&row.bytes===idx.parts[i].bytes&&row.sha256===idx.parts[i].sha256,"entire source part metadata "+name+"/"+i);
      if(name==="parent_parts"){const actual=directory.find(x=>x.path===row.path);need(actual&&actual.sha===row.blob&&actual.size===row.bytes,"published actual parent part path "+i);}
      offset+=row.bytes;
    });need(offset===(name==="parent_parts"?lock.parent.bytes:lock.source.bytes),"whole recorded part extent "+name);
  }
  const originalOwner=lock.Owner;
  need(originalOwner.bytes===19708&&originalOwner.sha256==="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"&&Object.keys(lock.Owner_imports).length===19&&lock.Owner_defined_functions===10,"complete original19-import Owner, no selected retained Owner graft");
  for(const [name,sig]of Object.entries(lock.Owner_imports))need(equal(sig[2],[...sig[2]].sort()),"original Python signature sorted effect encoding "+name);
  for(const fragment of ['source.count(before) == 1','source.find(before) == at','at == len(source)','global_inverse.count(after) == 1','coordinate_inverse[at:at+len(after)] == after','global_inverse == coordinate_inverse == parent','joined_parts(inputs, lock["source_parts"], common.SOURCE) == source','current["signatures"][name] == previous["signatures"][name]','structure.check_function(name, body)','ssa.LIMIT == 2047','calls.check_calls(','source-admission.parts/index.json'])need(compose.includes(fragment),"full whole composition acceptance retained: "+fragment);
  need(source.includes("builder.check_sources(manifest, directory, bind_file)")&&source.includes('parsed["imports"].items()')&&source.includes("total_calls += len(targets)")&&source.includes('external_calls += sum(target.decode("ascii") not in parsed["definitions"] for target in targets)'),"independent original whole source checker and actual unit call census");
  need(source.includes('external_calls < contract["source_call_prediction"]["linker_original_relocation_limit"] == 32768')&&!source.includes('external_calls <= contract["source_call_prediction"]'),"original strict relocation prediction boundary");
  need(source.includes('identity(manifest_raw) == plan["manifest_identity"]'),"compatible manifest identity is the actual complete original manifest");
  for(const fragment of ['old.check_receipt(receipt, directory)','receipt["timeout_seconds"] == 1800','"--check-only"','complete_original_source_check=source_fields','complete_result_path="main-composition/source-admission.json"','all_complete_report_fields_verified=True','composition["complete_original_body_checks"] == body_checks','inputs.facts[str(Path(path).absolute())] == expected'])need(source.includes(fragment),"current source/proof exact interface: "+fragment);
  const persist=wholeFn(compose,"save_report_with_parts");
  need(persist.includes('save(output / "source-admission.json", report)')&&!persist.includes("    save_report_with_parts(output, report)"),"whole report persists once before sidecars, without helper recursion");
  need(compose.slice(compose.indexOf("def compose(")).includes("    save_report_with_parts(output, report)"),"actual composition invokes complete report custody");
  for(const fragment of ['end = min(offset + 900000, len(original))','while end < len(original) and (original[end] & 192) == 128:','raw.decode("utf-8")','type(row["ordinal"]) is int','type(row["offset"]) is int','b"".join(assembled) == report_raw','read(output / "source-admission.json") == (original, original_fact)'])need(compose.includes(fragment),"complete bounded UTF8 report sidecar invariant: "+fragment);
  need(input.final_plan===null,"no unfrozen partition or claimed unit feasibility");
  return {schema:"heptatorch.main_ordinary3722.source-gate-preparation-review.v1",status:"PASS_SOURCE_PREPARATION_ONLY_FINAL_PARTITION_PENDING",checks:checks.length,complete_checks:checks,files:[{path:input.namespace+"/compose.py",content:compose},{path:input.namespace+"/source.py",content:source},{path:input.namespace+"/source-lock.json",content:input.sources.lock}],source:lock.source,parent:lock.parent,complete_source_derivations:input.derivations,final_partition_received:false,whole_source_loaded:false,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}