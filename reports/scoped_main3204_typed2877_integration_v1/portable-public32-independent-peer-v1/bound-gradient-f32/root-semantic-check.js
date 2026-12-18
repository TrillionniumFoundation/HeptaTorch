function verifyBoundGradientSemanticEvidence(phases,review,reference){
 const need=(x,m)=>{if(!x)throw Error("root bound-gradient semantics: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const bytes=h=>Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16)),q=(b,at)=>{need(at>=0&&at+8<=b.length,"complete wire word");let v=0n;for(let i=7;i>=0;i--)v=(v<<8n)|BigInt(b[at+i]);return v;};
 const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),wordBytes=words=>{const b=new Uint8Array(words.length*8);for(let i=0;i<words.length;i++){let v=BigInt(words[i]);need(v>=0n&&v<(1n<<64n),"wire integer");for(let j=0;j<8;j++){b[8*i+j]=Number(v&255n);v>>=8n;}}return b;};
 const handles={},resolve=x=>String(typeof x==="string"&&x.startsWith("$")?BigInt(handles[x.slice(1)]):BigInt(x));let frames=0,probes=0;
 for(const p of phases){
  for(const row of p.rows){
   const a=row.action;
   if(a.kind==="probe"){need(!row.history&&row.probe.function===a.function&&eq(row.probe.arguments,a.args.map(resolve))&&row.probe.return_value==="1","complete probe arguments");probes++;continue;}
   const h=row.history,request=bytes(h.request_hex),response=bytes(h.response_hex);let expected,payload="";
   if(a.kind==="create"){const r=a.recipe,g=wordBytes([r.dtype,r.shape.length,r.offset,r.storage_elements,...r.shape,...r.strides]);payload=hex(g)+r.physical_hex;expected=[147,1,1,96,g.length,96+g.length,r.physical_hex.length/2,0].map(String);}
   else {need(a.kind==="enter","only original public action");expected=a.words.map(resolve);}
   need(h.request_words.length===1&&eq(h.request_words[0],expected),"every actual command word equals planned public action");
   need(q(request,0)===3688527548797375560n&&q(request,8)===1n&&q(request,16)===BigInt(request.length)&&q(request,24)===0n,"complete request header");
   for(let i=0;i<8;i++)need(q(request,32+i*8)===BigInt(expected[i]),"every encoded request word");
   need(hex(request.slice(96))===payload,"all actual create geometry and physical payload bytes");
   need(h.status==="0"&&q(response,0)===3688536413609874504n&&q(response,8)===3n&&q(response,24)===0n,"complete successful reply header");
   need(h.attempts.length===1&&h.attempts[0].entry_returned===String(response.length)&&h.attempts[0].entry_response_hex===h.response_hex,"entire actual entry extent/reply");
   need(h.value===(response.length>=64?String(q(response,48)):null),"actual returned value word");
   if(a.save_as&&h.value!==null)handles[a.save_as]=h.value;frames++;
  }
  need(eq(handles,p.handles),"all actual public handle names across phases");
 }
 const mat=phases[2].rows.find(r=>r.history?.request_words?.[0]?.[0]==="32");need(mat,"actual opcode32 row");
 const request=mat.history.request_words[0],before=mat.complete_before_owner,after=mat.complete_after_owner,find=(o,token)=>Object.values(o.complete_live_nodes).find(n=>n.tensor?.token===token),left=find(before,request[1]),right=find(before,request[2]),result=find(after,mat.history.value);need(left&&right&&result,"complete public operand/result nodes");
 function recipe(n){const width=n.dtype===0?4:8;return{dtype:n.dtype,shape:n.shape.map(Number),strides:n.strides.map(Number),offset:Number(n.complete_descriptor_words[29])/width,storage_elements:n.data.length/width,width,physical_hex:n.data.complete_data_hex};}
 const ar=recipe(left),br=recipe(right),ref=reference(ar,br),recorded=review.exact_result.complete_reference;
 need(eq(ar,recorded.left_recipe)&&eq(br,recorded.right_recipe)&&eq(ref,recorded.expected),"independent reference from fully decoded operand bytes");
 need(left.rank===5&&left.dtype===0&&left.requires_grad==="0"&&left.operation==="0"&&left.own_gradient_node==="0"&&left.own_gradient_incarnation==="0"&&left.bound_gradient_flag==="0"&&left.gradient_binding_references==="1"&&left.total_node_references==="1"&&left.public_count==="1","exact original bound-gradient subdomain");
 need(result.logical_hex===ref.logical_hex&&eq(result.shape,ref.shape)&&eq(result.strides,ref.strides),"every result bit and geometry");
 const read=phases[2].rows.find(r=>r.action.label==="public147 read complete matmul result values");need(read.history.response_hex.slice(2*review.exact_result.public_read_payload_offset)===ref.logical_hex,"all public read payload bits");
 let nodes=0,rows=0;for(const[n,v]of Object.entries(before.complete_live_nodes)){need(eq(v,after.complete_live_nodes[n]),"all old node/descriptor/data/geometry fields");nodes++;}
 for(const[k,table]of Object.entries(before.complete_live_tables))for(const[t,v]of Object.entries(table)){need(eq(v,after.complete_live_tables[k][t]),"all old live object table fields");rows++;}
 need(nodes===5&&rows===25,"exact preserved population");
 need(mat.source_coverage.edges.includes("matmul.start>selected")&&mat.source_coverage.calls.some(x=>x.includes(":scoped3204_rankn_forward_v1_tensor")),"actual selected new matmul path");
 const clear=phases[3].rows.find(r=>String(r.action.words?.[0])==="60020"&&String(r.action.words?.[1])==="1"&&String(r.action.words?.[2])==="4");need(clear,"original clear request");
 const gb=clear.complete_before_owner.complete_live_nodes[left.node],ga=clear.complete_after_owner.complete_live_nodes[left.node],rootNode=String(review.actual_boundary_values.binding_owner_node),rb=clear.complete_before_owner.complete_live_nodes[rootNode],ra=clear.complete_after_owner.complete_live_nodes[rootNode];
 need(gb.gradient_binding_references==="1"&&ga.gradient_binding_references==="0"&&gb.total_node_references==="1"&&ga.total_node_references==="0"&&ga.public_count==="1","binding release preserves separate live public permission");
 need(ra.bound_gradient_flag==="0"&&ra.own_gradient_node==="0"&&ra.own_gradient_incarnation==="0","all root own-grad metadata cleared");
 for(const k of["tensor","data","version","geometry","logical_hex"])need(eq(gb[k],ga[k]),"whole live gradient "+k+" preserved");
 const diffs=(a,b)=>a.complete_descriptor_words.flatMap((v,i)=>v===b.complete_descriptor_words[i]?[]:[{byte_offset:i*8,before:v,after:b.complete_descriptor_words[i]}]);
 const final=phases.at(-1).rows.at(-1).complete_after_owner;
 need(Object.keys(final.complete_live_nodes).length===0&&Object.keys(final.complete_live_tables[1]).length===0&&Object.keys(final.complete_live_tables[3]).length===0,"all final Tensor/Version/descriptors released");
 return{public_frames:frames,readonly_probes:probes,every_planned_request_and_payload_verified:true,preserved_complete_nodes:nodes,preserved_live_object_rows:rows,exact_result:ref,old_root_binding: {flag:rb.bound_gradient_flag,node:rb.own_gradient_node,incarnation:rb.own_gradient_incarnation},root_descriptor_changes:diffs(rb,ra),gradient_descriptor_changes:diffs(gb,ga),final_live_nodes:0,final_live_tensor_rows:0,final_live_version_rows:0,final_remaining_storage_rows:Object.keys(final.complete_live_tables[2]).length,final_remaining_hold_rows:Object.keys(final.complete_live_tables[6]).length,native:false,Torch:false,production:"HOLD"};
}