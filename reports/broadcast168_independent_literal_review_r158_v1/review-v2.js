return function review(input, hash) {
 const fail=(ok,msg)=>{if(!ok)throw Error(msg);};
 const canonical=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canonical).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canonical(x[k])).join(",")+"}";
 const same=(a,b)=>canonical(a)===canonical(b);
 const pin=s=>({bytes:hash.utf8(s).length,sha256:hash.sha256(s)});
 for(const [key,want] of Object.entries(input.pins))fail(same(pin(input[key]),want),"complete fixed raw "+key);
 const packet=JSON.parse(input.parent),cases=JSON.parse(input.cases),origin=JSON.parse(input.origin);
 fail(Object.keys(packet.files).length===46,"whole46-file parent");
 for(const [name,row] of Object.entries(packet.files))fail(same(pin(row.text),row.pin),"entire parent source "+name);
 const old96=JSON.parse(packet.files["basis-cases96.json"].text),old80=JSON.parse(packet.files["cases.json"].text);
 fail(old96.length===96&&old80.length===80&&cases.length===168&&origin.rows.length===168,"entire literal populations");
 fail(same(origin.complete_fixture,pin(input.cases))&&same(origin.parent96,pin(packet.files["basis-cases96.json"].text))&&same(origin.parent80,pin(packet.files["cases.json"].text)),"complete origin source bindings");
 const ops=["add","sub","mul","div"],flags=[[true,false],[false,true],[true,true]],scope="positive_rank4_broadcast_distinct_leaf";
 const count={cases:168,events:0,backwards:0,errors:0,mutations:0,releases:0};
 const per=[],savedCases=[],names=new Set(),opErrors={add:0,sub:0,mul:0,div:0};
 const multiply=a=>a.reduce((p,v)=>p*v,1);
 const output=(a,b)=>{const rank=Math.max(a.length,b.length),x=Array(rank-a.length).fill(1).concat(a),y=Array(rank-b.length).fill(1).concat(b);fail(x.every((v,i)=>v===y[i]||v===1||y[i]===1),"right-aligned compatible positive geometry");return x.map((v,i)=>Math.max(v,y[i]));};
 for(let id=0;id<168;id++){
  const c=cases[id],o=origin.rows[id];fail(c.id===id&&o.id===id&&!names.has(c.name),"complete unique original case IDs");names.add(c.name);
  fail(ops[c.operation_selector-1]===c.operation&&c.shared_parent===false&&c.scope===scope&&flags.some(x=>same(x,c.requires_grad)),"closed operation/leaf/gradient source domain");
  fail(Array.isArray(c.tensors)&&c.tensors.length===2,"exact two distinct shape inputs");
  for(const t of c.tensors){
   fail(t.dtype===4&&t.shape.length===t.strides.length&&t.shape.length<=4&&t.shape.every(x=>Number.isSafeInteger(x)&&x>0)&&t.strides.every(x=>Number.isSafeInteger(x)&&x>=0)&&Number.isSafeInteger(t.offset)&&t.offset>=0,"complete declared rank4 positive extent/nonnegative stride source domain");
   fail(multiply(t.shape)>=1&&multiply(t.shape)<=256&&typeof t.physical_hex==="string"&&/^[0-9a-f]+$/.test(t.physical_hex)&&t.physical_hex.length%16===0,"entire physical F64 input encoding");
   const last=t.offset+t.shape.reduce((p,n,i)=>p+(n-1)*t.strides[i],0);
   fail(last<t.physical_hex.length/16,"every possible logical input address bounded by entire recorded physical bytes");
  }
  fail(!same(c.tensors[0].shape,c.tensors[1].shape),"all declared cases exercise distinct shapes");
  const shape=output(c.tensors[0].shape,c.tensors[1].shape),numel=multiply(shape);
  fail(shape.length<=4&&numel>=1&&numel<=256,"complete declared broadcast output extent");
  fail(same(origin.shape_rows[id],{id,output_shape:shape,output_numel:numel}),"entire literal output provenance row");
  const saved={left:["mul","div"].includes(c.operation)&&c.requires_grad[1],right:c.operation==="div"||(c.operation==="mul"&&c.requires_grad[0])};
  if(id<120){
   const geometry=Math.floor(id/12),op=Math.floor(id%12/3),flag=id%3;
   fail(c.operation===ops[op]&&same(c.requires_grad,flags[flag])&&same(c.tensors,cases[geometry*12].tensors),"complete10x4x3 literal tensor/operation/flag product");
   fail(same(c.actions,["backward_0","backward_1","backward_2"])&&c.error_events===0&&c.scenario===(o.original96_full_row?o.original96_full_row.scenario:"ordinary")&&c.retained===[2,3,4,5,9].includes(geometry),"all original ordinary three-seed routes and retention");
   fail(o.kind==="geometry"&&o.geometry_index===geometry&&same(o.flags,c.requires_grad)&&o.geometry===origin.geometry_classes[geometry],"full geometry provenance");
  }else{
   const local=id-120,op=Math.floor(local/12),flag=Math.floor(local%12/4),kind=local%4;
   fail(c.operation===ops[op]&&same(c.requires_grad,flags[flag])&&same(c.tensors,cases[0].tensors)&&c.retained===false,"complete4x3x4 lifecycle product and original row-column inputs");
   fail(o.kind==="lifecycle"&&same(o.flags,c.requires_grad)&&same(o.declared_saved_dependency,saved),"full independent Saved-dependency matrix");
   const source=o.original80_full_action_source;
   fail(source&&same(source,old80[source.id]),"whole recorded lifecycle action source unchanged");
   if(kind===0){
    const action=flag===0?"release_right":flag===1?"release_left":"release_both";
    fail(c.scenario===action&&same(c.actions,[action,"backward_0","backward_1","backward_2"])&&c.error_events===0&&same(c.actions,source.actions)&&o.action_source_projection_unchanged===true,"original four release actions and all three following backwards");
   }else if(kind===1||kind===2){
    const side=kind===1?"left":"right",error=Number(saved[side]),action=error?"backward_saved_error":"backward_after_unsaved_mutation";
    fail(same(c.actions,["mutate_"+side,action])&&same(c.actions,source.actions)&&c.error_events===error&&c.scenario===(error?"saved_":"unsaved_")+side&&o.action_source_projection_unchanged===true,"all literal Saved/unsaved mutation routes unchanged");
   }else{
    const error=Number(saved.left||saved.right);
    fail(same(c.actions,["backward_free",error?"backward_freed_error":"backward_without_saved"])&&c.error_events===error&&c.scenario==="freed_graph","complete freed-graph versus no-Saved action domain");
    fail(o.explicit_success_action===!Boolean(error)&&o.success_action_seed_index===1&&o.success_action_retain_graph===false,"explicit original seed1/retainFalse success projection");
    if(error)fail(same(c.actions,source.actions)&&o.action_source_projection_unchanged===true,"whole original freed-error action route");
    else fail(source.actions[0]===c.actions[0]&&source.actions[1]==="backward_freed_error"&&o.action_source_projection_unchanged===false,"only declared no-Saved second-action success projection");
   }
   savedCases.push({id,operation:c.operation,flags:c.requires_grad,saved,actions:c.actions,errors:c.error_events});
  }
  count.events+=c.actions.length;count.backwards+=c.actions.filter(a=>a.startsWith("backward_")).length;count.errors+=c.error_events;
  count.mutations+=c.actions.filter(a=>a.startsWith("mutate_")).length;count.releases+=c.actions.filter(a=>a.startsWith("release_")).length;opErrors[c.operation]+=c.error_events;
  per.push({id,output_shape:shape,output_numel:numel,rank:shape.length,physical_input_bytes:c.tensors.map(t=>t.physical_hex.length/2)});
 }
 const originalMap={84:2,85:14,90:8,91:20};
 for(const [oldId,newId] of Object.entries(originalMap)){
  const before=old96[+oldId],after=cases[newId],wanted={...before,id:newId,scope};
  fail(same(after,wanted)&&same(origin.rows[newId].original96_full_row,before)&&same(origin.rows[newId].source_only_fields_changed,["id","scope"]),"all original four broadcast rows have exactly two declared metadata changes");
 }
 fail(cases[12].tensors[0].shape.length>0&&cases[12].tensors[1].shape.length===0&&cases[96].tensors[0].shape.length===0&&cases[96].tensors[1].shape.length>0,"both scalar operand orders");
 fail(same(per[24].output_shape,[1,2,3])&&same(per[48].output_shape,[2,3,2,4])&&same(per[108].output_shape,[16,16])&&per[108].output_numel===256,"leading-one/rank4/output256 literal boundaries");
 fail(same(cases[60].tensors[0].strides,[1,3])&&cases[72].tensors.every(t=>t.offset>0)&&cases[84].tensors[0].strides.includes(0),"transpose/nonzero-offset-gapped/zero-stride source classes");
 fail(same(count,{cases:168,events:480,backwards:444,errors:15,mutations:24,releases:12})&&same(origin.census,count)&&same(opErrors,{add:0,sub:0,mul:7,div:8}),"all independent closed population/error denominators");
 fail(origin.geometry_cases===120&&origin.lifecycle_cases===48&&origin.numeric_expected_values_generated===false&&origin.Torch_executed===false&&origin.native_executed===false,"source-only scope and no generated expected numbers");
 return {status:"PASS_INDEPENDENT_COMPLETE_BROADCAST168_LITERAL_SOURCE_AND_PROVENANCE_REVIEW",inputs:input.pins,census:count,operation_error_census:opErrors,original_four_map:originalMap,all168_geometry_rows:per,all48_lifecycle_rows:savedCases,whole_parent46_pins_rechecked:true,whole_generator_read_and_manually_reviewed:true,build_population_executed:false,subject_module_or_worker_or_Torch_or_native_or_H_executed:false,numerical_or_lifetime_or_Owner_qualification_claimed:false};
};
