"use strict";
function runStepWordOracleChecks(oracle, identity) {
  let checks=0;
  function check(ok,label) { checks++; if(!ok) throw new Error("step oracle check failed: "+label); }
  const named=[
    ["f32","positive zero","00000000","3f800000"],["f32","negative zero","80000000","3f800000"],
    ["f32","positive min subnormal","00000001","3f800000"],["f32","negative min subnormal","80000001","3f800000"],
    ["f32","min normal","00800000","3f800000"],["f32","one","3f800000","40000000"],
    ["f32","positive half","3f000000","3fc00000"],["f32","negative half","bf000000","3f000000"],
    ["f32","cancel minus one","bf800000","00000000"],["f32","above minus one","bf7fffff","33800000"],
    ["f32","below minus one","bf800001","b4000000"],["f32","one plus half upward ulp","33800000","3f800000"],
    ["f32","one above upward tie","33800001","3f800001"],["f32","one minus half downward ulp","b3000000","3f800000"],
    ["f32","one below downward tie","b3000001","3f7fffff"],["f32","one minus downward ulp","b3800000","3f7fffff"],
    ["f32","below 2^24","4b7fffff","4b800000"],["f32","2^24 even tie","4b800000","4b800000"],
    ["f32","2^24 odd tie","4b800001","4b800002"],["f32","carry to 2^25","4bffffff","4c000000"],
    ["f32","negative 2^24","cb800000","cb7fffff"],["f32","negative odd tie","cb800001","cb800000"],
    ["f32","2^31","4f000000","4f000000"],["f32","2^32","4f800000","4f800000"],
    ["f32","max finite","7f7fffff","7f7fffff"],["f32","negative max finite","ff7fffff","ff7fffff"],
    ["f32","positive infinity","7f800000","7f800000"],["f32","negative infinity","ff800000","ff800000"],
    ["f32","quiet NaN","7fc00001",null],["f32","signaling NaN","7f800001",null],
    ["f64","positive zero","0000000000000000","3ff0000000000000"],
    ["f64","negative zero","8000000000000000","3ff0000000000000"],
    ["f64","positive min subnormal","0000000000000001","3ff0000000000000"],
    ["f64","negative min subnormal","8000000000000001","3ff0000000000000"],
    ["f64","one","3ff0000000000000","4000000000000000"],
    ["f64","positive half","3fe0000000000000","3ff8000000000000"],
    ["f64","negative half","bfe0000000000000","3fe0000000000000"],
    ["f64","cancel minus one","bff0000000000000","0000000000000000"],
    ["f64","above minus one","bfefffffffffffff","3ca0000000000000"],
    ["f64","below minus one","bff0000000000001","bcb0000000000000"],
    ["f64","one plus half upward ulp","3ca0000000000000","3ff0000000000000"],
    ["f64","one above upward tie","3ca0000000000001","3ff0000000000001"],
    ["f64","one minus half downward ulp","bc90000000000000","3ff0000000000000"],
    ["f64","one below downward tie","bc90000000000001","3fefffffffffffff"],
    ["f64","one minus downward ulp","bca0000000000000","3fefffffffffffff"],
    ["f64","below 2^53","433fffffffffffff","4340000000000000"],
    ["f64","2^53 even tie","4340000000000000","4340000000000000"],
    ["f64","2^53 odd tie","4340000000000001","4340000000000002"],
    ["f64","carry to 2^54","434fffffffffffff","4350000000000000"],
    ["f64","negative 2^53","c340000000000000","c33fffffffffffff"],
    ["f64","negative odd tie","c340000000000001","c340000000000000"],
    ["f64","2^31","41e0000000000000","41e0000000200000"],
    ["f64","2^32","41f0000000000000","41f0000000100000"],
    ["f64","2^64","43f0000000000000","43f0000000000000"],
    ["f64","max finite","7fefffffffffffff","7fefffffffffffff"],
    ["f64","negative max finite","ffefffffffffffff","ffefffffffffffff"],
    ["f64","positive infinity","7ff0000000000000","7ff0000000000000"],
    ["f64","negative infinity","fff0000000000000","fff0000000000000"],
    ["f64","quiet NaN","7ff8000000000001",null],["f64","signaling NaN","7ff0000000000001",null]
  ];
  const namedResults=[];
  for(const [format,label,word,expected] of named) {
    const actual=oracle.addOne(word,format), host=oracle.hostAddOne(word,format);
    check(actual.word===expected,format+" named exact word "+label);
    check(actual.word===host.word && actual.category===host.category,format+" named host comparison "+label);
    namedResults.push({label,expected_native_word:expected,...oracle.stepWord(word,format)});
  }
  const validatorCases=[
    ["0000000000000000",true],["8000000000000000",false],["3ff0000000000000",true],
    ["4000000000000000",true],["3ff8000000000000",false],["3fefffffffffffff",false],
    ["0000000000000001",false],["bff0000000000000",false],["7ff0000000000000",false],
    ["fff0000000000000",false],["7ff8000000000001",false],["fff8000000000001",false],
    ["4330000000000000",true],["4330000000000001",true],["432fffffffffffff",false],
    ["4340000000000000",true],["4340000000000001",true],["43f0000000000000",true],
    ["7fefffffffffffff",true]
  ];
  for(const [word,expected] of validatorCases) check(oracle.exponentValid64(word)===expected,"direct dyadic integer predicate "+word);
  const packCases=[
    [false,1n,-149,"f32","00000001"],[false,1n,-150,"f32","00000000"],
    [false,3n,-150,"f32","00000002"],[true,1n,-150,"f32","80000000"],
    [false,(1n<<24n)-1n,-150,"f32","00800000"],
    [false,(1n<<24n)+1n,-23,"f32","40000000"],
    [false,(1n<<24n)+3n,-23,"f32","40000002"],
    [false,(1n<<25n)-1n,103,"f32","7f800000"],
    [false,1n,-1074,"f64","0000000000000001"],[false,1n,-1075,"f64","0000000000000000"],
    [false,3n,-1075,"f64","0000000000000002"],[true,1n,-1075,"f64","8000000000000000"],
    [false,(1n<<53n)-1n,-1075,"f64","0010000000000000"],
    [false,(1n<<53n)+1n,-52,"f64","4000000000000000"],
    [false,(1n<<53n)+3n,-52,"f64","4000000000000002"],
    [false,(1n<<54n)-1n,970,"f64","7ff0000000000000"]
  ];
  for(const [sign,n,e,f,expected] of packCases) check(oracle.packDyadic(sign,n,e,f)===expected,"general exact pack "+f+" "+expected);
  const summaries=[],stream=[];
  const view=new DataView(new ArrayBuffer(8));
  function hostInteger64(word) {
    view.setBigUint64(0,BigInt("0x"+word),false);const n=view.getFloat64(0,false);
    return Number.isFinite(n) && !Object.is(n,-0) && n>=0 && Number.isInteger(n);
  }
  for(const [format,bits,fraction,exponentBits] of [["f32",32,23,8],["f64",64,52,11]]) {
    const mask=(1n<<BigInt(fraction))-1n,half=1n<<BigInt(fraction-1);
    const fractions=[0n,1n,2n,half-1n,half,mask-1n,mask];
    const exponentCount=1<<exponentBits;
    let representativeCases=0,seededCases=0,nanCases=0,finiteCases=0,infinityCases=0;
    function exercise(word,kind) {
      const value=word.toString(16).padStart(bits/4,"0");
      const model=oracle.addOne(value,format),host=oracle.hostAddOne(value,format);
      check(model.word===host.word && model.category===host.category,"finite/exception host agreement "+format+" "+value);
      const step=oracle.stepWord(value,format);
      if(model.category==="nan") {nanCases++;check(step.updated64_word===null && step.error_code===7,"NaN classification only");}
      else {
        if(model.category==="infinity") infinityCases++; else finiteCases++;
        check(oracle.exponentValid64(step.updated64_word)===hostInteger64(step.updated64_word),"independent integer classification "+value);
        check(step.helper_status===(hostInteger64(step.updated64_word)&&step.updated64_word!=="0000000000000000"?"accepted":"error"),"updated word and positive requirement "+value);
        if(format==="f32") {
          view.setUint32(0,Number(BigInt("0x"+model.word)),false);const n=view.getFloat32(0,false);
          view.setFloat64(0,n,false);const hostWide=view.getBigUint64(0,false).toString(16).padStart(16,"0");
          check(step.updated64_word===hostWide,"exact F32 to F64 widening "+value);
        }
      }
      check(step.stored_step_mutated===false && step.outer_entry_admission==="not_evaluated","scope "+value);
      stream.push(format+":"+value+":"+(model.word===null?"nan":model.word)+":"+step.helper_status);
      if(kind==="representative") representativeCases++; else seededCases++;
    }
    for(let exponent=0;exponent<exponentCount;exponent++)
      for(const frac of fractions) for(const sign of [0n,1n])
        exercise((sign<<BigInt(bits-1))|(BigInt(exponent)<<BigInt(fraction))|frac,"representative");
    let seed=0x9e3779b97f4a7c15n;
    const wordMask=(1n<<BigInt(bits))-1n,seedMask=(1n<<64n)-1n;
    for(let i=0;i<4096;i++) {seed^=seed<<13n;seed&=seedMask;seed^=seed>>7n;seed^=seed<<17n;seed&=seedMask;exercise(seed&wordMask,"seeded");}
    summaries.push({format,exponent_fields_covered:exponentCount,representatives_per_exponent:14,representativeCases,seededCases,finiteCases,infinityCases,nanCases});
  }
  check(oracle.stepWord("8000000000000000","f64").helper_status==="accepted","helper signed-zero original is updated before validation");
  check(oracle.stepWord("bff0000000000000","f64").error_code===7,"updated positive-zero rejected despite validator accepting it");
  return {
    schema:"heptatorch.step64.exact-dyadic-reference-review.v1",status:"PASS_SOURCE_REFERENCE_ONLY",checks,
    named_fixture_cases:namedResults,direct_validator_cases:validatorCases.map(([word,expected])=>({word,expected})),
    dyadic_pack_cases:packCases.length,representative_and_seeded:summaries,
    complete_comparison_stream_identity:identity(stream.join("\n")+"\n"),
    limitations:{native_HIA_executed:false,actual_PyTorch_executed:false,outer_original_state_admission_evaluated:false,
      stored_step_write_evaluated:false,adam_power_or_update_result_evaluated:false,NaN_payload_claimed:false,
      exhaustive_all_IEEE_words:false}
  };
}
if (typeof module !== "undefined" && module.exports) module.exports={runStepWordOracleChecks};
