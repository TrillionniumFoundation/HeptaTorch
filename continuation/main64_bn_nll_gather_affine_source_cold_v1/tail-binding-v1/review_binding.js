(function createTailReview(H){
  const FIXED={
  "input": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/tail-binding-v1/review-input.json",
    "blob_sha": "c6ef905a4ab68166ece7286396fdbc81d7d5beac",
    "bytes": 14077,
    "sha256": "efbbfcea9954e39a50a3ff69ca7ecd2dcb802f00f7c42f553a511e53483ad2a7"
  },
  "deriver": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/tail-authoring-v1/derive_cold_outer.js",
    "blob_sha": "4fa8bc537f73bf2eb7a57c7d77342e27dd1b5989",
    "bytes": 43398,
    "sha256": "9d45e8c45aaaaad63999652cdff7c49724218d19cad7cdba79b2674d161164eb"
  },
  "contract": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/tail-authoring-v1/forward-inverse-contract.json",
    "blob_sha": "a11e91c9d2b073b0833bad0540b255bd5be7896f",
    "bytes": 19699,
    "sha256": "0968f8fc2bcec21ed292a7bc7b75a1f491f3efcabc016b2e268e94883a9d37b1"
  }
};
  function same(a,b){if(a===b)return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return JSON.stringify(x)===JSON.stringify(y)&&x.every(k=>same(a[k],b[k]));}
  function identity(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  async function complete(IO,firstDerivation){
    const checks=[],readback=[];
    function need(v,label){if(!v)throw Error("tail review: "+label);checks.push(label);}
    async function read(p,role,max=4<<20){
      need(p&&typeof p.path==="string"&&p.path.length>0&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=max,"bounded physical pin "+role);
      const raw=await IO.read(p);need(typeof raw==="string"&&same(H.identity(raw),identity(p)),"complete three identities "+role);
      readback.push({role,pin:p});return raw;
    }
    const inputRaw=await read(FIXED.input,"review input"),I=JSON.parse(inputRaw);
    const deriverRaw=await read(FIXED.deriver,"whole actual deriver"),contractRaw=await read(FIXED.contract,"whole forward-inverse contract"),C=JSON.parse(contractRaw);
    need(same(I.program,FIXED.deriver)&&same(I.contract,FIXED.contract)&&same(C.program,FIXED.deriver),"exact authoring authorities");
    need(same(I.upstream,C.actual_upstream)&&same(I.before,C.fixed_before),"fixed true upstream and old sources");
    // The sealed replay entry uses review(), which always derives. The separate
    // first-result verifier checks the author's one already completed derivation.
    const result=firstDerivation===undefined?await Function("return ("+deriverRaw+"\n)")()(IO,H,I.upstream):firstDerivation;
    need(result&&result.status==="DERIVED_UNPUBLISHED_COLD_OUTER_SOURCE_BINDING"&&Array.isArray(result.artifacts)&&result.artifacts.length===6,"one complete small binding result");
    const expected={...I.after,derivation:I.derivation.logical};
    need(same(result.pins,expected),"all six derived identities exactly equal sealed outputs");
    const D=result.derivation;
    need(D.static_check_count===55168&&D.complete_small_read_roster.length===29,"fixed complete authoring census");
    const newRaw={};
    for(const [role,p]of Object.entries(I.after)){
      const raw=await read(p,"bound "+role),a=result.artifacts.find(a=>a.pin.path===p.path);
      need(a&&same(a.pin,p)&&a.raw===raw,"whole actual output exact derived bytes "+role);newRaw[role]=raw;
    }
    const manifestRaw=await read(I.derivation.physical_manifest,"tail complete D manifest",1<<20),m=JSON.parse(manifestRaw);
    need(m.schema==="heptatorch.complete-utf8-parts.v1"&&m.encoding==="utf-8"&&m.logical_path===I.derivation.logical.path&&same(m.whole_identity,identity(I.derivation.logical)),"tail complete D identity/path");
    need(m.whole_body_created_as_single_Git_blob===false&&I.derivation.whole_body_created_as_single_Git_blob===false&&m.part_count===6&&m.parts.length===6&&same(m.parts,I.derivation.parts),"all six actual D parts, no logical blob GET");
    const texts=[];let offset=0;const seen=new Set();
    for(let i=0;i<m.parts.length;i++){
      const row=m.parts[i];
      need(row.ordinal===i+1&&row.byte_offset===offset&&!seen.has(row.pin.path)&&row.pin.bytes>0&&row.pin.bytes<=400000,"ordered complete bounded D part "+i);
      seen.add(row.pin.path);texts.push(await read(row.pin,"tail D part "+(i+1),400000));offset+=row.pin.bytes;
    }
    const whole=texts.join(""),da=result.artifacts[5];
    need(offset===m.whole_identity.bytes&&same(H.identity(whole),m.whole_identity)&&whole===da.raw&&same(JSON.parse(whole),D),"all reconstructed D bytes equal independent complete derivation");
    const upstreamReady=JSON.parse(await read(I.upstream_ready,"complete actual upstream READY"));
    need(same(upstreamReady.execution,Object.fromEntries(Object.entries(I.upstream).filter(([k])=>k!=="derivation_manifest"))),"upstream READY real five execution roles");
    need(same(upstreamReady.source_authority,D.source_authority)&&same(upstreamReady.complete_derivation.physical_manifest,I.upstream.derivation_manifest)&&same(upstreamReady.after_counts,D.source_census),"upstream READY source/census/D binding");
    need(same(upstreamReady.original_object_domain.counts,D.original_object_domain_from_complete_descriptors.counts),"same full original52 domain");

    const QI=JSON.parse(newRaw.QI),W=JSON.parse(newRaw.W);
    need(same(QI.program,I.after.Q)&&same(W.programs.cold,I.after.Q)&&same(W.programs.workflow,I.after.Outer)&&same(W.programs.preflight,I.after.PF)&&same(W.inputs.cold,I.after.QI),"all actual tail program/input relationships");
    need(QI.file_count===1045&&QI.python_count===144&&QI.full_file_bytes===133139549&&W.file_count===1068&&W.python_count===161&&W.full_file_bytes===134124710,"actual complete runtime descriptor metrics");
    for(const [name,v]of [["QI",QI],["W",W]]){
      need(Array.isArray(v.files)&&v.files.length===v.file_count&&v.files.filter(p=>p.path.endsWith(".py")).length===v.python_count&&v.files.reduce((n,p)=>n+p.bytes,0)===v.full_file_bytes,"whole runtime arithmetic "+name);
      const paths=v.files.map(p=>p.path);need(new Set(paths).size===paths.length&&same(paths,[...paths].sort()),"unique sorted exact paths "+name);
      const empty=v.files.filter(p=>p.bytes===0);
      need(empty.length===2&&empty.every(p=>same(identity(p),H.identity(""))),"two original exact empty fixtures "+name);
    }
    need(same(QI.budget,W.budget)&&same(QI.budget,D.preserved.complete_Q_budget)&&same(W.budget,D.preserved.complete_W_budget),"whole original budgets preserved");
    need(W.role_count===536&&W.emission_roles.length===536&&W.priority_roles.length===209&&W.required_success_whole_roles.length===25&&W.console_bytes===2097152,"whole original evidence population");
    need(same(QI.limits,D.preserved.limits)&&Object.keys(QI.limits).length===14&&same(W.retained_files,QI.retained_files)&&QI.retained_files.length===68,"all14/all68");
    need(QI.build_scope.functions===4400&&QI.build_scope.blocks===44503&&QI.build_scope.instructions===207236&&QI.build_scope.units===64&&QI.build_scope.external_calls===24044&&QI.build_scope.original_whole_unit_objects===22,"actual sealed4400 counts and22 original objects");
    need(same(D.original_object_domain_from_complete_descriptors.counts,{original_units:52,current_units:64,unchanged_original_objects:22,changed_original_units:30,new_units:12,without_original_object_equality:42,omitted_original_units:0}),"complete22/30/12/42 partition");
    need(Object.values(D.program_derivations).every(d=>d.whole_inverse_equal===true)&&Object.values(D.input_derivations).every(d=>d.whole_inverse_equal===true),"full program/input inverses included and checked by deriver");
    need(same(Object.fromEntries(Object.entries(D.program_derivations).map(([k,v])=>[k,v.edits.length])),{Q:17,Outer:6,PF:6}),"all29 literal edits");
    need(D.input_derivations.QI.fields.length===16&&D.input_derivations.W.fields.length===10,"all26 complete JSON fields");
    need(Object.values(D.complete_function_identity).reduce((n,v)=>n+v.unchanged.length,0)===35&&Object.values(D.complete_function_identity).reduce((n,v)=>n+v.count,0)===40,"35 of40 whole original definitions unchanged");
    const roster=[...D.complete_small_read_roster,...readback],unique=new Map();
    for(const row of roster){const key=row.pin.path+"@"+row.pin.blob_sha;if(!unique.has(key))unique.set(key,row.pin);}
    return{
      schema:"heptatorch.four-component-tail-complete-small-review.v1",
      status:"PASS_COMPLETE_SMALL_BINDING_DERIVATION_AND_WHOLE_OUTPUT_READBACK",
      author_relationship:"native_activation authored this tail and earlier Batch/M interfaces; independent peer is reported separately.",
      inputs:FIXED,upstream:I.upstream,upstream_ready:I.upstream_ready,
      execution:I.after,derivation:I.derivation,
      checks:{derivation:D.static_check_count,output_verification:checks.length,total:D.static_check_count+checks.length},
      whole_small_reads:{logical_count:roster.length,logical_bytes:roster.reduce((n,r)=>n+r.pin.bytes,0),unique_count:unique.size,unique_bytes:[...unique.values()].reduce((n,p)=>n+p.bytes,0),roster},
      complete_source_census:D.source_census,
      original_object_domain_counts:D.original_object_domain_from_complete_descriptors.counts,
      original_object_names:D.original_object_domain_from_complete_descriptors.original_object_names,
      runtime:I.runtime,complete_function_identity:D.complete_function_identity,
      preserved:D.preserved,inventory_path_correction:D.inventory_path_correction,
      exact_full_program_and_JSON_inverses:true,
      metadata_only_scope:true,declared_runtime_bodies_whole_read:false,
      source_constructor_or_source_reader_executed:false,
      Python_or_native_executed:false,closed_entry_replayed:false,
      actual_duration_or_memory_fit_measured:false,
      physical_object_stack_image_qualification_transferred:false,
      actions_logs_artifacts_or_refs_touched:false,
      check_labels:checks,pending:D.pending
    };
  }
  return{
    review:async IO=>complete(IO,undefined),
    verifyFirstDerivation:async(IO,result)=>{if(result===undefined)throw Error("first derivation required");return complete(IO,result);}
  };
})
