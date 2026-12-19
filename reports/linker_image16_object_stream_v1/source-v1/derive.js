function buildObjectStreamedImage16Candidate(input, identity) {
 const need=(x,m)=>{if(!x)throw Error("object streamed image16 candidate: "+m);};
 const whole=input.complete_current_linker_HIA;
 need(identity(whole).bytes===307129&&identity(whole).sha256==="cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c","exact actual image16 parent");
 const rows=[...whole.matchAll(/^fn (f\d+)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>({name:m[1],offset:m.index,body:m[0],...identity(m[0])}));
 need(rows.length===44&&new Set(rows.map(x=>x.name)).size===44,"all original 44 definitions");
 const by=Object.fromEntries(rows.map(x=>[x.name,x]));
 function blocks(raw){const starts=[...raw.matchAll(/^block (b\d+)\(([^\n]*)\)\n/gm)];return starts.map((m,i)=>({name:m[1],params:m[2],text:raw.slice(m.index,i+1<starts.length?starts[i+1].index:raw.lastIndexOf("end\n")),offset:m.index}));}
 const original4=by.f4.body, bs=blocks(original4), carried={};let next=2000;
 for(let i=0;i<bs.length;i++)carried[bs[i].name]=["v"+(1000+2*i),"v"+(1001+2*i)];
 const fresh=()=>"v"+next++;
 const linesBy={};for(const b of bs)linesBy[b.name]=[];
 function op(lines,type,opcode,args=[],attrs){const v=fresh();lines.push("  "+v+":"+type+" = "+opcode+"("+args.join(",")+")"+(attrs?" "+JSON.stringify(attrs):""));return v;}
 const con=(lines,value,type="u64")=>op(lines,type,"const",[],{value});
 const call=(lines,name,args,type="u64")=>op(lines,type,"call",args,{function:name});
 const edge=(name,args)=>name+"("+args.join(",")+")";
 const newBlocks=[];
 function makeBlock(name,types){const args=types.map(()=>fresh()),lines=[];const b={name,args,types,lines};newBlocks.push(b);return b;}
 const bad=makeBlock("b28",[]);
 bad.lines.push("  ret("+con(bad.lines,0)+")");
 const bound=makeBlock("b29",["readbuf","mutbuf","mutbuf","u64","u64","u64","u64","u64"]);
 const update=makeBlock("b30",["readbuf","mutbuf","mutbuf","u64","u64","u64","u64"]);
 const flush=makeBlock("b31",["readbuf","mutbuf","mutbuf","u64","u64","u64","u64"]);
 const patch=makeBlock("b32",["readbuf","mutbuf","mutbuf","u64","u64","u64","u64"]);
 const done=makeBlock("b34",["readbuf","mutbuf","mutbuf","u64","u64"]);
 for(const b of bs){
  const [out,phase]=carried[b.name];
  let lines=b.text.slice(b.text.indexOf("\n")+1).trimEnd().split("\n");
  lines=lines.map(line=>{
   if(!/^  (?:jump |branch )/.test(line))return line;
   return line.replace(/\b(b\d+)\(([^()]*)\)/g,(_,target,args)=>edge(target,(args?args.split(","):[]).concat(out,phase)));
  });
  if(b.name==="b0"){
   need(lines.length===2&&lines[0]==='  v2:u64 = const() {"value":0}',"complete original entry shape");
   lines=[lines[0]];
   const totalField=con(lines,112);call(lines,"f15",["v1",totalField,"v2"]);
   const one=con(lines,1),invalid=op(lines,"bool","compare.gt",[phase,one]);
   lines.push("  branch "+invalid+" "+edge("b28",[])+" "+edge("b1",["v0","v1","v2",out,phase]));
  }
  if(b.name==="b2"){
   const prefix=[],field=con(prefix,32),zero=con(prefix,0);call(prefix,"f15",["v10",field,zero]);lines=prefix.concat(lines);
  }
  if(b.name==="b3"){
   lines=[];const field=con(lines,112),total=call(lines,"f13",["v13",field]),one=con(lines,1),encoded=op(lines,"u64","int.add.wrap",[total,one]);lines.push("  ret("+encoded+")");
  }
  if(b.name==="b6"){
   lines=[];const field=con(lines,32),local=call(lines,"f13",["v44",field]),totalField=con(lines,112),total=call(lines,"f13",["v44",totalField]);
   const len=op(lines,"usize","buffer.len",["v43"]),len64=op(lines,"u64","int.cast",[len],{mode:"wrap"}),row=con(lines,24),limit=op(lines,"u64","int.div.checked",[len64,row]),invalid=op(lines,"bool","compare.gt",[total,limit]);
   lines.push("  branch "+invalid+" "+edge("b28",[])+" "+edge("b29",["v43","v44",out,phase,"v45",local,total,limit]));
  }
  linesBy[b.name]=lines;
 }
 {
  const [s,w,o,phase,obj,n,total,limit]=bound.args;
  const remaining=op(bound.lines,"u64","int.sub.wrap",[limit,total]),invalid=op(bound.lines,"bool","compare.gt",[n,remaining]);
  bound.lines.push("  branch "+invalid+" "+edge("b28",[])+" "+edge("b30",[s,w,o,phase,obj,n,total]));
 }
 {
  const [s,w,o,phase,obj,n,total]=update.args;
  const updated=op(update.lines,"u64","int.add.wrap",[total,n]),field=con(update.lines,112);call(update.lines,"f15",[w,field,updated]);
  const one=con(update.lines,1),applying=op(update.lines,"bool","compare.eq",[phase,one]),zero=con(update.lines,0);
  update.lines.push("  branch "+applying+" "+edge("b31",[s,w,o,phase,obj,zero,n])+" "+edge("b34",[s,w,o,phase,obj]));
 }
 {
  const [s,w,o,phase,obj,i,n]=flush.args;
  const more=op(flush.lines,"bool","compare.lt",[i,n]);
  flush.lines.push("  branch "+more+" "+edge("b32",[s,w,o,phase,obj,i,n])+" "+edge("b34",[s,w,o,phase,obj]));
 }
 {
  const [s,w,o,phase,obj,i,n]=patch.args;
  const base=con(patch.lines,1572864),row=con(patch.lines,24),delta=op(patch.lines,"u64","int.mul.wrap",[i,row]),at=op(patch.lines,"u64","int.add.wrap",[base,delta]);
  const target=call(patch.lines,"f13",[w,at]),eight=con(patch.lines,8),widthAt=op(patch.lines,"u64","int.add.wrap",[at,eight]),width=call(patch.lines,"f13",[w,widthAt]);
  const sixteen=con(patch.lines,16),valueAt=op(patch.lines,"u64","int.add.wrap",[at,sixteen]),value=call(patch.lines,"f13",[w,valueAt]);call(patch.lines,"f14",[o,target,value,width]);
  const one=con(patch.lines,1),ni=op(patch.lines,"u64","int.add.wrap",[i,one]);
  patch.lines.push("  jump "+edge("b31",[s,w,o,phase,obj,ni,n]));
 }
 {
  const [s,w,o,phase,obj]=done.args;
  const one=con(done.lines,1),nextObject=op(done.lines,"u64","int.add.wrap",[obj,one]);
  done.lines.push("  jump "+edge("b1",[s,w,nextObject,o,phase]));
 }
 const header4='fn f4(v0:readbuf,v1:mutbuf,v1000:mutbuf,v1001:u64) -> (u64) effects(read,write,trap) entry(b0)\n';
 const derived4=header4+bs.map(b=>"block "+b.name+"("+b.params+","+carried[b.name][0]+":mutbuf,"+carried[b.name][1]+":u64)\n"+linesBy[b.name].join("\n")+"\n").join("")+
  newBlocks.map(b=>"block "+b.name+"("+b.args.map((v,i)=>v+":"+b.types[i]).join(",")+")\n"+b.lines.join("\n")+"\n").join("")+"end\n";
 let derived0=by.f0.body;const editLedger=[];
 function change(before,after,purpose){const original=derived0,position=original.indexOf(before);need(before&&before!==after&&position>=0&&original.indexOf(before,position+before.length)<0,"unique full f0 edit "+purpose);derived0=original.slice(0,position)+after+original.slice(position+before.length);need(derived0.slice(position,position+after.length)===after&&derived0.slice(0,position)+before+derived0.slice(position+after.length)===original,"coordinate inverse "+purpose);need(derived0.split(after).length===2&&derived0.replace(after,before)===original,"global inverse "+purpose);editLedger.push({purpose,before,after,position,original:identity(original),derived:identity(derived0)});}
 change('  v559:u64 = call(v533,v535) {"function":"f4"}\n',
  '  v559:u64 = call(v533,v535,v534,v555) {"function":"f4"}\n  v9000:u64 = const() {"value":120}\n  v9001:u64 = call(v535,v9000,v559) {"function":"f15"}\n',"complete validation pass and saved encoded count");
 const old59=blocks(derived0).find(b=>b.name==="b59").text;
 const new59=[
 "block b59(v615:readbuf,v616:mutbuf,v617:mutbuf,v621:u64)",
 '  v9002:u64 = const() {"value":16777216}',
 '  v9003:usize = int.cast(v9002) {"mode":"wrap"}',
 '  v9004:u8 = const() {"value":0}',
 "  _ = buffer.fill_range(v617,v9003,v9003,v9004)",
 '  v9005:u64 = const() {"value":1}',
 '  v9006:u64 = call(v615,v617,v616,v9005) {"function":"f4"}',
 '  v9007:u64 = const() {"value":120}',
 '  v9008:u64 = call(v617,v9007) {"function":"f13"}',
 "  v9009:bool = compare.eq(v9006,v9008)",
 "  branch v9009 b67(v615,v616,v617,v621) b65()",""].join("\n");
 change(old59,new59,"fresh global bitmap and identical complete applying pass");
 const b65=blocks(derived0).find(b=>b.name==="b65").text,b66=blocks(derived0).find(b=>b.name==="b66").text;
 change(b65+b66,[
 "block b65()",
 '  v9010:u64 = const() {"value":4294967295}',
 '  v9011:u32 = int.cast(v9010) {"mode":"wrap"}',
 "  ret(v9011)",""].join("\n"),"replace obsolete whole-link table drain with mismatch refusal");
 let candidate=whole;
 const fullChanges=[{name:"f0",before:by.f0.body,after:derived0},{name:"f4",before:by.f4.body,after:derived4}];
 const wholeLedger=[];for(const e of fullChanges){const original=candidate,position=original.indexOf(e.before);need(position>=0&&original.indexOf(e.before,position+e.before.length)<0,"single whole named original");candidate=original.slice(0,position)+e.after+original.slice(position+e.before.length);need(candidate.slice(0,position)+e.before+candidate.slice(position+e.after.length)===original,"whole coordinate inverse");need(candidate.split(e.after).length===2&&candidate.replace(e.after,e.before)===original,"whole global inverse");wholeLedger.push({...e,position,original:identity(original),derived:identity(candidate)});}
 let inverse=candidate;for(const e of [...wholeLedger].reverse()){need(inverse.slice(e.position,e.position+e.after.length)===e.after,"reverse current interval");inverse=inverse.slice(0,e.position)+e.before+inverse.slice(e.position+e.after.length);}need(inverse===whole,"complete original image16 byte recovery");
 const candidateRows=[...candidate.matchAll(/^fn (f\d+)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>({name:m[1],offset:m.index,body:m[0],...identity(m[0])}));
 need(candidateRows.length===44&&candidateRows.map(x=>x.name).join(",")===rows.map(x=>x.name).join(","),"unchanged whole function order/count");
 const unchanged=rows.filter(x=>!["f0","f4"].includes(x.name)).map(x=>{const y=candidateRows.find(y=>y.name===x.name);need(y.body===x.body,"unchanged complete function "+x.name);return{name:x.name,original:identity(x.body),current:identity(y.body)};});
 return {
  schema:"heptatorch.linker-image16.object-streamed-source-candidate.v1",
  profile:"linker_image16_object_stream_v1",
  status:"HIA_SOURCE_CANDIDATE_NOT_COMPILED_OR_EXECUTED",
  parent:identity(whole),candidate:identity(candidate),
  complete_candidate_HIA:candidate,
  complete_changed_functions:fullChanges,
  complete_f0_edits:editLedger,
  complete_whole_function_edits:wholeLedger,
  complete_f4_derivation:{original:original4,derived:derived4,original_block_carry_mapping:carried,new_block_names:newBlocks.map(x=>x.name),original_relocation_check_f5:identity(by.f5.body)},
  all_42_other_functions_byte_equal:unchanged,
  original_global_profile_untouched:true,
  original_entry_ABI_unchanged:true,
  internal_f4_ABI_change:{old:["readbuf","mutbuf"],current:["readbuf","mutbuf","mutbuf","u64"],returns:["u64"],phase:{validate:0,apply:1}},
  new_capacity_contract:{objects_max:64,request_bytes_max:33554432,image_bytes_max:16777216,workspace_bytes:33554432,per_object_patch_records_max:32768,patch_record_bytes:24,patch_table_interval:[1572864,2359296],global_overlap_bitmap_interval:[16777216,33554432],global_count_max:"floor(actual request bytes / 24)",global_count_at_max_request:Math.floor(33554432/24),total_counter_field:112,validation_encoded_count_field:120,encoded_count_success:"1 + actual nonzero relocation count",encoded_count_failure:0,old_global_patch_record_cap:32768,old_global_prediction_gate:"external_calls < 32768",old_profile_gate_changed:false},
  implementation_scope:["all object/symbol/ABI/module-DAG/stack/entry checks unchanged","f5 entire original relocation checks unchanged","reuse one bounded patch table separately for each original object","global overlap bitmap is cleared once per complete pass, never per object","full validation precedes any output byte write","second pass re-evaluates the same source relocation rows and applies each bounded object table","original headers and section-copy procedures unchanged","both passes must return the same complete encoded total"],
  actual_execution:{Python:false,HIA_interpreter:false,HIA_native_compiler:false,ELF_linker:false,Torch:false},
  qualification:"SOURCE_CANDIDATE_ONLY; old global capacity failure preserved; native/functional/byte-equivalence acceptance pending"
 };
}