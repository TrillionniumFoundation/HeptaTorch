function forwardReference(a,b){
 const A=a.shape.map(BigInt),B=b.shape.map(BigInt),ar=A.length,br=B.length;if(!ar||!br||ar>64||br>64)throw Error("reference rank");
 const k=A[ar-1];if(k!==B[br===1?0:br-2])return{status:2};
 const ab=A.slice(0,Math.max(0,ar-2)),bb=B.slice(0,Math.max(0,br-2)),batchrank=Math.max(ab.length,bb.length),batch=[];
 for(let i=0;i<batchrank;i++){const x=ab[i-(batchrank-ab.length)]??1n,y=bb[i-(batchrank-bb.length)]??1n;if(x!==y&&x!==1n&&y!==1n)return{status:2};batch.push(x===1n?y:x);}
 const shape=[...batch,...(ar>1?[A[ar-2]]:[]),...(br>1?[B[br-1]]:[])],count=shape.reduce((x,y)=>x*y,1n);
 if(count>16777216n||count*k>16777216n)return{status:2};
 const strides=Array(shape.length);let step=1n;for(let i=shape.length-1;i>=0;i--){strides[i]=step;if(i>0){step*=shape[i]===0n?1n:shape[i];if(step>9223372036854775807n)return{status:2};}}
 if(count>10000n)throw Error("bounded finite reference only");
 function read(r,coords){const raw=Uint8Array.from(r.physical_hex.match(/../g)||[],x=>parseInt(x,16)),width=r.dtype===4?8:4;let at=BigInt(r.offset);coords.forEach((x,i)=>at+=x*BigInt(r.strides[i]));at*=BigInt(width);if(at<0n||at+BigInt(width)>BigInt(raw.length))throw Error("reference physical extent");return r.dtype===4?new DataView(raw.buffer).getFloat64(Number(at),true):new DataView(raw.buffer).getFloat32(Number(at),true);}
 const values=[];for(let linear=0n;linear<count;linear++){
  let n=linear;const coords=Array(shape.length);for(let i=shape.length-1;i>=0;i--){coords[i]=n%shape[i];n/=shape[i];}
  const bc=coords.slice(0,batchrank),row=ar>1?coords[batchrank]:0n,col=br>1?coords[batchrank+(ar>1?1:0)]:0n;
  const ac=ab.map((size,i)=>size===1n?0n:bc[i+batchrank-ab.length]),bco=bb.map((size,i)=>size===1n?0n:bc[i+batchrank-bb.length]);
  let sum=0;
  for(let j=0n;j<k;j++){const x=read(a,ar===1?[j]:[...ac,row,j]),y=read(b,br===1?[j]:[...bco,j,col]);sum=a.dtype===0?Math.fround(sum+Math.fround(x*y)):sum+x*y;}
  values.push(sum);
 }
 const width=a.dtype===4?8:4,raw=new Uint8Array(values.length*width),dv=new DataView(raw.buffer);
 values.forEach((x,i)=>a.dtype===4?dv.setFloat64(i*width,x,true):dv.setFloat32(i*width,x,true));
 return{status:0,shape:shape.map(String),strides:strides.map(String),numel:String(count),inner:String(k),values,logical_hex:Array.from(raw,x=>x.toString(16).padStart(2,"0")).join("")};
}