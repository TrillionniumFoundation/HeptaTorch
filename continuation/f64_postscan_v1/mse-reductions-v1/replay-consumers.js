"use strict";
function createMseReductionFiniteReplay(U) {
  function need(ok, message) { if (!ok) throw new Error(message); }
  function same(a,b) { return a.blob_sha===b.blob_sha && a.bytes===b.bytes && a.sha256===b.sha256; }
  async function run(input, readWhole, capture) {
    need(typeof capture==="function","complete original capture callback required");
    const reads=[];
    async function read(pin,label) {
      const raw=await readWhole(pin);
      need(typeof raw==="string","whole immutable UTF-8 source required");
      const actual=U.identity(raw);
      need(same(actual,pin),"complete triple source identity "+label);
      reads.push({label,pin,actual});
      return raw;
    }
    const programRaw=await read(input.program,"review-program");
    const fixedRaw=await read(input.fixed_input,"fixed-input");
    const expectedRaw=await read(input.original_result,"author-complete-original-result");
    const program=new Function(programRaw+";return createMseReductionConsumerReview;")()(U);
    const expected=JSON.parse(expectedRaw),originalCaptures=[];
    let result;
    try {
      result=await program.run(JSON.parse(fixedRaw),pin=>read(pin,"review-callback"),
        (name,body)=>{need(typeof body==="string","complete output string");originalCaptures.push({name,body});capture("actual/"+name,body);});
    } catch (error) {
      capture("complete-thrown-value",{name:error&&error.name,message:error&&error.message,stack:error&&error.stack,value:error});
      throw error;
    }
    const actualRaw=JSON.stringify(result)+"\n";
    capture("complete-return-before-equality",actualRaw);
    need(originalCaptures.length===1&&originalCaptures[0].name==="complete-original-result"
      &&originalCaptures[0].body===actualRaw,"original program full callback and return equality");
    need(actualRaw===expectedRaw,"complete author result byte equality");
    need(result.checks===input.expected_checks&&result.checks===expected.checks,"fixed finite check census");
    need(result.actual_CPython===false&&result.actual_native===false&&result.actual_Torch===false
      &&result.whole_graph_reexecuted===false&&result.SSA_reexecuted===false,"explicit source-only scope");
    return {schema:"heptatorch.f64-mse-reductions.finite-consumer-replay.v1",
      status:"PASS_COMPLETE_SOURCE_RETURN_BYTE_EQUAL",checks:result.checks,complete_result:U.identity(actualRaw),
      complete_reads:reads,actual_CPython:false,actual_native:false,actual_Torch:false,qualification_granted:false};
  }
  return {run};
}
