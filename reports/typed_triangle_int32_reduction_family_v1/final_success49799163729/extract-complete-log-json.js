// Source-only extraction helper. The original full GitHub log remains authoritative.
// Safe integers remain numbers; any unsafe integral token is preserved exactly.
function losslessJSON(source){
 let result="",i=0;
 while(i<source.length){
  if(source[i]==='"'){let end=i+1;for(;end<source.length;end++){if(source[end]==="\\"){end++;continue;}if(source[end]==='"'){end++;break;}}result+=source.slice(i,end);i=end;continue;}
  const m=source.slice(i).match(/^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/);
  if(m){const token=m[0];result+=/^-?\d+$/.test(token)&&!Number.isSafeInteger(Number(token))?JSON.stringify({exact_integer:token}):token;i+=token.length;continue;}
  result+=source[i++];
 }
 return JSON.parse(result);
}

function parseJSONLog(log){
 const records=[];
 for(const[lineIndex,raw_line]of log.split("\n").entries()){
  const m=raw_line.match(/^(\d{4}-\d\d-\d\dT\S+Z) (.*)$/);if(!m)continue;
  const raw_json=m[2].trim();if(!raw_json.startsWith("{")&&!raw_json.startsWith("["))continue;
  let value;try{value=losslessJSON(raw_json);}catch{continue;}
  records.push({line:lineIndex+1,timestamp:m[1],raw_line,raw_json,value});
 }
 return records;
}
