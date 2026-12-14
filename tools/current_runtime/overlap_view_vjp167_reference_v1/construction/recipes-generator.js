(function makeRecipes(){
const W={
0:{width:4,zero:"00000000",negzero:"80000000",one:"3f800000",negone:"bf800000",half_ulp:"33800000",sub:"00000001",negsub:"80000001",maxsub:"007fffff",negmaxsub:"807fffff",max:"7f7fffff",inf:"7f800000",ninf:"ff800000",nan:"7fc12345"},
4:{width:8,zero:"0000000000000000",negzero:"8000000000000000",one:"3ff0000000000000",negone:"bff0000000000000",half_ulp:"3ca0000000000000",sub:"0000000000000001",negsub:"8000000000000001",maxsub:"000fffffffffffff",negmaxsub:"800fffffffffffff",max:"7fefffffffffffff",inf:"7ff0000000000000",ninf:"fff0000000000000",nan:"7ff8000000000123"},
5:{width:2,zero:"0000",negzero:"8000",one:"3c00",negone:"bc00",half_ulp:"1000",sub:"0001",negsub:"8001",maxsub:"03ff",negmaxsub:"83ff",max:"7bff",inf:"7c00",ninf:"fc00",nan:"7e55"},
6:{width:2,zero:"0000",negzero:"8000",one:"3f80",negone:"bf80",half_ulp:"3b80",sub:"0001",negsub:"8001",maxsub:"007f",negmaxsub:"807f",max:"7f7f",inf:"7f80",ninf:"ff80",nan:"7fc5"}};
const kinds=["equal_repeat_per_write_ties","unequal_repeat_axis_permutation","conservative_no_duplicate_negzero","conservative_no_duplicate_permutation","nonoverlap_copy_raw_specials","seed_self_overlap","seed_zero_stride","subnormal_cancellation","overlap_nonfinite","late_overflow","view_zero_stride_presum_excluded","rank64_singleton_padded_repeat"];
const max=9223372036854775807n;
const product=a=>a.reduce((x,y)=>x*y,1);
const cstrides=a=>{let v=1;return a.map(()=>0).map((_,i)=>{let z=1;for(let j=i+1;j<a.length;j++)z*=a[j];return z;});};
const extent=(shape,strides)=>shape.reduce((x,n,i)=>x+BigInt(n-1)*BigInt(strides[i]),0n);
const offsets=(shape,strides,offset)=>Array.from({length:product(shape)},(_,i)=>{let q=BigInt(i),v=BigInt(offset);for(let a=shape.length-1;a>=0;a--){v+=(q%BigInt(shape[a]))*BigInt(strides[a]);q/=BigInt(shape[a]);}return Number(v);});
const little=s=>s.match(/../g).reverse().join("");
const geometry=(dtype,shape,strides,offset,wordNames)=>{
 const amount=offset+Number(extent(shape,strides))+1+2,words=Array.from({length:amount},(_,i)=>W[dtype][wordNames[i%wordNames.length]]);
 return {dtype,shape:[...shape],strides:[...strides],storage_offset_elements:offset,storage_elements:amount,physical_hex:words.map(little).join("")};
};
const overwrite=(g,names)=>{const w=W[g.dtype].width,words=g.physical_hex.match(new RegExp(".{"+(2*w)+"}","g")),addresses=offsets(g.shape,g.strides,g.storage_offset_elements);for(let i=0;i<addresses.length;i++)words[addresses[i]]=little(W[g.dtype][names[i%names.length]]);g.physical_hex=words.join("");};
const result=[];
for(const dtype of[0,4,5,6])for(const kind of kinds){
 let bshape=[1,1,1,1,16],vshape=[1,1,1,3,3],vstrides=[max,0,max,1,1],sstrides=null;
 let seedNames=["one","half_ulp","sub","half_ulp","negone","negzero","zero","sub","negsub"],nativeStatus=0,reason=null;
 if(kind==="equal_repeat_per_write_ties"){bshape=[1,1,1,1,8];seedNames=["zero","zero","one","zero","half_ulp","zero","half_ulp","zero","zero"];}
 if(kind==="unequal_repeat_axis_permutation"){vshape=[1,3,1,2,1];vstrides=[max,1,0,2,max];seedNames=["one","half_ulp","negzero","sub","half_ulp","negsub"];}
 if(kind==="conservative_no_duplicate_negzero"){vshape=[1,1,1,2,3];vstrides=[max,0,max,3,2];seedNames=["negzero","zero","negzero","zero","negzero","zero"];}
 if(kind==="conservative_no_duplicate_permutation"){vshape=[1,1,1,3,2];vstrides=[max,0,max,2,3];seedNames=["negzero","zero","negzero","zero","negzero","zero"];}
 if(kind==="nonoverlap_copy_raw_specials"){vshape=[1,1,1,2,3];vstrides=[max,0,max,5,2];seedNames=["negzero","zero","nan","sub","negsub","maxsub"];}
 if(kind==="seed_self_overlap"){sstrides=[0,max,0,1,1];seedNames=["one","half_ulp","negzero","sub","negsub"];}
 if(kind==="seed_zero_stride"){sstrides=[0,max,0,0,1];seedNames=["one","negzero","sub"];}
 if(kind==="subnormal_cancellation")seedNames=["sub","maxsub","negsub","negmaxsub","sub","negsub","zero","negzero","sub"];
 if(kind==="overlap_nonfinite"){seedNames=["one","one","nan","inf","ninf","zero","one","sub","negzero"];nativeStatus=2;reason="nonfinite seed is outside the accumulating branch domain";}
 if(kind==="late_overflow"){seedNames=["one","max","zero","max","zero","zero","zero","zero","zero"];nativeStatus=2;reason="a finite partial sum overflows after earlier writes";}
 if(kind==="view_zero_stride_presum_excluded"){vstrides=[max,0,max,0,1];seedNames=["one","sub","negzero"];nativeStatus=2;reason="non-singleton zero-stride view requires an upstream pre-sum not implemented by wire167";}
 if(kind==="rank64_singleton_padded_repeat"){bshape=[...Array(63).fill(1),8];vshape=[...Array(61).fill(1),3,1,3];vstrides=[...Array(61).fill(max),1,max,1];sstrides=[...Array(61).fill(0),1,max,3];seedNames=["one","half_ulp","sub","half_ulp","negone","negzero","zero","sub","negsub"];}
 const base=geometry(dtype,bshape,cstrides(bshape),3,["zero","one","negone","negzero","sub"]);
 const view={shape:vshape,strides:vstrides,storage_offset_elements:4};
 const seed=geometry(dtype,vshape,sstrides||cstrides(vshape),2,seedNames);
 if(!sstrides)overwrite(seed,seedNames);
 const index=result.length;
 if(Number(extent(vshape,vstrides))+1+1>product(bshape))throw Error("view extent");
 result.push({index,operation:"overlap_view_seeded_vjp",kind,base,view,seed,seed_alias:false,
 implementation_domain:nativeStatus===0?"supported":"unsupported",implementation_rejection_reason:reason,
 planned_native_status:nativeStatus,reference_expected_status:null,
 reference_operation:"torch.autograd.grad(view, base, seed, retain_graph=True, create_graph=False)[0]",
 export_operation:"raw_grad.detach().clone(memory_format=torch.contiguous_format)",
 forward_reference_credit:false,release_order:index%2===0?"view_then_base":"base_then_view",
 late_valid_then_malformed_control:nativeStatus===0});
}
if(result.length!==48)throw Error("fixed48");
return result;
})
