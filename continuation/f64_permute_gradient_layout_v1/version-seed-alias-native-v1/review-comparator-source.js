function reviewActualPressureComparator(I,B,H) {
  const checks=[];
  const need=(ok,label,detail=null)=>{if(!ok)throw Error("pressure comparator SOURCE: "+label);checks.push({label,detail});};
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const sorted=x=>Array.from(new Set(x)).sort();
  const read=p=>{const raw=B[p.blob_sha];need(typeof raw==="string","whole input present "+p.path);const got=H.identity(raw);need(eq(got,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"three whole identities "+p.path);return raw;};
  const source={};for(const [role,pin] of Object.entries(I.roles))source[role]=read(pin);
  const fn=(raw,name)=>{const m=new RegExp("^def "+name+"\\(","m").exec(raw);need(!!m,"actual definition "+name);const rest=raw.slice(m.index+1);const q=rest.search(/^def |^class |^if __name__/m);return raw.slice(m.index,q<0?raw.length:m.index+1+q);};
  function masked(raw){
    let out=raw.split(""),i=0,state=null,triple=false;
    while(i<raw.length){
      const c=raw[i];
      if(state!==null){
        if(c==="\\"){out[i]=" ";if(i+1<raw.length){out[i+1]=raw[i+1]==="\n"?"\n":" ";i+=2;}else i++;continue;}
        const end=triple?state.repeat(3):state;
        if(raw.slice(i,i+end.length)===end){for(let k=0;k<end.length;k++)out[i+k]=" ";i+=end.length;state=null;triple=false;continue;}
        out[i]=c==="\n"?"\n":" ";i++;continue;
      }
      if(c==="#"){while(i<raw.length&&raw[i]!=="\n"){out[i]=" ";i++;}continue;}
      if(c==="'"||c==='"'){state=c;triple=raw.slice(i,i+3)===c.repeat(3);let n=triple?3:1;for(let k=0;k<n;k++)out[i+k]=" ";i+=n;continue;}
      i++;
    }
    need(state===null,"all Python source string literals terminate");
    return out.join("");
  }
  function dictKeys(raw,needle){
    const at=raw.indexOf(needle);need(at>=0,"actual dict writer "+needle);
    const start=raw.indexOf("(",at+needle.lastIndexOf("dict")),mask=masked(raw);
    let depth=1,seg=start+1,keys=[],i=start+1;
    for(;i<mask.length&&depth;i++){
      const c=mask[i];
      if("([{".includes(c))depth++;
      else if(")]}".includes(c))depth--;
      if((c===","&&depth===1)||depth===0){const part=mask.slice(seg,i).trim();if(part){const m=/^([A-Za-z_]\w*)\s*=(?!=)/.exec(part);need(!!m,"explicit keyword in complete dict writer",part.slice(0,80));keys.push(m[1]);}seg=i+1;}
    }
    need(depth===0,"complete actual dict extent "+needle);
    return keys;
  }
  const assign=(raw,varname)=>Array.from(raw.matchAll(new RegExp("\\b"+varname+"\\[\"([^\"]+)\"\\]\\s*=(?!=)","g"))).map(x=>x[1]);
  const C=source.comparator,S=source.suite,N=source.native,R=source.reference,D=source.main_driver,A=source.native_adapter;
  const declarations={};
  for(const name of I.closed_declarations){const a=C.indexOf(name+" = frozenset(("),b=C.indexOf("))",a);need(a>=0&&b>a,"closed field declaration "+name);declarations[name]=sorted(Array.from(C.slice(a,b).matchAll(/"([^"]+)"/g)).map(x=>x[1]));}
  const compareSet=(left,right,label)=>need(eq(sorted(left),sorted(right)),label,{fields:sorted(left)});
  const suite=fn(S,"run_suite"),one=fn(S,"run_case"),snap=fn(S,"snapshot"),rel=fn(S,"relation"),op=fn(S,"backward_observation"),err=fn(S,"error_record");
  compareSet(declarations.SUITE_FIELDS,[...dictKeys(suite,"report = dict("),...assign(suite,"report")],"closed successful suite fields from actual producer");
  compareSet(declarations.CASE_FIELDS,[...dictKeys(one,"row = dict("),"empty_after_case"],"closed required case fields from actual producer");
  compareSet([...declarations.CASE_FIELDS,...declarations.CASE_OPTIONAL],[...dictKeys(one,"row = dict("),...assign(one,"row").filter(x=>x!=="complete_final_primary_error")],"all successful case fields classified; failure-only record rejected");
  compareSet([...declarations.SNAPSHOT_FIELDS,...declarations.NATIVE_SNAPSHOT_FIELDS,...declarations.TORCH_SNAPSHOT_FIELDS],
    [...dictKeys(snap,"observation = dict("),...assign(snap,"observation").filter(x=>x!=="error")],"all actual snapshot fields explicitly classified");
  compareSet(declarations.METADATA_FIELDS,dictKeys(snap,'observation["complete_original_metadata"] = dict('),"all complete actual native metadata fields classified");
  compareSet(declarations.RELATION_FIELDS,[...dictKeys(rel,"result = dict("),...assign(rel,"result")],"every actual relation field classified");
  compareSet([...declarations.ERROR_FIELDS,"original_native_status","original_native_opcodes"],
    [...dictKeys(err,"result = dict("),...assign(err,"result")],"complete original exception fields retained");
  compareSet([...declarations.OPERATION_FIELDS,...declarations.PREDICTION_FIELDS,
    "return_type","return_repr","complete_original_error","actual_original_native_57_refusal",
    "complete_failed_request_Owner_unchanged","dependent_repeat_skipped"],
    [...dictKeys(op,"operation = dict("),...assign(op,"operation").filter(x=>x!=="observation_error"),...assign(one,"operation")],
    "all completed actual operation fields classified without prediction oracle");
  compareSet(declarations.CLEANUP_FIELDS,[...dictKeys(one,"action = dict("),...assign(one,"action").filter(x=>x!=="error")],"complete actual cleanup fields classified independently");
  compareSet([...declarations.QUERY_FIELDS,"snapshot_label"],[...dictKeys(one,"query = dict("),...assign(one,"query")],"all actual gradient query fields classified");
  need(N.includes("def load_context(args, label):")&&R.includes("def load_context(args, reference):"),"actual two original context signatures");
  need(N.includes("def validate_child(context, value, child_out, side, manifest_fact):")&&R.includes("def validate_child(context, row, value, process_dir, child_out, argv):"),"actual two distinct child-validator signatures");
  need(D.includes("def verify_process(base,adapter,env,directory,receipt,argv,root):"),"actual unchanged process reader ABI");
  for(const text of [
    'N.load_context(N_args, "pressure16_semantic_native")',
    "reference = R.load_context(R_args, False)",
    "fixture_sha256=args.main_fixture_sha256",
    'context["N"].validate_child(C, child, child_out, side, manifest["fact"])',
    'context["R"].validate_child(C, rechecked, child, process_dir, child_out, argv)',
    'D.verify_process(C["C"], C["adapter"], C["env"], process_dir, runner, argv, context["root"])',
    'same(rechecked, row, "complete original case readbacks and all original private11 custody fields")'
  ])need(C.includes(text),"actual original API call text",text);
  need((C.match(/N\.load_context\(/g)||[]).length===1&&(C.match(/R\.load_context\(/g)||[]).length===1,"one independent context call each");
  need(C.includes('"pressure16_semantic_native"')&&R.includes('"seed_alias_reference_original_adapter"')
    &&D.includes('"frontend_"+label+"_original_adapter"'),"disjoint original registered namespace roots");
  for(const text of ['runner["timeout_seconds"] == 600','runner["stdout_EOF"] is True','runner["stderr_EOF"] is True',
     'runner["forced_cleanup"] is False','runner["terminated_process_groups"] == []',
     '"exact-PID-starttime-and-pidfd-signals"','"strict_cross_backend_comparison_performed"']){
    need(C.includes(text),"retained exact original process/scope predicate",text);
  }
  need(fn(R,"validate_child").includes('context["private"].read(')
    &&fn(C,"validate_reference_collection").includes('context["R"].validate_child('),"actual unchanged private11 path retained");
  need(R.includes('def checkpoint(self,label):\n        return None'),"actual original Torch checkpoint is None");
  need(A.includes('def _capture_locked(self, label):')&&A.includes('row["receipt_file"] = C.write(')
    &&A.includes('writer_snapshot=writer, file=journal_fact'),"actual native checkpoint and original receipt shapes");
  need(C.includes('C.whole')===false,"custody uses source-bound Inputs readers rather than a replacement original reader");
  const project=fn(C,"project_operation");
  need(project.includes('for key in ("label", "operation", "retain_graph", "explicit_seed", "status", "outcome")')
    &&project.includes('for key in ("return_type", "return_repr", "dependent_repeat_skipped")'),
    "prediction/exception/Owner metadata excluded only under explicit field contract");
  need(!C.includes(".backward(")&&!C.includes(".permute(")&&!C.includes(".square(")
    &&!C.includes("import torch")&&!C.includes("immutable_mathematical_existing_plus_pullback"),
    "no Tensor operation or mathematical pullback oracle in comparator source");
  need(C.includes('native_physical_storage_hex_observed_per_snapshot=False')
    &&C.includes("physical_bytes_reconstructed_from_logical_values=False")
    &&C.includes('len(physical) == row["storage_bytes"] <= 65536'),"physical length only with complete Torch bytes preserved");
  need(C.includes('value in ("float64", "torch.float64")')
    &&C.includes('case_local_storage_equivalence_class=storage_classes[row["storage_key"]]'),
    "only explicit dtype spelling and per-case storage equivalence normalization");
  need(C.includes('same(row["owner_before"]["owner"], row["owner_after"]["owner"]')
    &&C.includes('event["opcodes"] == frame["opcodes"] == [57]'),"real failed57 joins complete original Owner and event proof");
  need(C.includes('len(closed_labels) == len(set(closed_labels)) and set(closed_labels) == set(owned_labels)')
    &&C.includes('explicit_seed_close_returned=bool(explicit)'),"per-side complete cleanup without wrapper-id comparison");
  for(const text of ['pairs=64, cross_backend_pairs=32, native_cold_pairs=16, reference_cold_pairs=16',
    'full_PyTorch_qualification=False','native_numeric_qualification=False',
    'raise SemanticDifference(', 'raise primary',
    'write_whole(out/"comparison-terminal.json", terminal)',
    'emit_complete_json("actual16-complete-shared-observable-comparison", raw)']){
    need(C.includes(text),"complete verdict population and failure retention",text);
  }
  const mask=masked(C),stack=[];const close={")":"(","]":"[","}":"{"};
  for(let i=0;i<mask.length;i++){const x=mask[i];if("([{".includes(x))stack.push(x);else if(x in close)need(stack.pop()===close[x],"balanced Python source delimiter",i);}
  need(stack.length===0,"all Python source delimiters closed (not a CPython compile claim)");
  const actualN=fn(C,"validate_native_collection"),actualR=fn(C,"validate_reference_collection");
  need(actualN.indexOf('evidence["complete_original_collection_report"]')<actualN.indexOf("check_original_custody(")
    &&actualR.indexOf('evidence["complete_original_collection_report"]')<actualR.indexOf("check_original_custody("),
    "complete original reports retained before a custody rejection");
  return {
    schema:"heptatorch.permute-version.actual16-comparator.source-review.v1",
    status:"SOURCE_REVIEW_ONLY_NO_ACTUAL_COMPARISON",
    comparator:I.roles.comparator,source_inputs:I.roles,checks,check_count:checks.length,
    complete_actual_success_field_sets:declarations,
    source_only:true,CPython_executed:false,actual_Torch:false,actual_native:false,
    complete_actual_observations_read:false,full_PyTorch_qualification:false,native_numeric_qualification:false,
    original_source_bodies_rewritten:false,branch_ref_changed:false
  };
}
