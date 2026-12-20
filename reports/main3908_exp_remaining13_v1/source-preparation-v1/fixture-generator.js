function makeRemaining13Fixture(source,ranknPin){
 const bytes=(words,width)=>words.map(w=>{let v=BigInt(w),s="";for(let k=0;k<width;k++){s+=Number(v&255n).toString(16).padStart(2,"0");v>>=8n;}return s;}).join("");
 const f32=[0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,0x00800000,0x80800000,0x3f000000,0xbf000000,0x3f800000,0xbf800000,0x40000000,0xc0000000,0x40800000,0xc0800000,0x41a00000,0xc1a00000,0x42b00000,0xc2b00000,0x7f800000,0xff800000,0x7fc01234,0xffc01234];
 const h16=[0,0x8000,1,0x8001,0x03ff,0x83ff,0x0400,0x8400,0x3800,0xb800,0x3c00,0xbc00,0x4000,0xc000,0x4900,0xc900,0x7bff,0xfbff,0x7c00,0xfc00,0x7e12,0xfe12,0x7c01,0xfc01];
 const bf16=[0,0x8000,1,0x8001,0x007f,0x807f,0x0080,0x8080,0x3f00,0xbf00,0x3f80,0xbf80,0x4000,0xc000,0x4120,0xc120,0x7f7f,0xff7f,0x7f80,0xff80,0x7fc1,0xffc1,0x7f81,0xff81];
 const seeds=[0x3f800000,0xbf800000,0x3f000000,0xc0000000,0x80000000,0,0x3e800000];
 function spec(dtype,shape,strides=null,offset=0,tracked=false,pattern=f32){
  const count=strides===null?shape.reduce((a,b)=>a*b,1):offset+1+shape.reduce((a,v,k)=>a+(Math.max(v,1)-1)*strides[k],0);
  return {dtype,shape,strides,offset,storage_count:count,requires_grad:tracked,storage_hex:bytes(Array.from({length:count},(_,k)=>pattern[k%pattern.length]),dtype===0?4:2)};
 }
 const layouts=[["scalar",[],null,0],["empty",[0],null,0],["vector",[33],null,0],["matrix",[3,11],null,0],["gapped",[3,7],[17,2],1],["broadcast",[3,7],[0,1],0]];
 const rows=[];function add(family,operation,input,extra){const n=input.shape.reduce((a,b)=>a*b,1);rows.push({index:rows.length,name:family+"/"+operation+"/"+rows.length,family,operation,source:input,seed_hex:input.requires_grad?bytes(Array.from({length:n},(_,k)=>seeds[k%seeds.length]),4):null,...extra});}
 for(const dtype of [5,6])for(const operation of ["tanh","sigmoid","exp"])for(const [label,shape,strides,offset] of [layouts[0],layouts[1],layouts[2],layouts[4]])add("half/"+dtype+"/"+label,operation,spec(dtype,shape,strides,offset,false,dtype===5?h16:bf16),{comparison:"exact_half_words"});
 for(const operation of ["exp","silu"])for(const [label,shape,strides,offset] of layouts)for(const tracked of [false,true])add("F32/"+label,operation,spec(0,shape,strides,offset,tracked),{comparison:"original_activation_F32"});
 for(const [beta,threshold,label] of [["3ff0000000000000","4034000000000000","default"],["bff0000000000000","4034000000000000","negative_beta"],["3ff0000000000000","0000000000000000","zero_threshold"],["3fe0000000000000","3ff0000000000000","half_beta"]])for(const [geometry,shape,strides,offset] of layouts)for(const tracked of [false,true])add("softplus/"+label+"/"+geometry,"softplus",spec(0,shape,strides,offset,tracked),{comparison:"original_activation_F32",beta_u64_hex:beta,threshold_u64_hex:threshold});
 const finite=[0x3e800000,0xbfc00000,0x40000000,0x40500000,0xc0900000,0x3f000000,0x40c00000,0,0x80000000];
 for(const [label,shape,strides,offset,axis] of [["scalar",[],null,0,-1],["empty",[0],null,0,0],["vector",[17],null,0,0],["matrix",[2,3],null,0,1],["gapped",[2,3],[7,2],1,-1],["nonspatial3D",[2,3,2],null,0,0]])for(const tracked of [false,true])add("log_softmax/"+label,"log_softmax",spec(0,shape,strides,offset,tracked,finite),{axis,comparison:"original_forward_nograd_F32"});
 if(rows.length!==108)throw Error("literal108 count");
 return {schema:"heptatorch.main3908.exp.remaining13.literal-regression-inputs.v1",source,native_expected_values_in_source:false,independent_Torch_reference_required:true,lowrank_cases:rows,rankn_original16:ranknPin,old_regressions_unchanged_and_not_claimed_complete:["Half tanh/sigmoid/exp three exhaustive paths and72 legacy refusals per original suite","SiLU820/772","Softplus2984/2216","forward_nograd462+3/243"],private_op21_excluded:true,Scalar97_excluded:true,actual_branch_instrumentation:false,all17_qualified:false,execution_enabled:false};
}
