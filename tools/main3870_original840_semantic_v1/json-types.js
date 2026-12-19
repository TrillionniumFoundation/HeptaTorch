function createWide840JsonTypes(U) {
"use strict";
const kinds=new WeakMap();let parsedDocuments=0;
function need(v,m){if(!v)throw Error("wide840 complete JSON: "+m);}
function marker(x,k){return x&&typeof x==="object"&&!Array.isArray(x)&&Object.keys(x).length===1&&typeof x[k]==="string";}
function note(parent,key,type){if(type!=="float")return;let m=kinds.get(parent);if(!m){m=new Map();kinds.set(parent,m);}m.set(String(key),type);}
function parse(raw,label="fixed original JSON"){need(typeof raw==="string","raw text required");let at=0,tokens=0,depthMax=0,unsafe=0,nonfinite=0,lastType=null;const n=raw.length,number=/-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/y;
 const fail=m=>{throw Error(label+": "+m+" at character "+at);};
 function ws(){while(at<n&&[32,9,10,13].includes(raw.charCodeAt(at)))at++;}
 function str(){const start=at;need(raw[at]==='"',"string start");let seek=at+1;for(;;){const end=raw.indexOf('"',seek);if(end<0)fail("unterminated string");let k=end-1,slash=0;while(k>start&&raw[k--]==="\\")slash++;if(slash%2){seek=end+1;continue;}at=end+1;try{return JSON.parse(raw.slice(start,at));}catch{fail("invalid whole string");}}}
 function value(depth){if(depth>512)fail("depth exceeds original512");depthMax=Math.max(depthMax,depth);ws();tokens++;const c=raw[at];
 if(c==='"'){const v=str();lastType="str";return v;}
 if(c==="{"){at++;ws();const o=Object.create(null);if(raw[at]==="}"){at++;lastType="dict";return o;}for(;;){ws();if(raw[at]!=='"')fail("object key");const k=str();if(Object.prototype.hasOwnProperty.call(o,k))fail("duplicate object key");ws();if(raw[at++]!==":")fail("colon");o[k]=value(depth+1);note(o,k,lastType);ws();const d=raw[at++];if(d==="}"){lastType="dict";return o;}if(d!==",")fail("object separator");}}
 if(c==="["){at++;ws();const a=[];if(raw[at]==="]"){at++;lastType="list";return a;}for(;;){const v=value(depth+1);note(a,a.length,lastType);a.push(v);ws();const d=raw[at++];if(d==="]"){lastType="list";return a;}if(d!==",")fail("array separator");}}
 for(const [word,v,type]of [["true",true,"bool"],["false",false,"bool"],["null",null,"None"]])if(raw.startsWith(word,at)){at+=word.length;lastType=type;return v;}
 if(c==="-"||(c>="0"&&c<="9")){number.lastIndex=at;const m=number.exec(raw);if(!m)fail("number");const literal=m[0];at=number.lastIndex;lastType=/[.eE]/.test(literal)?"float":"int";const v=Number(literal);if(lastType==="int"&&!Number.isSafeInteger(v)){unsafe++;return {exact_integer:literal};}if(!Number.isFinite(v)){nonfinite++;return {exact_number:literal};}return v;}
 fail("value");
 }
 const v=value(0);ws();if(at!==n)fail("extra complete JSON bytes");parsedDocuments++;return {value:v,stats:{complete_characters:n,tokens,max_depth:depthMax,exact_unsafe_integer_tokens:unsafe,exact_nonfinite_number_tokens:nonfinite,all_unsafe_numeric_lexemes_preserved:true,duplicate_keys_rejected:true,integer_float_token_classes_preserved:true},root_type:lastType};
}
function typeOf(v,parent,key){if(v===null)return "None";if(typeof v==="boolean")return "bool";if(typeof v==="string")return "str";if(marker(v,"exact_integer"))return "int";if(marker(v,"exact_number"))return "float";if(typeof v==="bigint")return "int";if(typeof v==="number")return kinds.get(parent)?.get(String(key))==="float"||!Number.isInteger(v)?"float":"int";if(Array.isArray(v))return "list";if(v&&typeof v==="object")return "dict";return "unsupported";}
function scalarNumber(v){if(marker(v,"exact_integer"))return BigInt(v.exact_integer);if(typeof v==="bigint")return v;if(typeof v==="boolean")return v?1n:0n;if(marker(v,"exact_number"))return Number(v.exact_number);return v;}
function numericEqual(a,b){a=scalarNumber(a);b=scalarNumber(b);if(typeof a===typeof b)return a===b;if(typeof a==="bigint"&&typeof b==="number")return Number.isFinite(b)&&Number.isInteger(b)&&a===BigInt(b);if(typeof b==="bigint"&&typeof a==="number")return Number.isFinite(a)&&Number.isInteger(a)&&b===BigInt(a);return false;}
function valueEqual(a,b){if(a===b)return true;const an=typeof a==="number"||typeof a==="bigint"||typeof a==="boolean"||marker(a,"exact_integer")||marker(a,"exact_number"),bn=typeof b==="number"||typeof b==="bigint"||typeof b==="boolean"||marker(b,"exact_integer")||marker(b,"exact_number");if(an&&bn)return numericEqual(a,b);if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&valueEqual(a[k],b[k]));}
function pythonEqual(a,b,ap,ak,bp,bk){return typeOf(a,ap,ak)===typeOf(b,bp,bk)&&valueEqual(a,b);}
function canonical(v){if(v===null)return "null";if(marker(v,"exact_integer")){need(/^-?(?:0|[1-9][0-9]*)$/.test(v.exact_integer),"exact integer lexeme");return v.exact_integer;}if(marker(v,"exact_number")){need(/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$/.test(v.exact_number),"exact float lexeme");return v.exact_number;}if(typeof v==="bigint")return v.toString();if(typeof v==="number"){need(Number.isFinite(v),"finite report scalar");return Object.is(v,-0)?"-0.0":JSON.stringify(v);}if(typeof v==="boolean"||typeof v==="string")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";need(v&&typeof v==="object","JSON object");return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
return Object.freeze({parse,pythonEqual,valueEqual,canonical,typeOf,parsedDocuments:()=>parsedDocuments});
}
