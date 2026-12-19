function reviewOriginal94NumericalReaderSource(input,U){
 const checks=[],need=(v,label)=>{if(!v)throw Error("Original94 finite source peer: "+label);checks.push({label,status:"PASS"});},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const expected={
 "case-review.js":{bytes:6989,sha256:"73f210103b8e5b01fd42a66258f2b0a6b1ef979cdfab421e537e95f1a4123b82",name:"reviewOriginal94CaseValues",arity:11},
 "exact-int64-oracle.js":{bytes:3509,sha256:"b207228c6bcd07ebe66163edac922ef9b8becb40ea9c7b336c29afbeaa12f672",name:"createOriginal94ExactInt64Oracle",arity:2},
 "complete-owner-metadata-review.js":{bytes:1848,sha256:"b60152add1b54a8ecee4960e23c2221a72d11c655cb8e9ae056b31109800c1ba",name:"reviewOriginal94OwnerMetadata",arity:5},
 "exact-json-writer.js":{bytes:677,sha256:"1585ad3f04c5037dde46c61247bd7b654b659ec60fa955c2f0a292e205f6e10e",name:"exactPrettyJSON",arity:1}
 };
 need(input.publication==="ca8a278af13c5d41da4f90ccdb74f6b1d89d1280","four exact root-published source files");
 need(same(Object.keys(input.sources).sort(),Object.keys(expected).sort()),"no unreviewed program added to this finite peer");
 for(const [name,e]of Object.entries(expected)){
  const raw=input.sources[name];need(typeof raw==="string"&&same(U.identity(raw),{bytes:e.bytes,sha256:e.sha256}),"full source identity "+name);
  const fn=new Function("return ("+raw+");")();need(typeof fn==="function"&&fn.name===e.name&&fn.length===e.arity,"pure source syntax and exact caller interface "+name);
 }
 const math=input.sources["exact-int64-oracle.js"],cases=input.sources["case-review.js"],owner=input.sources["complete-owner-metadata-review.js"],writer=input.sources["exact-json-writer.js"];
 const atoms={
 "exact-int64-oracle.js":[
 ["bounded safe dimensions",'Number.isSafeInteger(d)&&d>=0'],
 ["bounded exact element products",'Number.isSafeInteger(n)&&n<=1048576'],
 ["same rank of shape and strides",'t.strides.length===t.shape.length'],
 ["nonnegative safe strides and offset",'t.strides.every(x=>Number.isSafeInteger(x)&&x>=0)&&Number.isSafeInteger(t.storage_offset)&&t.storage_offset>=0'],
 ["every logical byte reconstructed from whole storage",'pieces.join("")===t.logical_hex'],
 ["safe computed offsets and full element range",'Number.isSafeInteger(off)&&off>=0&&(off+1)*width<=t.storage_bytes'],
 ["little-endian uint64 decoded with BigInt",'for(let k=7;k>=0;k--)u=(u<<8n)|BigInt("0x"+hex.slice(i+k*2,i+k*2+2))'],
 ["signed Int64 decode",'BigInt.asIntN(64,u)'],
 ["unbounded multiply-accumulate",'sum+=left[ai]*right[bj]'],
 ["uint64 modulo on final encoded result",'BigInt.asUintN(64,v)'],
 ["little-endian output bytes",'Number(u&255n).toString(16).padStart(2,"0")'],
 ["rank1 promotion on both sides",'A=av?[1,...a.shape]:a.shape.slice(),B=bv?[...b.shape,1]:b.shape.slice()'],
 ["scalar inputs rejected",'need(A.length>=2&&B.length>=2'],
 ["contraction size checked",'need(k===B[B.length-2]'],
 ["right-aligned batch absent dimensions only become one",'aa[d-(rank-aa.length)]??1,y=bb[d-(rank-bb.length)]??1'],
 ["zero batch dimensions preserved",'batch.push(x===1?y:y===1?x:x)'],
 ["promoted rank1 axes removed from output shape",'batch.concat(av?[]:[m],bv?[]:[n])'],
 ["broadcast input coordinate zeroed only for singleton",'d===1?0:bc[rank-aa.length+j]'],
 ["complete output numel and bytes checked",'result.length===out.numel&&hex===out.logical_hex']
 ],
 "exact-json-writer.js":[
 ["exact integer token requires singleton tagged object",'Object.keys(x).length===1&&typeof x.exact_integer==="string"'],
 ["exact integer token is lexically bounded to decimal grammar",'/^-?(?:0|[1-9][0-9]*)$/'],
 ["integer lexeme returned without Number conversion",'return x.exact_integer'],
 ["all other primitive values use ordinary JSON serialization",'return JSON.stringify(x)'],
 ["object keys sorted",'Object.keys(x).sort()'],
 ["exact two-space indentation",'"  ".repeat(level)'],
 ["final LF kept",'return render(value,0)+"\\n"']
 ],
 "case-review.js":[
 ["same complete native/pure/strict identities",'same(native.source,source)&&same(native.native,image)&&same(pure.source,source)&&same(pure.native,image)&&same(strict.source,source)&&same(strict.native,image)'],
 ["every case reserialized to independent pure case whole pin",'const caseIdentity=U.identity(writeExact(a));need(same(caseIdentity,p.original_case_report)'],
 ["final and preoperation metadata both checked",'checkOwner(a.final_complete_lifetime,i+"/final",true,need,eq);checkOwner(a.lifetime_before_matmul??a.lifetime_before_factory,i+"/before",false,need,eq)'],
 ["all14 full original tensor fields",'["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex"]'],
 ["full14-field native/Torch equality",'for(const field of fields){need(eq(a[role][field],ref[role][field])'],
 ["six shape2 and five dtype7 refusals preserved",'a.spec.error===(i<86?2:7)&&a.observed_matmul_status===a.spec.error&&s.native_status===a.spec.error'],
 ["factory opcode97-only error7 scope",'v.opcode===97&&v.native_status===7&&v.entire_before_after_Owner_equal===true'],
 ["factory never called matmul",'a.matmul_executed===false&&a.UInt64_tensor_creation_supported===false&&a.observed_matmul_status===null'],
 ["resource controls claim no Torch parity",'s.scope==="native-only resource bound; no Torch parity claimed"&&!Object.hasOwn(s,"Torch_pid")'],
 ["all expected case/value/field populations",'normal===80&&values===351&&refusals===11&&factory===1&&resources===2&&comparisons===3668'],
 ["all original frame and endpoint counts",'frames===1725&&owners===3450'],
 ["explicit no raw Owner byte reception",'complete_original_raw_Owner_payload_bytes_received:false'],
 ["no new execution or qualification transfer",'native_executed_here:false,Torch_executed_here:false,original_failures_reclassified:false,full_PyTorch_qualification:"HOLD"']
 ],
 "complete-owner-metadata-review.js":[
 ["fixed slots and Owner layout",'s.counts.length===8&&s.slots===64&&s.pool===524288&&s.owner_bytes===699024'],
 ["all256 descriptor vectors",'s.descriptor_page_holds.length===256&&Array.isArray(s.descriptor_page_pointers)&&s.descriptor_page_pointers.length===256'],
 ["84-word complete descriptors",'row.length===84'],
 ["live row populations against complete64-row tables",'table.length===64&&Object.keys(live).length===s.counts[j-1]'],
 ["eight words per table row",'row.length===8'],
 ["live row is represented in complete table",'table.some(t=>eq(t,row))'],
 ["page vector and full record agree",'eq(s.descriptor_page_pointers[n],page.relative_pointer)&&s.descriptor_page_holds[n]===page.hold_token'],
 ["page storage and hold identities bind their full rows",'eq(s.all_eight_live_rows["2"][String(page.storage_token)],page.storage_row)&&eq(s.all_eight_live_rows["6"][String(page.hold_token)],page.hold_row)'],
 ["final allocator pages intentionally remain",'eq(s.counts,[0,pages.length,0,0,0,pages.length,0,0])']
 ]};
 for(const [name,list]of Object.entries(atoms))for(const [label,text]of list)need(input.sources[name].includes(text),label);
 const findings=[
 {area:"Int64 arithmetic",conclusion:"No confirmed arithmetic defect in the reviewed fixed-source implementation.",reason:"Every 8-byte operand is decoded to a signed BigInt. Products and sums remain exact BigInt values. Encoding performs reduction modulo 2^64. For integer multiply/add, reducing only the final sum is equivalent to reducing each operation modulo 2^64, including negative operands and overflow. No Int64 data value is converted through Number. Geometry and indexes use separately checked safe integers; the only Number conversion of an Int64 data value is a final byte in [0,255]."},
 {area:"Rank1 and batching",conclusion:"The four vector/matrix promotion combinations and right-aligned batch coordinates agree with the intended matmul shape algebra.",reason:"A left vector is promoted to [1,k] and a right vector to [k,1]; the corresponding singleton result axes are removed after batch broadcasting. Absent batch dimensions use ??1, so actual zero dimensions are retained. Broadcast coordinate zero is chosen only when that input batch dimension is one."},
 {area:"Zero dimensions",conclusion:"The loop structure does not use modulo by zero on a coordinate that is actually traversed.",reason:"coords is reached only for positive products. A zero batch or output extent yields no output loop iterations. A zero contraction extent skips the inner product and emits an exact zero for every existing result element; two empty vectors yield the scalar zero result. These are source deductions, not newly executed fixture outcomes."},
 {area:"Storage geometry",conclusion:"The comparison covers the complete logical traversal for the fixed admitted nonnegative-stride tensor domain.",reason:"Safe shape products, nonnegative strides/offsets, complete storage extent and each element range are checked; the independently gathered storage pieces must exactly equal logical_hex. A refusal for negative strides is part of this reader's fixed input domain and is not a new claim of support."},
 {area:"Exact JSON writer",conclusion:"Provided exact_integer decimal lexemes survive serialization without Number conversion.",reason:"The special case applies only to a singleton tagged object with a validated decimal string. The writer does not recover precision from an already-rounded JavaScript Number. The case reader also binds the entire serialized case to the independent original pure case SHA, so a missing or wrong exact lexeme cannot silently satisfy that complete byte check for these fixed reports. The writer is not claimed as a universal Python serializer for arbitrary floats, non-ASCII keys or non-JSON JavaScript values."},
 {area:"Owner evidence",conclusion:"The scope is consistency of recorded before/final metadata, not a replay of the original raw Owner memory.",reason:"The code checks full eight-table populations, descriptor vectors/84-word records, page/storage/Hold linkage and the final tensor/graph release counts while retaining allocator pages. It explicitly reports complete_original_raw_Owner_payload_bytes_received=false. The peer has not received the 2.345 GB payload or independently rerun original lifetime audit/VM/native."},
 {area:"Refusals and qualification",conclusion:"All fixed original94 categories remain visible; no all-error2 assumption remains.",reason:"Indices80..85 require error2,86..90 require error7;91 keeps the factory-only opcode97 failure;92..93 remain native-resource cases without Torch parity. The report ends with full_PyTorch_qualification=HOLD. Caller custody/source identities, complete official records and any strict status/global qualification checks outside these four functions remain outside this finite peer."}
 ];
 return {schema:"heptatorch.original94.exact-numerical-reader.finite-source-peer.v1",status:"PASS_FINITE_SOURCE_REVIEW_ONLY",checks,check_count:checks.length,
  source_publication:input.publication,complete_sources:input.origins,findings,
  original_actual_A94_replay_reexecuted:false,actual_129250_checks_reexecuted:false,large_native_report_loaded:false,
  complete_original_raw_Owner_payload_bytes_received:false,original_raw_Owner_bytes_reconstructed:false,
  BigInt_matmul_fixture_execution_performed_here:false,
  Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
