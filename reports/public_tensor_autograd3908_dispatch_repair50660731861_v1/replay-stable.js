async function replayAutograd3908DispatchRepair(fixed, readRaw, U, G, capture) {
 "use strict";
 const roster=[], checks=[];
 const need=(ok,name)=>{checks.push({name,passed:!!ok});if(!ok)throw Error("dispatch repair replay: "+name);};
 async function whole(pin,role,slot){
  const raw=await readRaw(pin);
  need(typeof raw==="string","whole source body "+role);
  const id=U.identity(raw);
  need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,"whole source identity "+role);
  roster[slot]={role,path:pin.path||null,blob_sha:pin.blob_sha,...id};
  return raw;
 }
 let next=0;
 const entryPins=[["program",fixed.program],["input",fixed.input],["expected",fixed.expected]];
 const first=await Promise.allSettled(entryPins.map(([role,pin])=>whole(pin,role,next++)));
 for(const [i,row]of first.entries())need(row.status==="fulfilled","complete top-level source read "+entryPins[i][0]);
 const [program,inputRaw,expectedRaw]=first.map(r=>r.value);
 const input=JSON.parse(inputRaw),expected=JSON.parse(expectedRaw),raws={};
 const planned=input.inputs.map(row=>({row,slot:next++}));
 const sourceReads=await Promise.allSettled(planned.map(async({row,slot})=>{
  if(!row.storage_manifest){
   raws[row.role]=await whole(row,row.role,slot);return;
  }
  need(row.role==="lineage","only large lineage uses complete storage pieces");
  const manifestRaw=await whole(row.storage_manifest,row.role+" manifest",slot);
  const manifest=JSON.parse(manifestRaw);
  need(manifest.whole.blob_sha===row.blob_sha&&manifest.whole.bytes===row.bytes
       &&manifest.whole.sha256===row.sha256&&manifest.max_piece_bytes===800000,
       "fixed complete lineage manifest");
  const base=next;next+=manifest.parts.length;
  const parts=await Promise.allSettled(manifest.parts.map((pin,i)=>whole(pin,row.role+" piece "+i,base+i)));
  for(const [i,part]of parts.entries())need(part.status==="fulfilled","complete original lineage piece "+i);
  let byteOffset=0,characterOffset=0;
  for(let i=0;i<parts.length;i++){
   const pin=manifest.parts[i],raw=parts[i].value;
   need(pin.ordinal===i&&pin.byte_offset===byteOffset&&pin.character_offset===characterOffset
        &&pin.bytes<=800000&&pin.character_end===characterOffset+raw.length,"ordered original lineage piece "+i);
   byteOffset+=pin.bytes;characterOffset+=raw.length;
  }
  const joined=parts.map(r=>r.value).join(""),id=U.identity(joined);
  need(id.bytes===row.bytes&&id.sha256===row.sha256&&G(joined,U)===row.blob_sha,
       "complete original lineage joined identity");
  raws[row.role]=joined;
 }));
 for(const [i,row]of sourceReads.entries())need(row.status==="fulfilled","complete required input "+planned[i].row.role);
 const build=new Function("return ("+program+");")();
 const result=build(input,raws,U,G);
 const actualRaw=JSON.stringify(result.result,null,2)+"\n";
 need(actualRaw===expectedRaw,"entire SOURCE result byte-exact");
 need(result.result.check_count===fixed.expected_check_count
      &&result.result.complete_NON_NATIVE_predicate_cases.length===31,"all1071 SOURCE/31 NON_NATIVE controls");
 const captured=[];
 for(const [path,raw]of Object.entries(result.files)){
  const row=expected.complete_production.find(x=>x.path===path);
  need(row&&U.identity(raw).bytes===row.bytes&&U.identity(raw).sha256===row.sha256
       &&G(raw,U)===row.blob_sha,"entire generated production "+path);
  if(capture)await capture({path,raw,pin:row});
  captured.push(row);
 }
 if(capture)await capture({path:fixed.expected.path,raw:actualRaw,pin:fixed.expected});
 const completeRoster=roster.filter(Boolean);
 need(completeRoster.length===30,"all30 whole SOURCE reads including11 bounded lineage pieces");
 return {schema:"heptatorch.autograd3908-dispatch-repair-fresh-replay.v1",
  status:"PASS_COMPLETE_SOURCE_REPLAY_NO_PYTHON_OR_NATIVE",
  complete_read_roster:completeRoster,whole_read_count:completeRoster.length,
  whole_read_bytes:completeRoster.reduce((n,r)=>n+r.bytes,0),
  complete_result_identity:U.identity(actualRaw),complete_result_blob_sha:G(actualRaw,U),
  whole_result_byte_equal:true,complete_generated_production:captured,
  author_SOURCE_checks:result.result.check_count,NON_NATIVE_predicate_cases:31,
  checks:checks.slice().sort((a,b)=>a.name<b.name?-1:a.name>b.name?1:0),check_count:checks.length,
  check_record_order:"lexicographic names; read order separately preserved in fixed input roster",
  actual_Python_executed:false,actual_native_executed:false,
  actual_Torch_executed:false,original_actual_wire_received:false,
  original_failed_run_preserved:true,full_frontend_qualified:false};
}