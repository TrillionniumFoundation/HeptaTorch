function reviewR5PermuteRuntimeSuccessor(I,B,R,U){
  const checks=[],rows=[];
  function need(ok,label,kind="SOURCE"){if(!ok)throw Error(label);checks.push({label,passed:true,classification:kind});}
  const H=JSON.parse(B.hia_component),P=JSON.parse(B.case_plan),S=JSON.parse(B.support),E=JSON.parse(B.entry_evidence),T=JSON.parse(B.fixed_torch);
  const get=n=>H.complete_replacements.find(x=>x.name===n).complete_after;
  const gate=get("to_command"),tensor=get("sd_permute_tensor"),source=get("f64permview_source_v1"),relation=get("f64permview_relation_v1"),valid=get("f64permview_valid_v1"),accumulate=get("f64permview_accumulate_v1");
  const command=S.functions.find(x=>x.name==="sd_permute_command"),dispatch=E.complete_functions.find(x=>x.name==="f64_previous_to_command"),wire=E.complete_source_files.find(x=>x.role==="wire");
  need(H.complete_replacements.length===6&&H.complete_additions.length===0,"six HIA replacements and no additions");
  for(const r of H.complete_replacements)for(const k of ["blob_sha","bytes","sha256"])need(U.identity(r.complete_after)[k]===r.after[k],"complete actual HIA "+r.name+" "+k);
  need(command.complete_body===E.complete_functions.find(x=>x.name==="sd_permute_command").complete_body,"two physical evidence sources agree on complete command");
  need(gate.includes('other_permute_command:bool = compare.ne(v19,permute_opcode)')&&gate.includes('rejected_half:bool = bool.and(v84,other_f64_command)'),"F64 116 exception with old half guard");
  need(dispatch.complete_body.includes('v7:u64 = const() {"value":116}')&&dispatch.complete_body.includes('{"function":"sd_permute_command"}'),"116 actual dispatch target");
  need(wire.complete_body.includes("end = 32 + 64 * len(commands)")&&wire.complete_body.includes("words.append(end + len(data)); data.extend(word.data)")&&wire.complete_body.includes("struct.pack('<8Q', *words, *([0] * (8 - len(words))))"),"payload offset and zero-padded eight-word commands");
  need(command.complete_body.includes('v8:u64 = const() {"value":16}')&&command.complete_body.includes('v11:u64 = const() {"value":24}')&&command.complete_body.includes('v401:u64 = call(v376,v397,v381,v398,v399,v400) {"function":"sd_permute_tensor"}'),"actual axis_count/payload fields and tensor invocation");
  need(tensor.includes('v29:bool = compare.ne(v19,v26)')&&tensor.includes('v151:u64 = const() {"value":9223372036854775808}')&&tensor.includes('v154:u64 = select(v152,v153,v150)')&&tensor.includes('v190:u64 = bit.and(v182,v189)'),"native rank equality and original signed-axis/uniqueness loop");
  need(tensor.includes('{"function":"bind_alias"}')&&tensor.includes('prd_kind:u64 = const() {"value":44}')&&tensor.includes('{"function":"to_view_root_retain"}'),"Storage/Version alias, tracked kind44 and root hold");
  need(source.includes("block dense_view(")&&tensor.includes("block pm_view_source(")&&tensor.includes('{"function":"f64stridedview_unique_v1"}'),"dense shared helper and separate noncontiguous unique permute branch");
  need(valid.includes('cv_parent_offset:u64 = const() {"value":48}')&&relation.includes('pv46:u64 = const() {"value":640}')&&accumulate.includes('pv7:u64 = const() {"value":48}'),"direct AD parent48 differs from flattened root640");
  const added=R.component.unique_literal_edits.map(e=>e.after.slice(0,e.after.length-e.before.length)).join("\n");
  for(const clause of ["type(dims) not in (tuple, list) or len(dims) > 4","type(dim) is not int","not -(1 << 63) <= dim < 1 << 63","with self._lock:","self._check_open()","self._drain_locked()","self._require_tensor(value)",'struct.pack("<" + str(len(dims)) + "q", *dims)',"if dims else 0)","self._exchange_locked([(116, value._handle, len(dims), axes)])","result = self._adopt_locked(record)","result.close()", 'primary.add_note("native permute wrapper cleanup also failed: " + repr(cleanup))'])need(added.includes(clause),"actual wrapper clause "+clause);
  need(P.cases.length===27&&P.population.cases===27&&P.population.successful_cases===22&&P.population.expected_local_refusals===5&&P.population.planned_cross_execution_case_comparisons===54,"original 27/22/5/54 plan");
  need(P.candidate_component.blob_sha===I.inputs.hia_component.blob_sha,"original plan component binding");
  need(T.reference_revision==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","fixed Torch revision");
  for(const c of T.cuts)for(const k of ["blob_sha","bytes","sha256"])need(U.identity(c.complete_text)[k]===c.cut_identity[k],"complete fixed source cut "+c.label+" "+k);
  const numel=s=>s.reduce((a,b)=>a*b,1);
  const strides=s=>{let n=1,r=[];for(let i=s.length-1;i>=0;i--){r[i]=n;n*=Math.max(s[i],1);}return r;};
  for(const [index,c] of P.cases.entries()){
    const kind="NON_NATIVE_PLAN_CHECK";const width=c.dtype==="float64"?8:c.dtype==="float32"?4:0;
    need(c.ordinal===index&&c.expected_numerical_values===null,"ordinal and no embedded numerical oracle "+index,kind);
    need(width>0&&c.root.shape.length<=4&&c.root.words.length===numel(c.root.shape)&&c.root.words.every(w=>new RegExp("^[0-9a-f]{"+(width*2)+"}$").test(w)),"complete input words "+index,kind);
    const nodes={root:{shape:c.root.shape,strides:strides(c.root.shape),offset:0}},steps=[];let refusal=null;
    for(const stage of c.stages){
      const p=nodes[stage.from];need(!!p,"earlier actual parent "+index+" "+stage.name,kind);
      if(stage.kind==="clone"){nodes[stage.name]={shape:p.shape,strides:strides(p.shape),offset:0};steps.push({name:stage.name,kind:stage.kind});continue;}
      if(stage.kind==="as_strided"){nodes[stage.name]={shape:stage.shape,strides:stage.strides,offset:stage.storage_offset};steps.push({name:stage.name,kind:stage.kind,...nodes[stage.name]});continue;}
      need(stage.kind==="permute"&&["variadic","list","tuple"].includes(stage.call_form)&&stage.dims.length<=4&&stage.dims.every(Number.isSafeInteger),"wrapper admissible call form "+index,kind);
      const axes=stage.dims.map(d=>d<0?d+p.shape.length:d),hex=[];
      for(const d of stage.dims){let w=BigInt.asUintN(64,BigInt(d));for(let j=0;j<8;j++){hex.push(Number(w&255n).toString(16).padStart(2,"0"));w>>=8n;}}
      if(stage.dims.length!==p.shape.length)refusal={reason:"axis count",status:7};
      else if(axes.some(d=>d<0||d>=p.shape.length))refusal={reason:"axis range",status:2};
      else if(new Set(axes).size!==axes.length)refusal={reason:"duplicate axis",status:7};
      steps.push({name:stage.name,call_form:stage.call_form,axes:stage.dims,normalized_axes:axes,opcode:116,payload_hex:hex.join(""),zero_payload_word:stage.dims.length===0,source_declared_refusal:refusal});
      if(refusal)break;
      nodes[stage.name]={shape:axes.map(d=>p.shape[d]),strides:axes.map(d=>p.strides[d]),offset:p.offset};
    }
    if(index<22){need(!refusal&&JSON.stringify(nodes[c.output].shape)===JSON.stringify(c.declared_seed_shape),"output/seed geometry "+index,kind);for(const b of c.backward)need(b.gradient_words.length===numel(c.declared_seed_shape),"explicit seed word count "+index,kind);}
    else need(refusal&&c.native_refusal.opcode===116&&c.native_refusal.status===refusal.status&&c.native_refusal.bind_exact_before_after_owner_window===true,"exact local native refusal declaration "+index,kind);
    rows.push({ordinal:index,name:c.name,classification:kind,steps,declared_output_layout:refusal?null:nodes[c.output],source_declared_refusal:refusal,actual_numerical_values_observed:false});
  }
  return {schema:"heptatorch.permute.r5-runtime-successor-source-review.v1",status:"PASS_FINITE_SOURCE_CANDIDATE_ONLY",inputs:I.inputs,checks,source_check_count:checks.filter(x=>x.classification==="SOURCE").length,non_native_plan_check_count:checks.filter(x=>x.classification!=="SOURCE").length,plan_rows:rows,original_population:P.population,actual_python:false,actual_Torch:false,actual_native:false,new_installation_admitted:false};
}
