(function classify(cases){
return cases.map(c=>{
 const axes=c.shape.map((n,i)=>({n:BigInt(n),s:BigInt(c.strides[i]),axis:i})).filter(x=>x.n>1n);
 const span=axes.reduce((s,x)=>s+(x.n-1n)*x.s,0n),delta=BigInt(c.view_storage_offset_elements-c.base_storage_offset_elements);
 if(c.shape.length<5||c.shape.length>64||c.shape.some(x=>x<=0)||axes.some(x=>x.s<=0n)||span>BigInt(c.base_numel)-delta-1n)throw Error("outside supported example");
 let hia=true;
 for(const x of axes){let prefix=0n;for(const y of axes)if(x.axis!==y.axis){if(x.s===y.s)hia=false;if(y.s<x.s){if(y.s>(262144n-prefix)/(y.n-1n))hia=false;prefix+=(y.n-1n)*y.s;}}if(x.s<=prefix)hia=false;}
 let max=0n,torchOverlap=false;for(const x of [...axes].sort((a,b)=>a.s<b.s?-1:a.s>b.s?1:0)){if(x.s<=max){torchOverlap=true;break;}max+=x.s*(x.n-1n);}
 if(hia===torchOverlap)throw Error("classification mismatch");
 const count=c.shape.reduce((a,b)=>a*b,1),offsets=[];
 for(let i=0;i<count;i++){let v=BigInt(i),at=0n;for(let a=c.shape.length-1;a>=0;a--){const size=BigInt(c.shape[a]);at+=(v%size)*BigInt(c.strides[a]);v/=size;}offsets.push(String(at));}
 return{name:c.name,rank:c.shape.length,view_numel:count,extent:String(span),delta:String(delta),HIA_nonoverlap:hia,pinned_upstream_maybe_overlap:torchOverlap,actual_duplicate_addresses:new Set(offsets).size!==offsets.length,logical_offsets:offsets,semantic_branch:hia?"unchanged copy; seed words retained":"zero initialized index-add order; each contribution narrows",numerical_observation_executed:false};
});
})
