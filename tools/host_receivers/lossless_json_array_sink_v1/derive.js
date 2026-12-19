function deriveLosslessJsonArraySink(base, identity) {
 const expected={bytes:2852,sha256:"92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"};
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 if(!same(identity(base),expected))throw Error("exact original complete lossless parser required");
 let code=base;const edits=[];
 function edit(before,after,label){const at=code.indexOf(before);if(at<0||code.split(before).length!==2)throw Error("one exact anchor: "+label);const old=identity(code);code=code.replace(before,after);edits.push({label,at,before,after,original:old,current:identity(code)});}
 edit("function parseLargeLosslessJson(text){","function parseLosslessJsonWithArraySink(text, options, onElement){","new explicitly scoped entry");
 edit(' if(typeof text!=="string")throw Error("complete JSON text required");',
String.raw` if(typeof text!=="string")throw Error("complete JSON text required");
 if(!options||!Array.isArray(options.arrayPaths)||options.arrayPaths.length<1||options.arrayPaths.length>64)throw Error("one to64 explicit array paths required");
 const maximumInputCharacters=options.maximumInputCharacters,maximumElementCharacters=options.maximumElementCharacters;
 if(!Number.isSafeInteger(maximumInputCharacters)||maximumInputCharacters<1||text.length>maximumInputCharacters)throw Error("complete input character bound");
 if(!Number.isSafeInteger(maximumElementCharacters)||maximumElementCharacters<1||maximumElementCharacters>maximumInputCharacters)throw Error("explicit element character bound");
 if(typeof onElement!=="function")throw Error("synchronous element reviewer required");
 const selected=new Map(),streamedArrays=[];let selectedElements=0,largestElement=0,activeElement=null;
 const validPart=x=>typeof x==="string"||(Number.isSafeInteger(x)&&x>=0);
 for(const path of options.arrayPaths){
  if(!Array.isArray(path)||path.length>512||!path.every(validPart))throw Error("typed JSON array path required");
  const key=JSON.stringify(path);if(selected.has(key))throw Error("duplicate selected array path");
  for(const previous of selected.values()){const n=Math.min(previous.path.length,path.length);if(previous.path.slice(0,n).every((v,i)=>v===path[i]))throw Error("selected array paths must not overlap");}
  selected.set(key,{path:path.slice(),seen:false});
 }
 function bound(){if(activeElement&&at-activeElement.start>maximumElementCharacters)fail("selected array element character bound");}`,
 "explicit input, element, selector and callback contract");
 edit('function space(){while(at<n){const c=text.charCodeAt(at);if(c===32||c===9||c===10||c===13)at++;else break;}}',
      'function space(){while(at<n){const c=text.charCodeAt(at);if(c===32||c===9||c===10||c===13)at++;else break;}bound();}',"preserve whitespace grammar with per-element bound");
 edit('at=end+1;try{return JSON.parse(text.slice(start,at));}',
      'at=end+1;bound();try{return JSON.parse(text.slice(start,at));}',"bound complete strings before materializing");
 edit('function value(depth){','function value(depth,path){',"retain structural recursion with typed path");
 edit('space();tokens++;const c=text[at];',
      'space();tokens++;const c=text[at];const selectedHere=path===null?undefined:selected.get(JSON.stringify(path));if(selectedHere&&c!=="[")fail("selected path must name an array");',"selected path type binding");
 edit('obj[key]=value(depth+1);','obj[key]=value(depth+1,path===null?null:path.concat([key]));',"object path propagation; original duplicate-key check unchanged");
 const originalArray='  if(c==="["){at++;space();const arr=[];if(text[at]==="]"){at++;return arr;}while(true){arr.push(value(depth+1));space();const d=text[at++];if(d==="]")return arr;if(d!==",")fail("JSON array separator required");}}';
 const currentArray=String.raw`  if(c==="["){
   const begin=at;at++;space();
   if(selectedHere){
    if(selectedHere.seen)fail("selected array encountered twice");selectedHere.seen=true;
    let count=0;
    if(text[at]!=="]"){
     while(true){
      space();const start=at;activeElement={start};
      const element=value(depth+1,null);bound();const end=at;
      const context={array_path:path.slice(),index:count,start_character:start,end_character:end,element_characters:end-start};
      const returned=onElement(element,context);
      if(returned!==undefined)fail("array reviewer must finish synchronously and return undefined");
      activeElement=null;selectedElements++;largestElement=Math.max(largestElement,end-start);count++;
      space();const d=text[at++];if(d==="]")break;if(d!==",")fail("JSON array separator required");
     }
    }else at++;
    streamedArrays.push({path:path.slice(),elements:count,start_character:begin,end_character:at,complete_array_characters:at-begin});
    return null;
   }
   const arr=[];if(text[at]==="]"){at++;return arr;}
   while(true){arr.push(value(depth+1,path===null?null:path.concat([arr.length])));space();const d=text[at++];if(d==="]")return arr;if(d!==",")fail("JSON array separator required");}
  }`;
 edit(originalArray,currentArray,"consume every selected element without retaining the selected array");
 edit('const raw=m[0];at=number.lastIndex;','const raw=m[0];at=number.lastIndex;bound();',"bound number token before numeric conversion");
 edit(' const result=value(0);space();if(at!==n)fail("extra JSON data");',
String.raw` const result=value(0,[]);space();if(at!==n)fail("extra JSON data");
 for(const row of selected.values())if(!row.seen)fail("selected array path not present");
 const sink={schema:"heptatorch.lossless-json-array-sink.v1",complete_original_value_materialized:false,selected_arrays_replaced_with_null:true,selected_elements_retained_by_parser:0,selected_elements:selectedElements,largest_element_characters:largestElement,arrays:streamedArrays};`,
 "complete original EOF plus every explicit selector consumed");
 edit(' return {value:result,stats:{',' return {value:result,array_sink:sink,stats:{',"mark output as partial materialization without weakening complete parse statistics");
 edit('}return parseLargeLosslessJson;','}return parseLosslessJsonWithArraySink;',"return new entry only");
 let inverse=code;for(const e of edits.slice().reverse()){if(inverse.split(e.after).length!==2)throw Error("unique full inverse "+e.label);inverse=inverse.replace(e.after,e.before);if(!same(identity(inverse),e.original))throw Error("whole intermediate inverse "+e.label);}
 if(inverse!==base)throw Error("entire original parser not recovered");
 return{source:code,report:{schema:"heptatorch.lossless-json-array-sink.derivation.v1",status:"SOURCE_DERIVED_ONLY",original:identity(base),current:identity(code),complete_edits:edits,whole_forward_and_reverse:true,original_parser_changed:false,complete_original_value_materialized:false}};
}
