function repairOptimizer3924ReferencePopulation(input,U,G){
  const checks=[];const enc=x=>JSON.stringify(x,null,2)+"\n";
  const identify=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
  function need(ok,label){if(!ok)throw Error("reference population: "+label);checks.push({label,passed:true});}
  function read(row,label){need(typeof row.text==="string"&&["blob_sha","bytes","sha256"].every(k=>identify(row.text)[k]===row.pin[k]),"complete "+label);return row.text;}
  const runBefore=read(input.run,"original joint runner");
  need(input.run.pin.blob_sha==="eebc82cdcc2d91458eca9ceaea68984ecabc3372","exact original unresolved reference collector");
  let run=runBefore;const edits=[];
  function replace(oldText,newText,label){
    const offset=run.indexOf(oldText);
    need(offset>=0&&run.indexOf(oldText,offset+1)<0,"unique "+label);
    edits.push({ordinal:edits.length,offset,before:oldText,after:newText,label});
    run=run.slice(0,offset)+newText+run.slice(offset+oldText.length);
  }
  replace('                C.need(reference_report["status"]=="PASS_COMPLETE_OPTIMIZER3924_PUBLIC15_FIXED_REFERENCE"\n                    and [r["id"] for r in reference_report["cases"]]==spec["shared_scenarios"],\n',
    '                C.need(reference_report["status"]=="PASS_COMPLETE_OPTIMIZER3924_PUBLIC15_FIXED_REFERENCE"\n                    and type(reference_report["cases"]) is list\n                    and type(reference_report["case_outputs"]) is list\n                    and len(reference_report["case_outputs"])==len(reference_report["cases"])==15\n                    and len(spec["shared_scenarios"])==len(set(spec["shared_scenarios"]))==15\n                    and [r["id"] for r in reference_report["cases"]]==spec["shared_scenarios"],\n',
    "exact complete15 reference result and output populations before zip");
  replace('                for fact,row in zip(reference_report["case_outputs"],reference_report["cases"]):\n                    C.need(C.decode(inputs.read(fact["path"],fact["identity"]))==row,\n',
    '                for ordinal,(fact,row) in enumerate(zip(reference_report["case_outputs"],reference_report["cases"])):\n                    expected_path=child/"cases"/(str(ordinal).zfill(2)+"-"+spec["shared_scenarios"][ordinal]+".json")\n                    C.need(type(fact) is dict and fact["path"]==str(expected_path)\n                        and C.whole(expected_path,fact["identity"])[1]==fact,\n                        "ordered whole reference case path and original physical receipt")\n                    C.need(C.decode(inputs.read(expected_path,fact["identity"]))==row,\n',
    "all ordered original case files and seven physical fields");
  let inverse=run;
  for(const edit of edits.slice().reverse()){need(inverse.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"runner exact inverse coordinate");inverse=inverse.slice(0,edit.offset)+edit.before+inverse.slice(edit.offset+edit.after.length);}
  need(inverse===runBefore,"whole joint runner inverse");
  const indexBefore=JSON.parse(read(input.index,"original derivation index"));
  need(input.parts.length===indexBefore.parts.length&&input.parts.length===2,"two original bounded source parts");
  const oldParts=input.parts.map((row,i)=>{const raw=read(row,"original source part"+i);need(["blob_sha","bytes","sha256"].every(k=>row.pin[k]===indexBefore.parts[i][k]),"original index piece"+i);return raw;});
  const oldRaw=oldParts.join("");
  need(["blob_sha","bytes","sha256"].every(k=>identify(oldRaw)[k]===indexBefore.whole[k]),"entire old19-row derivation");
  const ledger=JSON.parse(oldRaw);need(enc(ledger)===oldRaw,"original complete JSON encoding");
  const matches=ledger.rows.filter(row=>row.path===input.run.pin.path&&row.current);
  need(matches.length===1&&matches[0].after.complete_utf8===runBefore,"one exact current runner derivation");
  const target=matches[0],oldRows=ledger.rows.map(row=>enc(row));
  const oldNative=enc(ledger.unchanged_complete_files);
  target.after={...identify(run),complete_utf8:run};
  target.complete_edits.push(...edits.map((edit,i)=>({...edit,ordinal:target.complete_edits.length+i})));
  need(ledger.rows.length===19&&ledger.rows.filter((r,i)=>enc(r)!==oldRows[i]).length===1,"one of19 rows changed");
  need(enc(ledger.unchanged_complete_files)===oldNative,"all unchanged native bodies retain original complete pins");
  let total=0;
  for(const row of ledger.rows){
    let forward=row.before.complete_utf8;
    for(const [ordinal,edit] of row.complete_edits.entries()){
      need(edit.ordinal===ordinal&&forward.slice(edit.offset,edit.offset+edit.before.length)===edit.before,"complete source forward "+row.label+"/"+ordinal);
      forward=forward.slice(0,edit.offset)+edit.after+forward.slice(edit.offset+edit.before.length);
    }
    need(forward===row.after.complete_utf8,"whole source forward "+row.label);
    let back=forward;
    for(const edit of row.complete_edits.slice().reverse()){
      need(back.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"complete source inverse "+row.label+"/"+edit.ordinal);
      back=back.slice(0,edit.offset)+edit.before+back.slice(edit.offset+edit.after.length);
    }
    need(back===row.before.complete_utf8,"whole source inverse "+row.label);
    total+=row.complete_edits.length;
  }
  need(total===118,"all116 existing edits plus2 narrow reference edits");
  const ledgerRaw=enc(ledger),pieces=[],partPins=[];
  for(let offset=0;offset<ledgerRaw.length;offset+=600000){
    const ordinal=pieces.length,raw=ledgerRaw.slice(offset,offset+600000),path=indexBefore.parts[ordinal].path;
    pieces.push({path,text:raw,pin:identify(raw)});
    partPins.push({ordinal,offset,path,...identify(raw)});
  }
  need(pieces.length===2,"two complete bounded successor parts");
  const index={...indexBefore,whole:identify(ledgerRaw),parts:partPins,complete_edits:118};
  const indexRaw=enc(index),contractBefore=read(input.contract,"original public contract"),contract=JSON.parse(contractBefore);
  const runPin=identify(run),indexPin=identify(indexRaw);
  contract.production_files[input.run.pin.path]=runPin;
  contract.production_files[input.index.pin.path]=indexPin;
  for(const part of pieces)contract.production_files[part.path]=part.pin;
  contract.complete_derivation={path:input.index.pin.path,...indexPin};
  const contractRaw=enc(contract);
  const oldContract=JSON.parse(contractBefore),changed=Object.keys(oldContract.production_files).filter(path=>enc(oldContract.production_files[path])!==enc(contract.production_files[path]));
  need(changed.length===4&&changed.includes(input.run.pin.path)&&changed.includes(input.index.pin.path),"exact runner and3 source-derivation pins");
  const rollback=JSON.parse(contractRaw);
  rollback.production_files=oldContract.production_files;
  rollback.complete_derivation=oldContract.complete_derivation;
  need(enc(rollback)===contractBefore,"whole public contract inverse and no semantic change");
  const wfBefore=read(input.workflow,"original42 workflow");
  const oldSha=input.contract.pin.sha256,newSha=identify(contractRaw).sha256;
  need(wfBefore.split(oldSha).length===3,"two exact old public contract workflow coordinates");
  const wf=wfBefore.split(oldSha).join(newSha);
  need(wf.split(newSha).join(oldSha)===wfBefore,"whole workflow only two hash lines inverse");
  const afters=[{path:input.run.pin.path,pin:runPin,text:run},{path:input.index.pin.path,pin:indexPin,text:indexRaw},...pieces,
    {path:input.contract.pin.path,pin:identify(contractRaw),text:contractRaw}];
  const beforeRows=[input.run,input.index,...input.parts,input.contract];
  return {schema:"heptatorch.optimizer3924.reference-population-source-repair.v1",
    status:"PASS_COMPLETE_SOURCE_REPAIR_NOT_NATIVE",complete_checks:checks,
    complete_two_runner_edits:edits,complete_before:beforeRows,
    complete_after:afters,complete_workflow_before:input.workflow,
    complete_workflow_after:{path:input.workflow.pin.path,pin:identify(wf),text:wf},
    complete_old_derivation:identify(oldRaw),complete_new_derivation:identify(ledgerRaw),
    logical_aggregate_created:false,current_rows:19,current_edits:118,
    original_native_bodies_changed:false,math_comparison_changed:false,
    actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};
}