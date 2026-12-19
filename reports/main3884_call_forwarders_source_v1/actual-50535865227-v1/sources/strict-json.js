function parseLargeLosslessJson(text){
 if(typeof text!=="string")throw Error("complete JSON text required");
 let at=0,unsafeIntegers=0,nonFiniteNumbers=0,tokens=0,maxDepth=0;
 const integerExamples=[],numberExamples=[],n=text.length,number=/-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/y;
 const fail=why=>{throw Error(why+" at character "+at);};
 function space(){while(at<n){const c=text.charCodeAt(at);if(c===32||c===9||c===10||c===13)at++;else break;}}
 function string(){const start=at;if(text[at]!=='"')fail("JSON string required");let search=at+1;while(true){const end=text.indexOf('"',search);if(end<0)fail("unterminated JSON string");let k=end-1,slashes=0;while(k>start&&text[k]==="\\"){slashes++;k--;}if(slashes%2){search=end+1;continue;}at=end+1;try{return JSON.parse(text.slice(start,at));}catch{fail("invalid complete JSON string");}}}
 function value(depth){if(depth>512)fail("JSON structural depth exceeds512");if(depth>maxDepth)maxDepth=depth;space();tokens++;const c=text[at];
  if(c==='"')return string();
  if(c==="{"){at++;space();const obj=Object.create(null);if(text[at]==="}"){at++;return obj;}while(true){space();const key=string();if(Object.prototype.hasOwnProperty.call(obj,key))fail("duplicate JSON object key");space();if(text[at++]!==":")fail("JSON colon required");obj[key]=value(depth+1);space();const d=text[at++];if(d==="}")return obj;if(d!==",")fail("JSON object separator required");}}
  if(c==="["){at++;space();const arr=[];if(text[at]==="]"){at++;return arr;}while(true){arr.push(value(depth+1));space();const d=text[at++];if(d==="]")return arr;if(d!==",")fail("JSON array separator required");}}
  for(const [word,v]of[["true",true],["false",false],["null",null]])if(text.startsWith(word,at)){at+=word.length;return v;}
  if(c==="-"||(c>="0"&&c<="9")){number.lastIndex=at;const m=number.exec(text);if(!m)fail("invalid JSON number");const raw=m[0];at=number.lastIndex;
   if(!/[.eE]/.test(raw)){const parsed=Number(raw);if(!Number.isSafeInteger(parsed)){unsafeIntegers++;if(integerExamples.length<16)integerExamples.push({offset:at-raw.length,literal:raw});return{exact_integer:raw};}return parsed;}
   const parsed=Number(raw);if(!Number.isFinite(parsed)){nonFiniteNumbers++;if(numberExamples.length<16)numberExamples.push({offset:at-raw.length,literal:raw});return{exact_number:raw};}return{exact_decimal:raw};}
  fail("JSON value required");
 }
 const result=value(0);space();if(at!==n)fail("extra JSON data");
 return {value:result,stats:{complete_characters:n,complete_parse:true,tokens,max_depth:maxDepth,exact_unsafe_integer_tokens:unsafeIntegers,exact_nonfinite_number_tokens:nonFiniteNumbers,unsafe_integer_examples_first16:integerExamples,nonfinite_number_examples_first16:numberExamples,all_unsafe_numeric_lexemes_preserved:true,duplicate_keys_rejected:true}};
}return parseLargeLosslessJson;
