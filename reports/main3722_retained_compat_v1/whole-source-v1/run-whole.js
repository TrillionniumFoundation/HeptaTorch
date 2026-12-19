async function runMain3722NormalRetainedWhole(io, files, checkpoint) {
 const fixed={
  "identity.js": {
    "blob_sha": "b941e0e007540b1c2e7e4badf2867f0d30449de3",
    "bytes": 2494,
    "sha256": "df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"
  },
  "primitives.js": {
    "blob_sha": "adcc29eab572355adb66b1ac72d7f398a9a57c56",
    "bytes": 8296,
    "sha256": "e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"
  },
  "compose.js": {
    "blob_sha": "52bdd8be151a2a9df3694a9fb12f10624498ddb9",
    "bytes": 10413,
    "sha256": "20e7fa5964c2eb77a349a7bae0244942567b64ee903723afe2cf3732c61ceee8",
    "complete_remote_readback": true
  },
  "input.json": {
    "blob_sha": "6fe1d1114dc9e86b55cb55375e1f142ff856e1b4",
    "bytes": 2302665,
    "sha256": "b827965a7c79b772d0b7b4e648f330b9fffcdaec096a0b5f8c3bc21178554ef9",
    "complete_remote_readback": true
  },
  "fragment.hepta": {
    "blob_sha": "28cc444d6829189322b3be1851bf8c753de7005f",
    "bytes": 103637,
    "sha256": "eaea988649cb182b0782c74a434bc4a1eda65a6e6f98d7c8b9d844ba78175e8c",
    "complete_remote_readback": true
  },
  "source-review.json": {
    "blob_sha": "6edd50eeafca159000aff361bc537a1fa2fc0bff",
    "bytes": 1085941,
    "sha256": "90b7652cae678f1b314cb6b5feb2072e29af8274ab987e670ac7faa6d87b8136",
    "complete_remote_readback": true
  }
};
 const identity=new Function(files["identity.js"])().identity;
 const check=(raw,pin,label)=>{const actual=identity(raw);if(actual.bytes!==pin.bytes||actual.sha256!==pin.sha256)throw Error("whole driver pin "+label);return actual;};
 for(const [name,pin] of Object.entries(fixed))check(files[name],pin,name);
 const parentIndexPin={blob_sha:"d465b5bd830e2792e89bb611dda91d660c0ba357",bytes:2475,sha256:"07188317edaafc19d84ef5f8bba8ab4e29c6bf924d092dcf2a7e6f4fbeb8c1fc"};
 const parentIndexRaw=await io.fetchBlob(parentIndexPin.blob_sha);check(parentIndexRaw,parentIndexPin,"parent index");
 const parentIndex=JSON.parse(parentIndexRaw);
 if(parentIndex.functions!==3722||parentIndex.parts.length!==4||parentIndex.source.bytes!==11977298||
    parentIndex.source.sha256!=="ebefba25924a7b1e169ff2e83b5d22778a869b2ee9fe19751ce658691095a0be")throw Error("whole driver parent identity");
 const P=new Function(files["primitives.js"]+"\nreturn makeRetainProductionReviewPrimitives;")()(identity);
 const compose=new Function(files["compose.js"]+"\nreturn composeMain3722NormalRetained;")();
 const records=[],saved=[];
 const note=(stage,details)=>{const item={stage,...details};records.push(item);if(typeof checkpoint==="function")checkpoint(item);};
 const freeze=async(raw,label)=>{
  const pin=await io.persist(raw,label);
  check(raw,pin,"returned persist identity "+label);
  if(pin.complete_remote_readback!==true||!(/^[a-f0-9]{40}$/.test(pin.blob_sha)))throw Error("whole driver persist receipt "+label);
  saved.push({label,...pin});note("complete-immutable-readback",{label,...pin});return pin;
 };
 note("complete-inputs-fixed",{files:fixed,parent_index:parentIndexPin});
 try {
  const fetched=await Promise.allSettled(parentIndex.parts.map(part=>io.fetchBlob(part.blob)));
  let offset=0,parts=[];
  for(let n=0;n<fetched.length;n++){
   const item=fetched[n],part=parentIndex.parts[n];
   if(item.status!=="fulfilled")throw Error("whole driver parent part "+n+" failed: "+String(item.reason));
   if(part.ordinal!==n||part.offset!==offset)throw Error("whole driver parent part coordinates "+n);
   check(item.value,part,"complete parent part "+n);parts.push(item.value);offset+=part.bytes;
  }
  if(offset!==11977298)throw Error("whole driver complete parent length");
  let parent=parts.join("");parts=null;
  note("complete-parent-parts-received",{parts:4,bytes:offset});
  const result=compose(parent,files,identity,P,entry=>note(entry.stage,entry));
  parent=null;
  note("source-composition-pass",{source:result.report.source,checks:result.report.checks,functions:result.report.functions});
  const sourceParts=[];
  for(let start=0,n=0;start<result.complete_source.length;start+=3000000,n++){
   const raw=result.complete_source.slice(start,start+3000000);
   const pin=await freeze(raw,"aggregate.part-"+n+".hepta");
   sourceParts.push({ordinal:n,offset:start,...pin});
  }
  const reportRaw=JSON.stringify(result.report,null,2)+"\n",reportID=identity(reportRaw),reportParts=[];
  for(let start=0,n=0;start<reportRaw.length;start+=3000000,n++){
   const pin=await freeze(reportRaw.slice(start,start+3000000),"complete-composition.part-"+n+".json.txt");
   reportParts.push({ordinal:n,offset:start,...pin});
  }
  const reportIndex={
   schema:"heptatorch.complete-json-parts.v1",complete:reportID,
   encoding:"utf-8",join:"concatenate parts in ordinal order with no separator",parts:reportParts
  };
  const reportIndexPin=await freeze(JSON.stringify(reportIndex,null,2)+"\n","complete-composition-index.json");
  const index={
   schema:"heptatorch.main3722.normal-retained-exact-source-index.v1",
   status:"SOURCE_COMPOSED_UNQUALIFIED",
   parent:result.report.parent,parent_publication:result.report.parent_publication,
   source:result.report.source,functions:result.report.functions,
   encoding:"utf-8",join:"concatenate complete parts in ordinal order without separators",parts:sourceParts,
   source_stage:"b429f17d372171c3cc31ba5cf948b6d07614c5d1",
   complete_composition:{...reportIndexPin,complete_report:reportID},
   checks:result.report.checks,replacements:30,additions:5,unchanged_original_functions:3692,
   actual_current_whole_callees:result.report.complete_call_graph,
   new_Owner_installed:false,error_commit_helpers_installed:false,
   Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
  };
  const indexPin=await freeze(JSON.stringify(index,null,2)+"\n","source-index.json");
  const receipt={
   schema:"heptatorch.main3722.normal-retained-whole-custody.v1",
   status:"PASS_COMPLETE_SOURCE_COMPOSITION_AND_REMOTE_BYTE_CUSTODY",
   fixed_inputs:fixed,parent_index:parentIndexPin,index:indexPin,
   complete_report_index:reportIndexPin,complete_report:reportID,
   source:result.report.source,complete_saved_files:saved,complete_execution_records:records,
   semantic_source_only:true,whole_forward_and_two_inverse_equal:true,
   HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
  };
  const receiptPin=await freeze(JSON.stringify(receipt,null,2)+"\n","custody.json");
  return {index,indexPin,reportIndex,reportIndexPin,receiptPin,sourceParts,reportParts,
    checks:result.report.checks,source:result.report.source,
    census:{functions:result.report.functions,blocks:result.report.blocks,instructions:result.report.instructions,graph:result.report.complete_call_graph}};
 } catch(error) {
  const failure={
   schema:"heptatorch.main3722.normal-retained-whole-attempt-failure.v1",
   status:"FAIL_SOURCE_COMPOSITION_OR_CUSTODY",
   error:{name:error.name,message:error.message,stack:error.stack??null},
   fixed_inputs:fixed,parent_index:parentIndexPin,complete_execution_records:records,complete_saved_files:saved,
   no_retry_performed:true,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"
  };
  const pin=await io.persist(JSON.stringify(failure,null,2)+"\n","attempt-failure.json");
  if(typeof checkpoint==="function")checkpoint({stage:"failure-frozen",pin,error:failure.error});
  return {failure,pin};
 }
}
