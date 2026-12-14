return function makeFixtures(){
 const dense=shape=>{let p=1;const s=new Array(shape.length);for(let i=shape.length-1;i>=0;i--){s[i]=p;p*=Math.max(shape[i],1);}return s;};
 const ordered=(shape,order)=>{let p=1,s=new Array(shape.length);for(const i of order){s[i]=p;p*=Math.max(shape[i],1);}return s;};
 const sparse=(rank,entries)=>{const s=Array(rank).fill(1);for(const[k,v]of entries)s[k]=v;return s;};
 const shapes=[
 {name:"rank5-dense-first-last",shape:[2,3,1,2,2],dims:[0,4]},
 {name:"rank5-dense-negative-first-last",shape:[2,3,1,2,2],dims:[-5,-1]},
 {name:"rank5-permuted-layout",shape:[2,3,1,2,2],dims:[1,4],order:[4,0,3,1,2]},
 {name:"rank5-holes-nonzero-offset",shape:[2,2,3,1,2],dims:[0,2],hole:2,base_offset:3},
 {name:"rank5-zero-stride",shape:[2,3,2,1,2],dims:[0,1],strides:[0,4,2,2,1]},
 {name:"rank5-singletons-equal-axes",shape:[1,1,4,1,1],dims:[2,2],strides:[100,12,1,6,70]},
 {name:"rank5-empty-swapped-zero",shape:[2,0,3,1,4],dims:[1,4]},
 {name:"rank6-negative-interior",shape:[1,2,1,3,1,2],dims:[-5,-1]},
 {name:"rank8-empty-unswapped",shape:[2,1,0,3,1,1,1,2],dims:[3,7]},
 {name:"rank16-reversed-stride-order",shape:sparse(16,[[0,2],[15,3]]),dims:[0,15],order:Array.from({length:16},(_,i)=>i)},
 {name:"rank32-holes",shape:sparse(32,[[5,2],[24,3]]),dims:[5,24],hole:3,base_offset:1},
 {name:"rank64-first-last",shape:sparse(64,[[0,2],[31,3],[63,2]]),dims:[0,63]}
 ];
 return shapes.map(g=>{const strides=g.strides||(g.order?ordered(g.shape,g.order):dense(g.shape).map(v=>v*(g.hole||1))),n=g.shape.reduce((a,b)=>a*b,1),base_offset=g.base_offset||0,max=n?g.shape.reduce((a,d,i)=>a+(d-1)*strides[i],0):0;return{name:g.name,rank:g.shape.length,shape:g.shape,strides,dims:g.dims,base_offset,numel:n,storage_elements:n?base_offset+max+1:0};});
};