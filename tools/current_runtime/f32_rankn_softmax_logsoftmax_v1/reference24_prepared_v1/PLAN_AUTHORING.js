function buildPlan(C,forms,palettes){
 function strides(shape,order){let n=1,s=Array(shape.length).fill(0);for(let k=order.length-1;k>=0;k--){const a=order[k];s[a]=n;n*=Math.max(1,shape[a]);}return s;}
 const cases=forms.map(([name,shape,axis,opt={}],i)=>{
 const count=shape.reduce((a,b)=>a*b,1),order=shape.map((_,i)=>i),actual=opt.strides||strides(shape,opt.order||order),offset=opt.offset||0;
 const view=!!(opt.order||opt.strides||offset),last=count?offset+1+shape.reduce((a,x,j)=>a+(x-1)*actual[j],0):0;
 const storage=count?(view?last+3:count):0,words=Array(storage),b=new Uint8Array(storage*4),v=new DataView(b.buffer),pal=palettes[opt.palette||"normal"];
 for(let j=0;j<storage;j++){words[j]=pal[(j+3*i)%pal.length];v.setUint32(j*4,words[j],true);}
 if(shape.length<5||shape.length>64||count>262144||axis< -shape.length||axis>=shape.length)throw Error("plan scope");
 return {case:i,cohort:"rankn24",name,operations:["softmax","log_softmax"],dtype:0,requires_grad:false,axis,normalized_axis:axis<0?axis+shape.length:axis,shape,strides:actual,logical_count:count,base_shape:view?[storage]:shape,as_strided:view,storage_offset:offset,storage_words:words,storage_hex:Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),storage_pin:C.pin(b),stage_labels:["initial","softmax_explicit","logsoftmax_explicit"],reference_kwargs:{dim:axis},source_candidate_versions:{opcode:63329,version:1,operations:[20,21]}};
 });
 return {schema:"heptatorch.f32-rankn-softmax-logsoftmax.plan24.v1",cohorts:{rankn24:cases.map(x=>x.case)},cases,expected_stages:72,original_limits:{CPU_seconds:90,alarm_seconds:120,outer_seconds:150,AS_bytes:2147483648,nice:19,aggregate_cgroup_enforced:false},scope:"F32 rank5..64; explicit signed single dimension; no gradients; both operators consume the identical predetermined tensor. Observe all typed bit/storage/metadata fields and public53 per phase. No normalization arithmetic is implemented by this observer.",qualification:{fixed_Torch_reference_executed:false,native_executed:false,full_PyTorch:false}};
}