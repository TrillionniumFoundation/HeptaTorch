function parseLosslessJson(text) {
 let out="",i=0;
 while(i<text.length){const c=text[i];
  if(c==='"'){const start=i++;while(i<text.length){if(text[i]==="\\"){i+=2;continue;}if(text[i++]==='"')break;}out+=text.slice(start,i);continue;}
  if(c==="-"||(c>="0"&&c<="9")){const m=text.slice(i).match(/^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/);if(!m)throw Error("number");const n=m[0];out+=(!/[.eE]/.test(n)&&!Number.isSafeInteger(Number(n)))?JSON.stringify({exact_integer:n}):n;i+=n.length;continue;}
  out+=c;i++;
 }
 return JSON.parse(out);
}

// The complete decoded official log is authoritative.
// This helper does not execute any collected source or runtime payload.
function completeJsonLines(log) {
  const rows=[];
  log.split("\n").forEach((line,index)=>{
    const match=line.match(/^(\d{4}-\d{2}-\d{2}T[0-9:.]+Z) ?([^]*)$/);
    const original=match?match[2]:line;
    const raw=original.replace(/\x1b\[[0-9;]*m/g,"");
    if(raw.trim()==="")return;
    let value;
    try { value=parseLosslessJson(raw); }
    catch { return; }
    rows.push({line_number:index+1,timestamp:match?match[1]:null,
      raw_json:raw,original_payload:original,ansi_removed:raw!==original,
      parsed_lossless:value});
  });
  return rows;
}
