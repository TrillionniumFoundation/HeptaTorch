function createSaved6CompleteReportIndex(D,arraySink,UTF8){
"use strict";
const {need,normalize}=D;
function index(raw,maximumBytes){
 need(raw instanceof Uint8Array&&Number.isSafeInteger(maximumBytes)&&maximumBytes>=1&&raw.length<=maximumBytes,"whole report byte bound");
 const text=UTF8.decode(raw),n=text.length,fields=Object.create(null);
 let at=0,tokens=0,maxDepth=0;const number=/-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/y;
 function fail(s){throw Error("Saved6 complete JSON "+s+" at UTF16 "+at);}
 function space(){while(at<n){const c=text.charCodeAt(at);if(c===32||c===9||c===10||c===13)at++;else break;}}
 function string(decode){
  const start=at;if(text[at++]!=='"')fail("string");
  while(at<n){const c=text.charCodeAt(at++);if(c===34)return decode?JSON.parse(text.slice(start,at)):undefined;
   if(c<32)fail("unescaped control");
   if(c===92){if(at>=n)fail("escape EOF");const e=text[at++];if(e==="u"){if(!/^[0-9a-fA-F]{4}$/.test(text.slice(at,at+4)))fail("unicode escape");at+=4;}else if(!'"\\/bfnrt'.includes(e))fail("escape");}
  }fail("string EOF");
 }
 function value(depth,top){
  if(depth>512)fail("depth");maxDepth=Math.max(maxDepth,depth);space();tokens++;const c=text[at];
  if(c==='"'){string(false);return;}
  if(c==="{"){at++;space();const keys=new Set();if(text[at]==="}"){at++;return;}while(true){
   space();const key=string(true);if(keys.has(key))fail("duplicate key");keys.add(key);space();if(text[at++]!==":")fail("colon");space();const begin=at;value(depth+1,false);if(top){need(keys.size<=128,"bounded report top-level fields");fields[key]={start_character:begin,end_character:at,characters:at-begin};}space();const sep=text[at++];if(sep==="}")return;if(sep!==",")fail("object separator");
  }}
  if(c==="["){at++;space();if(text[at]==="]"){at++;return;}while(true){value(depth+1,false);space();const sep=text[at++];if(sep==="]")return;if(sep!==",")fail("array separator");}}
  for(const s of["true","false","null"])if(text.startsWith(s,at)){at+=s.length;return;}
  if(c==="-"||(c>="0"&&c<="9")){number.lastIndex=at;const m=number.exec(text);if(!m)fail("number");at=number.lastIndex;if(/[.eE]/.test(m[0])&&!Number.isFinite(Number(m[0])))fail("nonfinite number");return;}
  fail("value");
 }
 space();need(text[at]==="{","complete report object");value(0,true);space();need(at===n,"complete report EOF");
 function span(name){need(Object.hasOwn(fields,name),"required complete report field "+name);return fields[name];}
 function field(name){const s=span(name);return D.parse(UTF8.encode(text.slice(s.start_character,s.end_character)));}
 function fieldBytes(name){const s=span(name);return UTF8.encode(text.slice(s.start_character,s.end_character));}
 function array(name,callback){
  const s=span(name),part=text.slice(s.start_character,s.end_character),spans=[];
  const result=arraySink(part,{arrayPaths:[[]],maximumInputCharacters:Math.max(1,part.length),maximumElementCharacters:Math.max(1,part.length)},(row,context)=>{
   const fixed={index:context.index,start_character:s.start_character+context.start_character,end_character:s.start_character+context.end_character,element_characters:context.element_characters};
   spans.push(fixed);if(callback){const returned=callback(normalize(row),Object.freeze({...fixed}));need(returned===undefined,"synchronous array callback");}
  });
  need(result.stats.exact_nonfinite_number_tokens===0,"finite complete array");return{spans,stats:result.stats,array_sink:result.array_sink};
 }
 function element(s){need(s&&Number.isSafeInteger(s.start_character)&&Number.isSafeInteger(s.end_character)&&s.start_character>=0&&s.end_character>s.start_character&&s.end_character<=n,"complete report element span");return D.parse(UTF8.encode(text.slice(s.start_character,s.end_character)));}
 function metadata(){return{complete_original_bytes:raw.length,complete_characters:n,complete_JSON_parse:true,all_duplicate_keys_rejected:true,all_numbers_finite_or_exact_integers:true,tokens,max_depth:maxDepth,all_top_level_fields:JSON.parse(JSON.stringify(fields)),coordinate_unit:"UTF16",archived_code_executed:false};}
 return Object.freeze({field,fieldBytes,array,element,has:name=>Object.hasOwn(fields,name),metadata});
}
function embeddedQualificationEquals(applicationBytes,qualificationBytes){
 // Both are fixed original ASCII json.dumps(sort_keys=True, indent=2)+"\n" artifacts.
 // Independently scan the complete application, then compare its entire embedded value
 // against the standalone original qualification with exactly two indent spaces added.
 const a=index(applicationBytes,applicationBytes.length),embedded=a.fieldBytes("actual_qualification");
 need(qualificationBytes.length>0&&qualificationBytes[qualificationBytes.length-1]===10,"standalone qualification final LF");
 let at=0;for(let i=0;i<qualificationBytes.length-1;i++){
  const b=qualificationBytes[i];if(at>=embedded.length||embedded[at++]!==b)throw Error("Saved6 complete embedded qualification byte "+i);
  if(b===10){need(embedded[at++]===32&&embedded[at++]===32,"exact original embedding indentation");}
 }
 need(at===embedded.length,"entire embedded qualification EOF");
 return{complete_embedded_qualification_equals_original:true,standalone_identity:D.identity(qualificationBytes),embedded_value_identity:D.identity(embedded),complete_application_JSON:a.metadata()};
}
return Object.freeze({index,embeddedQualificationEquals});
}return createSaved6CompleteReportIndex;
