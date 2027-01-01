function checkVirtualPlans(){
 const PHYSICAL=18446744073709551615n;
 const cases=[], failures=[], oldDifferences=[];let checks=0;
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const product=a=>a.reduce((p,x)=>p*x,1);
 function dense(shape,order){let size=1;const out=shape.map(()=>0);for(const d of order){out[d]=size;size*=shape[d];}return out;}
 function contiguous(shape,strides,order){let expected=1;for(const i of order){if(shape[i]!==1){if(strides[i]!==expected)return false;expected*=shape[i];}}return true;}
 function nonoverlap(shape,strides){let expected=1;const axes=shape.map((_,i)=>i).filter(i=>shape[i]>1).sort((i,j)=>strides[i]-strides[j]);for(const i of axes){if(strides[i]!==expected)return false;expected*=shape[i];}return true;}
 function reference(shape,operands,fast=true){
  const rank=shape.length,rev=shape.map((_,i)=>rank-1-i);
  if(fast&&operands.every(s=>contiguous(shape,s,rev)))return {strides:dense(shape,rev),path:"contiguous"};
  if(fast&&rank===4&&operands.every(s=>contiguous(shape,s,[1,3,2,0])))return {strides:dense(shape,[1,3,2,0]),path:"channels_last"};
  if(fast&&operands.every(s=>nonoverlap(shape,s))&&operands.every(s=>same(s,operands[operands.length-1])))return {strides:[...operands[operands.length-1]],path:"nonoverlapping_dense"};
  const perm=[...rev];
  function cmp(a,b){for(const stride of operands){if(stride[a]===0||stride[b]===0)continue;if(stride[a]<stride[b])return -1;if(stride[a]>stride[b])return 1;if(shape[a]>shape[b])return 1;}return 0;}
  for(let i=1;i<rank;i++){let selected=i;for(let j=i-1;j>=0;j--){const c=cmp(perm[j],perm[selected]);if(c>0){[perm[j],perm[selected]]=[perm[selected],perm[j]];selected=j;}else if(c<0)break;}}
  return {strides:dense(shape,perm),path:"reorder",perm};
 }
 function pack(order){return order.reduce((p,d,i)=>p|(BigInt(d)<<(8n*BigInt(i))),0n);}
 function unpack(p,i){return Number((p>>(8n*BigInt(i)))&255n);}
 function stride(shape,physical,plan,axis){if(plan===PHYSICAL)return physical[axis];let value=1;for(let pos=0;pos<shape.length;pos++){const d=unpack(plan,pos);if(d===axis)return value;value*=Math.max(1,shape[d]);}throw Error("plan dimension absent");}
 function actual(shape,physical,plan){return shape.map((_,axis)=>stride(shape,physical,plan,axis));}
 function orderDense(shape,physical,plan,order){let expected=1;for(let pos=0;pos<shape.length;pos++){const axis=unpack(order,pos),size=shape[axis];if(size>1){if(stride(shape,physical,plan,axis)!==expected)return false;expected*=size;}}return true;}
 function planDense(shape,physical,plan){return plan!==PHYSICAL||nonoverlap(shape,physical);}
 function candidate(shape,left,right,lp,rp,fast=true){
  const rank=shape.length;let plan=0n;
  for(let pos=0;pos<rank;pos++)plan|=BigInt(rank-pos-1)<<(8n*BigInt(pos));
  if(fast&&orderDense(shape,left,lp,plan)&&orderDense(shape,right,rp,plan))return plan;
  if(fast&&rank===4&&orderDense(shape,left,lp,131841n)&&orderDense(shape,right,rp,131841n))return 131841n;
  if(fast&&planDense(shape,left,lp)&&planDense(shape,right,rp)&&shape.every((_,i)=>stride(shape,left,lp,i)===stride(shape,right,rp,i)))return lp;
  function operand(physical,p,a,b){const x=stride(shape,physical,p,a),y=stride(shape,physical,p,b);if(x===0||y===0)return 0;if(x<y)return 2;if(x>y)return 1;return shape[a]>shape[b]?1:0;}
  for(let i=1;i<rank;i++){let selected=i;for(let j=i-1;j>=0;j--){const a=unpack(plan,j),b=unpack(plan,selected);let c=operand(left,lp,a,b);if(c===0)c=operand(right,rp,a,b);if(c===1){const diff=BigInt(a^b);plan^=diff<<(8n*BigInt(j));plan^=diff<<(8n*BigInt(selected));selected=j;}else if(c===2)break;}}
  return plan;
 }
 function permutations(a){if(!a.length)return [[]];return a.flatMap((x,i)=>permutations(a.filter((_,j)=>j!==i)).map(p=>[x,...p]));}
 const shapes=[[],[1],[2],[31],[32],[33],[1,1],[2,3],[2,1],[1,3],[2,1,3],[2,3,4],[2,1,3,4],[1,2,3,1],[2,3,4,5],[2,2,2,4]];
 const population=[];
 for(const shape of shapes){
  const unique=new Map(),axes=shape.map((_,i)=>i),add=s=>unique.set(JSON.stringify(s),s);
  for(const perm of permutations(axes)){
   const s=dense(shape,perm);add(s);add(s.map(v=>v*2));add(s.map(v=>v*3));
   for(const i of axes){const b=[...s];b[i]=0;add(b);if(shape[i]===1){for(const v of[0,1,7,product(shape)+3]){const c=[...s];c[i]=v;add(c);}}}
  }
  const layouts=[...unique.values()];population.push({shape,layouts});
  for(const left of layouts){
   const unaryExpected=reference(shape,[left,left]),negPlan=candidate(shape,left,left,PHYSICAL,PHYSICAL),unaryActual=actual(shape,left,negPlan);
   checks++;if(!same(unaryExpected.strides,unaryActual))failures.push({kind:"unary",shape,left,expected:unaryExpected,actual:unaryActual});
   for(const right of layouts){
    const pairExpected=reference(shape,[left,right]),pairPlan=candidate(shape,left,right,PHYSICAL,PHYSICAL),pairActual=actual(shape,left,pairPlan);
    checks++;if(!same(pairExpected.strides,pairActual))failures.push({kind:"binary",shape,left,right,expected:pairExpected,actual:pairActual});
    const afterExpected=reference(shape,[unaryExpected.strides,right]),afterPlan=candidate(shape,left,right,negPlan,PHYSICAL),afterActual=actual(shape,left,afterPlan);
    checks++;if(!same(afterExpected.strides,afterActual))failures.push({kind:"materialized_left",shape,left,right,unary:unaryExpected.strides,expected:afterExpected,actual:afterActual});
    const postExpected=reference(shape,[afterExpected.strides,afterExpected.strides]),postPlan=candidate(shape,left,left,afterPlan,afterPlan),postActual=actual(shape,left,postPlan);
    checks++;if(!same(postExpected.strides,postActual))failures.push({kind:"post_unary",shape,left,right,expected:postExpected,actual:postActual});
    if(oldDifferences.length<12){const oldNeg=reference(shape,[left,left],false).strides,oldAfter=reference(shape,[oldNeg,right],false).strides;if(!same(afterExpected.strides,oldAfter))oldDifferences.push({shape,left,right,actual_fast_unary:unaryExpected.strides,old_reorder_only_unary:oldNeg,actual_fast_after:afterExpected.strides,old_reorder_only_after:oldAfter});}
   }
  }
 }
 return {schema:"heptatorch.adam-lowprecision.derived-packed-layout-finite-check.v1",status:failures.length?"FAIL":"PASS_FINITE_DERIVED_METADATA_ONLY",checks,population,population_shapes:shapes.length,layout_count:population.reduce((n,x)=>n+x.layouts.length,0),failures,old_reorder_only_counterexamples:oldDifferences,source_VM_executed:false,native_executed:false,Torch_executed:false,Owner_or_wire_created_or_mutated:false,universal_HIA_equivalence_claimed:false,scope:"Independent array TensorIterator fast/reorder model versus u64 packed-permutation mathematics, nonempty rank0..4 shapes and nonnegative strides; finite diagnostic only."};
}
