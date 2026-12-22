function deriveTypedPermutePlan() {
  const dtypeNames=["float32","float64","float16","bfloat16","int64"];
  const floatPool=[0.0,"-0.0",1.5,-2.0,3.25,-4.5,0.125,-0.25,1024.0,-2048.0,"inf","-inf"];
  const intPool=["9223372036854775807","-9223372036854775808","9007199254740993","-9007199254740993","0","-1","2","-3","4611686018427387903","-4611686018427387904","17","-31"];
  const count=s=>s.reduce((a,b)=>a*b,1);
  function strides(shape) {const x=Array(shape.length);let n=1;for(let i=shape.length-1;i>=0;i--){x[i]=n;n*=Math.max(shape[i],1);}return x;}
  function offsets(shape,stride,offset) {
    const out=[];for(let linear=0;linear<count(shape);linear++){let q=linear,v=offset;for(let k=shape.length-1;k>=0;k--){const c=q%shape[k];q=Math.floor(q/shape[k]);v+=c*stride[k];}out.push(v);}return out;
  }
  function permute(shape,stride,axes) {if(axes.length!==shape.length)throw Error("rank");const aa=axes.map(v=>v<0?v+shape.length:v);if(new Set(aa).size!==aa.length||aa.some(v=>v<0||v>=aa.length))throw Error("axes");return {shape:aa.map(i=>shape[i]),stride:aa.map(i=>stride[i])};}
  const specifications=[
    {id:"scalar",shape:[],permutations:[[]]},
    {id:"rank1",shape:[6],permutations:[[0]]},
    {id:"rank2-transpose",shape:[2,3],permutations:[[1,0]]},
    {id:"rank2-identity",shape:[2,3],permutations:[[0,1]]},
    {id:"rank3-cyclic",shape:[2,3,2],permutations:[[2,0,1]]},
    {id:"rank3-negative-axes",shape:[2,3,2],permutations:[[-1,0,1]]},
    {id:"rank4",shape:[2,2,2,3],permutations:[[3,1,0,2]]},
    {id:"rank3-two-aliases",shape:[2,3,2],permutations:[[2,0,1],[1,2,0]]},
    {id:"positive-offset",shape:[12],layout:{shape:[2,3],stride:[4,1],offset:2},permutations:[[1,0]]},
    {id:"zero-stride",shape:[3],layout:{shape:[2,3],stride:[0,1],offset:0},permutations:[[1,0]]},
    {id:"empty-rank2",shape:[0,3],permutations:[[1,0]]},
    {id:"noad-above-256-elements",shape:[2,129],permutations:[[1,0]]}
  ];
  const paired=[];
  for(const dtype of dtypeNames) {
    const pool=dtype==="int64"?intPool:floatPool;
    for(const spec of specifications) {
      let shape=(spec.layout?spec.layout.shape:spec.shape).slice(),stride=(spec.layout?spec.layout.stride:strides(spec.shape)).slice();
      const offset=spec.layout?spec.layout.offset:0;
      const input={shape:shape.slice(),stride:stride.slice(),root_offsets:offsets(shape,stride,offset)};
      const expectedStages=[];
      for(const axes of spec.permutations){const next=permute(shape,stride,axes);shape=next.shape;stride=next.stride;expectedStages.push({shape:shape.slice(),stride:stride.slice(),root_offsets:offsets(shape,stride,offset)});}
      if(expectedStages.some(v=>v.root_offsets.some(i=>i<0||i>=count(spec.shape))))throw Error("source bounds");
      paired.push({name:dtype+"/"+spec.id,kind:"forward",dtype,shape:spec.shape,values:Array.from({length:count(spec.shape)},(_,i)=>pool[i%pool.length]),layout:spec.layout||null,permutations:spec.permutations,input,expected_stages:expectedStages,storage_offset:offset});
    }
    for(const mutation of ["root-copy","identity-alias-copy"]) {
      const shape=[2,3],baseStride=[3,1],axes=mutation==="root-copy"?[[1,0]]:[[0,1],[1,0]],expectedStages=[];
      for(const axis of axes){const n=permute(shape,baseStride,axis);expectedStages.push({...n,root_offsets:offsets(n.shape,n.stride,0)});}
      paired.push({name:dtype+"/"+mutation,kind:"mutation",dtype,shape,values:Array.from({length:6},(_,i)=>pool[i]),replacement_values:Array.from({length:6},(_,i)=>pool[(i+6)%pool.length]),layout:null,permutations:axes,input:{shape,stride:baseStride,root_offsets:[0,1,2,3,4,5]},expected_stages:expectedStages,storage_offset:0,mutation});
    }
  }
  const controls=dtypeNames.flatMap(dtype=>["root-first","view-first","intermediate-first"].map(order=>({name:dtype+"/"+order,dtype,order})));
  return {schema:"heptatorch.typed-permute-noad.actual-cases.v1",status:"PENDING_ACTUAL_NEW_NATIVE_IMAGE_AND_FIXED_TORCH",paired_case_count:70,kind_counts:{forward:60,mutation:10},dtypes:dtypeNames,paired_cases:paired,native_only_controls:controls,native_only_control_count:15,native_empty_owner_proofs_per_cold_execution:16,planned_native_cold_executions:2,planned_cross_execution_case_comparisons:140,required_interface:"Tensor.permute(*dims) with requires_grad=False",oracle_rule:"For each observed stage, complete original dtype bytes must equal the indexed words of the actual root tensor. Every full observed result, shape, stride and version is also compared against one fixed actual Torch execution; no expected numeric result is used as Torch evidence.",scope:{new_dtype_codes:[2,5,6],existing_dtype_codes_reexecuted:[0,4],opcodes:{permute:116,as_strided:111,copy:60200},original_AD_regression_population_replaced:false,actual_CPython:false,actual_native:false,actual_Torch:false,full_PyTorch_qualification:false}};
}

