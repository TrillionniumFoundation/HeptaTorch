function runC32NumericalReview(bundle,makeEvaluator,makeOracle,pin) {
 const need=(x,m)=>{if(!x)throw Error(m);};
 const before=bundle.before,after=bundle.after,S=bundle.inverse;
 need(before===S.whole_before_utf8&&after===S.whole_after_utf8,"exact whole endpoints");
 let raw=before;
 for(const e of S.edits){need(raw.slice(e.offset,e.offset+e.before.length)===e.before,"forward offset");need(raw.split(e.before).length-1===e.count,"forward count");raw=raw.slice(0,e.offset)+e.after+raw.slice(e.offset+e.before.length);}
 need(raw===after,"whole forward");
 for(const e of [...S.edits].reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"inverse offset");raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}
 need(raw===before,"whole inverse");
 const E=makeEvaluator(bundle.functions),F0=E.parse(before),F1=E.parse(after),O=makeOracle();
 const rows=[],groups={},mismatches=[],samples=[],nanExamples=[],regressions=[],dispatchRows=[];
 let lanes=0,ieeeDefectCount=0;
 function record(group,a,b,r,x,packed=false){
  groups[group]=(groups[group]||0)+1;const row=[group,a.toString(16),b.toString(16),r.toString(16),x.toString(16)];rows.push(row);
  if(r!==x&&mismatches.length<32)mismatches.push(row);
  for(const [v,w] of packed?[[Number(r&65535n),Number(x&65535n)],[Number((r>>16n)&65535n),Number((x>>16n)&65535n)]]:[[Number(r),Number(x)]]){
   lanes++;if(O.nan(w)){if(!O.quiet(v))ieeeDefectCount++;if(v!==0x7e00&&nanExamples.length<12)nanExamples.push(row);}else if(v!==w)ieeeDefectCount++;
  }
 }
 function scalar(group,a,b){const r=E.call("strided_numeric_real_add_v1",[BigInt(a),BigInt(b),5n,0n]);record(group,BigInt(a),BigInt(b),r,BigInt(O.sum(a,b)));return r;}
 const opaque=Object.freeze({opaque:"no memory fixture"});
 need(F1.blocks.complex_element.params.map(x=>x[0]).join(",")==="cx32_cs,cx32_cl,cx32_cr,cx32_cc,cx32_ci,cx32_cw,cx32_ct,cx32_ca,cx32_cvleft,cx32_cvright,cx32_cm","block interface");
 function packed(group,a,b,f=F1){
  const r=E.block(f,"complex_element",[opaque,101n,102n,1n,0n,4n,13n,987n,a,b,0n]);
  need(r.kind==="jump"&&r.target==="store_element"&&r.args.length===9,"block destination");
  const meta=[opaque,101n,102n,1n,0n,4n,13n,987n];
  need(meta.every((v,i)=>v===r.args[i]),"forwarded parameters");
  const actual=r.args[8],expected=O.packed(a,b);
  need(actual>=0n&&actual<2n**32n,"packed width");
  if(f===F1)record(group,a,b,actual,expected,true);
  return {actual,expected};
 }
 function dispatch(f,dtype){
  const list=f.blocks.begin.instructions,first=list.findIndex(x=>x.name==="begin_num_four"),last=list.findIndex(x=>x.name==="hh196_begin_arithmetic_tag");
  need(first>=0&&last>=first,"dispatch span");const env={begin_num_dtype:dtype};
  for(const x of list.slice(first,last+1))E.instruction(x,env,0);
  return {width:env.begin_num_width,tag:env.hh196_begin_arithmetic_tag};
 }

 const named=[
 ["positive zeros",0,0],["negative zeros",0x8000,0x8000],["mixed zeros",0,0x8000],["reverse mixed zeros",0x8000,0],
 ["minimum subnormal sum",1,1],["minimum subnormal cancellation",1,0x8001],["subnormal-normal boundary",0x3ff,1],
 ["normal-subnormal boundary",0x400,0x8001],["negative subnormal-normal boundary",0x83ff,0x8001],
 ["halfway even down",0x3c00,0x1000],["halfway odd up",0x3c01,0x1000],
 ["halfway negative even",0xbc00,0x9000],["halfway negative odd",0xbc01,0x9000],
 ["below overflow midpoint",0x7bff,0x4bff],["overflow midpoint",0x7bff,0x4c00],
 ["negative overflow midpoint",0xfbff,0xcc00],["maximum finite doubling",0x7bff,0x7bff],
 ["opposite finite cancellation",0x7bff,0xfbff],["infinity plus finite",0x7c00,0x3c00],
 ["negative infinity plus finite",0xfc00,0x3c00],["same infinities",0x7c00,0x7c00],
 ["opposite infinities",0x7c00,0xfc00],["reverse opposite infinities",0xfc00,0x7c00],
 ["left signaling NaN payload",0x7d55,0x3c00],["right signaling NaN payload",0x3c00,0xfd55],
 ["right NaN wins",0xfe15,0x7d55],["left NaN retained",0xfe15,0x7c00],
 ["maximum NaN payload",0x7fff,0xffff],["one plus one",0x3c00,0x3c00]];
 for(const [name,a,b] of named){const r=scalar("named",a,b);samples.push({name,left:a.toString(16).padStart(4,"0"),right:b.toString(16).padStart(4,"0"),actual:r.toString(16).padStart(4,"0")});}
 const positive=[0,1,2,0x1ff,0x3ff,0x400,0x401,0x7ff,0x800,0x1000,0x3555,0x3800,0x3bff,0x3c00,0x3c01,0x3fff,0x4000,0x4bff,0x4c00,0x57ff,0x5800,0x63ff,0x6400,0x77ff,0x7800,0x7bfe,0x7bff,0x7c00,0x7c01,0x7d55,0x7e00,0x7fff];
 const words=positive.concat(positive.map(x=>x|0x8000));need(words.length===64,"boundary population");
 for(let i=0;i<64;i++)for(let j=0;j<64;j++){
  const a=BigInt(words[i])|(BigInt(words[(i*7+j*3)%64])<<16n),b=BigInt(words[j])|(BigInt(words[(j*11+i*5+1)%64])<<16n);
  packed("boundary-packed",a,b);
 }
 for(const sign of [0,0x8000])for(let f=1;f<=1023;f++){
  const n=sign|0x7c00|f;
  for(const [a,b] of [[n,0x3c00],[0xbc00,n],[n,0xfe15],[0x7d55,n]])scalar("all-NaN-encodings",a,b);
  const s=sign|f;
  for(const p of [1,0x8001,0x400,0x8400])scalar("all-signed-subnormals",s,p);
 }
 for(let e=2;e<=30;e++)for(const f of [0,1,2,1022,1023])for(const sign of [0,0x8000])for(const bs of [0,0x8000]){
  const a=sign|(e<<10)|f,h=O.power(e-26);
  for(const delta of [-1,0,1])if(h+delta>=0)scalar("rounding-midpoint-neighbours",a,bs|(h+delta));
 }
 let state=0x4312e1d9;
 for(let i=0;i<2048;i++){state=(Math.imul(1664525,state)+1013904223)>>>0;const a=BigInt(state);state=(Math.imul(1664525,state)+1013904223)>>>0;packed("lcg-packed",a,BigInt(state));}
 for(const dtype of [...Array.from({length:256},(_,i)=>BigInt(i)),65535n,4294967295n,(1n<<64n)-1n]){
  const a=dispatch(F0,dtype),b=dispatch(F1,dtype);need(a.width===b.width,"width unchanged");
  need(dtype===13n?b.width===4n&&b.tag===13n:b.tag===a.tag,"only dtype13 tag changes");
  dispatchRows.push([dtype.toString(),a.width.toString(),a.tag.toString(),b.width.toString(),b.tag.toString()]);
 }
 const regInputs={
 "0":[0n,0x80000000n,1n,0x3f000000n,0x3f800000n,0xbf800000n,0x7f800000n,0xff800000n,0x7fc00001n],
 "4":[0n,0x8000000000000000n,1n,0x3fe0000000000000n,0x3ff0000000000000n,0xbff0000000000000n,0x7ff0000000000000n,0xfff0000000000000n,0x7ff8000000000001n],
 "5":[0n,0x8000n,1n,0x3800n,0x3c00n,0xbc00n,0x7c00n,0xfc00n,0x7d55n],
 "6":[0n,0x8000n,1n,0x3f00n,0x3f80n,0xbf80n,0x7f80n,0xff80n,0x7fc1n]};
 for(const [d,values] of Object.entries(regInputs)){
  const a=dispatch(F0,BigInt(d)),b=dispatch(F1,BigInt(d));
  for(const left of values)for(const right of values){
   const expected=E.call("strided_numeric_real_add_v1",[left,right,a.tag,0n]);
   const r=E.block(F1,"real_element",[opaque,101n,102n,1n,0n,b.width,b.tag,987n,left,right,0n]);
   need(r.kind==="jump"&&r.target==="store_element"&&r.args[8]===expected,"real path unchanged");
   regressions.push([d,left.toString(16),right.toString(16),expected.toString(16)]);
  }
 }

 const changes=[
 ["wrong lane tag",after.replace('  cx32_half_tag:u64 = const() {"value":5}','  cx32_half_tag:u64 = const() {"value":6}')],
 ["imaginary uses real left",after.replace("call(cx32_left_imag,cx32_right_imag,cx32_half_tag,cx32_cm)","call(cx32_left_real,cx32_right_imag,cx32_half_tag,cx32_cm)")],
 ["imaginary uses real right",after.replace("call(cx32_left_imag,cx32_right_imag,cx32_half_tag,cx32_cm)","call(cx32_left_imag,cx32_right_real,cx32_half_tag,cx32_cm)")],
 ["wrong lane shift",after.replace('  cx32_shift:u64 = const() {"value":16}','  cx32_shift:u64 = const() {"value":15}')],
 ["wrong output lane",after.replace("bit.or(cx32_real_bits,cx32_imag_high)","bit.or(cx32_imag_bits,cx32_imag_high)")],
 ["wrong right-operand order",after.replace("call(cx32_left_real,cx32_right_real,cx32_half_tag,cx32_cm)","call(cx32_right_real,cx32_left_real,cx32_half_tag,cx32_cm)")]
 ];
 const witnesses=[[0x3c003800n,0x40003c00n],[0xbc000001n,0x3c000001n],[0x38007d55n,0x4000fe15n]],mutants=[];
 for(const [name,raw] of changes){
  need(raw!==after,"distinct mutation");const f=E.parse(raw),caught=[];
  for(const [a,b] of witnesses){
   try{const r=packed("mutation",a,b,f);if(r.actual!==r.expected)caught.push({left:a.toString(16),right:b.toString(16),actual:r.actual.toString(16),expected:r.expected.toString(16)});}
   catch(e){caught.push({error:String(e.message)});}
  }
  need(caught.length>0,"mutant detected "+name);mutants.push({name,body:pin(raw),caught});
 }
 const oldDefect=E.call("strided_numeric_real_add_v1",[0x3c003c00n,0x3c003c00n,4n,0n]);
 const newWitness=packed("original-packed-defect",0x3c003c00n,0x3c003c00n);
 need(oldDefect!==newWitness.expected&&newWitness.actual===newWitness.expected,"old numerical defect corrected");
 return {
  schema:"r47.c32.strided-add.pure-javascript-numerical-review.v1",
  status:mismatches.length||ieeeDefectCount?"NUMERICAL_DIFFERENCES":"PASS_FINITE_ARITHMETIC_REVIEW",
  endpoints:{before:pin(before),after:pin(after)},whole_function_inverse_verified:true,
  interpreter:"Arithmetic-only JavaScript BigInt interpretation of complete pinned pure HIA callees. Candidate complex_element and real_element blocks stop before store_element.",
  independent_spec:"Exact signed integer multiples of 2^-24; binary search for nearest representable binary16; ties choose even encoding; overflow midpoint 65520. Separate exact NaN policy: right payload/sign priority, quiet bit set, then left; invalid opposite infinity returns 0xfe00.",
  groups,record_count:rows.length,lane_comparisons:lanes,mismatch_count:mismatches.length,mismatches,ieee_defect_count:ieeeDefectCount,
  samples,canonical_nan_oracle_differences_examples:nanExamples,
  old_defect_witness:{left:"3c003c00",right:"3c003c00",before:oldDefect.toString(16),after:newWitness.actual.toString(16),expected:newWitness.expected.toString(16)},
  dispatch_count:dispatchRows.length,real_path_regression_count:regressions.length,mutation_count:mutants.length,mutants,
  complete_tables:{arithmetic:pin(JSON.stringify(rows)+"\n"),dispatch:pin(JSON.stringify(dispatchRows)+"\n"),regression:pin(JSON.stringify(regressions)+"\n")},
  evaluator_statistics:E.statistics,
  scope:{host_processes:false,raw_memory_fixture:false,pointer_or_layout_execution:false,typed_load_store_execution:false,whole_strided_function_execution:false,original_python_vm_execution:false,SOURCE:false,compiler:false,native:false},
  qualifications:{whole_strided_execution:null,Owner:null,SOURCE:null,cold:null,native:null},
  tables:{arithmetic:rows,dispatch:dispatchRows,regression:regressions}
 };
}
