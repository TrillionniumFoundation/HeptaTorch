function createOriginal94ExactInt64Oracle(need,eq){
 function product(shape){let n=1;for(const d of shape){need(Number.isSafeInteger(d)&&d>=0,"nonnegative exact dimension");n*=d;need(Number.isSafeInteger(n)&&n<=1048576,"bounded exact tensor elements");}return n;}
 function coords(i,shape){const a=Array(shape.length);for(let j=shape.length-1;j>=0;j--){a[j]=i%shape[j];i=Math.floor(i/shape[j]);}return a;}
 function geometry(t,label){
  need(t&&Array.isArray(t.shape)&&Array.isArray(t.strides)&&t.strides.length===t.shape.length,"complete geometry "+label);
  need(t.strides.every(x=>Number.isSafeInteger(x)&&x>=0)&&Number.isSafeInteger(t.storage_offset)&&t.storage_offset>=0,"exact strides and offset "+label);
  const n=product(t.shape),width=t.element_size;need([1,2,4,8].includes(width)&&n===t.numel,"shape/numel/width "+label);
  need(typeof t.storage_hex==="string"&&/^(?:[0-9a-f]{2})*$/.test(t.storage_hex)&&t.storage_hex.length===t.storage_bytes*2&&typeof t.logical_hex==="string"&&t.logical_hex.length===n*width*2,"whole logical/storage byte extent "+label);
  const pieces=[];for(let i=0;i<n;i++){const c=coords(i,t.shape);let off=t.storage_offset;for(let k=0;k<c.length;k++)off+=c[k]*t.strides[k];need(Number.isSafeInteger(off)&&off>=0&&(off+1)*width<=t.storage_bytes,"whole view storage range "+label);pieces.push(t.storage_hex.slice(off*width*2,(off+1)*width*2));}
  need(pieces.join("")===t.logical_hex,"independent stride/offset byte reconstruction "+label);
 }
 function words(hex){const out=[];for(let i=0;i<hex.length;i+=16){let u=0n;for(let k=7;k>=0;k--)u=(u<<8n)|BigInt("0x"+hex.slice(i+k*2,i+k*2+2));out.push(BigInt.asIntN(64,u));}return out;}
 function wordHex(v){let u=BigInt.asUintN(64,v),out="";for(let k=0;k<8;k++){out+=Number(u&255n).toString(16).padStart(2,"0");u>>=8n;}return out;}
 function matmul(a,b,out){
  need(a.dtype===2&&b.dtype===2&&out.dtype===2&&a.element_size===8&&b.element_size===8&&out.element_size===8,"exact Int64 forward dtype");
  const av=a.shape.length===1,bv=b.shape.length===1,A=av?[1,...a.shape]:a.shape.slice(),B=bv?[...b.shape,1]:b.shape.slice();need(A.length>=2&&B.length>=2,"non-scalar matmul inputs");
  const m=A[A.length-2],k=A[A.length-1],n=B[B.length-1];need(k===B[B.length-2],"contraction dimensions");
  const aa=A.slice(0,-2),bb=B.slice(0,-2),rank=Math.max(aa.length,bb.length),batch=[];
  for(let d=0;d<rank;d++){const x=aa[d-(rank-aa.length)]??1,y=bb[d-(rank-bb.length)]??1;need(x===y||x===1||y===1,"broadcast batch dimension");batch.push(x===1?y:y===1?x:x);}
  const expectedShape=batch.concat(av?[]:[m],bv?[]:[n]);need(eq(expectedShape,out.shape),"independent rankN output shape");
  const left=words(a.logical_hex),right=words(b.logical_hex),result=[],batchCount=product(batch);
  function linear(shape,c){let q=0;for(let d=0;d<shape.length;d++)q=q*shape[d]+c[d];return q;}
  for(let bi=0;bi<batchCount;bi++){const bc=coords(bi,batch),ac=aa.map((d,j)=>d===1?0:bc[rank-aa.length+j]),bco=bb.map((d,j)=>d===1?0:bc[rank-bb.length+j]);
   for(let mi=0;mi<m;mi++)for(let ni=0;ni<n;ni++){let sum=0n;for(let ki=0;ki<k;ki++){const ai=linear(A,ac.concat([mi,ki])),bj=linear(B,bco.concat([ki,ni]));need(ai<left.length&&bj<right.length,"exact input scalar range");sum+=left[ai]*right[bj];}result.push(wordHex(sum));}
  }
  const hex=result.join("");need(result.length===out.numel&&hex===out.logical_hex,"every Int64 output by exact accumulation and64-bit wrap");
  return {values:result.length,hex,shape:expectedShape};
 }
 return {geometry,matmul};
}