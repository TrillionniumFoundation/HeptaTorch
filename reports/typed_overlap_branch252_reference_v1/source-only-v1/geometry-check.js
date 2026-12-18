function checkBranch252(basis, producer, edits, h) {
 const need=(x,m)=>{if(!x)throw new Error(m);};
 const pin=t=>({bytes:h.utf8(t).length,sha256:h.sha256(h.utf8(t)),git_sha:h.gitsha(h.utf8(t))});
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 need(pin(basis).bytes===15806&&pin(basis).sha256==="76ce083c0e505dca0ac686d4b3f091d6641da63ef832926e3e36a0e07bde697d","fixed whole original168");
 need(pin(producer).bytes===22830&&pin(producer).sha256==="b282a6ba150615ad36a68e5eee8c71901343686b75cc0dbae4c8783a264060f1","fixed whole branch252");
 need(edits.length===10,"ten whole source edits");
 let f=basis;
 for(const e of edits){need(f.indexOf(e.old)===e.offset_at_edit&&f.indexOf(e.old,e.offset_at_edit+1)===-1,"unique actual forward offset");f=f.slice(0,e.offset_at_edit)+e.new+f.slice(e.offset_at_edit+e.old.length);}
 need(f===producer,"entire forward derivation");
 let inv=producer;
 for(const e of [...edits].reverse()){need(inv.slice(e.offset_at_edit,e.offset_at_edit+e.new.length)===e.new,"exact inverse offset");inv=inv.slice(0,e.offset_at_edit)+e.old+inv.slice(e.offset_at_edit+e.new.length);}
 need(inv===basis,"entire original168 inverse");
 function functions(s){
  const lines=s.match(/.*(?:\n|$)/g).filter(Boolean),out={};
  for(let n=0;n<lines.length;n++){
   const m=lines[n].match(/^( *)def ([A-Za-z_0-9]+)\(/);if(!m)continue;
   let end=n+1;
   for(;end<lines.length;end++){if(!lines[end].trim())continue;const indent=lines[end].match(/^ */)[0].length;if(indent<=m[1].length)break;}
   need(!out[m[2]],"unique lexical function name");out[m[2]]=lines.slice(n,end).join("").trimEnd();
  }return out;
 }
 const oldf=functions(basis),newf=functions(producer),added=Object.keys(newf).filter(n=>!oldf[n]).sort();
 need(same(added,["branch_population","clone_hook","observe_branch"]),"only three new ordinary reference helpers");
 const unchanged=[];
 for(const [name,body]of Object.entries(oldf)){need(name in newf,"all original function names retained");if(name==="main")continue;need(body===newf[name],"entire original function span "+name);unchanged.push({name,...pin(body)});}
 const oldLayout=basis.match(/^  layouts=(\[.*\])$/m),newLayout=producer.match(/^  layouts=(\[.*\])$/m);
 need(oldLayout&&newLayout&&oldLayout[1]===newLayout[1],"same seven literal original leaves");
 const leaves=JSON.parse(newLayout[1].replace(/'/g,'"'));need(leaves.length===7,"seven leaves");
 const branchHelper="def branch_population(layout,extent):\n views=view_population(layout,extent)\n return [dict(pair_index=i,view_indices=list(indices),views=[views[j]for j in indices])\n  for i,indices in enumerate(itertools.combinations(range(len(views)),2))]";
 need(newf.branch_population===branchHelper,"actual producer chooses all six original-view pairs");
 for(const snippet of [
  "for step,(branch_index,rotation)in enumerate(zip((0,1,0),(0,5,11))):",
  "branches[branch_index][-1].backward(seed,retain_graph=True)",
  "for target in targets:target.grad=None",
  "if step==1:","len(held)==11",
  "target_names=['leaf','branch0-clone0','branch0-clone1','branch1-clone0','branch1-clone1']",
  "need(views[0]is not views[1],",
  "record['gradients_after_clear']=[None if t.grad is None else observe_tensor(t.grad)for t in targets]",
  "grads[i]is before_grads[i]and observations[i]==before_observations[i]",
  "original_dual168_executed=False,original_dual168_replaced=False",
  "candidate2962_qualified=False"
 ])need(producer.includes(snippet),"explicit branch/nullable/clear source contract "+snippet);
 function addresses(shape,stride,offset=0){
  need(shape.length===stride.length&&shape.every(x=>Number.isInteger(x)&&x>0)&&stride.every(x=>Number.isInteger(x)&&x>=0)&&Number.isInteger(offset)&&offset>=0,"positive-size nonnegative-stride geometry");
  let out=[offset];for(let k=0;k<shape.length;k++){const next=[];for(const p of out)for(let j=0;j<shape[k];j++)next.push(p+j*stride[k]);out=next;}return out;
 }
 function canonical(shape){let stride=1,out=[];for(let i=shape.length-1;i>=0;i--){out.unshift(stride);stride*=Math.max(1,shape[i]);}return out;}
 function views(extent){return[
 {label:"wide_overlap_zero_origin",shape:[2,extent+1,1],stride:[1,1,1],offset:0},
 {label:"wide_overlap_leaf_origin",shape:[2,extent+1,1],stride:[1,1,1],offset:1},
 {label:"step2_overlap_zero_origin",shape:[2,2,1],stride:[2,2,1],offset:0},
 {label:"tail_overlap",shape:[2,2,1],stride:[1,1,1],offset:extent}];}
 function checkView(v,capacity){const a=addresses(v.shape,v.stride,v.offset);need(a.length>0&&a.every(x=>x<capacity),"unchanged physical capacity");need(new Set(a).size<a.length,"real view overlap");return a;}
 const pairs=[];for(let a=0;a<4;a++)for(let b=a+1;b<4;b++)pairs.push([a,b]);
 function checkPair(indices,planned,capacity){need(indices.length===2&&indices[0]!==indices[1]&&indices.every(x=>Number.isInteger(x)&&x>=0&&x<4),"two distinct original families");return indices.map(x=>checkView(planned[x],capacity));}
 const expectedPresence=[[true,true,true,false,false],[true,true,true,true,true],[true,true,true,false,false]];
 const branches=[0,1,0],rotations=[0,5,11],targetNames=["leaf","branch0-clone0","branch0-clone1","branch1-clone0","branch1-clone1"];
 const cases=[],coincident=[],controls=[];
 for(const dtype of[5,6])for(const leaf of leaves){
  const relative=addresses(leaf.shape,leaf.stride),extent=Math.max(...relative)+1,capacity=extent+4;
  need(leaf.offset===1&&new Set(relative).size<relative.length,"unchanged overlapping leaf and offset");
  const planned=views(extent);
  for(let pairIndex=0;pairIndex<pairs.length;pairIndex++){
   const indices=pairs[pairIndex],actual=checkPair(indices,planned,capacity),pairViews=indices.map(i=>planned[i]);
   const equalMetadata=same(pairViews[0].shape,pairViews[1].shape)&&same(pairViews[0].stride,pairViews[1].stride)&&pairViews[0].offset===pairViews[1].offset;
   for(const pattern of["positive_integers","mixed_special","signed_zero"]){
    const id="d"+dtype+"-"+leaf.label+"-p"+pairIndex+"-"+pairViews[0].label+"__"+pairViews[1].label+"-"+pattern;
    const visited=[false,false],steps=[];let heldCount=0;const hooks=[0,0,0,0,0];
    for(let step=0;step<3;step++){
     const branch=branches[step],v=pairViews[branch],seedStride=canonical(v.shape).map(x=>2*x),seedAddresses=addresses(v.shape,seedStride,1);
     const selected=[0,1+2*branch,2+2*branch],deltas=targetNames.map((_,i)=>Number(selected.includes(i)));
     for(let i=0;i<5;i++)hooks[i]+=deltas[i];
     visited[branch]=true;const presence=[true,visited[0],visited[0],visited[1],visited[1]];
     need(same(presence,expectedPresence[step]),"all nullable gradient target states");
     heldCount+=presence.filter(Boolean).length;
     steps.push({step,branch_index:branch,rotation:rotations[step],gradient_presence:presence,visited_targets:selected,hook_deltas:deltas,held_observations_so_far:heldCount,seed_shape:v.shape,seed_stride:seedStride,seed_offset:1,seed_addresses:seedAddresses,seed_capacity_words:Math.max(...seedAddresses)+4,clear_all_five_after:step===1});
     if(step===1){visited[0]=false;visited[1]=false;}
    }
    need(same(hooks,[3,2,2,1,1])&&heldCount===11,"nine hook calls and eleven held observations");
    cases.push({id,dtype,pattern,leaf,pair_index:pairIndex,view_indices:indices,views:pairViews,views_absolute_addresses:actual,leaf_relative_addresses:relative,leaf_extent:extent,original_leaf_capacity_words:capacity,view_metadata_equal:equalMetadata,required_distinct_actual_view_objects:true,clone_depth_per_branch:2,gradient_targets:targetNames,steps,actual_Torch_executed:false,native_candidate_qualified:false});
    if(equalMetadata)coincident.push(id);
   }
  }
 }
 need(cases.length===252&&new Set(cases.map(x=>x.id)).size===252,"complete distinct252");
 need(coincident.length===6&&coincident.every(id=>id.includes("rank6_all_zero-p4-")),"retain exact original coincident-metadata families without changing population");
 for(const [name,fn]of [
 ["nonoverlapping_view",()=>checkView({shape:[2,2,1],stride:[2,1,1],offset:0},5)],
 ["past_original_capacity",()=>checkView({shape:[2,2,1],stride:[2,2,1],offset:1},5)],
 ["unplanned_empty",()=>checkView({shape:[2,0,1],stride:[1,1,1],offset:0},5)],
 ["duplicate_view_family",()=>checkPair([0,0],views(3),7)],
 ["unknown_view_family",()=>checkPair([0,4],views(3),7)]
 ]){let rejected=false;try{fn();}catch{rejected=true;}need(rejected,"negative geometry control "+name);controls.push({name,rejected:true});}
 return {report:{schema:"heptatorch.branch252.source-geometry-v8.v1",status:"PASS_COMPLETE168_BYTE_INVERSE_AND_ALL252_INTEGER_GEOMETRIES_ONLY",runtime:"functions V8",parent:pin(basis),producer:pin(producer),source_edits:10,whole_forward_equal:true,whole_inverse_equal:true,unchanged_original_function_spans:unchanged,added_functions:added,leaf_geometries:7,view_families:4,view_pairs:6,dtypes:2,patterns:3,cases:252,planned_backward_calls:756,planned_gradient_targets_per_step:5,planned_nullable_target_observations:3780,planned_hook_calls:2268,planned_held_observations:2772,expected_per_case_presence:expectedPresence,expected_hook_calls_per_case:[3,2,2,1,1],expected_held_observations_per_case:11,capacity_min:Math.min(...cases.map(x=>x.original_leaf_capacity_words)),capacity_max:Math.max(...cases.map(x=>x.original_leaf_capacity_words)),maximum_view_elements:Math.max(...cases.flatMap(x=>x.views_absolute_addresses.map(a=>a.length))),coincident_view_metadata_cases:coincident,coincident_metadata_scope:"Six planned cases have two distinct view Tensor objects with identical metadata: rank6_all_zero pair(1,3). The original pair population is preserved.",negative_controls:controls,original168_replaced:false,Python_AST_executed:false,prepared_Python_source_checker_executed:false,Torch_executed:false,HIA_executed:false,native_executed:false,new_H_job_started:false,candidate2962_qualified:false},population:{schema:"heptatorch.branch252.complete-integer-population.v1",cases,cases_count:252,planned_backward_calls:756,source_only:true}};
}
