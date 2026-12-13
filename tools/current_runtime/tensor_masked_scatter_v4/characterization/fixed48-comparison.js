function(cases,rows,prediction) {
 const need=(x,m)=>{if(!x)throw new Error(m)},canon=x=>Array.isArray(x)?"["+x.map(canon).join(",")+"]":x&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}":JSON.stringify(x),eq=(a,b,m)=>need(canon(a)===canon(b),m);
 const dtypeNames={0:"torch.float32",1:"torch.bool",2:"torch.int64",4:"torch.float64",5:"torch.float16",6:"torch.bfloat16"},widths={0:4,1:1,2:8,4:8,5:2,6:2},fillTwo={0:"00000040",1:"01",2:"0200000000000000",4:"0000000000000040",5:"0040",6:"0040"};
 const keys=["shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"];
 const numel=s=>s.includes(0)?0:s.reduce((a,n)=>a*n,1);
 function logical(t){const n=numel(t.shape),w=widths[t.dtype];let out="";for(let j=0;j<n;j++){let rem=j,at=t.offset;for(let a=t.shape.length-1;a>=0;a--){at+=(rem%t.shape[a])*t.strides[a];rem=Math.floor(rem/t.shape[a]);}need(rem===0&&at>=0&&(at+1)*w*2<=t.raw.length,"logical full capacity");out+=t.raw.slice(at*w*2,(at+1)*w*2);}return out;}
 function contiguous(t){if(numel(t.shape)===0)return true;let step=1;for(let a=t.shape.length-1;a>=0;a--){if(t.shape[a]!==1){if(t.strides[a]!==step)return false;step*=t.shape[a];}}return true;}
 function cl(t){if(t.shape.length!==4)return false;let step=1;for(const a of [1,3,2,0]){if(t.shape[a]!==1){if(t.strides[a]!==step)return false;step*=t.shape[a];}}return true;}
 function snap(t,v){return {shape:t.shape,strides:t.strides,numel:numel(t.shape),storage_offset:t.offset*widths[t.dtype],storage_bytes:t.raw.length/2,version:v,requires_grad:0,is_leaf:true,grad_fn:null,physical_hex:t.raw,logical_hex:logical(t),contiguous:contiguous(t),channels_last:cl(t),dtype:dtypeNames[t.dtype],element_width:widths[t.dtype],is_view:false,base_is_none:true};}
 const summaries=[];
 need(rows.length===cases.length&&rows.length===48&&prediction.rows.length===48,"complete fixed48 denominator");
 for(let i=0;i<48;i++){
  const c=cases[i],r=rows[i],p=prediction.rows[i],vals={},versions={};
  need(c.index===i&&p.index===i,"fixed original order");eq(r.spec,c,"full case spec "+i);
  for(const name of ["self","mask","source"]){const b=c.bindings[name],g=c[name];if(b.kind==="same"){need(vals[b.of],"prior same");vals[name]=vals[b.of];continue;}const prev=b.kind==="detached"?vals[b.of]:null;need(b.kind==="new"||prev,"prior detached");vals[name]={dtype:prev?prev.dtype:g.dtype,shape:g.shape.slice(),strides:g.strides.slice(),offset:g.offset,raw:prev?prev.raw:g.physical_hex,storage:prev?prev.storage:name,version:prev?prev.version:name,tensor:name};if(!prev&&c.construction[name]==="expand")vals[name].strides=g.shape.map(n=>n===1?1:0);versions[vals[name].version]??=0;}
  const all=()=>Object.fromEntries(["self","mask","source"].map(n=>[n,snap(vals[n],versions[vals[n].version])]));
  const rel=()=>Object.fromEntries([["self","mask"],["self","source"],["mask","source"]].map(([l,q])=>[l+"--"+q,{same_tensor:vals[l]===vals[q],same_storage:vals[l].storage===vals[q].storage,left_version:versions[vals[l].version],right_version:versions[vals[q].version]}]));
  eq(r.before,all(),"all17 original input snapshots "+i);eq(r.input_relationship,rel(),"complete input relation "+i);
  need(r.stage==="operator","all frozen inputs actually constructed "+i);eq(r.input_after,all(),"all original input fields after operation "+i);need(r.inputs_unchanged_by_operation===true,"input unchanged flag "+i);eq(r.relationship_after,rel(),"input relationship unchanged "+i);
  if(p.revision.status==="rejected"){need(r.status==="REJECTED"&&r.error_type==="RuntimeError"&&typeof r.message==="string"&&r.message.length>0,"observed rejection class "+i);summaries.push({index:i,status:"REJECTED",predicted_reason:p.revision.reason,error_type:r.error_type,message:r.message});continue;}
  need(r.status==="SUCCESS","actual successful status "+i);
  const pr=p.revision,y={dtype:pr.dtype,shape:pr.shape,strides:pr.strides,offset:0,raw:pr.physical_hex};
  eq(Object.keys(r.output).sort(),keys.slice().sort(),"exact17 output fields "+i);
  eq(r.output,snap(y,0),"all17 output expected bytes/metadata/Version "+i);
  const relations=Object.fromEntries(["self","mask","source"].map(n=>[n,{same_tensor:false,same_storage:false}]));
  eq(r.output_relationship,relations,"fresh result identity and Storage "+i);eq(r.output_alias_relationship,{same_tensor:false,same_storage:true},"actual detached alias identity "+i);
  eq(r.output_alias_before_mutation,snap(y,0),"complete output alias before mutation "+i);
  need(r.fill_returns_same_alias===true,"public fill identity "+i);
  const mutated={...y,raw:fillTwo[y.dtype].repeat(pr.numel)};
  eq(r.output_after_mutation,snap(mutated,1),"all17 output after alias fill "+i);eq(r.output_alias_after_mutation,snap(mutated,1),"all17 output alias after fill "+i);
  eq(r.inputs_after_output_mutation,all(),"all inputs unchanged by output mutation "+i);
  need(r.release_order===(i%2?"alias_then_output":"output_then_alias"),"actual release order "+i);
  eq(r.output_survivor,snap(mutated,1),"complete survivor after first release "+i);eq(r.inputs_after_output_release,all(),"all inputs after both output releases "+i);
  need(Array.isArray(r.input_version_witnesses)&&r.input_version_witnesses.length===3,"all three input Version witnesses "+i);
  for(let k=0;k<3;k++){const name=["self","mask","source"][k],w=r.input_version_witnesses[k],target=vals[name],empty={...target,shape:[0],strides:[1],offset:0};need(w.target===name&&w.fill_returns_same_tensor===true,"witness target/public identity "+i+"/"+name);eq(w.alias_before,snap(empty,versions[target.version]),"witness before "+i+"/"+name);versions[target.version]++;eq(w.alias_after,snap(empty,versions[target.version]),"witness after "+i+"/"+name);eq(w.inputs_after,all(),"all input Version groups/unchanged bytes "+i+"/"+name);eq(w.relationship_after,rel(),"all alias identity relations after witness "+i+"/"+name);}
  eq(r.inputs_after_all_witness_releases,all(),"all original inputs after witness release "+i);
  summaries.push({index:i,status:"SUCCESS",initial_version:r.output.version,output_bytes:r.output.storage_bytes,selected:pr.selected,dtype:r.output.dtype,original_candidate_version_difference:p.original.initial_version!==r.output.version,original_candidate_physical_difference:p.original.physical_hex!==r.output.physical_hex,all17_output_fields:true,three_inputs_complete:true,output_and_alias_mutation_and_release:true,three_input_Version_witnesses:true});
 }
 return {schema:"heptatorch.masked-scatter161.fixed48-independent-byte-comparison.v1",scope:"Pure integer/byte comparison with full original observations; not product HIA execution, not native, not general/full-schema qualification; observed error messages retained, no independent exact error-word prediction",cases:48,success:summaries.filter(x=>x.status==="SUCCESS").length,rejected:summaries.filter(x=>x.status==="REJECTED").length,initial_output_versions:[...new Set(summaries.filter(x=>x.status==="SUCCESS").map(x=>x.initial_version))],original_candidate_version_differences:summaries.filter(x=>x.original_candidate_version_difference).map(x=>x.index),original_candidate_physical_differences:summaries.filter(x=>x.original_candidate_physical_difference).map(x=>x.index),case_summaries:summaries};
}