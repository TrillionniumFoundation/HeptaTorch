(function decodeWholeNumberedHView(rendered,expected,C){
"use strict";
if(typeof rendered!=="string"||rendered.length>2097152)throw Error("bounded complete UTF8 view");
const lines=rendered.split("\n"),body=[];
for(let i=0;i<lines.length;i++){
 const m=/^([1-9][0-9]*):([0-9a-f]{2})\|(.*)$/.exec(lines[i]);
 if(!m||Number(m[1])!==i+1)throw Error("noncomplete, truncated, reordered or nonnumbered H view");
 body.push(m[3]);
}
const joined=body.join("\n"),matches=[];
for(const text of [joined,joined+"\n"]){const p=C.pin(C.bytes(text));if(p.bytes===expected.bytes&&p.sha256===expected.sha256&&p.git_blob_sha===(expected.sha||expected.git_blob_sha))matches.push({text,pin:p});}
if(matches.length!==1)throw Error("rendered lines do not reconstruct the exact full frozen original");
return {raw:matches[0].text,pin:matches[0].pin,observation:{line_count:lines.length,terminal_LF:matches[0].text.endsWith("\n"),rendered_response:C.pin(C.bytes(rendered)),complete_original_bytes_matched:true}};
})