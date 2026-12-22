function createPermuteGradientMarkerRepair(U,E) {
  "use strict";
  const encode=x=>JSON.stringify(x,null,2)+"\n";
  const prior={blob_sha:"06a132fc2179beb5d3a3f2696d8466ce67db44b6",bytes:123287,sha256:"09b32cfe3b42fd6a266ed02efc43c4a3a7f893876e329127870f0edb182de817"};
  const expected={blob_sha:"9b7f45d6076b925eeae893611fb27a07cf22c1d3",bytes:123479,sha256:"ad75fe3be672cc69aee43960c0129ab06c717e5ad05624b7a092ea032100725b"};
  function same(a,b){return ["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);}
  function run(before){
    const checks=[];function need(ok,m){if(!ok)throw Error(m);checks.push(m);}
    need(same(U.identity(before),prior),"whole immediate parent triple identity");
    need(E.length===4,"exact four finite edits");
    let after=before;const forward=[];
    for(const e of E){need(after.split(e.before).length===2,"one exact edit "+e.role);forward.push({...e,character_offset:after.indexOf(e.before)});after=after.replace(e.before,e.after);}
    need(same(U.identity(after),expected),"whole actual corrected candidate triple identity");
    let recovered=after;const inverse=[];
    for(const e of E.slice().reverse()){need(recovered.split(e.after).length===2,"one exact inverse "+e.role);inverse.push({role:e.role,replace:e.after,with:e.before});recovered=recovered.replace(e.after,e.before);}
    need(recovered===before,"whole immediate inverse is exact original candidate");
    need((after.match(/_permute_grad/g)||[]).length===4,"four and only four dedicated marker uses");
    function method(raw,name){const at=raw.indexOf("    def "+name+"(");need(at>=0&&raw.indexOf("    def "+name+"(",at+1)<0,"unique original method "+name);const end=raw.indexOf("\n    def ",at+1);return raw.slice(at,end<0?raw.length:end);}
    const pm=method(after,"_permute"),oldpm=method(before,"_permute"),rg=method(after,"_retain_grad"),oldrg=method(before,"_retain_grad");
    const assignment='                result._permute_grad = fact["dtype_code"] in (0, 4) and bool(fact["requires_grad"])\n';
    need(pm.replace(assignment,"")===oldpm,"entire permute method only adds one marker assignment");
    need(rg.replace(" and not value._training_f64_graph\n                    and not value._permute_grad):"," and not value._training_f64_graph):")===oldrg,"entire retain method only adds the marker guard");
    need(!pm.includes("_matmul_operand")&&after.split("_matmul_operand").length===before.split("_matmul_operand").length,"matmul marker is not reused");
    const sequence=['self._exchange_locked([(116, value._handle, len(dims), axes)])','result = self._adopt_locked(record)','fact = self._metadata_locked(result)','self._postcondition(','"native permute preserves its complete alias and dtype identity")','result._training_f64_graph = fact["dtype_code"] == 4 and bool(fact["requires_grad"])',assignment.trim(),'return result','except BaseException as primary:','result.close()','raise'];
    let previous=-1;for(const literal of sequence){const at=pm.indexOf(literal,previous+1);need(at>previous,"exact actual permute order "+literal);previous=at;}
    for(const literal of ['("dtype_code", "dtype_width", "numel", "storage_offset",','"storage_numel", "storage", "version_handle", "version",','"requires_grad"))','len(fact["shape"]) == len(fact["strides"]) == len(dims)','self._wire.Payload(struct.pack("<" + str(len(dims)) + "q", *dims))'])need(pm.includes(literal),"preserved exact permute predicate "+literal);
    for(const literal of ['if fact["dtype_code"] != 4 or not fact["is_leaf"]:','self._exchange_locked([(93, value._handle)])','record["value"] == 1 and not record["payload"]','stage="retain-grad-commit-ack", committed=True'])need(rg.includes(literal),"preserved original retain predicate "+literal);
    const codes=[-1,0,1,2,3,4,5,6,7,8,9,10,11,12,13,2147483647],predicateRows=[],guardRows=[];
    for(const dtype of codes)for(const req of [0,1]){
      const marker=(dtype===0||dtype===4)&&!!req;predicateRows.push({dtype_code:dtype,requires_grad:req,marker});
      need(marker===(req===1&&(dtype===0||dtype===4)),"SOURCE marker predicate dtype="+dtype+" requires_grad="+req);
      for(const path of ["ordinary","successful_native116"])for(let mask=0;mask<16;mask++)for(const leaf of [false,true]){
        const m=path==="successful_native116"&&marker,oldReject=mask===0&&(dtype!==4||!leaf),newReject=mask===0&&!m&&(dtype!==4||!leaf);
        guardRows.push([path,dtype,req,mask,leaf,m,oldReject,newReject]);
      }
    }
    need(predicateRows.length===32&&predicateRows.filter(x=>x.marker).length===2,"finite marker domain only marks tracked F32 and F64");
    need(guardRows.length===2048,"complete finite source guard truth domain");
    const ordinary=guardRows.filter(x=>x[0]==="ordinary"),gained=guardRows.filter(x=>x[6]&&!x[7]);
    need(ordinary.length===1024&&ordinary.every(x=>x[6]===x[7]),"all1024 ordinary source states preserve original admission");
    need(guardRows.every(x=>x[6]===x[7]||x[5]&&!x[7]),"every changed guard result requires the dedicated permute marker");
    need(gained.length===3&&gained.every(x=>x[0]==="successful_native116"&&x[2]===1&&[0,4].includes(x[1])),"only three abstract zero-old-flag tracked-permute states gain admission");
    return {schema:"heptatorch.permute-gradient-marker-source-repair.v1",status:"PASS_FINITE_SOURCE_ONLY_PERMUTE_GRAD_MARKER_REPAIR",before:prior,after:expected,actual_CPython:false,actual_native:false,new_native_qualification:false,complete_checks:checks,check_count:checks.length,complete_forward_edits:forward,complete_inverse_edits:inverse,complete_immediate_inverse_source:recovered,complete_marker_predicate_rows:predicateRows,guard_truth_columns:["source_path","dtype_code","requires_grad","old_flag_mask","is_leaf","permute_marker","old_rejected","new_rejected"],complete_guard_truth_rows:guardRows,scope:{truth_table_is_source_logic_not_CPython_or_native_execution:true,abstract_old_flag_combinations_include_unreachable_states:true,ordinary_F32_paths_unexpanded:true,matmul_marker_unchanged:true,old_native93_predicates_preserved:true,native116_metadata_required_before_marker:true},candidate_source:after};
  }
  return {run};
}
