function checkLosslessJsonArraySink(originalSource, source, identity) {
 const original=new Function(originalSource)(),stream=new Function(source)(),checks=[],results=[];
 function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
 function equal(a,b){if(typeof a!==typeof b)return false;if(a===null||b===null||typeof a!=="object")return Object.is(a,b);if(Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&equal(a[k],b[k]));}
 function atPath(root,path){let at=root;for(const k of path)at=at[k];return at;}
 const fixtures=[
 {name:"unsafe_integer_and_decimal_lexemes",raw:'{"meta":{"k":1},"cases":[9223372036854775807,-9223372036854775808,18446744073709551615,1.2300,1e99999,-0],"after":[true,false,null]}',paths:[["cases"]]},
 {name:"complete_nested_elements",raw:'{"cases":[{"a":[1,2,{"x":"alpha"}],"b":true},[null,false,{"q":-7}],{"empty":{}}],"tail":"complete"}',paths:[["cases"]]},
 {name:"typed_paths_and_three_disjoint_arrays",raw:'{"meta":{"values":[1,{"z":2}]},"runs":[{"steps":[3,4]},{"steps":[5]}],"empty":[],"tail":true}',paths:[["meta","values"],["runs",0,"steps"],["empty"]]},
 {name:"escaped_keys_and_unicode_strings",raw:String.raw`{"a/b~":{"list":["\u03bb","line\nreturn","quote\" slash\\"]},"0":{"list":[9]},"tail":"Ω"}`,paths:[["a/b~","list"],["0","list"]]},
 {name:"null_prototype_metadata_and_values",raw:'{"__proto__":{"keep":1},"cases":[{"__proto__":7,"constructor":"literal"}],"constructor":2}',paths:[["cases"]]},
 {name:"selected_empty_root",raw:'[]',paths:[[]]},
 {name:"selected_nonempty_root",raw:'[{"x":1},[2,3],"value",false]',paths:[[]]},
 {name:"empty_selected_before_and_after_fields",raw:' \n{"before":[],"cases":[],"after":{"retained":[1,2]}}\t ',paths:[["cases"]]},
 {name:"zero_and_exponents",raw:'{"cases":[0,-0,1e-3,2.0,123456789012345678901234567890],"retained":[-0,1.500]}',paths:[["cases"]]}
 ];
 for(const fixture of fixtures){
  const expected=original(fixture.raw),delivered=new Map(fixture.paths.map(p=>[JSON.stringify(p),[]]));
  const got=stream(fixture.raw,{arrayPaths:fixture.paths,maximumInputCharacters:fixture.raw.length,maximumElementCharacters:fixture.raw.length},(value,context)=>{
   const key=JSON.stringify(context.array_path),arr=delivered.get(key);need(!!arr,"selected callback path "+fixture.name);
   need(context.index===arr.length,"contiguous element ordinal "+fixture.name);
   need(context.end_character-context.start_character===context.element_characters,"complete element span "+fixture.name);
   need(equal(value,original(fixture.raw.slice(context.start_character,context.end_character)).value),"full independently re-parsed element span "+fixture.name);
   need(equal(value,atPath(expected.value,context.array_path)[context.index]),"full original-parser element equality "+fixture.name);
   arr.push(value);
  });
  need(equal(got.stats,expected.stats),"all original complete parse statistics "+fixture.name);
  need(got.array_sink.complete_original_value_materialized===false&&got.array_sink.selected_elements_retained_by_parser===0,"explicit partial materialization boundary "+fixture.name);
  let rebuilt=got.value;
  for(const path of fixture.paths){const values=delivered.get(JSON.stringify(path));if(path.length===0)rebuilt=values;else{let parent=rebuilt;for(const k of path.slice(0,-1))parent=parent[k];need(parent[path[path.length-1]]===null,"explicit null placeholder "+fixture.name);parent[path[path.length-1]]=values;}}
  need(equal(rebuilt,expected.value),"entire original JSON value recovered from all emitted values "+fixture.name);
  need(got.array_sink.arrays.length===fixture.paths.length,"each requested array delivered once "+fixture.name);
  for(const row of got.array_sink.arrays){const expectedArray=original(fixture.raw.slice(row.start_character,row.end_character)).value;need(Array.isArray(expectedArray)&&expectedArray.length===row.elements,"whole original array span "+fixture.name);}
  results.push({name:fixture.name,input:identity(fixture.raw),paths:fixture.paths,elements:got.array_sink.selected_elements,tokens:got.stats.tokens,complete_original_value_reconstructed:true,complete_stats_equal:true});
 }
 const malformed=[
  {name:"duplicate_inside_element",raw:'{"cases":[{"x":1,"x":2}]}'},
  {name:"duplicate_after_streamed_array",raw:'{"cases":[],"x":1,"x":2}'},
  {name:"escaped_duplicate",raw:String.raw`{"cases":[{"x":1,"\u0078":2}]}`},
  {name:"leading_zero",raw:'{"cases":[01]}'},{name:"keyword_suffix",raw:'{"cases":[truex]}'},
  {name:"NaN_literal",raw:'{"cases":[NaN]}'},{name:"missing_integer",raw:'{"cases":[.5]}'},
  {name:"empty_decimal",raw:'{"cases":[1.]}'},{name:"invalid_string_escape",raw:String.raw`{"cases":["\q"]}`},
  {name:"literal_control_in_string",raw:'{"cases":["a\nb"]}'},{name:"array_trailing_comma",raw:'{"cases":[1,]}'},
  {name:"object_trailing_comma",raw:'{"cases":[{"x":1,}]}'},{name:"trailing_json_data",raw:'{"cases":[]}false'},
  {name:"truncated_nested_array",raw:'{"cases":[[1,2]}'},
  {name:"original_depth_limit",raw:'{"cases":['+'['.repeat(512)+'0'+']'.repeat(512)+']}'}
 ];
 const failures=[];
 for(const f of malformed){let a=null,b=null;try{original(f.raw);}catch(e){a=String(e);}try{stream(f.raw,{arrayPaths:[["cases"]],maximumInputCharacters:f.raw.length,maximumElementCharacters:f.raw.length},()=>{});}catch(e){b=String(e);}need(a!==null&&b!==null,"original and streaming grammar reject "+f.name);failures.push({name:f.name,input:identity(f.raw),original_error:a,stream_error:b});}
 const text='{"cases":[1]}',good={arrayPaths:[["cases"]],maximumInputCharacters:text.length,maximumElementCharacters:text.length};
 const selection=[
 {name:"missing_path",options:{...good,arrayPaths:[["missing"]]}},
 {name:"duplicate_path",options:{...good,arrayPaths:[["cases"],["cases"]]}},
 {name:"overlapping_paths",options:{...good,arrayPaths:[["cases"],["cases",0]]}},
 {name:"fractional_component",options:{...good,arrayPaths:[["cases",0.5]]}},
 {name:"negative_component",options:{...good,arrayPaths:[["cases",-1]]}},
 {name:"empty_selector_list",options:{...good,arrayPaths:[]}},
 {name:"too_many_selectors",options:{...good,arrayPaths:Array.from({length:65},(_,i)=>["p"+i])}},
 {name:"too_deep_selector",options:{...good,arrayPaths:[Array(513).fill("x")]}},
 {name:"input_bound",options:{...good,maximumInputCharacters:text.length-1,maximumElementCharacters:1}},
 {name:"invalid_element_bound",options:{...good,maximumElementCharacters:0}},
 {name:"scalar_target",raw:'{"cases":1}',options:good},
 {name:"unfinished_callback_result",options:good,callback:()=>true},
 {name:"callback_refusal_propagates",options:good,callback:()=>{throw Error("synchronous reviewer refusal");}}
 ];
 const guards=[];for(const f of selection){let err=null;try{stream(f.raw||text,f.options,f.callback||(()=>{}));}catch(e){err=String(e);}need(err!==null,"explicit input/selector/callback refusal "+f.name);guards.push({name:f.name,error:err});}
 const boundary='{"cases":["abc"]}';let called=0,err=null;try{stream(boundary,{arrayPaths:[["cases"]],maximumInputCharacters:boundary.length,maximumElementCharacters:4},()=>{called++;});}catch(e){err=String(e);}
 need(err!==null&&called===0,"element over bound rejected before callback");let exact=0;const boundaryResult=stream(boundary,{arrayPaths:[["cases"]],maximumInputCharacters:boundary.length,maximumElementCharacters:5},()=>{exact++;});need(exact===1&&boundaryResult.stats.complete_parse,"exact character boundary admitted");
 return{schema:"heptatorch.lossless-json-array-sink.bounded-checks.v1",status:"PASS_FINITE_PARSER_GRAMMAR_AND_SELECTION_CONTROLS",original_parser:identity(originalSource),streaming_parser:identity(source),checks:checks.length,complete_checks:checks,complete_fixture_inputs:fixtures,complete_grammar_failure_inputs:malformed,valid_results:results,grammar_failures:failures,selector_and_callback_refusals:guards,exact_element_boundary:{characters:5,accepted:true,over_limit_refused:true},actual_large_report_received:false,raw_input_text_retained:true,peak_memory_measured:false};
}
