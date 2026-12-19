function parseLosslessJsonWithArraySink(text, options, onElement){
 if(typeof text!=="string")throw Error("complete JSON text required");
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
 function bound(){if(activeElement&&at-activeElement.start>maximumElementCharacters)fail("selected array element character bound");}
 let at=0,unsafeIntegers=0,nonFiniteNumbers=0,tokens=0,maxDepth=0;
 const integerExamples=[],numberExamples=[],n=text.length,number=/-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/y;
 const fail=why=>{throw Error(why+" at character "+at);};
 function space(){while(at<n){const c=text.charCodeAt(at);if(c===32||c===9||c===10||c===13)at++;else break;}bound();}
 function string(){const start=at;if(text[at]!=='"')fail("JSON string required");let search=at+1;while(true){const end=text.indexOf('"',search);if(end<0)fail("unterminated JSON string");let k=end-1,slashes=0;while(k>start&&text[k]==="\\"){slashes++;k--;}if(slashes%2){search=end+1;continue;}at=end+1;bound();try{return JSON.parse(text.slice(start,at));}catch{fail("invalid complete JSON string");}}}
 function value(depth,path){if(depth>512)fail("JSON structural depth exceeds512");if(depth>maxDepth)maxDepth=depth;space();tokens++;const c=text[at];const selectedHere=path===null?undefined:selected.get(JSON.stringify(path));if(selectedHere&&c!=="[")fail("selected path must name an array");
  if(c==='"')return string();
  if(c==="{"){at++;space();const obj=Object.create(null);if(text[at]==="}"){at++;return obj;}while(true){space();const key=string();if(Object.prototype.hasOwnProperty.call(obj,key))fail("duplicate JSON object key");space();if(text[at++]!==":")fail("JSON colon required");obj[key]=value(depth+1,path===null?null:path.concat([key]));space();const d=text[at++];if(d==="}")return obj;if(d!==",")fail("JSON object separator required");}}
  if(c==="["){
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
  }
  for(const [word,v]of[["true",true],["false",false],["null",null]])if(text.startsWith(word,at)){at+=word.length;return v;}
  if(c==="-"||(c>="0"&&c<="9")){number.lastIndex=at;const m=number.exec(text);if(!m)fail("invalid JSON number");const raw=m[0];at=number.lastIndex;bound();
   if(!/[.eE]/.test(raw)){const parsed=Number(raw);if(!Number.isSafeInteger(parsed)){unsafeIntegers++;if(integerExamples.length<16)integerExamples.push({offset:at-raw.length,literal:raw});return{exact_integer:raw};}return parsed;}
   const parsed=Number(raw);if(!Number.isFinite(parsed)){nonFiniteNumbers++;if(numberExamples.length<16)numberExamples.push({offset:at-raw.length,literal:raw});return{exact_number:raw};}return{exact_decimal:raw};}
  fail("JSON value required");
 }
 const result=value(0,[]);space();if(at!==n)fail("extra JSON data");
 for(const row of selected.values())if(!row.seen)fail("selected array path not present");
 const sink={schema:"heptatorch.lossless-json-array-sink.v1",complete_original_value_materialized:false,selected_arrays_replaced_with_null:true,selected_elements_retained_by_parser:0,selected_elements:selectedElements,largest_element_characters:largestElement,arrays:streamedArrays};
 return {value:result,array_sink:sink,stats:{complete_characters:n,complete_parse:true,tokens,max_depth:maxDepth,exact_unsafe_integer_tokens:unsafeIntegers,exact_nonfinite_number_tokens:nonFiniteNumbers,unsafe_integer_examples_first16:integerExamples,nonfinite_number_examples_first16:numberExamples,all_unsafe_numeric_lexemes_preserved:true,duplicate_keys_rejected:true}};
}return parseLosslessJsonWithArraySink;
