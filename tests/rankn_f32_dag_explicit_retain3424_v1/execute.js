function executeExplicitRetain3424PublicCase(input){
 const p=input.packet,U=new Function(p.complete_identity_utility)(),id=U.identity,need=(v,m)=>{if(!v)throw Error("exact retained executor: "+m)},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const required={bytes:11231760,sha256:"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"};
 need(same(id(input.complete_source),required),"entire fixed3424 HIA source");
 for(const[k,pin]of Object.entries(p.fixed_code_identities))need(same(id(p[k]),pin),"complete fixed source "+k);
 const derive=eval("("+p.complete_derivation_helper+")"),clean=rows=>rows.map(({label,before,after,count})=>({label,before,after,count}));
 for(const[base,derived,ledger]of [["complete_original_runner","complete_runner","complete_runner_derivation"],["complete_parent_tensor_capture","complete_tensor_capture","complete_capture_derivation"],["complete_parent_state_decoder","complete_state_decoder","complete_decoder_derivation"],["complete_parent_semantic_reader","complete_semantic_reader","complete_semantic_reader_derivation"]]){
  const actual=derive(p[base],clean(p[ledger].edits),id);need(actual.source===p[derived]&&same(actual.ledger,p[ledger]),"entire complete derivation and both inverses "+derived);
 }
 const fixtures=eval("("+p.complete_fixture_generator+")")(p.complete_parent_cases,p.complete_reverse_reference,id);
 need(same(fixtures,p.complete_fixtures),"all fixed exact fixtures and mathematical gradients");
 need(Number.isSafeInteger(input.fixture_index)&&p.runnable_fixture_indices.includes(input.fixture_index),"explicit admitted fixture index");
 const selected=fixtures.cases[input.fixture_index];need(selected.index===input.fixture_index,"exact fixture ordinal");
 need(same(id(JSON.stringify(selected.case)),selected.fixture_identity)&&same(id(JSON.stringify(selected.reference)),selected.reference_identity),"whole fixture/reference identities");
 need(same(eval("("+p.complete_reverse_reference+")")(selected.case),selected.reference),"complete independent finite reference");
 const parser=eval("("+p.complete_source_parser+")")(id),parsed=parser.strictSource(input.complete_source);
 need(parsed.functions===3424,"all actual whole-source functions");
 return eval("("+p.complete_runner+")")({definitions:parsed.definitions,engineCode:p.complete_original_engine,sessionCode:p.complete_original_session,case_:selected.case,identity:id,delta:eval("("+p.complete_original_byte_delta+")"),reference:selected.reference,expectedGradientCycles:selected.expected_gradient_cycles,captureTensor:eval("("+p.complete_tensor_capture+")"),queryPlan:eval("("+p.complete_query_plan+")"),observeEmptyOwner:eval("("+p.complete_original_final_empty_Owner_reader+")"),wholeSourceIdentity:required,mode:"explicit-retain",completeBoundSources:{source:input.complete_source,proof:p.complete_source_composition_report},sourceParserCode:p.complete_source_parser,onProgress:input.onProgress});
}