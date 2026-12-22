function analyseOriginalPermuteComparisons(raw,H) {
  "use strict";
  const C=JSON.parse(raw),checks=[],rows=[];
  function need(t,label,detail){checks.push({label,pass:!!t,detail:detail===undefined?null:detail});if(!t)throw Error(label);}
  function own(o,k){return Object.prototype.hasOwnProperty.call(o,k);}
  function pathKey(k){return String(k).replace(/~/g,"~0").replace(/\//g,"~1");}
  function differences(a,b,path,out){
    if(a===b)return;
    const aa=Array.isArray(a),bb=Array.isArray(b);
    if(aa||bb){
      if(!aa||!bb){out.push({path,kind:"type",native:a,Torch:b});return;}
      if(a.length!==b.length)out.push({path,kind:"array-length",native:a.length,Torch:b.length});
      for(let i=0;i<Math.max(a.length,b.length);i++){
        if(i>=a.length||i>=b.length)out.push({path:path+"/"+i,kind:"presence",native_present:i<a.length,Torch_present:i<b.length,native:i<a.length?a[i]:null,Torch:i<b.length?b[i]:null});
        else differences(a[i],b[i],path+"/"+i,out);
      }
      return;
    }
    if(a&&b&&typeof a==="object"&&typeof b==="object"){
      const keys=[...new Set([...Object.keys(a),...Object.keys(b)])].sort();
      for(const k of keys){const p=path+"/"+pathKey(k);if(!own(a,k)||!own(b,k))out.push({path:p,kind:"presence",native_present:own(a,k),Torch_present:own(b,k),native:own(a,k)?a[k]:null,Torch:own(b,k)?b[k]:null});else differences(a[k],b[k],p,out);}
      return;
    }
    out.push({path,kind:"value",native:a,Torch:b});
  }
  need(C.schema==="heptatorch.permute.fixed27.complete-projected-comparison-retention.v1","exact retention schema");
  need(C.comparison_count===54&&C.complete_projected_checks.length===54,"complete 54 original comparisons");
  need(C.original_report_status==="SEMANTIC_DIFFERENCE_OBSERVED"&&C.original_gate_changed===false&&C.comparison_or_numeric_rules_changed===false,"frozen original failure and predicates");
  need(C.actual_native_executed_by_capture===false&&C.actual_Torch_executed_by_capture===false,"read-only capture scope");
  const ids=new Set();
  for(const r of C.complete_projected_checks){
    need(Object.keys(r).sort().join(",")==="complete_Torch,complete_native,equal,name,ordinal,side","all six exact row fields");
    need((r.side==="a"||r.side==="b")&&Number.isInteger(r.ordinal)&&r.ordinal>=0&&r.ordinal<27,"complete side and ordinal domain");
    const key=r.side+":"+r.ordinal;need(!ids.has(key),"one original side/ordinal",key);ids.add(key);
    const found=[];differences(r.complete_native,r.complete_Torch,"",found);
    need(r.equal===(found.length===0),"diagnostic exact JSON traversal agrees with original frozen equality",key);
    rows.push({ordinal:r.ordinal,name:r.name,side:r.side,original_equal:r.equal,differences:found});
  }
  const categories={root_gradient_version:[],retained_gradient_stride:[],other:[]};
  for(const row of rows)for(const d of row.differences){
    const item={side:row.side,ordinal:row.ordinal,name:row.name,...d};
    if(/\/(?:complete_gradients|final_gradients)\/root\/version_decimal$/.test(d.path))categories.root_gradient_version.push(item);
    else if(/\/(?:complete_gradients|final_gradients)\/v[0-9]+\/stride\/[0-9]+$/.test(d.path))categories.retained_gradient_stride.push(item);
    else categories.other.push(item);
  }
  const sides={};for(const side of ["a","b"]){const r=rows.filter(x=>x.side===side);sides[side]={rows:r.length,equal:r.filter(x=>x.original_equal).length,unequal:r.filter(x=>!x.original_equal).length,unequal_ordinals:r.filter(x=>!x.original_equal).map(x=>x.ordinal)};}
  need(sides.a.rows===27&&sides.b.rows===27,"two complete original cold populations");
  return {schema:"heptatorch.original1bb.permute54.complete-observed-differences.v1",input_identity:H.identity(raw),original_report_identity:C.complete_report_identity,original_status:C.original_report_status,rows,sides,counts:{comparisons:rows.length,equal:rows.filter(x=>x.original_equal).length,unequal:rows.filter(x=>!x.original_equal).length,difference_leaves:rows.reduce((n,x)=>n+x.differences.length,0),root_gradient_version:categories.root_gradient_version.length,retained_gradient_stride:categories.retained_gradient_stride.length,other:categories.other.length},complete_difference_categories:categories,checks,checks_passed:checks.length,scope:{original_complete_projected_objects_unchanged:true,original_comparator_unchanged:true,new_native_execution:false,new_Torch_execution:false,value_or_address_normalization:false,source_cause_proven:false,qualification_upgraded:false}};
}
