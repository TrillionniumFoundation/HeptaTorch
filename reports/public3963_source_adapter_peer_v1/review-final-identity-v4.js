function reviewPublic3963FinalIdentityClosure(U,G){
 const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 const p3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 return async function review(I,readRaw){
  const checks=[],reads=[],cache={};
  const check=(ok,label)=>{if(!ok)throw Error("public3963 final identity peer: "+label);checks.push({label,pass:true});};
  async function get(p,role){
   check(p&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=900000,"bounded physical input "+role);
   let raw,mode;if(Object.prototype.hasOwnProperty.call(cache,p.blob_sha)){raw=cache[p.blob_sha];mode="verified_in_review_reuse";}else{raw=await readRaw(p);mode="complete_reader_callback";cache[p.blob_sha]=raw;}
   check(typeof raw==="string"&&same(id(raw),p3(p)),"whole source identity "+role);
   reads.push({role,pin:p,mode});return raw;
  }
  const cp=JSON.parse(await get(I.checkpoint,"historical stable66 checkpoint"));
  const wf=await get(I.final_workflow,"final exact workflow"),actRaw=await get(I.final_activation_contract,"final exact activation contract"),act=JSON.parse(actRaw);
  const wd=JSON.parse(await get(I.final_workflow_inverse,"complete final workflow literal inverse"));
  const metadata=JSON.parse(await get(I.final_metadata_inverse,"complete final metadata inverses"));
  const completeDerivations=[];
  async function inverse(row,expectedBefore,expectedAfter,afterRaw){
   const before=row.before.complete_utf8,after=row.after.complete_utf8;
   check(typeof before==="string"&&typeof after==="string","both complete literal before/after "+row.path);
   check(same(id(before),p3(row.before))&&same(id(after),p3(row.after)),"complete before/after bytes Git SHA "+row.path);
   check(same(p3(row.before),p3(expectedBefore))&&same(p3(row.after),p3(expectedAfter)),"exact fixed parent/current identities "+row.path);
   check(before===await get(expectedBefore,"original physical before "+row.path),"original complete before independently available "+row.path);
   check(after===afterRaw,"final after equals actual physical source "+row.path);
   let forward=before;
   for(const [n,e] of row.complete_edits.entries()){
    check(e.ordinal===n&&Number.isSafeInteger(e.offset)&&e.offset>=0&&forward.slice(e.offset,e.offset+e.before.length)===e.before,"complete forward edit "+row.path+"#"+n);
    forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);
   }
   check(forward===after,"complete whole forward "+row.path);
   let backward=after;
   for(const e of row.complete_edits.slice().reverse()){
    check(backward.slice(e.offset,e.offset+e.after.length)===e.after,"complete reverse edit "+row.path+"#"+e.ordinal);
    backward=backward.slice(0,e.offset)+e.before+backward.slice(e.offset+e.after.length);
   }
   check(backward===before,"complete whole inverse "+row.path);
   completeDerivations.push({path:row.path,before:p3(row.before),after:p3(row.after),edits:row.complete_edits.length,complete_forward_equal:true,complete_inverse_equal:true});
  }
  check(wd.path===I.final_workflow.path&&wd.before.path===".github/workflows/hia-public-training3960-native.yml","original and new workflows explicit");
  await inverse(wd,wd.before,I.final_workflow,wf);
  check(Array.isArray(metadata)&&metadata.length===2,"exact two complete metadata derivations");
  const stable=Object.fromEntries(cp.stable_production.map(row=>[row.path,row]));
  const publicPath=I.public_namespace+"/contract.json",publicRow=stable[publicPath];
  const expectedPaths=[publicPath,I.final_activation_contract.path];
  check(same(metadata.map(x=>x.path),expectedPaths),"complete public and activation contracts only");
  for(const row of metadata){
   const current=row.path===publicPath?publicRow.after:I.final_activation_contract;
   const parent=row.path===publicPath?publicRow.complete_source_parent:I.parent_activation_contract;
   await inverse(row,parent,current,row.path===publicPath?await get(current,"stable public contract"):actRaw);
  }
  check(cp.stable_production.length===66&&new Set(cp.stable_production.map(x=>x.path)).size===66,"exact66 stable identities retain independent checkpoint");
  check(same(cp.not_yet_final_paths.slice().sort(),[I.final_activation_contract.path,I.final_workflow.path].sort()),"only two checkpoint pending paths receive final identities");
  const lines=wf.split("\n"),runs=[];
  for(let i=0;i<lines.length;i++){
   const m=/^( *)run: *\| *$/.exec(lines[i]);if(!m)continue;
   const keyIndent=m[1].length;let j=i+1;
   while(j<lines.length&&(lines[j].trim()===""||/^ */.exec(lines[j])[0].length>keyIndent))j++;
   const body=lines.slice(i+1,j),nonempty=body.filter(x=>x.trim()!=="");
   check(nonempty.length>0,"nonempty literal run "+(runs.length+1));
   const indent=Math.min(...nonempty.map(x=>/^ */.exec(x)[0].length));
   check(indent>keyIndent,"literal indentation "+(runs.length+1));
   const script=body.map(x=>x.trim()===""?"":x.slice(indent)).join("\n").replace(/\n*$/,"")+"\n";
   check(/^[\x00-\x7f]*$/.test(script),"literal run ASCII character census "+(runs.length+1));
   check(script.length<=21000,"unchanged maximum run scalar boundary "+(runs.length+1));
   runs.push({ordinal:runs.length+1,line:i+2,characters:script.length,identity:id(script)});
   i=j-1;
  }
  check([...wf.matchAll(/^        run:/gm)].length===runs.length,"all run keys are covered literal scalars");
  check(same(runs,wd.complete_run_scalar_census),"whole final script census equals saved exact proof");
  check(Math.max(...runs.map(x=>x.characters))===wd.maximum_run_characters&&wd.maximum_run_characters===20886,"final maximum exact20886");
  check(wd.original_dtype_steps_whole_unchanged===32&&wd.original_native_steps===42&&wd.additional_cumsum_steps===1,"original dtype steps and separate new gate stated");
  check(wd.actual_CPython===false&&wd.actual_native===false&&wd.actual_Torch===false&&wd.source_and_image_qualification_transferred===false,"workflow derivation never claims actual execution");
  check(act.native_image===null&&act.native_qualification_granted===false,"final contract still no numerical or native qualification");
  check(act.additional_native_gate.original_public_cases===135&&act.additional_native_gate.original_public_comparisons===270&&act.additional_native_gate.additional_cases===126&&act.additional_native_gate.additional_comparisons===252&&act.additional_native_gate.actual_additional_cases===0,"original and additional populations are separate pending obligations");
  const gatePin=act.dependencies.cumsum_gate_contract,binderPin=act.dependencies.cumsum_image_binder;
  check(gatePin&&wf.includes(gatePin.sha256),"final workflow pins exact Aux gate contract");
  check(wf.includes(act.dependencies.cumsum_image_binding.sha256),"final workflow pins exact separate image binding");
  const gate=JSON.parse(await get(gatePin,"Aux final contract dependency identities only"));
  check(same(gate.module_roles.image,binderPin)&&same(gate.production_files[binderPin.path],p3(binderPin)),"Aux pinned contract owns exact full image-binder dependency");
  return {schema:"heptatorch.public3963.final-two-file-identity-peer.v1",status:"PASS_COMPLETE_FINAL_IDENTITY_AND_LITERAL_INVERSES_ONLY",complete_checks:checks,checks:checks.length,complete_reads:reads,complete_derivations:completeDerivations,complete_final_run_scalar_census:runs,complete_stable66_pin_map:cp.stable_production.map(r=>({path:r.path,pin:r.after})),complete_final_two_pins:[I.final_activation_contract,I.final_workflow],aux_gate_scope:"DEPENDENCY_IDENTITIES_ONLY_AUX_OWNS_DYNAMIC_GATE_REVIEW",actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};
 };
}
