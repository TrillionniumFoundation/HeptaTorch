function createSaved6FixtureMath(D){
"use strict";const {need,eq,hex,unhex}=D,product=s=>s.reduce((a,b)=>a*b,1);
function bytes(values,dtype){const w=dtype===0?4:8,b=new Uint8Array(values.length*w),v=new DataView(b.buffer);values.forEach((x,i)=>{need(Number.isFinite(x),"finite mathematical value");if(w===4)v.setFloat32(i*w,x,true);else v.setFloat64(i*w,x,true);});return b;}
function physical(row){const b=unhex(row.physical_hex),w=row.dtype===0?4:8,v=new DataView(b.buffer,b.byteOffset,b.byteLength);need(b.length===row.storage_elements*w,"literal whole Storage length");return Array.from({length:row.storage_elements},(_,i)=>w===4?v.getFloat32(i*w,true):v.getFloat64(i*w,true));}
function literal(row){const p=physical(row),n=product(row.shape),vals=[];need(row.shape.length===row.strides.length&&n<=10000,"finite exact literal geometry");for(let i=0;i<n;i++){let rest=i,at=row.offset;for(let k=row.shape.length-1;k>=0;k--){need(row.shape[k]>0,"indexed literal axis");at+=(rest%row.shape[k])*row.strides[k];rest=Math.floor(rest/row.shape[k]);}need(rest===0&&at>=0&&at<p.length,"literal strided gather");vals.push(p[at]);}eq(vals,row.logical_values,"whole independently gathered literal");return{shape:row.shape.slice(),values:vals};}
function layout(a,b){
 need(a.shape.length>=2&&b.shape.length>=2,"fixed22 matrix ranks at least two");
 const m=a.shape.at(-2),k=a.shape.at(-1),n=b.shape.at(-1);need(k===b.shape.at(-2),"contracting dimensions");
 const r=Math.max(a.shape.length,b.shape.length)-2,aa=new Array(r-a.shape.length+2).fill(1).concat(a.shape.slice(0,-2)),bb=new Array(r-b.shape.length+2).fill(1).concat(b.shape.slice(0,-2)),batch=[];
 for(let i=0;i<r;i++){need(aa[i]===bb[i]||aa[i]===1||bb[i]===1,"broadcast dimensions");batch.push(aa[i]===1?bb[i]:aa[i]);}
 function base(index,dims,extent){let rem=index,off=0,stride=1;for(let i=r-1;i>=0;i--){const c=rem%batch[i];rem=Math.floor(rem/batch[i]);off+=(dims[i]===1?0:c)*stride;stride*=dims[i];}need(rem===0,"whole broadcast index");return off*extent;}
 return{m,k,n,batch,count:product(batch),shape:[...batch,m,n],aBase:i=>base(i,aa,m*k),bBase:i=>base(i,bb,k*n)};
}
function matmul(a,b,round){const L=layout(a,b),out=new Array(product(L.shape)).fill(0);for(let z=0;z<L.count;z++){const aa=L.aBase(z),bb=L.bBase(z);for(let i=0;i<L.m;i++)for(let j=0;j<L.n;j++){let v=0;for(let k=0;k<L.k;k++)v=round(v+round(a.values[aa+i*L.k+k]*b.values[bb+k*L.n+j]));out[(z*L.m+i)*L.n+j]=v;}}return{shape:L.shape,values:out};}
function contributions(a,b,g,round){const L=layout(a,b);eq(g.shape,L.shape,"VJP seed shape");const da=new Array(a.values.length).fill(0),db=new Array(b.values.length).fill(0);
 for(let z=0;z<L.count;z++){const aa=L.aBase(z),bb=L.bBase(z);
  for(let i=0;i<L.m;i++)for(let k=0;k<L.k;k++){let v=0;for(let j=0;j<L.n;j++)v=round(v+round(g.values[(z*L.m+i)*L.n+j]*b.values[bb+k*L.n+j]));da[aa+i*L.k+k]=round(da[aa+i*L.k+k]+v);}
  for(let k=0;k<L.k;k++)for(let j=0;j<L.n;j++){let v=0;for(let i=0;i<L.m;i++)v=round(v+round(a.values[aa+i*L.k+k]*g.values[(z*L.m+i)*L.n+j]));db[bb+k*L.n+j]=round(db[bb+k*L.n+j]+v);}
 }
 return[{shape:a.shape,values:da},{shape:b.shape,values:db}];
}
function full(value,dtype){return{shape:value.shape,values:value.values,logical_hex:hex(bytes(value.values,dtype))};}
function review(fixture){
 need(fixture.cases.length===22,"fixed complete22 population");let values=0,forward=0,gradients=0;const result=[];
 for(let index=0;index<22;index++){
  const item=fixture.cases[index],r=item.recipe,ref=item.reference,round=r.dtype===0?Math.fround:x=>x, tensors={},fw={},gr={};
  need(r.dtype===0||r.dtype===4,"only fixed F32/F64");for(const [n,row]of Object.entries(r.inputs))tensors[n]=literal(row);
  for(const op of r.operations){need(op.kind==="matmul"&&!tensors[op.name],"acyclic named matmul");const v=matmul(tensors[op.a],tensors[op.b],round);tensors[op.name]=v;fw[op.name]=full(v,r.dtype);eq(fw[op.name],ref.forward[op.name],"all forward bits case "+index+"/"+op.name);values+=v.values.length;forward++;}
  const seed=literal(r.seed),root=r.operations.at(-1).name;eq(full(seed,r.dtype),ref.seed,"whole seed");eq(seed.shape,tensors[root].shape,"root seed shape");gr[root]=seed;
  function add(name,v){if(!gr[name])gr[name]={shape:v.shape.slice(),values:v.values.slice()};else{eq(gr[name].shape,v.shape,"whole gradient shape");gr[name].values=gr[name].values.map((x,i)=>round(x+v.values[i]));}}
  for(const op of [...r.operations].reverse()){need(gr[op.name],"reachable mathematical gradient");const [a,b]=contributions(tensors[op.a],tensors[op.b],gr[op.name],round);add(op.a,a);add(op.b,b);}
  const leaves={};for(const [n,row]of Object.entries(r.inputs))if(row.requires){leaves[n]=full(gr[n],r.dtype);eq(leaves[n],ref.leaf_gradients[n],"whole derivative bits case "+index+"/"+n);values+=gr[n].values.length;gradients++;}
  const intermediate={};for(const op of r.operations){intermediate[op.name]=full(gr[op.name],r.dtype);eq(intermediate[op.name],ref.mathematical_intermediate_gradients_not_runtime_retain_grad_qualification[op.name],"whole intermediate derivative");}
  if(item.saved6_prefix_contract){eq(index,item.saved6_prefix_contract.case_index,"two selected prefix indexes");eq(leaves.c.logical_hex,item.saved6_prefix_contract.expected_tensor.logical_bytes_hex,"independent complete c prefix bits");eq(leaves.c.values,item.saved6_prefix_contract.independent_math.values,"complete prefix derivative values");}
  result.push({index,name:r.name,complete_forward:fw,complete_required_leaf_gradients:leaves,complete_mathematical_intermediate_gradients:intermediate,complete_seed:full(seed,r.dtype),pre_mutation_mathematics_only:!!r.pre_backward_mutation});
 }
 return{schema:"heptatorch.saved622.independent-fixture-math.v1",status:"PASS_COMPLETE_FIXED22_MATMUL_AND_DERIVATIVE_BITS",cases:22,forward_tensors:forward,required_gradient_tensors:gradients,finite_forward_and_leaf_gradient_values:values,complete_cases:result,Torch_executed:false,native_executed:false,source_model_executed:false,actual_application_received:false};
}
return Object.freeze({review,literal,bytes});
}return createSaved6FixtureMath;
