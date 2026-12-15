return function check(plan) {
  function need(ok, message) { if (!ok) throw Error(message); }
  const widths = {0:4,1:1,2:8,4:8,5:2,6:2};
  const cases = plan.finite_cases;
  need(cases.length === 72 && cases.every((r,i)=>r.case_id===i), "exact frozen 72");
  const rows = [];
  for (const row of cases) {
    const g=row.input, rank=g.shape.length, width=widths[row.dtype];
    need(width===row.width, "frozen dtype width");
    const dims=["dim0","dim1"].map(k=>Number(row.arguments[k])).map(d=>d<0?d+rank:d);
    need(dims.every(d=>d>=0&&d<rank), "normalized dimensions");
    const shape=g.shape.slice(); [shape[dims[0]],shape[dims[1]]]=[shape[dims[1]],shape[dims[0]]];
    const physical=Array.from(g.storage_hex.match(/../g)||[],x=>parseInt(x,16));
    need(physical.length===g.storage_elements*width,"whole raw input");
    const raw=[]; const coordinate=shape.map(()=>0);
    const count=shape.reduce((a,b)=>a*b,1);
    for(let n=0;n<count;n++) {
      const old=coordinate.slice(); [old[dims[0]],old[dims[1]]]=[old[dims[1]],old[dims[0]]];
      const at=(g.storage_offset+old.reduce((a,x,i)=>a+x*g.strides[i],0))*width;
      need(at>=0&&at+width<=physical.length,"exact bounded source address");
      raw.push(...physical.slice(at,at+width));
      for(let axis=rank-1;axis>=0;axis--) {coordinate[axis]++;if(coordinate[axis]<shape[axis])break;coordinate[axis]=0;}
    }
    const hex=x=>x.map(v=>v.toString(16).padStart(2,"0")).join("");
    const dense=shape.map(()=>0);let step=1;for(let i=rank-1;i>=0;i--){dense[i]=step;step*=Math.max(shape[i],1);}
    const old=row.intended_result;
    need(hex(raw)===old.raw_hex,"legacy raw output independently reproduced");
    need(JSON.stringify(shape)===JSON.stringify(old.shape)&&JSON.stringify(dense)===JSON.stringify(old.strides)&&count===old.numel&&old.storage_offset===0,"all original geometry");
    const copied=row.dtype===1?raw.map(v=>Number(v!==0)):raw.slice();
    const model=row.dtype===1?Array.from(old.raw_hex.match(/../g)||[],v=>Number(parseInt(v,16)!==0)):raw.slice();
    need(hex(copied)===hex(model),"Bool semantic transform matches independent coordinate enumeration");
    if(row.dtype!==1) need(hex(copied)===old.raw_hex,"all non-Bool full bytes unchanged");
    rows.push({case_id:row.case_id,dtype:row.dtype,shape,strides:dense,numel:count,storage_offset:0,legacy_raw_hex:old.raw_hex,expected_copied_hex:hex(copied),changed:hex(copied)!==old.raw_hex,source_bytes:physical.length,output_bytes:copied.length});
  }
  const changed=rows.filter(r=>r.changed).map(r=>r.case_id);
  need(JSON.stringify(changed)===JSON.stringify([1,7,13,19,25,31,43,55,61,67]),"exact actual ten changed cases");
  need(rows.filter(r=>r.dtype===1&&!r.numel).map(r=>r.case_id).join()==="37,49","exact unchanged empty Bool");
  return {schema:"heptatorch.transpose-bool2044.model-static.v1",status:"PASS_V8_RECIPE_MODEL_ONLY",cases:72,unchanged_cases:62,changed_cases:changed,rows,original_plan_modified:false,native_executed:false,python_gate_executed:false};
};